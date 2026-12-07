"""Slicer proof image from the real PrusaSlicer G-code. Run after slice.sh."""
import pathlib
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Line3DCollection

ROOT = pathlib.Path(__file__).parent
COLORS = {
    "External perimeter": "#f39c12", "Perimeter": "#f5c542", "Overhang perimeter": "#2e86c1",
    "Internal infill": "#c0392b", "Solid infill": "#8e44ad", "Top solid infill": "#e74c3c",
    "Bridge infill": "#5dade2", "Skirt/Brim": "#27ae60",
}
MOVE = re.compile(r"^G1 (?=.*[XY])(?:X(?P<x>[-\d.]+) ?)?(?:Y(?P<y>[-\d.]+) ?)?(?:Z[-\d.]+ ?)?(?:E(?P<e>[-\d.]+))?")


def parse(path):
    segs, x, y, z, kind = [], 0.0, 0.0, 0.0, None
    stats = {}
    for line in open(path, encoding="utf-8"):
        if line.startswith(";TYPE:"):
            kind = line[6:].strip()
        elif line.startswith(";Z:"):
            z = float(line[3:])
        elif line.startswith("; filament used [g]") or line.startswith("; estimated printing time (normal"):
            k, v = line[2:].split("=")
            stats[k.strip()] = v.strip()
        elif line.startswith("G1 "):
            mt = MOVE.match(line)
            if not mt:
                continue
            nx = float(mt["x"]) if mt["x"] else x
            ny = float(mt["y"]) if mt["y"] else y
            if mt["e"] and float(mt["e"]) > 0 and kind in COLORS:
                segs.append(((x, y, z), (nx, ny, z), kind))
            x, y = nx, ny
    return segs, stats


def main():
    segs, s2 = parse(ROOT / "THENGU_plate2_collars.gcode")
    _, s1 = parse(ROOT / "THENGU_plate1_trunk_hook.gcode")
    fig = plt.figure(figsize=(16, 8.5))
    ax = fig.add_subplot(1, 2, 1, projection="3d")
    for kind, col in COLORS.items():
        lines = [(a, b) for a, b, k in segs if k == kind and int(round(a[2] / 0.2)) % 2 == 0]
        if lines:
            ax.add_collection3d(Line3DCollection(lines, colors=col, linewidths=0.4, label=kind))
    ax.set_xlim(0, 250), ax.set_ylim(0, 210), ax.set_zlim(0, 60)
    ax.set_box_aspect((250, 210, 60))
    ax.view_init(elev=32, azim=-62)
    ax.set_title("Plate 2: 2 collars (A + B each), printed flat, no supports", fontsize=13, weight="bold")
    ax.legend(loc="upper left", fontsize=8, frameon=False)

    bx = fig.add_subplot(2, 2, 2)
    z_cut = 8.0
    for a, b, k in segs:
        if abs(a[2] - z_cut) < 0.01:
            bx.plot((a[0], b[0]), (a[1], b[1]), color=COLORS[k], lw=0.6)
    bx.set_aspect("equal")
    bx.set_title(f"Layer at z = {z_cut} mm: 4 walls, 20 % gyroid, dovetail sockets", fontsize=12, weight="bold")
    bx.set_xticks([]), bx.set_yticks([])

    tx = fig.add_subplot(2, 2, 4)
    tx.axis("off")
    text = (
        "PrusaSlicer 2.9.7  ·  PLA  ·  0.4 mm nozzle  ·  250 × 210 bed\n"
        "Layer height 0.2 mm  ·  4 perimeters (Arachne)  ·  5 top / 4 bottom\n"
        "Infill 20 % gyroid  ·  Supports: NONE  ·  Brim: none  ·  Elephant-foot comp. 0.2 mm\n\n"
        f"Plate 2, collars (the product):  {s2['filament used [g]']} g  ·  {s2['estimated printing time (normal mode)']}\n"
        f"Plate 1, trunk + hook + kit:     {s1['filament used [g]']} g  ·  {s1['estimated printing time (normal mode)']}\n\n"
        "Why this orientation: collars lie flat, so the load path around the ring\n"
        "runs along the layers (strong) and the sharp bite edge of half A is the\n"
        "first layer. Dovetail sockets open downward with a 2 mm bridged stop on top.\n"
        "Pawl slits in half B run full height, so the flexure needs no bridges.\n"
        "Trunk prints upright: sawtooth scars = upward ledge + 45° flank, no supports."
    )
    tx.text(0, 1, text, va="top", fontsize=11.5, family="monospace")
    fig.tight_layout()
    out = ROOT.parent / "images" / "06_slicer_proof.png"
    fig.savefig(out, dpi=120)
    print("wrote", out.name)


if __name__ == "__main__":
    main()
