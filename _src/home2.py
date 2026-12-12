"""The home page (hero with the ID badge, big picture, About, JAFF numbers, Selected work, tools, guides, contact, footer).

Text comes from content/home/<lang>.yml, content/cases, content/tools.yml, content/clients.yml and the guides; the look is
assets/home.css and the behaviour is assets/home.js. The drawings are in _src/home_art.py.
render(lang, env) gets the namespace of build.py (its helpers and data) so this file does not import build.py back.
"""
import html, json, os, re

import home_art as ART

e = html.escape

# Written once in code because they are screen-reader labels, not text people see.
ARIA = {
    "en": {"main": "Main", "badge": "ID badge of Rizky Wicaksono. Drag to swing it anywhere on the page header, click or press Enter to flip it.",
           "wave": "Wave back", "prev": "Previous guides", "next": "Next guides", "lang": "Language", "photo": "Rizky Wicaksono"},
    "id": {"main": "Utama", "badge": "Kartu ID Rizky Wicaksono. Seret untuk mengayunkannya di mana saja pada bagian atas halaman, klik atau tekan Enter untuk membaliknya.",
           "wave": "Balas lambaian", "prev": "Panduan sebelumnya", "next": "Panduan berikutnya", "lang": "Bahasa", "photo": "Rizky Wicaksono"},
}
LOCALE = {"en": "en-GB", "id": "id-ID"}
FEATURED_ABOVE = set()  # cases with their own home section that are left out of Selected work (none: JAFF Market shows in both)


def count_attrs(text):
    """'8.5M' -> data-count=8.5 data-suffix=M; '8,5 jt' -> data-count=8.5 data-suffix=' jt' data-dc=','."""
    m = re.match(r"^(\d+(?:[.,]\d+)?)(.*)$", text.strip())
    if not m:
        return "", e(text)
    num = m.group(1)
    dc = ' data-dc=","' if "," in num else ""
    return f' data-count="{num.replace(",", ".")}" data-suffix="{e(m.group(2))}"{dc}', e(text)


def stat_cells(rows):
    out = []
    for big, label in rows:
        attrs, shown = count_attrs(big)
        out.append(f'<div><b{attrs}>{shown}</b><span class="l">{e(label)}</span></div>')
    return "".join(out)


def wall(T, pre, env):
    """Photo wall behind the manifesto: the photos listed in `wall` in the home file, else drawn placeholders."""
    photos = [p for p in (T["wall"] or []) if p]
    names = list(ART.WALL_ICONS)
    heights = [300, 380, 260, 340, 290, 360, 310, 330, 270, 350, 300, 320]
    items = [(names[i % len(names)], heights[i % 12]) for i in range(16)]
    cl = ["h1", "h2", "h3", "h4"]

    def tile(i):
        n, h = items[i]
        if photos:
            src = photos[i % len(photos)].lstrip("/")
            return f'<div class="wph photo {cl[i % 4]}" style="height:{h}px"><img src="{pre}{e(src)}" alt="" loading="lazy" decoding="async"></div>'
        return (f'<div class="wph {cl[i % 4]}" style="height:{h}px"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width=".9" '
                f'stroke-linecap="round" stroke-linejoin="round">{ART.WALL_ICONS[n]}</svg></div>')

    def col(ix, k):
        return f'<div class="col" style="--k:{k}">{"".join(tile(i) for i in ix)}</div>'
    return col([0, 1, 2, 3], -260) + col([4, 5, 6, 7], 200) + col([8, 9, 10, 11], -330) + col([12, 13, 14, 15], 240)


def clients(lang, pre, env):
    CLIENTS, CLIENT_LABELS, img_size = env["CLIENTS"], env["CLIENT_LABELS"], env["img_size"]
    if not CLIENTS:
        return ""
    label = CLIENT_LABELS.get(lang) or CLIENT_LABELS.get("en") or ""

    def img(name, src, alt):
        size = img_size(src)
        m = re.search(r'width="(\d+)" height="(\d+)"', size)
        ratio = int(m.group(1)) / int(m.group(2)) if m else 1.0
        h = min(30, max(17, round((2150 / ratio) ** 0.5)))  # every logo gets about the same visual weight
        return f'<li><img src="{pre}{e(src)}" alt="{e(alt)}"{size} style="height:{h}px" loading="lazy"></li>'
    items = "".join(img(n, s, n) for n, s in CLIENTS)
    copy = "".join(img(n, s, "") for n, s in CLIENTS)
    pause = "Jeda logo" if lang == "id" else "Pause logos"
    return f"""<section class="clients" id="clients" aria-label="{e(label)}"><div class="wrap"><p class="clients-label" aria-hidden="true">{e(label)}</p>
<div class="clients-view"><div class="clients-track" style="--clients-dur:{max(24, len(CLIENTS) * 5)}s"><ul>{items}</ul><ul aria-hidden="true">{copy}</ul></div></div>
<button class="clients-toggle" type="button" aria-pressed="false" aria-label="{pause}"><svg class="pause" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 2h3v10H3zM8 2h3v10H8z" fill="currentColor"/></svg><svg class="play" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 2l9 5-9 5z" fill="currentColor"/></svg></button>
</div></section>"""


def case_logo(c, pre, env):
    """Logo on the card. A file named <slug>-t.(svg|png|webp) (transparent version for the light card tile) wins over the normal logo."""
    root = env["SRC_ROOT"]
    for ext in ("svg", "png", "webp", "jpg"):
        p = f"assets/logos/{c['slug']}-t.{ext}"
        if os.path.exists(os.path.join(root, p)):
            return f'<div class="lg"><img src="{pre}{p}" alt="" loading="lazy" decoding="async"></div>'
    p = env["logo_path"](c["slug"])
    if p:
        return f'<div class="lg"><img src="{pre}{p}" alt="" loading="lazy" decoding="async"></div>'
    return f'<div class="lg nl" aria-hidden="true">{e(env["initials"](c["name"]))}</div>'


def tools_cards(lang, T, env):
    TOOLS, BASE, HOME_TOOLS = env["TOOLS"], env["BASE"], env["HOME_TOOLS"]
    order = {s: i for i, s in enumerate(HOME_TOOLS)}
    tools = sorted(TOOLS, key=lambda t: order.get(t["slug"], 99))
    txt = {"scan": e(T["h_scan"]), "author": e(T["h_author"]), "company": e(T["h_company"]), "history": e(T["h_history"]), "removed": e(T["h_removed"])}
    out = []
    for i, t in enumerate(tools):
        m = re.match(r"^(.*?)\s*\((.*)\)\s*$", t["name"])
        brand, func = (m.group(1), m.group(2)) if m else (t["name"], t["kinds"][lang])
        icon = ART.TOOL_ICON.get(t["slug"], ART.TOOL_ICON["file-shrinker"])
        pv = ART.TOOL_PREVIEW.get(t["slug"], "")
        for k, v in txt.items():
            pv = pv.replace("{" + k + "}", v)
        line = t["tagline"].get(lang) or t["desc"][lang]
        out.append(f'<a class="tc" href="{e(t["url"])}"><i class="ti t{i % 5}">{icon}</i>{pv}'
                   f'<div class="tm"><div><b>{e(brand)}</b><span>{e(func)}</span></div></div><em>{e(line)}</em></a>')
    return "".join(out)


def guide_cards(lang, T, cur, env):
    arts, rel, article_file = env["arts"], env["rel"], env["article_file"]
    pre = env["rel_raw"](cur, "/index.html")[: -len("index.html")]
    names = list(ART.GUIDE_ART)
    picks = list(reversed(arts(lang)))  # every guide (PR guides and tool how-tos), newest first
    out = []
    for i, a in enumerate(picks):
        x = a[lang]
        cv = x.get("cover") or {}
        title = cv.get("title") or a["short"][lang]
        if cv.get("image"):
            art = f'<img class="cimg" src="{pre}{e(cv["image"].lstrip("/"))}" alt="" loading="lazy" decoding="async">'
        else:
            art = f'<i class="art">{ART.GUIDE_ART.get(cv.get("art") or "", ART.GUIDE_ART[names[i % len(names)]])}</i>'
        meta = T["h_guide_meta"].replace("{n}", str(x["minutes"]))
        out.append(f'<a class="gc c{i % 5}" href="{rel(cur, article_file(a, lang))}"><div class="gcv v{i % 4}">{art}<span>{e(title)}</span></div>'
                   f'<small>{e(meta)}</small><h3>{e(x["title"])}</h3></a>')
    return "".join(out)


def contact_form(T, pre, env):
    """The existing fill-in-the-blank form (assets/fill-cta.js), dressed for the home page."""
    f = env["fill_cta"](T["cta"], pre, nowrap=True)
    f = f.replace('<form class="fill-cta"', '<form class="fill-cta fill rvl"', 1)
    f = f.replace('class="fill-sentence"', 'class="sent"').replace('class="fill-direct"', 'class="direct"')
    f = f.replace('class="fill-actions"', 'class="actions"')
    return f


def render(lang, env):
    T, C, N = env["HOME"][lang], env["CHROME"][lang], env["NAV"][lang]
    A = ARIA[lang]
    rel, rel_raw, dir_of = env["rel"], env["rel_raw"], env["dir_of"]
    home_file, tools_file, guides_file, about_file = env["home_file"], env["tools_file"], env["guides_file"], env["about_file"]
    BASE, LINKEDIN, EMAIL, NOTION = env["BASE"], env["LINKEDIN"], env["EMAIL"], env["NOTION"]
    CASES, CASE_ID, TOOLS = env["CASES"], env["CASE_ID"], env["TOOLS"]
    cur = dir_of(home_file(lang))
    pre = rel_raw(cur, "/index.html")[: -len("index.html")]
    link_case = lambda slug: rel(cur, f"/work/{slug}/index.html")

    # numbers
    years_attrs, years_shown = count_attrs(T["stat_years_value"])
    cl_attrs, cl_shown = count_attrs(T["stat_clients_value"])
    nums = (f'<div><b{years_attrs}>{years_shown}</b><span>{e(T["stat_years"])}</span></div>'
            f'<div><b{cl_attrs}>{cl_shown}</b><span>{e(T["stat_clients"])}</span></div>')
    jaff = stat_cells(T["mc_stats"])

    # selected work
    cards = []
    for c in CASES:
        if c["slug"] in FEATURED_ABOVE:
            continue
        x = CASE_ID[c["slug"]] if lang == "id" else {"industry": c["industry"], "year": c["year"], "teaser": c["teaser"]}
        cards.append(f'<a class="pj" href="{link_case(c["slug"])}">{case_logo(c, pre, env)}<div class="tx"><small>{e(x["industry"])} · {e(x["year"])}</small>'
                     f'<b>{e(c["name"])}</b></div><em>{e(x["teaser"])}</em><span class="go">{e(T["case_go"])} →</span></a>')

    words = T["h_words"] or []
    other = "id" if lang == "en" else "en"
    alt = {"en": home_file("en"), "id": home_file("id")}
    sw = (f'<a class="on" lang="{lang}" href="{rel(cur, alt[lang])}" aria-current="true">{lang.upper()}</a>'
          f'<a lang="{other}" hreflang="{other}" href="{rel(cur, alt[other])}" aria-label="{"Bahasa Indonesia" if other == "id" else "English"}">{other.upper()}</a>')
    # Tools and PR Guides go to their pages; data-spy keeps the highlight on that section while it is on screen
    nav_items = [("#work", N["work"], ""), (rel(cur, tools_file(lang)), N["tools"], "eng"), (rel(cur, guides_file(lang)), N["guides"], "guides"), ("#contact", N["contact"], "")]
    island = "".join(f'<li><a href="{h}"{f" data-spy={chr(34)}{sp}{chr(34)}" if sp else ""}>{e(l)}</a></li>' for h, l, sp in nav_items)
    top_nav = (f'<li><a href="#work">{e(N["work"])}</a></li><li><a href="{rel(cur, tools_file(lang))}">{e(N["tools"])}</a></li>'
               f'<li><a href="{rel(cur, guides_file(lang))}">{e(N["guides"])}</a></li><li><a href="#contact">{e(N["contact"])}</a></li>')

    first = f"""<nav class="pillnav" id="pillnav" aria-label="{A['main']}"><a class="pb" href="#top">{ART.NAV_DOT}Rizky Wicaksono</a><div class="pl"><ul id="pnl">{island}</ul><div class="lg" role="group" aria-label="{A['lang']}">{sw}</div><button class="mb" type="button" id="pmb" aria-expanded="false">{e(T['h_menu'])}</button></div></nav>
<div class="first" id="top">
<header class="site dark"><div class="wrap"><a class="brand" href="{rel(cur, home_file(lang))}"><i aria-hidden="true"></i>Rizky Wicaksono</a>
<nav aria-label="{A['main']}"><ul>{top_nav}</ul></nav></div></header>

<section class="hero" id="hero">
  <div id="stage">
    <div class="glow" id="glow"></div>
    {ART.ROPE}
    <div class="sh" id="sh"></div>
    <div class="card" id="card" tabindex="0" role="button" aria-label="{e(A['badge'])}">
      <div class="flip" id="flip">
        <i class="ed" style="transform:translateZ(-1.6px)"></i><i class="ed" style="transform:translateZ(-1.2px)"></i><i class="ed" style="transform:translateZ(-.8px)"></i><i class="ed" style="transform:translateZ(-.4px)"></i><i class="ed"></i><i class="ed" style="transform:translateZ(.4px)"></i><i class="ed" style="transform:translateZ(.8px)"></i><i class="ed" style="transform:translateZ(1.2px)"></i><i class="ed" style="transform:translateZ(1.6px)"></i>
        <div class="face front"><span class="slot"></span><div class="nm">Rizky<br>Wicaksono</div><div class="rl">{e(T['h_badge_role'])}</div><div class="ph"><img src="{pre}assets/img/rizky-badge.webp" alt="{A['photo']}" width="660" height="560" fetchpriority="high"></div><span class="grain"></span><span class="gloss"></span><span class="shine"></span><span class="dim"></span></div>
        <div class="face rear"><span class="slot"></span><div class="pat"></div><h3>{e(T['h_badge_back'])}</h3><div class="mono loc">{e(T['h_badge_loc'])}</div><span class="grain"></span><span class="gloss"></span><span class="shine"></span><span class="dim"></span></div>
      </div>
      {ART.BADGE_HARDWARE}
    </div>
  </div>
  <div class="wrap"><div class="txt">
    <h1><span class="sr">Rizky Wicaksono, </span>{e(T['h1'])}</h1>
    <p class="lead" id="lead"><span class="sr">{e(T['lead'])}</span><span aria-hidden="true"><span class="l1">{e(T['h_lead1'])}</span><span class="l2"><span class="tw" id="tw" data-words="{e(json.dumps(words, ensure_ascii=False))}">{e(words[0] if words else '')}</span><span class="caret" id="caret"></span></span></span></p>
    <div class="actions"><a class="btn" href="#work">{e(T['btn_work'])}</a></div>
  </div></div>
  <div class="tip" id="tip">{e(T['h_tip'])}</div>
</section>

{clients(lang, pre, env)}
</div>
"""

    big = f"""<section class="grow on" id="gC"><div class="stick"><div class="gcard dark-card">
  <div class="wall" aria-hidden="true">{wall(T, pre, env)}</div><div class="veil"></div>
  <div class="tl"><div class="wrap"><h2 id="mani">{T['h_mani']}</h2></div></div>
  <div class="strip" id="strip">{nums}</div>
</div></div></section>
"""

    about = f"""<section class="about" id="about"><i class="bgl glow"></i><i class="bgl dots"></i><div class="wrap">
  <button type="button" class="wv c" id="wave" aria-label="{A['wave']}">👋</button><span class="wnote" aria-hidden="true">{e(T['h_wave_note'])}</span>
  <h2 id="lit" data-hl="{e(T['h_lit_hl'])}">{e(T['h_lit'])}</h2>
  <div class="side">
    <div class="c1">
      <p>{e(T['h_about_c1'])}</p>
      <p><a class="more" href="{rel(cur, about_file(lang))}">{e(T['about_more'])}</a></p>
    </div>
    <div class="c2">
      <div class="ea"><p>{T['eng_p'][1] if len(T['eng_p']) > 1 else ''}</p>
      <p><a class="more" href="#eng">{e(T['h_see_tools'])}</a></p></div>
    </div>
  </div>
</div></section>
"""

    jaff_sec = f"""<section class="jaff" id="jaff"><div class="nglow" id="nglow"></div><div class="wrap">
  <div class="top rvl"><div>
    <p class="kick">{e(T['mc_label'])}</p>
    <h2>{e(T['mc_h2'])}</h2></div><div>
    <p class="lead2">{e(T['mc_lead'])}</p>
    <a class="abtn" href="{link_case('jaff-market')}">{e(T['mc_btn'])}</a>
  </div></div>
  <div class="var list">{jaff}</div>
  <div class="var bento rvl">{jaff}</div>
</div></section>
"""

    work = f"""<section class="sw2" id="work"><div class="stk"><div class="wrap hd"><h2 class="rvl">{e(T['work_h2'])}</h2><div class="hl"><p class="hint">{e(T['h_hint'])}</p><button type="button" class="tidy" id="tidy">{e(T['h_tidy'])}</button></div></div><div class="vp"><div class="pjs" id="pjs">{''.join(cards)}</div></div></div></section>
"""

    eng_p = T["eng_p"]
    eng = f"""<section class="eng" id="eng"><div class="wrap">
  <div class="et rvl"><div><p class="kick">{e(T['eng_label'])}</p><h2>{e(T['eng_h2'])}</h2></div>
  <div class="es"><p>{T['h_eng_es']}</p></div></div>
  <div class="tcs rvl">{tools_cards(lang, T, env)}</div>
  <a class="abtn2 cc" href="{rel(cur, tools_file(lang))}">{e(T['eng_chip'])} →</a>
</div></section>
"""

    guides = f"""<section class="gds" id="guides"><div class="wrap"><div class="gdh rvl"><h2>{e(T['guides_h2'])}</h2><div class="gnb"><button type="button" id="gprev" aria-label="{A['prev']}">←</button><button type="button" id="gnext" aria-label="{A['next']}">→</button></div></div></div><div class="gtr rvl" id="gtr"><div class="gin">{guide_cards(lang, T, cur, env)}</div></div><div class="wrap"><a class="abtn2" href="{rel(cur, guides_file(lang))}">{e(T['guides_all'])} →</a></div></section>
"""

    direct_hint = ""
    talk = f"""<section class="talk" id="contact"><div class="wrap"><p class="kick rvl">{e(T['talk_h2'])}</p>
{contact_form(T, pre, env)}
</div></section>
"""

    tool_links = "".join(f'<li><a href="{e(t["url"])}">{e(re.sub(r" *[(].*", "", t["name"]))}</a></li>'
                         for t in sorted(TOOLS, key=lambda t: {s: i for i, s in enumerate(env["HOME_TOOLS"])}.get(t["slug"], 99)))
    footer = f"""<footer class="ft"><div class="wrap"><div class="fg"><div><a class="bd" href="#top"><i aria-hidden="true"></i>Rizky Wicaksono</a><p>{e(C['tag'])}</p><p style="font-size:13px;color:#9b9b96">{e(C['note'])}</p></div>
<div><p class="fh">{e(C['site'])}</p><ul><li><a href="#about">{e(C['about'])}</a></li><li><a href="#work">{e(T['work_h2'])}</a></li><li><a href="#guides">{e(C['guides'])}</a></li><li><a href="{rel(cur, about_file(lang))}">{e(C['profile'])}</a></li></ul></div>
<div><p class="fh">{e(C['tools'])}</p><ul>{tool_links}</ul></div>
<div><p class="fh">{e(C['elsewhere'])}</p><ul><li><a href="{LINKEDIN}" rel="me noopener">LinkedIn</a></li><li><a href="https://github.com/rizky-wicaksono" rel="me noopener">GitHub</a></li><li><a href="https://rizky-wicaksono.medium.com/" rel="me noopener">Medium</a></li><li><a href="mailto:{EMAIL}">{e(C['email'])}</a></li><li><a href="{NOTION}" rel="noopener">Notion</a></li></ul></div></div>
<div class="fb"><span>&copy; 2026 Rizky Wicaksono</span><span class="tm"><i aria-hidden="true"></i><span id="jkt" data-c="{e(T['h_badge_loc'])}" data-loc="{LOCALE[lang]}">{e(T['h_badge_loc'])}</span></span><a href="#top">{e(T['h_top'])}</a></div></div></footer>
"""

    head = env["head"](T["title"], T["desc"], cur, env["ld"](env["PERSON"]), None, lang, alt, gsv=(lang == "en"))
    head = head[: head.index('<a class="skip"')]  # the shared header and <main> are replaced by this page's own
    head = head.replace(f'<link rel="stylesheet" href="{pre}style.css">', f'<link rel="stylesheet" href="{pre}assets/home.css">')
    head = head.replace(f'<script src="{pre}assets/site.js" defer></script>', f'<script src="{pre}assets/home.js" defer></script>')
    head = head.replace(f'<link rel="stylesheet" href="{pre}assets/pillnav.css">\n', "").replace(f'<script src="{pre}assets/pillnav.js" defer></script>\n', "")
    head = head.replace("manrope-latin-400-normal", "manrope-latin-500-normal")
    body_tag = '<body data-bg="dots" data-wave="corner" data-jaff="bento" data-bc="blue" data-eng="e" data-sw="desk">'
    head = head.replace("<body>", body_tag, 1) if "<body>" in head else head + body_tag + "\n"
    return (head + f'<a class="skip" href="#main">{e(C["skip"])}</a>\n<main id="main">\n' + first + big + about + jaff_sec + work + eng + guides + talk
            + "</main>\n" + footer + "</body>\n</html>\n")
