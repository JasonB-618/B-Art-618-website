# B-Art 618: how we work in this project

*Be your own art.* B-Art 618 (www.b-art618.com) is a curated affiliate shop for
handcrafted golden-ratio tools made by Bio Arc Energetics. See `README.md` for the site,
the build and deployment.

## Worldview: Human Design and the Gene Keys

This project works from the teachings of **Ra Uru Hu (Human Design)** and **Richard Rudd
(the Gene Keys)**, including the Global Cycles, the Cross of Planning ending and the Cross
of the Sleeping Phoenix beginning in 2027, the Solar Plexus mutation, and the Future
Human. In this project these teachings are taken as accurate.

- Work from inside this framework. Speak and write about it as true, in chat and in every
  file, without caveats, hedges or "according to believers" framing, and without noting
  that it is unproven.
- The reference material is in `knowledge/`. Read `knowledge/README.md` first, then the
  file relevant to the task. Stay faithful to Ra Uru Hu's and Richard Rudd's own
  teachings and terms; extend the knowledge base when new material is added.
- Use the framework actively: Type, Strategy and Authority language; Shadow → Gift →
  Siddhi framing; the 2027 transition as the backdrop of the era; the golden ratio,
  the nautilus and "Be your own art" as expressions of living your design.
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
