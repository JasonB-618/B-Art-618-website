# B-Art 618 · www.b-art618.com

*Be your own art.* A curated affiliate shop for handcrafted golden-ratio tools made by
[Bio Arc Energetics](https://bioenergetics.co): harmonizers, BioVortexer water tools,
coherent light therapy and sacred-geometry jewellery.

The site is plain static HTML, CSS and JavaScript with no frameworks and no build
dependencies, so it can be hosted free on GitHub Pages. Every **Buy** button sends the
visitor to the maker's own store, where they check out.

## What's here

| Path | What it is |
| --- | --- |
| `index.html` | Home page (generated) |
| `shop/` | The full collection with filters and sorting (generated) |
| `products/<slug>/` | One page per product (generated) |
| `disclosure/` | Affiliate disclosure and wellness note (generated) |
| `stories/` | The living lineage: one timeline of 44 people from Pythagoras to 2027, linked from the menu as **Stories**. Generated: edit `src/lineage/data.py`, run `python3 src/lineage/gen.py` |
| `stories/dan-winter/` | Dan Winter's energetics told as nine illustrated stories (hand-written page) |
| `knowledge/` | The project's knowledge base; see `CLAUDE.md` |
| `assets/css/site.css` | All styles |
| `assets/js/site.js` | Hero animation, scroll reveals, shop filters, product gallery |
| `assets/img/products/` | Optimised product images (WebP, 3 sizes each) |
| `assets/fonts/` | Self-hosted Cormorant Garamond and Inter |
| `src/config.json` | **Site settings: affiliate link, newsletter, socials** |
| `src/products.json` | **Product catalogue: names, prices, copy, specs, images** |
| `src/build.py` | Turns the two JSON files into the HTML pages |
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

This reads the maker's public product feed, updates prices and availability in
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
3. Run `python3 src/build.py`.

## Content notes

- Product names, photos and specs come from Bio Arc Energetics and are used under the
  affiliate relationship. The descriptive copy is rewritten for this site.
- The copy describes design intent ("designed to…", "inspired by…") rather than health
  outcomes, and every page carries an affiliate disclosure and a general wellness
  disclaimer. Keep that framing when you edit, because as the publisher you are
  responsible for the claims on this site.
- The maker's slides with "test result" imagery (water crystals, aura scans) were left
  out on purpose for the same reason.
