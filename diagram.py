"""'How it locks' figure, drawn from the real model dimensions. Run: .venv/bin/python thengu/diagram.py"""
import math
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, FancyArrowPatch

import model as m

IMG = pathlib.Path(__file__).parent / "images"
BARK, ORANGE, GREEN, INK = "#6b4b30", "#f0861a", "#21915c", "#1d1d1f"


def rot(x, z, t):
    return x * math.cos(t) + z * math.sin(t), -x * math.sin(t) + z * math.cos(t)


def arrow(ax, start, end, color, label=None, off=(0, 0)):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=16, lw=2.2, color=color))
    if label:
        ax.text(end[0] + off[0], end[1] + off[1], label, color=color, fontsize=12, weight="bold")


def mechanism(ax):
    t = math.radians(m.jam_angle_deg())
    h2, ri, ro = m.H / 2, m.BORE_R, m.RING_R
    ax.add_patch(Polygon([(-25, -38), (25, -38), (25, 34), (-25, 34)], color=BARK, alpha=0.9))
    ax.text(0, -33, "trunk", color="white", ha="center", fontsize=11)
    tip = m.REACH - m.SLOT_W / 2
    a_sec = [(ri + m.LEAD_IN, h2), (tip, h2), (tip, -h2), (ri, -h2), (ri, h2 - m.LEAD_IN)]
    b_sec = [(-ro, h2), (-ri, h2), (-ri, -h2 + m.LEAD_IN), (-ri - m.LEAD_IN, -h2), (-ro, -h2)]
    ax.add_patch(Polygon([rot(x, z, t) for x, z in a_sec], color=ORANGE))
    ax.add_patch(Polygon([rot(x, z, t) for x, z in b_sec], color=GREEN))

    p1, p2 = rot(ri, -h2, t), rot(-ri, h2, t)
    load = rot(m.REACH, 0, t)
    for p in (p1, p2):
        ax.plot(*p, "o", color=INK, ms=7, zorder=5)
    arrow(ax, (load[0], load[1] - 2), (load[0], load[1] - 22), "#c0392b", "F (load)", (2, -2))
    arrow(ax, (p1[0] - 11, p1[1]), (p1[0] - 0.5, p1[1]), INK, "N", (-14, -6))
    arrow(ax, (p2[0] + 11, p2[1]), (p2[0] + 0.5, p2[1]), INK, "N", (9, 3))
    arrow(ax, (p1[0] + 1.5, p1[1] - 12), (p1[0] + 1.5, p1[1] - 1), "#2471a3", "μN", (2, -10))
    arrow(ax, (p2[0] - 1.5, p2[1] - 12), (p2[0] - 1.5, p2[1] - 1), "#2471a3", "μN", (-12, -10))

    ax.annotate("", xy=(m.REACH, 24), xytext=(0, 24), arrowprops=dict(arrowstyle="<->", color=INK))
    ax.text(m.REACH / 2, 26, f"e = {m.REACH:.0f} mm", ha="center", fontsize=11)
    ax.annotate("", xy=(-ro - 13, -h2), xytext=(-ro - 13, h2), arrowprops=dict(arrowstyle="<->", color=INK))
    ax.text(-ro - 15, 0, f"h = {m.H:.0f}", ha="right", va="center", fontsize=11)
    ax.text(p1[0] + 2, p1[1] + 3.5, "bite edge", fontsize=9, color=INK)
    ax.text(p2[0] - 20, p2[1] + 3, "bite edge", fontsize=9, color=INK)
    ax.text(30, -30, f"tilt {math.degrees(t):.1f}° (clearance {m.CLEAR} mm/side)", fontsize=10, color=INK)
    ax.set_xlim(-56, 92)
    ax.set_ylim(-40, 34)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Section through the collar at the jam angle", fontsize=13, weight="bold")


def grip_vs_load(ax):
    loads = [0, 50, 100, 150, 200]
    for mu, ls in ((0.10, ":"), (0.20, "-"), (0.30, "--")):
        cap = [2 * mu * m.REACH / m.H * f for f in loads]
        ax.plot(loads, cap, ls, color="#2471a3", lw=2, label=f"friction grip, μ = {mu:.1f}" + (" (= threshold)" if mu == 0.10 else ""))
    ax.plot(loads, loads, color="#c0392b", lw=2.5, label="load F (what must be held)")
    ax.fill_between(loads, loads, [2 * 0.2 * m.REACH / m.H * f for f in loads], color="#2471a3", alpha=0.08)
    ax.set_xlabel("load F (N)")
    ax.set_ylabel("force (N)")
    ax.set_title("Heavier load → tighter grip", fontsize=13, weight="bold")
    ax.legend(frameon=False, fontsize=10)
    ax.grid(alpha=0.3)
    ax.text(10, 330, f"grip / load = 2μe/h\n= {2 * 0.2 * m.REACH / m.H:.1f}× at μ = 0.2,\nfor ANY load", fontsize=11)


def pawl_panel(ax, caught):
    """Section through half B at the pawl: trunk with sawtooth leaf scars on the left, collar wall on the right."""
    r, d = m.TRUNK_D / 2, m.SCAR_DEPTH
    ledge = 0.0
    zt = ledge if caught else ledge + 4.0                  # tooth underside height
    shift = 0.0 if caught else 1.0                         # tongue pushed out while riding the flank
    lo, hi = zt - 12, zt + 17
    prof = [(18, lo - 1), (r, lo - 1)]
    for z in (ledge - 22, ledge):
        prof += [(r, z), (r - d, z), (r, z + d)]
    prof += [(r, hi + 1), (18, hi + 1)]
    ax.add_patch(Polygon(prof, color=BARK, alpha=0.9))
    ax.text(19, hi - 2, "trunk", color="white", fontsize=12)
    z0 = zt - m.TOOTH_Z
    x_in, x_t = m.BORE_R + shift, m.BORE_R + m.PAWL_T + shift
    ax.add_patch(Polygon([(m.BORE_R + m.PAWL_T + m.PAWL_SLIT, z0), (m.RING_R, z0), (m.RING_R, z0 + m.H),
                          (m.BORE_R + m.PAWL_T + m.PAWL_SLIT, z0 + m.H)], color=GREEN, alpha=0.5))
    ax.add_patch(Polygon([(x_in, z0), (x_t, z0), (x_t, z0 + m.H + m.TAB_H), (x_in + 0.3, z0 + m.H + m.TAB_H),
                          (x_in + 0.3, z0 + m.H), (x_in, z0 + m.H)], color=GREEN))
    ax.add_patch(Polygon([(x_in, zt), (x_in - m.TOOTH_P, zt), (x_in, zt + m.TOOTH_P)], color=GREEN))
    ax.text(m.RING_R + 0.5, z0 + m.H - 1.5, "collar\nhalf B", fontsize=11, va="top")
    ax.annotate("release tab", xy=(x_t, z0 + m.H + m.TAB_H - 1), xytext=(x_t + 2.5, z0 + m.H + m.TAB_H - 0.5),
                fontsize=11, arrowprops=dict(arrowstyle="->"))
    ax.annotate("flexure tongue\n(1.2 mm, 18 mm long)", xy=(x_in + 0.6, z0 + 3), xytext=(m.RING_R + 0.5, z0 + 1),
                fontsize=10, arrowprops=dict(arrowstyle="->"))
    if caught:
        arrow(ax, (37.5, zt + 9), (37.5, zt + 2), "#c0392b", "slips", (0.4, 3))
        ax.annotate("flat tooth on the\nupward ledge:\nstops dead", xy=(x_in - 1, zt), xytext=(m.RING_R + 0.5, zt - 9),
                    fontsize=11, color="#c0392b", arrowprops=dict(arrowstyle="->", color="#c0392b"))
        ax.set_title("Friction fails (wet bark): the pawl catches", fontsize=13, weight="bold")
    else:
        arrow(ax, (37.5, zt - 4), (37.5, zt + 4), "#2471a3", "climb", (0.4, 0))
        arrow(ax, (x_in - 1.6, zt + 0.7), (x_in + 1.6, zt + 0.7), INK)
        ax.annotate("45° flank cams the\ntooth out: click", xy=(r - 0.3, ledge + 0.6), xytext=(m.RING_R + 0.5, zt - 9),
                    fontsize=11, arrowprops=dict(arrowstyle="->"))
        ax.set_title("Climbing: the tooth clicks over each scar", fontsize=13, weight="bold")
    ax.set_xlim(18, 42)
    ax.set_ylim(lo, hi)
    ax.set_aspect("equal")
    ax.axis("off")


def pawl_figure():
    pw = m.pawl_numbers()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 7.4))
    pawl_panel(a1, caught=False)
    pawl_panel(a2, caught=True)
    fig.suptitle(
        f"Printed fall-arrest pawl: {m.PAWL_T} mm flexure tongue, {pw['length']:.0f} mm long  ·  preload {pw['preload']:.1f} N  ·  "
        f"worst-case strain {pw['strain']:.1%}  ·  tooth engagement {pw['engage']:.1f} mm  ·  arrests ~{pw['catch']:.0f} N",
        fontsize=12, y=0.04,
    )
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(IMG / "10_pawl_how.png", dpi=130)
    print("wrote 10_pawl_how")


if __name__ == "__main__":
    IMG.mkdir(exist_ok=True)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(15, 7.0), gridspec_kw={"width_ratios": [1.45, 1]})
    mechanism(a1)
    grip_vs_load(a2)
    fig.suptitle(
        "Moments: F·e = N·h      Friction holds if 2μN ≥ F      ⇒  locks when  e ≥ h / (2μ)   — the load F cancels out\n"
        f"Needs e ≥ {m.H / (2 * 0.2):.0f} mm at μ = 0.2 (PLA on PLA).  THENGU uses e = {m.REACH:.0f} mm, so it still locks down to μ = {m.min_mu_to_lock():.2f}.",
        fontsize=12.5, y=0.075, va="center",
    )
    fig.tight_layout(rect=(0, 0.13, 1, 1))
    fig.savefig(IMG / "02_how_it_locks.png", dpi=130)
    print("wrote 02_how_it_locks")
    pawl_figure()
