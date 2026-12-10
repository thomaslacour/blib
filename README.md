# blib

Site of the BLIB beer festival, [festivalbieresbordeaux.fr](https://festivalbieresbordeaux.fr/).
Static site built with [Hugo](https://gohugo.io/), deployed on GitHub Pages at each push on `main`.

## Update the content

Content and layout are separate. To update the site, edit only:

| What | Where |
| --- | --- |
| Dates, venue, prices, hours, every text of the home page, links | `hugo.toml` (commented in French) |
| Order of the home sections, show or hide one | `hugo.toml`, `sections = [...]` |
| Header and footer links | `hugo.toml`, `[[menus.main]]`, `[[menus.follow]]`, `[[menus.infos]]` |
| Week programme | `data/programme.yaml` |
| Exhibitors | `data/exhibitors.yaml`, logos in `static/images/logos/` |
| FAQ | `data/faq.yaml` |
| Partners | drop a logo in `assets/images/partners/` (`scripts/trim_logo.py <file> <name> --partner [--clear]`); name, link and order in `data/partners.yaml` |
| Long pages (prevention, gallery, legal…) | `content/` (Markdown) |
| Image shown when the site is shared | generated at build time from the logo and the mascot: `themes/festival/layouts/partials/lib/share-image.html` |

Dates are written once: texts use tokens such as `{semaine}`, `{final}` or `{au_lieu}`,
replaced at build time (list at the top of `hugo.toml`). Changing `start`, `end` or the
Grand Final days updates every text, from a one-day final to a week-long festival.

A list not announced yet (programme, exhibitors) shows a "Bientôt" box with its `empty` text.

Add a logo: `python3 scripts/trim_logo.py logo.png name` trims its margins, writes
`static/images/logos/name.webp` and prints the line for `data/exhibitors.yaml`.

The tap list shown on screens during the festival is `/beers/` (`data/beers.yaml`), linked from nowhere.

## Architecture

```
hugo.toml                 settings and texts (French comments)
data/                     programme, exhibitors, FAQ, partners, beers
content/                  Markdown pages
static/                   images, favicons
themes/festival/          the theme
  assets/css/main.css     styles (poster colours, components)
  assets/js/main.js       menu, programme filters, countdown, age gate
  layouts/
    _default/             page skeleton (baseof), content pages, lists
    index.html            home: validation, poster, then params.sections
    partials/lib/         helpers without markup: French dates, tokens, validation
    partials/ui/          reusable components: section header, coming soon, card, logo…
    partials/site/        head, header, footer, age gate, ticket bar
    partials/home/        one file per home section
layouts/                  site-specific pages (beers)
scripts/                  favicons.py, trim_logo.py (Pillow)
tests/                    check_site.py and test scenarios
```

- `partials/lib/festival.html` derives everything from the dates once per build
  (days, week, Grand Final days, tokens); every template reads it.
- `partials/lib/validate.html` checks `hugo.toml` and `data/` at build time: a wrong date,
  an unknown event type or a missing logo stops the build with a message naming the file.
- A home section is a partial in `partials/home/`; adding one means a new file and its name in `sections`.
- No dependency besides Hugo; JavaScript only enhances (the page works without it).

## Run and test

```bash
make site      # http://localhost:1313
make test      # builds every scenario and checks the output
make favicons  # favicons from static/images/bliby_rond.png
```

`make` runs Hugo in a container (Apple `container`, else podman) with the same version as CI;
`make test HUGO=hugo` uses a local Hugo. CI runs `make test` before each deploy.

Test scenarios (`tests/scenarios/`): the real data, 6 fake events (filters), a one-day festival,
and invalid data that must stop the build.

## Help

### Setup git

Create a ssh key pair

```bash
ssh-keygen -t ed25519 -C "tmlacour@gmail.com"
```

Then copy the public key to `Settings>SSH and GPG Key`

Clone the repository, and configure ssh instead of http

```bash
git clone https://github.com/thomaslacour/blib.git
cd blib
git remote set-url origin git@github.com:thomaslacour/blib.git
git config core.sshCommand "ssh -i ~/.ssh/github_blib"
```

Do not forget to configure your ssh agent

```bash
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/<key-private>
```

You can also add an alias host

```bash
cat >> EOF > ~/.ssh/config
Host github.com
    HostName ssh.github.com
    User git
    Port 443
EOF
```

Add the key (public) on GitHub

* Go to Settings (from your profile menu, top right)
* Click SSH and GPG keys in the sidebar
* Click New SSH key
* Give it a title (e.g. "My laptop"), paste the key into the Key field, leave the type as "Authentication Key"
* Click Add SSH key

### IONOS and github site

See https://melissahie.com/blog/github-pages-custom-domain-ionos.

### Indexation google

See https://search.google.com/search-console?resource_id=sc-domain%3Afestivalbieresbordeaux.fr
