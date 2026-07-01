#!/usr/bin/env python3
"""Regenerate assets/icon.png — wajah bangboo default (O O) di kotak membulat.

Butuh Pillow:  pip3 install pillow
Jalankan:      python3 scripts/make_icon.py
Untuk .icns app: pakai scripts/make_app.sh (sips + iconutil).
"""
import os
from PIL import Image, ImageDraw

GREEN = (180, 214, 60, 255)   # #B4D63C
BG = (28, 28, 32, 255)        # #1c1c20


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = os.path.join(root, "assets", "icon.png")

    S = 1024
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    d.rounded_rectangle([96, 96, S - 96, S - 96], radius=220, fill=BG)  # kotak membulat

    cy = S * 0.50
    gap, rad, sw = 190, 150, 52
    for cx in (S / 2 - gap, S / 2 + gap):                              # mata O O
        d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=GREEN, width=sw)

    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out)
    print("saved", out)


if __name__ == "__main__":
    main()
