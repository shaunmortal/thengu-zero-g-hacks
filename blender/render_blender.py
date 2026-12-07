"""Photoreal Cycles renders of the THENGU shots (reads shots.json from scene_export.py).
Run:  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \
          -P thengu/blender/render_blender.py -- [shot ...] [--samples N]"""
import json
import math
import pathlib
import sys

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

HERE = pathlib.Path(__file__).parent
IMG = HERE.parent / "images"
HDRI = pathlib.Path(bpy.utils.resource_path("LOCAL")) / "datafiles" / "studiolights" / "world"
MM = 0.001
LAYER = 0.0002  # 0.2 mm print layers

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 128
WANTED = [a for a in argv if not a.startswith("--") and not a.isdigit()]


# ---------------------------------------------------------------- materials
def _tree(name):
    mat = bpy.data.materials.new(name)
    try:
        mat.use_nodes = True
    except AttributeError:
        pass
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, nt, bsdf


def _normal_chain(nt, bsdf, bump_height=None, strength=0.2, distance=0.00003, bevel=0.0003):
    """Bevel (rounded-edge highlights) -> optional bump -> BSDF normal."""
    bev = nt.nodes.new("ShaderNodeBevel")
    bev.inputs["Radius"].default_value = bevel
    normal = bev.outputs["Normal"]
    if bump_height is not None:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = strength
        bump.inputs["Distance"].default_value = distance
        nt.links.new(bump_height, bump.inputs["Height"])
        nt.links.new(normal, bump.inputs["Normal"])
        normal = bump.outputs["Normal"]
    nt.links.new(normal, bsdf.inputs["Normal"])


def pla(name, rgb, rough=0.38):
    """PLA with real 0.2 mm layer lines along the part's own print Z."""
    mat, nt, bsdf = _tree(name)
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation, mul.inputs[1].default_value = "MULTIPLY", 2 * math.pi / LAYER
    sin = nt.nodes.new("ShaderNodeMath")
    sin.operation = "SINE"
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], sin.inputs[0])
    _normal_chain(nt, bsdf, sin.outputs["Value"], strength=0.35, distance=0.00002)
    return mat


def steel():
    mat, nt, bsdf = _tree("steel")
    bsdf.inputs["Base Color"].default_value = (0.78, 0.78, 0.80, 1)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.22
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2500
    _normal_chain(nt, bsdf, noise.outputs["Fac"], strength=0.05)
    return mat


def bark():
    """Coconut palm bark: grey-brown, vertical fibres, fine cracks."""
    mat, nt, bsdf = _tree("bark")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (9, 9, 0.6)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    fib = nt.nodes.new("ShaderNodeTexNoise")
    fib.inputs["Scale"].default_value = 120
    fib.inputs["Detail"].default_value = 10
    nt.links.new(mp.outputs["Vector"], fib.inputs["Vector"])
    cracks = nt.nodes.new("ShaderNodeTexVoronoi")
    cracks.feature = "DISTANCE_TO_EDGE"
    cracks.inputs["Scale"].default_value = 160
    nt.links.new(tc.outputs["Object"], cracks.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.10, 0.09, 0.08, 1)
    ramp.color_ramp.elements[1].color = (0.42, 0.40, 0.37, 1)
    nt.links.new(fib.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    mix = nt.nodes.new("ShaderNodeMath")
    mix.operation = "MULTIPLY"
    nt.links.new(fib.outputs["Fac"], mix.inputs[0])
    nt.links.new(cracks.outputs["Distance"], mix.inputs[1])
    _normal_chain(nt, bsdf, mix.outputs["Value"], strength=0.9, distance=0.0006, bevel=0.0)
    return mat


def coconut():
    """Young green coconut: glossy rind, colour mottling, faint fibre streaks."""
    mat, nt, bsdf = _tree("coconut")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 45
    noise.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.35, 0.75
    ramp.color_ramp.elements[0].color = (0.035, 0.075, 0.012, 1)
    ramp.color_ramp.elements[1].color = (0.30, 0.20, 0.05, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.5
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (40, 40, 2)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    streak = nt.nodes.new("ShaderNodeTexNoise")
    streak.inputs["Scale"].default_value = 25
    nt.links.new(mp.outputs["Vector"], streak.inputs["Vector"])
    _normal_chain(nt, bsdf, streak.outputs["Fac"], strength=0.35, distance=0.0004, bevel=0.0)
    return mat


def plain(name, rgb, rough):
    mat, nt, bsdf = _tree(name)
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    return mat


def glass(name, rgb, ior, rough):
    mat, nt, bsdf = _tree(name)
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["IOR"].default_value = ior
    for key in ("Transmission Weight", "Transmission"):
        if key in bsdf.inputs:
            bsdf.inputs[key].default_value = 1.0
            break
    return mat


def materials():
    return {
        "pla_orange": pla("pla_orange", (0.90, 0.30, 0.02)),
        "pla_charcoal": pla("pla_charcoal", (0.035, 0.037, 0.04)),
        "pla_black": pla("pla_black", (0.012, 0.012, 0.014), rough=0.32),
        "pla_wood": pla("pla_wood", (0.46, 0.30, 0.16), rough=0.6),
        "steel": steel(), "bark": bark(), "coconut": coconut(),
        "stalk": plain("stalk", (0.16, 0.11, 0.05), 0.8),
        "calyx": plain("calyx", (0.22, 0.15, 0.06), 0.6),
        "backdrop": plain("backdrop", (0.85, 0.85, 0.84), 0.9),
        "pvc": plain("pvc", (0.86, 0.87, 0.86), 0.22),
        "pet": glass("pet", (0.95, 0.98, 0.97), 1.45, 0.06),
        "water": glass("water", (0.88, 0.95, 1.0), 1.33, 0.02),
        "cap": plain("cap", (0.05, 0.28, 0.62), 0.35),
    }


# ---------------------------------------------------------------- scene
def import_stl(path, mat, matrix):
    bpy.ops.wm.stl_import(filepath=path, global_scale=MM)
    ob = bpy.context.selected_objects[0]
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)  # importer scales the object, not the mesh
    m = Matrix(matrix)
    m.translation = m.translation * MM
    ob.matrix_world = m
    ob.data.materials.append(mat)
    bpy.context.view_layer.objects.active = ob
    try:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32))
    except Exception:
        pass
    return ob


def backdrop(mat, floor_z=0.0):
    """Seamless studio sweep: floor curving up into a back wall."""
    me = bpy.data.meshes.new("cyc")
    bm = bmesh.new()
    prof = [(y, 0.0) for y in (-3.0, -1.0, 0.0, 0.3)]
    prof += [(0.3 + 0.5 * math.sin(a), 0.5 - 0.5 * math.cos(a)) for a in [i * math.pi / 24 for i in range(1, 13)]]
    prof += [(0.8, 3.0)]
    rows = []
    for x in (-3.0, 3.0):
        rows.append([bm.verts.new((x, y, z + floor_z)) for y, z in prof])
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    bm.to_mesh(me)
    ob = bpy.data.objects.new("cyc", me)
    bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)


def _cyl(a, b, r, mat):
    """Cylinder from point a to point b."""
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(b - a).length, location=(a + b) / 2, vertices=24)
    ob = bpy.context.object
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(b - a)
    bpy.ops.object.shade_smooth()
    ob.data.materials.append(mat)
    return ob


def coconut_bunch(anchor, mats):
    """1:6 bunch of young coconuts on a fibrous stalk looped through the J hook."""
    ax, ay, az = (v * MM for v in anchor)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0072, minor_radius=0.0021, location=(ax, ay, az - 0.0105),
                                     rotation=(math.pi / 2, 0, 0))
    bpy.ops.object.shade_smooth()
    bpy.context.object.data.materials.append(mats["stalk"])
    hub = Vector((ax, ay, az - 0.040))
    _cyl((ax, ay, az - 0.0185), hub, 0.0028, mats["stalk"])
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.25 + 0.15 * (k % 2)
        out = Vector((math.cos(a), math.sin(a), 0))
        axis = (out * (0.55 + 0.15 * (k % 3)) + Vector((0, 0, -1))).normalized()
        top = hub + out * 0.016 + Vector((0, 0, -0.009 - 0.006 * (k % 2)))
        _cyl(hub, top, 0.0014, mats["stalk"])
        centre = top + axis * 0.0185
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=centre)
        nut = bpy.context.object
        nut.scale = (0.0146 - 0.0006 * (k % 2), 0.0136, 0.0178)
        nut.rotation_mode = "QUATERNION"
        nut.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(axis) @ Quaternion((0, 0, 1), a)
        taper = nut.modifiers.new("taper", "SIMPLE_DEFORM")
        taper.deform_method, taper.deform_axis, taper.factor = "TAPER", "Z", 0.22
        bpy.ops.object.shade_smooth()
        nut.data.materials.append(mats["coconut"])
        bpy.ops.mesh.primitive_cone_add(radius1=0.0062, radius2=0.0022, depth=0.0045, vertices=32,
                                        location=top + axis * 0.0012)
        cap = bpy.context.object
        cap.rotation_mode = "QUATERNION"
        cap.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(axis)
        bpy.ops.object.shade_smooth()
        cap.data.materials.append(mats["calyx"])


def pvc_pipe(mats, z0=-0.45, z1=0.45):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=z1 - z0, location=(0, 0, (z0 + z1) / 2), vertices=128)
    bpy.ops.object.shade_smooth()
    bpy.context.object.data.materials.append(mats["pvc"])


def water_bottle(anchor, mats):
    """1 L PET bottle (80 mm, 1 kg with water) hanging by its cap loop from the J hook."""
    ax, ay, az = (v * MM for v in anchor)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0075, minor_radius=0.0018, location=(ax, ay, az - 0.0105),
                                     rotation=(math.pi / 2, 0, 0))
    bpy.ops.object.shade_smooth()
    bpy.context.object.data.materials.append(mats["cap"])
    top = az - 0.020
    parts = [("cap", 0.016, 0.018, top - 0.009), ("pet", 0.0135, 0.016, top - 0.026)]
    for mat, r, depth, zc in parts:
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=(ax, ay, zc), vertices=64)
        bpy.ops.object.shade_smooth()
        bpy.context.object.data.materials.append(mats[mat])
    bpy.ops.mesh.primitive_cone_add(radius1=0.040, radius2=0.0135, depth=0.040, location=(ax, ay, top - 0.054), vertices=96)
    bpy.ops.object.shade_smooth()
    bpy.context.object.data.materials.append(mats["pet"])
    bpy.ops.mesh.primitive_cylinder_add(radius=0.040, depth=0.200, location=(ax, ay, top - 0.174), vertices=96)
    bpy.ops.object.shade_smooth()
    bpy.context.object.data.materials.append(mats["pet"])
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0388, depth=0.170, location=(ax, ay, top - 0.188), vertices=96)
    bpy.ops.object.shade_smooth()
    bpy.context.object.data.materials.append(mats["water"])


def look_at(cam_ob, pos, target, up=(0, 0, 1)):
    pos, target, up = Vector(pos) * MM, Vector(target) * MM, Vector(up)
    f = (target - pos).normalized()
    r = f.cross(up).normalized()
    u = r.cross(f)
    rot = Matrix((r, u, -f)).transposed()
    cam_ob.matrix_world = Matrix.Translation(pos) @ rot.to_4x4()


def lights(target_m, studio):
    if not studio:
        bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), math.radians(-10), math.radians(-35)))
        bpy.context.object.data.energy = 3.5
        bpy.context.object.data.angle = math.radians(3)
        return
    for pos, size, power in (((0.40, -0.40, 0.50), 0.35, 7), ((-0.45, -0.25, 0.25), 0.5, 2.5), ((0.05, 0.45, 0.45), 0.25, 4)):
        bpy.ops.object.light_add(type="AREA", location=pos)
        light = bpy.context.object
        light.data.size, light.data.energy = size, power
        look = Vector(target_m) - Vector(pos)
        light.rotation_euler = look.to_track_quat("-Z", "Y").to_euler()


def world(kind, visible):
    w = bpy.data.worlds.new(kind)
    bpy.context.scene.world = w
    try:
        w.use_nodes = True
    except AttributeError:
        pass
    nt = w.node_tree
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(HDRI / f"{kind}.exr"))
    bg = nt.nodes.get("Background") or nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.0 if visible else 0.25
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    out = nt.nodes.get("World Output") or nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def setup_render(size):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    sc.cycles.device = "GPU"
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = -0.7
    for look in ("AgX - Medium High Contrast", "Medium High Contrast"):
        try:
            sc.view_settings.look = look
            break
        except TypeError:
            continue


def build(shot):
    """Fresh scene from a shot description; returns (objects, camera object)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = materials()
    obs = [import_stl(o["mesh"], mats[o["material"]], o["matrix"]) for o in shot["objects"]]
    if shot.get("coconuts_at"):
        coconut_bunch(shot["coconuts_at"], mats)
    if shot.get("pvc_pipe"):
        pvc_pipe(mats)
    if shot.get("bottle_at"):
        water_bottle(shot["bottle_at"], mats)
    if shot.get("backdrop"):
        backdrop(mats["backdrop"], shot.get("floor_z", 0) * MM)
    cam = shot["camera"]
    bpy.ops.object.camera_add()
    cam_ob = bpy.context.object
    bpy.context.scene.camera = cam_ob
    cam_ob.data.lens = cam.get("lens", 50)
    cam_ob.data.clip_start = 0.001
    look_at(cam_ob, cam["pos"], cam["target"], cam.get("up", (0, 0, 1)))
    if "fstop" in cam:
        cam_ob.data.dof.use_dof = True
        cam_ob.data.dof.focus_distance = (Vector(cam.get("focus", cam["target"])) - Vector(cam["pos"])).length * MM
        cam_ob.data.dof.aperture_fstop = cam["fstop"]
    lights([v * MM for v in cam["target"]], studio=shot.get("world") == "studio")
    world(shot["world"], visible=not shot.get("backdrop"))
    setup_render(shot["size"])
    return obs, cam_ob


def shoot(name, shot):
    build(shot)
    out_dir = HERE / shot["out_dir"] if shot.get("out_dir") else IMG
    out_dir.mkdir(exist_ok=True)
    bpy.context.scene.render.filepath = str(out_dir / f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, flush=True)


def animate(shot):
    """Per-frame poses from the storyboard, rendered with EEVEE (Cycles is too slow for 500 frames)."""
    obs, cam_ob = build(shot)
    sc = bpy.context.scene
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = engine
            break
        except TypeError:
            continue
    sc.eevee.taa_render_samples = 48
    for attr in ("use_raytracing", "use_shadows"):
        if hasattr(sc.eevee, attr):
            setattr(sc.eevee, attr, True)
    frames_dir = HERE / "video_frames"
    frames_dir.mkdir(exist_ok=True)
    start = int(argv[argv.index("--from") + 1]) if "--from" in argv else 0
    count = int(argv[argv.index("--count") + 1]) if "--count" in argv else len(shot["frames"])
    for i, f in enumerate(shot["frames"][start:start + count], start):
        for ob, mtx in zip(obs, f["matrices"]):
            m = Matrix(mtx)
            m.translation = m.translation * MM
            ob.matrix_world = m
        for k in shot["load_objects"]:
            obs[k].hide_render = not f["load_on"]
        look_at(cam_ob, f["cam"][0], f["cam"][1])
        sc.render.filepath = str(frames_dir / f"f{i:05d}.png")
        bpy.ops.render.render(write_still=True)
        if i % 30 == 0:
            print("FRAME", i, flush=True)
    print("RENDERED video", flush=True)


if __name__ == "__main__":
    shots = json.loads((HERE / "shots.json").read_text())
    for name, shot in shots.items():
        if name == "video":
            if "video" in WANTED:
                animate(shot)
        elif name.startswith("tl_"):
            if "timeline" in WANTED or name in WANTED:
                shoot(name, shot)
        elif not WANTED or name in WANTED:
            shoot(name, shot)
