# B-Art618 · B-Art618.com

*Be Art.* We are the art. B-Art618 promotes and sells biomimicry, biogeometry and
sacred-geometry artefacts, starting with handcrafted golden-ratio pieces by
[Bio Arc Energetics](https://bioenergetics.co), plus a set of learning pages that lead
visitors from "what is the golden ratio" down to the shop.

The site is plain static HTML, CSS and JavaScript with no frameworks and no build
dependencies, so it can be hosted free on GitHub Pages. Every **Buy** button sends the
visitor to the maker's own store, where they check out.

## What's here

| Path | What it is |
| --- | --- |
| `index.html` | Home page (generated) |
| `shop/` | The full collection with filters and sorting (generated) |
| `products/<slug>/` | One page per product (generated) |
| `why-618/` | Why the brand is built on 618 (generated from `src/content/why-618.md`) |
| `golden-ratio/`, `sacred-geometry/`, `biogeometry/` | The learning tunnel, layers 1–7 (generated) |
| `disclosure/` | Affiliate disclosure and wellness note (generated) |
| `assets/css/site.css` | All styles |
| `assets/js/site.js` | Hero animation, scroll reveals, shop filters, product gallery |
| `assets/img/products/` | Optimised product images (WebP, 3 sizes each) |
| `assets/fonts/` | Self-hosted Cormorant Garamond and Inter |
| `src/config.json` | **Site settings: affiliate link, newsletter, socials** |
| `src/products.json` | **Product catalogue: names, prices, copy, specs, images** |
| `src/content/*.md` | **Learning pages, written in markdown** |
| `src/build.py` | Turns the JSON files and markdown into the HTML pages |
| `CNAME` | Tells GitHub Pages to serve the site at www.b-art618.com |

## Making changes

Edit `src/config.json` or `src/products.json`, then rebuild:

```bash
python3 src/build.py
```

Only Python 3 is needed. Commit the regenerated files.

### 1. Add your affiliate link (important)

Open `src/config.json` and change `affiliate.product_link`. `{handle}` is replaced with
each product's handle on bioenergetics.co. Use the format your affiliate dashboard gives
you, for example:

```json
"product_link": "https://bioenergetics.co/products/{handle}?ref=YOURCODE"
```

If your program uses a discount code instead, Shopify can apply it automatically:

```json
"product_link": "https://bioenergetics.co/discount/YOURCODE?redirect=/products/{handle}"
```

Then run `python3 src/build.py`. Every Buy button on every page updates.

### 2. Keep prices in step with the maker

```bash
python3 src/build.py --sync
```

Prices on the site are the maker's own **Australian-dollar** prices (`price_aud`), the
amount their checkout charges Australian shoppers. `price` keeps the US$ price for
reference. This reads the maker's public product feed and A$ prices, updates prices and availability in
`src/products.json`, flags anything renamed or removed, lists any new products the maker
has added, and rebuilds the site.

### 3. Switch on the email sign-up (optional)

The sign-up form is hidden until it has somewhere to send emails, so no sign-ups are
lost. Create a form endpoint with Formspree, Buttondown, Kit or Mailchimp, paste its URL
into `newsletter.action` in `src/config.json`, and rebuild. Add Instagram, Facebook or
YouTube links under `social`, and a public contact address under `contact_email` if you
want one shown in the footer.

### Preview locally

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Going live on www.b-art618.com (GitHub Pages)

1. Merge this branch into `main`.
2. In the GitHub repo, go to **Settings → Pages**. Set *Source* to **Deploy from a branch**,
   then choose branch `main` and folder `/ (root)`.
3. In the same screen, set **Custom domain** to `www.b-art618.com`. The `CNAME` file
   already says this.
4. At your domain registrar, add these DNS records:
   - `CNAME` record: host `www` → `jasonb-618.github.io`
   - `A` records for the bare domain `b-art618.com` (so it redirects to `www`):
     `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
5. Once DNS has propagated (minutes to a few hours), tick **Enforce HTTPS**.

## Adding a product

1. Add WebP images to `assets/img/products/<new-slug>/` named `01.webp`, `01-640.webp`
   (640 px wide), `01-sq.webp` (720 × 720 square) and `01-th.webp` (200 × 200), and so on
   for `02`, `03`.
2. Copy an existing entry in `src/products.json` and update `slug`, `handle` (from the
   product's URL on bioenergetics.co), `name`, `category`, `price`, the copy and `images`.
3. Run `python3 src/build.py --sync` to fill in its A$ price.
4. Add it to the learning pages it fits (the `products:` line at the top of each file in
   `src/content/`), and add it to the B-Art618 product matrix.

## Writing a learning page

Each file in `src/content/` is one page. The block between the `---` lines sets its
address (`path`), its place in the tunnel (`step`), titles and the products shown under it.
The body is markdown, plus three extras:

- `:::evidence Well evidenced` … `:::` and `:::often Often said` … `:::` callouts. Use them
  to keep proven patterns (sunflower and pinecone spirals, Fibonacci maths) apart from
  popular but disputed claims (the Parthenon, the Mona Lisa, "perfect" faces, the nautilus).
- `:::philosophy …` for B-Art618's own beliefs, such as 618 as a lifetime harmonic.
- `:::history …` for a history panel about a person or idea; pair it with an `:::often` box for any claims they made.
- `{{figure:name}}` for a drawn diagram: golden-line, golden-angle, sunflower,
  golden-spiral, golden-rectangle, pentagram or flower-of-life.

End every page with a `## Sources` list.

## Content notes

- Product names, photos and specs come from Bio Arc Energetics and are used under the
  affiliate relationship. The descriptive copy is rewritten for this site.
- The brand is always written **B-Art618**, and the site is advertised as **B-Art618.com**.
- The copy describes design intent ("designed to…", "inspired by…") and makes no
  therapeutic or health claims (healing, EMF protection, cleaner water…), and every page carries an affiliate disclosure and a general wellness
  disclaimer. Keep that framing when you edit, because as the publisher you are
  responsible for the claims on this site.
- The maker's slides with "test result" imagery (water crystals, aura scans) were left
  out on purpose for the same reason.
