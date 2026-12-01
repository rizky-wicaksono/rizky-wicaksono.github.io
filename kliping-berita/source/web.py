#!/usr/bin/env python3
"""Kliping Berita web page: paste links, get screenshots, download a ZIP. Runs on this Mac only.

    Double-click "Kliping Berita.command" (or: .venv/bin/python web.py)
    then open http://localhost:8010
"""
import csv, io, json, subprocess, sys, threading, time, webbrowser, zipfile
from datetime import datetime
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs

HERE = Path(__file__).resolve().parent
OUT = HERE / "output"
JOBS = OUT / "_jobs"
PORT = 8010
PROCS = {}  # job id -> running process


def job_info(jid):
    d = JOBS / jid
    meta = json.loads((d / "meta.json").read_text())
    rows = []
    if (d / "clippings.csv").exists():
        with open(d / "clippings.csv", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
    p = PROCS.get(jid)
    running = p is not None and p.poll() is None
    for r in rows:
        f = r.get("file") or ""
        r["img"] = f"/file?p={Path(f).relative_to(OUT)}" if f.startswith(str(OUT)) else ""
    return {"id": jid, **meta, "rows": rows, "running": running,
            "ok": sum(r.get("status") == "ok" for r in rows)}


def start_job(links, mode, label):
    jid = datetime.now().strftime("%Y%m%d-%H%M%S")
    d = JOBS / jid
    d.mkdir(parents=True, exist_ok=True)
    (d / "links.txt").write_text("\n".join(links) + "\n")
    (d / "meta.json").write_text(json.dumps({"total": len(links), "mode": mode, "label": label,
                                             "created": datetime.now().strftime("%d-%m-%Y %H:%M")}))
    cmd = [sys.executable, str(HERE / "kliping.py"), str(d / "links.txt"), "--out", str(OUT),
           "--mode", mode, "--job-log", str(d / "clippings.csv")]
    if not label:
        cmd.append("--no-label")
    PROCS[jid] = subprocess.Popen(cmd, stdout=open(d / "log.txt", "w"), stderr=subprocess.STDOUT, cwd=HERE)
    return jid


PAGE = r"""<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Kliping Berita</title>
<style>
:root{--bg:#f6f6f4;--card:#fff;--ink:#1b1b1b;--mute:#6b6b6b;--line:#e3e3df;--acc:#1f5eff;--bad:#c62828}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
main{max-width:1180px;margin:0 auto;padding:28px 20px 60px}
h1{font-size:22px;margin:0 0 4px}p.sub{margin:0 0 20px;color:var(--mute)}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px}
textarea{width:100%;min-height:170px;border:1px solid var(--line);border-radius:8px;padding:10px;font:13px/1.5 ui-monospace,Menlo,monospace;resize:vertical}
.row{display:flex;gap:16px;align-items:center;flex-wrap:wrap;margin-top:12px}
label{color:var(--mute)}select{font:inherit;padding:6px 8px;border-radius:8px;border:1px solid var(--line);background:#fff}
button,.btn{font:inherit;font-weight:600;border:0;border-radius:8px;padding:9px 18px;background:var(--acc);color:#fff;cursor:pointer;text-decoration:none;display:inline-block}
button:disabled{opacity:.5;cursor:default}.btn.alt{background:#fff;color:var(--ink);border:1px solid var(--line)}
.spacer{flex:1}#count{color:var(--mute)}
#job{margin-top:22px}.bar{height:6px;background:var(--line);border-radius:3px;overflow:hidden;margin:10px 0 16px}.bar i{display:block;height:100%;background:var(--acc);width:0;transition:width .4s}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}
.it{background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.it img{display:block;width:100%;aspect-ratio:var(--ar,1.2);object-fit:cover;object-position:top;background:#eee;cursor:zoom-in}
.it .t{padding:8px 10px;font-size:13px}.it .t b{display:block;font-size:13px;line-height:1.3;max-height:2.6em;overflow:hidden}
.it .t span{color:var(--mute);font-size:12px}.it.bad .t{color:var(--bad)}
.hist{margin-top:26px;font-size:13px;color:var(--mute)}.hist a{color:var(--acc);margin-right:12px;cursor:pointer}
dialog{border:0;padding:0;max-width:95vw;max-height:95vh;background:transparent}dialog img{max-width:95vw;max-height:92vh;display:block}
dialog::backdrop{background:rgba(0,0,0,.75)}
.langs{display:inline-flex;border:1px solid var(--line);border-radius:999px;padding:2px;background:#fff}
.langs button{font:inherit;font-size:12px;font-weight:700;padding:4px 10px;border-radius:999px;background:transparent;color:var(--mute)}
.langs button[aria-pressed="true"]{background:var(--ink);color:#fff}
.top{display:flex;justify-content:space-between;align-items:flex-start;gap:12px}
</style></head><body><main>
<div class="top"><h1>Kliping Berita</h1><div class="langs" role="group" aria-label="Language / Bahasa"><button data-l="en" aria-pressed="true">EN</button><button data-l="id" aria-pressed="false">ID</button></div></div>
<p class="sub" data-i="sub"></p>
<div class="card">
<textarea id="links" placeholder="https://nasional.kompas.com/read/...&#10;https://www.detik.com/...&#10;..."></textarea>
<div class="row">
 <label><span data-i="mode"></span> <select id="mode"><option value="compact" data-i="optC"></option><option value="page" data-i="optP"></option></select></label>
 <label><input type="checkbox" id="label" checked> <span data-i="lbl"></span></label>
 <span class="spacer"></span><span id="count"></span><button id="go" disabled data-i="go"></button>
</div></div>
<section id="job"></section>
<div class="hist" id="hist"></div>
<dialog id="dlg" onclick="this.close()"><img id="big" alt=""></dialog>
</main><script>
const T={en:{sub:'Paste news links (one per line) and click Take screenshots. Images are saved by date and outlet in the output folder.',mode:'Mode',optC:'Compact: headline + photo (1200×1000)',optP:'Page (1280×1600)',lbl:'Outlet · date · link line',go:'Take screenshots',
  links:n=>n+(n===1?' link':' links'),running:'Working…',done:'Done',saved:(a,b)=>a+'/'+b+' saved',zip:'Download ZIP',failed:'Failed',hist:'Recent runs: '},
 id:{sub:'Paste link berita (satu per baris), lalu klik Ambil screenshot. Gambar disimpan per tanggal dan media di folder output.',mode:'Mode',optC:'Padat: judul + foto (1200×1000)',optP:'Halaman (1280×1600)',lbl:'Baris media · tanggal · link',go:'Ambil screenshot',
  links:n=>n+' link',running:'Sedang diproses…',done:'Selesai',saved:(a,b)=>a+'/'+b+' berhasil',zip:'Download ZIP',failed:'Gagal',hist:'Riwayat: '}};
let L=(()=>{try{return localStorage.getItem('lang')}catch(e){}})()||((navigator.language||'').toLowerCase().startsWith('id')?'id':'en');
const $=s=>document.querySelector(s);let cur=null,timer=null;
const t=k=>T[L][k];
function applyLang(){document.documentElement.lang=L;document.querySelectorAll('[data-i]').forEach(e=>e.textContent=t(e.dataset.i));
 document.querySelectorAll('[data-l]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.l===L)));count();if(cur)show(cur);hist()}
document.querySelectorAll('[data-l]').forEach(b=>b.onclick=()=>{L=b.dataset.l;try{localStorage.setItem('lang',L)}catch(e){}applyLang()});
const parse=()=>[...new Set($('#links').value.split(/\s+/).filter(u=>/^https?:\/\//.test(u)))];
function count(){const n=parse().length;$('#count').textContent=t('links')(n);$('#go').disabled=!n}
$('#links').addEventListener('input',count);
$('#go').onclick=async()=>{const r=await fetch('/api/run',{method:'POST',body:JSON.stringify({links:parse(),mode:$('#mode').value,label:$('#label').checked})});
 const j=await r.json();show(j.id);hist()};
function esc(s){return (s||'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
async function show(id){cur=id;clearTimeout(timer);const j=await (await fetch('/api/job/'+id)).json();
 const done=j.rows.length,pct=Math.round(100*done/j.total),ar=j.mode==='page'?'0.8':'1.2';
 $('#job').innerHTML=`<div class="row" style="margin:0"><b>${j.running?t('running'):t('done')}</b>&nbsp;<span style="color:var(--mute)">${t('saved')(j.ok,j.total)} · ${esc(j.created)}</span>
  <span class="spacer"></span>${!j.running&&j.ok?`<a class="btn" href="/api/job/${id}/zip">${t('zip')}</a> <a class="btn alt" href="/api/job/${id}/csv">CSV</a>`:''}</div>
  <div class="bar"><i style="width:${pct}%"></i></div>
  <div class="grid" style="--ar:${ar}">${j.rows.map(r=>r.status==='ok'?`<div class="it"><img loading="lazy" alt="" src="${esc(r.img)}" data-big><div class="t"><b>${esc(r.headline)}</b><span>${esc(r.outlet)} · ${esc(r.published)}</span></div></div>`
   :`<div class="it bad"><div class="t"><b>${t('failed')}</b><span>${esc(r.link)}<br>${esc(r.status)}</span></div></div>`).join('')}</div>`;
 document.querySelectorAll('[data-big]').forEach(i=>i.onclick=()=>{$('#big').src=i.src;$('#dlg').showModal()});
 if(j.running)timer=setTimeout(()=>show(id),2000);else hist()}
async function hist(){const js=await (await fetch('/api/jobs')).json();
 $('#hist').innerHTML=js.length?esc(t('hist'))+js.map(j=>`<a data-job="${esc(j.id)}">${esc(j.created)} (${j.total})</a>`).join(''):'';
 document.querySelectorAll('[data-job]').forEach(a=>a.onclick=()=>show(a.dataset.job))}
applyLang();
</script></body></html>"""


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
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def valid_job(self, jid):
        return jid.replace("-", "").isdigit() and (JOBS / jid / "meta.json").exists()

    def do_GET(self):
        u = urlparse(self.path)
        parts = u.path.strip("/").split("/")
        if u.path == "/":
            return self.send(200, PAGE, "text/html; charset=utf-8")
        if u.path == "/api/jobs":
            ids = sorted((p.name for p in JOBS.glob("*") if (p / "meta.json").exists()), reverse=True)[:10]
            return self.send(200, [{"id": i, **json.loads((JOBS / i / "meta.json").read_text())} for i in ids])
        if parts[:2] == ["api", "job"] and len(parts) >= 3 and self.valid_job(parts[2]):
            info = job_info(parts[2])
            if len(parts) == 3:
                return self.send(200, info)
            if parts[3] == "csv":
                return self.send(200, (JOBS / parts[2] / "clippings.csv").read_bytes(), "text/csv",
                                 {"Content-Disposition": f'attachment; filename="clippings-{parts[2]}.csv"'})
            if parts[3] == "zip":
                buf = io.BytesIO()
                with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
                    z.write(JOBS / parts[2] / "clippings.csv", "clippings.csv")
                    for r in info["rows"]:
                        f = Path(r.get("file") or "")
                        if r.get("status") == "ok" and f.is_file() and OUT in f.parents:
                            z.write(f, str(f.relative_to(OUT)))
                return self.send(200, buf.getvalue(), "application/zip",
                                 {"Content-Disposition": f'attachment; filename="clippings-{parts[2]}.zip"'})
        if u.path == "/file":
            rel = parse_qs(u.query).get("p", [""])[0]
            f = (OUT / rel).resolve()
            if f.suffix == ".png" and OUT.resolve() in f.parents and f.is_file():
                return self.send(200, f.read_bytes(), "image/png")
        self.send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/run":
            return self.send(404, {"error": "not found"})
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        links = [l for l in data.get("links", []) if l.startswith(("http://", "https://"))][:500]
        if not links:
            return self.send(400, {"error": "no links"})
        mode = data.get("mode") if data.get("mode") in ("compact", "page") else "compact"
        return self.send(200, {"id": start_job(links, mode, bool(data.get("label", True)))})


def main():
    JOBS.mkdir(parents=True, exist_ok=True)
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    url = f"http://localhost:{PORT}"
    print(f"Kliping Berita is running at {url}  (Ctrl+C to stop)")
    if "--no-open" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
