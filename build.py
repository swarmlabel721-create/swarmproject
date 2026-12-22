#!/usr/bin/env python3
"""TOM TED TODD static site builder.

content/*.json を読み、dist/ に静的HTMLを書き出す。外部ライブラリ不要。
Netlify の本番ビルド（CONTEXT=production）では status が "sample" / "draft" のデータを出さない。
"""
import json
import re
import os
import shutil
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
DIST = ROOT / "dist"
PRODUCTION = os.environ.get("CONTEXT") == "production"
VISIBLE = {"public"} if PRODUCTION else {"public", "sample"}


def load_dir(name):
    items = []
    for p in sorted((CONTENT / name).glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        if d.get("status", "public") in VISIBLE:
            items.append(d)
    return items


SITE = json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))
ARTWORKS = sorted(load_dir("artworks"), key=lambda a: (a.get("order", 999), a["id"]))
ARTISTS = {a["id"]: a for a in load_dir("artists")}
EVENTS = load_dir("events")
LOGS = load_dir("logs")
NEWS = load_dir("news")
ART_BY_ID = {a["id"]: a for a in ARTWORKS}


def by_date(items):
    return sorted(items, key=lambda x: str(x.get("date", "")), reverse=True)


def e(s):
    return escape(str(s or ""))


def paras(text):
    return "".join(f"<p>{e(p).replace(chr(10), '<br>')}</p>" for p in str(text or "").split("\n\n") if p.strip())


TBD = "[要確認]"


def known(v):
    """未確定（[要確認]）の値は公開ページに出さない。データ側には残す。"""
    s = str(v or "")
    return "" if TBD in s else s


def clean(text):
    """[要確認] を含む文を取り除いた本文。"""
    return "".join(x for x in re.split(r"(?<=。)", str(text or "")) if TBD not in x).strip()


def art_title(a):
    return known(a.get("title")) or a["id"]


def artist_name(a):
    return known(ARTISTS.get(a.get("artist", ""), {}).get("display_name", ""))


def slug(art_id):
    return art_id.lower()


def sample_tag(item):
    return '<span class="tag tag-sample">SAMPLE</span>' if item.get("status") == "sample" else ""


NAV_JA = {"ORIGIN": "彼について", "EARTH LOG": "旅の記録", "ARCHIVE": "作品", "ENCOUNTERS": "出会い", "SIGHTINGS": "目撃投稿", "SIGNALS": "お知らせ"}

NAV = [
    ("HOME", "/"),
    ("ORIGIN", "/origin/"),
    ("EARTH LOG", "/earth-log/"),
    ("ARCHIVE", "/archive/"),
    ("ENCOUNTERS", "/encounters/"),
    ("SIGHTINGS", "/sightings/"),
    ("SIGNALS", "/signals/"),
]


HERO3D = """
<script type="module" src="/assets/hero3d.js"></script>"""
# 3Dが表示できる環境では、読み込み中に写真を一瞬出さない（8秒で3Dが出なければ写真に戻す）
HERO3D_HEAD = """
<script>(function(){var c=document.createElement('canvas');if(!(window.WebGLRenderingContext&&(c.getContext('webgl2')||c.getContext('webgl'))))return;var d=document.documentElement;d.classList.add('wait-3d');setTimeout(function(){var h=document.querySelector('.hero-photo');if(!h||!h.classList.contains('has-3d'))d.classList.remove('wait-3d');},8000);})();</script>"""


def page(path, title, body, active="", desc="", noindex=False):
    nav = "".join(
        f'<li><a href="{href}"{" aria-current=\"page\"" if label == active else ""}>{label}<small lang="ja">{NAV_JA.get(label, "")}</small></a></li>'
        for label, href in NAV
    )
    full_title = f"{title} — {SITE['name']}" if title else f"{SITE['name']} — AN ALIEN IN LOVE WITH EARTH"
    description = desc or "地球を愛するエイリアン、TOM TED TODD。出会う文化によって姿を変えながら、彼の旅は続いていく。"
    html = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">{chr(10) + '<meta name="robots" content="noindex">' if noindex else ""}
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:image" content="{e(SITE.get('og_image', SITE['hero_image']))}">
<link rel="icon" href="/images/favicon.png">
<link rel="apple-touch-icon" href="/images/icon-180.png">
<meta name="theme-color" content="#060606">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Share+Tech+Mono&family=Noto+Sans+JP:wght@300;400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">{HERO3D_HEAD if path == "/" else ""}
</head>
<body>
<a class="skip" href="#main">本文へスキップ</a>
<div class="fx-progress" aria-hidden="true"></div>
<div class="fx-grain" aria-hidden="true"></div>
<div class="fx-reticle" aria-hidden="true"><i></i><span></span></div>
<div class="fx-boot" aria-hidden="true"><pre></pre></div>
<header class="nav">
  <a class="nav-logo" href="/">TOM<em>.</em>TED<em>.</em>TODD</a>
  <button class="nav-toggle" aria-expanded="false" aria-controls="nav-menu" aria-label="メニューを開く"><span></span><span></span></button>
  <nav id="nav-menu" aria-label="メイン"><ul class="nav-links">{nav}</ul></nav>
  <a class="nav-status" href="{e(SITE['x_url'])}" rel="noopener" target="_blank" aria-label="公式X {e(SITE['x_handle'])}"><span class="status-dot"></span>FOLLOW ON X</a>
</header>
<main id="main">
{body}
</main>
<footer class="footer">
  <ul class="footer-links">{nav}</ul>
  <div class="footer-sys">
    <a href="{e(SITE['x_url'])}" rel="noopener" target="_blank">X {e(SITE['x_handle'])}</a> / <a href="/connect/">FOR ARTISTS</a><br>
    {e(SITE['name'])} / SYSTEM v4.0<br>EARTH OBSERVATION LOG
  </div>
</footer>
<script src="/assets/site.js" defer></script>
<script src="/assets/fx.js" defer></script>{HERO3D if path == "/" else ""}
</body>
</html>
"""
    out = DIST / path.strip("/") / "index.html" if path != "/" else DIST / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")


TICKER_WORDS = ["AN ALIEN IN LOVE WITH EARTH", "SIGNAL RECEIVED", "EARTH LOG UPDATED", "ENCOUNTER RECORDED", "CULTURE OBSERVED", "THE JOURNEY CONTINUES"]


def ticker(words=TICKER_WORDS):
    items = "".join(f'<span>{e(w)} <span class="sep">✦</span></span>' for w in words) * 2
    return f'<div class="ticker-wrap" aria-hidden="true"><div class="ticker">{items}</div></div>'


def header(eyebrow, title, intro="", code="", count=None):
    cnt = ""
    if count:
        cnt = f'<div class="rec-count" aria-hidden="true">{e(count[0])}<br><span class="rec-num">{count[1]:02d}</span><br>{e(count[2])}</div>'
    return f"""{ticker()}
<div class="hud-fixed" aria-hidden="true">X -26.2041<br>Y 127.6791<br>──────────<br>LOCATION: EARTH / {e(title)}</div>
<section class="page-head">
  <div>
    <p class="eyebrow">{e(eyebrow)}<span class="code">{e(code)}</span></p>
    <h1 class="page-title glitch" data-text="{e(title)}"><span data-decode>{e(title)}</span></h1>
    {f'<p class="lead">{e(intro)}</p>' if intro else ''}
  </div>
  {cnt}
</section>"""


def section_head(label, code="", more=None):
    m = f'<a class="more" href="{more[1]}">{e(more[0])} →</a>' if more else ""
    return f'<div class="section-head reveal"><h2 class="eyebrow"><span data-decode>{e(label)}</span><span class="code">{e(code)}</span></h2>{m}</div>'


def empty(msg):
    return f'<p class="empty">// {e(msg)}</p>'


def img_tag(img, cls="", loading="lazy"):
    if not img:
        return f'<div class="noimg {cls}" role="img" aria-label="写真準備中"><span>PHOTO<br>COMING SOON</span></div>'
    return f'<img class="{cls}" src="{e(img["src"])}" alt="{e(img.get("alt", ""))}" loading="{loading}">'


# ---------- cards ----------

def artwork_card(a):
    img = a["images"][0] if a.get("images") else None
    kind = "CUSTOM" if a.get("kind") == "custom" else "BASE"
    artist = artist_name(a)
    meta = " / ".join(x for x in (a["id"], known(a.get("year"))) if x)
    return f"""<a class="work-card" href="/archive/{slug(a['id'])}/">
  <div class="work-img">{img_tag(img)}<span class="specimen">RECORD #{e(a['id'])}</span><span class="tag tag-kind">{kind}</span></div>
  <div class="work-info">
    <span class="mono dim">{e(meta)}</span>
    <span class="work-title">{e(art_title(a))}</span>
    {f'<span class="mono small">ARTIST: {e(artist)}</span>' if artist else ''}
    <span class="work-status">▸ ON JOURNEY</span>
  </div>
</a>"""


def log_card(l):
    img = l["images"][0] if l.get("images") else None
    return f"""<article class="log-card" data-date="{e(l.get('date'))}">
  <div class="log-img">{img_tag(img)}</div>
  <div class="log-body">
    <p class="meta"><span class="date">{e(known(l.get('date')))}</span><span class="tag">LOCATION: {e(l.get('place'))}</span>{sample_tag(l)}</p>
    <h3 class="log-title">{e(l['title'])}</h3>
    <div class="text">{paras(l.get('body'))}</div>
    {related_works(l.get('artworks', []))}
  </div>
</article>"""


def related_works(ids):
    links = [f'<a href="/archive/{slug(i)}/">{e(i)}</a>' for i in ids if i in ART_BY_ID]
    return f'<p class="mono small related">WORK: {" / ".join(links)}</p>' if links else ""


def event_row(ev):
    links = "".join(f'<a href="{e(u["url"])}" rel="noopener" target="_blank">{e(u.get("label") or u["url"])} ↗</a>' for u in ev.get("links", []))
    return f"""<li class="row" id="{e(ev['id'])}">
  <span class="date">{e(known(ev.get('date')))}</span>
  <span class="tag">{e(ev.get('type'))}</span>
  <div class="row-body">
    <h3 class="row-title">{e(ev['title'])}</h3>
    {f'<p class="mono small dim">LOCATION: {e(ev.get("place"))}</p>' if ev.get('place') else ''}
    <div class="text">{paras(ev.get('description'))}</div>
    {related_works(ev.get('artworks', []))}
    {f'<p class="links">{links}</p>' if links else ''}
  </div>
</li>"""


def signal_card(x):
    href = f"/encounters/#{x['id']}" if x.get('_kind') == 'event' else f"/signals/#{x['id']}"
    ext = "".join(f'<a class="signal-ext" href="{e(u["url"])}" rel="noopener" target="_blank">{e(u.get("label") or u["url"])} ↗</a>' for u in x.get("links", []))
    return f"""<div class="signal-card">
  <p class="meta"><span class="date">{e(known(x.get('date')))}</span><span class="tag">{e(x.get('type'))}</span></p>
  <a class="signal-title" href="{href}">{e(x['title'])}</a>
  {ext}
  <a class="signal-more" href="{href}">OPEN FILE →</a>
</div>"""


def news_row(n):
    return f"""<li class="row" id="{e(n['id'])}">
  <span class="date">{e(known(n.get('date')))}</span>
  <span class="tag">{e(n.get('type'))}</span>
  <div class="row-body">
    <h3 class="row-title">{e(n['title'])}</h3>
    <div class="text">{paras(n.get('body'))}</div>
    {''.join(f'<a class="signal-ext" href="{e(u["url"])}" rel="noopener" target="_blank">{e(u.get("label") or u["url"])} ↗</a>' for u in n.get("links", []))}
    {related_works(n.get('artworks', []))}
  </div>
</li>"""


# ---------- pages ----------

def build_home():
    ja = e(SITE["hero_ja"]).replace("\n", "<br>")
    logs = by_date(LOGS)[:3]
    works = ARTWORKS[:3]
    activity = by_date(
        [dict(x, _kind="event") for x in EVENTS] + [dict(x, _kind="news") for x in NEWS if not x.get("event")]
    )[:3]
    field = "".join(
        f'<figure class="obs"><img src="{e(p["src"])}" alt="{e(p["alt"])}" loading="lazy" draggable="false"><figcaption><span>OBS-{i:03d}</span>{e(p["caption"])}</figcaption></figure>'
        for i, p in enumerate(SITE.get("field_photos", []), 1)
    )
    family = "".join(
        f'<figure class="fam"><div class="fam-img"><img src="{e(f["src"])}" alt="{e(f["name"])}のTOM TED TODD" loading="lazy"></div><figcaption><span>FORM {i:02d}</span>{e(f["name"])}</figcaption></figure>'
        for i, f in enumerate(SITE.get("family", []), 1)
    )
    body = f"""
<section class="hero" aria-label="TOM TED TODD">
  <div class="hero-photo" data-model="/models/tomtedtod.glb">
    <img src="{e(SITE['hero_image'])}" alt="{e(SITE['hero_image_alt'])}" fetchpriority="high">
    <p class="hero-3d-hint mono" aria-hidden="true">DRAG TO ROTATE ⟲</p>
  </div>
  <img class="side-orn side-orn-l" src="/images/hero-side-l.png" alt="" aria-hidden="true">
  <img class="side-orn side-orn-r" src="/images/hero-side-r.png" alt="" aria-hidden="true">
  <div class="tape-left" aria-hidden="true"></div><div class="tape-right" aria-hidden="true"></div>
  <svg class="lightning-svg" aria-hidden="true" viewBox="0 0 1440 400" preserveAspectRatio="xMidYMax slice" xmlns="http://www.w3.org/2000/svg">
    <defs><filter id="gl"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
    <g filter="url(#gl)" opacity="0.35"><polyline points="200,0 170,70 188,64 138,170 162,158 92,310 118,300 52,400" fill="none" stroke="#39ff14" stroke-width="1.2"/><polyline points="180,0 150,80 172,72 112,200 140,188 72,380" fill="none" stroke="#39ff14" stroke-width="0.7" opacity="0.5"/></g>
    <g filter="url(#gl)" opacity="0.35"><polyline points="1240,0 1270,70 1252,64 1302,170 1278,158 1348,310 1322,300 1388,400" fill="none" stroke="#39ff14" stroke-width="1.2"/><polyline points="1260,0 1290,80 1268,72 1328,200 1300,188 1368,380" fill="none" stroke="#39ff14" stroke-width="0.7" opacity="0.5"/></g>
    <g opacity="0.16"><path d="M60,400 Q160,362 240,378 Q320,392 400,368 Q480,344 540,362" fill="none" stroke="#39ff14" stroke-width="0.8"/><path d="M900,366 Q980,346 1060,364 Q1140,380 1220,356 Q1340,336 1410,374" fill="none" stroke="#39ff14" stroke-width="0.8"/></g>
  </svg>
  <div class="hud hud-tl" aria-hidden="true"><div class="hud-icon">⊞</div>SYS_01<br>BOOT_OK<br>─────<br>⊕ GRID</div>
  <div class="hud hud-tr" aria-hidden="true"><div class="hud-icon hud-icon-r">⊕</div><span class="rec">● REC</span><br>─────<br>CAM_01</div>
  <div class="hud hud-bl" aria-hidden="true">EARTH TIME <span data-clock>--:--:--</span><br>X -26.2041<br>Y 127.6791<br>LOCATION: EARTH</div>
  <div class="case-tag" aria-hidden="true">
    <img src="/images/figure2.jpg" alt="">
    <div class="case-label"><span class="case-id">CASE #TTT-001</span><br>SUBJECT ACTIVE<br>LOCATION: EARTH</div>
  </div>
  <div class="hero-copy">
    <p class="signal">▸ TRANSMISSION DETECTED</p>
    <h1 class="hero-title glitch" data-text="{e(SITE['hero_title'])}"><span data-decode>{e(SITE['hero_title']).replace("TED ", 'TED<br class="pc-br"> ', 1)}</span></h1>
    <p class="hero-en">{e(SITE['hero_en'])}<br><span>{e(SITE['hero_en_sub'])}</span></p>
    <p class="hero-ja">{ja}</p>
    <div class="cta-row">
      <a href="/archive/" class="btn btn-primary">作品を見る <span>VIEW WORKS</span></a>
      <a href="/sightings/post/" class="btn btn-ghost">見つけたら投稿 <span>POST A SIGHTING</span></a>
    </div>
  </div>
</section>
{ticker()}

<section class="section who">
  {section_head("WHO IS HE", "// 01 彼について", ("ORIGIN", "/origin/"))}
  <p class="statement kinetic" data-kinetic>{e(SITE['origin_lead'])}</p>
</section>

<section class="field-sec" aria-label="旅の断片">
  <div class="section-inner">{section_head("FIELD RECORDS", "// 02 旅の断片")}</div>
  <div class="field-strip" data-drag tabindex="0" aria-label="写真（横にスクロール）">{field}</div>
  <p class="field-hint mono" aria-hidden="true">← DRAG / SCROLL →</p>
</section>

<section class="section family-sec">
  {section_head("SHAPESHIFT", "// 03 出会うたびに姿を変える")}
  <div class="family">{family}</div>
</section>

<section class="section">
  {section_head("ARCHIVE", "// 04 作品", ("ALL WORKS", "/archive/"))}
  <div class="work-grid">{''.join(artwork_card(a) for a in works) or empty('作品準備中')}</div>
</section>

<section class="call">
  <div class="call-inner">
    <p class="signal">▸ SIGHTING REQUEST</p>
    <h2 class="call-title" data-decode>見つけたら、教えて。</h2>
    <p class="lead">{e(SITE['sightings_intro'])}</p>
    <p class="last-seen mono" data-last-seen hidden></p>
    <div class="sighting-grid" data-live-sightings data-limit="4"></div>
    <p class="cta-row"><a class="btn btn-primary btn-lg" href="/sightings/post/">写真を投稿する <span>POST A SIGHTING ▸</span></a><a class="btn btn-ghost btn-lg" href="/sightings/">みんなの投稿 <span>ALL SIGHTINGS</span></a></p>
  </div>
</section>

<section class="section"{'' if logs else ' hidden data-reveal-on-logs'}>
  {section_head("EARTH LOG", "// 05 旅の記録", ("ALL LOGS", "/earth-log/"))}
  <div class="log-list" data-live-logs data-limit="3">{''.join(log_card(l) for l in logs)}</div>
</section>

<section class="section">
  {section_head("LATEST SIGNALS", "// 06 お知らせ", ("SIGNALS", "/signals/"))}
  <div class="signals-grid">{''.join(signal_card(x) for x in activity) or empty('準備中')}</div>
</section>

<section class="section follow">
  <p class="statement">旅の最新情報は X で発信しています。</p>
  <p class="cta-row"><a class="btn btn-ghost" href="{e(SITE['x_url'])}" rel="noopener" target="_blank">FOLLOW {e(SITE['x_handle'])} ↗</a></p>
</section>

"""
    page("/", "", body, "HOME")


def build_origin():
    pts = "".join(
        f'<div class="spec-row"><span class="spec-key">{e(p["label"])}</span><span class="spec-val">{e(p["text"])}</span></div>'
        for p in SITE["origin_points"]
    )
    base = ART_BY_ID.get("TT-B000")
    base_link = f'<p><a class="more" href="/archive/{slug(base["id"])}/">BASE BODY の記録を見る →</a></p>' if base else ""
    body = f"""{header("SUBJECT PROFILE / ORIGIN", "ORIGIN", "", "// 01")}
<section class="section origin">
  <div class="origin-photo">{img_tag({'src': SITE['hero_image'], 'alt': SITE['hero_image_alt']})}</div>
  <div>
    <p class="statement">{e(SITE['origin_lead'])}</p>
    <div class="spec">{pts}</div>
    {base_link}
  </div>
</section>"""
    page("/origin/", "ORIGIN", body, "ORIGIN")


def build_earthlog():
    logs = by_date(LOGS)
    body = f"""{header("FIELD OBSERVATION / EARTH LOG", "EARTH LOG", SITE['earthlog_intro'], "// LOG", ("TOTAL LOGS", len(logs), "OBSERVATION ONGOING"))}
<section class="section"><div class="log-list" data-live-logs>{''.join(log_card(l) for l in logs) or empty('記録準備中')}</div></section>"""
    page("/earth-log/", "EARTH LOG", body, "EARTH LOG")


def build_archive():
    customs = [a for a in ARTWORKS if a.get("kind") == "custom"]
    bases = [a for a in ARTWORKS if a.get("kind") != "custom"]
    body = f"""{header("WORK RECORDS / ARCHIVE", "ARCHIVE", SITE['archive_intro'], "// EVIDENCE CATALOG", ("TOTAL RECORDS", len(ARTWORKS), f"BASE: {len(bases):02d} / CUSTOM: {len(customs):02d}"))}
<div class="with-sidebar">
  <aside class="sidebar" aria-label="種別">
    <p class="filter-label">TYPE</p>
    <ul class="filter-list">
      <li><a href="#base">BASE BODY <span>{len(bases):02d}</span></a></li>
      <li><a href="#custom">CUSTOM WORKS <span>{len(customs):02d}</span></a></li>
    </ul>
    <div class="sidebar-div"></div>
    <p class="filter-label">RECORD</p>
    <ul class="filter-list">{''.join(f'<li><a href="/archive/{slug(a["id"])}/">{e(a["id"])}</a></li>' for a in ARTWORKS)}</ul>
  </aside>
  <div class="sidebar-main">
    <section class="section" id="base">
      {section_head("BASE BODY", "// 素体")}
      <div class="work-grid">{''.join(artwork_card(a) for a in bases) or empty('準備中')}</div>
    </section>
    <section class="section" id="custom">
      {section_head("CUSTOM WORKS", "// カスタム作品")}
      <div class="work-grid">{''.join(artwork_card(a) for a in customs) or empty('準備中')}</div>
    </section>
  </div>
</div>"""
    page("/archive/", "ARCHIVE", body, "ARCHIVE")
    for a in ARTWORKS:
        build_artwork(a)


def build_artwork(a):
    artist = ARTISTS.get(a.get("artist", ""))
    imgs = a.get("images") or [None]
    gallery = "".join(
        f'<figure>{img_tag(i, loading="eager" if n == 0 else "lazy")}'
        + (f'<figcaption class="mono small dim">PHOTO: {e(known(i.get("credit")))}</figcaption>' if i and known(i.get("credit")) else "")
        + "</figure>"
        for n, i in enumerate(imgs)
    )
    # 活動履歴：作品自身の history + 作品を参照する Event / News / Log を日付順に合成
    hist = [dict(h, _src="history") for h in a.get("history", [])]
    hist += [{"date": ev.get("date"), "type": ev.get("type"), "title": ev["title"], "place": ev.get("place"), "href": f"/encounters/#{ev['id']}"} for ev in EVENTS if a["id"] in ev.get("artworks", [])]
    ev_ids = {ev["id"] for ev in EVENTS if a["id"] in ev.get("artworks", [])}
    hist += [{"date": n.get("date"), "type": n.get("type"), "title": n["title"], "href": f"/signals/#{n['id']}"} for n in NEWS if a["id"] in n.get("artworks", []) and n.get("event") not in ev_ids]
    hist += [{"date": l.get("date"), "type": "EARTH LOG", "title": l["title"], "place": l.get("place"), "href": "/earth-log/"} for l in LOGS if a["id"] in l.get("artworks", [])]
    hist = by_date(hist)
    hist_html = "".join(
        f"""<li class="row"><span class="date">{e(known(h.get('date')))}</span><span class="tag">{e(h.get('type'))}</span>
<div class="row-body"><h3 class="row-title">{f'<a href="{e(h["href"])}">{e(h["title"])}</a>' if h.get('href') else e(h['title'])}</h3>
{f'<p class="mono small dim">LOCATION: {e(h.get("place"))}</p>' if h.get('place') else ''}
{f'<p class="text">{e(h.get("description"))}</p>' if h.get('description') else ''}
{f'<p class="links"><a href="{e(h["url"])}" rel="noopener" target="_blank">LINK ↗</a></p>' if h.get('url') else ''}</div></li>"""
        for h in hist
    )
    links = "".join(f'<a href="{e(u["url"])}" rel="noopener" target="_blank">{e(u.get("label") or u["url"])} ↗</a>' for u in a.get("links", []))
    rows = [
        ("RECORD", a["id"]),
        ("TYPE", "CUSTOM WORK / カスタム作品" if a.get("kind") == "custom" else "BASE BODY / 素体"),
        ("YEAR", known(a.get("year"))),
        ("ARTIST", artist_name(a)),
        ("TECHNIQUE", known(a.get("technique"))),
        ("CONTEXT", known(a.get("context"))),
    ]
    spec = "".join(f'<div class="spec-row"><span class="spec-key">{k}</span><span class="spec-val">{e(v)}</span></div>' for k, v in rows if v)
    body = f"""<section class="page-head">
  <p class="eyebrow"><a href="/archive/">ARCHIVE</a> / {e(a['id'])}<span class="code">// WORK RECORD</span></p>
  <h1 class="page-title">{e(art_title(a))}</h1>
</section>
<section class="section work-detail">
  <div class="work-gallery">{gallery}</div>
  <div>
    <div class="spec">{spec}</div>
    <div class="text">{paras(clean(a.get('description')))}</div>
    {f'<p class="links">{links}</p>' if links else ''}
  </div>
</section>
<section class="section">
  {section_head("ACTIVITY HISTORY", "// 作品のその後")}
  <ul class="rows">{hist_html or empty('活動履歴はまだありません')}</ul>
</section>"""
    page(f"/archive/{slug(a['id'])}/", art_title(a), body, "ARCHIVE", clean(a.get("description"))[:120])


def build_encounters():
    evs = by_date(EVENTS)
    artists = [a for a in ARTISTS.values()]
    def dossier(n, a):
        works = [w["id"] for w in ARTWORKS if w.get("artist") == a["id"]]
        rows = [("WORKS", " / ".join(works)), ("PROFILE", known(a.get("bio")))]
        rows_html = "".join(f'<div class="spec-row"><span class="spec-key">{k}</span><span class="spec-val">{e(v)}</span></div>' for k, v in rows if v)
        return f"""<div class="dossier">
  <div class="dossier-head"><span class="case-id">CASE FILE: NO.{n:03d}</span><span class="tag">ACTIVE</span></div>
  <div class="dossier-name">{e(known(a["display_name"]) or "ARTIST " + f"{n:03d}")}</div>
  <div class="spec">{rows_html}</div>
</div>"""
    artist_html = "".join(dossier(i + 1, a) for i, a in enumerate(artists))
    body = f"""{header("COLLABORATION RECORDS / ENCOUNTERS", "ENCOUNTERS", SITE['encounters_intro'], "// DOSSIER", ("TOTAL RECORDS", len(evs), f"ARTISTS: {len(artists):02d}"))}
<section class="section">
  {section_head("EXHIBITIONS & PROJECTS", "// 展示・企画")}
  <ul class="rows">{''.join(event_row(x) for x in evs) or empty('準備中')}</ul>
</section>
<section class="section">
  {section_head("ARTISTS", "// 参加作家")}
  <div class="dossier-grid">{artist_html or empty('準備中')}</div>
</section>"""
    page("/encounters/", "ENCOUNTERS", body, "ENCOUNTERS")


def build_signals():
    ns = by_date(NEWS)
    body = f"""{header("TRANSMISSIONS / SIGNALS", "SIGNALS", SITE['signals_intro'], "// TRANSMISSION", ("TOTAL SIGNALS", len(ns), "RECEIVING"))}
<section class="section"><ul class="rows">{''.join(news_row(x) for x in ns) or empty('準備中')}</ul></section>"""
    page("/signals/", "SIGNALS", body, "SIGNALS")


def build_sightings():
    notes = "".join(f"<li>{e(n)}</li>" for n in SITE["sightings_notes"])
    body = f"""{header("REPORTS FROM EARTHLINGS / SIGHTINGS", "SIGHTINGS", SITE['sightings_intro'], "// SIGHTING", ("TOTAL REPORTS", 0, "RECEIVING"))}
<section class="section">
  <p class="last-seen mono" data-last-seen hidden></p>
  <p class="cta-row"><a class="btn btn-primary" href="/sightings/post/">見つけたら投稿 <span>POST A SIGHTING ▸</span></a></p>
  <div class="sighting-grid" data-live-sightings>{empty('まだ投稿はありません。最初の目撃者になってください。')}</div>
</section>"""
    page("/sightings/", "SIGHTINGS", body, "SIGHTINGS", SITE['sightings_intro'])

    body = f"""{header("FIELD REPORT / POST", "POST A SIGHTING", "TOM TED TODDを見つけた人、持っている人の写真を募集しています。", "// REPORT")}
<section class="section connect">
  <form id="sighting-form" class="form" autocomplete="off">
    <p class="hp"><label>空欄のまま <input name="website" tabindex="-1"></label></p>
    <fieldset class="field"><legend class="field-label">あなたは… <em>必須</em></legend>
      <label class="radio"><input type="radio" name="kind" value="sighted" required> 見つけた（展示・お店・街など）</label>
      <label class="radio"><input type="radio" name="kind" value="owner"> 持っている</label>
    </fieldset>
    <label class="field file-field"><span class="field-label">写真 <em>必須</em></span><input type="file" name="photo" accept="image/*" required><span class="file-btn">＋ 写真を選ぶ / 撮る</span></label>
    <div class="upload-preview" hidden><img alt="選んだ写真のプレビュー"></div>
    <label class="field"><span class="field-label">ニックネーム（任意・空欄なら匿名）</span><input name="name" maxlength="30"></label>
    <label class="field"><span class="field-label">場所（任意・「渋谷」「自宅」くらいの大まかさで）</span><input name="place" maxlength="40"></label>
    <label class="field"><span class="field-label">ひとこと（任意）</span><textarea name="comment" rows="4" maxlength="300"></textarea></label>
    <label class="consent"><input type="checkbox" name="consent" value="yes" required><span>自分で撮った写真で、注意事項（BEFORE YOU POST）に同意します</span></label>
    <button class="btn btn-primary" type="submit">送信する <span>SEND REPORT ▸</span></button>
    <p class="mono small upload-status" role="status" aria-live="polite"></p>
  </form>
  <aside class="notes">
    <h2 class="eyebrow">BEFORE YOU POST<span class="code">// NOTES</span></h2>
    <ul>{notes}</ul>
  </aside>
</section>
<script src="/assets/sighting.js" defer></script>"""
    page("/sightings/post/", "POST A SIGHTING", body, "SIGHTINGS", "TOM TED TODDを見つけた人、持っている人の写真を募集しています。")


def build_connect():
    notes = "".join(f"<li>{e(n)}</li>" for n in SITE["connect_notes"])
    body = f"""{header("FOR ARTISTS / CONTACT CHANNEL", "FOR ARTISTS", SITE['collab_intro'], "// PARTICIPATION")}
<section class="section connect">
  <form class="form" name="connect" method="POST" action="/connect/thanks/" data-netlify="true" netlify-honeypot="bot-field">
    <input type="hidden" name="form-name" value="connect">
    <p class="hp"><label>空欄のまま <input name="bot-field"></label></p>
    <label class="field"><span class="field-label">ご用件 <em>必須</em></span>
      <select name="type" required>
        <option value="">選択してください</option>
        <option>参加希望（カスタム制作）</option>
        <option>展示・協業の相談</option>
        <option>取材・その他</option>
      </select></label>
    <label class="field"><span class="field-label">お名前 <em>必須</em></span><input name="name" required autocomplete="name"></label>
    <label class="field"><span class="field-label">メールアドレス <em>必須</em></span><input type="email" name="email" required autocomplete="email"></label>
    <fieldset class="field"><legend class="field-label">サイト上での公開名義の希望</legend>
      <label class="radio"><input type="radio" name="name_policy" value="実名" > 実名</label>
      <label class="radio"><input type="radio" name="name_policy" value="活動名"> 活動名</label>
      <label class="radio"><input type="radio" name="name_policy" value="匿名"> 匿名</label>
      <label class="radio"><input type="radio" name="name_policy" value="未定" checked> 未定・相談したい</label>
    </fieldset>
    <label class="field"><span class="field-label">活動がわかるリンク（任意）</span><input type="url" name="link" placeholder="https://"></label>
    <label class="field"><span class="field-label">内容 <em>必須</em></span><textarea name="message" rows="6" required></textarea></label>
    <button class="btn btn-primary" type="submit">SEND SIGNAL →</button>
  </form>
  <aside class="notes">
    <h2 class="eyebrow">BEFORE YOU SEND<span class="code">// NOTES</span></h2>
    <ul>{notes}</ul>
  </aside>
</section>"""
    page("/connect/", "FOR ARTISTS", body, noindex=True)
    page("/connect/thanks/", "送信完了", f"""{header("SIGNAL RECEIVED", "THANK YOU", "送信を受け付けました。内容を確認のうえ、ご連絡します。", "// 06")}
<section class="section"><a class="btn btn-ghost" href="/">← HOME</a></section>""", noindex=True)


def build_404():
    page("/404/", "NOT FOUND", f"""{header("SIGNAL LOST", "404", "ページが見つかりません。", "// ERROR")}
<section class="section"><a class="btn btn-ghost" href="/">← HOME</a></section>""")
    shutil.move(DIST / "404" / "index.html", DIST / "404.html")
    (DIST / "404").rmdir()


def build_upload():
    body = f"""{header("FIELD UPLINK / UPLOAD", "UPLOAD", "撮った写真を EARTH LOG に追加します。投稿はすぐサイトに反映されます。", "// UPLINK")}
<section class="section upload">
  <form id="upload-form" class="form" autocomplete="off">
    <label class="field"><span class="field-label">PASSWORD</span><input type="password" name="password" required autocomplete="current-password"></label>
    <label class="field"><span class="field-label">PHOTO / 写真</span><input type="file" name="photo" accept="image/*" required></label>
    <div class="upload-preview" hidden><img alt=""></div>
    <label class="field"><span class="field-label">TITLE / タイトル</span><input type="text" name="title" maxlength="80" required></label>
    <label class="field"><span class="field-label">DATE / 日付</span><input type="date" name="date" required></label>
    <label class="field"><span class="field-label">LOCATION / 場所（任意）</span><input type="text" name="place" maxlength="60"></label>
    <label class="field"><span class="field-label">TEXT / 短文（任意）</span><textarea name="body" rows="4" maxlength="1000"></textarea></label>
    <label class="field"><span class="field-label">ALT / 写真の説明（任意・読み上げ用）</span><input type="text" name="alt" maxlength="120"></label>
    <button type="submit" class="btn btn-primary">UPLOAD ▸</button>
    <p class="mono small upload-status" role="status" aria-live="polite"></p>
  </form>
  <div class="upload-manage">
    {section_head("POSTED", "// 投稿済み（削除はここから）")}
    <ul class="upload-list mono small"></ul>
    {section_head("SIGHTINGS", "// みんなの投稿（承認するとサイトに出ます）")}
    <p class="mono small"><button type="button" class="btn btn-ghost btn-sm" id="sighting-load">投稿を読み込む</button></p>
    <ul class="sighting-admin"></ul>
  </div>
</section>
<script src="/assets/upload.js" defer></script>"""
    page("/upload/", "UPLOAD", body, noindex=True)


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    shutil.copytree(ROOT / "src" / "assets", DIST / "assets")
    shutil.copytree(ROOT / "images", DIST / "images")
    shutil.copytree(ROOT / "models", DIST / "models")
    shutil.copytree(ROOT / "admin", DIST / "admin")
    shutil.copy(ROOT / "converter.html", DIST / "converter.html")
    build_home()
    build_origin()
    build_earthlog()
    build_archive()
    build_encounters()
    build_signals()
    build_sightings()
    build_connect()
    build_upload()
    build_404()
    print(f"built: production={PRODUCTION} artworks={len(ARTWORKS)} logs={len(LOGS)} events={len(EVENTS)} news={len(NEWS)}")


if __name__ == "__main__":
    main()
