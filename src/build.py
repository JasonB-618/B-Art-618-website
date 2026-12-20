#!/usr/bin/env python3
"""Build the B-Art618 static site from src/config.json, src/products.json and src/content/*.md.

    python3 src/build.py           rebuild every page
    python3 src/build.py --sync    refresh US$ and A$ prices and availability from the maker's store first

No third-party packages are needed. Output is plain HTML written next to this
folder (index.html, shop/, products/<slug>/, the golden-ratio learning pages, disclosure/,
404.html, sitemap.xml).
"""
import datetime
import html
import json
import math
import re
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

UA = "Mozilla/5.0 (B-Art618 site builder)"


def maker_aud_price(handle):
    """The maker's own A$ price for a product: what their checkout charges Australian shoppers."""
    req = urllib.request.Request(f"{CFG['maker']['url']}/products/{handle}.js",
                                 headers={"User-Agent": UA, "Cookie": "cart_currency=AUD; localization=AU"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return round(json.load(r)["price"] / 100)


def sync_from_maker():
    """Pull current prices / availability from the maker's public Shopify feed."""
    req = urllib.request.Request(CFG["maker"]["products_feed"], headers={"User-Agent": UA})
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
        try:
            aud = maker_aud_price(p["handle"])
        except Exception as e:  # keep the last known A$ price if the lookup fails
            print(f"  ! {p['slug']}: A$ price lookup failed ({e}); keeping A${p.get('price_aud')}")
            aud = p.get("price_aud")
        if price != p["price"] or available != p.get("available", True) or aud != p.get("price_aud"):
            print(f"  ~ {p['slug']}: US${p['price']} -> US${price}, A${p.get('price_aud')} -> A${aud}, available={available}")
            p["price"], p["price_aud"], p["available"] = price, aud, available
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


def price_value(p):
    """The price shown to shoppers: the maker's A$ price."""
    return p["price_aud"]


def price(p):
    return f'{CFG.get("currency_label", "A$")}{price_value(p):,}'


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
    """A simplified nautilus drawn from the B-Art618 shell: about 2.6 whorls,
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
WORDMARK = '<img class="wordmark-img" src="{root}assets/img/brand/wordmark.webp" width="466" height="96" alt="B-Art618">'
SHELL_IMG = ('<img class="{cls}" src="{root}assets/img/brand/shell-gold.webp" '
             'srcset="{root}assets/img/brand/shell-gold-360.webp 360w, {root}assets/img/brand/shell-gold.webp 711w" '
             'sizes="{sizes}" width="711" height="876" alt="" loading="{loading}" decoding="async">')


def shell_spiral_svg():
    """A true golden spiral (radius x1.618 every quarter turn) laid over shell-gold.webp (711 x 876).
    Pole and size were fitted to the shell's outer wall, so the line follows the body whorl
    from the lip round to the coil, then winds inward to its centre."""
    cx, cy, ln_a, end = 468, 596, 5.0942, 4.45
    b = math.log((1 + 5 ** 0.5) / 2) / (math.pi / 2)
    pts, t = [], end
    while True:
        r = math.exp(ln_a + b * t)
        pts.append(f"{cx + r * math.cos(t):.1f} {cy + r * math.sin(t):.1f}")
        if r < 1.2:
            break
        t -= 0.03
    return ('<svg class="why-spiral" viewBox="0 0 711 876" aria-hidden="true">'
            f'<path d="M {" L ".join(pts)}" pathLength="1"/></svg>')


SHELL_SPIRAL = shell_spiral_svg()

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

    learn = "".join(link(pg["path"], pg["nav"], pg["key"]) for pg in PAGES if pg["key"] in NAV_PAGES)
    shop_active = "shop" if active in CATS or active == "shop" else ""
    return f"""<body{' class="solid-header"' if solid else ''}>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header" data-header>
  <div class="announce"><p><span>Biomimicry · biogeometry · sacred geometry</span><i>·</i><span>Curated from <strong>{E(MAKER)}</strong></span><i>·</i><span>Prices in A$</span></p></div>
  <nav class="nav" aria-label="Main">
    <a class="logo" href="{root}" aria-label="B-Art618 home">{LOGO_MARK}{WORDMARK.format(root=root)}</a>
    <ul class="nav-links" id="menu">
      {learn}
      {link("shop/", "Shop all", shop_active)}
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
    learn = "".join(f'<li><a href="{root}{pg["path"]}">{E(pg["nav"])}</a></li>' for pg in TUNNEL)
    return f"""<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <a class="logo" href="{root}" aria-label="B-Art618 home">{LOGO_MARK}{WORDMARK.format(root=root)}</a>
      <p><em>Be Art.</em> We are the art. B-Art618 curates biomimicry, biogeometry and sacred-geometry artefacts: tools for living in natural harmony.</p>
      <div class="footer-social">{socials}{contact}</div>
    </div>
    <div>
      <h4>Shop</h4>
      <ul><li><a href="{root}shop/">All pieces</a></li>{cats}</ul>
    </div>
    <div>
      <h4>Learn</h4>
      <ul>{learn}</ul>
    </div>
    <div>
      <h4>B-Art618</h4>
      <ul>
        <li><a href="{root}why-618/">Why 618</a></li>
        <li><a href="{root}#how-it-works">How buying works</a></li>
        <li><a href="{root}disclosure/">Disclosure &amp; wellness note</a></li>
        <li><a href="{E(CFG['maker']['url'])}/pages/contact" target="_blank" rel="noopener">Product questions (maker)</a></li>
      </ul>
    </div>
  </div>
  <div class="wrap footer-legal">
    <p><strong>Affiliate disclosure:</strong> B-Art618 is an independent affiliate of {E(MAKER)}. When you buy through links on this site you check out on the maker's store, and B-Art618 may earn a commission at no extra cost to you. Orders, shipping and returns are handled by {E(MAKER)}.</p>
    <p>Products are offered as design objects, inspired by natural geometry. They are not medical devices, make no health claims and are not intended to diagnose, treat, cure or prevent any disease. Descriptions reflect the maker's design intent. Prices are the maker's Australian-dollar prices; the final price, GST and delivery are confirmed at the maker's checkout.</p>
    <p class="copy">© {YEAR} B-Art618 · B-Art618.com</p>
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
    return f"""<a class="card reveal" href="{root}products/{p['slug']}/" data-cat="{p['category']}" data-price="{price_value(p)}" data-order="{i}">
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


# --------------------------------------------------------------------------- learning pages
#
# Each file in src/content/ is one page: a front-matter block between --- lines, then markdown.
# Pages with a "step" form the learning tunnel (1 -> 7, then the shop). Supported markdown:
# ## and ### headings, paragraphs, - and 1. lists, | tables |, **bold**, *italic*, [links](url),
# :::evidence / :::often / :::philosophy / :::history callouts (closed with :::) and {{figure:name}}.

CONTENT = SRC / "content"
NAV_PAGES = ("golden-ratio", "nature", "sacred-geometry", "biogeometry", "why-618")


def load_pages():
    pages = []
    for f in sorted(CONTENT.glob("*.md")):
        text = f.read_text(encoding="utf-8")
        _, fm, body = text.split("---\n", 2)
        meta = {}
        for line in fm.strip().splitlines():
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
        meta["key"] = f.stem
        meta["step"] = int(meta["step"]) if meta.get("step") else None
        meta["products"] = [s.strip() for s in meta.get("products", "").split(",") if s.strip()]
        for s in meta["products"]:
            if s not in BY_SLUG:
                sys.exit(f"{f.name}: unknown product slug '{s}'")
        meta["body"] = body
        pages.append(meta)
    return sorted(pages, key=lambda p: (p["step"] is None, p["step"] or 0))


PAGES = load_pages()
TUNNEL = [p for p in PAGES if p["step"]]
SHOP_STEP = {"key": "shop", "path": "shop/", "nav": "Shop", "step": len(TUNNEL) + 1,
             "heading": "The *collection*", "lede": "Pieces that carry the golden proportion, mapped to every layer."}


def heading_html(s):
    return re.sub(r"\*(.+?)\*", r'<em class="gold-text">\1</em>', E(s))


def plain(s):
    return s.replace("*", "")


def inline(s, root):
    s = E(s)

    def link(m):
        text, href = m.group(1), m.group(2)
        if href.startswith("/"):
            return f'<a href="{root}{href[1:]}">{text}</a>'
        return f'<a href="{href}" target="_blank" rel="noopener">{text}</a>'

    s = re.sub(r"\[([^\]]+)\]\(((?:[^()\s]|\([^()\s]*\))+)\)", link, s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"<em>\1</em>", s)
    return s


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


CALLOUTS = {"evidence": "callout-evidence", "often": "callout-often", "philosophy": "callout-philosophy",
            "history": "callout-history"}


def markdown(md, root):
    lines = md.strip("\n").splitlines()
    out, i, in_sources = [], 0, False
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith("## "):
            title = line[3:].strip()
            if title.lower() == "sources":
                out.append(f'<div class="sources"><h2 id="sources">{E(title)}</h2>')
                in_sources = True
            else:
                out.append(f'<h2 id="{slugify(title)}">{inline(title, root)}</h2>')
            i += 1
        elif line.startswith("### "):
            out.append(f"<h3>{inline(line[4:].strip(), root)}</h3>")
            i += 1
        elif line.startswith(":::"):
            kind, _, label = line[3:].partition(" ")
            j = i + 1
            while lines[j].strip() != ":::":
                j += 1
            inner = markdown("\n".join(lines[i + 1:j]), root)
            out.append(f'<aside class="callout {CALLOUTS[kind]}"><p class="callout-label">{E(label)}</p>{inner}</aside>')
            i = j + 1
        elif line.startswith("{{figure:"):
            out.append(figure(line.strip()[9:-2]))
            i += 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head_, body_ = rows[0], [r for r in rows[2:]]
            out.append('<div class="table-scroll"><table class="data-table"><thead><tr>' + "".join(f"<th scope=\"col\">{inline(c, root)}</th>" for c in head_)
                       + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{inline(c, root)}</td>" for c in r) + "</tr>" for r in body_)
                       + "</tbody></table></div>")
        elif re.match(r"(- |\d+\. )", line):
            ordered = not line.startswith("- ")
            items = []
            while i < len(lines) and re.match(r"(- |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i]))
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x, root)}</li>" for x in items) + f"</{tag}>")
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r"(#|:::|\{\{|\||- |\d+\. )", lines[i]):
                para.append(lines[i].strip())
                i += 1
            out.append(f"<p>{inline(' '.join(para), root)}</p>")
    if in_sources:
        out.append("</div>")
    return "\n".join(out)


# ----- figures (drawn here, so they stay sharp and weigh almost nothing)

PHI = (1 + 5 ** 0.5) / 2
GOLD, INK = "#b08a45", "#16142a"


def _svg(w, h, inner, label):
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{E(label)}" xmlns="http://www.w3.org/2000/svg" '
            f'font-family="Inter, sans-serif">{inner}</svg>')


def fig_golden_line():
    W, x0, x1 = 600, 40, 560
    xa = x0 + (x1 - x0) / PHI
    t = lambda x, y, s, size=15, c=INK: f'<text x="{x:.1f}" y="{y}" text-anchor="middle" font-size="{size}" fill="{c}">{s}</text>'
    inner = (f'<line x1="{x0}" y1="70" x2="{x1}" y2="70" stroke="{INK}" stroke-width="2"/>'
             f'<line x1="{x0}" y1="60" x2="{x0}" y2="80" stroke="{INK}" stroke-width="2"/><line x1="{x1}" y1="60" x2="{x1}" y2="80" stroke="{INK}" stroke-width="2"/>'
             f'<line x1="{xa:.1f}" y1="56" x2="{xa:.1f}" y2="84" stroke="{GOLD}" stroke-width="3"/>'
             f'<path d="M{x0} 40 H{x1}" stroke="{GOLD}" stroke-width="1" stroke-dasharray="3 4"/>'
             + t((x0 + x1) / 2, 32, "a + b", 15, GOLD) + t((x0 + xa) / 2, 106, "a ≈ 0.618") + t((xa + x1) / 2, 106, "b ≈ 0.382")
             + t(W / 2, 142, "(a + b) ÷ a  =  a ÷ b  =  φ ≈ 1.618", 16, GOLD))
    return _svg(W, 160, inner, "A line cut in the golden ratio: the whole is to the longer part as the longer part is to the shorter.")


def fig_golden_angle():
    cx, cy, r = 150, 150, 110
    a = math.radians(360 / PHI ** 2)
    x, y = cx + r * math.cos(-math.pi / 2 + a), cy + r * math.sin(-math.pi / 2 + a)
    inner = (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{INK}" stroke-opacity=".25" stroke-width="2"/>'
             f'<path d="M{cx} {cy} L{cx} {cy - r} A{r} {r} 0 0 1 {x:.1f} {y:.1f} Z" fill="{GOLD}" fill-opacity=".28" stroke="{GOLD}" stroke-width="2"/>'
             f'<text x="{cx + 52}" y="{cy - 8}" font-size="17" fill="{INK}">137.5°</text>'
             f'<text x="{cx - 92}" y="{cy + 40}" font-size="15" fill="{INK}" fill-opacity=".7">222.5°</text>'
             f'<text x="330" y="120" font-size="15" fill="{INK}">360° × (1 − 0.618)</text>'
             f'<text x="330" y="146" font-size="15" fill="{INK}">≈ 137.5°, the golden angle</text>'
             f'<text x="330" y="186" font-size="13" fill="{INK}" fill-opacity=".7">222.5 ÷ 137.5 ≈ 1.618</text>')
    return _svg(600, 300, inner, "The golden angle: about 137.5 degrees, the smaller part of a full turn split in the golden ratio.")


def fig_sunflower():
    pts = []
    for n in range(1, 520):
        r = 6.2 * n ** 0.5
        t = n * math.radians(360 / PHI ** 2)
        pts.append(f'<circle cx="{150 + r * math.cos(t):.1f}" cy="{150 + r * math.sin(t):.1f}" r="{1.4 + n / 300:.2f}"/>')
    return _svg(300, 300, f'<g fill="{GOLD}">{"".join(pts)}</g>',
                "Seeds placed one after another at the golden angle form interlocking spirals, like a sunflower head.")


def _squares(n):
    """Whirling squares of a golden rectangle (phi x 1) and the quarter-arcs through them."""
    x, y, w, h = 0.0, 0.0, PHI, 1.0
    squares, arcs, a = [], [], (0.0, 1.0)
    for k in range(n):
        d = k % 4
        if d == 0:
            s = h; squares.append((x, y, s)); nxt = (x + s, y); x += s; w -= s
        elif d == 1:
            s = w; squares.append((x, y, s)); nxt = (x + s, y + s); y += s; h -= s
        elif d == 2:
            s = h; squares.append((x + w - s, y, s)); nxt = (x + w - s, y + s); w -= s
        else:
            s = w; squares.append((x, y + h - s, s)); nxt = (x, y + h - s); h -= s
        arcs.append((a, nxt, s))
        a = nxt
    return squares, arcs


def fig_golden_spiral(n=10, spiral=True):
    k = 360
    squares, arcs = _squares(n)
    sq = "".join(f'<rect x="{20 + a * k:.2f}" y="{20 + b * k:.2f}" width="{s * k:.2f}" height="{s * k:.2f}"/>' for a, b, s in squares)
    path = f"M{20 + arcs[0][0][0] * k:.2f} {20 + arcs[0][0][1] * k:.2f} " + " ".join(
        f"A{s * k:.2f} {s * k:.2f} 0 0 1 {20 + b[0] * k:.2f} {20 + b[1] * k:.2f}" for _, b, s in arcs)
    inner = (f'<rect x="20" y="20" width="{PHI * k:.2f}" height="{k}" fill="none" stroke="{INK}" stroke-width="2"/>'
             f'<g fill="none" stroke="{INK}" stroke-opacity=".35" stroke-width="1.2">{sq}</g>'
             + (f'<path d="{path}" fill="none" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>' if spiral else ""))
    return _svg(round(PHI * k + 40), k + 40, inner,
                "A golden rectangle divided into squares, with a spiral drawn through them: each smaller rectangle is the same shape, 0.618 times the size.")


def fig_golden_rectangle():
    k = 300
    inner = (f'<rect x="20" y="20" width="{PHI * k:.1f}" height="{k}" fill="{GOLD}" fill-opacity=".10" stroke="{INK}" stroke-width="2"/>'
             f'<line x1="{20 + k}" y1="20" x2="{20 + k}" y2="{20 + k}" stroke="{GOLD}" stroke-width="2.5"/>'
             f'<text x="{20 + k / 2}" y="{20 + k / 2 + 6}" text-anchor="middle" font-size="18" fill="{INK}">1 × 1 square</text>'
             f'<text x="{20 + k + (PHI - 1) * k / 2:.1f}" y="{20 + k / 2 - 6}" text-anchor="middle" font-size="15" fill="{INK}">smaller golden</text>'
             f'<text x="{20 + k + (PHI - 1) * k / 2:.1f}" y="{20 + k / 2 + 16}" text-anchor="middle" font-size="15" fill="{INK}">rectangle</text>'
             f'<text x="{20 + PHI * k / 2:.1f}" y="{k + 50}" text-anchor="middle" font-size="16" fill="{GOLD}">1.618 : 1</text>')
    return _svg(round(PHI * k + 40), k + 64, inner,
                "A golden rectangle, 1.618 by 1: remove a square and the piece left over is a smaller golden rectangle.")


def fig_pentagram():
    cx, cy, R = 150, 158, 130
    P = [(cx + R * math.cos(math.radians(-90 + 72 * i)), cy + R * math.sin(math.radians(-90 + 72 * i))) for i in range(5)]
    pent = " ".join(f"{x:.1f},{y:.1f}" for x, y in P)
    star = " ".join(f"{P[(2 * i) % 5][0]:.1f},{P[(2 * i) % 5][1]:.1f}" for i in range(5))
    r_in = R * math.cos(math.radians(72)) / math.cos(math.radians(36))
    Q = [(cx + r_in * math.cos(math.radians(90 + 72 * i)), cy + r_in * math.sin(math.radians(90 + 72 * i))) for i in range(5)]
    inner_p = " ".join(f"{x:.1f},{y:.1f}" for x, y in Q)
    inner = (f'<polygon points="{pent}" fill="none" stroke="{INK}" stroke-opacity=".45" stroke-width="2"/>'
             f'<polygon points="{star}" fill="none" stroke="{GOLD}" stroke-width="2.5" stroke-linejoin="round"/>'
             f'<polygon points="{inner_p}" fill="{GOLD}" fill-opacity=".18" stroke="none"/>'
             f'<text x="330" y="120" font-size="15" fill="{INK}">diagonal ÷ side = φ ≈ 1.618</text>'
             f'<text x="330" y="148" font-size="15" fill="{INK}">every crossing cuts a line</text>'
             f'<text x="330" y="170" font-size="15" fill="{INK}">in the golden ratio</text>')
    return _svg(600, 300, inner, "A regular pentagon and pentagram: the diagonals are 1.618 times the sides, and each crossing divides them in the golden ratio.")


def fig_flower_of_life():
    r, cx, cy = 40, 150, 150
    centres = {(0, 0)}
    for ring in range(2):
        for (q, s) in list(centres):
            for dq, ds in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1)):
                centres.add((q + dq, s + ds))
    circ = []
    for q, s in centres:
        x = cx + r * (q + s / 2)
        y = cy + r * s * 3 ** 0.5 / 2
        circ.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}"/>')
    inner = (f'<g fill="none" stroke="{GOLD}" stroke-width="1.6">{"".join(circ)}</g>'
             f'<circle cx="{cx}" cy="{cy}" r="{3 * r}" fill="none" stroke="{INK}" stroke-width="2"/>')
    return _svg(300, 300, inner, "The Flower of Life: nineteen equal overlapping circles inside a larger circle.")


def fig_split_rings():
    """Lakhovsky-style nested open rings: each ring has a gap, and neighbouring gaps face opposite ways."""
    cx, cy, gap = 150, 150, math.radians(16)
    rings = []
    for i, r in enumerate((128, 104, 82, 62, 44, 28, 15)):
        mid = -math.pi / 2 if i % 2 == 0 else math.pi / 2
        a0, a1 = mid + gap / 2, mid + 2 * math.pi - gap / 2
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        rings.append(f'<path d="M{x0:.1f} {y0:.1f} A{r} {r} 0 1 1 {x1:.1f} {y1:.1f}"/>')
    inner = f'<g fill="none" stroke="{GOLD}" stroke-width="5" stroke-linecap="round">{"".join(rings)}</g>'
    return _svg(300, 300, inner, "Lakhovsky's oscillating circuits: nested open rings, each with a gap, the gaps of neighbouring rings facing opposite ways.")


FIGURES = {
    "golden-line": (fig_golden_line, "Cut a line so the whole is to the longer part as the longer part is to the shorter. Both ratios are φ."),
    "golden-angle": (fig_golden_angle, "The golden angle: a full turn split in the golden ratio."),
    "sunflower": (fig_sunflower, "519 seeds, each placed 137.5° from the last (Vogel's model). The spirals you see come in neighbouring Fibonacci numbers."),
    "golden-spiral": (fig_golden_spiral, "A golden rectangle, divided into squares. Every leftover rectangle is the same shape, 0.618 times the size."),
    "golden-rectangle": (fig_golden_rectangle, "The golden rectangle: 1.618 by 1."),
    "pentagram": (fig_pentagram, "The pentagon and pentagram are built from φ."),
    "flower-of-life": (fig_flower_of_life, "The Flower of Life: equal circles, each centred where others cross."),
    "split-rings": (fig_split_rings, "Lakhovsky's 'oscillating circuits', after his 1934 US patent: open copper rings, one inside another, each with a small gap, and neighbouring gaps facing opposite ways. A simplified drawing; the ring sizes are illustrative."),
}


def figure(name):
    fn, cap = FIGURES[name]
    return f'<figure class="fig">{fn()}<figcaption>{E(cap)}</figcaption></figure>'


# ----- tunnel helpers

def tunnel_card(pg, root):
    return (f'<li class="reveal"><a href="{root}{pg["path"]}"><span class="tc-n">{pg["step"]:02d}</span>'
            f'<span class="tc-name">{E(pg["nav"])}</span><span class="tc-head">{E(plain(pg["heading"]))}</span>'
            f'<span class="tc-go">Read {ARROW}</span></a></li>')


def tunnel_rail(current, root):
    items = []
    for pg in TUNNEL + [SHOP_STEP]:
        cur = ' aria-current="page"' if pg["key"] == current else ""
        items.append(f'<li><a href="{root}{pg["path"]}"{cur}><span>{pg["step"]:02d}</span>{E(pg["nav"])}</a></li>')
    return (f'<nav class="tunnel-rail" aria-label="Golden ratio journey"><p class="rail-title">The journey</p><ol>{"".join(items)}</ol>'
            f'<p class="rail-why"><a href="{root}why-618/">Why 618?</a></p></nav>')


def next_page(pg):
    if not pg["step"]:
        return TUNNEL[0]
    if pg["step"] < len(TUNNEL):
        return TUNNEL[pg["step"]]
    return SHOP_STEP


def learn_links(p, root):
    pages = [pg for pg in PAGES if p["slug"] in pg["products"]]
    if not pages:
        return ""
    links = " · ".join(f'<a href="{root}{pg["path"]}">{E(pg["nav"])}</a>' for pg in pages)
    return f'<p class="fine center learn-links">The geometry behind it: {links}</p>'


def build_content_page(pg):
    depth = pg["path"].strip("/").count("/") + 1
    root = "../" * depth
    nxt = next_page(pg)
    prods = [BY_SLUG[s] for s in pg["products"]]
    crumbs = [{"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"}]
    if pg["path"].startswith("golden-ratio/") and pg["path"] != "golden-ratio/":
        crumbs.append({"@type": "ListItem", "position": 2, "name": "The golden ratio", "item": f"{BASE}/golden-ratio/"})
    crumbs.append({"@type": "ListItem", "position": len(crumbs) + 1, "name": plain(pg["nav"])})
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": pg["title"], "description": pg["description"],
           "author": {"@type": "Organization", "name": CFG["site_name"]}, "publisher": {"@type": "Organization", "name": CFG["site_name"]},
           "mainEntityOfPage": f"{BASE}/{pg['path']}", "dateModified": datetime.date.today().isoformat()},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": crumbs}]
    nxt_label = "Next layer" if nxt["key"] != "shop" else "Final layer"
    body = head(f"{pg['title']} · B-Art618", pg["description"], pg["path"], root, ld=ld) + header(root, pg["key"]) + f"""
<main id="main" class="learn-page">
  <section class="page-hero">
    <canvas class="hero-canvas" data-phyllo data-density="0.55" aria-hidden="true"></canvas>
    <div class="wrap">
      <p class="eyebrow">{E(pg['eyebrow'])}</p>
      <h1 class="display-sm">{heading_html(pg['heading'])}</h1>
      <p class="sub">{E(pg['lede'])}</p>
    </div>
  </section>
  <section class="section light">
    <div class="wrap learn-grid">
      <article class="prose learn">
{markdown(pg['body'], root)}
      </article>
      <aside class="learn-aside">{tunnel_rail(pg['key'], root)}</aside>
    </div>
  </section>
  <section class="section dark next-layer">
    <div class="wrap narrow center">
      <p class="eyebrow">{nxt_label} · {nxt['step']:02d}</p>
      <h2 class="h2">{heading_html(nxt['heading'])}</h2>
      <p class="sub">{E(nxt['lede'])}</p>
      <a class="btn btn-gold" href="{root}{nxt['path']}">{'Go deeper' if nxt['key'] != 'shop' else 'Shop the collection'} {ARROW}</a>
    </div>
  </section>
  <section class="section light related">
    <div class="wrap">
      <div class="section-head split reveal"><div><p class="eyebrow">In the collection</p><h2 class="h2">Pieces inspired by <em>{E(plain(pg['nav']).lower() if pg['key'] != 'why-618' else '618')}</em></h2></div><a class="link-arrow" href="{root}shop/">All pieces {ARROW}</a></div>
      <div class="grid {'grid-4' if len(prods) > 3 else ''}">{"".join(card(x, root, i) for i, x in enumerate(prods))}</div>
      <p class="fine center">Design objects inspired by natural geometry. They make no health claims. <a href="{root}disclosure/">Disclosure</a></p>
    </div>
  </section>
</main>
""" + footer(root)
    write(f"{pg['path']}index.html", body)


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

    html_ = head("B-Art618 · Biomimicry, biogeometry & sacred-geometry artefacts", CFG["description"], "", root, ld=ld) + header(root) + f"""
<main id="main">

<section class="hero" data-hero>
  <canvas class="hero-canvas" data-phyllo aria-hidden="true"></canvas>
  <div class="hero-glow" aria-hidden="true"></div>
  <div class="hero-inner">
    <div class="hero-emblem reveal" aria-hidden="true">{SHELL_IMG.format(cls="shell", root=root, sizes="140px", loading="eager")}</div>
    <p class="eyebrow reveal">φ = 1.618 · Resonance &amp; structure</p>
    <h1 class="display reveal">Live in <em class="gold-text">golden</em><br>proportion.</h1>
    <p class="hero-lede reveal"><em>Be Art.</em> We are the art. Biomimicry, biogeometry and sacred-geometry artefacts in copper, silver and gold, each drawn from the same number: 1.618.</p>
    <div class="hero-ctas reveal">
      <a class="btn btn-gold" href="shop/">Explore the collection {ARROW}</a>
      <a class="btn btn-ghost" href="why-618/">Why 618?</a>
    </div>
  </div>
  <ul class="hero-trust reveal" aria-label="Highlights">
    <li><strong>{len(PRODUCTS)}</strong> handcrafted pieces</li>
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
      <img src="{img(light, '04')}" srcset="{img(light, '04', '-640')} 640w, {img(light, '04')} 1400w" sizes="(max-width: 900px) 100vw, 55vw" alt="{E(light['name'])} glowing red" loading="lazy" decoding="async">
    </div>
    <div class="spotlight-copy reveal">
      <p class="eyebrow">New · Launch edition</p>
      <h2 class="h2">Light, given <em>structure</em>.</h2>
      <p class="sub">The <strong>{E(light['name'])}</strong> pairs five LED wavelengths, from visible blue to near-infrared, with a gold-plated, golden-ratio reflective grating that folds light into converging patterns.</p>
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
      <div class="why-art">
        {SHELL_IMG.format(cls="why-shell", root=root, sizes="(max-width: 960px) 80vw, 520px", loading="lazy")}
        {SHELL_SPIRAL}
      </div>
      <div class="phi-number"><span data-count="1.618">1.618</span></div>
      <p class="why-cap">The golden spiral, traced over a nautilus. It follows the outer whorl closely; most shells don't match φ exactly.</p>
    </div>
    <div class="why-copy reveal">
      <p class="eyebrow">Why 618</p>
      <h2 class="h2">1.618 and 0.618: one number, <em>two faces</em>.</h2>
      <p class="sub">The golden ratio φ is about <strong>1.618</strong>. One divided by φ is <strong>0.618</strong>, which is also φ − 1: the same digits after the decimal point. It sets the spirals of a sunflower head and the scales of a pinecone, and it's why our name ends in <strong>618</strong>, a lifetime harmonic for life, growth and beauty.</p>
      <p class="why-more"><a class="link-arrow" href="why-618/">Why 618 {ARROW}</a></p>
      <div class="principles">
        <article>
          <svg viewBox="0 0 40 40" aria-hidden="true"><path d="{log_spiral_path(20, 20, 17, 1.75)}" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/></svg>
          <h3>The golden ratio</h3>
          <p>Rings, spirals and spacing are set in phi, the same rhythm found in sunflower and pinecone spirals.</p>
        </article>
        <article>
          <svg viewBox="0 0 40 40" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.2"><circle cx="20" cy="20" r="17"/><circle cx="20" cy="20" r="10.5"/><circle cx="20" cy="20" r="6.5"/><circle cx="20" cy="20" r="4"/><circle cx="20" cy="20" r="2.5"/><path d="M20 3v4" stroke-width="2.4" stroke="#0a0910"/></svg>
          <h3>Lakhovsky's rings</h3>
          <p>Open, nested rings from the 1930s, reinterpreted as precise gold-plated copper discs.</p>
        </article>
        <article>
          <svg viewBox="0 0 40 40" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"><path d="M8 6c10 2 22 6 22 12s-12 4-12 9 8 6 10 7"/><path d="M14 6c6 2 12 5 12 10s-10 4-10 9 4 6 6 7" opacity=".55"/></svg>
          <h3>Schauberger's vortex</h3>
          <p>Water spirals inward in nature. The BioVortexer range is inspired by that motion.</p>
        </article>
      </div>
    </div>
  </div>
</section>

<section class="section light" id="learn">
  <div class="wrap">
    <div class="section-head split reveal">
      <div>
        <p class="eyebrow">Follow the spiral</p>
        <h2 class="h2">From 1.618 to <em>the things you live with</em></h2>
        <p class="sub">Seven short pages, each one layer deeper: the maths, nature, fractals, art, beauty, sacred geometry and biogeometry. We mark what's well evidenced and what's only often said.</p>
      </div>
      <a class="link-arrow" href="golden-ratio/">Start at layer 1 {ARROW}</a>
    </div>
    <ol class="tunnel-cards">
      {"".join(tunnel_card(pg, root) for pg in TUNNEL)}
    </ol>
  </div>
</section>

<section class="section light" id="water">
  <div class="wrap">
    <div class="section-head reveal">
      <p class="eyebrow">Vortex forms for water</p>
      <h2 class="h2">Find your <em>BioVortexer</em></h2>
      <p class="sub">Four vortex forms inspired by Viktor Schauberger, from a bottle in your hand to a 1½-inch line feeding a farm. Design objects, not water filters.</p>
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
      <article class="metal reveal"><span class="orb orb-silver" aria-hidden="true"></span><h3>Silver</h3><p>Used for drinking vessels across many ancient cultures. It's traditionally cast with copper into the Bio-Impeller, the heart of the water pieces.</p></article>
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
    <p class="fine center reveal">Prices are the maker's A$ prices; GST and delivery are confirmed at checkout. B-Art618 is an independent affiliate and may earn a commission on purchases, at no extra cost to you. <a href="disclosure/">Read the disclosure</a>.</p>
  </div>
</section>

<section class="section dark join" id="join">
  <div class="wrap narrow center">
    <svg class="join-mark" viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="{log_spiral_path(16, 16, 14, 2.25)}" stroke="currentColor" stroke-width=".8"/></svg>
    <blockquote class="quote reveal">“Shape is not decoration. It is the language through which nature speaks.”</blockquote>
    <h2 class="h3 reveal">Be Art.</h2>
    <p class="sub reveal">New pieces, launch editions and the ideas behind them, as B-Art618 grows.</p>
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
    body = head("Shop the collection · B-Art618",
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
      <p class="fine center">Prices are {E(MAKER)}'s Australian-dollar prices. The final price, GST and delivery are confirmed at the maker's checkout. B-Art618 may earn a commission on purchases. <a href="../disclosure/">Disclosure</a>.</p>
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
         "offers": {"@type": "Offer", "price": f"{price_value(p):.2f}", "priceCurrency": "AUD", "url": f"{BASE}/products/{p['slug']}/",
                    "availability": "https://schema.org/InStock" if avail else "https://schema.org/OutOfStock"}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Shop", "item": f"{BASE}/shop/"},
            {"@type": "ListItem", "position": 2, "name": cat["name"], "item": f"{BASE}/shop/#{cat['key']}"},
            {"@type": "ListItem", "position": 3, "name": p["name"]}]},
    ]

    body = head(f"{p['name']} · B-Art618", f"{p['tagline']} {p['summary']}"[:300], f"products/{p['slug']}/", root,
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
        <p class="fine">You'll check out securely on bioenergetics.co in Australian dollars, and the maker ships direct. GST and delivery are confirmed at checkout. B-Art618 may earn a commission at no extra cost to you. <a href="{root}disclosure/">Disclosure</a></p>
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
      <p class="fine center">A design object inspired by natural geometry. It is not a medical device, makes no health claims and is not intended to diagnose, treat, cure or prevent any disease.</p>
      {learn_links(p, root)}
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
    body = head("Disclosure & wellness note · B-Art618",
                "How B-Art618 works with Bio Arc Energetics, how purchases and commissions work, and our general wellness note.",
                "disclosure/", root) + header(root) + f"""
<main id="main">
  <section class="page-hero compact">
    <div class="wrap"><p class="eyebrow">Transparency</p><h1 class="display-sm">Disclosure &amp; <em class="gold-text">wellness note</em></h1></div>
  </section>
  <section class="section light prose-section">
    <div class="wrap prose">
      <h2>Who we are</h2>
      <p>B-Art618 (B-Art618.com) is an independent curator and affiliate of {E(MAKER)}. We are not the manufacturer, and this site is not operated by {E(MAKER)}. Product names, photographs and technical details belong to the maker and are used under our affiliate relationship.</p>
      <h2>How purchases work</h2>
      <p>When you select <em>Buy</em>, you are taken to {E(MAKER)}'s own store at bioenergetics.co. Payment, order confirmation, shipping, warranty, returns and customer service are all provided by the maker under their store policies. Please read those policies before you buy.</p>
      <h2>Commissions</h2>
      <p>If you buy after following a link from this site, B-Art618 may receive a commission from {E(MAKER)}. It costs you nothing extra. We only feature pieces that fit the B-Art618 philosophy: <em>Be Art</em>, and live in natural harmony.</p>
      <h2>Prices &amp; availability</h2>
      <p>Prices are shown in Australian dollars, as listed by the maker for Australian shoppers when this site was last updated. The price, GST, delivery and availability shown at checkout on bioenergetics.co are final. Many pieces are handcrafted to order, and lead times are set by the maker.</p>
      <h2>General wellness note</h2>
      <p>The products featured here are design objects inspired by natural geometry. They are not medical devices, B-Art618 makes no therapeutic or health claims for them, and they are not intended to diagnose, treat, cure or prevent any disease, or to protect against electromagnetic fields. Descriptions reflect the maker's design principles and intent. Ideas such as structured water are philosophies and open questions, not proven outcomes. On our learning pages we label what is well evidenced and what is only often said. Always follow the maker's instructions, and talk to a qualified health professional about any health concern.</p>
      <h2>Privacy</h2>
      <p>This site doesn't use its own tracking cookies. When you visit bioenergetics.co, the maker's store may set cookies, including the affiliate cookie that credits B-Art618 with your purchase, under the maker's privacy policy.</p>
    </div>
  </section>
</main>
""" + footer(root)
    write("disclosure/index.html", body)


def build_404():
    root = "/"
    body = head("Page not found · B-Art618", "This page could not be found.", "404.html", root, noindex=True) + header(root) + f"""
<main id="main">
  <section class="hero hero-404">
    <canvas class="hero-canvas" data-phyllo aria-hidden="true"></canvas>
    <div class="hero-inner">
      <p class="eyebrow">404</p>
      <h1 class="display-sm">This path spiralled <em class="gold-text">away</em>.</h1>
      <p class="hero-lede">The page you're looking for isn't here, but the collection is.</p>
      <div class="hero-ctas"><a class="btn btn-gold" href="/shop/">Shop the collection {ARROW}</a><a class="btn btn-ghost" href="/golden-ratio/">The golden ratio</a></div>
    </div>
  </section>
</main>
""" + footer(root)
    write("404.html", body)


def build_meta_files():
    today = datetime.date.today().isoformat()
    urls = ["", "shop/"] + [pg["path"] for pg in PAGES] + ["disclosure/"] + [f"products/{p['slug']}/" for p in PRODUCTS]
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
    for pg in PAGES:
        build_content_page(pg)
    build_disclosure()
    build_404()
    build_meta_files()
    print("done.")


if __name__ == "__main__":
    main()
