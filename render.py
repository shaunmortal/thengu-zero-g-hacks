"""VTK helpers: CAD timeline image, slot/hook/test-weight geometry shared with the Blender pipeline.
Run: .venv/bin/python thengu/render.py   (writes images/07_cad_timeline.png)"""
import math
import pathlib
import tempfile

import cadquery as cq
import vtk

import model as m

IMG = pathlib.Path(__file__).parent / "images"
TMP = pathlib.Path(tempfile.mkdtemp())

# (rgb, metallic, roughness): what the parts would actually be printed in
WOOD_PLA = ((0.60, 0.45, 0.31), 0.0, 0.75)
ORANGE_PLA = ((0.93, 0.42, 0.06), 0.0, 0.45)
GREY_PLA = ((0.20, 0.21, 0.23), 0.0, 0.50)
BLACK_PLA = ((0.06, 0.06, 0.07), 0.0, 0.40)
STEEL = ((0.55, 0.56, 0.58), 0.0, 0.25)  # no env map in VTK offscreen: dielectric reads better
FLOOR = ((1.0, 1.0, 1.0), 0.0, 1.0)


def _actor(shape, material, i=[0]):
    i[0] += 1
    path = TMP / f"p{i[0]}.stl"
    shape.val().exportStl(str(path), tolerance=0.01, angularTolerance=0.08)
    reader = vtk.vtkSTLReader()
    reader.SetFileName(str(path))
    normals = vtk.vtkPolyDataNormals()
    normals.SetInputConnection(reader.GetOutputPort())
    normals.SetFeatureAngle(30)
    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputConnection(normals.GetOutputPort())
    actor = vtk.vtkActor()
    actor.SetMapper(mapper)
    rgb, metallic, rough = material
    p = actor.GetProperty()
    p.SetInterpolationToPBR()
    p.SetColor(*rgb)
    p.SetMetallic(metallic)
    p.SetRoughness(rough)
    return actor


def setup(items, cam_pos, focal, view_up=(0, 0, 1), size=(1600, 1200), parallel=None, floor_z=None):
    """Offscreen studio scene. Returns (window, renderer, actors in the order of items)."""
    ren = vtk.vtkRenderer()
    ren.SetBackground(1.0, 1.0, 1.0)
    ren.SetBackground2(0.86, 0.87, 0.89)
    ren.GradientBackgroundOn()
    if floor_z is not None:
        items = items + [(cq.Workplane("XY").box(8000, 8000, 2).translate((0, 0, floor_z - 1)), FLOOR)]
    actors = [_actor(shape, material) for shape, material in items]
    for a in actors:
        ren.AddActor(a)
    cam = ren.GetActiveCamera()
    cam.SetPosition(*cam_pos)
    cam.SetFocalPoint(*focal)
    cam.SetViewUp(*view_up)
    if parallel:
        cam.ParallelProjectionOn()
        cam.SetParallelScale(parallel)
    ren.AutomaticLightCreationOff()
    for pos, intensity in (((300, -500, 900), 2.6), ((-700, -300, 400), 1.0), ((200, 600, 500), 0.7)):
        light = vtk.vtkLight()
        light.SetLightTypeToSceneLight()
        light.SetPositional(False)
        light.SetPosition(*pos)
        light.SetFocalPoint(*focal)
        light.SetIntensity(intensity)
        ren.AddLight(light)
    ren.UseImageBasedLightingOff()
    ren.UseSSAOOn()
    ren.SetSSAORadius(12.0)
    ren.SetSSAOKernelSize(128)
    ren.UseShadowsOn()
    ren.UseFXAAOn()
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetSize(*size)
    win.AddRenderer(ren)
    ren.ResetCameraClippingRange()
    return win, ren, actors


def snap(win, path):
    win.Render()
    grab = vtk.vtkWindowToImageFilter()
    grab.SetInput(win)
    grab.Update()
    writer = vtk.vtkPNGWriter()
    writer.SetFileName(str(path))
    writer.SetInputConnection(grab.GetOutputPort())
    writer.Write()


def render(items, name, cam_pos, focal, **kw):
    win, ren, _ = setup(items, cam_pos, focal, **kw)
    ren.ResetCameraClippingRange()
    snap(win, IMG / f"{name}.png")
    print("wrote", name)


# ---------------------------------------------------------------- scene pieces
J_DROP = 2.5 + m.H + 2 + m.HOOK_STEM + 9  # T-bar centre -> J-ring centre


def slot_top(collar_zc, tilt):
    """World (x, z) of the hook's T-bar centre resting on the slot of a posed collar."""
    t = math.radians(tilt)
    px, pz = m.REACH, m.H / 2  # slot centre on the top face, relative to collar centre
    return px * math.cos(t) + pz * math.sin(t), -px * math.sin(t) + pz * math.cos(t) + collar_zc + 2.5


def hook_shape():
    """Hook hanging plumb, T-bar centre at the origin."""
    return m.load_hook().translate((0, 0, -m.HOOK_T / 2)).rotate((0, 0, 0), (0, 1, 0), 90)


def test_weight(x, j_centre, mass_kg=1.0):
    """Steel test weight on a ring through the J hook (stand-in for a coconut bunch)."""
    ring_c = j_centre - 10
    ring = cq.Workplane("XY").add(cq.Solid.makeTorus(8, 2, cq.Vector(x, 0, ring_c), cq.Vector(0, 1, 0)))
    r = 30.0
    height = mass_kg * 1e6 / 7.85 / (math.pi * r * r)  # steel, to the real mass
    top = ring_c - 10
    body = (
        cq.Workplane("XY").circle(r).extrude(height).edges().chamfer(1.5)
        .union(cq.Workplane("XY").workplane(offset=height).circle(5).extrude(3))
        .translate((x, 0, top - height - 3))
    )
    return ring, body


LOW_Z, HIGH_Z = m.BASE_T + 80, m.BASE_T + 170


THUMBS = pathlib.Path(__file__).parent / "blender" / "timeline"   # Blender thumbnails, if rendered
TL_CAMERA = {0: ((135, -170, 140), (25, 0, 6)), 1: ((100, -125, 105), (-14, 0, 6))}
VTK_MAT = {"pla_orange": ORANGE_PLA, "pla_charcoal": GREY_PLA}


def timeline_rows():
    """[(part label, [(feature label, shape)], material key)] in build order."""
    rows = []
    for part, build, mat in (("collar_A (load half)", m.collar_a, "pla_orange"), ("collar_B (far half)", m.collar_b, "pla_charcoal")):
        log = []
        build(log)
        rows.append((part, log, mat))
    return rows


def timeline():
    """CAD feature timeline (code-CAD equivalent of a Fusion timeline / feature tree)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.image as mpimg

    rows = timeline_rows()
    cols = max(len(log) for _, log, _ in rows)
    fig, axes = plt.subplots(len(rows), cols, figsize=(3.4 * cols, 3.6 * len(rows)))
    for r, (part, log, mat) in enumerate(rows):
        for c in range(cols):
            ax = axes[r][c]
            ax.axis("off")
            if c >= len(log):
                continue
            label, shape = log[c]
            thumb = THUMBS / f"tl_{r}_{c}.png"
            if not thumb.exists():  # fall back to a quick VTK thumbnail
                render([(shape, VTK_MAT[mat])], f"_tl_{r}_{c}", *TL_CAMERA[r], size=(700, 560))
                thumb = IMG / f"_tl_{r}_{c}.png"
            ax.imshow(mpimg.imread(thumb))
            if thumb.parent == IMG:
                thumb.unlink()
            ax.set_title(f"{c + 1}. {label}", fontsize=11)
        axes[r][0].text(-0.08, 0.5, part, transform=axes[r][0].transAxes, rotation=90,
                        va="center", ha="right", fontsize=13, weight="bold")
    fig.suptitle("THENGU CAD timeline: features in build order (model.py, CadQuery 2.8)", fontsize=15, weight="bold")
    fig.tight_layout()
    fig.savefig(IMG / "07_cad_timeline.png", dpi=110)
    print("wrote 07_cad_timeline")


if __name__ == "__main__":
    IMG.mkdir(exist_ok=True)
    timeline()  # product shots are rendered photoreal by blender/render_blender.py
