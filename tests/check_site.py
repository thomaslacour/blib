#!/usr/bin/env python3
"""Checks a site built by Hugo. Python standard library only.

Usage:
    python3 tests/check_site.py <built dir> <scenario>

Scenarios (see tests/scenarios/):
    real     the site's own data
    sample   6 fake events: filters, sorting, a partner with a link
    one-day  a festival that is only a one-day Grand Final

The content itself (dates, types, logos…) is validated by Hugo at build time:
themes/festival/layouts/partials/lib/validate.html.
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
LOCAL_HOSTS = {"", "localhost:1313", "festivalbieresbordeaux.fr"}
# Section name in params.sections → id of its anchor on the home page
SECTION_IDS = {"programme": "programme", "final": "final", "exhibitors": "exposants",
               "volunteers": "benevoles", "faq": "faq"}


class Page(HTMLParser):
    """Collects ids, links, images, elements with a class and text of a page."""

    def __init__(self, path: Path):
        super().__init__()
        self.path = path
        self.html = path.read_text()
        self.ids, self.links, self.imgs, self.elements, self.text = set(), [], [], [], []
        self.feed(self.html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if "class" in a:
            self.elements.append((tag, a["class"].split(), a))
        if tag in {"a", "link", "script", "img"}:
            self.links += [a[k] for k in ("href", "src") if a.get(k)]
        if tag == "img":
            self.imgs.append(a)

    def handle_data(self, data):
        self.text.append(data)

    def find(self, tag, cls):
        """Attributes of the <tag> elements that have the class cls."""
        return [a for t, c, a in self.elements if t == tag and cls in c]


class Checker:
    def __init__(self, public: Path):
        self.public = public
        self.errors: list[str] = []
        self.pages = {f: Page(f) for f in public.rglob("*.html") if "beers" not in f.parts}
        self.home = self.pages[public / "index.html"]

    def check(self, ok, message):
        if not ok:
            self.errors.append(message)

    def resolve(self, page: Page, link: str):
        """(target file, fragment) of an internal link; (None, …) for an external one."""
        url = urlsplit(link)
        if url.scheme in {"mailto", "tel", "data"} or url.netloc not in LOCAL_HOSTS:
            return None, url.fragment
        if not url.path:
            return page.path, url.fragment
        path = url.path
        if not path.startswith("/"):
            path = "/" + str(page.path.parent.relative_to(self.public) / path)
        target = self.public / unquote(path).lstrip("/")
        if target.is_dir() or not target.suffix:
            target /= "index.html"
        return target, url.fragment

    def common(self):
        """What must hold whatever the data."""
        for f, page in self.pages.items():
            rel = f.relative_to(self.public)
            for link in page.links:
                target, fragment = self.resolve(page, link)
                if target is None:
                    continue
                self.check(target.exists(), f"{rel}: broken link {link}")
                if fragment and target in self.pages:
                    self.check(fragment in self.pages[target].ids, f"{rel}: anchor #{fragment} not found ({link})")
            for img in page.imgs:
                self.check("alt" in img, f"{rel}: <img src={img.get('src')}> without alt")
            tokens = re.findall(r"\{[a-z_]+\}", " ".join(page.text))
            self.check(not tokens, f"{rel}: token left unreplaced {tokens}")

        for f in self.public.rglob("*"):
            if f.suffix in {".html", ".css", ".js", ".xml"}:
                body = f.read_text(errors="ignore")
                rel = f.relative_to(self.public)
                self.check(not re.search(r"&lt;/?(a|b|dd|div|img|span|p)[ >]", body), f"{rel}: HTML tag escaped as text")
                self.check("ZgotmplZ" not in body, f"{rel}: unsafe value blocked by Hugo (ZgotmplZ)")
                self.check(not re.search(r"\bFR76\b|\bIBAN\b|\bBIC\b", body), f"{rel}: bank details in the output")

        self.check(self.home.find("p", "hero-dates"), "home: poster dates missing")
        self.check(not re.search(r'class="eyebrow">\s*<', self.home.html), "home: empty eyebrow")
        sections = re.search(r"^sections = \[(.*)\]", (ROOT / "hugo.toml").read_text(), re.M).group(1)
        for name, anchor in SECTION_IDS.items():
            if f'"{name}"' in sections:
                self.check(anchor in self.home.ids, f"home: section #{anchor} missing")

    # One method per scenario
    def real(self):
        week = [e for e in self.home.find("li", "event") if e.get("data-type") != "final"]
        self.check(week or self.home.find("div", "soon"), "programme: neither events nor the coming-soon box")
        pick = re.search(r'<ul class="logos[^"]*" data-pick="(\d+)">(.*?)</ul>', self.home.html, re.S)
        self.check(pick, "exhibitors: no random pick of last year's exhibitors")
        if pick:
            items = re.findall(r"<li( hidden)?>", pick.group(2))
            shown = sum(1 for h in items if not h)
            self.check(shown == min(int(pick.group(1)), len(items)), f"exhibitors: {shown} past logos shown, expected {pick.group(1)}")
        og = re.search(r'<meta property="og:image" content="[^"]*?(/images/[^"]+)"', self.home.html)
        self.check(og and (self.public / og.group(1).lstrip("/")).exists(), "share image: og:image missing or not built")
        self.check((self.public / "adherer" / "index.html").exists() and 'href="/adherer/"' in self.home.html,
                   "membership: /adherer/ page or its footer link is missing")
        self.check("viewport-fit=cover" in self.home.html and 'classList.add("iphone")' in self.home.html,
                   "iOS: viewport-fit=cover or the iPhone scroll class is missing")
        self.check(bool(week) == ('id="map"' in self.home.html), "map: shown without week events, or missing with them")
        files = len(list(Path("assets/images/partners").glob("*")))
        tiles = len(self.home.find("span", "partner--logo") + self.home.find("a", "partner--logo"))
        self.check(tiles == files, f"partners: {tiles} logos shown, {files} files in assets/images/partners")

    def sample(self):
        pins = set(re.findall(r'<li class="event"[^>]* data-pin="([^"]+)"', self.home.html))
        self.check(pins == {"1", "2", "3", "4", "5", "★"}, f"map: event cards numbered {sorted(pins)}")
        events = self.home.find("li", "event")
        self.check(len(events) == 8, f"programme: {len(events)} cards, expected 8 (6 + 2 final days)")
        days = re.findall(r'name="day" value="([\d-]+)"', self.home.html)
        types = set(re.findall(r'name="type" value="(\w+)"', self.home.html))
        self.check(len(days) == 7, f"programme: {len(days)} day filters, expected 7")
        self.check(all(e["data-day"] in days for e in events), "programme: an event has no matching day filter")
        self.check(all(e["data-type"] in types for e in events), "programme: an event has no matching type filter")
        dates = [e["data-day"] for e in events]
        self.check(dates == sorted(dates), "programme: events not sorted by day")
        self.check(len(self.home.find("a", "partner")) == 1, "partners: the partner with a link is not a link")

    def one_day(self):
        self.check(len(self.home.find("div", "day-card")) == 1, "final: expected a single day card")
        self.check("jour 1" not in self.home.html, "final: \"jour 1\" shown for a one-day final")
        times = re.findall(r"<time[^>]*>([^<]*)", self.home.html)
        self.check(not any(" au " in t for t in times), f"poster: a period shown for a single day {times}")
        self.check("les 1er mai" not in self.home.html, "texts: plural article before a single day")


def main():
    if len(sys.argv) != 3 or sys.argv[2] not in {"real", "sample", "one-day"}:
        sys.exit(__doc__)
    public, scenario = Path(sys.argv[1]), sys.argv[2]
    if not (public / "index.html").exists():
        sys.exit(f"{public}/index.html not found: build the site first")
    checker = Checker(public)
    checker.common()
    getattr(checker, scenario.replace("-", "_"))()
    for e in checker.errors:
        print("FAIL", e)
    print(f"{scenario}: {'OK' if not checker.errors else f'{len(checker.errors)} problem(s)'}")
    sys.exit(1 if checker.errors else 0)


if __name__ == "__main__":
    main()
