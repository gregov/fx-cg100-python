#!/usr/bin/env python3
"""Draws the app icon (a graphing calculator) and writes it as PNG, .icns and .ico.

    python3 packaging/make_icon.py OUT_DIR       # needs Pillow

Drawn at 1024 px and scaled down, so there is no image file to keep in the repository.
"""

import os
import sys

from PIL import Image, ImageDraw

S = 1024


def draw():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # macOS-style rounded tile, so the icon looks right in the Dock and on a Windows desktop
    d.rounded_rectangle((40, 40, S - 40, S - 40), radius=210, fill=(37, 99, 160))
    # calculator body
    d.rounded_rectangle((250, 130, S - 250, S - 130), radius=70, fill=(34, 38, 46))
    # screen with a plotted curve
    d.rounded_rectangle((300, 180, S - 300, 450), radius=28, fill=(214, 232, 206))
    pts = []
    for i in range(0, 25):
        x = 330 + i * (364 / 24)
        t = i / 24
        y = 315 - 95 * (1 - 4 * (t - 0.5) ** 2) * 1.0 + 0 * t
        pts.append((x, y))
    d.line(pts, fill=(28, 62, 98), width=14, joint="curve")
    d.line((330, 405, 694, 405), fill=(90, 110, 90), width=6)
    # keys
    cols, rows = 4, 4
    x0, y0, kw, kh, gap = 300, 505, 70, 56, 18
    for r in range(rows):
        for c in range(cols):
            x = x0 + c * (kw + gap)
            y = y0 + r * (kh + gap)
            colour = (230, 120, 40) if (r == rows - 1 and c == cols - 1) else (200, 205, 214)
            d.rounded_rectangle((x, y, x + kw, y + kh), radius=14, fill=colour)
    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    img = draw()
    img.save(os.path.join(out, "icon.png"))
    img.save(os.path.join(out, "icon.icns"))
    img.save(os.path.join(out, "icon.ico"),
             sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])


if __name__ == "__main__":
    main()
