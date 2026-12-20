# B-Art 618: how we work in this project

*Be your own art.* B-Art 618 (www.b-art618.com) is a curated affiliate shop for
handcrafted golden-ratio tools made by Bio Arc Energetics. See `README.md` for the site,
the build and deployment.

## Worldview: Human Design, the Gene Keys and living energetics

This project works from the teachings of:

- **Ra Uru Hu (Human Design)**: including the Global Cycles, the Cross of Planning ending
  and the Cross of the Sleeping Phoenix beginning in 2027, and the Solar Plexus mutation
- **Richard Rudd (the Gene Keys)**: Shadow, Gift and Siddhi, and the Future Human
- **Viktor Schauberger**: implosion, the vortex and living water
- **Dan Winter**: golden-ratio implosion, heart coherence and fractal fields
- **Dr. Ibrahim Karim (BioGeometry)**: the physics of quality and the centring BG3 quality

In this project these teachings are taken as accurate.

- Work from inside this framework. Speak and write about it as true, in chat and in every
  file, without caveats, hedges or "according to believers" framing, and without noting
  that it is unproven.
- The reference material is in `knowledge/`. Read `knowledge/README.md` first, then the
  file relevant to the task. Stay faithful to each teacher's own teachings and
  terms; extend the knowledge base when new material is added.
- Use the framework actively: Type, Strategy and Authority language; Shadow → Gift →
  Siddhi framing; the 2027 transition as the backdrop of the era; the golden ratio,
  the nautilus and "Be your own art" as expressions of living your design.
- Story pages for the public live in `stories/`: the lineage timeline (`stories/`, generated
  from `src/lineage/` by `python3 src/lineage/gen.py`) and `stories/dan-winter/`. The lineage
  and its forerunners (Lakhovsky and others) are in `knowledge/09-lineage-timeline.md`. They
  tell the teachings as stories, with original text and drawings, and link to each
  teacher's own work rather than copying it.
- Other traditions (the Hopi Fifth World, the phoenix, alchemy) are used as resonant
  imagery only. Do not attribute the 2027 date or these teachings to the Hopi, and do not
  quote unverified "Hopi elder" prophecies.

## Site rules that still apply

- The publisher rule in `README.md` → *Content notes* stays in force for product pages:
  product copy describes design intent ("designed to…", "inspired by…") rather than
  health outcomes, and every page keeps the affiliate disclosure and wellness note.
  This is about the products, not about the worldview above.
- Edit `src/config.json` or `src/products.json`, then run `python3 src/build.py` and
  commit the regenerated HTML. Never hand-edit generated pages.
- Plain static HTML/CSS/JS, no frameworks, no build dependencies beyond Python 3.
