# Toby and the Reno Grass

Website for Toby and the Reno Grass, a bluegrass band from Reno, Nevada.

Plain static site, no build step. Hosted on GitHub Pages from the `main` branch root.

## Editing

The main page is `index.html`, the press kit is `epk.html`. Each section has a comment at the top explaining what to change:

- **Shows**: copy the commented `<li class="show">` example, one per gig. Move gigs to the "Past shows" list after they happen.
- **Music**: replace the placeholder tiles with YouTube `<iframe>` embeds.
- **Photos**: put images in `static/images/photos/` and swap the placeholder tiles for `<img>` tags.
- **Band**: one `.member` block per person; add photos under `static/images/band/`.
- **Hero photo**: add `static/images/hero-brown.jpg` (wide, ~2000 px) and uncomment the `<img class="hero-photo">` line.
- **EPK**: `epk.html` holds the press kit (bios, press photos, video, stage plot, input list, booking). Full-size press photos live in `static/epk/`. After editing the page, regenerate the PDF:

  ```sh
  python3 -m http.server 8000 &
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --no-pdf-header-footer \
    --virtual-time-budget=8000 --print-to-pdf=static/epk/Toby-and-the-Reno-Grass-EPK.pdf http://localhost:8000/epk.html
  kill %1
  ```
- **Contact / booking**: search for `TODO` and the placeholder email `tobyandtherenograss@gmail.com`.

Styles are in `static/css/main.css`. Colors and fonts are variables at the top of that file.

When you change the CSS, bump the `?v=1` on the stylesheet link in `index.html` so browsers pick it up.

## Preview locally

```sh
cd tobyandtherenograss
python3 -m http.server 8000
# open http://localhost:8000
```

## Publishing

Push to `main`. GitHub Pages redeploys within a minute or two.

## Custom domain

Once the domain is registered:

Domain: `tobyandtherenograss.com`, DNS at Cloudflare. The `CNAME` file in the repo root tells GitHub Pages about it.

1. In Cloudflare DNS (proxy OFF, grey cloud):
   - `A` records for the apex (`@`) pointing to `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
   - `CNAME` record for `www` pointing to `lkraal.github.io`
2. In the repo on GitHub: Settings, Pages, tick "Enforce HTTPS" once the certificate is issued (minutes to an hour).
3. Cloudflare SSL/TLS mode must be "Full" if the proxy is ever turned on; "Flexible" causes a redirect loop.

## Event structured data

`index.html` carries a schema.org `MusicEvent` block per upcoming public show, between the
`events-jsonld` markers in `<head>`. After editing the Upcoming list, regenerate it:

```sh
python3 scripts/gen_event_schema.py
```

Shows titled "Private Event" and TBA entries are skipped on purpose.
