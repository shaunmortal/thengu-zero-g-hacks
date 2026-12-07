"""THENGU: a climbing collar that grips harder the heavier the load.
Zero-G Hacks 2026, theme "Defying Gravity".

Run:  .venv/bin/python thengu/model.py
Builds every part, runs the engineering checks, exports STEP + STL to thengu/out/.
Units: mm. The trunk axis is Z. Load side of every collar is +X.
"""
import math
import os
import pathlib

import cadquery as cq

OUT = pathlib.Path(__file__).parent / "out"

# ---------------------------------------------------------------- trunk (1:6 coconut palm)
TRUNK_D = float(os.environ.get("THENGU_POLE_D", 50.0))   # 50 mm: 1:6 palm, and standard PVC pipe OD
TRUNK_H = 200.0
BASE_D, BASE_T = 120.0, 6.0
SCAR_DEPTH = 1.2              # sawtooth leaf scars: flat upward ledge (the pawl catches it) + 45 deg flank

# ---------------------------------------------------------------- collar
CLEAR = 0.8                    # radial clearance per side: slides freely when held level
BORE_R = TRUNK_D / 2 + CLEAR
WALL = 7.0
RING_R = BORE_R + WALL
H = 16.0                       # collar height = moment arm of the jamming couple
REACH = TRUNK_D / 2 + 55.0     # trunk axis -> load line (80 mm at 50 mm); keeps e/h well above 1/(2 mu)
ARM_W = 10.0
SLOT_W = 6.5                   # open slot at the arm tip for the load hook
LEAD_IN = 1.0                  # chamfer on the two inner edges that must NOT bite

# ---------------------------------------------------------------- seam dovetails (A holds the sockets)
BOSS_HALF_X, BOSS_OUT = 9.0, RING_R + 7.2
DT_NECK, DT_HEAD, DT_DEPTH = 4.0, 7.0, 6.0
DT_CLR = 0.25                  # sliding fit, 0.4 mm nozzle
DT_STOP = 2.0                  # socket closed at the top: B slides up into a hard stop
RIB_W, RIB_INTERF = 0.6, 0.15  # crush rib keeps B from dropping out when unloaded
SEAM_YC = (BORE_R + BOSS_OUT) / 2

# ---------------------------------------------------------------- load hook
HOOK_T = 5.0                   # printed flat, this is its thickness
HOOK_SHAFT = 4.0               # square shaft, diagonal 5.66 < SLOT_W
HOOK_STEM = 20.0

MU_DESIGN = 0.20               # PLA on PLA, conservative static friction
PLA_DENSITY = 1.24e-3          # g/mm^3
PLA_E, PLA_STRENGTH = 3000.0, 35.0   # printed PLA, MPa (conservative)

# ---------------------------------------------------------------- fall-arrest pawl (printed into half B)
PAWL_T, PAWL_SLIT = 1.2, 0.8        # tongue: 3 extrusion lines thick, cut free by 0.8 mm slits
PAWL_LEN = 18.0                     # tongue length is kept constant across pole sizes (sets strain)
PAWL_FIX = -100.0                   # tongue runs along the bore from here (deg) to its free tip
PAWL_TIP = PAWL_FIX - round(math.degrees(PAWL_LEN / (TRUNK_D / 2 + 0.8 + 0.6)))
TOOTH_P, TOOTH_Z, TOOTH_W = 1.8, 6.0, 9.0   # protrusion into the bore, flat underside height, arc width (deg)
TAB_H, TAB_W = 6.0, 10.0            # release tab above the top face (mm), arc width (deg)


# ================================================================= physics
def min_mu_to_lock(reach=REACH, h=H):
    """Collar jams on two diagonal edges. Moments: F*e = N*h. Friction 2*mu*N >= F
    gives e >= h / (2 mu), independent of the load F."""
    return h / (2 * reach)


def jam_angle_deg(bore_r=BORE_R, h=H, trunk_d=TRUNK_D):
    """Tilt at which the bottom inner edge (load side) and the top inner edge (far side)
    both touch the trunk: 2 R cos(t) - h sin(t) = D."""
    r = math.hypot(2 * bore_r, h)
    phi = math.atan2(h, 2 * bore_r)
    return math.degrees(math.acos(trunk_d / r) - phi)


def contact_force(load_n, reach=REACH, h=H):
    return load_n * reach / h


def tolerance_study():
    """Jam tilt across pipe OD and print error. The lock condition (min mu) does not change at all."""
    out = {}
    for od in (TRUNK_D - 0.6, TRUNK_D, TRUNK_D + 0.6):
        tilts = [jam_angle_deg(bore_r=BORE_R + err, trunk_d=od) for err in (-0.2, 0.2)]
        out[od] = f"{min(tilts):.1f}-{max(tilts):.1f}"
    return out


# ================================================================= parts
SCAR_ZS = (24, 45, 63, 86, 104, 127, 146, 168, 186)   # irregular, like a real palm
SCAR_TILTS = (2.0, -1.5, 1.0, -2.5, 1.5, -1.0, 2.5, -2.0, 1.0)
FLARE_D, FLARE_H = TRUNK_D + 10.0, 22.0                 # palms swell at the base


def trunk():
    r, rf = TRUNK_D / 2, FLARE_D / 2
    base = cq.Workplane("XY").circle(BASE_D / 2).extrude(BASE_T).edges(">Z").fillet(2.0)
    flare = (
        cq.Workplane("XZ")
        .polyline([(0, BASE_T), (rf, BASE_T), (r + 2.5, BASE_T + FLARE_H * 0.45), (r, BASE_T + FLARE_H), (0, BASE_T + FLARE_H)])
        .close()
        .revolve(360, (0, 0, 0), (0, 1, 0))
    )
    pole = cq.Workplane("XY").workplane(offset=BASE_T).circle(r).extrude(TRUNK_H)
    body = base.union(pole).union(flare).faces(">Z").edges().chamfer(1.0)
    groove = (
        cq.Workplane("XZ")
        .polyline([(r + 1, 0), (r - SCAR_DEPTH, 0), (r + 1, SCAR_DEPTH + 1)])   # ledge faces up, flank 45 deg
        .close()
        .revolve(360, (0, 0, 0), (0, 1, 0))
    )
    for z, tilt in zip(SCAR_ZS, SCAR_TILTS):
        body = body.cut(groove.rotate((0, 0, 0), (1, 0.3, 0), tilt).translate((0, 0, BASE_T + z)))
    return body


def _ring_half(sign):
    """sign=+1: load half A (x >= 0), sign=-1: half B (x <= 0)."""
    ring = cq.Workplane("XY").circle(RING_R).circle(BORE_R).extrude(H)
    bosses = (
        cq.Workplane("XY")
        .pushPoints([(0, SEAM_YC), (0, -SEAM_YC)])
        .rect(2 * BOSS_HALF_X, BOSS_OUT - BORE_R)
        .extrude(H)
        .edges("|Z").fillet(2.0)
    )
    body = ring.union(bosses).cut(cq.Workplane("XY").circle(BORE_R).extrude(H))
    keep = cq.Workplane("XY").center(sign * 60, 0).rect(120, 200).extrude(H)
    return body.intersect(keep)


def _dovetail(clr=0.0, height=H):
    """Tenon on B pointing +X, one per seam; with clr>0 it is A's socket."""
    n, hd = DT_NECK / 2 + clr, DT_HEAD / 2 + clr
    pts = [(-0.5, -n), (DT_DEPTH + clr, -hd), (DT_DEPTH + clr, hd), (-0.5, n)]
    shapes = None
    for yc in (SEAM_YC, -SEAM_YC):
        s = cq.Workplane("XY").polyline([(x, y + yc) for x, y in pts]).close().extrude(height)
        shapes = s if shapes is None else shapes.union(s)
    return shapes


def _round_vertical(body, r, keep):
    """Fillet vertical edges whose centre satisfies keep(c), one at a time, halving r where
    the geometry is too tight (OCC rejects the whole batch if one edge fails)."""
    targets = [e.Center() for e in body.edges("|Z").vals() if keep(e.Center())]
    for t in targets:
        near = [e for e in body.edges("|Z").vals() if (e.Center() - t).Length < 0.5]
        for radius in (r, r / 2, r / 4):
            try:
                body = body.newObject(near[:1]).fillet(radius)
                break
            except Exception:
                continue
    return body


def _sector(r0, r1, a0, a1, z0, z1):
    """Annular sector: radii r0..r1, angles a0..a1 (deg, CCW from +X), heights z0..z1."""
    def pt(r, a):
        return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
    am = (a0 + a1) / 2
    return (
        cq.Workplane("XY").workplane(offset=z0)
        .moveTo(*pt(r0, a0)).threePointArc(pt(r0, am), pt(r0, a1))
        .lineTo(*pt(r1, a1)).threePointArc(pt(r1, am), pt(r1, a0))
        .close().extrude(z1 - z0)
    )


def _pawl(body):
    """Compliant ratchet pawl: a 1.2 mm tongue of the bore wall, cut free on its outer side and tip,
    with a flat-bottomed tooth that drops into the leaf-scar ledges and a release tab on top."""
    r_out = BORE_R + PAWL_T
    tip_gap = math.degrees(PAWL_SLIT / r_out)
    slits = (_sector(r_out, r_out + PAWL_SLIT, PAWL_TIP - tip_gap, PAWL_FIX, -1, H + 1)
             .union(_sector(BORE_R - 1, r_out + PAWL_SLIT, PAWL_TIP - tip_gap, PAWL_TIP, -1, H + 1)))
    tooth = (
        cq.Workplane("XZ")
        .polyline([(BORE_R + 0.3, TOOTH_Z), (BORE_R - TOOTH_P, TOOTH_Z), (BORE_R + 0.3, TOOTH_Z + TOOTH_P + 0.3)])
        .close()
        .revolve(360, (0, 0, 0), (0, 1, 0))
        .intersect(_sector(1, BORE_R + 1, PAWL_TIP, PAWL_TIP + TOOTH_W, 0, H))
    )
    tab = _sector(BORE_R + 0.3, r_out, PAWL_TIP, PAWL_TIP + TAB_W, H - 0.01, H + TAB_H)
    return body.cut(slits).union(tooth).union(tab)


def pawl_numbers():
    """Hand calcs for the pawl tongue (straight-beam approximation of the arc)."""
    length = math.radians(PAWL_TIP - PAWL_FIX) * -(BORE_R + PAWL_T / 2)
    k = 3 * PLA_E * (H * PAWL_T ** 3 / 12) / length ** 3            # radial spring rate, N/mm
    engage = min(TOOTH_P - CLEAR, SCAR_DEPTH)                      # tooth depth in a ledge, collar centred
    worst_strain = 1.5 * PAWL_T * TOOTH_P / length ** 2            # collar pushed fully toward the pawl
    catch = PLA_STRENGTH * (PAWL_T * H ** 3 / 12) / (length * H / 2)   # tongue bending (strong axis)
    return {"length": length, "k": k, "preload": k * (TOOTH_P - CLEAR), "engage": engage,
            "strain": worst_strain, "catch": catch}


def _off_seam(c):
    return abs(c.x) > 0.5


def _step(log, label, body):
    """Record a feature for the CAD timeline image (log=None: normal build)."""
    if log is not None:
        log.append((label, body))
    return body


def collar_a(log=None):
    """Load half: arm, hook slot, dovetail sockets, sharp bite edge at the bottom."""
    half = _step(log, "Ring + seam bosses,\nsplit at X=0", _ring_half(+1))
    arm = (
        cq.Workplane("XY")
        .polyline([(RING_R - 12, -17), (RING_R + 24, -6.5), (REACH, -5.5),   # starts inside the wall:
                   (REACH, 5.5), (RING_R + 24, 6.5), (RING_R - 12, 17)])    # one clean, fillettable junction
        .close()
        .extrude(H)
    )
    tip = cq.Workplane("XY").center(REACH, 0).circle(8.0).extrude(H)
    body = half.union(arm).union(tip).cut(cq.Workplane("XY").circle(BORE_R).extrude(H))
    body = _step(log, "Tapered arm + tip boss\n(e = 80), filleted", _round_vertical(body, 3.0, _off_seam))
    slot = (
        cq.Workplane("XY")
        .center(REACH + 10, 0)
        .rect(20, SLOT_W)
        .extrude(H)
        .union(cq.Workplane("XY").center(REACH, 0).circle(SLOT_W / 2).extrude(H))
    )
    body = _step(log, "Hook slot\n(6.5 mm)", body.cut(slot))
    body = _step(log, "Dovetail sockets\n+0.25 clr, 2 mm stop", body.cut(_dovetail(clr=DT_CLR, height=H - DT_STOP)))
    lead_in = cq.Workplane("XZ").polyline(
        [(BORE_R - 0.01, H + 0.01), (BORE_R + LEAD_IN, H + 0.01), (BORE_R - 0.01, H - LEAD_IN)]
    ).close().revolve(360, (0, 0, 0), (0, 1, 0))
    return _step(log, "Lead-in chamfer on top;\nbottom edge stays sharp", body.cut(lead_in))


def collar_b(log=None):
    """Far half: dovetail tenons, crush ribs, sharp bite edge at the top."""
    half = _step(log, "Ring + seam bosses,\nsplit at X=0", _ring_half(-1))
    half = _step(log, "Outline fillets\n(R3, seam faces kept sharp)", _round_vertical(half, 3.0, _off_seam))
    tenon_h = H - DT_STOP - DT_CLR
    body = _step(log, "Dovetail tenons", half.union(_dovetail(clr=0.0, height=tenon_h)))
    rib = None
    for yc in (SEAM_YC, -SEAM_YC):
        r = (
            cq.Workplane("XY")
            .center(DT_DEPTH + DT_CLR / 2 + RIB_INTERF / 2, yc)
            .rect(DT_CLR + RIB_INTERF, RIB_W)
            .extrude(tenon_h - 2)
            .translate((0, 0, 1))
        )
        rib = r if rib is None else rib.union(r)
    body = _step(log, "Crush ribs\n(0.15 mm interference)", body.union(rib))
    lead_in = cq.Workplane("XZ").polyline(
        [(BORE_R - 0.01, -0.01), (BORE_R + LEAD_IN, -0.01), (BORE_R - 0.01, LEAD_IN)]
    ).close().revolve(360, (0, 0, 0), (0, 1, 0))
    body = _step(log, "Fall-arrest pawl: flexure\ntongue, tooth, release tab", _pawl(body))
    return _step(log, "Lead-in chamfer at bottom;\ntop edge stays sharp", body.cut(lead_in))


def load_hook():
    """Printed flat in XY; in use X becomes vertical (T-bar on top of the arm, J below)."""
    t_bar = cq.Workplane("XY").center(0, 0).rect(5, 22).extrude(HOOK_T)
    shaft = cq.Workplane("XY").center(2.5 + (H + 2) / 2, 0).rect(H + 2, HOOK_SHAFT).extrude(HOOK_T)
    stem = cq.Workplane("XY").center(2.5 + H + 2 + HOOK_STEM / 2, 0).rect(HOOK_STEM, 7).extrude(HOOK_T)
    x0 = 2.5 + H + 2 + HOOK_STEM
    j = (
        cq.Workplane("XY")
        .center(x0 + 9, 0)
        .circle(12.5)
        .circle(6.5)
        .extrude(HOOK_T)
        .cut(cq.Workplane("XY").center(x0 + 9, -10).rect(10, 20).extrude(HOOK_T))
    )
    hook = t_bar.union(shaft).union(stem).union(j)
    return _round_vertical(hook, 1.0, lambda c: True)


# ================================================================= assembly
# ---------------------------------------------------------------- climbing kit: same T-bar interface as the hook
FOOT_W, FOOT_BAR = 48.0, 8.0          # stirrup tread width (1:6 -> ~29 cm) and bar depth
GRIP_W, GRIP_L, GRIP_BAR = 34.0, 26.0, 5.0


def _t_head():
    """T-bar that rests on the arm and the square shaft that drops through the slot (shared by every accessory)."""
    t_bar = cq.Workplane("XY").rect(5, 22).extrude(HOOK_T)
    shaft = cq.Workplane("XY").center(2.5 + (H + 2) / 2, 0).rect(H + 2, HOOK_SHAFT).extrude(HOOK_T)
    return t_bar.union(shaft)


def foot_stirrup():
    """Foot loop for the lower collar. Printed flat; in use X points down."""
    x0, x1 = 2.5 + H + 2 - 2, 72.0
    outer = cq.Workplane("XY").polyline([(x0, -4), (x0, 4), (x1 - FOOT_BAR - 6, FOOT_W / 2), (x1, FOOT_W / 2),
                                         (x1, -FOOT_W / 2), (x1 - FOOT_BAR - 6, -FOOT_W / 2)]).close().extrude(HOOK_T)
    hole = cq.Workplane("XY").polyline([(x0 + 12, 0), (x1 - FOOT_BAR - 6, FOOT_W / 2 - 7), (x1 - FOOT_BAR, FOOT_W / 2 - 7),
                                        (x1 - FOOT_BAR, -FOOT_W / 2 + 7), (x1 - FOOT_BAR - 6, -FOOT_W / 2 + 7)]).close().extrude(HOOK_T)
    ridges = None
    for k in range(-4, 5):                                       # tread ridges on the standing face
        rib = cq.Workplane("XY").center(x1 + 0.6, k * 5).rect(1.2, 2.0).extrude(HOOK_T)
        ridges = rib if ridges is None else ridges.union(rib)
    body = _t_head().union(outer.cut(hole)).union(ridges)
    return _round_vertical(body, 1.5, lambda c: c.x > x0 + 1)


def hand_grip():
    """D-handle for the upper collar. Printed flat; in use X points down."""
    x0 = 2.5 + H + 2
    stem = cq.Workplane("XY").center(x0 + 3, 0).rect(8, 7).extrude(HOOK_T)
    ring = (cq.Workplane("XY").center(x0 + 6 + GRIP_L / 2, 0).rect(GRIP_L, GRIP_W).extrude(HOOK_T)
            .cut(cq.Workplane("XY").center(x0 + 6 + GRIP_L / 2, 0).rect(GRIP_L - 2 * GRIP_BAR, GRIP_W - 2 * GRIP_BAR).extrude(HOOK_T)))
    body = _t_head().union(stem).union(ring)
    return _round_vertical(body, 2.0, lambda c: c.x > x0 + 1)


def kit_numbers(load=20.0):
    """Foot bar as a simply supported beam (worst case: load at mid-span), stirrup straps in tension."""
    span = FOOT_W - 7
    sigma_bar = (load * span / 4) / (HOOK_T * FOOT_BAR ** 2 / 6)
    sigma_grip = (load * (GRIP_W - GRIP_BAR) / 4) / (HOOK_T * GRIP_BAR ** 2 / 6)
    return {"foot bar": sigma_bar, "grip bar": sigma_grip}


def collar_pose(shape, z_center, tilt_deg):
    """Collar modelled with bottom at z=0; tilt load side down about Y through its centre."""
    return shape.translate((0, 0, -H / 2)).rotate((0, 0, 0), (0, 1, 0), tilt_deg).translate((0, 0, z_center))


def assembly():
    tilt = jam_angle_deg()
    a, b = collar_a(), collar_b()
    asm = cq.Assembly(name="THENGU")
    asm.add(trunk(), name="trunk", color=cq.Color(0.55, 0.42, 0.30))
    for i, zc in enumerate((BASE_T + 60, BASE_T + 140)):
        asm.add(collar_pose(a, zc, tilt), name=f"collar{i}_A", color=cq.Color(0.95, 0.55, 0.10))
        asm.add(collar_pose(b, zc, tilt), name=f"collar{i}_B", color=cq.Color(0.15, 0.55, 0.35))
    return asm


# ================================================================= checks + export
def _vol(w):
    return w.val().Volume() if w.vals() else 0.0


def run_checks():
    mu_min = min_mu_to_lock()
    tilt = jam_angle_deg()
    assert mu_min < MU_DESIGN / 1.5, f"lever too short: needs mu >= {mu_min:.3f}"
    assert 2 < tilt < 10, f"jam tilt {tilt:.2f} deg outside the visible-but-safe range"
    assert SLOT_W > HOOK_SHAFT * math.sqrt(2), "hook shaft cannot pass the slot"

    t, a, b = trunk(), collar_a(), collar_b()
    for name, p in (("trunk", t), ("collar_A", a), ("collar_B", b), ("hook", load_hook())):
        assert p.val().isValid(), f"{name} is not a valid solid"

    # A and B assembled level must not overlap except at the intended crush ribs
    ab = _vol(a.intersect(b))
    rib_vol = 2 * RIB_W * RIB_INTERF * (H - DT_STOP - DT_CLR - 2)
    assert ab <= rib_vol * 1.05, f"A/B overlap {ab:.2f} mm^3 > crush ribs {rib_vol:.2f}"

    # level collar clears the trunk everywhere except the pawl tooth, which is preloaded against it
    zc = BASE_T + 60
    tooth_vol = 0.5 * TOOTH_P ** 2 * math.radians(TOOTH_W) * BORE_R
    level_a = _vol(t.intersect(collar_pose(a, zc, 0)))
    level_b = _vol(t.intersect(collar_pose(b, zc, 0)))
    assert level_a < 1e-6, f"level collar A touches trunk ({level_a:.4f} mm^3)"
    assert level_b < tooth_vol, f"collar B touches trunk beyond the pawl tooth ({level_b:.2f} mm^3)"

    for name, part in (("stirrup", foot_stirrup()), ("grip", hand_grip())):
        assert part.val().isValid(), f"{name} is not a valid solid"
    kit = kit_numbers()
    assert max(kit.values()) < PLA_STRENGTH / 3, f"kit accessory too weak: {kit}"

    pw = pawl_numbers()
    assert pw["engage"] >= 0.8, "pawl tooth would not seat in a leaf-scar ledge"
    assert pw["strain"] < 0.015, f"pawl flexure strain {pw['strain']:.3%} too high for PLA"
    assert pw["catch"] > 3 * 20.0, "pawl cannot arrest 3x the design load"

    # at the jam tilt it touches (tiny overlap from edges), 1 deg further it would bite in
    jam = _vol(t.intersect(collar_pose(a, zc, tilt)))
    deeper = _vol(t.intersect(collar_pose(a, zc, tilt + 1.0)))
    assert jam < 1.0 < deeper, f"jam contact wrong: at tilt {jam:.3f}, at tilt+1 {deeper:.3f}"

    load = 20.0  # N, a 2 kg bunch on a 1:6 model
    n = contact_force(load)
    arm_sigma = load * (REACH - RING_R) / (ARM_W * H ** 2 / 6)
    report = {
        "min friction coefficient to lock": round(mu_min, 3),
        "safety factor on friction (mu=0.20)": round(MU_DESIGN / mu_min, 2),
        "jam tilt (deg)": round(tilt, 2),
        "contact force per edge at 20 N load (N)": round(n, 1),
        "arm bending stress at 20 N (MPa)": round(arm_sigma, 2),
        "A/B overlap = crush ribs (mm^3)": round(ab, 2),
        "collar mass A+B (g)": round((a.val().Volume() + b.val().Volume()) * PLA_DENSITY, 1),
        "pawl tongue length (mm)": round(pw["length"], 1),
        "pawl spring rate (N/mm) / preload (N)": f"{pw['k']:.2f} / {pw['preload']:.1f}",
        "pawl tooth engagement in a ledge (mm)": round(pw["engage"], 2),
        "pawl worst-case flexure strain": f"{pw['strain']:.2%}",
        "pawl arrest load before tongue yields (N)": round(pw["catch"]),
        "tolerance study (pipe OD -> jam tilt, deg)": tolerance_study(),
        "stirrup / grip bar stress at 20 N (MPa)": f"{kit['foot bar']:.1f} / {kit['grip bar']:.1f}",
    }
    return report


def export():
    OUT.mkdir(exist_ok=True)
    parts = {"trunk": trunk(), "collar_A": collar_a(), "collar_B": collar_b(), "load_hook": load_hook(),
             "foot_stirrup": foot_stirrup(), "hand_grip": hand_grip()}
    for name, p in parts.items():
        cq.exporters.export(p, str(OUT / f"{name}.step"))
        cq.exporters.export(p, str(OUT / f"{name}.stl"), tolerance=0.02, angularTolerance=0.1)
    assembly().save(str(OUT / "THENGU_assembly.step"))
    return list(parts)


if __name__ == "__main__":
    for k, v in run_checks().items():
        print(f"{k:42s} {v}")
    print("exported:", export())
