# Development

## Run and test

```bash
make site      # preview on http://localhost:1313
make test      # builds every scenario and checks the output
make favicons  # favicons from static/images/bliby_rond.png
```

`make` runs Hugo in a container (Apple `container`, else podman) with the same version as CI;
`make test HUGO=hugo` uses a local Hugo. CI runs `make test` before each deploy.

Scenarios in `tests/scenarios/`: the real data, fake events (filters, map), a one-day festival,
and invalid data that must stop the build. New behaviour gets a check in `tests/check_site.py`.

## Architecture

```
hugo.toml                 settings and texts (French comments)
data/                     programme, venues, exhibitors, partners, FAQ, beers
content/                  Markdown pages
static/                   images, favicons
themes/festival/          the theme
  assets/css/main.css     styles
  assets/js/main.js       small enhancements (menu, filters, map, countdown, age gate)
  layouts/partials/
    lib/                  helpers without markup (dates, tokens, validation, share image)
    ui/                   reusable components
    site/                 head, header, footer, age gate, ticket bar
    home/                 one file per home section
layouts/                  site-specific pages (beers)
scripts/                  favicons.py, trim_logo.py (Pillow)
tests/                    check_site.py and scenarios
```

- `partials/lib/festival.html` derives days, week and tokens from the dates once per build.
- `partials/lib/validate.html` stops the build on bad data, naming the file.
- A home section is a partial in `partials/home/` plus its name in `sections` (`hugo.toml`).
- No dependency besides Hugo; the page works without JavaScript. Leaflet (map) loads only on demand.
- The share image (`og:image`) is generated from the logo and the mascot.
- On iPhone the page scrolls inside the body (Safari 26 bars), see `html.iphone` in `main.css`.
- `/beers/` is the tap list shown on screens during the festival, linked from nowhere.
