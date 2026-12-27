#!/usr/bin/env python3
"""Draw the brand marks, favicon PNGs, PWA icons and the paper-grain tile.

Everything here is original geometry defined in this file (a four-point star on
a night-blue disc). No third-party artwork is used. Requires Pillow:

    python tools/make_brand_assets.py
"""
from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "assets" / "icons"
IMAGES = ROOT / "assets" / "images"
NIGHT = (7, 11, 21)
INK = (239, 232, 216)
ACCENT = (242, 130, 88)

FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="14" fill="#070B15"/>
  <circle cx="32" cy="32" r="24" fill="none" stroke="#EFE8D8" stroke-opacity=".28" stroke-width="1.2"/>
  <path fill="#EFE8D8" d="M32 5.5C33.9 24.2 39.8 30.1 58.5 32 39.8 33.9 33.9 39.8 32 58.5 30.1 39.8 24.2 33.9 5.5 32 24.2 30.1 30.1 24.2 32 5.5Z"/>
  <circle cx="32" cy="32" r="3.6" fill="#F28258"/>
  <circle cx="51.5" cy="12.5" r="1.5" fill="#F28258"/>
</svg>
"""


def cubic(p0, p1, p2, p3, t):
    u = 1 - t
    return (u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
            u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1])


def star_points(cx, cy, r, steps=28):
    """The same concave four-point star as the favicon, as a polygon."""
    top = (cx, cy - r)
    right = (cx + r, cy)
    bottom = (cx, cy + r)
    left = (cx - r, cy)
    k1, k2 = 0.095 * r, 0.31 * r
    curves = [
        (top, (cx + k1, cy - k2), (cx + k2, cy - k1), right),
        (right, (cx + k2, cy + k1), (cx + k1, cy + k2), bottom),
        (bottom, (cx - k1, cy + k2), (cx - k2, cy + k1), left),
        (left, (cx - k2, cy - k1), (cx - k1, cy - k2), top),
    ]
    pts = []
    for curve in curves:
        for i in range(steps):
            pts.append(cubic(*curve, i / steps))
    return pts


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def draw_icon(size, rounded=True, ss=6):
    w = size * ss
    bg = mix(NIGHT, (0, 0, 0), 0.0)
    img = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if rounded:
        d.rounded_rectangle((0, 0, w - 1, w - 1), radius=round(w * 14 / 64), fill=bg + (255,))
    else:
        d.rectangle((0, 0, w, w), fill=bg + (255,))

    def sc(v):
        return v / 64 * w

    ring_color = mix(NIGHT, INK, 0.28)
    d.ellipse((sc(8), sc(8), sc(56), sc(56)), outline=ring_color + (255,), width=max(1, round(sc(1.2))))
    d.polygon(star_points(sc(32), sc(32), sc(27)), fill=INK + (255,))
    r = sc(3.6)
    d.ellipse((sc(32) - r, sc(32) - r, sc(32) + r, sc(32) + r), fill=ACCENT + (255,))
    r2 = sc(1.5)
    d.ellipse((sc(51.5) - r2, sc(12.5) - r2, sc(51.5) + r2, sc(12.5) + r2), fill=ACCENT + (255,))
    return img.resize((size, size), Image.Resampling.LANCZOS)


def make_icons():
    ICONS.mkdir(parents=True, exist_ok=True)
    (ICONS / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8", newline="\n")
    draw_icon(32, rounded=True).save(ICONS / "favicon-32.png", optimize=True)
    draw_icon(180, rounded=False).convert("RGB").save(ICONS / "apple-touch-icon.png", optimize=True)
    draw_icon(192, rounded=False).convert("RGB").save(ICONS / "icon-192.png", optimize=True)
    draw_icon(512, rounded=False).convert("RGB").save(ICONS / "icon-512.png", optimize=True)
    print("Icons written to", ICONS)


def make_grain():
    IMAGES.mkdir(parents=True, exist_ok=True)
    rng = random.Random(20261226)
    # A neutral grey grain tile. body::after adds it at 4.5 % opacity, which is
    # subtle on both the night and daylight palettes. Same seed -> same file.
    pixel = Image.new("L", (128, 128))
    p = pixel.load()
    for y in range(128):
        for x in range(128):
            p[x, y] = rng.randint(48, 208)
    # 16-level grayscale palette keeps the tile tiny (a few kilobytes).
    pixel.quantize(colors=16).save(IMAGES / "grain.png", optimize=True)
    print("Grain tile written to", IMAGES / "grain.png")


if __name__ == "__main__":
    make_icons()
    make_grain()
