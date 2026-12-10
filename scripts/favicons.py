#!/usr/bin/env python3
"""Makes every favicon of the site from one square-ish image.

Usage:
    python3 scripts/favicons.py <source.png> <output dir>     (make favicons)

Writes favicon.ico, favicon-16x16.png, favicon-32x32.png, apple-touch-icon.png,
android-chrome-192x192.png and android-chrome-512x512.png. Needs Pillow.
"""
import sys
from pathlib import Path

from PIL import Image

SIZES = {
    "favicon-16x16.png": 16,
    "favicon-32x32.png": 32,
    "apple-touch-icon.png": 180,
    "android-chrome-192x192.png": 192,
    "android-chrome-512x512.png": 512,
}


def square(img: Image.Image) -> Image.Image:
    """Trims transparent margins, then centres the image on a transparent square."""
    img = img.convert("RGBA")
    img = img.crop(img.getbbox())
    side = max(img.size)
    out = Image.new("RGBA", (side, side))
    out.paste(img, ((side - img.width) // 2, (side - img.height) // 2))
    return out


def main():
    if len(sys.argv) != 3 or sys.argv[1] in {"-h", "--help"}:
        sys.exit(__doc__)
    src, dest = square(Image.open(sys.argv[1])), Path(sys.argv[2])
    for name, size in SIZES.items():
        src.resize((size, size), Image.LANCZOS).save(dest / name)
    src.save(dest / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])


if __name__ == "__main__":
    main()
