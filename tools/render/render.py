# pechand-version: 0.64.0 (2026-12-09)
"""Render stills and a closing animation of PEC HAND from a scene exported by export_scene.sh.

Usage:
    blender -b -P tools/render/render.py -- <scene_dir> <out_dir> <name> [stills|anim|all|assembly|input|body|build [step ...]]

Writes <out_dir>/<name>-open.png, <name>-closed.png and, for anim, PNG frames in
<out_dir>/<name>-frames/ (turn them into a GIF with ffmpeg, see README). For a scene exported
with drive="servo", `assembly` writes <name>-step1a.png .. <name>-step6b.png and
<name>-closed-a.png / -b.png: the servo pod alone, from two sides, with the parts added in each
step held off their places and an arrow showing how each goes in.
`build` writes <name>-NN-<step>.png: the whole device step by step, the parts added in each step
held off their places with an arrow each (optionally only the steps named).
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
# Shoulder variant: its elbow and shoulder axes are the model's Z axis, so on the mannequin the
# scene is turned about the arm (model Z -> scene +Y, lateral; model Y -> scene -Z, forward). Its
# servo parts sit in the forearm housing and move with the palm.
SH = os.path.exists(os.path.join(scene_dir, "forearm_cover.stl"))
ROOT = Matrix.Rotation(math.radians(-90), 4, "X") if SH and mode == "body" else Matrix.Identity(4)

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
    "tpu_skin": material("tpu_skin", (226, 178, 150), 0.75),  # the palm cover: TPU in a skin tone
    "accent": material("accent", (238, 200, 62), 0.45),
    "steel": material("steel", (190, 192, 196), 0.3, 1.0),
    "floor": material("floor", (232, 234, 238), 0.9),
    "pod": material("pod", (104, 142, 166), 0.45),
    "servo": material("servo", (44, 84, 170), 0.5),
    "board": material("board", (30, 112, 72), 0.5),
    "pcb": material("pcb", (24, 70, 46), 0.45),           # the electronics board, darker than the controller module
    "battery": material("battery", (150, 154, 162), 0.3, 0.8),
    "tape": material("tape", (214, 160, 40), 0.4),
    "charger": material("charger", (36, 70, 150), 0.4),
    "arrow": material("arrow", (226, 64, 28), 0.5),
    "mannequin": material("mannequin", (168, 171, 180), 0.85),
    "wirep": material("wirep", (124, 58, 237), 0.5),      # positive wires: violet, because the tendons are red
}

def mat_for(part):
    if part in ("aid_button", "aid_cable", "aid_switch", "aid_wiren", "aid_wirel"): return MAT["rubber"]
    if part == "aid_wirep": return MAT["wirep"]
    if part == "aid_wires": return MAT["accent"]
    if part == "aid_pcb": return MAT["pcb"]
    if part == "aid_connectors": return MAT["rubber"]
    if part == "aid_sensor": return MAT["board"]
    if part == "aid_electrode": return MAT["floor"]
    if part.startswith("aid_"): return MAT.get({"pads": "tape", "leadp": "tendon", "leadn": "rubber"}.get(part[4:], part[4:]), MAT["steel"])
    if part in ("servo_cover", "forearm_cover", "upper_cover"): return MAT["pod"]
    if part.startswith("servo_drum") or part == "button_cap": return MAT["accent"]
    if "pin" in part: return MAT["steel"]
    if part.endswith("_pad"): return MAT["rubber"]
    if part in ("gauntlet", "forearm", "servo_tray"): return MAT["shell"]
    if part == "shoulder_cap": return MAT["cap"]
    if part in ("palm_cover", "palm_plate"): return MAT["tpu_skin"]
    if part == "act_cover": return MAT["dark"]
    if part in ("act_sliders", "tendon_carriage"): return MAT["accent"]
    return MAT["body"]

def frame_of(part):
    """Which frame the part moves with: ('palm'|'gauntlet'|'prox'|'dist', digit index)."""
    if part in ("thumb_swivel", "pins_thumb"): return ("swivel", 0)
    if part == "thumb_shoe": return ("shoe", 0)   # 2.0 opposition rail
    for i, d in enumerate(DIGITS):
        if part in (d + "_prox", d + "_pinviz"): return ("prox", i)
        if part in (d + "_dist", d + "_pad"): return ("dist", i)
    if part == "aid_magnet": return ("palm", 0)
    if part in ("gauntlet", "act_sliders", "act_cover", "shoulder_cap", "pins_shoulder", "button_cap") or (part.startswith(("servo_", "aid_")) and not SH): return ("gauntlet", 0)
    # shoulder variant: the upper arm's lid and the board, cell, button and switch in it move with the upper arm
    if SH and (part == "upper_cover" or (part.startswith("aid_") and part not in ("aid_servo", "aid_shaft", "aid_sleeve"))): return ("gauntlet", 0)
    if part == "tendon_carriage": return ("carriage", 0)
    return ("palm", 0)

def world(part, f):
    """The shell that carries the tensioner is held still; everything else moves against it."""
    kind, i = frame_of(part)
    G = Matrix(f["gauntlet"])
    M = {"palm": Matrix.Identity(4), "gauntlet": G}.get(kind) or Matrix(f["carriage"] if kind == "carriage" else f[kind][i])
    return Matrix.Scale(SCALE, 4) @ ROOT @ G.inverted() @ M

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
    T = Matrix.Scale(SCALE, 4) @ ROOT @ Matrix(f["gauntlet"]).inverted()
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
floor = bpy.context.object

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

if mode == "body":
    # The shoulder variant on a schematic mannequin, for scale and placement only. The mannequin is
    # a set of ellipsoids sized from the device itself (stature = shoulder-to-fingertip length / 0.44,
    # a common anthropometric ratio); it is not a body model and says nothing about fit.
    # Scene axes with the arm hanging: -X up, +Y lateral (right arm), -Z forward.
    set_pose(frames[0])
    bpy.context.view_layer.update()
    floor.hide_render = True
    world_.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.91, 0.93, 1)
    world_.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    cap = [objs["shoulder_cap"].matrix_world @ Vector(c) for c in objs["shoulder_cap"].bound_box]
    allp = [o.matrix_world @ Vector(c) for o in objs.values() for c in o.bound_box]
    top = min(p.x for p in cap) / SCALE                      # top of the cap, mm
    H = (max(p.x for p in allp) / SCALE - top) / 0.44        # stature that goes with this arm length
    k = H / 1420                                             # the ellipsoids below are written for 1420 mm
    side = frames[0].get("trunk", -36) if SH else -36        # side of the trunk, as assumed by the cap
    y0 = side - 125 * k                                      # midline
    def ell(c, r):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=Vector(c) * SCALE)
        o = bpy.context.object
        o.scale = Vector(r) * SCALE
        bpy.ops.object.shade_smooth()
        o.data.materials.append(MAT["mannequin"])
        return o
    x0 = top + 8                                             # skin under the top band of the cap
    body = [
        ell((x0 + 42 * k, y0, 0), (42 * k, 125 * k, 78 * k)),               # shoulder girdle
        ell((x0 + 150 * k, y0, 0), (175 * k, 118 * k, 92 * k)),             # chest
        ell((x0 + 330 * k, y0, 0), (190 * k, 105 * k, 84 * k)),             # abdomen
        ell((x0 + 500 * k, y0, 0), (95 * k, 122 * k, 94 * k)),              # pelvis
        ell((x0 - 28 * k, y0, 0), (55 * k, 38 * k, 40 * k)),                # neck
        ell((x0 - 135 * k, y0, -8 * k), (94 * k, 72 * k, 86 * k)),          # head
        ell((x0 + 175 * k, y0 - 152 * k, 0), (165 * k, 36 * k, 40 * k)),    # left upper arm
        ell((x0 + 440 * k, y0 - 158 * k, -10 * k), (150 * k, 29 * k, 31 * k)),   # left forearm
        ell((x0 + 615 * k, y0 - 158 * k, -14 * k), (62 * k, 20 * k, 36 * k)),    # left hand
        ell((x0 + 700 * k, y0 + 62 * k, 0), (235 * k, 62 * k, 68 * k)),     # thighs
        ell((x0 + 700 * k, y0 - 62 * k, 0), (235 * k, 62 * k, 68 * k)),
    ]
    area((-0.4, 0.5, -1.5), 22 * diag * diag, 1.4 * diag)   # front light
    lo_x, hi_x = (x0 - 240 * k) * SCALE, (x0 + 800 * k) * SCALE
    target = Vector(((lo_x + hi_x) / 2, (y0 + 20) * SCALE, 0))
    for tag, view, dist in (("front", Vector((-0.12, 0.45, -1.0)), 2.5), ("side", Vector((-0.1, 1.0, -0.55)), 2.5),
                            ("detail", Vector((-0.25, 0.75, -1.0)), 1.25)):
        t = Vector((top * SCALE + 1.6, -0.2, 0)) if tag == "detail" else target
        f = -view.normalized()
        up = Vector((-1, 0, 0))
        right = f.cross(up).normalized()
        up = right.cross(f)
        cam.matrix_world = Matrix.Translation(t - f * dist * (hi_x - lo_x)) @ Matrix((right, up, -f)).transposed().to_4x4()
        render(os.path.join(out_dir, "%s-%s.png" % (name, tag)), (1100, 1400), 128)

if mode == "build":
    # The whole device, step by step. Each step shows what is already assembled, with the parts
    # it adds held off their places along the direction they go in and an arrow for each.
    import numpy as np
    only = sys.argv[sys.argv.index("build") + 1:]
    f0 = frames[0]
    set_pose(f0)
    bpy.context.view_layer.update()
    floor.hide_render = True
    world_.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.91, 0.93, 1)
    world_.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    tend = [o for o in bpy.data.objects if o.name.startswith("tendon_")]
    for o in list(objs.values()) + tend: o.hide_render = True
    mm = SCALE

    def split(name):
        """The connected pieces of a part as separate objects."""
        if name not in objs: return []
        bpy.ops.object.select_all(action="DESELECT")
        objs[name].select_set(True); bpy.context.view_layer.objects.active = objs[name]
        bpy.ops.mesh.separate(type="LOOSE")
        return list(bpy.context.selected_objects)

    def corners(o, M=None): return [(M or home[o]) @ Vector(c) for c in o.bound_box]
    def centre_of(o): return sum(corners(o), Vector()) / 8
    def axis_of(o, n=0): return (home[o].to_3x3() @ Vector([k == n for k in range(3)])).normalized()
    def long_axis(o):
        v = np.array([home[o] @ p.co for p in o.data.vertices])
        return Vector(np.linalg.eigh(np.cov(v.T))[1][:, 2]).normalized()
    def outward(o, ref):
        a = long_axis(o)
        return a if a.dot(centre_of(o) - ref) > 0 else -a

    def arrow(a, b, k=1.6):
        d = b - a
        rot = d.to_track_quat("Z", "Y").to_euler()
        head = min(0.07 * k, 0.45 * d.length)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.011 * k, depth=d.length - head, location=a + d * (0.5 - 0.5 * head / d.length), rotation=rot)
        sh = bpy.context.object
        bpy.ops.mesh.primitive_cone_add(radius1=0.03 * k, depth=head, location=b - d.normalized() * head / 2, rotation=rot)
        hd = bpy.context.object
        for o in (sh, hd): o.data.materials.append(MAT["arrow"])
        return [(sh, a), (hd, b)]

    def fit(view, pts, margin=1.14):
        f = -view.normalized()
        right = f.cross(Vector((0, 0, 1))).normalized()
        up = right.cross(f)
        xs, ys, zs = ([p.dot(a) for p in pts] for a in (right, up, f))
        w, h, dz = (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2, (max(zs) - min(zs)) / 2
        th = 18 / cam.data.lens
        dist = max(w / th, h / (th * 900 / 1400)) * margin
        target = right * (max(xs) + min(xs)) / 2 + up * (max(ys) + min(ys)) / 2 + f * (max(zs) + min(zs)) / 2
        cam.location = target - f * (dist + dz)
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()

    P = {n: [objs[n]] for n in objs}
    for n in ("pins_knuckle", "pins_wrist", "pins_elbow", "pins_shoulder", "act_sliders"): P[n] = split(n)
    home = {o: o.matrix_world.copy() for l in P.values() for o in l}
    part = lambda *names: [o for n in names for o in P.get(n, [])]
    palm = objs["palm"]
    PX, PY, PZ = axis_of(palm, 0), axis_of(palm, 1), axis_of(palm, 2)
    pc = centre_of(palm)
    WX, WZ = Vector((1, 0, 0)), Vector((0, 0, 1))
    variant = "forearm" in objs
    wristp = [o for o in part("pins_wrist")]
    finger = lambda d: part(d + "_prox", d + "_dist", d + "_pinviz")
    side = lambda o: PY if (centre_of(o) - pc).dot(PY) > 0 else -PY
    # shoulder variant: the forearm shell comes down onto its tray from the lateral side, the elbow pin
    # goes in from the lateral face, and a shoulder pin from outside each lug
    gc = centre_of(objs["gauntlet"])
    zside = lambda o: PZ if (centre_of(o) - gc).dot(PZ) > 0 else -PZ
    TRAY = [("aid_servo", "aid_shaft"), ("servo_drum0", "servo_drum1")]
    # the upper arm's lid with the board, the cell, the button and the main switch, from the medial side
    UPPER = ["upper_cover", "aid_pcb", "aid_board", "aid_metal", "aid_pads", "aid_charger", "aid_connectors",
             "aid_battery", "aid_tape", "aid_leadp", "aid_leadn", "aid_button", "aid_switch"]

    # the lid slides in its own plane (the tensioner deck is tilted against the shell axis)
    lid_dir = -WX
    if "act_cover" in objs:
        v = np.array([home[objs["act_cover"]] @ p.co for p in objs["act_cover"].data.vertices])
        nrm = Vector(np.linalg.eigh(np.cov(v.T))[1][:, 0]).normalized()
        lid_dir = (-WX - nrm * (-WX).dot(nrm)).normalized()
    # step: (name, view, [(objects, direction, offset in mm, arrows: "each" | "one" | None)], show tendons)
    STEPS = [
        ("finger", Vector((0.5, 0.75, 0.6)), [(part("index_prox"), PX, 0, None),  # offset 0 = stays, None = its own length plus a gap
            (part("index_dist"), axis_of(objs["index_dist"], 0), 22, "one"), (part("index_pinviz"), PY, None, "each")], False),
        ("digits", Vector((0.7, 0.6, 0.7)), [(part("palm"), PX, 0, None)]
            + [(finger(d), PX, 32, "one") for d in DIGITS[:4]] + ([(finger("thumb") + part("pins_thumb"), side(objs["thumb_swivel"]), 58, None), (part("thumb_swivel"), side(objs["thumb_swivel"]), 58, "each")] if "thumb_swivel" in objs   # thumb pinned to its swivel; the fork slides onto the palm's tongue
               else [(finger("thumb") + part("thumb_shoe"), side(objs["thumb_shoe"]), 40, "one")] if "thumb_shoe" in objs   # 2.0: the thumb on its shoe, set onto the rail from outside
               else [(finger("thumb"), axis_of(objs["thumb_prox"], 0), 32, "one")])
            + [([o], outward(o, pc), None, "each") for o in part("pins_knuckle")], False),
        ("tray", Vector((-0.4, 0.6, 0.9)), [(part("forearm_cover"), PX, 0, None)] + [(part(*g), PZ, 40, "one") for g in TRAY] if SH else [], False),
        ("forearm", Vector((-0.3, 0.9, 0.6)), [(part("forearm"), PZ if SH else -PX, 60 if SH else 45, "one")] + [([o], side(o), None, "each") for o in (wristp if variant else [])], False),
        ("shell", Vector((-0.3, 0.9, 0.6)), [(part("gauntlet"), -WX, 45, "one")]
            + [([o], PZ if SH else side(o), None, "each") for o in (part("pins_elbow") if variant else wristp)], False),
        ("upper", Vector((-0.45, 0.7, -0.6)), [(part(*UPPER), -WZ, 70, "one"), (part("aid_sleeve"), WX, 0, None)] if SH else [], False),
        ("tendons", Vector((0.25, 0.5, 1.0)), [], True),
        ("cover", Vector((0.4, 0.7, -0.75)), [(part("palm_plate", "palm_cover"), -PZ, 30, "one")], True),
        ("sliders", Vector((-0.6, 0.6, 0.8)), [([o], WZ, 22, "each") for o in part("act_sliders")], True),
        ("lid", Vector((-0.6, 0.6, 0.8)), [(part("act_cover"), lid_dir, 40, "one")], True),
        ("carriage", Vector((-0.5, 0.7, 0.8)), [(part("tendon_carriage"), PZ, 30, "one")], True),
        ("cap", Vector((-0.5, 0.8, 0.6)), [(part("shoulder_cap"), -WX, 60, "one")] + [([o], zside(o), None, "each") for o in part("pins_shoulder")], True),
        ("pads", Vector((0.4, 0.7, -0.75)), [(part(d + "_pad"), -axis_of(objs[d + "_dist"], 2), 14, "one") for d in DIGITS], True),
        ("done", Vector((0.75, 0.85, 0.62)), [], True),
    ]
    n = 0
    for sname, view, entries, show_t in STEPS:
        entries = [e for e in entries if e[0]]
        if sname not in ("tendons", "done") and not any(e[3] for e in entries): continue
        n += 1
        temp, moved = [], []
        vis = [p for e in entries for o in e[0] for p in corners(o)] + [p for o in home if not o.hide_render for p in corners(o)]
        ak = min(1.6, max(0.5, max((p - vis[0]).length for p in vis) / 1.6)) if vis else 1
        for obs, d, off, arrows in entries:
            for k, o in enumerate(obs):
                o.hide_render = False
                if not (only and sname not in only):
                    bb = corners(o)
                    c = sum(bb, Vector()) / 8
                    h = max(abs((p - c).dot(d)) for p in bb)
                    s = 2 * h + 0.25 * ak if off is None else off * mm
                    o.matrix_world = Matrix.Translation(d * s) @ home[o]
                    moved.append(o)
                    if arrows == "each" and s > 2 * h + 0.1:
                        temp += arrow(c + d * (s - h - 0.04), c + d * (h + 0.04), ak)
                    elif arrows and (arrows == "each" or k == 0):      # beside the part, clear of it
                        up = WZ if abs(d.dot(WZ)) < 0.7 else PY
                        e = max(abs((p - c).dot(up)) for p in bb) + 0.12
                        temp += arrow(c + d * s + up * e, c + d * max(0.15 * s, s - 0.6) + up * e, ak)
        for o in tend: o.hide_render = not show_t
        if not (only and sname not in only):
            pts = [a for _, a in temp]
            for o in home:
                if not o.hide_render: pts += corners(o, o.matrix_world if o in moved else None)
            bpy.context.view_layer.update()
            fit(view, pts)
            render(os.path.join(out_dir, "%s-%02d-%s.png" % (name, n, sname)), (1400, 900), 96)
        for o, _ in temp: bpy.data.objects.remove(o, do_unlink=True)
        for o in moved: o.matrix_world = home[o]

if mode == "input":
    # One view of the gauntlet with the closed pod and the input device of this variant, with an
    # arrow at the device: the button in the cover, the wrist sensor, or the muscle sensor.
    set_pose(frames[0])
    bpy.context.view_layer.update()
    target = objs.get("aid_sensor") or objs["aid_button"]
    tb = [target.matrix_world @ Vector(c) for c in target.bound_box]
    tc = sum(tb, Vector()) / 8
    top = max(p.z for p in tb)
    a = bpy.context.object
    d = Vector((0, 0, -0.45))
    start = Vector((tc.x, tc.y, top + 0.5))
    rot = d.to_track_quat("Z", "Y").to_euler()
    bpy.ops.mesh.primitive_cylinder_add(radius=0.013, depth=0.36, location=start + d * 0.4, rotation=rot)
    bpy.context.object.data.materials.append(MAT["arrow"])
    bpy.ops.mesh.primitive_cone_add(radius1=0.035, depth=0.09, location=start + d * 0.9, rotation=rot)
    bpy.context.object.data.materials.append(MAT["arrow"])
    gb = [objs[n].matrix_world @ Vector(c) for n in ("gauntlet", "palm") for c in objs[n].bound_box] + tb
    gc = sum(gb, Vector()) / len(gb)
    gd = max((p - gc).length for p in gb) * 2
    view = Vector((0.35, -1.0, 0.7)) if "aid_sensor" in objs else Vector((0.45, -0.7, 1.0))
    zoom = 4.6
    if "aid_magnet" in objs:                                    # wrist sensor: a close view of the wrist, from its side
        gc, view, zoom = tc, Vector((0.25, -1.0, 0.45)), 1.9
    cam.location = gc + view.normalized() * zoom * gd
    cam.rotation_euler = (gc - cam.location).to_track_quat("-Z", "Y").to_euler()
    render(os.path.join(out_dir, name + ".png"), (1400, 900), 96)

if mode == "assembly":
    # The servo pod alone, step by step and from two sides. The parts added in a step are held
    # off their places along the direction they go in, with an arrow from each to its place.
    f0 = frames[0]
    set_pose(f0)
    P = Matrix.Scale(SCALE, 4) @ Matrix(f0["pod"])              # pod frame to scene (the shell is held still)
    X, Y, Z = (P.to_3x3() @ Vector(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    X, Y, Z = X.normalized(), Y.normalized(), Z.normalized()
    for n, o in objs.items(): o.hide_render = True
    for o in bpy.data.objects:
        if o.name.startswith("tendon_"): o.hide_render = True
    floor.hide_render = True
    world_.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.91, 0.93, 1)   # no floor: a light, even backdrop
    world_.node_tree.nodes["Background"].inputs[1].default_value = 1.0

    # short ends of the tendons: from each drum out through the cover slot
    T = Matrix.Scale(SCALE, 4) @ Matrix(f0["gauntlet"]).inverted()
    stubs = []
    for i, pts in enumerate(f0["tendons"]):
        a, b = T @ Vector(pts[-1]), T @ Vector(pts[-2])
        cu = bpy.data.curves.new("stub_%d" % i, "CURVE")
        cu.dimensions, cu.bevel_depth, cu.use_fill_caps = "3D", 0.75 * f0["tendon_d"] * SCALE, True
        sp = cu.splines.new("POLY"); sp.points.add(2)
        for q, p in zip(sp.points, (a, b, b + (b - a).normalized() * 0.25)): q.co = (*p, 1)
        cu.materials.append(MAT["tendon"])
        o = bpy.data.objects.new("stub_%d" % i, cu); scene.collection.objects.link(o); stubs.append(o)
        o.hide_render = True

    def pieces(name):
        """The connected pieces of a part, as separate objects (one arrow each)."""
        o = objs[name]
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.mesh.separate(type="LOOSE")
        return list(bpy.context.selected_objects)

    def arrow(a, b):
        d = b - a
        rot = d.to_track_quat("Z", "Y").to_euler()
        head = min(0.07, 0.4 * d.length)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.011, depth=d.length - head, location=a + d * (0.5 - 0.5 * head / d.length), rotation=rot)
        sh = bpy.context.object
        bpy.ops.mesh.primitive_cone_add(radius1=0.03, depth=head, location=b - d.normalized() * head / 2, rotation=rot)
        hd = bpy.context.object
        for o in (sh, hd): o.data.materials.append(MAT["arrow"])
        return [sh, hd]

    # step: [(part, direction it comes from, draw arrows)], follower parts move with the previous entry
    D = [n for n in ("servo_drum0", "servo_drum1") if n in objs]
    SS = [n for n in ("aid_sscrew0", "aid_sscrew1") if n in objs]
    STEPS = [
        [("aid_nut", Z, True), ("aid_podscrew", -Z, True)],
        [("aid_servo", Z, True), ("aid_shaft", Z, False)],
        [(n, Y if n.endswith("0") else -Y, True) for n in SS],
        [(n, Y if n.endswith("0") else -Y, True) for n in D],
        [("aid_pcb", Z, True), ("aid_board", Z, False), ("aid_metal", Z, False), ("aid_pads", Z, False), ("aid_charger", Z, False), ("aid_connectors", Z, False),
         ("aid_battery", Z, True), ("aid_tape", Z, False), ("aid_leadp", Z, False), ("aid_leadn", Z, False)],
        [("servo_cover", Z, True), ("button_cap", Z, False), ("aid_button", Z, False), ("aid_switch", Z, False), ("aid_coverscrew", Z, True)],
    ]
    GAP = 0.2
    bpy.context.view_layer.update()
    tray = [objs["servo_tray"].matrix_world @ Vector(c) for c in objs["servo_tray"].bound_box]
    pc = sum(tray, Vector()) / 8
    pd = max((p - pc).length for p in tray) * 2
    VIEWS = {"a": Vector((0.45, -0.7, 1.0)), "b": Vector((-0.55, 0.75, 0.6))}

    def shoot(tag, views=VIEWS, dist=4.3, look=Vector((0, 0, 0.12))):
        for k, v in views.items():
            cam.location = pc + look + v.normalized() * dist * pd
            cam.rotation_euler = (pc + look - cam.location).to_track_quat("-Z", "Y").to_euler()
            render(os.path.join(out_dir, "%s-%s%s.png" % (name, tag, k)), (1400, 900), 96)

    objs["servo_tray"].hide_render = False
    wiring_only = "wiring-only" in sys.argv
    only_closed = "closed-only" in sys.argv or wiring_only
    for step, entries in enumerate([] if only_closed else STEPS, 1):
        temp, moved, last = [], [], 0.0
        for part, d, arrows in entries:
            for o in pieces(part):
                o.hide_render = False
                bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
                c = sum(bb, Vector()) / 8
                h = max(abs((p - c).dot(d)) for p in bb)
                off = 2 * h + GAP + {"servo_cover": 0.35, "aid_coverscrew": 1.0}.get(part, 0) if arrows else last
                last = off
                home = o.matrix_world.copy()
                o.matrix_world = Matrix.Translation(d * off) @ home
                moved.append((o, home))
                if arrows: temp += arrow(c + d * (off - h - 0.03), c + d * (h + 0.03))
        if step == 4:
            for o in stubs: o.hide_render = False
        if "only-step" in sys.argv and step != int(sys.argv[sys.argv.index("only-step") + 1]): pass
        elif step == 6: shoot("step6", {"a": Vector((0.55, -0.9, 0.3)), "b": Vector((-0.6, 0.85, 0.3))}, dist=5.6, look=Vector((0, 0, 0.5)))
        else: shoot("step%d" % step, {"a": VIEWS["a"], "b": Vector((0.5, -0.7, -0.6))} if step == 1 else VIEWS)
        for o in temp: bpy.data.objects.remove(o, do_unlink=True)
        for o, home in moved: o.matrix_world = home
    if only_closed:
        for n, o in objs.items():
            if n.startswith(("servo_", "aid_", "button_")) and n not in ("aid_sensor", "aid_magnet", "aid_electrode"): o.hide_render = False
        for o in stubs: o.hide_render = False
    WIRES = [objs[n] for n in ("aid_wirep", "aid_wiren", "aid_wires", "aid_wirel")]
    if "only-step" not in sys.argv:
        if not wiring_only: shoot("closed-", dist=3.6)
    if "only-step" not in sys.argv and ("closed-only" not in sys.argv):
        # where the wires run: the open pod with the button and the switch left in place
        for n in ("servo_cover", "aid_coverscrew"):
            for o in bpy.data.objects:
                if o.name.startswith(n): o.hide_render = True
        for o in WIRES: o.hide_render = False
        shoot("wiring-", {"a": Vector((0.02, -0.3, 1.0)), "b": VIEWS["a"]}, dist=3.6)
