"""Lay the STLs out on a 250 x 210 bed (PrusaSlicer's CLI --merge crashes on 3MF export)."""
import pathlib
import trimesh

ROOT = pathlib.Path(__file__).parent.parent
PLATES = {
    "plate1_trunk_hook": [("trunk", 5, 45, 0), ("load_hook", 135, 90, 0), ("foot_stirrup", 135, 5, 0),
                          ("hand_grip", 135, 135, 0)],
    "plate2_collars": [("collar_A", 5, 5, 0), ("collar_A", 5, 95, 0), ("collar_B", 140, 5, 0), ("collar_B", 140, 95, 0)],
}

for plate, items in PLATES.items():
    scene = trimesh.Scene()
    for i, (name, x, y, _) in enumerate(items):
        mesh = trimesh.load(ROOT / "out" / f"{name}.stl")
        lo = mesh.bounds[0]
        mesh.apply_translation((x - lo[0], y - lo[1], -lo[2]))
        assert mesh.bounds[1][0] <= 250 and mesh.bounds[1][1] <= 210, f"{name} off the bed"
        scene.add_geometry(mesh, node_name=f"{name}_{i}")
    scene.export(ROOT / "slicer" / f"_{plate}_layout.3mf")
    print(plate, "ok")
