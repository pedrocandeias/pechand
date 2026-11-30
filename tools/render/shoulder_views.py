# pechand-version: 0.51.0 (2026-11-30)
"""Detail views of the shoulder variant for its own page, from a scene made by shoulder_views.sh.

Usage:
    blender -b -P tools/render/shoulder_views.py -- <scene_dir> <out_dir> <name> <view> [...]

<view> is one of
    housing   <name>-housing-open-a/-b.png and <name>-housing-closed-a/-b.png: the forearm housing
              without and with its shell (tray, servos, drums, board, cell, button, switch, tendons)
    elbow     <name>-elbow-000/-030/-060/-090.png: the elbow fork, pin and lock screw at each lock angle
    arm       <name>-arm-elbow-000 ... -090.png: the whole arm from the side at each lock angle
    shoulder  <name>-hinge.png and <name>-hinge-flex-00/-50.png
    exploded  <name>-exploded.png, numbered, and <name>-exploded-legend.txt
    all       everything above

It reuses the scene set-up of render.py (materials, lights, frames) and places the parts the same
way; the elbow angle and the shoulder flexion are applied here, so one export serves every view.
The lock screw is drawn as a plain rod. Wires are not modelled. Colours are presentation only.
"""
import bpy, json, math, os, sys
from mathutils import Matrix, Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
S_DIR, O_DIR, NAME, VIEW = ARGS[:4]
HERE = os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P") + 1]))
_argv = sys.argv
sys.argv = [_argv[0], "--", S_DIR, O_DIR, NAME, "setup"]      # render.py: scene set-up only
exec(open(os.path.join(HERE, "render.py")).read())
sys.argv = _argv
P = json.load(open(os.path.join(S_DIR, "params.json")))
ED = P["elbow_dist"]

floor.hide_render = True
world_.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.91, 0.93, 1)
world_.node_tree.nodes["Background"].inputs[1].default_value = 1.0
TEND = [o for o in bpy.data.objects if o.name.startswith("tendon_")]

def mm(v): return Vector(v) * SCALE

# lock screw: a rod through the tongue's lock hole (palm frame), drawn as an extra object
Z0 = P.get("lock_z0", P["su_zb"] - P["nut_h"])               # lower end of the screw (palm frame): the nut under the bed
bpy.ops.mesh.primitive_cylinder_add(radius=1.5 * SCALE, depth=(P["su_zt"] + 1.5 - Z0) * SCALE, vertices=24)
LOCK = bpy.context.object
# screw head on the lateral face (pan head 5.5 x 2 mm)
bpy.ops.mesh.primitive_cylinder_add(radius=2.75 * SCALE, depth=2 * SCALE, vertices=24,
                                    location=(0, 0, LOCK.dimensions[2] / 2 - 1 * SCALE))
head = bpy.context.object
bpy.ops.object.select_all(action="DESELECT")
head.select_set(True); LOCK.select_set(True); bpy.context.view_layer.objects.active = LOCK
bpy.ops.object.join()
LOCK.name = "lock_screw"
LOCK.data.materials.append(MAT["steel"])
LOCK_M = Matrix.Translation(Vector((P["lock_p"][0], P["lock_p"][1], (P["su_zt"] + 1.5 + Z0) / 2)))
objs["lock_screw"] = LOCK
LOCK.hide_render = True

def G(elbow):
    """The upper-arm frame in the palm frame at this elbow angle (the model's M_gauntlet, with the carrying angle)."""
    return Matrix.Translation((-ED, 0, -P.get("carry_offset", 0))) @ Matrix.Rotation(math.radians(-elbow), 4, "Z") \
        @ Matrix.Rotation(math.radians(P.get("carry_angle", 0)), 4, "Y")

def pose(elbow=0, flex=0, c=0):
    """Place every part for this elbow angle and shoulder flexion (hand pose c, 0 open .. 1 closed)."""
    f = dict(frames[round(c * (len(frames) - 1))])
    f["gauntlet"] = [list(r) for r in G(elbow)]
    set_pose(f)
    S = Matrix.Scale(SCALE, 4)
    LOCK.matrix_world = S @ G(elbow).inverted() @ LOCK_M @ S.inverted()   # the rod is built in scene units
    # shoulder flexion: the cap stays, the arm turns forward about the shoulder axis
    R = S @ Matrix.Translation((-P["shoulder_x"], 0, 0)) @ Matrix.Rotation(math.radians(flex), 4, "Z") \
        @ Matrix.Translation((P["shoulder_x"], 0, 0)) @ S.inverted()
    for n, o in objs.items():
        if n != "shoulder_cap": o.matrix_world = R @ o.matrix_world
    for o in TEND: o.matrix_world = R
    bpy.context.view_layer.update()

SLEEVE_AT = 0                                             # the sleeve aid is exported at this elbow angle only
def show(names, tendons=False, elbow=0):
    for n, o in objs.items(): o.hide_render = n not in names or (n == "aid_sleeve" and elbow != SLEEVE_AT)
    for o in TEND: o.hide_render = not tendons

def corners(o): return [o.matrix_world @ Vector(c) for c in o.bound_box]

def fit(view, up, pts, res, margin=1.12):
    """Camera along -view onto pts, with `up` as the image's up direction."""
    f = -Vector(view).normalized()
    right = f.cross(Vector(up)).normalized()
    u = right.cross(f)
    xs, ys, zs = ([p.dot(a) for p in pts] for a in (right, u, f))
    w, h = (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2
    th = 18 / cam.data.lens                              # the 36 mm sensor spans the longer image side
    tw, tv = (th, th * res[1] / res[0]) if res[0] >= res[1] else (th * res[0] / res[1], th)
    dist = max(w / tw, h / tv) * margin
    target = right * (max(xs) + min(xs)) / 2 + u * (max(ys) + min(ys)) / 2 + f * (max(zs) + min(zs)) / 2
    cam.location = target - f * (dist + (max(zs) - min(zs)) / 2)
    cam.matrix_world = Matrix.Translation(cam.location) @ Matrix((right, u, -f)).transposed().to_4x4()

def shot(tag, res=(1600, 1000), samples=96):
    render(os.path.join(O_DIR, "%s-%s.png" % (NAME, tag)), res, samples)

def box(x0, x1, y0, y1, z0, z1):
    return [mm((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]

HAND = [n for n in objs if n.startswith(("palm", "index", "middle", "ring", "little", "thumb", "pins_knuckle", "pins_wrist"))]
INSIDE = [n for n in objs if n.startswith(("aid_servo", "aid_shaft", "servo_drum"))]           # forearm: servos and drums
UPPER = [n for n in objs if n.startswith("aid_") and n not in INSIDE and n != "aid_sleeve"]   # upper arm: board, cell, button, switch
ARM = list(objs)

def view_housing():
    pose()
    # the housing and the wrist end of the palm (the fingers run out of the image)
    pts = box(ED - P["sf_d1"] - 8, ED + 40, -50, 50, P["z_cut"] - 4, 42)   # palm frame + elbow_dist = upper-arm frame
    for closed in (False, True):
        show(HAND + INSIDE + ["forearm_cover"] + (["forearm"] if closed else []), tendons=True)
        for k, (v, up) in {"a": ((-0.35, 0.6, 1.0), (0, 1, 0)), "b": ((0.4, -0.65, 0.85), (0, 1, 0))}.items():
            fit(v, up, pts, (1600, 1000))
            shot("housing-%s-%s" % ("closed" if closed else "open", k))
    # the upper-arm shell: lid with the board, the cell, the button and the main switch, without and with the shell
    pts = box(-P["shoulder_x"] + 25, -P["g_d0"] + 5, -58, 58, P["su_zb"] - 4, 50)
    for closed in (False, True):
        show(UPPER + ["upper_cover"] + (["gauntlet"] if closed else []))
        for k, v in {"a": (0.35, 0.6, 1.0), "b": (-0.4, -0.65, 0.85)}.items():
            fit(v, (0, 1, 0), pts, (1600, 1000))
            shot("housing-upper-%s-%s" % ("closed" if closed else "open", k))

def view_elbow():
    pts = box(-48, 48, -48, 48, P["su_zb"] - 5, P["su_zt"] + 5)
    for a in (0, 30, 60, 90):
        pose(elbow=a)
        show(["forearm", "forearm_cover", "gauntlet", "pins_elbow", "lock_screw", "aid_sleeve"], elbow=a)
        fit((0.25, 0.4, 1.0), (-1, 0, 0), pts, (1600, 1000), 1.0)
        shot("elbow-%03d" % a)

def view_arm():
    pts = []
    for a in (0, 30, 60, 90):
        pose(elbow=a)
        pts += [p for n in objs for p in corners(objs[n]) if n != "lock_screw"]
    for a in (0, 30, 60, 90):
        pose(elbow=a)
        show(ARM, tendons=True, elbow=a)
        fit((0, 0, 1), (-1, 0, 0), pts, (1000, 1600), 1.06)
        shot("arm-elbow-%03d" % a, (1000, 1600))

def view_shoulder():
    pose()
    show(["gauntlet", "shoulder_cap", "pins_shoulder"])
    x = P["shoulder_x"]
    fit((0.45, 0.75, 0.7), (-1, 0, 0), corners(objs["shoulder_cap"]) + box(-x - 10, -x + 70, -60, 60, P["su_zb"] - 5, P["sh_zc"] + 40), (1600, 1000), 1.05)
    shot("hinge")
    pts = []
    for fl in (0, 50):
        pose(flex=fl)
        pts += [p for n in objs for p in corners(objs[n]) if n != "lock_screw"]
    for fl in (0, 50):
        pose(flex=fl)
        show(ARM, tendons=True)
        fit((0, 0, 1), (-1, 0, 0), pts, (1000, 1600), 1.06)
        shot("hinge-flex-%02d" % fl, (1000, 1600))

# Exploded view: groups of parts moved apart (mm, in the upper-arm frame), each with a number.
GROUPS = [
    ("palm", ["palm"], (60, 0, 0)),
    ("palm_cover", ["palm_cover"], (60, 0, -55)),
    ("palm_pad", ["palm_pad"], (60, 0, -85)),
    ("digits: <digit>_prox, <digit>_dist and the middle-joint pins <digit>_pin", [n for n in objs if n.endswith(("_prox", "_dist", "_pinviz"))], (125, 0, 0)),
    ("grip pads <digit>_pad", [n for n in objs if n.endswith("_pad") and n != "palm_pad"], (125, 0, -40)),
    ("knuckle_pin_r, knuckle_pin_u, thumb_base_pin", ["pins_knuckle"], (60, 0, 50)),
    ("wrist_pin (4: two pivots, two locks)", ["pins_wrist"], (25, 0, 0)),
    ("forearm (housing shell with the elbow tongue)", ["forearm"], (-30, 0, 95)),
    # the tray and what it carries, stacked under the forearm, numbered on their right
    ("forearm_cover (tray)", ["forearm_cover"], (-30, 0, -120), "right"),
    ("micro servos (2, purchased)", ["aid_servo", "aid_shaft"], (-30, 0, -70), "right"),
    ("servo_drum (2)", ["servo_drum0", "servo_drum1"], (-30, 0, -35), "right"),
    ("sleeve for the servo leads across the elbow (purchased)", ["aid_sleeve"], (-60, -30, -40)),
    ("gauntlet (upper-arm shell)", ["gauntlet"], (-120, 0, 0)),
    # the upper arm's lid and what it carries, stacked under the upper arm, numbered on their right
    ("upper_cover (lid of the upper arm)", ["upper_cover"], (-120, 0, -215), "right"),
    ("electronics board: ATtiny3224, CH340N, USB-C breakout, charger module", ["aid_pcb", "aid_board", "aid_metal", "aid_pads", "aid_charger", "aid_connectors"], (-120, 0, -170), "right"),
    ("18650 cell", ["aid_battery", "aid_tape", "aid_leadp", "aid_leadn"], (-120, 0, -130), "right"),
    ("button and main switch (purchased)", ["aid_button", "aid_switch"], (-120, 0, -95), "right"),
    ("elbow_pin", ["pins_elbow"], (-70, 0, 105)),
    ("M3 x 80 lock screw with nut (purchased)", ["lock_screw"], (-70, -45, 105)),
    ("wrist_pin (2, shoulder hinge)", ["pins_shoulder"], (-175, 0, 0)),
    ("shoulder_cap", ["shoulder_cap"], (-240, 0, 0)),
]

def label(text, at, size):
    cu = bpy.data.curves.new("label_" + text, "FONT")
    cu.body = text
    cu.size = size
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.extrude = size * 0.03
    o = bpy.data.objects.new("label_" + text, cu)
    scene.collection.objects.link(o)
    o.data.materials.append(MAT["dark"])
    o.location = at
    return o

def view_exploded():
    pose()
    present = [g for g in GROUPS if any(n in objs for n in g[1])]
    pts = []
    for _, names, d, *_ in present:
        for n in names:
            if n in objs: objs[n].matrix_world = Matrix.Translation(mm(d)) @ objs[n].matrix_world
    show([n for g in present for n in g[1]])
    for _, names, *_ in present: pts += [p for n in names if n in objs for p in corners(objs[n])]
    view = Vector((0.45, 0.8, 0.75))
    fit(view, (0, 0, 1), pts, (1600, 1000), 1.08)
    f = -view.normalized()
    right = f.cross(Vector((0, 0, 1))).normalized(); up = right.cross(f)
    size = 0.03 * max((p - pts[0]).length for p in pts)
    lines = []
    for k, (text, names, d, *side) in enumerate(present, 1):
        bb = [p for n in names if n in objs for p in corners(objs[n])]
        c = sum(bb, Vector()) / len(bb)
        # number above the group, or below it for the groups moved down; pulled towards the camera
        if side: at = c + right * (max(p.dot(right) for p in bb) - c.dot(right) + 1.2 * size)
        elif d[2] < 0: at = c + up * (min(p.dot(up) for p in bb) - c.dot(up) - 1.0 * size)
        else: at = c + up * (max(p.dot(up) for p in bb) - c.dot(up) + 1.0 * size)
        o = label(str(k), at - f * 0.6, size)
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = Matrix((right, up, -f)).transposed().to_quaternion()
        lines.append("%d. %s" % (k, text))
    shot("exploded", (1600, 1000), 128)
    open(os.path.join(O_DIR, NAME + "-exploded-legend.txt"), "w").write("\n".join(lines) + "\n")

for v in (["housing", "elbow", "arm", "shoulder", "exploded"] if VIEW == "all" else [VIEW]):
    {"housing": view_housing, "elbow": view_elbow, "arm": view_arm, "shoulder": view_shoulder, "exploded": view_exploded}[v]()
