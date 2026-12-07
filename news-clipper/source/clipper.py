#!/usr/bin/env python3
"""News Clipper: same-size screenshots of news articles from a list of links.

Usage:
    ./clipper.sh links.txt                  # one link per line
    ./clipper.sh links.csv                  # CSV with a "url" (or "link") column; other columns are ignored
    ./clipper.sh links.txt --mode page      # fixed page crop instead of headline + photo
    ./clipper.sh links.txt --full           # also save the whole article as one long image

Output:
    output/<YYYY-MM-DD>/<YYYYMMDD>_<outlet>_<headline>.png   (publish date in Jakarta time; "undated/nodate_..." if none)
    output/clippings.csv   (captured, link, outlet, published, headline, file, status), appended on every run
"""
import argparse, base64, csv, html, json, os, re, sys, time, unicodedata
from datetime import datetime, date, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse, urlencode, parse_qsl, urlunparse, parse_qs

from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

HERE = Path(__file__).resolve().parent

# Ad and tracker hosts to block: pages load faster and show fewer ad pop-ups.
AD_HOSTS = re.compile(
    r"(doubleclick|googlesyndication|googleadservices|adservice\.google|adnxs|criteo|taboola|outbrain|"
    r"teads|amazon-adsystem|pubmatic|rubiconproject|openx|smartadserver|yieldlab|innity|"
    r"mgid|revcontent|adskeeper|onesignal|izooto|pushengage|sharethrough|33across|"
    r"facebook\.net|hotjar|scorecardresearch|quantserve|moengage|webpush)", re.I)

# Display name per outlet domain. Other domains: taken from the domain name.
MEDIA_NAMES = {
    "kompas.com": "Kompas", "detik.com": "Detik", "cnnindonesia.com": "CNN Indonesia",
    "cnbcindonesia.com": "CNBC Indonesia", "antaranews.com": "Antara", "liputan6.com": "Liputan6",
    "okezone.com": "Okezone", "tribunnews.com": "Tribunnews", "tempo.co": "Tempo",
    "kumparan.com": "Kumparan", "idntimes.com": "IDN Times", "suara.com": "Suara",
    "sindonews.com": "Sindonews", "republika.co.id": "Republika", "bisnis.com": "Bisnis",
    "kontan.co.id": "Kontan", "katadata.co.id": "Katadata", "merdeka.com": "Merdeka",
    "viva.co.id": "Viva", "jpnn.com": "JPNN", "inews.id": "iNews", "medcom.id": "Medcom",
    "mediaindonesia.com": "Media Indonesia", "thejakartapost.com": "Jakarta Post",
    "jawapos.com": "Jawa Pos", "beritasatu.com": "Beritasatu", "otomotif.kompas.com": "Kompas Otomotif",
}

# Single-page version of multi-page articles.
def all_page_url(url: str) -> str:
    p = urlparse(url)
    host = p.netloc.lower()
    q = dict(parse_qsl(p.query))
    if any(h in host for h in ("kompas.com", "tribunnews.com", "grid.id", "kompas.tv", "suara.com")):
        q["page"] = "all"
    elif "detik.com" in host:
        q["single"] = "1"
    elif "okezone.com" in host:
        q["page"] = "all"  # ignored where not supported
    else:
        return url
    return urlunparse(p._replace(query=urlencode(q)))

# CSS: hide cookie banners, pop-ups, ads and sticky headers.
HIDE_CSS = """
[id*="cookie" i],[class*="cookie" i],[id*="consent" i],[class*="consent" i],
[class*="gdpr" i],[id*="onesignal" i],[class*="onesignal" i],[class*="popup" i]:not(body):not(html):not(a):not(figure):not(img):not(picture),
[class*="modal" i]:not(body):not(html),[id*="modal" i],[class*="overlay" i]:not(body):not(html),
[class*="interstitial" i],[id*="interstitial" i],[class*="newsletter" i],
[class~="ads" i],[class*="-ads" i],[class*="ads-" i],[class*="_ads" i],[class*="ads_" i],[id^="div-gpt-ad"],[id*="google_ads" i],
[class*="adsbygoogle" i],iframe[src*="ads" i],iframe[id*="google_ads" i],
[class*="sticky-ad" i],[class*="banner-ad" i],[class*="ad-banner" i]
{ display:none !important; visibility:hidden !important; }
html, body { overflow:auto !important; }
"""

# JS run after the page loads.
CLEAN_JS = r"""
() => {
  // click common accept/close buttons
  const words = /^(setuju|terima|accept|accept all|i agree|agree|ok|oke|got it|tutup|close|nanti saja|lain kali|tidak|no thanks|×|x)$/i;
  for (const el of document.querySelectorAll('button, a[role=button], [class*="close" i]')) {
    const t = (el.innerText || el.getAttribute('aria-label') || '').trim();
    const r = el.getBoundingClientRect();
    if (r.width && r.height && words.test(t)) { try { el.click(); } catch (e) {} }
  }
  // hide fixed/sticky elements (sticky headers, pop-ups, floating ads)
  for (const el of document.querySelectorAll('body *')) {
    const s = getComputedStyle(el);
    if (s.position === 'fixed' || s.position === 'sticky') el.style.setProperty('display','none','important');
  }
  // empty ad boxes: text is only an ad label, or an ad slot with no content
  const adLabel = /^(advertisement|iklan|ads|sponsored|scroll to continue( with content)?|baca berita tanpa iklan\.?( gabung kompas\.com\+)?|\s)+$/i;
  const adName = /(^|[-_ ])(ad|ads|adv|advert|iklan|banner|gpt|dfp|parallax|billboard|leaderboard|skyscraper)([-_ 0-9]|$)/i;
  for (const el of document.querySelectorAll('body div, body aside, body section, body ins, body figure')) {
    if (el.closest('article h1, h1')) continue;
    const t = (el.innerText || '').replace(/\s+/g, ' ').trim();
    const name = (el.id || '') + ' ' + (typeof el.className === 'string' ? el.className : '');
    const hasMedia = el.querySelector('img[src]:not([src=""]), video, picture');
    const r = el.getBoundingClientRect();
    if ((t && adLabel.test(t) && !hasMedia) || (!t && !hasMedia && adName.test(name) && r.height > 40)) {
      let top = el;
      while (top.parentElement && top.parentElement !== document.body &&
             (top.parentElement.innerText || '').replace(/\s+/g, ' ').trim() === t &&
             !top.parentElement.querySelector('img[src], video')) top = top.parentElement;
      top.style.setProperty('display', 'none', 'important');
    }
  }
  document.documentElement.style.overflow = 'auto';
  document.body.style.overflow = 'auto';
}
"""

META_JS = r"""
() => {
  const m = n => { const e = document.querySelector(`meta[property="${n}"],meta[name="${n}"],meta[itemprop="${n}"]`); return e ? e.content : ''; };
  let date = m('article:published_time') || m('og:published_time') || m('datePublished') ||
             m('pubdate') || m('publishdate') || m('content_PublishedDate') || m('dtk:publishdate') || '';
  if (!date) {
    for (const s of document.querySelectorAll('script[type="application/ld+json"]')) {
      try {
        let d = JSON.parse(s.textContent); d = Array.isArray(d) ? d : (d['@graph'] || [d]);
        for (const x of d) if (x && x.datePublished) { date = x.datePublished; break; }
      } catch (e) {}
      if (date) break;
    }
  }
  if (!date) { const t = document.querySelector('time[datetime]'); if (t) date = t.getAttribute('datetime'); }
  const title = m('og:title') || document.title || '';
  const site = m('og:site_name') || '';
  // pick the h1 that best matches the article title (not a logo in the header)
  const norm = x => (x || '').toLowerCase().replace(/[^a-z0-9 ]/g, ' ').split(/\s+/).filter(w => w.length > 2);
  const tw = new Set(norm(title));
  let top = null, best = -1;
  for (const h of document.querySelectorAll('h1')) {
    const r = h.getBoundingClientRect();
    const txt = h.innerText.trim();
    if (!(r.width > 100 && r.height > 10 && txt.length > 15)) continue;
    const words = norm(txt);
    const score = words.filter(w => tw.has(w)).length + words.length / 100 - (h.closest('nav') ? 50 : 0);
    if (score > best) { best = score; top = r.top + window.scrollY; window.__klipH1 = h; }
  }
  return {date, title, site, h1Top: top, h1Text: (window.__klipH1 && window.__klipH1.innerText || '').slice(0, 200)};
}
"""


# Compact mode: box from the headline (h1) down to the main photo and its caption.
COMPACT_JS = r"""
(margin) => {
  const h1 = window.__klipH1;
  if (!h1) return null;
  const sy = window.scrollY, R = el => { const r = el.getBoundingClientRect(); return {l: r.left, t: r.top + sy, r: r.right, b: r.bottom + sy}; };
  const hb = R(h1);
  // main photo: the first large image below the headline
  let img = null;
  for (const im of document.querySelectorAll('img, picture, video, iframe[src*="youtube"]')) {
    const b = R(im), w = b.r - b.l, h = b.b - b.t;
    if (w >= 300 && h >= 150 && b.t >= hb.t && b.t - hb.b < 900 && getComputedStyle(im).visibility !== 'hidden') { img = im; break; }
  }
  let box = {...hb};
  if (img) {
    let ib = R(img);
    // headline wider than the article column (e.g. Kompas): wrap it to the photo's width
    if (hb.r > ib.r + 20) { h1.style.setProperty('max-width', (ib.r - hb.l) + 'px', 'important'); }
    const hb2 = R(h1); ib = R(img);
    let bottom = ib.b;
    const overlap = b => b.r > ib.l + 20 && b.l < ib.r - 20;
    // caption: figcaption, a "caption" element, or short text right below the photo
    const fig = img.closest('figure');
    if (fig) { const fb = R(fig); if (fb.b - ib.b < 150) bottom = Math.max(bottom, fb.b); }
    for (const c of document.querySelectorAll('figcaption, [class*="caption" i], [class*="keterangan" i], [class*="desc" i], p, span, div')) {
      const cb = R(c), t = (c.innerText || '').trim();
      if (t && t.length < 300 && cb.t >= ib.b - 4 && cb.t - ib.b < 40 && cb.b - cb.t < 90 && cb.b - cb.t > 8 && overlap(cb))
        bottom = Math.max(bottom, cb.b);
    }
    box = {l: Math.min(hb2.l, ib.l), t: hb2.t, r: Math.max(Math.min(hb2.r, ib.r + 20), ib.r), b: Math.min(bottom, ib.b + 150)};
  } else {
    box.b = hb.b + 500;
  }
  const W = document.documentElement.scrollWidth;
  const x = Math.max(0, box.l - margin), y = Math.max(0, box.t - margin);
  return {x, y, width: Math.min(W, box.r + margin) - x, height: box.b + margin - y};
}
"""

CANVAS_HTML = """<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;background:#fff;font-family:-apple-system,Helvetica,Arial,sans-serif}
.c{width:%(w)dpx;height:%(h)dpx;box-sizing:border-box;padding:%(pad)dpx;display:flex;flex-direction:column}
.m{flex:1;min-height:0;display:flex;align-items:flex-start;justify-content:center}
.m img{max-width:100%%;max-height:100%%;object-fit:contain}
.f{flex:none;margin-top:14px;padding-top:10px;border-top:1px solid #ddd;font-size:15px;color:#555;
   white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.f b{color:#111}
</style></head><body><div class="c"><div class="m"><img src="data:image/png;base64,%(img)s"></div>%(foot)s</div></body></html>"""


# Outlet logo for the top of the compact clipping.
LOGO_FIND_JS = r"""
() => {
  const sel = 'header img, header svg, nav img, [class*="logo" i] img, [class*="logo" i] svg, a[class*="logo" i], [class*="brand" i] img, [id*="logo" i] img, [id*="logo" i] svg, a[href="/"] img, a[href="/"] svg, a[href*="//www."] img, img[alt*="logo" i], img[src*="logo" i], img[class*="logo" i]';
  let best = null;
  for (const el of document.querySelectorAll(sel)) {
    const r = el.getBoundingClientRect();
    if (r.width < 60 || r.height < 18 || r.top > 280 || r.top < -2 || r.height > 130 || r.width > 460) continue;
    const s = getComputedStyle(el);
    if (s.visibility === 'hidden' || parseFloat(s.opacity) === 0) continue;
    const tag = ((el.getAttribute('src') || '') + ' ' + (el.getAttribute('alt') || '') + ' ' + (el.className && el.className.toString() || '') + ' ' + (el.closest('a') ? el.closest('a').href : '')).toLowerCase();
    if (/(banner|iklan|advert|\bads?\b|langganan|promo|sponsor|subscribe|berlangganan|koran)/.test(tag)) continue;
    // prefer the largest logo-like box near the top
    const score = r.width * r.height - r.top * 40;
    if (!best || score > best.score) best = {score, x: r.left, y: r.top + window.scrollY, w: r.width, h: r.height};
  }
  return best;
}
"""

USER_LOGOS = Path(os.environ.get("NEWS_CLIPPER_LOGOS") or Path.home() / "Library" / "Application Support" / "News Clipper" / "logos")
BUNDLED_LOGOS = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) / "logos"


SLDS = {"co", "or", "go", "ac", "sch", "web", "my", "net", "com", "org", "gov", "edu", "biz", "mil", "ne", "id"}
JAKARTA = timezone(timedelta(hours=7))


def is_shared_suffix(dom):
    """co.id, com.my, net.au, co.uk ...: endings many unrelated sites share."""
    parts = dom.split(".")
    return len(parts) < 2 or (len(parts) == 2 and parts[0] in SLDS)


def site_host(url_or_host):
    h = urlparse(url_or_host).netloc if "//" in url_or_host else url_or_host
    return h.lower().split(":")[0].removeprefix("www.")


def logo_domains(host):
    """news.republika.co.id -> news.republika.co.id, republika.co.id (never co.id)."""
    parts = site_host(host).split(".")
    return [d for d in (".".join(parts[i:]) for i in range(len(parts) - 1)) if not is_shared_suffix(d)]


def find_logo_file(host):
    """1) a logo you put in the logos folder, 2) a bundled logo, 3) one saved from an earlier run."""
    for folder in (USER_LOGOS, BUNDLED_LOGOS, USER_LOGOS / "auto"):
        for dom in logo_domains(host):
            for ext in ("png", "jpg", "jpeg", "webp", "svg"):
                f = folder / f"{dom}.{ext}"
                if f.is_file():
                    return f
    return None


def live_logo(page):
    """Screenshot the logo as the site draws it (with the header's own background), or None."""
    box = page.evaluate(LOGO_FIND_JS)
    if not box:
        return None
    pad = 12
    clip = {"x": max(0, box["x"] - pad), "y": max(0, box["y"] - pad), "width": box["w"] + 2 * pad, "height": box["h"] + 2 * pad}
    try:
        return page.screenshot(full_page=True, clip=clip)
    except Exception:
        return None


def logo_data_url(path):
    mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "webp": "image/webp", "svg": "image/svg+xml"}[path.suffix.lstrip(".").lower()]
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


CANVAS_LOGO_HTML = """<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;background:#fff;font-family:-apple-system,Helvetica,Arial,sans-serif}
.c{width:%(w)dpx;height:%(h)dpx;box-sizing:border-box;display:flex;flex-direction:column}
.l{flex:none;height:128px;display:flex;align-items:center;justify-content:center;border-bottom:1px solid #e3e3e3}
.l img{display:block;border-radius:6px;max-height:88px;max-width:400px}
.l span{font-weight:800;font-size:38px;color:#0a0a0a;letter-spacing:-.01em}
.m{flex:1;min-height:0;padding:26px 26px 0;display:flex;justify-content:center;align-items:flex-start}
.m img{max-width:100%%;max-height:100%%;object-fit:contain}
.f{flex:none;margin:14px 26px 0;padding:11px 0 20px;border-top:1px solid #ddd;font-size:15px;color:#555;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.f b{color:#111}
</style></head><body><div class="c"><div class="l">%(logo)s</div><div class="m"><img src="data:image/png;base64,%(img)s"></div>%(foot)s</div>
<script>
// Even out the logos: trim the empty margin, then scale to the same visual weight (area), within a width and height cap.
(async () => {
  const el = document.getElementById("logo");
  if (el) {
    try {
      await el.decode();
      const w = el.naturalWidth || 300, h = el.naturalHeight || 80;
      const c = document.createElement("canvas"); c.width = w; c.height = h;
      const x = c.getContext("2d", {willReadFrequently: true}); x.drawImage(el, 0, 0, w, h);
      const d = x.getImageData(0, 0, w, h).data;
      const px = (i) => [d[i], d[i+1], d[i+2], d[i+3]];
      let bg = px(0);
      if (bg[3] < 20) {
        // transparent background: a light (white) logo would vanish on white, so give it a dark box
        let lum = 0, n = 0;
        for (let i = 0; i < d.length; i += 16) if (d[i+3] > 120) { lum += (d[i] + d[i+1] + d[i+2]) / 3; n++; }
        bg = (n && lum / n > 215) ? [34, 34, 34, 255] : [255, 255, 255, 255];
      }
      const diff = (i) => { const a = d[i+3]; if (a < 20) return false; if (bg[0] === 34 && px(0)[3] < 20) return true; return Math.abs(d[i]-bg[0]) + Math.abs(d[i+1]-bg[1]) + Math.abs(d[i+2]-bg[2]) > 60; };
      let x0 = w, y0 = h, x1 = -1, y1 = -1;
      for (let yy = 0; yy < h; yy++) for (let xx = 0; xx < w; xx++) if (diff((yy*w+xx)*4)) { if (xx<x0) x0=xx; if (xx>x1) x1=xx; if (yy<y0) y0=yy; if (yy>y1) y1=yy; }
      if (x1 > x0 && y1 > y0) {
        const dark = (bg[0]+bg[1]+bg[2]) < 600 || bg[0] === 34;           // a coloured/dark logo box keeps a little of its own background
        const pad = dark ? Math.round(Math.min(w, h) * 0.12) : 0;
        const sx = Math.max(0, x0 - pad), sy = Math.max(0, y0 - pad), sw = Math.min(w, x1 + pad + 1) - sx, sh = Math.min(h, y1 + pad + 1) - sy;
        const o = document.createElement("canvas"); o.width = sw; o.height = sh;
        const ox = o.getContext("2d"); ox.fillStyle = dark ? `rgb(${bg[0]},${bg[1]},${bg[2]})` : "#fff"; ox.fillRect(0, 0, sw, sh); ox.drawImage(c, sx, sy, sw, sh, 0, 0, sw, sh);
        el.src = o.toDataURL("image/png"); await el.decode();
      }
      const tw = el.naturalWidth, th = el.naturalHeight;
      let k = Math.sqrt(%(area)d / (tw * th));            // same area for every logo
      k = Math.min(k, 400 / tw, 88 / th);                 // but never wider than 400px or taller than 88px
      el.style.width = Math.round(tw * k) + "px"; el.style.height = Math.round(th * k) + "px";
    } catch (e) {}
  }
  document.body.setAttribute("data-ready", "1");
})();
</script></body></html>"""


def slugify(text: str, maxlen: int = 60) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return (text[:maxlen].rstrip("-")) or "artikel"


def media_name(url: str) -> str:
    host = site_host(url).removeprefix("m.")
    for dom in sorted(MEDIA_NAMES, key=len, reverse=True):
        if host == dom or host.endswith("." + dom):
            return MEDIA_NAMES[dom]
    parts = host.split(".")
    if len(parts) >= 3 and is_shared_suffix(".".join(parts[-2:])):
        core = parts[-3]
    else:
        core = parts[-2] if len(parts) >= 2 else host
    return core.capitalize()


def unwrap_link(url: str) -> str:
    """Google Alerts / Google search / Facebook links wrap the real article link: use that one."""
    p = urlparse(url)
    host = p.netloc.lower()
    q = parse_qs(p.query)
    if ("google." in host and p.path == "/url") or ("facebook.com" in host and p.path.startswith("/l.php")):
        for k in ("url", "q", "u"):
            if q.get(k) and q[k][0].startswith("http"):
                return q[k][0]
    return url


def clean_title(title, site, media, host):
    """Drop a trailing " - Kompas.com" / "|Republika Online" only when that tail is the outlet's name, and the
    "- PAGE ALL" some sites add to the single-page version. Hyphens inside words ("Anak-anak") are never cut."""
    sep = r"\s*\|\s*|\s+[-–—:]\s+"
    title = re.sub(r"(" + sep + r")(page|halaman)\s*(all|semua|\d+)\s*$", "", title, flags=re.I).strip()
    parts = re.split(sep, title)
    if len(parts) < 2:
        return title
    tail = re.sub(r"[^a-z0-9]", "", parts[-1].lower())
    names = {re.sub(r"[^a-z0-9]", "", x.lower()) for x in (site, media, host, host.split(".")[0]) if x}
    if tail and any(tail == n or (len(n) >= 4 and (n in tail or tail in n)) for n in names):
        cut = list(re.finditer(sep, title))[-1].start()
        title = title[:cut].strip() or title
        title = re.sub(r"(" + sep + r")(page|halaman)\s*(all|semua|\d+)\s*$", "", title, flags=re.I).strip()
    return title


def csv_safe(v):
    """Stop spreadsheet apps from running a headline that starts with = + - @ as a formula."""
    return "'" + v if isinstance(v, str) and v[:1] in ("=", "+", "-", "@") else v


def parse_date(s: str):
    if not s:
        return None
    s = s.strip()
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S.%f%z", "%Y-%m-%dT%H:%M%z", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%Y/%m/%d %H:%M:%S"):
        try:
            dt = datetime.strptime(s.replace("Z", "+0000")[:32], fmt)
        except ValueError:
            continue
        if dt.tzinfo is not None:  # e.g. UTC "...Z": file it on the Jakarta calendar day
            dt = dt.astimezone(JAKARTA)
        return dt.date()
    m = re.search(r"(20\d\d)[-/](\d\d)[-/](\d\d)", s)
    return date(int(m[1]), int(m[2]), int(m[3])) if m else None


def date_from_url(url: str):
    m = re.search(r"/(20\d\d)/(\d\d)/(\d\d)/", url) or re.search(r"/(20\d\d)(\d\d)(\d\d)\d{6}-", url)
    try:
        return date(int(m[1]), int(m[2]), int(m[3])) if m else None
    except ValueError:
        return None


URL_RE = re.compile(r"https?://[^\s<>\"';,]+")


def read_links(path: Path):
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    links = []
    if path.suffix.lower() == ".csv":
        lines = text.splitlines()
        try:
            dialect = csv.Sniffer().sniff("\n".join(lines[:20]), delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel
        rows = list(csv.DictReader(lines, dialect=dialect))
        col = next((c for c in (rows[0].keys() if rows else []) if c and c.strip().lower() in ("url", "link", "tautan")), None)
        if col:
            for r in rows:
                m = URL_RE.search((r.get(col) or "").strip())
                if m:
                    links.append(m.group(0))
    if not links:  # plain text, or a CSV without a url column: take the first link on each line ("1. https://...", "- https://...")
        for line in text.splitlines():
            m = URL_RE.search(line)
            if m:
                links.append(m.group(0))
    links = [unwrap_link(u.rstrip(").]")) for u in links]
    seen, out = set(), []
    for u in links:
        if u not in seen:
            seen.add(u); out.append(u)
    return out


class ClipError(Exception):
    """A link that cannot be clipped: the reason goes into the CSV."""


def shoot(page, url, args, outdir: Path):
    target = all_page_url(url) if not args.no_all else url
    timed_out = False
    try:
        resp = page.goto(target, wait_until="domcontentloaded", timeout=45000)
        if target != url and (resp is None or resp.status >= 400):
            resp = page.goto(url, wait_until="domcontentloaded", timeout=45000)
    except PWTimeout:
        resp, timed_out = None, True  # still clip whatever has loaded, unless it is an empty page (checked below)
    if resp is not None and resp.status >= 400:
        raise ClipError(f"HTTP {resp.status} (page not found or not available)")
    try:
        page.wait_for_load_state("load", timeout=15000)
    except PWTimeout:
        pass
    final_url = page.url if page.url.startswith("http") else url  # after redirects (Google News, short links, m. sites)
    if timed_out and page.evaluate("(document.body ? document.body.innerText.trim().length : 0) < 300 && !document.querySelector('h1')"):
        raise ClipError("page did not load in time")
    page.add_style_tag(content=HIDE_CSS)
    page.wait_for_timeout(1500)
    logo_file = None
    logo_png = None
    if args.logo:
        logo_file = find_logo_file(final_url)
        if logo_file is None:
            logo_png = live_logo(page)  # the site's own header logo, before pop-ups and sticky bars are removed
            if logo_png:
                auto = USER_LOGOS / "auto"
                try:
                    auto.mkdir(parents=True, exist_ok=True)
                    logo_file = auto / f"{site_host(final_url)}.png"  # the full host, so unrelated sites never share one
                    logo_file.write_bytes(logo_png)
                except OSError:
                    logo_file = None
    page.evaluate(CLEAN_JS)
    # scroll down slowly so lazy-loaded images appear, then back to the top
    page.evaluate("""async () => { for (let y = 0; y < Math.min(document.body.scrollHeight, 6000); y += 800) { window.scrollTo({top: y, behavior: "instant"}); await new Promise(r => setTimeout(r, 150)); } window.scrollTo({top: 0, behavior: "instant"}); }""")
    page.wait_for_timeout(800)
    page.evaluate(CLEAN_JS)  # pop-ups that appear late

    meta = page.evaluate(META_JS)
    # a "page not found" page that was served with status 200, or whose status was lost because the page was slow
    if not meta.get("date") and re.search(r"(tidak ditemukan|not found|\b404\b|tidak tersedia|doesn.?t exist|tidak ada)", f"{meta.get('title') or ''} {meta.get('h1Text') or ''}", re.I):
        raise ClipError("looks like a 'page not found' page")
    d = parse_date(meta.get("date")) or date_from_url(final_url) or date_from_url(url)
    media = media_name(final_url)
    title = clean_title((meta.get("title") or "").strip(), meta.get("site") or "", media, site_host(final_url))

    # one folder per publish date; the outlet is in the file name. No date found: "undated", never today's date.
    folder = outdir / (d.isoformat() if d else "undated")
    folder.mkdir(parents=True, exist_ok=True)
    base = f"{d:%Y%m%d}_{slugify(media, 30)}_{slugify(title)}" if d else f"nodate_{slugify(media, 30)}_{slugify(title)}"
    png = folder / f"{base}.png"
    n = 2
    while png.exists() and not args.overwrite:
        png = folder / f"{base}-{n}.png"; n += 1

    if args.compact:
        box = page.evaluate(COMPACT_JS, 6)
        if box and box["width"] > 200 and box["height"] > 100:
            raw = page.screenshot(full_page=True, clip=box)
        else:  # no headline found: take the top of the page
            raw = page.screenshot(clip={"x": 0, "y": 0, "width": 1280, "height": 1000})
        foot = "" if args.no_label else (
            f'<div class="f"><b>{html.escape(media)}</b> &nbsp;·&nbsp; {d.strftime("%d-%m-%Y") if d else "no date"} &nbsp;·&nbsp; {html.escape(final_url)}</div>')
        canvas = page.context.browser.new_page(viewport={"width": args.width, "height": args.height}, device_scale_factor=1)
        try:
            if args.logo:
                logo_html = (f'<img id="logo" src="{logo_data_url(logo_file)}">' if logo_file else f"<span>{html.escape(media)}</span>")
                canvas.set_content(CANVAS_LOGO_HTML % {"w": args.width, "h": args.height, "logo": logo_html, "area": 11500,
                                                       "img": base64.b64encode(raw).decode(), "foot": foot})
                try:
                    canvas.wait_for_selector("body[data-ready]", timeout=15000)
                except PWTimeout:
                    pass  # the logo stays at its capped size
            else:
                canvas.set_content(CANVAS_HTML % {"w": args.width, "h": args.height, "pad": 24,
                                                  "img": base64.b64encode(raw).decode(), "foot": foot})
            canvas.wait_for_timeout(200)
            canvas.screenshot(path=str(png))
        finally:
            canvas.close()
        return finish(args, page, png, d, media, title)

    # page mode: fixed-size crop starting just above the headline (h1)
    y = max(0, int(meta["h1Top"]) - args.margin) if meta.get("h1Top") is not None else 0
    page_h = page.evaluate("Math.max(document.documentElement.scrollHeight, document.body.scrollHeight)")
    y = max(0, min(y, page_h - args.height))
    page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
    page.wait_for_timeout(300)
    page.screenshot(path=str(png), full_page=True,
                    clip={"x": 0, "y": y, "width": args.width, "height": args.height})

    return finish(args, page, png, d, media, title)


def finish(args, page, png, d, media, title):
    full = ""
    if args.full:
        fp = png.with_name(png.stem + "_full.png")
        page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
        page.screenshot(path=str(fp), full_page=True)
        full = str(fp.resolve())

    return {"published": "" if d is None else d.isoformat(), "outlet": media, "headline": title,
            "file": str(png.resolve()), "file_full": full}


def install_chromium():
    """No Google Chrome and no Chromium yet: download Chromium once with Playwright's own installer."""
    import subprocess
    from playwright._impl._driver import compute_driver_executable, get_driver_env
    drv = compute_driver_executable()
    cmd = list(drv) if isinstance(drv, (tuple, list)) else [str(drv)]
    print("Google Chrome not found, downloading Chromium (once)...", flush=True)
    subprocess.run([*map(str, cmd), "install", "chromium"], env=get_driver_env(), check=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Clipo (News Clipper): same-size screenshots of news articles from a list of links.")
    ap.add_argument("links", type=Path, help=".txt (one link per line) or .csv (url column)")
    ap.add_argument("--out", type=Path, default=HERE / "output", help="output folder (default: ./output)")
    ap.add_argument("--mode", choices=["logo", "compact", "page", "padat", "halaman"], default="logo",
                    help="logo = outlet logo + headline + main photo (default); compact = headline + main photo; page = page crop, 1280x1600")
    ap.add_argument("--width", type=int, help="image width (default: compact 1200, page 1280)")
    ap.add_argument("--height", type=int, help="image height (default: compact 1000, page 1600)")
    ap.add_argument("--no-label", action="store_true", help="compact mode: leave out the outlet/date/link line at the bottom")
    ap.add_argument("--margin", type=int, default=60, help="page mode: space above the headline (px)")
    ap.add_argument("--full", action="store_true", help="also save a screenshot of the whole article")
    ap.add_argument("--no-all", action="store_true", help="do not switch to the single-page version (?page=all)")
    ap.add_argument("--overwrite", action="store_true", help="overwrite files with the same name")
    ap.add_argument("--job-log", type=Path, help="also write this run's rows to this CSV (used by the web page)")
    ap.add_argument("--show", action="store_true", help="show the Chrome window")
    args = ap.parse_args(argv)
    args.mode = {"padat": "compact", "halaman": "page"}.get(args.mode, args.mode)  # Indonesian aliases
    args.logo = args.mode == "logo"
    args.compact = args.mode in ("logo", "compact")  # both crop the headline + main photo; "logo" adds the outlet logo on top
    args.width = args.width or (1200 if args.compact else 1280)
    args.height = args.height or ((1120 if args.logo else 1000) if args.compact else 1600)

    links = read_links(args.links)
    if not links:
        sys.exit(f"No links found in {args.links}")
    args.out.mkdir(parents=True, exist_ok=True)
    log_path = args.out / "clippings.csv"
    new_log = not log_path.exists()
    fields = ["captured", "link", "outlet", "published", "headline", "file", "file_full", "status"]

    print(f"{len(links)} links → {args.out}  ({args.width}x{args.height}, {args.mode})")
    ok = 0
    # utf-8-sig (with BOM) so Excel shows Indonesian punctuation correctly; the BOM goes only at the start of a new file
    with sync_playwright() as p, open(log_path, "a", newline="", encoding="utf-8-sig" if new_log else "utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        if new_log:
            w.writeheader()
        jfh = open(args.job_log, "w", newline="", encoding="utf-8-sig") if args.job_log else None
        jw = csv.DictWriter(jfh, fieldnames=fields) if jfh else None
        if jw:
            jw.writeheader(); jfh.flush()

        def write(row):
            row = {k: csv_safe(v) for k, v in row.items()}
            w.writerow(row); fh.flush()
            if jw:
                jw.writerow(row); jfh.flush()

        def launch():
            try:
                br = p.chromium.launch(channel="chrome", headless=not args.show)
            except Exception:
                try:
                    br = p.chromium.launch(headless=not args.show)
                except Exception:
                    install_chromium()
                    br = p.chromium.launch(headless=not args.show)
            c = br.new_context(
                viewport={"width": 1280, "height": 1600} if args.compact else {"width": args.width, "height": args.height},
                device_scale_factor=2 if args.compact else 1,
                locale="id-ID", timezone_id="Asia/Jakarta",
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
            )
            c.route("**/*", lambda r: r.abort() if AD_HOSTS.search(urlparse(r.request.url).netloc) else r.continue_())
            return br, c

        try:
            browser, ctx = launch()
        except Exception as e:  # no Chrome and Chromium could not be downloaded (offline?): every link gets a reason
            reason = f"failed: browser could not start ({str(e).splitlines()[0][:100]})"
            for url in links:
                write({"captured": datetime.now().strftime("%Y-%m-%d %H:%M"), "link": url, "outlet": media_name(url), "status": reason})
            print(reason)
            browser = None
        for i, url in enumerate(links if browser else [], 1):
            row = {"captured": datetime.now().strftime("%Y-%m-%d %H:%M"), "link": url}
            t0 = time.time()
            page = None
            try:
                if not browser.is_connected():  # Chrome crashed on an earlier link: start it again
                    browser, ctx = launch()
                page = ctx.new_page()
                row.update(shoot(page, url, args, args.out))
                row["status"] = "ok"; ok += 1
                print(f"[{i}/{len(links)}] ok      {row['outlet']:<16} {time.time()-t0:4.0f}s  {Path(row['file']).name}")
            except Exception as e:
                row.update({"outlet": media_name(unwrap_link(url)), "status": f"failed: {str(e).splitlines()[0][:150]}"})
                print(f"[{i}/{len(links)}] FAILED  {url}\n      {row['status']}")
            write(row)
            try:
                if page is not None:
                    page.close()
            except Exception:
                pass
        if browser is not None:
            try:
                browser.close()
            except Exception:
                pass
        if jfh:
            jfh.close()
    print(f"Done: {ok}/{len(links)} saved. Clipping list: {log_path}")


if __name__ == "__main__":
    main()
