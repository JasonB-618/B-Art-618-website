#!/usr/bin/env python3
"""Generate stories/index.html (the lineage timeline) from data.py and template.html.

Usage (from the repo root):  python3 src/lineage/gen.py
Edit data.py (people, eras, threads) or template.html (layout, styles, scripts), then rerun
and commit the regenerated stories/index.html. Never hand-edit stories/index.html.
"""
import sys, os, html, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import THREADS, ERAS, E, PHOENIX

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "stories", "index.html")
TC = {k: c for k, _, c in THREADS}
TN = {k: n for k, n, _ in THREADS}
THREAD_LINES = {
    "vortex": "Life moves inward, in spirals, and water is its first teacher.",
    "ratio": "One proportion, 1.618, lets growth repeat itself without end.",
    "wave": "Everything vibrates, and every living thing has its own note.",
    "form": "Shape is not passive: form gathers, tunes and gives off energy.",
    "heart": "The field becomes conscious of itself in the heart.",
    "cycle": "The same pattern returns, turn by turn, in time.",
}
SHORT = {
    "pacioli": "Pacioli & Leonardo", "kelvin": "Kelvin", "chaumery": "Chaumery & Bélizal",
    "delgiudice": "Del Giudice & Preparata", "mccraty": "HeartMath", "coldea": "Coldea",
    "karim": "Karim", "ra": "Ra Uru Hu", "winter": "Dan Winter", "walter": "Walter Schauberger",
    "schauberger": "Viktor Schauberger", "goethe": "Goethe", "reichenbach": "Reichenbach",
    "fibonacci": "Fibonacci", "mesmer": "Mesmer", "ho": "Mae-Wan Ho",
}
def short(e):
    return SHORT.get(e["id"], e["name"].split()[-1])

ERA_SHORT = {"roots": "Ancient", "measure": "Measure", "forces": "Forces", "pioneers": "Pioneers",
             "second": "Second spiral", "newcycle": "New cycle", "living": "Living science"}

def esc(s):
    return html.escape(s, quote=True)

# ---------- motifs for the six featured teachers (original drawings) ----------
def motif(id_):
    g = 'stroke="#c9a45c" fill="none"'
    if id_ == "lakhovsky":  # concentric open rings, gaps alternating
        parts = []
        for i, r in enumerate([150, 122, 96, 72, 50, 30]):
            gap = 0.22
            a0 = (math.pi / 2 if i % 2 == 0 else -math.pi / 2) + gap / 2
            a1 = a0 + 2 * math.pi - gap
            x0, y0 = 200 + r * math.cos(a0), 200 + r * math.sin(a0)
            x1, y1 = 200 + r * math.cos(a1), 200 + r * math.sin(a1)
            parts.append(f'<path d="M{x0:.1f} {y0:.1f} A{r} {r} 0 1 1 {x1:.1f} {y1:.1f}" stroke-width="{3.2 - i*0.35:.2f}" class="hum" style="animation-delay:{i*0.45:.2f}s"/>')
        return f'<g {g} stroke-linecap="round">{"".join(parts)}</g>'
    if id_ == "schauberger":  # inward vortex
        parts = []
        for k in range(6):
            pts = []
            for j in range(90):
                t = j / 89
                th = k * math.pi / 3 + t * 3.4 * math.pi
                r = 160 * (1 - t) ** 1.25 + 4
                pts.append(f"{200 + r*math.cos(th):.1f},{200 + r*math.sin(th)*0.62:.1f}")
            parts.append(f'<polyline points="{" ".join(pts)}" stroke-width="{1.6 if k%2 else 1}" opacity="{0.9 if k%2 else 0.55}"/>')
        return f'<g class="spin" {g}>{"".join(parts)}</g><path d="M90 300 q55 -26 110 0 q55 26 110 0" {g} stroke-width="1" opacity=".5"/>'
    if id_ == "karim":  # sphere with a ring of qualities, centring line
        cols = ["#e6d3a3", "#c9a45c", "#9fc48a", "#6fb7c4", "#a796dc", "#e690a8", "#d08a5a", "#f5f0e6"]
        ticks = []
        for i in range(24):
            a = i / 24 * 2 * math.pi
            c = cols[i % len(cols)]
            ticks.append(f'<line x1="{200+118*math.cos(a):.1f}" y1="{200+118*math.sin(a):.1f}" x2="{200+150*math.cos(a):.1f}" y2="{200+150*math.sin(a):.1f}" stroke="{c}" stroke-width="3" stroke-linecap="round"/>')
        return (f'<g class="spin slow">{"".join(ticks)}</g><circle cx="200" cy="200" r="84" {g} stroke-width="2"/>'
                f'<ellipse cx="200" cy="200" rx="84" ry="26" {g} stroke-width="1" opacity=".55"/><line x1="200" y1="40" x2="200" y2="360" stroke="#9fc48a" stroke-width="1" stroke-dasharray="3 7"/>'
                f'<line x1="40" y1="200" x2="360" y2="200" stroke="#e6d3a3" stroke-width="1" opacity=".5"/>')
    if id_ == "ra":  # simplified nine-centre body graph
        C = {"head": (200, 52), "ajna": (200, 108), "throat": (200, 168), "g": (200, 228), "ego": (250, 250),
             "sacral": (200, 300), "spleen": (128, 282), "sp": (272, 282), "root": (200, 354)}
        links = [("head", "ajna"), ("ajna", "throat"), ("throat", "g"), ("g", "sacral"), ("sacral", "root"), ("throat", "spleen"), ("throat", "sp"),
                 ("spleen", "sacral"), ("sp", "sacral"), ("spleen", "root"), ("sp", "root"), ("ego", "g"), ("ego", "sp"), ("ego", "throat")]
        out = [f'<line x1="{C[a][0]}" y1="{C[a][1]}" x2="{C[b][0]}" y2="{C[b][1]}" stroke="#9c7a3a" stroke-width="2"/>' for a, b in links]
        def tri(x, y, up=True, s=20):
            return f'<polygon points="{x},{y-s if up else y+s} {x-s},{y+s*0.7 if up else y-s*0.7} {x+s},{y+s*0.7 if up else y-s*0.7}"'
        out.append(tri(*C["head"], True) + ' fill="#e6d3a3"/>')
        out.append(tri(*C["ajna"], False) + ' fill="#12101c" stroke="#c9a45c" stroke-width="2"/>')
        for k in ("throat", "sacral", "root"):
            x, y = C[k]; out.append(f'<rect x="{x-18}" y="{y-18}" width="36" height="36" rx="5" fill="{"#c9a45c" if k=="sacral" else "#12101c"}" stroke="#c9a45c" stroke-width="2"/>')
        x, y = C["g"]; out.append(f'<rect x="{x-17}" y="{y-17}" width="34" height="34" transform="rotate(45 {x} {y})" fill="#e6d3a3"/>')
        x, y = C["ego"]; out.append(tri(x, y, True, 13) + ' fill="#12101c" stroke="#c9a45c" stroke-width="2"/>')
        x, y = C["spleen"]; out.append(f'<polygon points="{x+20},{y} {x-18},{y-22} {x-18},{y+22}" fill="#12101c" stroke="#c9a45c" stroke-width="2"/>')
        x, y = C["sp"]; out.append(f'<polygon points="{x-20},{y} {x+18},{y-22} {x+18},{y+22}" fill="#e690a8" class="hum" />')
        return "".join(out)
    if id_ == "winter":  # nested golden-ratio rings and spiral
        phi = (1 + 5 ** 0.5) / 2
        rings = "".join(f'<circle cx="200" cy="200" r="{160/phi**i:.1f}" stroke-width="{2-i*0.2:.2f}" class="fallr" style="animation-delay:{i*0.5:.1f}s"/>' for i in range(7))
        pts = []
        for j in range(300):
            th = j / 299 * 4.2 * math.pi
            r = 160 * phi ** (-th / (math.pi / 2))
            pts.append(f"{200 + r*math.cos(th):.1f},{200 + r*math.sin(th):.1f}")
        return f'<g {g} opacity=".55">{rings}</g><polyline points="{" ".join(pts)}" {g} stroke="#e6d3a3" stroke-width="2"/>'
    if id_ == "rudd":  # 64 points on a golden-angle spiral, three rings of shadow/gift/siddhi
        ga = math.pi * (3 - 5 ** 0.5)
        pts = []
        for i in range(64):
            r = 18 * math.sqrt(i + 1)
            a = i * ga
            c = "#6c6680" if i < 22 else ("#c9a45c" if i < 44 else "#f5f0e6")
            pts.append(f'<circle cx="{200 + r*math.cos(a):.1f}" cy="{200 + r*math.sin(a):.1f}" r="{3 + i*0.045:.2f}" fill="{c}"/>')
        return f'<g class="spin slow">{"".join(pts)}</g>'
    return ""

# ---------- braid chart ----------
def braid():
    W, L, top, lane = 26, 170, 46, 34
    n = len(E)
    width = L + n * W + 24
    height = top + lane * len(THREADS) + 18
    out = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-labelledby="braid-t">',
           '<title id="braid-t">The six threads across time: each column is one person, in chronological order; a dot means the person belongs to that thread.</title>']
    # era bands
    x = L
    for i, (eid, title, years, _) in enumerate(ERAS):
        cnt = sum(1 for e in E if e["era"] == eid)
        w = cnt * W
        out.append(f'<rect x="{x}" y="10" width="{w}" height="{height-14}" fill="{"#1a1729" if i%2==0 else "#12101c"}" rx="6"/>')
        out.append(f'<text x="{x + 6}" y="28" class="bl">{esc(ERA_SHORT[eid])}</text>')
        x += w
    # lanes
    pos = {e["id"]: L + i * W + W / 2 for i, e in enumerate(E)}
    for k, (tid, tname, col) in enumerate(THREADS):
        y = top + k * lane + lane / 2
        out.append(f'<g class="lane" data-t="{tid}"><text x="{L-12}" y="{y+4}" text-anchor="end" class="ll" fill="{col}">{esc(tname)}</text>')
        out.append(f'<line x1="{L}" y1="{y}" x2="{width-16}" y2="{y}" stroke="{col}" stroke-opacity=".12"/>')
        mem = [e for e in E if tid in e["threads"]]
        d = " ".join(("M" if j == 0 else "L") + f'{pos[e["id"]]:.1f} {y}' for j, e in enumerate(mem))
        out.append(f'<path d="{d}" stroke="{col}" stroke-opacity=".55" stroke-width="2" fill="none"/>')
        out.append('</g>')
    # columns
    for i, e in enumerate(E):
        cx = pos[e["id"]]
        ys = [top + [t[0] for t in THREADS].index(t) * lane + lane / 2 for t in e["threads"]]
        out.append(f'<a href="#{e["id"]}" class="col" data-id="{e["id"]}" data-t="{" ".join(e["threads"])}"><title>{esc(e["when"])}: {esc(e["name"])}</title>')
        out.append(f'<rect x="{cx-W/2}" y="34" width="{W}" height="{height-40}" fill="transparent"/>')
        if len(ys) > 1:
            out.append(f'<line x1="{cx}" y1="{min(ys)}" x2="{cx}" y2="{max(ys)}" stroke="#e6d3a3" stroke-opacity=".28" stroke-width="1.2"/>')
        for t, y in zip(e["threads"], ys):
            r = 6.5 if e["feature"] else 4.6
            out.append(f'<circle cx="{cx}" cy="{y}" r="{r}" fill="{TC[t]}" data-t="{t}"/>')
        if e["turn"]:
            out.append(f'<circle cx="{cx}" cy="{min(ys)}" r="10" fill="none" stroke="#f5f0e6" stroke-opacity=".7" stroke-width="1"/>')
        out.append('</a>')
    out.append('</svg>')
    return "\n".join(out)

# ---------- entries ----------
def tags(e):
    return "".join(f'<li style="--c:{TC[t]}">{esc(TN[t])}</li>' for t in e["threads"])

def entry(e):
    cls = "ev" + (" feature" if e["feature"] else "") + (" turn" if e["turn"] else "")
    body = "".join(f"<p>{p}</p>" for p in e["body"])
    echo = f'<p class="echo">{e["echo"]}</p>' if e["echo"] else ""
    link = ""
    if e["link"]:
        href, text = e["link"]
        ext = "" if not href.startswith("http") else ' rel="noopener"'
        link = f'<p class="go"><a href="{href}"{ext}>{esc(text)} <span aria-hidden="true">→</span></a></p>'
    turn = '<span class="tp" title="Turning point">Turning point</span>' if e["turn"] else ""
    head = f'''<p class="when">{esc(e["when"])}</p>
      <h3>{esc(e["name"])}</h3>
      <p class="life">{esc(e["life"])}</p>'''
    if e["feature"]:
        inner = f'''<div class="fgrid">
      <div class="ftxt">{turn}{head}<div class="body">{body}{echo}{link}</div><ul class="tags">{tags(e)}</ul></div>
      <div class="motif" aria-hidden="true"><svg viewBox="0 0 400 400">{motif(e["id"])}</svg></div>
    </div>'''
    else:
        inner = f'''{turn}{head}<div class="body">{body}{echo}{link}</div><ul class="tags">{tags(e)}</ul>'''
    return f'''<li class="{cls} rv" id="{e["id"]}" data-t="{" ".join(e["threads"])}" style="--c:{TC[e["threads"][0]]}">
    <div class="card">{inner}</div>
  </li>'''

def era_block(i, era):
    eid, title, years, intro = era
    items = "\n  ".join(entry(e) for e in E if e["era"] == eid)
    return f'''<section class="era" id="era-{eid}" aria-labelledby="h-{eid}">
  <div class="wrap">
    <header class="eh rv">
      <p class="kicker">{["I","II","III","IV","V","VI","VII"][i]} · {esc(years)}</p>
      <h2 id="h-{eid}">{esc(title)}</h2>
      <p class="lead">{esc(intro)}</p>
    </header>
    <ol class="tl">
  {items}
    </ol>
  </div>
</section>'''

def chains():
    out = []
    for tid, tname, col in THREADS:
        mem = [e for e in E if tid in e["threads"]]
        names = ' <span aria-hidden="true">→</span> '.join(f'<a href="#{e["id"]}">{esc(short(e))}</a>' for e in mem)
        out.append(f'''<article style="--c:{col}" class="rv">
      <h3>{esc(tname)}</h3>
      <p class="tl1">{esc(THREAD_LINES[tid])}</p>
      <p class="chain">{names}</p>
    </article>''')
    return "\n    ".join(out)

chips = "".join(f'<button type="button" data-f="{t}" aria-pressed="false" style="--c:{c}"><i></i>{esc(n)}</button>' for t, n, c in THREADS)
nav = "".join(f'<a href="#era-{eid}">{esc(ERA_SHORT[eid])}</a>' for eid, *_ in ERAS) + '<a href="#phoenix">2027</a><a href="#threads-end">Threads</a>'
n_people = len(E)
hero_cols = ",".join(f'"{TC[e["threads"][0]]}"' for e in E)

tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "template.html")).read()
page = (tpl.replace("{{BRAID}}", braid())
        .replace("{{ERAS}}", "\n\n".join(era_block(i, er) for i, er in enumerate(ERAS)))
        .replace("{{CHIPS}}", chips)
        .replace("{{NAV}}", nav)
        .replace("{{CHAINS}}", chains())
        .replace("{{PHOENIX_TITLE}}", esc(PHOENIX["title"]))
        .replace("{{PHOENIX}}", "".join(f"<p>{p}</p>" for p in PHOENIX["body"]))
        .replace("{{N}}", str(n_people))
        .replace("{{NE}}", str(len(ERAS)))
        .replace("{{HEROCOLS}}", hero_cols))
assert "{{" not in page
open(OUT, "w").write(page)
print("wrote", OUT, len(page), "bytes")
