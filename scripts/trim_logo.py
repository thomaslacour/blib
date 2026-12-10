#!/usr/bin/env python3
"""Prepares an exhibitor logo: trims empty margins, resizes, saves as WebP.

Usage:
    python3 scripts/trim_logo.py <logo file> <name>

Writes static/images/logos/<name>.webp (at most 400 px on its longest side) and
prints the line to paste in data/exhibitors.yaml. Margins (transparent, or close
to the corner colour, often white) are removed so that every logo looks the same
size on the site. Needs Pillow.
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops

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


def main():
    if len(sys.argv) != 3 or sys.argv[1] in {"-h", "--help"}:
        sys.exit(__doc__)
    img = trim(Image.open(sys.argv[1]))
    img.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    rel = f"images/logos/{sys.argv[2]}.webp"
    img.save(ROOT / "static" / rel, quality=88)
    print(f'  logo: "{rel}"')


if __name__ == "__main__":
    main()
