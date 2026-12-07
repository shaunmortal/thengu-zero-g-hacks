"""Annotated hero render: numbered callouts placed by projecting the real 3D feature points
through the Blender camera of shot 01_hero. Run: .venv/bin/python thengu/callout.py"""
import json
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE / "blender"))
import model as m  # noqa: E402
import render as r  # noqa: E402
import scene_export as se  # noqa: E402

BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
REG = "/System/Library/Fonts/Supplemental/Arial.ttf"
ORANGE, INK, GREY = (226, 104, 16), (24, 24, 27), (90, 90, 96)


def projector():
    shot = json.loads((HERE / "blender" / "shots.json").read_text())["01_hero"]
    cam, (w, h) = shot["camera"], shot["size"]
    pos, tgt = np.array(cam["pos"], float), np.array(cam["target"], float)
    f = (tgt - pos) / np.linalg.norm(tgt - pos)
    rr = np.cross(f, [0, 0, 1]); rr /= np.linalg.norm(rr)
    u = np.cross(rr, f)
    k = cam["lens"] / 36.0 * w                  # Blender sensor fit: 36 mm across the image width

    def px(p):
        d = np.asarray(p, float) - pos
        return (w / 2 + k * (d @ rr) / (d @ f), h / 2 - k * (d @ u) / (d @ f))
    return px


def features():
    px = projector()
    tilt, hi, lo = m.jam_angle_deg(), r.HIGH_Z, r.LOW_Z
    up = lambda p: (se.collar(hi, tilt) @ np.array([*p, 1]))[:3]
    low = lambda p: (se.collar(lo, tilt, 180) @ np.array([*p, 1]))[:3]
    polar = lambda rad, deg, z: (rad * math.cos(math.radians(deg)), rad * math.sin(math.radians(deg)), z)
    hang = lambda dz: (se.hung(hi, tilt) @ np.array([0, 0, dz, 1]))[:3]
    return {
        "pawl": px(up(polar(26.2, -134, m.H + 4))),
        "half_B": px(up(polar(m.RING_R, -150, m.H / 2))),
        "seam": px(up((0, -m.BOSS_OUT + 1, m.H / 2))),
        "scar": px(polar(25, -95, m.BASE_T + 127)),
        "lower": px(low((m.RING_R + 25, 0, m.H / 2))),
        "arm": px(up((m.REACH, 0, m.H))),
        "half_A": px(up((m.RING_R + 20, -9, m.H / 2))),
        "bite": px(up((m.RING_R, -3, 0))),
        "hook": px(hang(-20)),
        "weight": px(hang(-r.J_DROP - 40)),
    }


LEFT = [  # (feature, title, detail)
    ("pawl", "Fall-arrest pawl + release tab", "printed flexure, arrests ~100 N"),
    ("half_B", "Half B (charcoal)", "pawl + dovetail tenons"),
    ("seam", "Dovetail seam + crush ribs", "the load pushes it tighter"),
    ("scar", "Sawtooth leaf scars", "upward ledges the pawl lands on"),
    ("lower", "Foot collar", "inchworm climbing, 2 collars"),
]
RIGHT = [
    ("arm", "Load arm, e = 80 mm", "locks when e ≥ h / 2μ (μ ≥ 0.10)"),
    ("half_A", "Half A (orange)", "arm, hook slot, dovetail sockets"),
    ("hook", "Tool-free T-bar hook slot", "hook, grip or stirrup drop in"),
    ("bite", "Bite edges, tilt 5°", "sharp first layer, 100 N per edge"),
    ("weight", "1 kg test weight", "stand-in for a coconut bunch"),
]


def main():
    img = Image.open(HERE / "images" / "01_hero.png").convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    pts, title, small = features(), ImageFont.truetype(BOLD, 30), ImageFont.truetype(REG, 23)
    n = 0
    for side, items in (("L", LEFT), ("R", RIGHT)):
        for k, (key, head, detail) in enumerate(items):
            n += 1
            y = 150 + k * 190
            x_txt = 40 if side == "L" else 1150
            px, py = pts[key]
            text_end = x_txt + 56 + max(title.getlength(head), small.getlength(detail)) + 14
            anchor = (text_end, y + 22) if side == "L" else (1135, y + 22)
            d.line([anchor, (px, py)], fill=(30, 30, 32, 210), width=3)
            d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=ORANGE, outline="white", width=3)
            cx = x_txt + 22
            d.ellipse((cx - 22, y, cx + 22, y + 44), fill=ORANGE)
            d.text((cx, y + 22), str(n), font=title, fill="white", anchor="mm")
            d.text((x_txt + 56, y), head, font=title, fill=INK)
            d.text((x_txt + 56, y + 40), detail, font=small, fill=GREY)
    img.save(HERE / "images" / "00_annotated.png", optimize=True)
    print("wrote 00_annotated.png")


if __name__ == "__main__":
    main()
