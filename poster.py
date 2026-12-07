"""One-image 'THENGU at a glance' poster (3:2) for the Devpost gallery and README.
Run: .venv/bin/python thengu/poster.py   ->  images/00_at_a_glance.png"""
import pathlib

from PIL import Image, ImageDraw, ImageFont

import model as m

IMG = pathlib.Path(__file__).parent / "images"
W, H = 2400, 1600
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
REG = "/System/Library/Fonts/Supplemental/Arial.ttf"
INK, ORANGE, GREY, TILE = (24, 24, 27), (226, 104, 16), (95, 95, 100), (255, 255, 255)


def font(path, size):
    return ImageFont.truetype(path, size)


def fit(path, box_w, box_h, crop=None):
    im = Image.open(path).convert("RGB")
    if crop:
        im = im.crop(crop)
    im.thumbnail((box_w, box_h), Image.LANCZOS)
    return im


def tile(d, x, y, w, h, big, small):
    d.rounded_rectangle((x, y, x + w, y + h), 22, fill=TILE, outline=(225, 225, 228), width=2)
    d.text((x + 28, y + 22), big, font=font(BOLD, 58), fill=ORANGE)
    size = 30
    while font(REG, size).getlength(small) > w - 50:       # shrink to fit the tile
        size -= 1
    d.text((x + 28, y + 100), small, font=font(REG, size), fill=GREY)


def main():
    pw = m.pawl_numbers()
    canvas = Image.new("RGB", (W, H), (243, 243, 245))
    d = ImageDraw.Draw(canvas)

    hero = fit(IMG / "01_hero.png", 1060, 1060, crop=(300, 60, 1300, 1160))
    canvas.paste(hero, (40, 40))

    x0 = 1150
    d.text((x0, 50), "THENGU", font=font(BOLD, 132), fill=INK)
    d.text((x0 + 4, 200), "A fully 3D-printed climbing collar that", font=font(BOLD, 44), fill=INK)
    d.text((x0 + 4, 252), "grips harder the heavier the load.", font=font(BOLD, 44), fill=ORANGE)
    d.text((x0 + 4, 322), "Zero-G Hacks 2026  ·  Defying Gravity  ·  Made in India", font=font(REG, 32), fill=GREY)
    flag = Image.open(IMG / "india_flag.png").resize((72, 48), Image.LANCZOS)
    canvas.paste(flag, (x0 + 945, 316))

    tiles = [
        (f"μ ≥ {m.min_mu_to_lock():.2f}", "locks, whatever the load"),
        ("SF 7", "FEA, yield at ≈ 140 N"),
        (f"{pw['catch']:.0f} N", "printed fall-arrest pawl"),
        ("59 g · 4.2 h", "collar pair, PrusaSlicer"),
        ("0 · 0", "supports · fasteners"),
        ("40–75 mm", "pipe sizes, all checked"),
    ]
    tw, th, gap = 380, 160, 24
    for k, (big, small) in enumerate(tiles):
        tile(d, x0 + (k % 3) * (tw + gap), 400 + (k // 3) * (th + gap), tw, th, big, small)

    d.text((x0, 790), "How it works", font=font(BOLD, 40), fill=INK)
    lines = [
        "1  Unloaded and level, it slides freely (0.8 mm clearance).",
        "2  Load the 80 mm arm: it tips 5° and two edges bite.",
        "3  F·e = N·h and 2μN ≥ F  →  locks when e ≥ h / 2μ.",
        "4  If friction ever fails, the pawl catches the next scar.",
    ]
    for k, line in enumerate(lines):
        d.text((x0 + 4, 848 + k * 50), line, font=font(REG, 33), fill=INK)

    strip = [
        ("02_how_it_locks.png", "The load cancels out", (120, 175, 1110, 730)),
        ("11_pawl_closeup.png", "Printed fall-arrest pawl", None),
        ("13_climbing_kit.png", "Climbing kit", None),
        ("12_pvc_pipe_use.png", "Useful today: 50 mm PVC", (0, 150, 1200, 1350)),
    ]
    sw, sh, sy = 560, 360, 1130
    for k, (name, label, crop) in enumerate(strip):
        im = fit(IMG / name, sw, sh - 50, crop)
        x = 40 + k * (sw + 20)
        d.rounded_rectangle((x, sy, x + sw, sy + sh + 50), 18, fill=TILE)
        canvas.paste(im, (x + (sw - im.width) // 2, sy + 12))
        d.text((x + 20, sy + sh + 4), label, font=font(BOLD, 30), fill=INK)

    canvas.save(IMG / "00_at_a_glance.png", optimize=True)
    print("wrote 00_at_a_glance.png")


if __name__ == "__main__":
    main()
