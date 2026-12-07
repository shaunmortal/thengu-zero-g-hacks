"""Write the Blender shot list (meshes + 4x4 poses, mm) from the CAD model.
Run with the project venv: .venv/bin/python thengu/blender/scene_export.py"""
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
import model as m  # noqa: E402
import render as r  # noqa: E402

OUT = HERE.parent / "out"
PROPS = HERE / "props"


def T(x=0, y=0, z=0):
    a = np.eye(4)
    a[:3, 3] = (x, y, z)
    return a


def R(axis, deg):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    a = np.eye(4)
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[axis]
    a[i, i], a[i, j], a[j, i], a[j, j] = c, -s, s, c
    return a


def collar(zc, tilt, flip=0):
    return R("z", flip) @ T(z=zc) @ R("y", tilt) @ T(z=-m.H / 2)


def hung(zc, tilt):
    x, z_top = r.slot_top(zc, tilt)
    return T(x, 0, z_top)


def obj(mesh, mat, pose):
    return {"mesh": str(mesh), "material": mat, "matrix": np.asarray(pose).tolist()}


def video(TR, A, B, HK):
    """Storyboard from anim.py turned into per-frame poses for Blender (EEVEE)."""
    import anim

    frames = []
    for f in anim.storyboard():
        (uz, ut), (lz, lt) = f["up"], f["lo"]
        load = T(z=f["lift"]) @ hung(uz, ut)
        poses = [np.eye(4), collar(uz, ut), collar(uz, ut), collar(lz, lt, 180), collar(lz, lt, 180),
                 load @ R("y", 90) @ T(z=-m.HOOK_T / 2), load, load]
        frames.append({"cam": f["cam"], "matrices": [p.tolist() for p in poses], "load_on": f["load_on"],
                       "text": f["text"], "sub": f["sub"]})
    meshes = [(TR, "pla_wood"), (A, "pla_orange"), (B, "pla_charcoal"), (A, "pla_orange"), (B, "pla_charcoal"),
              (HK, "pla_black"), (PROPS / "ring.stl", "steel"), (PROPS / "weight.stl", "steel")]
    return {
        "objects": [obj(mesh, mat, np.eye(4)) for mesh, mat in meshes],
        "load_objects": [5, 6, 7],
        "frames": frames,
        "camera": {"pos": frames[0]["cam"][0], "target": frames[0]["cam"][1], "lens": 46},  # per-frame look_at
        "world": "studio", "backdrop": True, "size": [1280, 720],
    }


def main():
    PROPS.mkdir(exist_ok=True)
    ring, weight = r.test_weight(0, -r.J_DROP)
    for name, shape in (("ring", ring), ("weight", weight)):
        shape.val().exportStl(str(PROPS / f"{name}.stl"), tolerance=0.01, angularTolerance=0.08)

    tilt, hi, lo = m.jam_angle_deg(), r.HIGH_Z, r.LOW_Z
    hook = lambda zc: hung(zc, tilt) @ R("y", 90) @ T(z=-m.HOOK_T / 2)
    A, B, TR, HK = OUT / "collar_A.stl", OUT / "collar_B.stl", OUT / "trunk.stl", OUT / "load_hook.stl"
    collars = [
        obj(A, "pla_orange", collar(hi, tilt)), obj(B, "pla_charcoal", collar(hi, tilt)),
        obj(A, "pla_orange", collar(lo, tilt, 180)), obj(B, "pla_charcoal", collar(lo, tilt, 180)),
    ]
    anchor = (hung(hi, tilt) @ np.array([0, 0, -r.J_DROP, 1]))[:3].tolist()
    shots = {
        "01_hero": {
            "objects": [obj(TR, "pla_wood", np.eye(4))] + collars + [
                obj(HK, "pla_black", hook(hi)), obj(PROPS / "ring.stl", "steel", hung(hi, tilt)),
                obj(PROPS / "weight.stl", "steel", hung(hi, tilt))],
            "camera": {"pos": [330, -380, 330], "target": [28, 0, 108], "lens": 50},
            "world": "studio", "backdrop": True, "size": [1600, 1200],
        },
        "08_concept_palm": {
            "objects": [obj(TR, "bark", np.eye(4))] + collars + [obj(HK, "pla_black", hook(hi))],
            "coconuts_at": anchor,
            "camera": {"pos": [351, -257, 115], "target": [45, 0, 115], "lens": 80, "fstop": 4.0,
                       "focus": [70, 0, 140]},
            "world": "forest", "backdrop": False, "size": [1200, 1600],
        },
        "03_exploded": {
            "objects": [
                obj(A, "pla_orange", np.eye(4)), obj(B, "pla_charcoal", T(-45, 0, -30)),
                obj(HK, "pla_black", T(m.REACH, 0, m.H + 2.5 + m.H + 2 + m.HOOK_STEM + 45) @ R("y", 90) @ T(z=-m.HOOK_T / 2)),
            ],
            "camera": {"pos": [230, -270, 220], "target": [22, 0, 10], "lens": 55},
            "world": "studio", "backdrop": True, "floor_z": -32, "size": [1600, 1200],
        },
        "05_closeup_bite_edge": {
            "objects": [obj(TR, "pla_wood", np.eye(4))] + collars[:2] + [obj(HK, "pla_black", hook(hi))],
            "camera": {"pos": [110, -135, hi + 45], "target": [18, -24, hi], "lens": 60, "fstop": 8.0},
            "world": "studio", "backdrop": True, "size": [1600, 1200],
        },
        "13_climbing_kit": {
            "objects": [obj(TR, "pla_wood", np.eye(4)),
                        obj(A, "pla_orange", collar(hi, tilt)), obj(B, "pla_charcoal", collar(hi, tilt)),
                        obj(A, "pla_orange", collar(lo, tilt)), obj(B, "pla_charcoal", collar(lo, tilt)),
                        obj(OUT / "hand_grip.stl", "pla_black", hook(hi)), obj(OUT / "foot_stirrup.stl", "pla_black", hook(lo))],
            "camera": {"pos": [380, -400, 250], "target": [40, 0, 110], "lens": 55},
            "world": "studio", "backdrop": True, "size": [1600, 1200],
        },
        "14_kit_flatlay": {
            "objects": [obj(A, "pla_orange", T(0, 45, 0)), obj(B, "pla_charcoal", T(-22, 45, 0)),
                        obj(A, "pla_orange", T(0, -45, 0)), obj(B, "pla_charcoal", T(-22, -45, 0)),
                        obj(HK, "pla_black", T(118, 40, 0) @ R("z", 90)),
                        obj(OUT / "foot_stirrup.stl", "pla_black", T(150, -55, 0) @ R("z", 90)),
                        obj(OUT / "hand_grip.stl", "pla_black", T(150, 40, 0) @ R("z", 90))],
            "camera": {"pos": [70, -150, 330], "target": [70, -5, 0], "lens": 42},
            "world": "studio", "backdrop": True, "size": [1600, 1200],
        },
        "12_pvc_pipe_use": {
            "objects": [obj(A, "pla_orange", collar(100, tilt)), obj(B, "pla_charcoal", collar(100, tilt)),
                        obj(HK, "pla_black", hook(100))],
            "pvc_pipe": True,
            "bottle_at": (hung(100, tilt) @ np.array([0, 0, -r.J_DROP, 1]))[:3].tolist(),
            "camera": {"pos": [640, -700, 90], "target": [38, 0, -55], "lens": 70, "fstop": 5.6, "focus": [40, 0, 90]},
            "world": "forest", "backdrop": False, "size": [1200, 1600],
        },
        "11_pawl_closeup": {
            "objects": [obj(TR, "pla_wood", np.eye(4))] + collars + [obj(HK, "pla_black", hook(hi))],
            "camera": {"pos": [-52, -92, hi + 92], "target": [-11, -19, hi + 4], "lens": 70, "fstop": 9.0},
            "world": "studio", "backdrop": True, "size": [1600, 1200],
        },
        "04_bottom_dovetails": {
            # flipped onto its top face so the underside (open dovetail sockets) faces the camera
            "objects": [obj(A, "pla_orange", T(z=m.H) @ R("x", 180)), obj(B, "pla_charcoal", T(z=m.H) @ R("x", 180))],
            "camera": {"pos": [20, -60, 300], "target": [20, 0, 8], "lens": 50},
            "world": "studio", "backdrop": True, "size": [1600, 1200],
        },
    }
    for row, (_, log, mat) in enumerate(r.timeline_rows()):
        pos, target = r.TL_CAMERA[row]
        for col, (_, shape) in enumerate(log):
            stl = PROPS / f"tl_{row}_{col}.stl"
            shape.val().exportStl(str(stl), tolerance=0.01, angularTolerance=0.08)
            shots[f"tl_{row}_{col}"] = {
                "objects": [obj(stl, mat, np.eye(4))], "camera": {"pos": pos, "target": target, "lens": 54},
                "world": "studio", "backdrop": True, "size": [700, 560], "out_dir": "timeline",
            }
    shots["video"] = video(TR, A, B, HK)
    (HERE / "shots.json").write_text(json.dumps(shots, indent=1))
    print("wrote shots.json:", ", ".join(shots))


if __name__ == "__main__":
    main()
