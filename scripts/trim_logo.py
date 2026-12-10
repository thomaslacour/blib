#!/usr/bin/env python3
"""Prepares a logo: trims empty margins, resizes, saves it.

Usage:
    python3 scripts/trim_logo.py <logo file> <name>            exhibitor
    python3 scripts/trim_logo.py <logo file> <name> --partner  partner

Exhibitor: writes static/images/logos/<name>.webp (at most 400 px on its longest
side) and prints the line to paste in data/exhibitors.yaml.
Partner: writes assets/images/partners/<name>.png, where the site picks it up,
as a plain ink logo on a transparent background (colours black, white removed).
--clear also makes the background around the logo transparent (the colour of the
corners, e.g. a white or black square). --dark keeps only the black parts of a
partner logo (coloured shapes behind the lettering are removed).
Margins (transparent, or close to the corner colour, often white) are removed so
that every logo looks the same size on the site. Needs Pillow.
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
MAX_SIDE = 400


def trim(img: Image.Image, tolerance: int = 24) -> Image.Image:
    """Crops what differs from the top-left corner colour, and transparent pixels."""
    img = img.convert("RGBA")
    background = Image.new("RGBA", img.size, img.getpixel((0, 0)))
    diff = ImageChops.difference(img, background).convert("L").point(lambda v: 255 if v > tolerance else 0)
    visible = img.getchannel("A").point(lambda v: 255 if v > 8 else 0)
    box = ImageChops.multiply(diff, visible).getbbox() if img.getpixel((0, 0))[3] else visible.getbbox()
    return img.crop(box) if box else img


def clear(img: Image.Image, tolerance: int = 40) -> Image.Image:
    """Makes transparent the background reached from the four corners, then
    removes the background colour from the edge pixels (no dark or light fringe)."""
    img = img.convert("RGBA")
    bg = img.getpixel((0, 0))[:3]
    # A 2 px border of background, so that the fill reaches a logo touching the edge
    padded = Image.new("RGBA", (img.width + 4, img.height + 4), (*bg, 255))
    padded.paste(img, (2, 2))
    img = padded
    w, h = img.size
    for corner in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        if img.getpixel(corner)[3]:
            ImageDraw.floodfill(img, corner, (0, 0, 0, 0), thresh=tolerance)
    # Edge: pixels within 3 px of the cleared area
    edge = img.getchannel("A").point(lambda v: 255 if v == 0 else 0).filter(ImageFilter.MaxFilter(7))
    px, mask = img.load(), edge.load()
    for y in range(h):
        for x in range(w):
            if mask[x, y] and px[x, y][3]:
                px[x, y] = unmix(px[x, y], bg)
    return img


def ink(img: Image.Image, dark_only: bool = False, colour=(32, 34, 37)) -> Image.Image:
    """Plain ink logo (the dark grey of the Bordeaux logo), edges stay smooth.
    Default: white and light greys (above 220) become transparent, every colour
    a third of the way from white becomes solid ink.
    dark_only: only black and dark parts are kept, colours are removed (for a
    logo with coloured shapes behind its lettering)."""
    img = img.convert("RGBA")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if dark_only:
                level = max(0, min(255, (155 - max(r, g, b)) * 255 // 80))
            else:
                level = min(255, 3 * max(255 - min(255, c * 255 // 220) for c in (r, g, b)))
            px[x, y] = (*colour, level * a // 255)
    return img


def unmix(pixel: tuple, bg: tuple) -> tuple:
    """Colour to alpha: the pixel as if it were drawn over bg with some transparency."""
    r, g, b, a = pixel
    alpha = max((c - k) / (255 - k) if c > k else (k - c) / k if k else 0 for c, k in zip((r, g, b), bg))
    if alpha <= 0:
        return (0, 0, 0, 0)
    rgb = tuple(round(min(255, max(0, (c - k) / alpha + k))) for c, k in zip((r, g, b), bg))
    return (*rgb, round(a * alpha))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    if len(args) != 2 or flags - {"--partner", "--clear", "--dark"}:
        sys.exit(__doc__)
    img = Image.open(args[0])
    img = trim(clear(img)) if "--clear" in flags else trim(img)
    img.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    if "--partner" in flags:
        img = trim(ink(img, dark_only="--dark" in flags))  # trim again: removed colours leave margins
        out = ROOT / "assets" / "images" / "partners" / f"{args[1]}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        img.save(out)
        print(f"wrote {out.relative_to(ROOT)}")
        return
    rel = f"images/logos/{args[1]}.webp"
    img.save(ROOT / "static" / rel, quality=88)
    print(f'  logo: "{rel}"')


if __name__ == "__main__":
    main()
