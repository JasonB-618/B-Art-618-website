#!/usr/bin/env python3
"""Build the B-Art 618 static site from src/config.json and src/products.json.

    python3 src/build.py           rebuild every page
    python3 src/build.py --sync    refresh prices and availability from the maker's store first

No third-party packages are needed. Output is plain HTML written next to this
folder (index.html, shop/, products/<slug>/, disclosure/, 404.html, sitemap.xml).
"""
import datetime
import html
import json
import math
import sys
import urllib.request
from pathlib import Path

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
CFG = json.loads((SRC / "config.json").read_text(encoding="utf-8"))
DATA_PATH = SRC / "products.json"
DATA = json.loads(DATA_PATH.read_text(encoding="utf-8"))
YEAR = datetime.date.today().year
BASE = CFG["base_url"].rstrip("/")
MAKER = CFG["maker"]["name"]


def E(s):
    return html.escape(str(s), quote=True)


# --------------------------------------------------------------------------- sync

def sync_from_maker():
    """Pull current prices / availability from the maker's public Shopify feed."""
    req = urllib.request.Request(CFG["maker"]["products_feed"], headers={"User-Agent": "Mozilla/5.0 (B-Art 618 site builder)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        feed = json.load(r)["products"]
    by_handle = {p["handle"]: p for p in feed}
    changed = 0
    for p in DATA["products"]:
        live = by_handle.get(p["handle"])
        if not live:
            print(f"  ! {p['slug']}: handle not found in the maker's store (renamed or removed?)")
            continue
        v = live["variants"][0]
        price = round(float(v["price"]))
        available = any(x.get("available", True) for x in live["variants"])
        if price != p["price"] or available != p.get("available", True):
            print(f"  ~ {p['slug']}: US${p['price']} -> US${price}, available={available}")
            p["price"], p["available"] = price, available
            changed += 1
    known = {p["handle"] for p in DATA["products"]}
    for h, live in by_handle.items():
        if h not in known:
            print(f"  + new at maker, not listed here yet: {live['title']}  (handle: {h})")
    if changed:
        DATA_PATH.write_text(json.dumps(DATA, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"sync: {changed} product(s) updated")


# --------------------------------------------------------------------------- helpers

CATS = {c["key"]: c for c in DATA["categories"]}
PRODUCTS = DATA["products"]
BY_SLUG = {p["slug"]: p for p in PRODUCTS}


def price(p):
    return f'{CFG.get("currency_label", "US$")}{p["price"]:,}'


def buy_url(p):
    return CFG["affiliate"]["product_link"].replace("{handle}", p["handle"])


def img(p, file, size=""):
    return f"assets/img/products/{p['slug']}/{file}{size}.webp"


def log_spiral_path(cx, cy, r_max, turns=2.0, steps=160):
    b = math.log((1 + 5 ** 0.5) / 2) / (math.pi / 2)
    t_max = turns * 2 * math.pi
    a = r_max / math.exp(b * t_max)
    pts = []
    for i in range(steps + 1):
        t = t_max * i / steps
        r = a * math.exp(b * t)
        pts.append(f"{cx + r * math.cos(t):.2f} {cy + r * math.sin(t):.2f}")
    return "M " + " L ".join(pts)


def nautilus_svg(cls="mark", box=32, pad=1.4, stroke="currentColor", w_outer=1.15, w_sep=0.55, sep_opacity=0.8):
    """A simplified nautilus drawn from the B-Art 618 shell: about 2.6 whorls,
    a radius that triples each turn, an open body chamber and curved chamber walls."""
    b = math.log(3.0) / (2 * math.pi)
    T, rot = 2.6 * 2 * math.pi, 0.77
    a = 1 / math.exp(b * T)

    def P(t, k=1.0):
        r = a * math.exp(b * t) * k
        return r * math.cos(t + rot), r * math.sin(t + rot)

    outer = [P(1.2 + (T - 1.2) * i / 220) for i in range(221)]
    xs, ys = [x for x, _ in outer], [y for _, y in outer]
    x0, y0 = min(xs), min(ys)
    sc = (box - 2 * pad) / max(max(xs) - x0, max(ys) - y0)
    ox = (box - (max(xs) - x0) * sc) / 2
    oy = (box - (max(ys) - y0) * sc) / 2

    def f(pt):
        return f"{(pt[0] - x0) * sc + ox:.2f} {(pt[1] - y0) * sc + oy:.2f}"

    ax, ay = P(T)
    bx, by = P(T - 2 * math.pi)
    mx, my = (ax + bx) / 2, (ay + by) / 2
    lip = f"M {f((ax, ay))} Q {f((mx * .72, my * .72))} {f((bx, by))}"
    seps = []
    for k in range(15):
        t = T - 2 * math.pi * 0.42 - 2 * math.pi * 1.25 * k / 15
        if t - 2 * math.pi < 1.4:
            break
        seps.append(f"M {f(P(t))} Q {f(P(t - 0.55, 0.62))} {f(P(t - 2 * math.pi))}")
    return (
        f'<svg class="{cls}" viewBox="0 0 {box} {box}" fill="none" stroke="{stroke}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        f'<path d="M {" L ".join(f(p) for p in outer)} {lip[1:]}" stroke-width="{w_outer}"/>'
        f'<path d="{"".join(seps)}" stroke-width="{w_sep}" opacity="{sep_opacity}"/></svg>'
    )


LOGO_MARK = nautilus_svg()
WORDMARK = '<img class="wordmark-img" src="{root}assets/img/brand/wordmark.webp" width="511" height="96" alt="B-Art 618">'
SHELL_IMG = ('<img class="{cls}" src="{root}assets/img/brand/shell-gold.webp" '
             'srcset="{root}assets/img/brand/shell-gold-360.webp 360w, {root}assets/img/brand/shell-gold.webp 711w" '
             'sizes="{sizes}" width="711" height="876" alt="" loading="{loading}" decoding="async">')


ARROW = '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10h11m-4-4 4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
EXT = '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true"><path d="M7 4h9v9M16 4 5 15" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
TICK = '<svg class="ico tick" viewBox="0 0 20 20" aria-hidden="true"><path d="m5 10.5 3.2 3L15 6.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'


# --------------------------------------------------------------------------- layout

def head(title, desc, path, root, og_image=None, ld=None, noindex=False):
    canonical = f"{BASE}/{path}"
    og = og_image or "assets/img/og.jpg"
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
{robots}
<link rel="canonical" href="{E(canonical)}">
<meta name="theme-color" content="#0a0910">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{E(CFG['site_name'])}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{E(canonical)}">
<meta property="og:image" content="{E(BASE + '/' + og)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{root}assets/img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}assets/img/apple-touch-icon.png">
<link rel="preload" href="{root}assets/fonts/cormorant-garamond-normal-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{root}assets/fonts/inter-normal-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/css/site.css">
{lds}
</head>
"""


def header(root, active="", solid=False):
    def link(href, label, key):
        cur = ' aria-current="page"' if key == active else ""
        return f'<li><a href="{root}{href}"{cur}>{label}</a></li>'

    cats = "".join(link(f"shop/#{c['key']}", c["name"], c["key"]) for c in DATA["categories"])
    return f"""<body{' class="solid-header"' if solid else ''}>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header" data-header>
  <div class="announce"><p><span>Curated from <strong>{E(MAKER)}</strong></span><i>·</i><span>Handcrafted in copper, silver &amp; gold</span><i>·</i><span>Secure checkout with the maker</span></p></div>
  <nav class="nav" aria-label="Main">
    <a class="logo" href="{root}" aria-label="B-Art 618 home">{LOGO_MARK}{WORDMARK.format(root=root)}</a>
    <ul class="nav-links" id="menu">
      {link("shop/", "Shop all", "shop")}
      {cats}
      {link("#why-618", "Why 618", "why")}
      {link("stories/", "Stories", "stories")}
    </ul>
    <a class="btn btn-gold btn-sm nav-cta" href="{root}shop/">Shop now</a>
    <button class="menu-toggle" aria-expanded="false" aria-controls="menu" aria-label="Open menu" data-menu><span></span><span></span></button>
  </nav>
</header>
"""


def footer(root):
    socials = "".join(
        f'<a href="{E(u)}" target="_blank" rel="noopener">{n.title()}</a>' for n, u in CFG.get("social", {}).items() if u
    )
    contact = f'<a href="mailto:{E(CFG["contact_email"])}">{E(CFG["contact_email"])}</a>' if CFG.get("contact_email") else ""
    cats = "".join(f'<li><a href="{root}shop/#{c["key"]}">{c["name"]}</a></li>' for c in DATA["categories"])
    return f"""<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <a class="logo" href="{root}" aria-label="B-Art 618 home">{LOGO_MARK}{WORDMARK.format(root=root)}</a>
      <p>Be your own art. Tools for living in golden proportion, curated for resonance and structure.</p>
      <div class="footer-social">{socials}{contact}</div>
    </div>
    <div>
      <h4>Shop</h4>
      <ul><li><a href="{root}shop/">All pieces</a></li>{cats}</ul>
    </div>
    <div>
      <h4>B-Art 618</h4>
      <ul>
        <li><a href="{root}#why-618">Why 618</a></li>
        <li><a href="{root}stories/">Stories: the living lineage</a></li>
        <li><a href="{root}stories/dan-winter/">Stories: Dan Winter's energetics</a></li>
        <li><a href="{root}#how-it-works">How buying works</a></li>
        <li><a href="{root}disclosure/">Disclosure &amp; wellness note</a></li>
        <li><a href="{E(CFG['maker']['url'])}/pages/contact" target="_blank" rel="noopener">Product questions (maker)</a></li>
      </ul>
    </div>
  </div>
  <div class="wrap footer-legal">
    <p><strong>Affiliate disclosure:</strong> B-Art 618 is an independent affiliate of {E(MAKER)}. When you buy through links on this site you check out on the maker's store, and B-Art 618 may earn a commission at no extra cost to you. Orders, shipping and returns are handled by {E(MAKER)}.</p>
    <p>Products are offered for general wellness and exploration. They are not medical devices and are not intended to diagnose, treat, cure or prevent any disease. Descriptions reflect the maker's design intent. Prices are shown in US dollars and are confirmed at checkout.</p>
    <p class="copy">© {YEAR} B-Art 618 · www.b-art618.com</p>
  </div>
</footer>
<script src="{root}assets/js/site.js" defer></script>
</body>
</html>
"""


def card(p, root, i=0):
    a = p["images"][0]
    b = p["images"][1] if len(p["images"]) > 1 else None
    alt_img = (f'<img class="card-alt" src="{root}{img(p, b["file"], "-sq")}" alt="" loading="lazy" decoding="async" width="720" height="720">'
               if b else "")
    sold = "" if p.get("available", True) else '<span class="badge badge-out">Sold out at maker</span>'
    return f"""<a class="card reveal" href="{root}products/{p['slug']}/" data-cat="{p['category']}" data-price="{p['price']}" data-order="{i}">
  <div class="card-media" style="--bg:{a['bg']}">
    <img src="{root}{img(p, a['file'], '-sq')}" alt="{E(p['name'])}" loading="lazy" decoding="async" width="720" height="720">
    {alt_img}
    <span class="badge">{E(p['badge'])}</span>{sold}
  </div>
  <div class="card-body">
    <span class="card-cat">{E(CATS[p['category']]['name'])}</span>
    <h3 class="card-title">{E(p['name'])}</h3>
    <p class="card-tag">{E(p['tagline'])}</p>
    <div class="card-foot"><span class="price">{price(p)}</span><span class="card-go">View {ARROW}</span></div>
  </div>
</a>"""


def newsletter_block(root):
    action = CFG.get("newsletter", {}).get("action", "").strip()
    if not action:
        return f"""<div class="join-cta">
      <a class="btn btn-gold" href="{root}shop/">Explore the collection {ARROW}</a>
    </div>"""
    return f"""<form class="join-form" action="{E(action)}" method="POST" data-join>
      <label class="sr-only" for="join-email">Email address</label>
      <input id="join-email" type="email" name="email" placeholder="Your email" autocomplete="email" required>
      <button class="btn btn-gold" type="submit">Join</button>
      <p class="join-msg" role="status" aria-live="polite"></p>
    </form>"""


def write(rel, content):
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")
    print("  wrote", rel)


# --------------------------------------------------------------------------- pages

def build_home():
    root = ""
    featured = [p for p in PRODUCTS if p.get("featured")][:6]
    light = BY_SLUG["coherent-light-therapy"]
    water = [BY_SLUG[s] for s in ("biovortexer-bottle", "biovortexer-booster", "biovortexer-ovoid", "biovortexer-max-flow")]

    tiles = []
    for c in DATA["categories"]:
        p = BY_SLUG[c["cover"][0]]
        f = c["cover"][1]
        count = sum(1 for x in PRODUCTS if x["category"] == c["key"])
        tiles.append(f"""<a class="tile reveal" href="shop/#{c['key']}">
      <img src="{img(p, f)}" srcset="{img(p, f, '-640')} 640w, {img(p, f)} 1400w" sizes="(max-width: 700px) 100vw, (max-width: 1100px) 50vw, 25vw" alt="" loading="lazy" decoding="async">
      <div class="tile-body">
        <span class="tile-count">{count} piece{'s' if count != 1 else ''}</span>
        <h3>{E(c['name'])}</h3>
        <p>{E(c['blurb'])}</p>
        <span class="tile-go">Explore {ARROW}</span>
      </div>
    </a>""")

    waves = "".join(
        f'<li style="--c:{w[3]}"><span class="nm">{w[0]}<small>nm</small></span><span class="wl">{E(w[1])}</span></li>'
        for w in light["wavelengths"]
    )

    def row(label, fn):
        return f"<tr><th scope=\"row\">{label}</th>" + "".join(f"<td>{fn(p)}</td>" for p in water) + "</tr>"

    def spec(p, key):
        return E(dict(p["specs"]).get(key, "—"))

    water_table = (
        "<thead><tr><td></td>" + "".join(
            f'<th scope="col"><a href="products/{p["slug"]}/"><span class="wt-img" style="--bg:{p["images"][0]["bg"]}"><img src="{img(p, p["images"][0]["file"], "-sq")}" alt="" loading="lazy" width="720" height="720"></span>{E(p["name"])}</a></th>'
            for p in water) + "</tr></thead><tbody>"
        + row("Format", lambda p: {"biovortexer-bottle": "Portable bottle"}.get(p["slug"], "Inline filter inset"))
        + row("Connection", lambda p: spec(p, "Connection") if p["slug"] != "biovortexer-bottle" else "—")
        + row("Heart of it", lambda p: E(dict(p["specs"]).get("Core") or dict(p["specs"]).get("Material")))
        + row("Best for", lambda p: {"biovortexer-bottle": "Daily drinking water, on the go",
                                     "biovortexer-booster": "Homes &amp; small farms",
                                     "biovortexer-ovoid": "Whole-home, the maker's finest",
                                     "biovortexer-max-flow": "Agriculture, commercial, estates"}[p["slug"]])
        + row("Lead time", lambda p: spec(p, "Lead time"))
        + row("Price", lambda p: f'<strong>{price(p)}</strong>')
        + "</tbody>"
    )

    ld = [
        {"@context": "https://schema.org", "@type": "Organization", "name": CFG["site_name"], "url": BASE + "/",
         "logo": BASE + "/assets/img/apple-touch-icon.png"},
        {"@context": "https://schema.org", "@type": "WebSite", "name": CFG["site_name"], "url": BASE + "/"},
    ]

    html_ = head("B-Art 618 · Tools for living in golden proportion", CFG["description"], "", root, ld=ld) + header(root) + f"""
<main id="main">

<section class="hero" data-hero>
  <canvas class="hero-canvas" data-phyllo aria-hidden="true"></canvas>
  <div class="hero-glow" aria-hidden="true"></div>
  <div class="hero-inner">
    <div class="hero-emblem reveal" aria-hidden="true">{SHELL_IMG.format(cls="shell", root=root, sizes="140px", loading="eager")}</div>
    <p class="eyebrow reveal">φ = 1.618 · Resonance &amp; structure</p>
    <h1 class="display reveal">Live in <em class="gold-text">golden</em><br>proportion.</h1>
    <p class="hero-lede reveal">Handcrafted instruments in copper, silver and gold for your space, your water, your light and your body. Every one is drawn from the same number.</p>
    <div class="hero-ctas reveal">
      <a class="btn btn-gold" href="shop/">Explore the collection {ARROW}</a>
      <a class="btn btn-ghost" href="#why-618">Why 618?</a>
    </div>
  </div>
  <ul class="hero-trust reveal" aria-label="Highlights">
    <li><strong>11</strong> handcrafted pieces</li>
    <li><strong>4</strong> ways to bring in harmony</li>
    <li><strong>1</strong> proportion behind them all</li>
  </ul>
  <a class="scroll-cue" href="#collections" aria-label="Scroll to collections"><span></span></a>
</section>

<div class="marquee" aria-hidden="true">
  <div class="marquee-track">
    {"".join(f"<span>{t}</span><i>✦</i>" for t in ["Golden ratio", "Gold-plated copper", "Cast silver", "Lakhovsky's rings", "Schauberger's vortex", "Handcrafted to order", "φ 1.618", "Sacred geometry"] * 2)}
  </div>
</div>

<section class="section light" id="collections">
  <div class="wrap">
    <div class="section-head reveal">
      <p class="eyebrow">The collection</p>
      <h2 class="h2">Four ways to bring in <em>harmony</em></h2>
      <p class="sub">Space, water, light and body. Each collection works at a different scale, built on one shared geometry.</p>
    </div>
    <div class="tiles">
      {"".join(tiles)}
    </div>
  </div>
</section>

<section class="section dark spotlight" id="light">
  <div class="wrap spotlight-grid">
    <div class="spotlight-media reveal">
      <div class="spot-glow" aria-hidden="true"></div>
      <img src="{img(light, '04')}" srcset="{img(light, '04', '-640')} 640w, {img(light, '04')} 1400w" sizes="(max-width: 900px) 100vw, 55vw" alt="Coherent Light Therapy Device glowing red" loading="lazy" decoding="async">
    </div>
    <div class="spotlight-copy reveal">
      <p class="eyebrow">New · Launch edition</p>
      <h2 class="h2">Light, given <em>structure</em>.</h2>
      <p class="sub">The <strong>Coherent Light Therapy Device</strong> pairs five photobiomodulation wavelengths with a gold-plated, golden-ratio reflective grating that folds light into converging interference patterns.</p>
      <ul class="waves">{waves}</ul>
      <div class="spot-foot">
        <span class="price price-lg">{price(light)}</span>
        <a class="btn btn-gold" href="products/{light['slug']}/">Discover the device {ARROW}</a>
      </div>
    </div>
  </div>
</section>

<section class="section light">
  <div class="wrap">
    <div class="section-head split reveal">
      <div>
        <p class="eyebrow">Begin here</p>
        <h2 class="h2">Pieces to <em>start</em> with</h2>
      </div>
      <a class="link-arrow" href="shop/">View all {len(PRODUCTS)} pieces {ARROW}</a>
    </div>
    <div class="grid">
      {"".join(card(p, root, i) for i, p in enumerate(featured))}
    </div>
  </div>
</section>

<section class="section dark why" id="why-618">
  <div class="wrap why-grid">
    <div class="why-visual reveal" aria-hidden="true">
      {SHELL_IMG.format(cls="why-shell", root=root, sizes="(max-width: 960px) 80vw, 520px", loading="lazy")}
      <div class="phi-number"><span data-count="1.618">1.618</span></div>
    </div>
    <div class="why-copy reveal">
      <p class="eyebrow">Why 618</p>
      <h2 class="h2">The proportion of growth that <em>keeps its shape</em>.</h2>
      <p class="sub">The golden ratio, φ ≈ 1.618, shows up wherever life grows and keeps its character: in the nautilus shell of our emblem, the sunflower head, the branching of a lung and the spiral of moving water. <strong>618</strong> is its signature, and it's the measure every object here is built around.</p>
      <div class="principles">
        <article>
          <svg viewBox="0 0 40 40" aria-hidden="true"><path d="{log_spiral_path(20, 20, 17, 1.75)}" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/></svg>
          <h3>The golden ratio</h3>
          <p>Rings, spirals and spacing are set in phi, the same rhythm found in shells, seed-heads and galaxies.</p>
        </article>
        <article>
          <svg viewBox="0 0 40 40" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.2"><circle cx="20" cy="20" r="17"/><circle cx="20" cy="20" r="10.5"/><circle cx="20" cy="20" r="6.5"/><circle cx="20" cy="20" r="4"/><circle cx="20" cy="20" r="2.5"/><path d="M20 3v4" stroke-width="2.4" stroke="#0a0910"/></svg>
          <h3>Lakhovsky's rings</h3>
          <p>Open, nested oscillator rings from the 1930s, reinterpreted as precise gold-plated copper antennas.</p>
        </article>
        <article>
          <svg viewBox="0 0 40 40" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"><path d="M8 6c10 2 22 6 22 12s-12 4-12 9 8 6 10 7"/><path d="M14 6c6 2 12 5 12 10s-10 4-10 9 4 6 6 7" opacity=".55"/></svg>
          <h3>Schauberger's vortex</h3>
          <p>Water spirals inward in nature. The BioVortexer range is designed to give that motion back.</p>
        </article>
      </div>
    </div>
  </div>
</section>

<section class="section light" id="water">
  <div class="wrap">
    <div class="section-head reveal">
      <p class="eyebrow">Coherent water</p>
      <h2 class="h2">Find your <em>BioVortexer</em></h2>
      <p class="sub">Four ways to restore the spiral to water, from a bottle in your hand to a 1½-inch line feeding a farm.</p>
    </div>
    <div class="table-scroll reveal">
      <table class="water-table">{water_table}</table>
    </div>
  </div>
</section>

<section class="section dark materials">
  <div class="wrap">
    <div class="section-head reveal">
      <p class="eyebrow">Materials</p>
      <h2 class="h2">Made from the <em>conductors</em> of the ancient world</h2>
    </div>
    <div class="metals">
      <article class="metal reveal"><span class="orb orb-copper" aria-hidden="true"></span><h3>Copper</h3><p>One of the most conductive metals on Earth. It forms the antenna body of every Harmonizer and the vortex cores of the BioVortexer range.</p></article>
      <article class="metal reveal"><span class="orb orb-silver" aria-hidden="true"></span><h3>Silver</h3><p>Valued in water vessels across many ancient cultures. It's traditionally cast with copper into the Bio-Impeller, the heart of the water tools.</p></article>
      <article class="metal reveal"><span class="orb orb-gold" aria-hidden="true"></span><h3>Gold</h3><p>Bright, stable and highly reflective across red and near-infrared light. It plates the geometry so it stays beautiful for years.</p></article>
    </div>
  </div>
</section>

<section class="section light" id="how-it-works">
  <div class="wrap">
    <div class="section-head reveal">
      <p class="eyebrow">How buying works</p>
      <h2 class="h2">Curated here. <em>Made</em> by the maker.</h2>
    </div>
    <ol class="steps">
      <li class="reveal"><span class="step-n">01</span><h3>Choose your piece</h3><p>Browse the collection here and find what fits your space, your water, your light or your body.</p></li>
      <li class="reveal"><span class="step-n">02</span><h3>Check out securely</h3><p>The buy button takes you to the maker's own store at bioenergetics.co to pay.</p></li>
      <li class="reveal"><span class="step-n">03</span><h3>Handcrafted &amp; shipped</h3><p>The maker crafts and ships your order. Many pieces are made to order, and lead times are shown on each product.</p></li>
    </ol>
    <p class="fine center reveal">B-Art 618 is an independent affiliate and may earn a commission on purchases, at no extra cost to you. <a href="disclosure/">Read the disclosure</a>.</p>
  </div>
</section>

<section class="section dark join" id="join">
  <div class="wrap narrow center">
    <svg class="join-mark" viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="{log_spiral_path(16, 16, 14, 2.25)}" stroke="currentColor" stroke-width=".8"/></svg>
    <blockquote class="quote reveal">“Shape is not decoration. It is the language through which nature speaks.”</blockquote>
    <h2 class="h3 reveal">Be your own art.</h2>
    <p class="sub reveal">New pieces, launch editions and the ideas behind them, as B-Art 618 grows.</p>
    <div class="reveal">{newsletter_block(root)}</div>
  </div>
</section>

</main>
""" + footer(root)
    write("index.html", html_)


def build_shop():
    root = "../"
    chips = [f'<button class="chip is-active" data-filter="all" aria-pressed="true">All <span>{len(PRODUCTS)}</span></button>']
    for c in DATA["categories"]:
        n = sum(1 for p in PRODUCTS if p["category"] == c["key"])
        chips.append(f'<button class="chip" data-filter="{c["key"]}" aria-pressed="false">{E(c["name"])} <span>{n}</span></button>')
    intros = "".join(
        f'<div class="cat-intro" data-intro="{c["key"]}" hidden><h2 class="h3">{E(c["title"])}</h2><p>{E(c["blurb"])}</p></div>'
        for c in DATA["categories"]
    )
    order = sorted(PRODUCTS, key=lambda p: (not p.get("featured"), ["light", "space", "water", "wear"].index(p["category"])))
    body = head("Shop the collection · B-Art 618",
                "Golden-ratio harmonizers, BioVortexer water tools, coherent light therapy and sacred-geometry jewellery, handcrafted by Bio Arc Energetics.",
                "shop/", root) + header(root, "shop") + f"""
<main id="main">
  <section class="page-hero">
    <canvas class="hero-canvas" data-phyllo data-density="0.55" aria-hidden="true"></canvas>
    <div class="wrap">
      <p class="eyebrow">Shop</p>
      <h1 class="display-sm">The <em class="gold-text">collection</em></h1>
      <p class="sub">{len(PRODUCTS)} handcrafted pieces in copper, silver and gold, each built around the golden ratio.</p>
    </div>
  </section>
  <section class="section light shop">
    <div class="wrap">
      <div class="toolbar">
        <div class="chips" role="group" aria-label="Filter by collection">{"".join(chips)}</div>
        <label class="sort">Sort
          <select data-sort>
            <option value="order">Featured</option>
            <option value="asc">Price: low to high</option>
            <option value="desc">Price: high to low</option>
          </select>
        </label>
      </div>
      {intros}
      <div class="grid" data-grid>
        {"".join(card(p, root, i) for i, p in enumerate(order))}
      </div>
      <p class="fine center">Prices are in US dollars as listed by {E(MAKER)} and are confirmed at checkout. B-Art 618 may earn a commission on purchases. <a href="../disclosure/">Disclosure</a>.</p>
    </div>
  </section>
</main>
""" + footer(root)
    write("shop/index.html", body)


def build_product(p):
    root = "../../"
    cat = CATS[p["category"]]
    imgs = p["images"]
    slides = "".join(
        f'<figure class="slide{" is-active" if i == 0 else ""}" style="--bg:{m["bg"]}">'
        f'<img src="{root}{img(p, m["file"])}" srcset="{root}{img(p, m["file"], "-640")} 640w, {root}{img(p, m["file"])} 1400w" '
        f'sizes="(max-width: 900px) 100vw, 55vw" width="{m["w"]}" height="{m["h"]}" '
        f'alt="{E(p["name"])}, image {i + 1} of {len(imgs)}" {"fetchpriority=high" if i == 0 else "loading=lazy"} decoding="async"></figure>'
        for i, m in enumerate(imgs)
    )
    thumbs = "".join(
        f'<button class="thumb{" is-active" if i == 0 else ""}" data-go="{i}" aria-label="Show image {i + 1}" style="--bg:{m["bg"]}">'
        f'<img src="{root}{img(p, m["file"], "-th")}" alt="" loading="lazy" width="200" height="200"></button>'
        for i, m in enumerate(imgs)
    )
    nav = ('<button class="g-btn g-prev" data-prev aria-label="Previous image">‹</button>'
           '<button class="g-btn g-next" data-next aria-label="Next image">›</button>'
           f'<span class="g-count"><span data-current>1</span> / {len(imgs)}</span>') if len(imgs) > 1 else ""

    ticks = "".join(f"<li>{TICK}<span>{E(h)}</span></li>" for h in p["highlights"])
    specs = "".join(f"<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>" for k, v in p["specs"])
    avail = p.get("available", True)
    stock = ('<span class="stock">Available from the maker</span>' if avail
             else '<span class="stock out">Currently sold out at the maker</span>')
    url = buy_url(p)
    buy_label = f"Buy at {E(MAKER)}" if avail else f"View at {E(MAKER)}"

    waves = ""
    if p.get("wavelengths"):
        waves = '<section class="section dark"><div class="wrap"><div class="section-head reveal"><p class="eyebrow">Spectrum</p><h2 class="h2">Five wavelengths, <em>five depths</em></h2></div><ol class="spectrum">' + "".join(
            f'<li class="reveal" style="--c:{w[3]}"><span class="nm">{w[0]}<small>nm</small></span><h3>{E(w[1])}</h3><p>{E(w[2])}</p></li>'
            for w in p["wavelengths"]) + "</ol></div></section>"

    story = list(p.get("sections", [])) + list(DATA["shared"].get(p.get("story", ""), []))
    story_html = "".join(
        f'<article class="story reveal"><span class="story-n">{i + 1:02d}</span><h3>{E(s["h"])}</h3><p>{E(s["p"])}</p></article>'
        for i, s in enumerate(story)
    )
    uses = ""
    if p.get("uses"):
        uses = '<div class="uses reveal"><h3 class="h3">Where to use it</h3><ul>' + "".join(f"<li>{E(u)}</li>" for u in p["uses"]) + "</ul></div>"
    note = f'<p class="maker-note reveal">{E(p["note"])}</p>' if p.get("note") else ""

    related = [x for x in PRODUCTS if x["category"] == p["category"] and x["slug"] != p["slug"]]
    related += [x for x in PRODUCTS if x["category"] != p["category"] and x.get("featured") and x not in related]
    related = related[:4]

    ld = [
        {"@context": "https://schema.org", "@type": "Product", "name": p["name"], "description": p["summary"],
         "image": [f"{BASE}/{img(p, m['file'])}" for m in imgs[:4]], "brand": {"@type": "Brand", "name": MAKER},
         "offers": {"@type": "Offer", "price": f"{p['price']:.2f}", "priceCurrency": "USD", "url": f"{BASE}/products/{p['slug']}/",
                    "availability": "https://schema.org/InStock" if avail else "https://schema.org/OutOfStock"}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Shop", "item": f"{BASE}/shop/"},
            {"@type": "ListItem", "position": 2, "name": cat["name"], "item": f"{BASE}/shop/#{cat['key']}"},
            {"@type": "ListItem", "position": 3, "name": p["name"]}]},
    ]

    body = head(f"{p['name']} · B-Art 618", f"{p['tagline']} {p['summary']}"[:300], f"products/{p['slug']}/", root,
                og_image=img(p, imgs[0]["file"]), ld=ld) + header(root, p["category"], solid=True) + f"""
<main id="main" class="product-page">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="{root}shop/">Shop</a><span>/</span><a href="{root}shop/#{cat['key']}">{E(cat['name'])}</a><span>/</span><span aria-current="page">{E(p['name'])}</span></nav>
    <div class="pdp">
      <div class="gallery" data-gallery>
        <div class="stage">{slides}{nav}</div>
        {f'<div class="thumbs">{thumbs}</div>' if len(imgs) > 1 else ''}
      </div>
      <div class="buybox">
        <p class="eyebrow">{E(cat['name'])} <span class="dot">·</span> {E(p['badge'])}</p>
        <h1 class="pdp-title">{E(p['name'])}</h1>
        <p class="pdp-tagline">{E(p['tagline'])}</p>
        <div class="price-row"><span class="price price-lg">{price(p)}</span>{stock}</div>
        <p class="pdp-summary">{E(p['summary'])}</p>
        <a class="btn btn-gold btn-block" href="{E(url)}" target="_blank" rel="sponsored noopener" data-buy>{buy_label} {EXT}</a>
        {f'<p class="fine code-note">Code <strong>{E(CFG["affiliate"]["discount_code"])}</strong> is applied for you: {E(CFG["affiliate"].get("discount_text", ""))}.</p>' if CFG["affiliate"].get("discount_code") else ''}
        <p class="fine">You'll check out securely on bioenergetics.co, and the maker ships direct. B-Art 618 may earn a commission at no extra cost to you. <a href="{root}disclosure/">Disclosure</a></p>
        <ul class="ticks">{ticks}</ul>
        <dl class="specs">{specs}</dl>
      </div>
    </div>
  </div>
  {waves}
  <section class="section light">
    <div class="wrap">
      <div class="section-head reveal"><p class="eyebrow">The story</p><h2 class="h2">Behind the <em>design</em></h2></div>
      <div class="stories">{story_html}</div>
      {uses}
      {note}
    </div>
  </section>
  <section class="section light related">
    <div class="wrap">
      <div class="section-head split reveal"><div><p class="eyebrow">Keep exploring</p><h2 class="h2">You may also <em>resonate</em> with</h2></div><a class="link-arrow" href="{root}shop/">All pieces {ARROW}</a></div>
      <div class="grid grid-4">{"".join(card(x, root, i) for i, x in enumerate(related))}</div>
      <p class="fine center">Offered for general wellness and exploration. This product is not a medical device and is not intended to diagnose, treat, cure or prevent any disease.</p>
    </div>
  </section>
  <div class="buybar" data-buybar aria-hidden="true">
    <div><strong>{E(p['name'])}</strong><span>{price(p)}</span></div>
    <a class="btn btn-gold btn-sm" href="{E(url)}" target="_blank" rel="sponsored noopener" tabindex="-1">Buy {EXT}</a>
  </div>
</main>
""" + footer(root)
    write(f"products/{p['slug']}/index.html", body)


def build_disclosure():
    root = "../"
    body = head("Disclosure & wellness note · B-Art 618",
                "How B-Art 618 works with Bio Arc Energetics, how purchases and commissions work, and our general wellness note.",
                "disclosure/", root) + header(root) + f"""
<main id="main">
  <section class="page-hero compact">
    <div class="wrap"><p class="eyebrow">Transparency</p><h1 class="display-sm">Disclosure &amp; <em class="gold-text">wellness note</em></h1></div>
  </section>
  <section class="section light prose-section">
    <div class="wrap prose">
      <h2>Who we are</h2>
      <p>B-Art 618 (www.b-art618.com) is an independent curator and affiliate of {E(MAKER)}. We are not the manufacturer, and this site is not operated by {E(MAKER)}. Product names, photographs and technical details belong to the maker and are used under our affiliate relationship.</p>
      <h2>How purchases work</h2>
      <p>When you select <em>Buy</em>, you are taken to {E(MAKER)}'s own store at bioenergetics.co. Payment, order confirmation, shipping, warranty, returns and customer service are all provided by the maker under their store policies. Please read those policies before you buy.</p>
      <h2>Commissions</h2>
      <p>If you buy after following a link from this site, B-Art 618 may receive a commission from {E(MAKER)}. It costs you nothing extra. We only feature pieces that fit the B-Art philosophy of resonance and structure.</p>
      <h2>Prices &amp; availability</h2>
      <p>Prices are shown in US dollars as listed by the maker at the time this site was last updated. The price, currency and availability shown at checkout on bioenergetics.co are final. Many pieces are handcrafted to order, and lead times are set by the maker.</p>
      <h2>General wellness note</h2>
      <p>The products featured here are offered for general wellness, design and personal exploration. They are not medical devices, and they are not intended to diagnose, treat, cure or prevent any disease. Descriptions reflect the maker's design principles and intent, including ideas such as structured water and EMF harmonisation, which remain areas of ongoing research and debate. They are not proven health outcomes. Always follow the maker's instructions, and talk to a qualified health professional about any health concern. Never use these products in place of medical care.</p>
      <h2>Privacy</h2>
      <p>This site doesn't use its own tracking cookies. When you visit bioenergetics.co, the maker's store may set cookies, including the affiliate cookie that credits B-Art 618 with your purchase, under the maker's privacy policy.</p>
    </div>
  </section>
</main>
""" + footer(root)
    write("disclosure/index.html", body)


def build_404():
    root = "/"
    body = head("Page not found · B-Art 618", "This page could not be found.", "404.html", root, noindex=True) + header(root) + f"""
<main id="main">
  <section class="hero hero-404">
    <canvas class="hero-canvas" data-phyllo aria-hidden="true"></canvas>
    <div class="hero-inner">
      <p class="eyebrow">404</p>
      <h1 class="display-sm">This path spiralled <em class="gold-text">away</em>.</h1>
      <p class="hero-lede">The page you're looking for isn't here, but the collection is.</p>
      <div class="hero-ctas"><a class="btn btn-gold" href="/shop/">Shop the collection {ARROW}</a><a class="btn btn-ghost" href="/">Home</a></div>
    </div>
  </section>
</main>
""" + footer(root)
    write("404.html", body)


def build_meta_files():
    today = datetime.date.today().isoformat()
    urls = ["", "shop/", "disclosure/", "stories/", "stories/dan-winter/"] + [f"products/{p['slug']}/" for p in PRODUCTS]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"  <url><loc>{BASE}/{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n"
    write("sitemap.xml", sm)
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    write("CNAME", BASE.split("://", 1)[1] + "\n")
    write(".nojekyll", "")
    fav = nautilus_svg(cls="", box=32, pad=5, stroke="#e6d3a3", w_outer=1.6, w_sep=0.8, sep_opacity=0.85).replace(
        '<svg class=""', '<svg xmlns="http://www.w3.org/2000/svg"').replace(
        ' aria-hidden="true">', '><rect width="32" height="32" rx="7" fill="#0a0910" stroke="none"/>', 1) + "\n"
    write("assets/img/favicon.svg", fav)


def main():
    if "--sync" in sys.argv:
        sync_from_maker()
    print("building…")
    build_home()
    build_shop()
    for p in PRODUCTS:
        build_product(p)
    build_disclosure()
    build_404()
    build_meta_files()
    print("done.")


if __name__ == "__main__":
    main()
