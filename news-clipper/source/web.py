#!/usr/bin/env python3
"""News Clipper web page: paste links, get screenshots, download a ZIP. Runs on this Mac only.

    Double-click "News Clipper.command" (or: .venv/bin/python web.py)
    then open http://localhost:8010

Inside News Clipper.app the same page opens in your browser (the app has no window of its own).
"""
import csv, io, json, os, subprocess, sys, threading, time, webbrowser, zipfile
from datetime import datetime
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs, quote

HERE = Path(__file__).resolve().parent
FROZEN = getattr(sys, "frozen", False)  # running inside News Clipper.app
PORT = int(os.environ.get("NEWS_CLIPPER_PORT", "8010"))
VERSION = "1.6.1"  # bump when the app changes: a newer copy replaces an older one that is still running
SUPPORT = Path(os.environ.get("NEWS_CLIPPER_SUPPORT") or Path.home() / "Library" / "Application Support" / "News Clipper")  # env override is for tests
SETTINGS_FILE = SUPPORT / "settings.json"
JOBS = SUPPORT / "jobs"
FONT_DIR = Path(getattr(sys, "_MEIPASS", HERE)) / "fonts"
DEFAULT_OUT = (Path.home() / "Documents" / "News Clipper") if FROZEN else (HERE / "output")
PROCS = {}  # job id -> running process
REOPENS = [0]  # how many times the Dock icon was clicked while running (shown in /api/version, for tests)
LOCK = threading.Lock()


# ------------------------------------------------------------------ settings
def load_settings():
    s = {"folder": str(DEFAULT_OUT), "mode": "logo", "label": True, "folders": []}
    try:
        s.update(json.loads(SETTINGS_FILE.read_text()))
    except (OSError, ValueError):
        pass
    return s


def save_settings(s):
    """Write only what the user chose; the default folder is not stored (it differs between app and script)."""
    s = dict(s)
    if s.get("folder") == str(DEFAULT_OUT):
        s.pop("folder")
    SUPPORT.mkdir(parents=True, exist_ok=True)
    SETTINGS_FILE.write_text(json.dumps(s, indent=1))


def out_dir():
    return Path(load_settings()["folder"]).expanduser()


def known_roots():
    s = load_settings()
    return [Path(p).resolve() for p in {s["folder"], *s.get("folders", [])}]


def inside_roots(p):
    p = Path(p).resolve()
    return any(r == p or r in p.parents for r in known_roots())


# ------------------------------------------------------------------ jobs
def job_info(jid):
    d = JOBS / jid
    meta = json.loads((d / "meta.json").read_text())
    rows = []
    if (d / "clippings.csv").exists():
        with open(d / "clippings.csv", encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
    p = PROCS.get(jid)
    running = p is not None and p.poll() is None
    for r in rows:
        f = r.get("file") or ""
        r["img"] = "/file?p=" + quote(f) if f and inside_roots(f) else ""  # folder names may hold & # + %
    return {"id": jid, **meta, "rows": rows, "running": running,
            "ok": sum(r.get("status") == "ok" for r in rows)}


class JobError(Exception):
    """Shown to the user on the page (for example: the save folder cannot be written)."""


JOB_SEQ = [0]


def start_job(links, mode, label):
    out = out_dir()
    try:
        out.mkdir(parents=True, exist_ok=True)
        probe = out / ".news-clipper-write-test"
        probe.write_text("ok")
        probe.unlink()
    except OSError:
        raise JobError(f"Can't save in {out}. Plug in the drive or pick another save location in Settings.")
    s = load_settings()
    if str(out) not in s["folders"]:
        s["folders"] = [*s["folders"], str(out)][-20:]
        save_settings(s)
    with LOCK:  # two quick clicks must never share a job folder
        JOB_SEQ[0] += 1
        jid = datetime.now().strftime("%Y%m%d-%H%M%S") + f"-{JOB_SEQ[0]}"
        while (JOBS / jid).exists():
            JOB_SEQ[0] += 1
            jid = datetime.now().strftime("%Y%m%d-%H%M%S") + f"-{JOB_SEQ[0]}"
        d = JOBS / jid
        d.mkdir(parents=True, exist_ok=True)
    (d / "links.txt").write_text("\n".join(links) + "\n")
    (d / "meta.json").write_text(json.dumps({"total": len(links), "mode": mode, "label": label, "folder": str(out),
                                             "created": datetime.now().strftime("%d-%m-%Y %H:%M")}))
    engine = [sys.executable, "--clip"] if FROZEN else [sys.executable, str(HERE / "clipper.py")]
    cmd = [*engine, str(d / "links.txt"), "--out", str(out), "--mode", mode, "--job-log", str(d / "clippings.csv")]
    if not label:
        cmd.append("--no-label")
    with open(d / "log.txt", "w") as log:  # the job keeps its own copy of the file handle
        PROCS[jid] = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=HERE)
    return jid


PICK_JS = """
ObjC.import('Cocoa');
$.NSApplication.sharedApplication;
$.NSApp.setActivationPolicy($.NSApplicationActivationPolicyAccessory);
$.NSRunningApplication.currentApplication.activateWithOptions($.NSApplicationActivateIgnoringOtherApps);
const a = Application.currentApplication(); a.includeStandardAdditions = true;
const opts = {withPrompt: "Where should Clipo save screenshots?"};
const start = %s;
if (start) opts.defaultLocation = Path(start);
a.chooseFolder(opts).toString();
"""


def logos_dir():
    return Path(os.environ.get("NEWS_CLIPPER_LOGOS") or SUPPORT / "logos")


def choose_folder():
    """Native macOS folder picker. The script brings its dialog to the front; run from a background app it
    would otherwise open behind the browser and look like a button that does nothing."""
    cur = out_dir()
    start = json.dumps(str(cur) if cur.exists() else (str(cur.parent) if cur.parent.exists() else ""))
    try:
        r = subprocess.run(["osascript", "-l", "JavaScript", "-e", PICK_JS % start], capture_output=True, text=True, timeout=900)
    except subprocess.TimeoutExpired:
        return None
    if r.returncode != 0:  # cancelled (or no dialog possible)
        return None
    p = r.stdout.strip().rstrip("/")
    return p or None


# ------------------------------------------------------------------ page
PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Clipo (News Clipper)</title>
<style>
@font-face{font-family:Manrope;font-weight:400;font-display:swap;src:url(/fonts/manrope-latin-400-normal.woff2) format("woff2")}
@font-face{font-family:Manrope;font-weight:500;font-display:swap;src:url(/fonts/manrope-latin-500-normal.woff2) format("woff2")}
@font-face{font-family:Manrope;font-weight:600;font-display:swap;src:url(/fonts/manrope-latin-600-normal.woff2) format("woff2")}
@font-face{font-family:Manrope;font-weight:700;font-display:swap;src:url(/fonts/manrope-latin-700-normal.woff2) format("woff2")}
@font-face{font-family:Manrope;font-weight:800;font-display:swap;src:url(/fonts/manrope-latin-800-normal.woff2) format("woff2")}
:root{--bg:#f4f2ee;--card:#fff;--ink:#0a0a0a;--mute:#5f5f5b;--line:#e2dfd8;--sunk:#ece9e3;--acc:#14307a;--acc2:#e5ebf7;--cta:#6cc4ff;--cta2:#94d6ff;--ok:#17663a;--bad:#a8231b;--dark:#0a0a0a;--dmute:#a9a9a4;--dline:#2b2b2b;--focus:#1a5cff}
@media (prefers-color-scheme:dark){:root{--bg:#0f0f0f;--card:#181818;--ink:#f2f2ef;--mute:#a9a9a4;--line:#303030;--sunk:#222;--acc:#6cc4ff;--acc2:#14283a;--ok:#7fd9a0;--bad:#ff9a90;--focus:#ffd24a}}
*{box-sizing:border-box}[hidden]{display:none!important}html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:15px/1.5 Manrope,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;-webkit-font-smoothing:antialiased;min-height:100vh;display:flex;flex-direction:column}
:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
.bar{background:var(--dark);color:#fff}.bar .in,.foot .in,.page{max-width:760px;margin:0 auto;padding-inline:20px;width:100%}
.bar .in{display:flex;align-items:center;gap:14px;padding-block:16px}
.brand{display:inline-flex;align-items:center;gap:10px;font-weight:800;font-size:18px;letter-spacing:-.01em;color:#fff}.brand i{width:13px;height:13px;border-radius:50%;background:var(--cta);display:inline-block}
.status{font-size:13px;color:#d8d8d3;display:flex;align-items:center;gap:6px;margin-left:6px}
.dot{width:8px;height:8px;border-radius:50%;background:#5fd08a}.dot.busy{background:var(--cta);animation:p 1s infinite}@keyframes p{50%{opacity:.3}}
.sp{flex:1}.stack{display:flex;flex-direction:column;gap:14px}
.icon{border:1px solid #3a3a3a;background:transparent;color:#d8d8d3;font:inherit;font-weight:700;font-size:13px;padding:6px 14px;border-radius:999px;cursor:pointer}.icon:hover{color:#fff;border-color:#666}
.page{flex:1;padding-block:26px;display:flex;flex-direction:column;gap:14px}
h1{margin:0;font-size:30px;line-height:1.15;letter-spacing:-.02em;font-weight:800}.lead{margin:-6px 0 0;color:var(--mute);max-width:55ch}
.panel{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;display:flex;flex-direction:column;gap:12px}
textarea{width:100%;min-height:120px;resize:vertical;border:1px solid var(--line);border-radius:10px;padding:11px 12px;background:var(--bg);color:var(--ink);font:13px/1.55 ui-monospace,Menlo,monospace}
textarea:focus{outline:3px solid var(--focus);outline-offset:1px}
.row{display:flex;align-items:center;gap:12px;flex-wrap:wrap}.mute{color:var(--mute);font-size:13px}
.btn{border:2px solid var(--cta);border-radius:999px;padding:12px 22px;font:inherit;font-weight:800;font-size:16px;cursor:pointer;background:var(--cta);color:#0a0a0a;width:100%;transition:background-color .15s,transform .15s}
.btn:hover:not(:disabled){background:var(--cta2);border-color:var(--cta2);transform:translateY(-1px)}.btn:disabled{opacity:.45;cursor:default}
.btn.ghost{background:transparent;color:var(--ink);border:1px solid var(--line);width:auto;padding:7px 16px;font-size:14px;font-weight:700}.btn.ghost:hover:not(:disabled){background:var(--sunk);border-color:var(--line);transform:none}
.btn.danger{background:transparent;color:var(--bad);border:2px solid var(--bad)}.btn.danger:hover:not(:disabled){background:transparent;border-color:var(--bad);transform:none;filter:brightness(1.1)}
.seg{display:inline-flex;align-self:flex-start;border:1px solid var(--line);border-radius:999px;padding:3px;background:var(--card)}
.seg button{border:0;background:transparent;color:var(--ink);font:inherit;font-size:13px;font-weight:700;padding:6px 14px;border-radius:999px;cursor:pointer}
.seg button[aria-pressed=true]{background:var(--acc);color:#fff}@media (prefers-color-scheme:dark){.seg button[aria-pressed=true]{color:#0a0a0a}}
.sw{display:flex;align-items:center;gap:8px;font-size:14px;color:var(--ink);cursor:pointer;font-weight:600}.sw input{accent-color:var(--acc);width:17px;height:17px}
h3{margin:10px 0 0;font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:var(--mute);font-weight:800}
.list{display:flex;flex-direction:column;gap:8px}
.run{display:flex;align-items:center;gap:12px;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px;cursor:pointer}.run:hover{border-color:var(--acc)}
.th{width:56px;height:46px;border-radius:6px;background:var(--acc2) center top/cover no-repeat;flex:none}
.run b{display:block;font-weight:800}.run small{color:var(--mute);font-size:13px}.run .go{margin-left:auto}
.iconbtn{border:0;background:transparent;color:var(--mute);font-size:18px;padding:6px 8px;border-radius:8px;cursor:pointer}.iconbtn:hover{background:var(--sunk);color:var(--ink)}
.empty{color:var(--mute);padding:18px;text-align:center;border:1px dashed var(--line);border-radius:10px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px}
.it{background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}.it img{display:block;width:100%;aspect-ratio:1.2;object-fit:cover;object-position:top;cursor:zoom-in;background:var(--sunk)}
.it .t{padding:8px 10px;font-size:13px}.it .t b{display:block;max-height:2.9em;overflow:hidden;line-height:1.45}.it .t span{color:var(--mute);font-size:12px}.it.bad .t{color:var(--bad)}
.sec h4{margin:0;font-size:15px;font-weight:800}.path{font:13px ui-monospace,Menlo,monospace;color:var(--mute);word-break:break-all;background:var(--bg);border-radius:8px;padding:8px 10px}
.prog{height:5px;background:var(--line);border-radius:3px;overflow:hidden}.prog i{display:block;height:100%;background:var(--acc);width:0;transition:width .4s}
a{color:var(--acc);font-weight:700}a.lnk{cursor:pointer;font-size:14px}
.back{display:inline-flex;align-items:center;gap:6px;color:var(--acc);font:inherit;font-weight:800;border:0;background:none;cursor:pointer;padding:0;align-self:flex-start}
.foot{background:var(--dark);color:var(--dmute);border-top:1px solid var(--dline);font-size:14px;margin-top:20px}
.foot .in{display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px 28px;padding-block:26px 32px}.foot p{margin:0}
.foot a{color:#fff;font-weight:700;text-decoration-color:var(--cta);text-underline-offset:3px}.foot a:hover{text-decoration-thickness:2px}
.foot .ver{white-space:nowrap}.foot ul{display:flex;gap:8px 20px;list-style:none;margin:0;padding:0}.foot li a{color:#d8d8d3;font-weight:600}
dialog{border:0;padding:0;background:transparent;max-width:96vw;max-height:96vh}dialog img{max-width:96vw;max-height:92vh;display:block;border-radius:8px}dialog::backdrop{background:rgba(0,0,0,.75)}
.toast{position:fixed;left:50%;bottom:18px;transform:translateX(-50%);background:var(--ink);color:var(--bg);padding:8px 14px;border-radius:999px;font-size:13px;font-weight:700;opacity:0;transition:opacity .2s;pointer-events:none}.toast.on{opacity:.95}
</style></head><body>
<header class="bar"><div class="in">
  <span class="brand"><i aria-hidden="true"></i>Clipo (News Clipper)</span>
  <span class="status"><span class="dot" id="dot"></span><span id="status"></span></span>
  <span class="sp"></span>
  <button class="icon" id="gear" data-i="settings"></button>
</div></header>
<div class="page" id="pg">
<section id="home" class="stack">
  <h1 data-i="h1"></h1><p class="lead" data-i="lead"></p>
<div class="panel">
  <textarea id="links" spellcheck="false"></textarea>
  <div class="row"><span class="seg" id="modeSeg"><button data-m="logo"></button><button data-m="compact"></button><button data-m="page"></button></span>
    <label class="sw"><input type="checkbox" id="label"><span data-i="lbl"></span></label><span class="sp"></span><span class="mute" id="count"></span></div>
  <button class="btn" id="go" disabled></button>
</div>
  <h3 data-i="recent"></h3>
  <div class="list" id="runs"></div>
</section>

<section id="results" class="stack" hidden>
  <button class="back" id="back">‹ <span data-i="back"></span></button>
  <div class="row"><b id="rTitle"></b><span class="sp"></span><a class="lnk" id="rFinder"></a><a class="lnk" id="rZip"></a><a class="lnk" id="rCsv">CSV</a></div>
  <div class="prog"><i id="rBar"></i></div>
  <div class="grid" id="rGrid"></div>
</section>

<section id="settings" class="stack" hidden>
  <button class="back" id="back2">‹ <span data-i="back"></span></button>
  <div class="panel sec"><h4 data-i="sSave"></h4><div class="path" id="folder"></div>
    <div class="row"><button class="btn ghost" id="chg"></button><button class="btn ghost" id="openDir"></button></div></div>
  <div class="panel sec"><h4 data-i="sLogos"></h4><div class="mute" data-i="logosHelp"></div>
    <div class="row"><button class="btn ghost" id="openLogos"></button></div></div>
  <div class="panel sec"><h4 data-i="sDef"></h4>
    <div class="row"><span class="mute" data-i="mode"></span><span class="sp"></span><span class="seg" id="defSeg"><button data-m="logo"></button><button data-m="compact"></button><button data-m="page"></button></span></div>
    <label class="sw"><input type="checkbox" id="defLabel"><span data-i="lbl"></span></label></div>
  <div class="panel sec"><h4 data-i="sLang"></h4><span class="seg" id="langSeg"><button data-l="en">English</button><button data-l="id">Bahasa Indonesia</button></span></div>
  <button class="btn danger" id="quit" data-i="quit"></button>
  </section>
</div>
<footer class="foot"><div class="in">
  <p><span data-i="made"></span> <a href="https://rizky-wicaksono.github.io/" target="_blank" rel="noopener">Rizky Wicaksono</a>, <span data-i="role"></span> · <span class="ver">v{{VERSION}}</span></p>
  <ul><li><a href="https://rizky-wicaksono.github.io/news-clipper/" target="_blank" rel="noopener" data-i="about"></a></li><li><a href="https://rizky-wicaksono.github.io/tools/" target="_blank" rel="noopener" data-i="tools"></a></li></ul>
</div></footer>
<dialog id="dlg"><img id="big" alt=""></dialog><div class="toast" id="toast"></div>
<script>
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const T={en:{settings:'Settings',h1:'Clipo (News Clipper)',lead:'Paste news links and get a same-size screenshot of each article, filed by date and outlet, with a CSV clipping list.',made:'By',role:'public relations engineer',about:'About this tool',tools:'All tools',recent:'Recent clippings',cut:n=>'Only the first 500 links were used ('+n+' left out). Run the rest separately.',back:'Back',lbl:'Outlet · date · link line',ph:'Paste news links here, one per line',go:'Take screenshots',logo:'Compact + logo',compact:'Compact',page:'Page',
 ready:'Ready',working:(a,b)=>'Working '+a+'/'+b,links:n=>n+(n===1?' link':' links'),none:'No clippings yet. Paste some links above.',saved:(a,b)=>a+'/'+b+' saved',
 zip:'ZIP',finder:'Show in Finder',sSave:'Save location',sLogos:'Outlet logos',logosHelp:'Add your own logo for an outlet: save an image named after its website, for example kompas.com.png (no www; .jpg, .webp and .svg also work), in the logos folder. Yours is used before the built-in one. Logos found automatically are saved in its "auto" subfolder; copy one up a level to replace it.',openLogos:'Open logos folder',sDef:'Defaults',mode:'Mode',sLang:'Language',chg:'Change…',open:'Open folder',quit:'Quit News Clipper',
 failed:'Failed',changed:'Save location changed',bye:'Clipo (News Clipper) has stopped. You can close this tab.',running:'Working…'},
 id:{settings:'Pengaturan',h1:'Clipo (News Clipper)',lead:'Paste link berita dan dapatkan screenshot tiap artikel dengan ukuran sama, tersusun per tanggal dan media, plus daftar kliping CSV.',made:'By',role:'public relations engineer',about:'Tentang alat ini',tools:'Semua alat',recent:'Kliping terbaru',cut:n=>'Hanya 500 link pertama yang dipakai ('+n+' tidak ikut). Jalankan sisanya terpisah.',back:'Kembali',lbl:'Baris media · tanggal · link',ph:'Paste link berita di sini, satu per baris',go:'Ambil screenshot',logo:'Padat + logo',compact:'Padat',page:'Halaman',
 ready:'Siap',working:(a,b)=>'Memproses '+a+'/'+b,links:n=>n+' link',none:'Belum ada kliping. Paste link di atas.',saved:(a,b)=>a+'/'+b+' berhasil',
 zip:'ZIP',finder:'Tampilkan di Finder',sSave:'Folder simpan',sLogos:'Logo media',logosHelp:'Tambah logo sendiri untuk satu media: simpan gambar dengan nama website-nya, misalnya kompas.com.png (tanpa www; .jpg, .webp, .svg juga bisa) di folder logos. Punyamu dipakai lebih dulu dari bawaan. Logo yang ketemu otomatis tersimpan di subfolder "auto"; salin satu ke folder di atasnya untuk menggantinya.',openLogos:'Buka folder logo',sDef:'Bawaan',mode:'Mode',sLang:'Bahasa',chg:'Ganti…',open:'Buka folder',quit:'Keluar dari News Clipper',
 failed:'Gagal',changed:'Folder simpan diganti',bye:'Clipo (News Clipper) sudah berhenti. Tab ini boleh ditutup.',running:'Memproses…'}};
let L=(()=>{try{return localStorage.getItem('lang')}catch(e){}})()||((navigator.language||'').startsWith('id')?'id':'en'),S={folder:'',mode:'logo',label:true},mode='logo',cur=null,timer=null,view='home';
const t=k=>T[L][k],esc=s=>(s||'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const post=(u,b)=>fetch(u,{method:'POST',body:JSON.stringify(b||{})}).then(r=>r.json());
const toast=m=>{const e=$('#toast');e.textContent=m;e.classList.add('on');clearTimeout(toast.t);toast.t=setTimeout(()=>e.classList.remove('on'),m.length>60?6000:1800)};
function show(v){view=v;['home','results','settings'].forEach(x=>$('#'+x).hidden=x!==v)}
function setSeg(id,val){$$(id+' button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.m===val||b.dataset.l===val)))}
function applyLang(){document.documentElement.lang=L;$$('[data-i]').forEach(e=>e.textContent=t(e.dataset.i));$('#links').placeholder=t('ph');$('#go').textContent=t('go');
 $$('[data-m=logo]').forEach(b=>b.textContent=t('logo'));$$('[data-m=compact]').forEach(b=>b.textContent=t('compact'));$$('[data-m=page]').forEach(b=>b.textContent=t('page'));
 $('#chg').textContent=t('chg');$('#openDir').textContent=t('open');$('#openLogos').textContent=t('openLogos');$('#rFinder').textContent=t('finder');$('#rZip').textContent=t('zip');
 setSeg('#langSeg',L);count();idle();runs();if(cur&&view==='results')showRun(cur,true)}
function count(){const n=parse().length;$('#count').textContent=n?t('links')(n):'';$('#go').disabled=!n}
const parse=()=>[...new Set($('#links').value.split(/\s+/).filter(u=>/^https?:\/\//.test(u)))];
function idle(){$('#dot').className='dot';$('#status').textContent=t('ready')}
async function loadSettings(){S=await (await fetch('/api/settings')).json();mode=S.mode;$('#folder').textContent=S.folder;$('#label').checked=S.label;$('#defLabel').checked=S.label;setSeg('#modeSeg',mode);setSeg('#defSeg',S.mode)}
$('#links').addEventListener('input',count);
$$('#modeSeg button').forEach(b=>b.onclick=()=>{mode=b.dataset.m;setSeg('#modeSeg',mode)});
$$('#defSeg button').forEach(b=>b.onclick=async()=>{S=await post('/api/settings',{mode:b.dataset.m});mode=S.mode;setSeg('#defSeg',S.mode);setSeg('#modeSeg',mode)});
$('#defLabel').onchange=async e=>{S=await post('/api/settings',{label:e.target.checked});$('#label').checked=S.label};
$$('#langSeg button').forEach(b=>b.onclick=()=>{L=b.dataset.l;try{localStorage.setItem('lang',L)}catch(e){}applyLang()});
$('#gear').onclick=()=>{loadSettings();show('settings')};$('#back').onclick=$('#back2').onclick=()=>{show('home');runs()};
$('#chg').onclick=async()=>{const r=await post('/api/choose-folder');if(r.folder){S.folder=r.folder;$('#folder').textContent=r.folder;toast(t('changed'))}};
$('#openDir').onclick=()=>post('/api/open');$('#openLogos').onclick=()=>post('/api/open-logos');
$('#quit').onclick=async()=>{await post('/api/quit');document.body.innerHTML='<p style="padding:24px;font:14px -apple-system,sans-serif">'+esc(t('bye'))+'</p>'};
$('#go').onclick=async()=>{const b=$('#go');b.disabled=true;let j={};try{j=await post('/api/run',{links:parse(),mode,label:$('#label').checked})}catch(e){j={error:String(e)}}
 if(j.error){toast(j.error);count();return}if(j.cut)toast(t('cut')(j.cut));$('#links').value='';count();watch(j.id)};
function watch(id){cur=id;clearTimeout(timer);tick(id)}
async function tick(id){const j=await (await fetch('/api/job/'+id)).json();
 if(j.running){$('#dot').className='dot busy';$('#status').textContent=t('working')(j.rows.length,j.total);timer=setTimeout(()=>tick(id),1500)}else idle();
 if(view==='results'&&cur===id)drawRun(j);if(view==='home')runs()}
async function runs(){const js=await (await fetch('/api/jobs')).json();const el=$('#runs');
 if(!js.length){el.innerHTML='<div class="empty">'+esc(t('none'))+'</div>';return}
 el.innerHTML=js.map(j=>`<div class="run" data-id="${esc(j.id)}"><div class="th" style="background-image:url('${esc(j.thumb||'')}')"></div><div><b>${esc(t('saved')(j.ok,j.total))}${j.running?' · …':''}</b><small>${esc(j.created)} · ${esc(t(j.mode==='page'?'page':j.mode==='compact'?'compact':'logo'))}</small></div><div class="go"><button class="iconbtn" data-fin="${esc(j.id)}" title="${esc(t('finder'))}">⌕</button></div></div>`).join('');
 $$('.run').forEach(r=>r.onclick=e=>{if(e.target.closest('[data-fin]'))return;showRun(r.dataset.id)});
 $$('[data-fin]').forEach(b=>b.onclick=()=>post('/api/reveal',{job:b.dataset.fin}))}
async function showRun(id,keep){cur=id;show('results');const j=await (await fetch('/api/job/'+id)).json();drawRun(j);if(j.running&&!keep)watch(id)}
function drawRun(j){$('#rTitle').textContent=t('saved')(j.ok,j.total);$('#rBar').style.width=Math.round(100*j.rows.length/j.total)+'%';
 $('#rZip').style.display=$('#rCsv').style.display=(!j.running&&j.ok)?'':'none';$('#rZip').href='/api/job/'+j.id+'/zip';$('#rCsv').href='/api/job/'+j.id+'/csv';
 $('#rFinder').onclick=()=>post('/api/reveal',{job:j.id});
 $('#rGrid').innerHTML=j.rows.map(r=>r.status==='ok'?`<div class="it"><img loading="lazy" alt="" src="${esc(r.img)}" data-big><div class="t"><b>${esc(r.headline)}</b><span>${esc(r.outlet)} · ${esc(r.published)}</span></div></div>`
  :`<div class="it bad"><div class="t"><b>${esc(t('failed'))}</b><span>${esc(r.link)}</span></div></div>`).join('');
 $$('[data-big]').forEach(i=>i.onclick=()=>{$('#big').src=i.src;$('#dlg').showModal()})}
$('#dlg').onclick=()=>$('#dlg').close();
(async()=>{await loadSettings();applyLang();const js=await (await fetch('/api/jobs')).json();if(js[0]&&js[0].running)watch(js[0].id)})();
</script></body></html>"""


# ------------------------------------------------------------------ server
class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json", extra=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode()
        elif isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        """Only this machine's own page may talk to the server (blocks other websites and DNS rebinding)."""
        host = (self.headers.get("Host") or "").split(":")[0]
        origin = self.headers.get("Origin")
        ok_origin = origin is None or urlparse(origin).hostname in ("localhost", "127.0.0.1")
        return host in ("localhost", "127.0.0.1") and ok_origin

    def valid_job(self, jid):
        return jid.replace("-", "").isdigit() and (JOBS / jid / "meta.json").exists()

    def job_list(self):
        ids = sorted((p.name for p in JOBS.glob("*") if (p / "meta.json").exists()), reverse=True)[:10]
        out = []
        for i in ids:
            j = job_info(i)
            first = next((r["img"] for r in j["rows"] if r.get("status") == "ok" and r["img"]), "")
            out.append({"id": i, "created": j["created"], "total": j["total"], "ok": j["ok"], "mode": j["mode"],
                        "running": j["running"], "thumb": first})
        return out

    def do_GET(self):
        if not self.allowed():
            return self.send(403, {"error": "forbidden"})
        u = urlparse(self.path)
        parts = u.path.strip("/").split("/")
        if u.path == "/":
            return self.send(200, PAGE.replace("{{VERSION}}", VERSION), "text/html; charset=utf-8")
        if parts[0] == "fonts" and len(parts) == 2 and parts[1].endswith(".woff2") and "/" not in parts[1]:
            f = FONT_DIR / parts[1]
            if f.is_file():
                return self.send(200, f.read_bytes(), "font/woff2", {"Cache-Control": "max-age=86400"})
        if u.path == "/api/version":
            return self.send(200, {"version": VERSION, "reopens": REOPENS[0]})
        if u.path == "/api/settings":
            s = load_settings()
            return self.send(200, {k: s[k] for k in ("folder", "mode", "label")})
        if u.path == "/api/jobs":
            return self.send(200, self.job_list())
        if parts[:2] == ["api", "job"] and len(parts) >= 3 and self.valid_job(parts[2]):
            info = job_info(parts[2])
            if len(parts) == 3:
                return self.send(200, info)
            if parts[3] == "csv":
                return self.send(200, (JOBS / parts[2] / "clippings.csv").read_bytes(), "text/csv",
                                 {"Content-Disposition": f'attachment; filename="clippings-{parts[2]}.csv"'})
            if parts[3] == "zip":
                buf = io.BytesIO()
                root = Path(info.get("folder") or out_dir()).expanduser().resolve()  # the files are stored resolved
                with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
                    z.write(JOBS / parts[2] / "clippings.csv", "clippings.csv")
                    for r in info["rows"]:
                        f = Path(r.get("file") or "").resolve()
                        if r.get("status") == "ok" and f.is_file() and root in f.parents:
                            z.write(f, str(f.relative_to(root)))
                return self.send(200, buf.getvalue(), "application/zip",
                                 {"Content-Disposition": f'attachment; filename="clippings-{parts[2]}.zip"'})
        if u.path == "/file":
            f = Path(parse_qs(u.query).get("p", [""])[0])
            if f.suffix == ".png" and f.is_file() and inside_roots(f):
                return self.send(200, f.read_bytes(), "image/png")
        self.send(404, {"error": "not found"})

    def do_POST(self):
        if not self.allowed():
            return self.send(403, {"error": "forbidden"})
        try:
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        except ValueError:
            data = {}
        if self.path == "/api/settings":
            s = load_settings()
            if data.get("mode") in ("logo", "compact", "page"):
                s["mode"] = data["mode"]
            if "label" in data:
                s["label"] = bool(data["label"])
            save_settings(s)
            return self.send(200, {k: s[k] for k in ("folder", "mode", "label")})
        if self.path == "/api/choose-folder":
            p = choose_folder()
            if p:
                s = load_settings()
                s["folder"] = p
                s["folders"] = [*[x for x in s.get("folders", []) if x != p], p][-20:]
                save_settings(s)
            return self.send(200, {"folder": p})
        if self.path == "/api/open":
            d = out_dir()
            d.mkdir(parents=True, exist_ok=True)
            subprocess.Popen(["open", str(d)])
            return self.send(200, {"ok": True})
        if self.path == "/api/open-logos":
            d = logos_dir()
            d.mkdir(parents=True, exist_ok=True)
            subprocess.Popen(["open", str(d)])
            return self.send(200, {"ok": True})
        if self.path == "/api/reveal":
            jid = str(data.get("job", ""))
            if self.valid_job(jid):
                info = job_info(jid)
                f = next((r["file"] for r in info["rows"] if r.get("status") == "ok" and r.get("file") and Path(r["file"]).exists()), None)
                subprocess.Popen(["open", "-R", f] if f else ["open", info.get("folder") or str(out_dir())])
            return self.send(200, {"ok": True})
        if self.path == "/api/quit":
            self.send(200, {"ok": True})
            threading.Timer(0.3, lambda: os._exit(0)).start()
            return
        if self.path == "/api/run":
            links = [l for l in data.get("links", []) if isinstance(l, str) and l.startswith(("http://", "https://"))]
            if not links:
                return self.send(400, {"error": "no links"})
            cut = max(0, len(links) - 500)
            mode = data.get("mode") if data.get("mode") in ("logo", "compact", "page") else "logo"
            try:
                return self.send(200, {"id": start_job(links[:500], mode, bool(data.get("label", True))), "cut": cut})
            except JobError as e:
                return self.send(400, {"error": str(e)})
        self.send(404, {"error": "not found"})


def make_server():
    JOBS.mkdir(parents=True, exist_ok=True)
    return ThreadingHTTPServer(("127.0.0.1", PORT), H)


def replace_old_instance():
    """Port busy: if the running copy is older than this one, ask it to quit so this version takes over."""
    import urllib.request, urllib.error
    base = f"http://127.0.0.1:{PORT}"
    def vt(v):
        try:
            return tuple(int(x) for x in str(v).split("."))
        except ValueError:
            return (0,)
    try:
        with urllib.request.urlopen(base + "/api/version", timeout=2) as r:
            other = json.loads(r.read()).get("version")
        if vt(other) >= vt(VERSION):
            return False  # the same or a newer version is running: leave it alone
    except urllib.error.HTTPError as e:
        try:
            if json.loads(e.read()).get("error") != "not found":
                return False
        except Exception:
            return False  # something else is using the port: do not touch it
        # a News Clipper from before /api/version existed (it answers {"error": "not found"}): older, replace it
    except Exception:
        return False
    try:
        urllib.request.urlopen(urllib.request.Request(base + "/api/quit", data=b"{}", method="POST"), timeout=2)
    except Exception:
        pass
    for _ in range(20):
        time.sleep(0.25)
        try:
            ThreadingHTTPServer(("127.0.0.1", PORT), H).server_close()
            return True
        except OSError:
            continue
    return False


def start_server():
    """Bind the port. An older copy that is still running is asked to quit first; None = the same version is already running."""
    try:
        return make_server()
    except OSError:
        if not replace_old_instance():
            return None
        return make_server()


def main():
    url = f"http://localhost:{PORT}"
    srv = start_server()
    if srv is None:
        webbrowser.open(url)
        return
    print(f"Clipo (News Clipper) is running at {url}  (Ctrl+C to stop)")
    if "--no-open" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
