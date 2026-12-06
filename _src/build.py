#!/usr/bin/env python3
"""Builds the static site into _site/ (or the folder given as the first argument).

All editable text lives in content/ (home page, case studies, tools, guides; edited with Pages CMS) and is read by
content.py. Interface labels are in i18n.py, layout and CSS here. Static files (assets/, share-v2.png) are copied from the repo root."""
import html, json, os, re, shutil
from data import *  # noqa: F401,F403  (ROOT, BASE, LINKEDIN, NOTION, CASES, EXPERIENCE, e, logo_tile ...)

HERE = os.path.dirname(os.path.abspath(__file__))
# IMAGES (coverage preview images by article URL) comes from the case files via data.py

ICONS = {  # simple geometric marks, one per service, drawn in currentColor
    "media": '<circle cx="36" cy="36" r="30" fill="none" stroke="currentColor" stroke-width="8"/><circle cx="36" cy="36" r="10" fill="currentColor"/>',
    "marcomm": '<circle cx="24" cy="36" r="20" fill="currentColor"/><circle cx="48" cy="36" r="20" fill="none" stroke="currentColor" stroke-width="8"/>',
    "story": '<path d="M6 66V36a30 30 0 0 1 60 0v30z" fill="currentColor"/>',
    "corp": '<rect x="6" y="6" width="26" height="26" fill="currentColor"/><rect x="40" y="40" width="26" height="26" fill="currentColor"/><circle cx="53" cy="19" r="13" fill="none" stroke="currentColor" stroke-width="7"/>',
    "event": '<path d="M36 4 68 66H4z" fill="currentColor"/>',
    "content": '<path d="M6 36a30 30 0 0 1 60 0z" fill="currentColor"/><path d="M66 42a30 30 0 0 1-60 0z" fill="none" stroke="currentColor" stroke-width="8"/>',
}

CSS = """\
/* Manrope, self-hosted (latin subset, SIL OFL: assets/fonts/manrope-OFL.txt) so pages make no request to Google Fonts */
@font-face { font-family:"Manrope"; font-style:normal; font-weight:400; font-display:swap; src:url("assets/fonts/manrope-latin-400-normal.woff2") format("woff2"); }
@font-face { font-family:"Manrope"; font-style:normal; font-weight:500; font-display:swap; src:url("assets/fonts/manrope-latin-500-normal.woff2") format("woff2"); }
@font-face { font-family:"Manrope"; font-style:normal; font-weight:600; font-display:swap; src:url("assets/fonts/manrope-latin-600-normal.woff2") format("woff2"); }
@font-face { font-family:"Manrope"; font-style:normal; font-weight:700; font-display:swap; src:url("assets/fonts/manrope-latin-700-normal.woff2") format("woff2"); }
@font-face { font-family:"Manrope"; font-style:normal; font-weight:800; font-display:swap; src:url("assets/fonts/manrope-latin-800-normal.woff2") format("woff2"); }
:root { --ink:#0a0a0a; --paper:#ffffff; --soft:#f4f2ee; --muted:#5f5f5b; --line:#e2dfd8; --accent:#14307a; --accent-d:#6cc4ff; --accent-hover:#94d6ff; --btn-ink:#0a0a0a;
  --dark:#0a0a0a; --dark-line:#2b2b2b; --dark-muted:#a9a9a4; --focus:#1a5cff; }
* { box-sizing:border-box; }
html { scroll-behavior:smooth; }
body { margin:0; background:var(--paper); color:var(--ink); font:17px/1.65 "Manrope", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif; -webkit-font-smoothing:antialiased; font-size-adjust:from-font; }
a { color:inherit; text-underline-offset:3px; }
:focus-visible { outline:3px solid var(--focus); outline-offset:3px; border-radius:4px; }
.dark :focus-visible { outline-color:#ffd24a; }
.skip { position:absolute; left:16px; top:-60px; background:var(--accent-d); color:var(--btn-ink); padding:8px 14px; border-radius:6px; z-index:20; font-weight:700; }
.skip:focus { top:12px; }
.wrap { width:min(1200px, 100% - 48px); margin-inline:auto; }

.dark { background:var(--dark); color:#fff; }
/* Header stays at the top while scrolling. Once the page is scrolled (assets/site.js adds .is-scrolled),
   it turns into a floating dark "pill" so the logo and menu stay in reach without covering the page. */
html { scroll-padding-top:96px; }
header.site { position:sticky; top:0; z-index:50; background:var(--dark); color:#fff; view-transition-name:site-header; transition:background-color .3s, padding .3s; }
header.site .wrap { display:flex; align-items:center; justify-content:space-between; gap:16px; flex-wrap:wrap; padding-block:22px; border:1px solid transparent; border-radius:999px; transition:width .35s cubic-bezier(.2,.7,.2,1), padding .35s cubic-bezier(.2,.7,.2,1), background-color .3s, border-color .3s, box-shadow .3s; }
header.site.is-scrolled { background:transparent; padding-top:12px; }
header.site.is-scrolled .wrap { width:min(980px, 100% - 32px); padding:10px 12px 10px 24px; background:rgba(14,14,14,.92); -webkit-backdrop-filter:saturate(1.4) blur(14px); backdrop-filter:saturate(1.4) blur(14px); border-color:#2b2b2b; box-shadow:0 10px 30px rgba(0,0,0,.22); }
@supports not ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))) { header.site.is-scrolled .wrap { background:#0e0e0e; } }
.brand { font-weight:800; font-size:20px; text-decoration:none; letter-spacing:-0.01em; display:inline-flex; align-items:center; gap:10px; }
.brand i { width:14px; height:14px; border-radius:50%; background:var(--accent-d); display:inline-block; }
/* Reading progress: once scrolled, the logo dot in the header becomes a ring that fills as you read (--read set by assets/site.js) */
header.site .brand i { width:20px; height:20px; margin:-3px; background:radial-gradient(circle, var(--accent-d) 0 7px, transparent 7.5px); transition:background .3s; }
header.site.is-scrolled .brand i { background:radial-gradient(circle, var(--accent-d) 0 4px, #0e0e0e 4.6px 6.4px, transparent 7px), conic-gradient(var(--accent-d) 0 calc(var(--read, 0) * 1%), #3a3a3a 0); }
nav ul { display:flex; flex-wrap:wrap; gap:8px 30px; list-style:none; margin:0; padding:0; }
nav a { text-decoration:none; font-size:16px; font-weight:600; color:#d8d8d3; }
nav a:hover, nav a[aria-current] { color:#fff; text-decoration:underline; text-decoration-color:var(--accent-d); text-decoration-thickness:2px; }

h1 { font-size:clamp(42px, 7vw, 96px); line-height:1.02; letter-spacing:-0.035em; font-weight:800; margin:0 0 28px; }
h2 { font-size:clamp(30px, 3.6vw, 46px); line-height:1.12; letter-spacing:-0.025em; font-weight:800; margin:0 0 28px; }
h3 { font-size:20px; line-height:1.3; margin:0 0 10px; font-weight:800; letter-spacing:-0.01em; }
p { margin:0 0 16px; }
.lead { font-size:clamp(18px, 2vw, 22px); color:var(--dark-muted); max-width:34em; }
.label { font-size:14px; font-weight:700; color:var(--muted); margin:0 0 14px; }
/* home hero: the name sits inside the H1 but keeps the look of the small label line above the heading */
h1 > .label { display:block; line-height:1.65; letter-spacing:normal; }

.btn { display:inline-block; padding:14px 26px; border-radius:999px; background:var(--accent-d); color:var(--btn-ink); text-decoration:none; font-weight:800; font-size:16px; border:2px solid var(--accent-d); transition:transform .15s, background .15s; }
.btn:hover { transform:translateY(-2px); background:var(--accent-hover); border-color:var(--accent-hover); }
.btn.ghost { background:transparent; color:#fff; border-color:#4a4a4a; }
.btn.ghost:hover { border-color:#fff; background:transparent; }
.actions { display:flex; gap:12px; flex-wrap:wrap; margin-top:36px; }

.hero { padding-block:clamp(40px, 6vw, 72px) clamp(48px, 6vw, 80px); }
.hero .wrap { display:grid; grid-template-columns:1.35fr 1fr; gap:48px; align-items:center; }
.hero-art { width:100%; max-width:380px; justify-self:end; }
.hero-art .blob { display:block; position:relative; aspect-ratio:1; border-radius:50%; background:var(--accent-d); overflow:hidden; }
.hero-art .blob img { position:absolute; left:50%; bottom:-2%; width:86%; height:auto; transform:translateX(-50%); }
/* soft dot texture and a blue glow behind the illustration, so the hero isn't a flat black block */
.hero { background:radial-gradient(520px 420px at 80% 48%, rgba(108,196,255,.18), transparent 70%), radial-gradient(rgba(255,255,255,.07) 1px, transparent 1.2px) 0 0 / 22px 22px; }
#marcomm { background:radial-gradient(640px 400px at 0% 100%, rgba(108,196,255,.14), transparent 70%), var(--dark); }
/* About: soft blue light behind the intro, and bold phrases get a blue highlighter stroke */
#about { background:radial-gradient(560px 420px at 8% 20%, rgba(108,196,255,.22), transparent 70%), radial-gradient(520px 380px at 96% 90%, rgba(20,48,122,.08), transparent 70%), var(--paper); }
#about .about strong { background:linear-gradient(transparent 58%, rgba(108,196,255,.45) 0); padding:0 2px; -webkit-box-decoration-break:clone; box-decoration-break:clone; }
/* From "What I do" down, sections fade into each other instead of meeting at hard edges */
#services { background:linear-gradient(var(--paper), var(--soft) 220px, #eaf3fb); }
#work { background:linear-gradient(#eaf3fb, var(--paper) 240px); }
#experience { background:linear-gradient(var(--paper), var(--soft) 220px); }
#writing { background:linear-gradient(var(--soft), var(--paper) 220px); }
/* Contact rises as a sheet with rounded top corners (no fade: white into navy turns grey); the black footer meets it at a straight edge */
#contact.talk { border-radius:48px 48px 0 0; }
#contact.talk.blue { background:radial-gradient(700px 380px at 90% 0%, rgba(108,196,255,.30), transparent 70%), var(--accent); box-shadow:0 -20px 50px rgba(20,48,122,.12); }
main:has(#contact.talk) + footer.site { border-top:0; }

/* client logo strip under the hero (content/clients.yml); scrolls slowly, pauses on hover or with the button */
.clients { background:var(--soft); border-bottom:1px solid var(--line); padding-block:22px; }
.clients .wrap { display:flex; align-items:center; gap:20px 36px; }
.clients-label { margin:0; flex:none; font-size:13px; font-weight:700; color:var(--muted); max-width:14em; line-height:1.35; }
.clients-view { flex:1; min-width:0; overflow:hidden; -webkit-mask-image:linear-gradient(90deg, transparent, #000 6%, #000 94%, transparent); mask-image:linear-gradient(90deg, transparent, #000 6%, #000 94%, transparent); }
.clients-track { display:flex; width:max-content; background:var(--soft); animation:clients-scroll var(--clients-dur, 40s) linear infinite; }
.clients-track ul { display:flex; align-items:center; gap:56px; list-style:none; margin:0; padding:0 28px; }
.clients-track img { display:block; height:32px; width:auto; max-width:none; object-fit:contain; filter:grayscale(1); mix-blend-mode:multiply; opacity:.72; transition:filter .25s, opacity .25s; }
.clients-track li:hover img { filter:none; opacity:1; }
.clients-view:hover .clients-track, .clients.paused .clients-track { animation-play-state:paused; }
@keyframes clients-scroll { to { transform:translateX(-50%); } }
.clients-toggle { flex:none; width:36px; height:36px; display:grid; place-items:center; border-radius:50%; border:1px solid var(--line); background:var(--paper); color:var(--ink); cursor:pointer; padding:0; }
.clients-toggle:hover { border-color:var(--ink); }
.clients-toggle svg { width:14px; height:14px; }
.clients-toggle .play, .clients.paused .clients-toggle .pause { display:none; }
.clients.paused .clients-toggle .play { display:block; }

section.block { padding-block:clamp(64px, 9vw, 112px); }
section.soft { background:var(--soft); }
.about { display:grid; grid-template-columns:1fr 1.3fr; gap:56px; }
.about p { font-size:18px; color:#2a2a28; }
.about .stats { grid-template-columns:1fr 1fr; gap:24px; margin-top:44px; padding-top:28px; }
.about .stats .stat b { font-size:clamp(48px, 5.4vw, 72px); }

.stats { display:grid; grid-template-columns:repeat(auto-fit, minmax(180px, 1fr)); gap:32px; margin-top:64px; padding-top:40px; border-top:2px solid var(--ink); }
.stat b { display:block; font-size:clamp(44px, 6vw, 80px); line-height:1; letter-spacing:-0.04em; font-weight:800; color:var(--accent); }
.dark .stat b { color:var(--accent-d); }
.stat span { display:block; margin-top:12px; font-size:15px; color:var(--muted); max-width:16em; }

.eng-chips { display:flex; flex-wrap:wrap; gap:10px; margin-top:20px; }
.eng-chips .chip { margin:0; }
.eng-chips .chip-all { background:var(--accent); color:#fff; }
.about-h { font-size:28px; margin:56px 0 20px; }
.about-profiles { display:flex; flex-wrap:wrap; gap:10px; margin:0; }
.about-profiles .chip { margin:0; }
.chip { display:inline-block; margin:6px 0 0; padding:6px 14px; border:2px solid var(--accent); color:var(--accent); border-radius:999px; font-size:14px; font-weight:800; text-decoration:none; }
a.chip:hover { background:var(--accent); color:#fff; }
.plain { margin:0 0 16px; padding-left:20px; font-size:18px; color:#2a2a28; }
.plain li { margin-bottom:6px; }
.marcomm { display:grid; grid-template-columns:1fr 1.15fr; gap:56px; align-items:center; }
.marcomm h2 { color:#fff; }
.mc-stats { display:grid; grid-template-columns:repeat(3, 1fr); gap:36px 24px; }
.mc-stats .stat b { font-size:clamp(36px, 4.4vw, 60px); }
.mc-stats .stat span { color:var(--dark-muted); }
.services { display:grid; grid-template-columns:repeat(3, 1fr); gap:56px 40px; }
.service svg { box-sizing:content-box; width:44px; height:44px; padding:14px; border-radius:16px; background:var(--paper); color:var(--accent); display:block; margin-bottom:22px; box-shadow:0 1px 0 var(--line), 0 6px 18px rgba(20,48,122,.08); transition:transform .25s cubic-bezier(.2,.7,.2,1), background-color .25s, color .25s; }
.service:hover svg { background:var(--accent-d); color:var(--btn-ink); transform:translateY(-3px) rotate(-4deg); }
.service p { font-size:16px; color:#3b3b38; }
.more { font-weight:800; font-size:15px; text-decoration:none; border-bottom:2px solid var(--accent); padding-bottom:2px; }
.more:hover { background:var(--accent); }

.cards { display:grid; grid-template-columns:repeat(3, 1fr); gap:32px; }
.card { display:flex; flex-direction:column; text-decoration:none; background:var(--paper); border:1px solid var(--line); border-radius:6px; overflow:hidden; transition:transform .18s, box-shadow .18s; }
.card:hover { transform:translateY(-4px); box-shadow:0 12px 28px rgba(0,0,0,.10); }
.card .body { padding:22px 24px 26px; display:flex; flex-direction:column; flex:1; }
.card .meta { color:var(--muted); font-size:14px; margin:0 0 6px; }
.card .name { font-size:22px; line-height:1.25; font-weight:800; letter-spacing:-0.015em; margin:0 0 8px; }
.card .teaser { color:#3b3b38; font-size:16px; margin:0 0 18px; }
.card .go { margin-top:auto; font-weight:800; font-size:15px; }
.card .go::after { content:" →"; color:var(--accent); }
.card.notion { background:var(--ink); color:#fff; border-color:var(--ink); }
.card.notion .meta, .card.notion .teaser { color:var(--dark-muted); }
.card.notion .body { justify-content:flex-end; min-height:260px; }
.card .meta, .card .name, .card .teaser, .card .go { display:block; }

.thumb { position:relative; aspect-ratio:16/10; background:var(--ink); overflow:hidden; display:block; }
.thumb .fb { position:absolute; inset:0; display:flex; align-items:flex-end; padding:16px 18px; color:var(--accent-d); font-weight:800; font-size:clamp(28px, 4vw, 44px); letter-spacing:-0.03em; line-height:1; }
.thumb img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; transition:transform .35s; }
.card:hover .thumb img, a.cov:hover .thumb img { transform:scale(1.03); }
.logo-thumb { aspect-ratio:16/10; display:grid; place-items:center; padding:14%; overflow:hidden; background:var(--soft); isolation:isolate; border-bottom:1px solid var(--line); }
.logo-thumb img { max-width:78%; max-height:62%; width:auto; height:auto; object-fit:contain; mix-blend-mode:multiply; transition:transform .3s; }
.logo-thumb .fb { font-weight:800; font-size:clamp(28px,4vw,44px); color:var(--accent); letter-spacing:-0.03em; }
.card:hover .logo-thumb img { transform:scale(1.04); }
.case-hero .logo-thumb { border:0; }
.logo-tile { position:absolute; left:14px; top:14px; z-index:2; display:flex; align-items:center; justify-content:center; width:112px; height:44px; background:#fff; border-radius:6px; padding:6px 10px; margin:0; }
.logo-tile img { position:static; max-width:100%; max-height:100%; object-fit:contain; transform:none !important; }

.rows { list-style:none; margin:0; padding:0; }
.rows li { display:grid; grid-template-columns:minmax(0,1.5fr) minmax(0,1.2fr) 200px; gap:8px 32px; padding-block:22px; border-bottom:1px solid var(--line); align-items:baseline; }
.rows li b { font-weight:800; letter-spacing:-0.01em; }
.rows li:first-child { border-top:2px solid var(--ink); }
.rows .when { color:var(--muted); font-variant-numeric:tabular-nums; text-align:right; }
.edu { color:var(--muted); margin-top:20px; }

.talk { padding-block:clamp(72px, 10vw, 128px); }
.muted-d { color:var(--dark-muted); margin-top:28px; font-size:16px; }
.muted-d a { color:#fff; }
.talk h2 { font-size:clamp(40px, 7vw, 88px); line-height:1.02; letter-spacing:-0.035em; margin-bottom:24px; }

footer.site { background:var(--dark); color:var(--dark-muted); border-top:1px solid var(--dark-line); padding-block:44px 56px; font-size:15px; }
footer.site .cols3 { display:grid; grid-template-columns:2fr 1fr 1fr; gap:32px; }
footer.site h4 { color:#fff; margin:0 0 12px; font-size:15px; }
footer.site ul { list-style:none; margin:0; padding:0; }
footer.site li { margin-bottom:8px; }
footer.site a { text-decoration:none; }
footer.site a:hover { color:#fff; text-decoration:underline; }
footer.site .note { font-size:13px; max-width:34em; }

.crumb { display:inline-block; color:var(--dark-muted); text-decoration:none; font-size:15px; font-weight:600; margin-bottom:28px; }
.crumb:hover { color:#fff; }
.case-hero { padding-block:24px clamp(48px, 7vw, 88px); }
.case-hero .wrap { display:grid; grid-template-columns:1.1fr 1fr; gap:48px; align-items:center; }
.case-hero h1 { font-size:clamp(36px, 5.4vw, 72px); }
.case-meta { display:flex; gap:32px; flex-wrap:wrap; color:var(--dark-muted); font-size:14px; margin:0; padding:0; list-style:none; }
.case-meta b { display:block; color:#fff; font-weight:700; font-size:16px; }
.cols { display:grid; grid-template-columns:repeat(3, 1fr); gap:48px; }
.cols h2 { font-size:28px; margin-bottom:18px; }
.cols p, .cols li { font-size:16px; color:#2a2a28; }
.cols ul { padding-left:20px; margin:16px 0 0; }
.cols li { margin-bottom:10px; }
.cov-grid { display:grid; grid-template-columns:repeat(4, 1fr); gap:24px; margin:0; padding:0; list-style:none; }
.cov { display:flex; flex-direction:column; text-decoration:none; height:100%; }
.cov .src { display:block; margin:14px 0 4px; color:var(--muted); font-size:14px; font-weight:700; }
.cov .hl { display:block; font-size:16px; line-height:1.4; font-weight:700; }
a.cov:hover .hl { text-decoration:underline; text-decoration-color:var(--accent); text-decoration-thickness:2px; }
.pager { display:flex; justify-content:space-between; gap:16px; flex-wrap:wrap; padding-block:40px; }
.pager a { text-decoration:none; font-weight:800; }
.pager small { display:block; color:var(--muted); font-weight:600; font-size:14px; }

.prose { max-width:720px; }
.prose h2 { font-size:28px; margin:44px 0 14px; }
.prose p, .prose li { font-size:18px; line-height:1.7; color:#2a2a28; }
.prose ul { padding-left:22px; margin:0 0 16px; }
.prose li { margin-bottom:8px; }
.takeaway { background:var(--soft); border-left:4px solid var(--accent); border-radius:0 10px 10px 0; padding:20px 24px; margin:0 0 8px; }
.takeaway b { display:block; font-size:14px; color:var(--accent); margin-bottom:6px; }
.takeaway p { margin:0; }
.faq h3 { font-size:19px; margin:26px 0 6px; }
.prose ol.steps { list-style:none; counter-reset:step; padding:0; margin:0 0 16px; }
.prose ol.steps li { counter-increment:step; position:relative; padding-left:48px; margin-bottom:18px; }
.prose ol.steps li::before { content:counter(step); position:absolute; left:0; top:2px; width:32px; height:32px; border-radius:50%; background:var(--ink); color:#fff; font-size:15px; font-weight:800; display:grid; place-items:center; }
.prose ol.steps b { display:block; }
.prose a { color:var(--accent); }
.prose code { overflow-wrap:anywhere; }
.tool-cta { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:16px 24px; background:var(--ink); color:#fff; border-radius:12px; padding:22px 24px; margin:28px 0 8px; }
.tool-cta p { color:var(--dark-muted); margin:4px 0 0; font-size:16px; line-height:1.5; }
.tool-cta b { font-size:18px; }
.tool-cta div { flex:1 1 280px; }
.prose .tool-cta a.btn { color:var(--btn-ink); }
.related { margin-top:44px; padding-top:8px; border-top:1px solid var(--line); }
.related h2 { font-size:24px; }
.guide-links { font-size:14px; font-weight:700; margin:-10px 0 22px; color:var(--muted); }
.guide-links a { color:var(--accent); }
.meta-line { color:var(--dark-muted); font-size:15px; margin:0; display:flex; align-items:center; gap:10px; flex-wrap:wrap; }
.avatar { border-radius:50%; object-fit:cover; display:block; flex:none; }
.wlist { list-style:none; margin:0; padding:0; }
.wlist li { border-top:2px solid var(--ink); }
.wlist li:last-child { border-bottom:1px solid var(--line); }
.wlist a { display:grid; grid-template-columns:1fr auto; gap:8px 32px; padding:26px 0; text-decoration:none; }
.wlist a:hover h3 { text-decoration:underline; text-decoration-color:var(--accent); text-decoration-thickness:2px; }
.wlist h3 { font-size:24px; margin:0 0 6px; letter-spacing:-0.015em; }
.wlist p { margin:0; color:#3b3b38; font-size:16px; }
.wlist .when { color:var(--muted); font-size:14px; white-space:nowrap; }
.tool-list { list-style:none; margin:0; padding:0; }
.tool-card .body { gap:0; }
.tool-card h2.name { font-size:24px; margin:0 0 8px; }
.tool-art { display:grid; place-items:center; aspect-ratio:16/9; background:var(--ink); overflow:hidden; }
.tool-icons { display:flex; gap:14px; }
.tool-icons svg { width:64px; height:64px; padding:16px; border-radius:50%; background:var(--accent-d); color:var(--btn-ink); transition:transform .25s; }
.tool-card:hover .tool-icons svg { transform:translateY(-3px); }
.tags { display:flex; flex-wrap:wrap; gap:6px; list-style:none; margin:0 0 22px; padding:0; }
.tags li { font-size:13px; font-weight:700; padding:3px 10px; border-radius:999px; background:var(--soft); color:#3b3b38; }
.tool-card .btn { align-self:flex-start; margin-top:auto; }
/* fill-in-the-blank contact sentence (fill_cta); sits on the blue band */
.talk.blue { background:var(--accent); color:#fff; }
.talk.blue :focus-visible { outline-color:#ffd24a; }
.talk .fill-label { font-size:13px; line-height:1.4; letter-spacing:.14em; text-transform:uppercase; font-weight:700; color:var(--accent-d); margin:0 0 24px; }
.fill-sentence { font-size:clamp(28px, 4.6vw, 56px); line-height:1.5; font-weight:700; letter-spacing:-0.025em; margin:0; max-width:1080px; }
.blank { font:inherit; font-weight:600; letter-spacing:inherit; line-height:1.15; color:#fff; background:transparent; border:0; border-bottom:3px solid var(--accent-d); border-radius:0; margin:0; padding:0 .05em; field-sizing:content; min-width:3ch; max-width:100%; vertical-align:baseline; }
.blank::placeholder { color:rgba(255,255,255,.62); opacity:1; }
select.blank { -webkit-appearance:none; appearance:none; cursor:pointer; padding-right:.75em; background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 12'%3E%3Cpath d='M2 2l8 8 8-8' fill='none' stroke='%236cc4ff' stroke-width='3'/%3E%3C/svg%3E") no-repeat right 0 center / .48em auto; }
select.blank option { color:var(--ink); background:#fff; font-size:17px; font-weight:500; }
.blank[aria-invalid="true"] { border-bottom-color:#ffd24a; }
.blank:focus-visible { outline:3px solid #ffd24a; outline-offset:4px; border-radius:2px; }
.fill-status { min-height:1.65em; margin:20px 0 0; font-size:16px; font-weight:700; color:#ffd24a; }
.fill-status.ok { color:#fff; }
.fill-actions { display:flex; flex-wrap:wrap; align-items:center; gap:14px 16px; margin-top:12px; }
button.btn { font:inherit; font-weight:800; font-size:16px; line-height:inherit; cursor:pointer; }
.talk.blue .btn.ghost { border-color:rgba(255,255,255,.5); }
.talk.blue .btn.ghost:hover { border-color:#fff; }
.fill-direct { margin:28px 0 0; font-size:16px; color:rgba(255,255,255,.8); }
.fill-direct a { color:#fff; font-weight:700; overflow-wrap:anywhere; }
.sr { position:absolute; width:1px; height:1px; overflow:hidden; clip:rect(0 0 0 0); white-space:nowrap; }
.tools-more { margin-top:64px; padding-top:28px; border-top:2px solid var(--ink); max-width:720px; }
.tools-more h2 { font-size:28px; margin-bottom:12px; }
.tools-more p { color:#3b3b38; }
.hd-right { display:flex; align-items:center; gap:28px; flex-wrap:wrap; }
.lang { display:flex; gap:4px; font-size:13px; font-weight:800; }
.lang a, .lang span { padding:5px 9px; border-radius:6px; text-decoration:none; }
.lang a { color:#a9a9a4; border:1px solid #3a3a3a; }
.lang a:hover { color:#fff; border-color:#fff; }
.lang span { background:#fff; color:#0a0a0a; border:1px solid #fff; }
.sources { margin-top:44px; padding-top:8px; border-top:1px solid var(--line); }
.sources h2 { font-size:24px; }
.sources li { font-size:16px; line-height:1.55; }
.sources a { color:var(--accent); }
@media (max-width: 960px) {
  .hero .wrap, .case-hero .wrap { grid-template-columns:1fr; }
  .hero-art { justify-self:start; max-width:220px; margin-top:8px; }
  .about, .cols, .marcomm { grid-template-columns:1fr; gap:32px; }
  .stats { grid-template-columns:1fr 1fr; }
  .services, .cards { grid-template-columns:1fr 1fr; }
  .cov-grid { grid-template-columns:1fr 1fr; }
  .rows li { grid-template-columns:1fr; gap:2px; }
  .rows .when { text-align:left; }
  .wlist a { grid-template-columns:1fr; }
  footer.site .cols3 { grid-template-columns:1fr 1fr; }
}
@media (max-width: 600px) {
  body { font-size:16px; }
  .services, .cards, .cov-grid { grid-template-columns:1fr; }
  .stats { grid-template-columns:1fr 1fr; }
  .mc-stats { grid-template-columns:1fr 1fr; gap:28px 16px; }
  .logo-thumb { aspect-ratio:16/9; }
  .service svg { width:36px; height:36px; padding:12px; margin-bottom:16px; }
  .clients .wrap { flex-wrap:wrap; gap:14px 12px; }
  .clients-label { max-width:none; flex:1; }
  .clients-view { order:3; flex-basis:100%; }
  header.site .wrap { gap:10px; padding-block:14px; }
  .hd-right { width:100%; justify-content:space-between; gap:12px; flex-wrap:nowrap; }
  nav ul { gap:4px 14px; }
  nav a { font-size:14px; }
  /* grow the tap area to 44px without moving anything */
  nav a, .crumb, .lang a, .clients-toggle { position:relative; }
  nav a::after, .crumb::after { content:""; position:absolute; inset:-13px -4px; }
  .lang a::after, .clients-toggle::after { content:""; position:absolute; inset:-6px -2px; }
  header.site.is-scrolled { padding-top:8px; }
  header.site.is-scrolled .wrap { width:calc(100% - 16px); border-radius:20px; padding:10px 14px; gap:6px; }
  html { scroll-padding-top:112px; }
  #services { background:linear-gradient(var(--paper), var(--soft) 140px, #eaf3fb); }
  #experience { background:linear-gradient(var(--paper), var(--soft) 140px); }
  #work { background:linear-gradient(#eaf3fb, var(--paper) 160px); }
  #writing { background:linear-gradient(var(--soft), var(--paper) 140px); }
  #contact.talk { border-radius:28px 28px 0 0; }
  .stats { gap:28px; }
  footer.site .cols3 { grid-template-columns:1fr; }
}
/* cards and services rise in gently as they scroll into view (CSS scroll-driven animation; browsers without it show them as-is).
   Uses `translate`, not `transform`, so the hover lift on cards still works. */
@supports (animation-timeline: view()) {
  @media (prefers-reduced-motion: no-preference) {
    .cards > .card, .services > .service, .stats .stat, .mc-stats .stat, .tool-list > li { animation:rise linear both; animation-timeline:view(); animation-range:entry 5% entry 55%; }
  }
}
@keyframes rise { from { opacity:0; translate:0 18px; } to { opacity:1; translate:0 0; } }
@media (prefers-reduced-motion: reduce) {
  * { transition:none !important; scroll-behavior:auto !important; }
  .clients-track { animation:none; }
  .clients-track ul[aria-hidden], .clients-toggle { display:none; }
}
/* cross-fade between pages in browsers that support it; skipped for people who prefer less motion */
@media (prefers-reduced-motion: no-preference) { @view-transition { navigation:auto; } }
"""

# Privacy-friendly traffic counter (GoatCounter): no cookies, no personal data.
# Dashboard: https://rizky-wicaksono.goatcounter.com
GOATCOUNTER = '<script data-goatcounter="https://rizky-wicaksono.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>\n'

# Preload the two weights most of the first screen uses (body text and headings); the rest load on demand.
def fonts(pre):
    return "".join(f'<link rel="preload" href="{pre}assets/fonts/manrope-latin-{w}-normal.woff2" as="font" type="font/woff2" crossorigin>\n' for w in (400, 800))

# Prefetch a same-site page when the visitor shows intent (hover or press), so the next page opens almost at once.
# Browsers without speculation rules ignore this.
SPECULATION = '''<script type="speculationrules">
{"prefetch": [{"where": {"href_matches": "/*"}, "eagerness": "moderate"}]}
</script>
'''


def img_for(url):
    """The article's own preview image (hotlinked, never copied), or None."""
    return (IMAGES.get(url) or {}).get("image") if url else None


def cover_of(c):
    for _src, _hl, url in c["coverage"]:
        i = img_for(url)
        if i:
            return i
    return None


MARKS = {"JAFF Market": "JM", "DAIKIN Indonesia": "DAIKIN", "PT DFI Retail Nusantara Tbk": "DFI", "Guardian Indonesia": "G",
         "PT CRIF Lembaga Informasi Keuangan (CLIK)": "CLIK", "Trinity Entertainment Group": "TEG", "CropLife Indonesia": "CLID"}


def initials(name):
    return MARKS.get(name, name[:2].upper())


def short(s):
    return s if len(s) <= 14 else s.split()[0]


def thumb(src, fallback, extra="", pre=""):
    if src and not src.startswith("http"):
        src = pre + src.lstrip("/")  # local image: assets/img/x.jpg (the CMS may write /assets/img/x.jpg)
    img = f'<img src="{e(src)}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">' if src else ""
    return f'<span class="thumb">{extra}<span class="fb" aria-hidden="true">{e(fallback)}</span>{img}</span>'


def img_size(path):
    """' width=".." height=".."' for a local image (repo-relative path), so the browser reserves its space before it loads."""
    import struct
    try:
        with open(os.path.join(SRC_ROOT, path), "rb") as f:
            b = f.read(65536)
    except OSError:
        return ""
    w = h = None
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", b[16:24])
    elif b[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(b):
            if b[i] != 0xFF:
                i += 1
                continue
            m = b[i + 1]
            if m in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                break
            i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    elif path.endswith(".svg"):
        t = b.decode("utf-8", "ignore")
        vb = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', t)
        if vb:
            w, h = round(float(vb.group(1))), round(float(vb.group(2)))
    return f' width="{w}" height="{h}"' if w and h else ""


def logo_thumb(c, pre="", radius="", eager=False):
    """Client logo, centred on a plain tile. Falls back to the client's initials when no logo file exists."""
    p = logo_path(c["slug"])
    st = f' style="{radius}"' if radius else ""
    if not p:
        return f'<span class="logo-thumb"{st}><span class="fb" aria-hidden="true">{e(initials(c["name"]))}</span></span>'
    lazy = '' if eager else ' loading="lazy"'
    return f'<span class="logo-thumb"{st}><img src="{pre}{p}" alt="{e(c["name"])} logo"{img_size(p)}{lazy}></span>'


# DESCS and TITLE_NAME (case page descriptions and short names) come from the case files via data.py


import posixpath
import re
from i18n import NAV, CHROME, MONTHS, HOME, CASE_ID, EXPERIENCE_ID, TOOLS
from content import load_articles

ARTICLES = load_articles()

LANGS = ("en", "id")


def rel_raw(cur, target):
    """Relative link from page `cur` (a public directory path such as /work/x/) to file `target` (+ optional #fragment)."""
    frag = ""
    if "#" in target:
        target, frag = target.split("#", 1)
        frag = "#" + frag
    cur_dir = cur if cur.endswith("/") else posixpath.dirname(cur)
    cur_dir = cur_dir.rstrip("/") or "/"
    r = posixpath.relpath(target, cur_dir)
    return r + frag


def rel(cur, target):
    """Like rel_raw, but a link to a folder's index.html points at the folder itself
    (guides/x/ instead of guides/x/index.html), so links match the canonical URL."""
    r = rel_raw(cur, target)
    path, sep, frag = r.partition("#")
    if path == "index.html":
        path = "./"
    elif path.endswith("/index.html"):
        path = path[: -len("index.html")]
    return path + sep + frag


def home_file(lang):
    return "/index.html" if lang == "en" else "/id/index.html"


def guides_file(lang):
    return "/guides/index.html" if lang == "en" else "/id/guides/index.html"


def tools_file(lang):
    return "/tools/index.html" if lang == "en" else "/id/tools/index.html"


def about_file(lang):
    return "/about/index.html" if lang == "en" else "/id/about/index.html"


def article_file(a, lang):
    base = "/guides" if lang == "en" else "/id/guides"
    return f"{base}/{a['slug'][lang]}/index.html"


def arts(lang, tool=None):
    """Articles that exist in this language; tool=False only PR guides, tool=True only tool how-tos."""
    return [a for a in ARTICLES if lang in a and (tool is None or bool(a.get("tool")) == tool)]


def hl(al, lang):
    return "" if al == lang else ' hreflang="en"'


def slug_article(slug):
    return next(a for a in ARTICLES if a["slug"]["en"] == slug)


def public(file):
    """Public URL of a built file: index.html becomes its folder."""
    return BASE + file[: -len("index.html")]


def dir_of(file):
    return file[: -len("index.html")]


def nice_date(iso, lang="en"):
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS[lang][int(m) - 1]} {y}"


def cur_attr(path, file):
    return ' aria-current="page"' if path == dir_of(file) else ""


def head(title, desc, path, extra="", pre=None, lang="en", alt=None, gsv=False):
    """path is the public folder path of the page. alt maps language -> built file for the translated pair."""
    C = CHROME[lang]
    N = NAV[lang]
    url = BASE + path
    pre = rel_raw(path, "/index.html")[: -len("index.html")] if pre is None else pre
    GSV = '<meta name="google-site-verification" content="tG3gmLb30_hhg8Ap8CPv2WYpMAD_VgxuqS5mDeFNg74">' if gsv else ""
    hreflang = ""
    locale_alt = ""
    if alt:
        hreflang = "".join(f'<link rel="alternate" hreflang="{l}" href="{public(f)}">\n' for l, f in alt.items())
        hreflang += f'<link rel="alternate" hreflang="x-default" href="{public(alt["en"])}">\n'
        other = "id" if lang == "en" else "en"
        locale_alt = f'<meta property="og:locale:alternate" content="{CHROME[other]["locale"]}">\n'
    # language switcher: pair if there is one, otherwise the other language's home page
    def target(l):
        if alt:
            return alt[l]
        return home_file(l)
    sw = []
    for l in LANGS:
        if l == lang:
            sw.append(f'<span lang="{l}" aria-current="true">{l.upper()}</span>')
        else:
            sw.append(f'<a lang="{l}" hreflang="{l}" href="{rel(path, target(l))}" aria-label="{"Bahasa Indonesia" if l == "id" else "English"}">{l.upper()}</a>')
    home = home_file(lang)
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
{hreflang}<meta name="author" content="Rizky Wicaksono">
{GSV}
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="Rizky Wicaksono">
<meta property="og:locale" content="{C['locale']}">
{locale_alt}<meta property="og:image" content="{BASE}/share-v2.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{BASE}/share-v2.png">
<meta name="theme-color" content="#0a0a0a">
<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
{fonts(pre)}<link rel="stylesheet" href="{pre}style.css">
<script src="{pre}assets/site.js" defer></script>
{SPECULATION}{extra}{GOATCOUNTER}</head>
<body>
<a class="skip" href="#main">{C['skip']}</a>
<header class="site"><div class="wrap">
  <a class="brand" href="{rel(path, home)}"><i aria-hidden="true"></i>Rizky Wicaksono</a>
  <div class="hd-right">
    <nav aria-label="Main"><ul>
      <li><a href="{rel(path, home + '#work')}">{N['work']}</a></li>
      <li><a href="{rel(path, tools_file(lang))}"{cur_attr(path, tools_file(lang))}>{N['tools']}</a></li>
      <li><a href="{rel(path, guides_file(lang))}"{cur_attr(path, guides_file(lang))}>{N['guides']}</a></li>
      <li><a href="{rel(path, home + '#contact')}">{N['contact']}</a></li>
    </ul></nav>
    <div class="lang" role="group" aria-label="Language">{''.join(sw)}</div>
  </div>
</div></header>
<main id="main">
<div class="dark">
"""


def foot(path, lang="en"):
    C = CHROME[lang]
    home = home_file(lang)
    return f"""<footer class="site"><div class="wrap">
  <div class="cols3">
    <div>
      <img class="avatar" src="{rel(path, '/assets/img/rizky-wicaksono.jpg')}" alt="Rizky Wicaksono" width="48" height="48" loading="lazy" style="width:48px;height:48px;margin-bottom:14px">
      <a class="brand" href="{rel(path, home)}" style="color:#fff"><i aria-hidden="true"></i>Rizky Wicaksono</a>
      <p style="margin-top:14px">{C['tag']}</p>
      <p class="note">{C['note']}</p>
    </div>
    <div><h4>{C['site']}</h4><ul>
      <li><a href="{rel(path, home + '#about')}">{C['about']}</a></li>
      <li><a href="{rel(path, home + '#work')}">{C['work']}</a></li>
      <li><a href="{rel(path, tools_file(lang))}">{C['tools']}</a></li>
      <li><a href="{rel(path, guides_file(lang))}">{C['guides']}</a></li>
      <li><a href="{rel(path, home + '#contact')}">{C['contact']}</a></li>
      <li><a href="{rel(path, about_file(lang))}">{C['profile']}</a></li></ul></div>
    <div><h4>{C['elsewhere']}</h4><ul>
      <li><a href="{LINKEDIN}" rel="me noopener">LinkedIn</a></li>
      <li><a href="mailto:rizky.wcaksono@gmail.com">{C['email']}</a></li></ul></div>
  </div>
  <p style="margin:28px 0 0"><small>&copy; 2026 Rizky Wicaksono</small></p>
</div></footer>
</body>
</html>
"""


JOBSTREET = "https://id.jobstreet.com/id/profiles/muhammadrizky-wicaksono-xftgbpzbbf"
PROFILES = [  # profile links on /about/, in display order
    ("LinkedIn", LINKEDIN), ("GitHub", "https://github.com/rizky-wicaksono"), ("Medium", "https://rizky-wicaksono.medium.com/"),
    ("Instagram", "https://www.instagram.com/rizkyow_"), ("Jobstreet", JOBSTREET), ("Notion", NOTION)]

PERSON = {
    "@context": "https://schema.org",
    "@graph": [
        {"@type": "WebSite", "@id": BASE + "/#website", "url": BASE + "/", "name": "Rizky Wicaksono", "inLanguage": ["en", "id"]},
        {"@type": "ProfilePage", "@id": BASE + "/#profilepage", "url": BASE + "/", "inLanguage": "en", "isPartOf": {"@id": BASE + "/#website"}, "mainEntity": {"@id": BASE + "/#person"}, "dateModified": "2026-11-25"},
        {"@type": "ProfilePage", "@id": BASE + "/id/#profilepage", "url": BASE + "/id/", "inLanguage": "id", "isPartOf": {"@id": BASE + "/#website"}, "mainEntity": {"@id": BASE + "/#person"}, "dateModified": "2026-11-25"},
        {"@type": "Person", "@id": BASE + "/#person", "name": "Rizky Wicaksono", "givenName": "Rizky", "familyName": "Wicaksono",
         "alternateName": ["Muhammad Rizky Wicaksono", "Rizky Wicaksono PR Consultant"],
         "jobTitle": "Public Relations Consultant",
         "image": BASE + "/assets/img/rizky-wicaksono.jpg",
         "worksFor": {"@type": "Organization", "name": "Image Dynamics PR"},
         "description": "Public Relations Consultant in Jakarta specialising in media relations, brand storytelling and integrated campaigns.",
         "url": BASE + "/", "address": {"@type": "PostalAddress", "addressLocality": "Jakarta", "addressCountry": "ID"},
         "alumniOf": {"@type": "CollegeOrUniversity", "name": "Universitas Sriwijaya"},
         "knowsAbout": ["Public Relations", "Media Relations", "Marketing Communications", "Corporate Communications", "Integrated Campaigns", "Integrated Marketing Communications", "Brand Storytelling", "Entertainment PR", "AI-assisted public relations"],
         "sameAs": [LINKEDIN, NOTION, "https://www.instagram.com/rizkyow_", "https://github.com/rizky-wicaksono", "https://rizky-wicaksono.medium.com/", JOBSTREET]},
    ],
}


def ld(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, indent=2, ensure_ascii=False) + "\n</script>\n"


def fill_cta(X, pre, sid="contact"):
    """Fill-in-the-blank contact sentence ("Hi, I'm [name]. I'd like to [intent] [topic]. Reach me at [email].").
    X is a `cta` block from the content files; the send button opens an email to EMAIL with the blanks filled in,
    the copy button copies the same message. Behaviour is in assets/fill-cta.js. Reusable on any page."""
    def control(key):
        fid = f"{sid}-{key}"
        if key in ("intent", "topic"):
            opts = "".join(f'<option>{e(o)}</option>' for o in X[key])
            return f'<label class="sr" for="{fid}">{e(X[key + "_label"])}</label><select class="blank" id="{fid}" name="{key}">{opts}</select>'
        typ = 'type="email" autocomplete="email" inputmode="email" spellcheck="false"' if key == "email" else 'type="text" autocomplete="name"'
        hint = X[key + "_hint"]
        return (f'<label class="sr" for="{fid}">{e(X[key + "_label"])}</label>'
                f'<input class="blank" id="{fid}" name="{key}" {typ} required placeholder="{e(hint)}" size="{len(hint) + 1}" aria-describedby="{sid}-status">')
    for k in ("[name]", "[intent]", "[topic]", "[email]"):
        if X["sentence"].count(k) != 1:
            raise SystemExit(f"content: the contact sentence must contain {k} exactly once: {X['sentence']!r}")
    for k in ("intent", "topic"):
        if not X.get(k):
            raise SystemExit(f"content: the contact sentence needs at least one {k} option")
    parts = re.split(r"\[(name|intent|topic|email)\]", X["sentence"])
    sentence = "".join(control(p) if i % 2 else e(p) for i, p in enumerate(parts))
    direct = (e(X["direct"]).replace("{address}", f'<a href="mailto:{EMAIL}">{EMAIL}</a>')
              .replace("{linkedin}", f'<a href="{LINKEDIN}" rel="me noopener">LinkedIn</a>'))
    msgs = {k: X[k].replace("{address}", EMAIL) for k in ("opening", "copied", "copy_failed", "name_error", "email_error", "email_invalid")}
    data = e(json.dumps({"to": EMAIL, "sentence": X["sentence"], "subject": X["subject"], **msgs}, ensure_ascii=False))
    return f"""<form class="fill-cta" action="mailto:{EMAIL}" method="post" enctype="text/plain" novalidate data-cta="{data}">
    <p class="fill-sentence">{sentence}</p>
    <p class="fill-status" id="{sid}-status" role="status" aria-live="polite"></p>
    <div class="fill-actions">
      <button class="btn" type="submit">{e(X['send'])} <span aria-hidden="true">→</span></button>
      <button class="btn ghost" type="button" data-copy hidden>{e(X['copy'])}</button>
    </div>
    <p class="fill-direct">{direct}</p>
  </form>
  <script src="{pre}assets/fill-cta.js" defer></script>"""


def clients_strip(lang, pre):
    """Slowly scrolling row of client logos under the home hero. The list is drawn twice so the loop is seamless;
    the copy is hidden from screen readers. Empty when content/clients.yml has no logos."""
    if not CLIENTS:
        return ""
    label = CLIENT_LABELS.get(lang) or CLIENT_LABELS.get("en") or ""
    def img(name, src, alt):
        size = img_size(src)
        style = ""
        m = re.search(r'width="(\d+)" height="(\d+)"', size)
        if m:  # give every logo about the same visual area, so wide wordmarks and square marks look equally weighted
            ratio = int(m.group(1)) / int(m.group(2))
            style = f' style="height:{min(40, max(22, round((3600 / ratio) ** 0.5)))}px"'
        return f'<li><img src="{pre}{e(src)}" alt="{e(alt)}"{size}{style} loading="lazy"></li>'
    items = "".join(img(name, src, name) for name, src in CLIENTS)
    copy = "".join(img(name, src, "") for name, src in CLIENTS)
    pause = "Jeda logo" if lang == "id" else "Pause logos"
    return f"""<section class="clients" aria-label="{e(label)}"><div class="wrap">
  <p class="clients-label" aria-hidden="true">{e(label)}</p>
  <div class="clients-view"><div class="clients-track" style="--clients-dur:{max(24, len(CLIENTS) * 5)}s">
    <ul>{items}</ul><ul aria-hidden="true">{copy}</ul>
  </div></div>
  <button class="clients-toggle" type="button" aria-pressed="false" aria-label="{pause}"><svg class="pause" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 2h3v10H3zM8 2h3v10H8z" fill="currentColor"/></svg><svg class="play" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1.5v11l9-5.5z" fill="currentColor"/></svg></button>
</div></section>
"""


def home(lang="en"):
    T = HOME[lang]
    C = CHROME[lang]
    cur = dir_of(home_file(lang))
    pre = rel_raw(cur, "/index.html")[: -len("index.html")]
    by_slug = {c["slug"]: c for c in CASES}
    link_case = lambda slug: rel(cur, f"/work/{slug}/index.html")
    services = "\n".join(
        f"""    <article class="service">
      <svg viewBox="0 0 72 72" aria-hidden="true">{ICONS[k]}</svg>
      <h3>{e(t)}</h3>
      <p>{e(d)}</p>
      <a class="more" href="{link_case(s)}">{T['see']}{e(by_slug[s]['name'])}</a>
    </article>""" for k, t, d, s in T["services"])
    cards = []
    for c in CASES:
        x = CASE_ID[c["slug"]] if lang == "id" else {"industry": c["industry"], "year": c["year"], "teaser": c["teaser"]}
        cards.append(f"""      <a class="card" href="{link_case(c['slug'])}">
        {logo_thumb(c, pre)}
        <span class="body"><span class="meta">{e(x['industry'])} · {e(x['year'])}</span><span class="name">{e(c['name'])}</span><span class="teaser">{e(x['teaser'])}</span><span class="go">{T['case_go']}</span></span>
      </a>""")
    n = T["notion_card"]
    cards.append(f"""      <a class="card notion" href="{NOTION}" rel="noopener">
        <span class="body"><span class="meta">{n[0]}</span><span class="name">{n[1]}</span><span class="teaser">{n[2]}</span><span class="go">{n[3]}</span></span>
      </a>""")
    wlist = "\n".join(
        f'    <li><a href="{rel(cur, article_file(a, lang))}"><div><h3>{e(a[lang]["title"])}</h3><p>{e(a[lang]["desc"])}</p></div><span class="when">{a[lang]["minutes"]} {C["min"]}</span></a></li>'
        for a in arts(lang, tool=False)[:3])  # newest three; the rest are on the Guides page
    exp = EXPERIENCE if lang == "en" else EXPERIENCE_ID
    rows = "\n".join(f'      <li><b>{e(r)}</b><span style="color:var(--muted)">{e(w)}</span><span class="when">{e(d)}</span></li>' for r, w, d in exp)
    mc = "\n".join(f'    <div class="stat"><b>{b}</b><span>{l}</span></div>' for b, l in T["mc_stats"])
    work_note = f'\n  <p class="muted" style="margin:-12px 0 28px;color:var(--muted)">{T["work_note"]}</p>' if T["work_note"] else ""
    eng_p = "\n".join(f"      <p>{p}</p>" for p in T["eng_p"])
    eng_tools = "\n".join(
        f'        <a class="chip" href="{BASE}{t["url"]}">{e(t["name"])}</a>'
        for slug in HOME_TOOLS for t in TOOLS if t["slug"] == slug)
    eng_li = "\n".join(f"        <li>{x}</li>" for x in T["eng_list"])
    about_p = "\n".join(f"      <p>{p}</p>" for p in T["about_p"])
    if T.get("cta"):  # fill-in-the-blank contact sentence on the blue band
        talk = f"""<section class="talk blue" id="contact"><div class="wrap">
  <h2 class="fill-label">{T['talk_h2']}</h2>
  {fill_cta(T['cta'], pre)}
</div></section>"""
    else:
        talk = f"""<section class="talk dark" id="contact"><div class="wrap">
  <h2>{T['talk_h2']}</h2>
  <p class="lead">{T['talk_lead']}</p>
  <div class="actions">
    <a class="btn" href="{LINKEDIN}" rel="me noopener">{T['talk_li']}</a>
    <a class="btn ghost" href="mailto:rizky.wcaksono@gmail.com">{T['talk_mail']}</a>
  </div>
</div></section>"""
    hero = f"""<section class="hero"><div class="wrap">
  <div>
    <h1><span class="label">Rizky Wicaksono<span class="sr">, </span></span>{T['h1']}</h1>
    <p class="lead">{T['lead']}</p>
    <div class="actions">
      <a class="btn" href="#contact">{T['btn_cta']}</a>
      <a class="btn ghost" href="#work">{T['btn_work']}</a>
    </div>
  </div>
  <div class="hero-art"><span class="blob"><img src="{pre}assets/hero-peep.svg" alt="{T['hero_alt']}"{img_size("assets/hero-peep.svg")}></span></div>
</div></section>
</div>
"""
    body = f"""
<section class="block" id="about"><div class="wrap">
  <div class="about">
    <div><p class="label">{T['about_label']}</p><h2><span aria-hidden="true">👋</span> {T['about_h2']}</h2>
      <div class="stats">
          <div class="stat"><b>{T['stat_years_value']}</b><span>{T['stat_years']}</span></div>
          <div class="stat"><b>{T['stat_clients_value']}</b><span>{T['stat_clients']}</span></div>
        </div>
    </div>
    <div>
{about_p}
      <p><a class="more" href="{rel(cur, about_file(lang))}">{T['about_more']}</a></p>
    </div>
  </div>
</div></section>

<section class="block dark" id="marcomm"><div class="wrap marcomm">
  <div>
    <p class="label" style="color:var(--dark-muted)">{T['mc_label']}</p>
    <h2>{T['mc_h2']}</h2>
    <p class="lead">{T['mc_lead']}</p>
    <div class="actions"><a class="btn" href="{link_case('jaff-market')}">{T['mc_btn']}</a></div>
  </div>
  <div class="mc-stats">
{mc}
  </div>
</div></section>

<section class="block" id="work"><div class="wrap">
  <h2>{T['work_h2']}</h2>{work_note}
  <div class="cards">
{chr(10).join(cards)}
  </div>
</div></section>

<section class="block soft" id="services"><div class="wrap">
  <h2>{T['services_h2']}</h2>
  <div class="services">
{services}
  </div>
</div></section>

<section class="block" id="engineering"><div class="wrap">
  <div class="about">
    <div>
      <p class="label">{T['eng_label']}</p>
      <h2>{T['eng_h2']}</h2>
      <div class="eng-chips">
{eng_tools}
        <a class="chip chip-all" href="{rel(cur, tools_file(lang))}">{T['eng_chip']} →</a>
      </div>
    </div>
    <div>
{eng_p}
      <ul class="plain">
{eng_li}
      </ul>
      <p>{T['eng_end']}</p>
    </div>
  </div>
</div></section>

<section class="block" id="writing"><div class="wrap">
  <h2>{T['guides_h2']}</h2>
  <ul class="wlist">
{wlist}
  </ul>
  <p style="margin-top:24px"><a class="more" href="{rel(cur, guides_file(lang))}">{T['guides_all']}</a></p>
</div></section>

{talk}
</main>
"""
    extra = ld(PERSON)
    alt = {"en": home_file("en"), "id": home_file("id")}
    return head(T["title"], T["desc"], cur, extra, None, lang, alt, gsv=(lang == "en")) + hero + clients_strip(lang, pre) + body + foot(cur, lang)


def case(i):
    c = CASES[i]
    prev_c = CASES[i - 1] if i > 0 else None
    next_c = CASES[i + 1] if i < len(CASES) - 1 else None
    pre = "../../"
    cover_html = logo_thumb(c, pre, "border-radius:6px;", eager=True)
    stats = ""
    if c["stats"]:
        stats = '<section class="block" style="padding-block:56px 0"><div class="wrap"><div class="stats" style="margin-top:0">' + "".join(
            f'<div class="stat"><b>{e(n)}</b><span>{e(l)}</span></div>' for n, l in c["stats"]) + "</div></div></section>\n"
    bullets = "".join(f"<li>{e(b)}</li>" for b in c["bullets"])
    cov = []
    for src, hl, url in c["coverage"]:
        s = f'<span class="src">{e(src)}</span>' if src else ""
        t = thumb(img_for(url), short(src) if src else initials(c["name"]), pre=pre)
        inner = f'{t}{s}<span class="hl">{e(hl)}</span>'
        cov.append(f'<li><a class="cov" href="{e(url)}" rel="noopener">{inner}</a></li>' if url else f'<li><span class="cov">{inner}</span></li>')
    pager = '<div class="wrap pager">'
    pager += (f'<a href="../{prev_c["slug"]}/"><small>Previous</small>← {e(prev_c["name"])}</a>' if prev_c else '<span></span>')
    pager += (f'<a href="../{next_c["slug"]}/" style="text-align:right"><small>Next</small>{e(next_c["name"])} →</a>' if next_c else '<a href="../../#work" style="text-align:right"><small>Back</small>All selected work →</a>')
    pager += "</div>"
    top = f"""<section class="case-hero"><div class="wrap">
  <div>
    <a class="crumb" href="../../#work">← Selected work</a>
    <h1>{e(c['name'])}</h1>
    <ul class="case-meta">
      <li><b>{e(c['industry'])}</b>Industry</li>
      <li><b>{e(c['year'])}</b>Year</li>
      <li><b>{e(c['role'])}</b>Scope</li>
    </ul>
  </div>
  {cover_html}
</div></section>
</div>
"""
    body = f"""{stats}<section class="block" style="padding-block:72px"><div class="wrap cols">
  <div><h2>Background</h2><p>{e(c['background'])}</p></div>
  <div><h2>Challenge</h2><p>{e(c['challenge'])}</p></div>
  <div><h2>Result</h2><p>{e(c['result'])}</p><ul>{bullets}</ul></div>
</div></section>

<section class="block soft" style="padding-block:72px"><div class="wrap">
  <h2>Featured coverage</h2>
  <ul class="cov-grid">
    {chr(10).join(cov)}
  </ul>
</div></section>
{pager}
</main>
"""
    nm = TITLE_NAME.get(c["slug"], c["name"])
    title = f"{nm} case study | Rizky Wicaksono"
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Rizky Wicaksono", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Selected work", "item": BASE + "/#work"},
        {"@type": "ListItem", "position": 3, "name": nm, "item": BASE + f"/work/{c['slug']}/"}]}
    path = f"/work/{c['slug']}/"
    return head(title, DESCS[c["slug"]], path, ld(crumbs), None, "en", None) + top + body + foot(path, "en")


def guides_index(lang="en"):
    C = CHROME[lang]
    cur = dir_of(guides_file(lang))
    items = "\n".join(
        f'    <li><a href="{rel(cur, article_file(a, lang))}"><div><h3>{e(a[lang]["title"])}</h3><p>{e(a[lang]["desc"])}</p></div><span class="when">{nice_date(a[lang]["date"], lang)} · {a[lang]["minutes"]} {C["min"]}</span></a></li>'
        for a in arts(lang, tool=False))
    tool_items = "\n".join(
        f'    <li><a href="{rel(cur, article_file(a, al))}"{hl(al, lang)}><div><h3>{e(a[al]["title"])}{C["en_only"] if al != lang else ""}</h3><p>{e(a[al]["desc"])}</p></div><span class="when">{nice_date(a[al]["date"], lang)} · {a[al]["minutes"]} {C["min"]}</span></a></li>'
        for a in ARTICLES if a.get("tool") for al in [lang if lang in a else "en"])
    top = f"""<section class="case-hero"><div class="wrap" style="grid-template-columns:1fr">
  <div>
    <a class="crumb" href="{rel(cur, home_file(lang))}">{C['home']}</a>
    <h1>{C['bc_guides']}</h1>
    <p class="lead">{C['guides_lead']}</p>
  </div>
</div></section>
</div>
"""
    body = f"""<section class="block"><div class="wrap">
  <ul class="wlist">
{items}
  </ul>
  <h2 style="margin-top:72px">{C['tool_guides_h']}</h2>
  <p style="color:#3b3b38;max-width:720px">{C['tool_guides_lead']}</p>
  <ul class="wlist">
{tool_items}
  </ul>
</div></section>
</main>
"""
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Rizky Wicaksono", "item": public(home_file(lang))},
        {"@type": "ListItem", "position": 2, "name": C["bc_guides"], "item": public(guides_file(lang))}]}
    alt = {"en": guides_file("en"), "id": guides_file("id")}
    return head(C["guides_title"], C["guides_desc"], cur, ld(crumbs), None, lang, alt) + top + body + foot(cur, lang)


HOME_TOOLS = ["file-shrinker", "news-clipper", "qr-code-generator", "metadata-cleaner"]  # shown on the home page; Meeting Minutes is left out until it is ready
TOOL_ICONS = {  # 24px line icons, drawn in currentColor
    "pdf": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M9 14h6M9 17.5h4"/>',
    "video": '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="m10 9 5 3-5 3z"/>',
    "audio": '<path d="M6.5 9v6M10 5v14M13.5 8v8M17 10.5v3"/>',
    "notes": '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8h6M9 12h6M9 16h3"/>',
    "check": '<path d="M4 12.5 9 17.5 20 6.5"/>',
    "qr": '<rect x="3.5" y="3.5" width="6" height="6" rx="1"/><rect x="14.5" y="3.5" width="6" height="6" rx="1"/><rect x="3.5" y="14.5" width="6" height="6" rx="1"/><path d="M14.5 14.5h2.5v2.5M20.5 14.5v.01M14.5 20.5h.01M17.5 20.5h3v-3"/>',
    "print": '<path d="M7 8V3.5h10V8"/><rect x="3.5" y="8" width="17" height="8.5" rx="2"/><path d="M7 14h10v6.5H7z"/>',
    "doc": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M9 13h6M9 16.5h6"/>',
    "eraser": '<path d="m7 21-4.3-4.3a1.5 1.5 0 0 1 0-2.1L13.4 3.9a1.5 1.5 0 0 1 2.1 0l4.6 4.6a1.5 1.5 0 0 1 0 2.1L10 21z"/><path d="M21 21H7M8.5 8.5l7 7"/>',
    "news": '<path d="M5 4h11a1 1 0 0 1 1 1v14a1.5 1.5 0 0 0 3 0V9h-3"/><path d="M5 4v15a1.5 1.5 0 0 0 1.5 1.5H18.5"/><path d="M8 8h6M8 11.5h6M8 15h4"/>',
    "camera": '<path d="M4 8a2 2 0 0 1 2-2h2l1.5-2h5L16 6h2a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2z"/><circle cx="12" cy="12.5" r="3.5"/>',
}


def tools_index(lang="en"):
    C = CHROME[lang]
    cur = dir_of(tools_file(lang))
    cards = []
    for t in TOOLS:
        icons = "".join(f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{TOOL_ICONS[k]}</svg>' for k in t["icons"])
        tags = "".join(f"<li>{e(x)}</li>" for x in t["tags"][lang])
        glinks = ""
        if t.get("guides"):
            parts = []
            for label, slug in t["guides"]:
                ga = slug_article(slug)
                gl = lang if lang in ga else "en"
                parts.append(f'<a href="{rel(cur, article_file(ga, gl))}"{hl(gl, lang)}>{e(label)}<span class="sr"> guide{C["en_only"] if gl != lang else ""}</span></a>')
            glinks = f'<p class="guide-links">{C["tool_guides_label"]}: ' + " · ".join(parts) + "</p>"
        cards.append(f"""    <li class="card tool-card">
      <span class="tool-art" aria-hidden="true"><span class="tool-icons">{icons}</span></span>
      <span class="body">
        <span class="meta">{e(t['kinds'][lang])}</span>
        <h2 class="name">{e(t['name'])}</h2>
        <span class="teaser">{e(t['desc'][lang])}</span>
        <ul class="tags">{tags}</ul>
        {glinks}
        <a class="btn" href="{BASE}{t['url']}">{C['tool_open']}<span class="sr"> {e(t['name'])}</span></a>
      </span>
    </li>""")
    top = f"""<section class="case-hero"><div class="wrap" style="grid-template-columns:1fr">
  <div>
    <a class="crumb" href="{rel(cur, home_file(lang))}">{C['home']}</a>
    <h1>{C['bc_tools']}</h1>
    <p class="lead">{C['tools_lead']}</p>
  </div>
</div></section>
</div>
"""
    body = f"""<section class="block"><div class="wrap">
  <ul class="cards tool-list">
{chr(10).join(cards)}
  </ul>
  <div class="tools-more">
    <h2>{C['tools_more_h']}</h2>
    <p>{C['tools_more_p']}</p>
    <p><a class="more" href="{rel(cur, home_file(lang) + '#engineering')}">{C['tools_why']}</a></p>
  </div>
</div></section>
</main>
"""
    ldobj = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": C["tools_title"], "url": public(tools_file(lang)), "inLanguage": lang,
         "isPartOf": {"@id": BASE + "/#website"}, "author": {"@id": BASE + "/#person"},
         "hasPart": [{"@type": "WebApplication", "name": t["name"], "url": BASE + t["url"], "description": t["desc"][lang],
                      "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any (web browser)",
                      "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                      "author": {"@id": BASE + "/#person"}} for t in TOOLS]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Rizky Wicaksono", "item": public(home_file(lang))},
            {"@type": "ListItem", "position": 2, "name": C["bc_tools"], "item": public(tools_file(lang))}]}]}
    alt = {"en": tools_file("en"), "id": tools_file("id")}
    return head(C["tools_title"], C["tools_desc"], cur, ld(ldobj), None, lang, alt) + top + body + foot(cur, lang)


def article(a, lang="en"):
    X = a[lang]
    C = CHROME[lang]
    cur = dir_of(article_file(a, lang))
    group = arts(lang, tool=bool(a.get("tool")))
    i = group.index(a)
    prev_a = group[i - 1] if i > 0 else None
    next_a = group[i + 1] if i < len(group) - 1 else None
    secs = "\n".join(f"<h2>{e(h)}</h2>\n{body_html}" for h, body_html in X["sections"])
    T = X.get("tool") if a.get("tool") else None
    howto = None
    if T:
        cta = f"""<div class="tool-cta"><div><b>{e(T['name'])}</b><p>{e(T['pitch'])}</p></div><a class="btn" href="{e(T['url'])}">{C['try_tool']}</a></div>"""
        secs = cta + "\n" + secs
    if X.get("steps"):
        sh, steps = X["steps"]
        lis = "\n".join(f"<li><b>{e(n)}</b>{t}</li>" for n, t in steps)
        secs += f'\n<h2 id="steps">{e(sh)}</h2>\n<ol class="steps">\n{lis}\n</ol>'
        howto = {"@type": "HowTo", "name": sh, "inLanguage": lang,
                 "tool": [{"@type": "HowToTool", "name": T["name"]}] if T else [],
                 "step": [{"@type": "HowToStep", "position": k + 1, "name": n, "text": re.sub(r"<[^>]+>", "", t),
                           "url": public(article_file(a, lang)) + "#steps"} for k, (n, t) in enumerate(steps)]}
    secs += "".join(f"\n<h2>{e(h)}</h2>\n{body_html}" for h, body_html in X.get("after_steps", []))
    if T:
        secs += "\n" + cta
    related = ""
    if T:
        others = [o for o in group if o is not a]
        related = f'<div class="related"><h2>{C["related"]}</h2>\n<ul>\n' + "\n".join(
            f'<li><a href="{rel(cur, article_file(o, lang))}">{e(o[lang]["title"])}</a></li>' for o in others) + "\n</ul></div>"
    faq = "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(ans)}</p>" for q, ans in X["faq"])
    src_items = []
    for title, url in X["sources"]:
        txt = e(title)
        src_items.append(f'<li><a href="{e(url)}" rel="noopener">{txt}</a></li>' if url else f"<li>{txt}</li>")
    sources = f'<div class="sources"><h2>{C["sources"]}</h2>\n<ul>\n' + "\n".join(src_items) + "\n</ul></div>"
    pager = '<div class="wrap pager">'
    pager += (f'<a href="{rel(cur, article_file(prev_a, lang))}"><small>{C["prev"]}</small>← {e(prev_a[lang]["title"])}</a>' if prev_a else "<span></span>")
    pager += (f'<a href="{rel(cur, article_file(next_a, lang))}" style="text-align:right"><small>{C["next"]}</small>{e(next_a[lang]["title"])} →</a>' if next_a else f'<a href="{rel(cur, guides_file(lang))}" style="text-align:right"><small>{C["back"]}</small>{C["all_guides"]}</a>')
    pager += "</div>"
    top = f"""<section class="case-hero"><div class="wrap" style="grid-template-columns:1fr">
  <div style="max-width:860px">
    <a class="crumb" href="{rel(cur, guides_file(lang))}">{C['back_guides']}</a>
    <h1 style="font-size:clamp(32px,4.6vw,60px)">{e(X["title"])}</h1>
    <p class="meta-line"><img class="avatar" src="{rel(cur, '/assets/img/rizky-wicaksono.jpg')}" alt="Rizky Wicaksono" width="28" height="28" style="width:28px;height:28px"><span>{C['byline']} · {nice_date(X["date"], lang)} · {X["minutes"]} {C["min"]}</span></p>
  </div>
</div></section>
</div>
"""
    body = f"""<article class="block" style="padding-block:56px 40px"><div class="wrap"><div class="prose">
<div class="takeaway"><b>{C['in_short']}</b><p>{e(X["summary"])}</p></div>
{secs}
<div class="faq"><h2>{C['faq']}</h2>
{faq}
</div>
{related}
{sources}
<p style="margin-top:40px"><a class="btn" href="{rel(cur, home_file(lang) + '#contact')}" style="color:var(--btn-ink)">{C['cta']}</a></p>
</div></div></article>
{pager}
</main>
"""
    ldobj = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": X["title"], "description": X["desc"], "inLanguage": lang,
         "datePublished": X["date"], "dateModified": X["date"],
         "author": {"@id": BASE + "/#person"}, "mainEntityOfPage": public(article_file(a, lang))},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Rizky Wicaksono", "item": public(home_file(lang))},
            {"@type": "ListItem", "position": 2, "name": C["bc_guides"], "item": public(guides_file(lang))},
            {"@type": "ListItem", "position": 3, "name": X["title"], "item": public(article_file(a, lang))}]},
        {"@type": "FAQPage", "inLanguage": lang, "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in X["faq"]]}]}
    if howto:
        ldobj["@graph"].append(howto)
    alt = {"en": article_file(a, "en"), "id": article_file(a, "id")} if all(l in a for l in LANGS) else None
    return head(f"{a['short'][lang]} | Rizky Wicaksono", X["desc"], cur, ld(ldobj), None, lang, alt) + top + body + foot(cur, lang)


def about(lang="en"):
    """Entity page: who Rizky Wicaksono is, in a few sentences, plus the profiles elsewhere that belong to the same person.
    Linked only from the footer. Reuses facts from the home page; the Person node is the same #person as on the home page."""
    C = CHROME[lang]
    cur = dir_of(about_file(lang))
    summary = "\n".join(f"<p>{p}</p>" for p in C["about_p"])
    links = "\n".join(f'<a class="chip" href="{url}" rel="me noopener">{name}</a>' for name, url in PROFILES)
    exp_rows = "\n".join(f'  <li><b>{e(r)}</b><span style="color:var(--muted)">{e(w)}</span><span class="when">{e(d)}</span></li>' for r, w, d in (EXPERIENCE if lang == "en" else EXPERIENCE_ID))
    top = f"""<section class="case-hero"><div class="wrap" style="grid-template-columns:1fr">
  <div>
    <a class="crumb" href="{rel(cur, home_file(lang))}">{C['home']}</a>
    <h1>Rizky Wicaksono</h1>
    <p class="lead">{C['about_lead']}</p>
  </div>
</div></section>
</div>
"""
    body = f"""<section class="block"><div class="wrap">
<div class="prose">
{summary}
</div>
<h2 class="about-h">{HOME[lang]['exp_h2']}</h2>
<ul class="rows">
{exp_rows}
</ul>
<p class="edu">{HOME[lang]['edu']}</p>
<h2 class="about-h">{C['profiles_h']}</h2>
<p class="about-profiles">{links}</p>
</div></section>
</main>
"""
    page = public(about_file(lang))
    ldobj = {"@context": "https://schema.org", "@graph": [
        {"@type": "ProfilePage", "@id": page + "#profilepage", "url": page, "name": C["about_title"], "inLanguage": lang,
         "isPartOf": {"@id": BASE + "/#website"}, "mainEntity": {"@id": BASE + "/#person"}, "dateModified": "2026-11-29"},
        next(n for n in PERSON["@graph"] if n["@type"] == "Person"),
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Rizky Wicaksono", "item": public(home_file(lang))},
            {"@type": "ListItem", "position": 2, "name": C["profile"], "item": page}]}]}
    alt = {"en": about_file("en"), "id": about_file("id")}
    return head(C["about_title"], C["about_desc"], cur, ld(ldobj), None, lang, alt) + top + body + foot(cur, lang)


def redirect_page(target_file):
    url = public(target_file)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Moved</title>
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={url}">
<meta name="robots" content="noindex">
</head><body><p>This page has moved to <a href="{url}">{url}</a>.</p></body></html>
"""


# relative links written by hand in guide bodies (../x/index.html) point at the folder instead, like rel() does
CLEAN_LINK = re.compile(r'href="((?:\.\./)*[\w./-]*/)index\.html(?=["#])')


def write(path, text):
    if path.endswith(".html"):
        text = CLEAN_LINK.sub(r'href="\1', text)
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


# ---- build everything
if ROOT != SRC_ROOT:  # a fresh output folder: start clean, then copy the static files
    if os.path.isdir(ROOT):
        shutil.rmtree(ROOT)
    os.makedirs(ROOT)
    for name in STATIC:
        src = os.path.join(SRC_ROOT, name)
        (shutil.copytree if os.path.isdir(src) else shutil.copy2)(src, os.path.join(ROOT, name))
write("style.css", CSS)
write("index.html", home("en"))
write("id/index.html", home("id"))
for i, c in enumerate(CASES):
    write(f"work/{c['slug']}/index.html", case(i))
for lang in LANGS:
    write(guides_file(lang).lstrip("/"), guides_index(lang))
    write(tools_file(lang).lstrip("/"), tools_index(lang))
    write(about_file(lang).lstrip("/"), about(lang))
    for a in arts(lang):
        write(article_file(a, lang).lstrip("/"), article(a, lang))
# the first version of the guides lived under /writing/: keep those addresses working
write("writing/index.html", redirect_page(guides_file("en")))
for a in arts("en", tool=False):
    write(f"writing/{a['slug']['en']}/index.html", redirect_page(article_file(a, "en")))

pairs = [(home_file("en"), home_file("id")), (tools_file("en"), tools_file("id")), (guides_file("en"), guides_file("id")), (about_file("en"), about_file("id"))] + [(article_file(a, "en"), article_file(a, "id")) for a in ARTICLES if all(l in a for l in LANGS)]
single = [f"/work/{c['slug']}/index.html" for c in CASES] + [article_file(a, l) for a in ARTICLES if not all(x in a for x in LANGS) for l in LANGS if l in a]
# tools that live in this repo (a folder copied by STATIC, e.g. /meeting-minutes/) get their own sitemap entry
# (File Shrinker is its own repo, but it is served on this domain, so it belongs in this sitemap too)
single += [t["url"] + "index.html" for t in TOOLS if t["url"].startswith("/")]
# lastmod only where we know it: an article's own date, and for the guide and home pages the newest article.
# Google ignores lastmod when every page carries the same made-up date, so other pages leave it out.
LASTMOD = {}
for a in ARTICLES:
    for l in LANGS:
        if l in a:
            LASTMOD[article_file(a, l)] = a[l].get("updated") or a[l]["date"]
for l in LANGS:
    newest = max((a[l].get("updated") or a[l]["date"] for a in arts(l)), default=None)
    if newest:
        LASTMOD[guides_file(l)] = LASTMOD[home_file(l)] = newest
def url_entry(file, alt=None):
    s = f"  <url><loc>{public(file)}</loc>" + (f"<lastmod>{LASTMOD[file]}</lastmod>" if file in LASTMOD else "")
    if alt:
        for l, f in alt.items():
            s += f'<xhtml:link rel="alternate" hreflang="{l}" href="{public(f)}"/>'
        s += f'<xhtml:link rel="alternate" hreflang="x-default" href="{public(alt["en"])}"/>'
    return s + "</url>\n"
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
for en_f, id_f in pairs:
    alt = {"en": en_f, "id": id_f}
    sm += url_entry(en_f, alt) + url_entry(id_f, alt)
for f in single:
    sm += url_entry(f)
sm += "</urlset>\n"
write("sitemap.xml", sm)
write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
write("favicon.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#0a0a0a"/><circle cx="32" cy="32" r="14" fill="#6cc4ff"/></svg>\n')
print("built", len(pairs) * 2 + len(single), "pages plus redirects")
