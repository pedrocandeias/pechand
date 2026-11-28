"""Render stills and a closing animation of PEC HAND from a scene exported by export_scene.sh.

Usage:
    blender -b -P tools/render/render.py -- <scene_dir> <out_dir> <name> [stills|anim|all|assembly]

Writes <out_dir>/<name>-open.png, <name>-closed.png and, for anim, PNG frames in
<out_dir>/<name>-frames/ (turn them into a GIF with ffmpeg, see README). For a scene exported
with drive="servo", `assembly` writes <name>-step0.png .. <name>-step4.png and
<name>-exploded.png: close views of the servo pod as it is assembled.
Colours, lighting and the drawn tendon thickness are presentation choices only; they say nothing
about materials.
"""
import bpy, json, math, os, sys
from mathutils import Matrix, Vector

scene_dir, out_dir, name = sys.argv[sys.argv.index("--") + 1:][:3]
mode = (sys.argv[sys.argv.index("--") + 1:] + ["all"])[3]
SCALE = 0.01  # model millimetres to scene units
DIGITS = ["index", "middle", "ring", "little", "thumb"]
frames = json.load(open(os.path.join(scene_dir, "frames.json")))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def material(key, rgb, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[pow(c / 255, 2.2) for c in rgb], 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m

MAT = {
    "body": material("body", (214, 158, 108), 0.45),   # not white: the backdrop is light
    "tendon": material("tendon", (196, 30, 34), 0.6),
    "shell": material("shell", (52, 92, 116), 0.45),
    "cap": material("cap", (38, 62, 84), 0.45),
    "dark": material("dark", (58, 60, 64), 0.6),
    "rubber": material("rubber", (34, 35, 38), 0.85),
    "accent": material("accent", (238, 200, 62), 0.45),
    "steel": material("steel", (190, 192, 196), 0.3, 1.0),
    "floor": material("floor", (232, 234, 238), 0.9),
    "pod": material("pod", (104, 142, 166), 0.45),
    "servo": material("servo", (44, 84, 170), 0.5),
    "board": material("board", (30, 112, 72), 0.5),
    "battery": material("battery", (126, 130, 140), 0.35, 0.6),
}

def mat_for(part):
    if part.startswith("aid_"): return MAT.get(part[4:], MAT["steel"])
    if part == "servo_cover": return MAT["pod"]
    if part == "servo_drums": return MAT["accent"]
    if "pin" in part: return MAT["steel"]
    if part.endswith("_pad"): return MAT["rubber"]
    if part in ("gauntlet", "forearm", "servo_tray"): return MAT["shell"]
    if part == "shoulder_cap": return MAT["cap"]
    if part in ("palm_cover", "act_cover"): return MAT["dark"]
    if part in ("act_sliders", "tendon_carriage"): return MAT["accent"]
    return MAT["body"]

def frame_of(part):
    """Which frame the part moves with: ('palm'|'gauntlet'|'prox'|'dist', digit index)."""
    for i, d in enumerate(DIGITS):
        if part in (d + "_prox", d + "_pinviz"): return ("prox", i)
        if part in (d + "_dist", d + "_pad"): return ("dist", i)
    if part in ("gauntlet", "act_sliders", "act_cover", "shoulder_cap") or part.startswith(("servo_", "aid_")): return ("gauntlet", 0)
    if part == "tendon_carriage": return ("carriage", 0)
    return ("palm", 0)

def world(part, f):
    """The shell that carries the tensioner is held still; everything else moves against it."""
    kind, i = frame_of(part)
    G = Matrix(f["gauntlet"])
    M = {"palm": Matrix.Identity(4), "gauntlet": G, "carriage": Matrix(f["carriage"])}.get(kind) or Matrix(f[kind][i])
    return Matrix.Scale(SCALE, 4) @ G.inverted() @ M

objs = {}
for fn in sorted(os.listdir(scene_dir)):
    if not fn.endswith(".stl"): continue
    part = fn[:-4]
    bpy.ops.wm.stl_import(filepath=os.path.join(scene_dir, fn))
    o = bpy.context.selected_objects[0]
    o.name = part
    o.data.materials.append(mat_for(part))
    o.rotation_mode = "QUATERNION"
    try:
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
    except Exception:
        pass
    objs[part] = o

# Tendons: one poly curve per digit, redrawn at every pose. They are drawn 1.5 times thicker than
# tendon_d so that they stay visible at these image sizes.
tendons = []
for i, pts in enumerate(frames[0]["tendons"]):
    cu = bpy.data.curves.new("tendon_%d" % i, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.75 * frames[0]["tendon_d"] * SCALE
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    cu.splines.new("POLY").points.add(len(pts) - 1)
    cu.materials.append(MAT["tendon"])
    o = bpy.data.objects.new("tendon_%d" % i, cu)
    scene.collection.objects.link(o)
    tendons.append(cu)

def set_pose(f, key=None):
    T = Matrix.Scale(SCALE, 4) @ Matrix(f["gauntlet"]).inverted()
    for cu, pts in zip(tendons, f["tendons"]):
        for q, p in zip(cu.splines[0].points, pts): q.co = (*(T @ Vector(p)), 1)
    for part, o in objs.items():
        o.matrix_world = world(part, f)
        if key is not None:
            for p in ("location", "rotation_quaternion", "scale"): o.keyframe_insert(p, frame=key)

# framing: bounds over the open and closed poses
pts = []
for f in (frames[0], frames[-1]):
    set_pose(f)
    bpy.context.view_layer.update()
    for o in objs.values(): pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
lo = Vector([min(p[k] for p in pts) for k in range(3)])
hi = Vector([max(p[k] for p in pts) for k in range(3)])
centre, diag = (lo + hi) / 2, (hi - lo).length

bpy.ops.mesh.primitive_plane_add(size=200, location=(centre.x, centre.y, lo.z - 0.002))
bpy.context.object.data.materials.append(MAT["floor"])

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
cam.data.lens = 85
cam.location = centre + Vector((0.75, 0.85, 0.62)).normalized() * 2.45 * diag
cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.clip_end = 1000
scene.camera = cam

def area(loc, energy, size):
    l = bpy.data.objects.new("light", bpy.data.lights.new("light", "AREA"))
    scene.collection.objects.link(l)
    l.data.energy, l.data.size = energy, size
    l.location = centre + Vector(loc) * diag
    l.rotation_euler = (centre - l.location).to_track_quat("-Z", "Y").to_euler()

area((0.3, 1.2, 1.4), 55 * diag * diag, 1.2 * diag)    # key
area((1.2, -0.8, 0.7), 16 * diag * diag, 1.5 * diag)   # fill
area((-1.3, 0.2, 1.0), 30 * diag * diag, 0.8 * diag)   # rim

world_ = bpy.data.worlds.new("world")
world_.use_nodes = True
world_.node_tree.nodes["Background"].inputs[0].default_value = (0.82, 0.84, 0.87, 1)
world_.node_tree.nodes["Background"].inputs[1].default_value = 0.35
scene.world = world_

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.use_denoising = True
scene.view_settings.view_transform = "AgX"
scene.render.image_settings.file_format = "PNG"

def render(path, res, samples):
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.cycles.samples = samples
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

if mode in ("stills", "all"):
    set_pose(frames[0]); render(os.path.join(out_dir, name + "-open.png"), (1600, 1000), 128)
    set_pose(frames[-1]); render(os.path.join(out_dir, name + "-closed.png"), (1600, 1000), 128)

if mode in ("anim", "all"):
    # close (30 frames), hold (6), open (30), hold (6), with eased motion
    n = len(frames) - 1
    seq = [0.5 - 0.5 * math.cos(math.pi * k / 30) for k in range(30)] + [1] * 6 \
        + [0.5 + 0.5 * math.cos(math.pi * k / 30) for k in range(30)] + [0] * 6
    for k, c in enumerate(seq):
        set_pose(frames[round(c * n)])
        render(os.path.join(out_dir, name + "-frames", "%03d.png" % k), (800, 500), 32)

if mode == "assembly":
    # Close views of the servo pod, one per assembly step, then an exploded view. The shell that
    # carries the pod is held still, so the pod's parts are lifted along the scene's Z axis.
    STEPS = [[], ["aid_servo", "aid_metal"], ["servo_drums"], ["aid_board", "aid_battery"], ["servo_cover"]]
    LIFT = {"servo_cover": 1.0, "servo_drums": 0.55, "aid_servo": 0.3, "aid_metal": 0.3, "aid_board": 0.3, "aid_battery": 0.3}
    set_pose(frames[0])
    bpy.context.view_layer.update()
    pod = [objs["servo_tray"].matrix_world @ Vector(c) for c in objs["servo_tray"].bound_box]
    pc = sum(pod, Vector()) / 8
    pd = max((p - pc).length for p in pod) * 2
    cam.location = pc + Vector((0.5, -0.85, 0.75)).normalized() * 6.2 * pd
    cam.rotation_euler = (pc + Vector((0, 0, 0.1 * pd)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    tendon_objs = [o for o in bpy.data.objects if o.name.startswith("tendon_")]
    def show(step):
        for k, names in enumerate(STEPS):
            for n in names: objs[n].hide_render = k > step
        for o in tendon_objs: o.hide_render = step < 2
    for step in ([] if "exploded-only" in sys.argv else range(5)):
        show(step)
        render(os.path.join(out_dir, "%s-step%d.png" % (name, step)), (1600, 1000), 128)
    show(4)
    for o in tendon_objs: o.hide_render = True
    for n, dz in LIFT.items(): objs[n].matrix_world = Matrix.Translation((0, 0, dz)) @ objs[n].matrix_world
    cam.location = pc + Vector((0, 0, 0.45)) + Vector((0.5, -0.85, 0.75)).normalized() * 9.5 * pd
    render(os.path.join(out_dir, name + "-exploded.png"), (1600, 1000), 128)
