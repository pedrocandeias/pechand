# pechand-version: 0.61.0 (2026-12-06)
"""PEC HAND shoulder variant on a generated person (MakeHuman / MPFB), for illustration only.

Usage (OPENSCAD=/path/to/openscad if tools/bin/openscad is not available):
    tools/render/export_scene.sh <scene0> -D 'arm_style="shoulder"' -D elbow_angle=0 [-D ...cap values]
    tools/render/export_scene.sh <scene90> -D 'arm_style="shoulder"' -D elbow_angle=90 [-D ...same cap values]
    blender -b -P tools/render/person.py -- <scene0> <scene90> <out_dir> [front back elbow fit fitonly nostrap]
Writes <out_dir>/pechand-shoulder-person-{front,back,elbow}.png (1600 x 2000, Cycles),
pechand-shoulder-person-fit<FIT_TAG>.png (fit colour map) and person-fit<FIT_TAG>.json (fit numbers).
`fitonly` stops after the fit numbers. Environment: SAMPLES (default 256), PCT (resolution percent),
FIT_TAG (file suffix, e.g. "-adjusted"), CAP_LABEL (cap name in the fit map), MACRO (MPFB macro
overrides on top of the default body, e.g. "weight=0.8,muscle=0.7"; the main images use none), STATURE
(mm, default 1700).
The images in assets/renders use the model's default cap (no -D for the cap). The second fit map
(pechand-shoulder-person-fit-body2.png) is made with FIT_TAG=-body2, MACRO=gender=1,weight=0.8,muscle=0.7
and STATURE=1800, the generated body that limits the default cap.

Dependency: the MPFB extension (MakeHuman for Blender, from extensions.blender.org, enabled; imported
as `bl_ext.blender_org.mpfb`). Only its base mesh, macro targets and "default" rig are used. The
MakeHuman asset pack (skins, clothes, hair, eyes) is not needed: skin, clothes and strap are built here.

The person: a male body, MPFB macro gender = 1 with the other macros at their MPFB defaults (age, muscle,
weight, proportions, height, cup size, firmness 0.5; the three ethnic components 1/3 each), left arm hung down with the rig, legs closer,
scaled uniformly to STATURE. The right arm is removed by the rig's bone weights (shoulder
disarticulation, the anatomy assumed by the shoulder variant); the opening is closed by rings that
bulge out slightly, smoothed into the shoulder, under a subdivision surface.
The device is placed exactly as the model exports it (shell frame, shoulder and elbow as exported)
and is never moved or scaled; the body is moved against it:
  - side: the most lateral point of the body in the cap's height range on the cap's assumed side of
    the trunk (frames.json "trunk", from sh_yw in the model);
  - height: the top band of the cap PAD (the liner allowance pad_t) above the skin at its closest;
  - front to back: from the body's right shoulder joint on the middle of the cap, shifted so that the
    two wings come equally close to the skin (or equally deep into it).
Fit numbers: signed distance from the centres of the cap's inner faces to the nearest skin point
(+ gap, - cap inside the body), area-weighted, per region: top band and wings (medial of the side
of the trunk) and the lateral part; also the smallest clearance of the hand (open and closed), the
upper-arm shell and the forearm part to the body (arm_clearance_mm). The fit map colours the skin by its distance to the cap's inner
face along the skin normal. A geometric comparison with one generated body; not a fitting.
Colours, lights, clothes and the strap are presentation choices; the strap is not part of the model.
"""
import bpy, bmesh, importlib, json, math, os, sys, time
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index("--") + 1:]
scene0, scene90, out_dir = args[:3]
views = args[3:] or ["front", "back", "elbow", "fit"]
MACRO = {"gender": 1.0}                                            # the default body is male
MACRO.update({k: float(v) for k, v in (x.split("=") for x in os.environ.get("MACRO", "").split(",") if x)})
PAD = 0.003                          # m, liner allowance (pad_t in the model) between skin and the top band
STATURE = float(os.environ.get("STATURE", 1700)) / 1000   # m, top of the head to the soles, standing
CAP_LABEL = os.environ.get("CAP_LABEL", "Default cap")   # how the cap is named in the fit map
FIT_TAG = os.environ.get("FIT_TAG", "")      # suffix of the fit map and fit numbers, e.g. "-adjusted"
SAMPLES = int(os.environ.get("SAMPLES", 256))
T0 = time.time()
def log(*a): print("[person %6.1fs]" % (time.time() - T0), *a, flush=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
def upd(): bpy.context.view_layer.update()

# ---------------------------------------------------------------------------------------------
# Device: model millimetres in the upper-arm shell frame -> world metres.
# Model X distal (down with the arm hanging), Y radial (forward), Z lateral; world Z up, -Y forward,
# -X the person's right (MPFB faces -Y with its left arm on +X).
A = Matrix(((0, 0, -1, 0), (0, -1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1))) @ Matrix.Scale(0.001, 4)
DIGITS = ["index", "middle", "ring", "little", "thumb"]

def frame_of(part):
    if part in ("thumb_swivel", "pins_thumb"): return ("swivel", 0)
    for i, d in enumerate(DIGITS):
        if part in (d + "_prox", d + "_pinviz"): return ("prox", i)
        if part in (d + "_dist", d + "_pad"): return ("dist", i)
    if part in ("gauntlet", "shoulder_cap", "pins_shoulder", "upper_cover"): return ("gauntlet", 0)
    if part.startswith("aid_") and part not in ("aid_servo", "aid_shaft", "aid_sleeve"): return ("gauntlet", 0)   # board, cell, button, switch in the upper arm
    return ("palm", 0)

def load_device(sdir, mats):
    f = json.load(open(os.path.join(sdir, "frames.json")))[0]
    Gi = Matrix(f["gauntlet"]).inverted()
    col = bpy.data.collections.new("device_" + os.path.basename(sdir.rstrip("/")))
    scene.collection.children.link(col)
    objs = {}
    for fn in sorted(os.listdir(sdir)):
        if not fn.endswith(".stl"): continue
        part = fn[:-4]
        bpy.ops.wm.stl_import(filepath=os.path.join(sdir, fn))
        o = bpy.context.selected_objects[0]
        for c in o.users_collection: c.objects.unlink(o)
        col.objects.link(o)
        o.name = part
        o.data.materials.append(mats(part))
        kind, i = frame_of(part)
        M = {"palm": Matrix.Identity(4), "gauntlet": Matrix(f["gauntlet"])}.get(kind) or Matrix(f[kind][i])
        o.matrix_world = A @ Gi @ M
        o.data.set_sharp_from_angle(angle=math.radians(35))      # smooth shading, sharp edges kept
        objs[part] = o
    # tendons at their real diameter, only where the model routes them
    for i, pts in enumerate(f["tendons"]):
        cu = bpy.data.curves.new("tendon_%d" % i, "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", 0.5 * f["tendon_d"] * 0.001, 3, True
        sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for q, p in zip(sp.points, pts): q.co = (*(A @ Gi @ Vector(p)), 1)
        cu.materials.append(mats("tendon"))
        o = bpy.data.objects.new("tendon_%d" % i, cu); col.objects.link(o)
        objs["tendon_%d" % i] = o
    return col, objs, f

def device_mats_factory(M):
    def mats(part):
        if part == "tendon": return M["tendon"]
        if part in ("aid_button", "aid_switch", "aid_connectors"): return M["rubber"]
        if part == "aid_pcb": return M["pcb"]
        if part.startswith("aid_"): return M.get({"pads": "tape", "leadp": "tendon", "leadn": "rubber", "board": "pcb"}.get(part[4:], part[4:]), M["steel"])
        if part in ("forearm_cover", "upper_cover"): return M["pod"]
        if part.startswith("servo_drum"): return M["accent"]
        if "pin" in part: return M["steel"]
        if part.endswith("_pad"): return M["rubber"]
        if part in ("gauntlet", "forearm"): return M["shell"]
        if part == "shoulder_cap": return M["cap"]
        if part in ("palm_cover", "palm_plate"): return M["tpu_skin"]
        return M["hand"]
    return mats

# ---------------------------------------------------------------------------------------------
# Materials
def srgb(rgb): return (*[pow(c / 255, 2.2) for c in rgb], 1)

def principled(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"]

def bump_noise(nt, b, scale, strength, detail=6, coords="Object", rough=None):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail
    nt.links.new(tc.outputs[coords], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = 0.0005
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    if rough:
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough
        nt.links.new(nz.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    return tc, nz

def plastic(name, rgb, rough=0.6):
    """Matte FDM plastic: fine irregular surface, low specular."""
    m, nt, b = principled(name)
    b.inputs["Base Color"].default_value = srgb(rgb)
    b.inputs["Specular IOR Level"].default_value = 0.35
    bump_noise(nt, b, 900, 0.12, rough=(rough - 0.06, rough + 0.06))
    return m

def simple(name, rgb, rough, metal=0.0):
    m, nt, b = principled(name)
    b.inputs["Base Color"].default_value = srgb(rgb)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m

def skin_mat():
    m, nt, b = principled("skin")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # tone variation: large soft blotches + fine mottling
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 6; n1.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.35, 0.7
    ramp.color_ramp.elements[0].color = srgb((166, 112, 84)); ramp.color_ramp.elements[1].color = srgb((186, 130, 100))
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value = 0.25
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
    b.inputs["Subsurface Scale"].default_value = 0.006
    b.inputs["Specular IOR Level"].default_value = 0.45
    # pores and fine wrinkles as bump, roughness varying with them
    n2 = nt.nodes.new("ShaderNodeTexVoronoi"); n2.inputs["Scale"].default_value = 1400
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    n3 = nt.nodes.new("ShaderNodeTexNoise"); n3.inputs["Scale"].default_value = 260; n3.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], n3.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMath"); mix.operation = "ADD"
    nt.links.new(n2.outputs["Distance"], mix.inputs[0]); nt.links.new(n3.outputs["Fac"], mix.inputs[1])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; bp.inputs["Distance"].default_value = 0.0003
    nt.links.new(mix.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.42, 0.58
    nt.links.new(n3.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    return m

def fabric_mat(name, rgb, scale=2200, sheen=0.6):
    """Knit or woven textile: high roughness, sheen, a fine wave bump for the yarn."""
    m, nt, b = principled(name)
    b.inputs["Base Color"].default_value = srgb(rgb)
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Sheen Roughness"].default_value = 0.4
    b.inputs["Specular IOR Level"].default_value = 0.25
    tc = nt.nodes.new("ShaderNodeTexCoord")
    w = nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = scale; w.inputs["Distortion"].default_value = 2
    w.wave_profile = "SIN"
    nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30; nz.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = 0.6
    nt.links.new(w.outputs["Fac"], mx.inputs[0]); nt.links.new(nz.outputs["Fac"], mx.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; bp.inputs["Distance"].default_value = 0.0004
    nt.links.new(mx.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

MAT = {
    "skin": skin_mat(),
    "top": fabric_mat("top", (92, 100, 90)),            # olive-grey jersey
    "trousers": fabric_mat("trousers", (44, 48, 58), 1600, 0.4),
    "strap": fabric_mat("strap", (30, 30, 32), 3000, 0.3),
    "hand": plastic("hand", (214, 158, 108)),           # project colours (tools/render/render.py)
    "shell": plastic("shell", (52, 92, 116)),
    "cap": plastic("cap", (38, 62, 84)),
    "pod": plastic("pod", (104, 142, 166)),
    "dark": plastic("dark", (58, 60, 64)),
    "tpu_skin": plastic("tpu_skin", (226, 178, 150), 0.75),   # the palm cover: TPU in a skin tone (render.py)
    "accent": plastic("accent", (238, 200, 62)),
    "rubber": simple("rubber", (34, 35, 38), 0.8),
    "tendon": simple("tendon", (196, 30, 34), 0.55),
    "steel": simple("steel", (200, 202, 206), 0.32, 1.0),
    "servo": simple("servo", (44, 84, 170), 0.5),
    "pcb": simple("pcb", (24, 70, 46), 0.45),
    "battery": simple("battery", (150, 154, 162), 0.3, 0.8),
    "tape": simple("tape", (214, 160, 40), 0.4),
    "charger": simple("charger", (36, 70, 150), 0.4),
}
dev_mats = device_mats_factory(MAT)

# ---------------------------------------------------------------------------------------------
# Person
def build_person():
    hs = importlib.import_module("bl_ext.blender_org.mpfb.services.humanservice").HumanService
    ts = importlib.import_module("bl_ext.blender_org.mpfb.services.targetservice").TargetService
    macro = ts.get_default_macro_info_dict()
    macro.update(MACRO)
    h = hs.create_human(macro_detail_dict=macro)                 # metres, feet on Z = 0
    r = hs.add_builtin_rig(h, "default")
    upd()

    def aim(n, d):
        upd(); pb = r.pose.bones[n]; M = pb.matrix.copy()
        R = M.to_3x3().col[1].normalized().rotation_difference(Vector(d).normalized()).to_matrix().to_4x4()
        T = Matrix.Translation(M.translation); pb.matrix = T @ R @ T.inverted() @ M
    # left arm hanging beside the body, elbow slightly bent, palm towards the thigh; legs closer
    for n in ("upperarm01.L", "upperarm02.L"): aim(n, (0.12, 0.02, -1))
    for n in ("lowerarm01.L", "lowerarm02.L"): aim(n, (0.05, -0.15, -1))
    aim("wrist.L", (0.03, -0.12, -1))
    for s in ("L", "R"):
        k = 1 if s == "L" else -1
        for n in ("upperleg01.", "upperleg02."): aim(n + s, (k * 0.035, 0.0, -1))
        for n in ("lowerleg01.", "lowerleg02."): aim(n + s, (k * 0.01, 0.03, -1))
    upd()
    joint = r.matrix_world @ r.pose.bones["upperarm01.R"].head    # right glenohumeral joint (rest pose)

    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(h.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    src = bpy.data.objects.new("person_src", me)
    scene.collection.objects.link(src)
    for vg in h.vertex_groups: src.vertex_groups.new(name=vg.name)
    src.matrix_world = h.matrix_world.copy()
    bpy.data.objects.remove(h, do_unlink=True); bpy.data.objects.remove(r, do_unlink=True)

    # uniform scale to the stature, about the origin (feet stay on Z = 0)
    v = np.array([x.co[:] for x in me.vertices])
    s = STATURE / (v[:, 2].max() - v[:, 2].min())
    me.transform(Matrix.Scale(s, 4)); joint = joint * s
    log("MPFB stature %.1f mm, scale %.4f" % ((v[:, 2].max() - v[:, 2].min()) * 1000, s))

    # remove the right arm: vertices mainly weighted to the right arm's bones
    names = {g.index: g.name for g in src.vertex_groups}
    arm = lambda n: n.endswith(".R") and n.split(".")[0].rstrip("0123456789-") in ("upperarm", "lowerarm", "wrist", "finger", "metacarpal")
    armw = np.zeros(len(me.vertices))
    for vx in me.vertices:
        armw[vx.index] = sum(e.weight for e in vx.groups if arm(names[e.group]))
    body = src.copy(); body.data = me.copy(); body.name = "person"
    scene.collection.objects.link(body)
    bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(armw > 0.5)[0]], context="VERTS")
    # the opening left at the shoulder: the boundary loop nearest the joint, walked in order
    bnd = [e for e in bm.edges if e.is_boundary and (e.verts[0].co - joint).length < 0.16]
    nxt = {}
    for e in bnd:
        for v0, v1 in ((e.verts[0], e.verts[1]), (e.verts[1], e.verts[0])): nxt.setdefault(v0, []).append(v1)
    loop, prev = [bnd[0].verts[0]], None
    while True:
        cur = loop[-1]
        step = [v for v in nxt[cur] if v is not prev][0]
        if step is loop[0]: break
        prev = cur; loop.append(step)
    P = [v.co.copy() for v in loop]
    c = sum(P, Vector()) / len(P)
    nrm = Vector()
    for k in range(len(P)): nrm += (P[k] - c).cross(P[(k + 1) % len(P)] - c)
    nrm.normalize()
    if nrm.dot(c - Vector((0, joint.y, c.z))) < 0: nrm = -nrm          # pointing away from the body
    rad = sum((p - c).length for p in P) / len(P)
    # close it with concentric rings that bulge out slightly (a rounded shoulder, not a flat cut)
    K, H = 8, 0.22 * rad
    rings = [loop]
    for k in range(1, K):
        t = k / K
        rings.append([bm.verts.new(p.lerp(c, t) + nrm * H * math.sin(t * math.pi / 2)) for p in P])
    tip = bm.verts.new(c + nrm * H)
    fill = []
    for k in range(K - 1):
        a0, a1 = rings[k], rings[k + 1]
        for i in range(len(P)):
            j = (i + 1) % len(P)
            fill.append(bm.faces.new((a0[j], a0[i], a1[i], a1[j])))
    for i in range(len(P)):
        fill.append(bm.faces.new((rings[-1][(i + 1) % len(P)], rings[-1][i], tip)))
    bmesh.ops.recalc_face_normals(bm, faces=fill)
    # blend the closure into the shoulder: smoothing that fades out 120 mm from the opening
    region = [v for v in bm.verts if (v.co - c).length < 0.12]
    for it in range(40):
        bmesh.ops.smooth_vert(bm, verts=[v for v in region if (v.co - c).length < 0.12 * (1 - it / 60)],
                              factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    bm.to_mesh(body.data); bm.free()
    log("shoulder closed: opening %d vertices, radius %.0f mm" % (len(P), rad * 1000))
    m = body.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = 2
    for p in body.data.polygons: p.use_smooth = True
    body.data.materials.append(MAT["skin"])
    bpy.data.objects.remove(src, do_unlink=True)
    return body, s, joint

# ---------------------------------------------------------------------------------------------
dev0, D0, F0 = load_device(scene0, dev_mats)
upd()
person, body_scale, joint = build_person()
upd()

def mesh_arrays(o):
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg); me = e.to_mesh()
    me.calc_loop_triangles()
    M = o.matrix_world
    V = np.array([(M @ v.co)[:] for v in me.vertices])
    T = np.array([t.vertices[:] for t in me.loop_triangles])
    e.to_mesh_clear()
    return V, T

# cap inner face: triangles of the cap that look into the cap (cap in shell-frame mm for the tests)
Ai = A.inverted()
capV, capT = mesh_arrays(D0["shoulder_cap"])
capVm = np.array([(Ai @ Vector(p))[:] for p in capV])            # shell frame, mm
TRUNK = F0["trunk"]                                             # side of the trunk, shell Z (mm)
def tri_data(V, T):
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    n = np.cross(b - a, c - a); ar = np.linalg.norm(n, axis=1) / 2
    return (a + b + c) / 3, n / np.maximum(2 * ar, 1e-12)[:, None], ar
cc, cn, ca = tri_data(capVm, capT)
xtop = capVm[:, 0].min()
Q = np.stack([np.full(len(cc), xtop + 65), np.zeros(len(cc)), np.clip(cc[:, 2], TRUNK - 45, 40)], 1)
dq = Q - cc
inner = (np.einsum("ij,ij->i", cn, dq) > 0.3 * np.linalg.norm(dq, axis=1))
cap_bvh = BVHTree.FromPolygons([tuple(p) for p in capVm], [tuple(t) for t in capT])
for k in np.nonzero(inner)[0]:              # a wall face: the cap's other face lies within 5 mm behind it
    hit = cap_bvh.ray_cast(Vector(cc[k] - cn[k] * 0.01), Vector(-cn[k]), 5.0)
    if hit[0] is None: inner[k] = False
region = np.where(cc[:, 2] > TRUNK, "lateral part",
         np.where(np.abs(cn[:, 0]) > np.abs(cn[:, 1]), "top band", np.where(cc[:, 1] > 0, "anterior wing", "posterior wing")))
region[~inner] = ""
log("cap inner faces: %d of %d" % (inner.sum(), len(cc)))

def body_bvh():
    V, T = mesh_arrays(person)
    return BVHTree.FromPolygons([tuple(p) for p in V], [tuple(t) for t in T]), V

def signed_dist(bvh, pts_world):
    out = np.empty(len(pts_world))
    for k, p in enumerate(pts_world):
        loc, nrm, idx, d = bvh.find_nearest(Vector(p))
        out[k] = d if (Vector(p) - loc).dot(nrm) >= 0 else -d
    return out

cc_w = np.array([(A @ Vector(p))[:] for p in cc])                 # cap face centres, world

# --- placement of the body against the device ---------------------------------------------------
# side: shell Z = TRUNK <-> world X = -TRUNK/1000; front-back: joint on world Y = 0
V = np.array([(person.matrix_world @ v.co)[:] for v in person.data.vertices])
cz = cc_w[inner, 2]
dz0 = cz.max() - 0.06 - joint.z                                     # first guess: joint 60 mm under the cap top
V[:, 2] += dz0
band = (V[:, 2] > cz.min() - 0.02) & (V[:, 2] < cz.max()) & (np.abs(V[:, 1] - joint.y) < 0.06) & (V[:, 0] < 0)
x_lat = V[band, 0].min()                                           # most lateral point (the person's right is -X)
move = Vector((-TRUNK / 1000 - x_lat, -joint.y, dz0))
top = inner & (region == "top band")
person.matrix_world = Matrix.Translation(move)
upd()
bvh, _ = body_bvh()
def sd_off(sel, off):                       # signed distances (m) with the body moved further by off
    return signed_dist(bvh, cc_w[sel] - np.array(off))
def bisect(f, lo, hi):                       # f(lo) >= 0 > f(hi)
    for it in range(28):
        mid = (lo + hi) / 2
        if f(mid) < 0: hi = mid
        else: lo = mid
    return lo
ant, post = inner & (region == "anterior wing"), inner & (region == "posterior wing")
dy = dz = 0.0
for rnd in range(3):
    # height: the top band rests on the liner (PAD between it and the skin); front to back: the deepest penetration (or the
    # smallest gap) of the two wings equal, so that neither wing is favoured
    dz = bisect(lambda z: sd_off(top, (0, dy, z)).min() - PAD, -0.15, 0.15)
    dy = bisect(lambda y: sd_off(post, (0, y, dz)).min() - sd_off(ant, (0, y, dz)).min(), -0.06, 0.06)
move = move + Vector((0, dy, dz))
person.matrix_world = Matrix.Translation(move)
upd()
bvh, _ = body_bvh()
log("body moved by (mm)", [round(1000 * c, 1) for c in move], "front-back shift from the joint rule %.1f mm" % (1000 * dy))

# --- fit numbers ------------------------------------------------------------------------------------
sd = signed_dist(bvh, cc_w) * 1000                                 # mm, + gap, - cap inside the body
fit = {}
for reg in ("top band", "lateral part", "anterior wing", "posterior wing"):
    sel = region == reg
    if not sel.any(): continue
    d, w = sd[sel], ca[sel]
    o = np.argsort(d); cw = np.cumsum(w[o]) / w.sum()
    pct = lambda q: float(d[o][np.searchsorted(cw, q)])
    fit[reg] = {"area_cm2": round(float(w.sum()) / 100, 1),
                "max_penetration_mm": round(max(0.0, -float(d.min())), 1),
                "penetrating_area_pct": round(100 * float(w[d < 0].sum() / w.sum()), 1),
                "min_gap_mm": round(float(d.min()), 1), "median_mm": round(pct(0.5), 1),
                "p10_mm": round(pct(0.1), 1), "p90_mm": round(pct(0.9), 1), "max_gap_mm": round(float(d.max()), 1)}
    log(reg, fit[reg])
    k = np.nonzero(sel)[0][np.argmin(d)]
    log("   closest/deepest point at shell-frame mm", cc[k].round(0))

# fingertip heights: device (open hand, arm hanging) against the natural left hand
dev_tip = min((o.matrix_world @ v.co).z for n, o in D0.items() if n.endswith("_dist") for v in o.data.vertices)
fg = {g.index for g in person.vertex_groups if g.name.startswith("finger") and g.name.endswith(".L")}
left_tip = min((person.matrix_world @ v.co).z for v in person.data.vertices if any(e.group in fg and e.weight > 0.3 for e in v.groups))
fit["fingertip_height_mm"] = {"prosthesis": round(dev_tip * 1000, 1), "left_hand": round(float(left_tip) * 1000, 1),
                              "difference": round((dev_tip - float(left_tip)) * 1000, 1)}
# clearance of the arm to the body: the hand open and closed (the last pose of the sweep), the
# upper-arm shell and the forearm part (signed, mm; negative = inside the body)
FR = json.load(open(os.path.join(scene0, "frames.json")))
def part_world(part, f):
    kind, i = frame_of(part)
    M = {"palm": Matrix.Identity(4), "gauntlet": Matrix(f["gauntlet"])}.get(kind) or Matrix(f[kind][i])
    return A @ Matrix(f["gauntlet"]).inverted() @ M
HAND = [n for n in D0 if n.startswith(("palm",)) or n.endswith(("_prox", "_dist", "_pad"))]
def clearance(parts, f):
    pts = [tuple(part_world(n, f) @ v.co) for n in parts for v in list(D0[n].data.vertices)[::2]]
    return round(float(signed_dist(bvh, np.array(pts)).min() * 1000), 1)
fit["arm_clearance_mm"] = {"hand_open": clearance(HAND, FR[0]), "hand_closed": clearance(HAND, FR[-1]),
                           "upper_arm_shell": clearance(["gauntlet"], FR[0]), "forearm": clearance(["forearm", "forearm_cover"], FR[0])}
log("arm clearance", fit["arm_clearance_mm"])
fit["body"] = {"stature_mm": STATURE * 1000, "mpfb_scale": round(body_scale, 4), "moved_mm": [round(1000 * c, 1) for c in move]}
log("fingertips", fit["fingertip_height_mm"])
os.makedirs(out_dir, exist_ok=True)
json.dump(fit, open(os.path.join(out_dir, "person-fit%s.json" % FIT_TAG), "w"), indent=1)
if views == ["fitonly"]: sys.exit(0)

# ---------------------------------------------------------------------------------------------
# Clothes: a fitted sleeveless top and trousers, cut from the body surface (subdivided, cut by
# smooth rules in the body's own frame, edges smoothed), pushed out along the normal and thickened.
gidx = {g.name: g.index for g in person.vertex_groups}
ARM_L = {gidx[n] for n in gidx if n.endswith(".L") and n.startswith(("upperarm", "lowerarm", "wrist", "finger", "metacarpal"))}
def garment(name, keep, cuts, gap, thick, mat):
    me = person.data.copy(); o = bpy.data.objects.new(name, me); scene.collection.objects.link(o)
    o.matrix_world = person.matrix_world.copy()
    bm = bmesh.new(); bm.from_mesh(me)
    dl = bm.verts.layers.deform.active
    armw = lambda v: sum(w for g, w in v[dl].items() if g in ARM_L)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not any(keep(v.co, 0) for v in f.verts)], context="FACES")
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context="FACES")   # the fill of the shoulder and openings
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    for z, below in cuts:                                        # straight hems: plane cuts
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, z * ZS), plane_no=(0, 0, 1), clear_inner=below, clear_outer=not below)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(keep(v.co, armw(v)) for v in f.verts)], context="FACES")
    # keep the largest piece (the rules leave small islands at the head and the hands)
    seen, pieces = set(), []
    for f0 in bm.faces:
        if f0 in seen: continue
        stack, piece = [f0], []
        seen.add(f0)
        while stack:
            f = stack.pop(); piece.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); stack.append(g)
        pieces.append(piece)
    pieces.sort(key=len)
    bmesh.ops.delete(bm, geom=[f for p in pieces[:-1] for f in p] if name == "top" else [f for p in pieces if len(p) < 500 for f in p], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    # soften the cut edges: smooth each boundary along itself, except the straight plane cuts
    bv = [v for v in bm.verts if v.is_boundary and all(abs(v.co.z - z * ZS) > 0.002 for z, _ in cuts)]
    nb = {v: [e.other_vert(v) for e in v.link_edges if e.is_boundary] for v in bv}
    for it in range(40):
        new = {v: v.co * 0.5 + (nb[v][0].co + nb[v][1].co) * 0.25 for v in bv if len(nb[v]) == 2}
        for v, c in new.items(): v.co = c
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    m = o.modifiers.new("weld", "WELD"); m.merge_threshold = 0.0005     # degenerate faces of the generated mesh (male body)
    m = o.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = 2
    m = o.modifiers.new("off", "DISPLACE"); m.direction = "NORMAL"; m.mid_level = 0; m.strength = gap
    m = o.modifiers.new("smooth", "SMOOTH"); m.factor = 0.5; m.iterations = 4
    m = o.modifiers.new("thick", "SOLIDIFY"); m.thickness = thick; m.offset = 1; m.use_rim = True
    me.materials.clear(); me.materials.append(mat)
    return o
ZS = STATURE / 1.7                                                  # the rules below are written for 1700 mm
def top_keep(co, aw):
    x, y, z = co.x, co.y, co.z / ZS
    if z < 0.90 or z > 1.52 - 0.4 * max(0, y) or aw > 0.4: return False
    t = min(1, max(0, (z - 1.17) / 0.15))
    xa = 0.25 if z < 1.17 else 0.146 - 0.024 * t * t * (3 - 2 * t) + 0.04 * max(0, 1 - (z - 1.17) / 0.04)
    if abs(x) > xa: return False                                    # armholes
    return (x / 0.072) ** 2 + ((y + 0.03) / 0.115) ** 2 + ((z - 1.505) / 0.105) ** 2 > 1   # scoop neck
def trousers_keep(co, aw):
    z = co.z / ZS
    return 0.08 < z < 1.0 and aw < 0.3
top = garment("top", top_keep, [(0.925, True)], 0.0035, 0.0012, MAT["top"])
trousers = garment("trousers", trousers_keep, [(0.975, False), (0.10, True)], 0.0025, 0.0014, MAT["trousers"])
log("clothes", len(top.data.polygons), len(trousers.data.polygons))

# ---------------------------------------------------------------------------------------------
# Second device: the elbow flexed (same shell frame, so it shares the body placement)
dev90, D90, F90 = load_device(scene90, dev_mats)
upd()

# ---------------------------------------------------------------------------------------------
# Harness strap (illustration: the harness is not designed in the model). Plain 20 mm webbing
# (strap_w) threaded through the lower slot of each wing (8 mm lateral of the medial rim, as in
# shoulder_cap_make), along the wing to its rim, then over the top across the chest, under the
# left arm, across the back and up to the posterior wing.
STRAP_W, STRAP_T = 0.020, 0.0018
def strap_build():
    zr = capVm[:, 2].min()                                          # medial rim of the cap, shell Z (mm)
    zs = zr + 8 + 3.5 / 2                                           # middle of the slots (8 mm from the rim, strap_t wide)
    # height of the lower slot: just above the lower edge of the wing at the rim
    rim = capVm[np.abs(capVm[:, 2] - zr) < 1.0]
    xs = rim[:, 0].max() - 8 - 10                                  # 8 mm above the wing's lower edge, middle of a 20 mm slot
    def wing(side, z):                                             # outer surface of a wing, shell frame mm
        hit = cap_bvh.ray_cast(Vector((xs - 12, side * 400, z)), Vector((0, -side, 0)), 800)    # beside the slot
        return Vector((xs, hit[0].y + side * (STRAP_T * 500 + 0.3), z))
    garm = mesh_arrays(top)
    gbvh = BVHTree.FromPolygons([tuple(p) for p in garm[0]], [tuple(t) for t in garm[1]])
    ax = Vector((move.x, move.y, 0))                               # vertical axis through the body's midline
    def on_body(theta, h):
        d = Vector((math.cos(theta), math.sin(theta), 0))
        hit = gbvh.ray_cast(ax + d * 0.6 + Vector((0, 0, h)), -d, 1.0)
        if hit[0] is None or hit[3] > 0.6:                          # through an armhole: bare skin
            hit = bvh.ray_cast(ax + d * 0.6 + Vector((0, 0, h)), -d, 1.0)
        return hit[0] + hit[1] * (STRAP_T / 2 + 0.0008), hit[1]
    ends = [A @ wing(sd, zr + 1.5) for sd in (1, -1)]                 # anterior (model +Y) and posterior rim
    th = [math.atan2((e - ax).y, (e - ax).x) for e in ends]
    if th[1] < th[0]: th[1] += 2 * math.pi                          # go round by the left side (+X)
    z0, zl = sum(e.z for e in ends) / 2, move.z + 1.20 * ZS
    pts, nrm = [], []
    for side in (1,):                                              # anterior wing: slot to rim
        for k in range(6):
            p = A @ wing(side, zs - (zs - zr - 1.5) * k / 5); pts.append(p); nrm.append((A.to_3x3() @ Vector((0, side, 0))).normalized())
    N = 160
    for k in range(1, N):
        s_ = k / N
        p, n = on_body(th[0] + (th[1] - th[0]) * s_, z0 + (zl - z0) * math.sin(math.pi * s_) - 0.012 * math.sin(math.pi * s_) ** 6)
        pts.append(p); nrm.append(n)
    for k in range(6):                                             # posterior wing: rim to slot
        p = A @ wing(-1, zr + 1.5 + (zs - zr - 1.5) * k / 5); pts.append(p); nrm.append((A.to_3x3() @ Vector((0, -1, 0))).normalized())
    # ease the steps between the wings and the body
    P = [p.copy() for p in pts]
    for it in range(6):
        P = [P[0]] + [(P[i - 1] + 2 * P[i] + P[i + 1]) / 4 for i in range(1, len(P) - 1)] + [P[-1]]
    me = bpy.data.meshes.new("strap"); verts, faces = [], []
    for i, (p, n) in enumerate(zip(P, nrm)):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        w = n.cross(t).normalized() * STRAP_W / 2
        verts += [p - w, p + w]
        if i: faces.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    me.from_pydata([v[:] for v in verts], [], faces)
    o = bpy.data.objects.new("strap", me); scene.collection.objects.link(o)
    for f in me.polygons: f.use_smooth = True
    m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = STRAP_T; m.offset = 0; m.use_even_offset = True
    m = o.modifiers.new("b", "BEVEL"); m.width = 0.0005; m.segments = 2
    me.materials.append(MAT["strap"])
    return o
strap = strap_build() if "nostrap" not in views else None

# ---------------------------------------------------------------------------------------------
# Studio: neutral backdrop (seen by the camera only), soft ambient, three large area lights
world_ = bpy.data.worlds.new("studio"); world_.use_nodes = True; scene.world = world_
nt = world_.node_tree; bg = nt.nodes["Background"]
lp = nt.nodes.new("ShaderNodeLightPath")
amb = nt.nodes.new("ShaderNodeBackground"); amb.inputs[0].default_value = (0.8, 0.82, 0.85, 1); amb.inputs[1].default_value = 0.18
bdrop = nt.nodes.new("ShaderNodeBackground"); bdrop.inputs[0].default_value = (0.42, 0.43, 0.45, 1); bdrop.inputs[1].default_value = 1.0
mx = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); nt.links.new(amb.outputs[0], mx.inputs[1]); nt.links.new(bdrop.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], nt.nodes["World Output"].inputs[0])

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scene.collection.objects.link(cam); scene.camera = cam
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
lights = []
def studio(view):
    """Key from the camera's left and above, fill from its right, rim from behind."""
    for l in lights: bpy.data.objects.remove(l, do_unlink=True)
    lights.clear()
    f = Vector(view).normalized(); f.z = 0; f.normalize()             # towards the camera, horizontal
    side = f.cross(Vector((0, 0, 1)))                                  # camera's right as seen from the subject
    c = Vector((move.x, move.y, move.z + 1.15))
    for d, h, e, size in ((f - 0.9 * side, 1.3, 620, 1.6), (f + 1.1 * side, 0.6, 170, 2.2), (-f + 0.4 * side, 1.6, 420, 1.0)):
        l = bpy.data.objects.new("light", bpy.data.lights.new("light", "AREA")); scene.collection.objects.link(l)
        l.data.energy, l.data.size = e, size
        l.location = c + d.normalized() * 2.6 + Vector((0, 0, h))
        l.rotation_euler = (c - l.location).to_track_quat("-Z", "Y").to_euler()
        lights.append(l)

def frame(view, zlo, zhi, xs, lens=70, aspect=(1600, 2000)):
    """Camera along view (from the subject), framing heights zlo..zhi (world) around x positions xs."""
    f = -Vector(view).normalized()
    tgt = Vector(((min(xs) + max(xs)) / 2, move.y, (zlo + zhi) / 2))
    half = (zhi - zlo) / 2
    dist = half / (12 / lens)
    cam.data.lens = lens
    cam.location = tgt - f * dist
    cam.rotation_euler = f.to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = aspect

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.01
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 8
scene.view_settings.view_transform = "AgX"
try: scene.view_settings.look = "AgX - Medium High Contrast"
except TypeError: pass
scene.view_settings.exposure = -0.35
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.render.resolution_percentage = int(os.environ.get("PCT", 100))

def show(dev):
    for c, on in ((dev0, dev == 0), (dev90, dev == 90)):
        c.hide_render = not on; c.hide_viewport = not on

floor_z = move.z
chin = floor_z + 0.872 * STATURE                                    # a crop just under the mouth
tip0 = min(dev_tip, left_tip)
def shoot(tag):
    t = time.time()
    path = os.path.join(out_dir, "pechand-shoulder-person-%s.png" % tag)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    log("rendered", path, "%.0f s" % (time.time() - t))

if "front" in views:
    show(0); v = (-0.75, -1, 0.08); studio(v)
    frame(v, tip0 - 0.05, chin, [move.x - 0.25, move.x + 0.25]); shoot("front")
if "back" in views:
    show(0); v = (-0.8, 1, 0.12); studio(v)
    frame(v, tip0 - 0.05, chin + 0.03, [move.x - 0.25, move.x + 0.25]); shoot("back")
if "elbow" in views:
    show(90); v = (-0.7, -1, 0.15); studio(v)
    frame(v, floor_z + 0.82, chin, [move.x - 0.22, move.x + 0.22]); shoot("elbow")
# ---------------------------------------------------------------------------------------------
# Fit map (technical figure): the skin under the cap coloured by its distance to the cap's inner
# face along the skin normal; the cap drawn translucent. Two views, side by side, with a legend.
BANDS = [(-1e9, -10, (0.55, 0.0, 0.05), "cap inside the body by more than 10 mm"),
         (-10, 0, (0.95, 0.18, 0.12), "cap inside the body by 0 to 10 mm"),
         (0, 3, (1.0, 0.62, 0.1), "gap 0 to 3 mm (less than the 3 mm liner, pad_t)"),
         (3, 10, (0.2, 0.7, 0.25), "gap 3 to 10 mm"),
         (10, 25, (0.45, 0.72, 0.95), "gap 10 to 25 mm"),
         (25, 80, (0.12, 0.3, 0.75), "gap 25 to 80 mm")]
if "fit" in views:
    for o in list(dev0.objects) + list(dev90.objects): o.hide_render = True
    for o in (top, trousers, strap):
        if o: o.hide_render = True
    dev0.hide_render = False
    for n, o in D0.items(): o.hide_render = n != "shoulder_cap"
    dg = bpy.context.evaluated_depsgraph_get()
    fb = bpy.data.objects.new("fitbody", bpy.data.meshes.new_from_object(person.evaluated_get(dg), depsgraph=dg))
    scene.collection.objects.link(fb); fb.matrix_world = person.matrix_world.copy()
    person.hide_render = True
    capw = BVHTree.FromPolygons([tuple(p) for p in capV], [tuple(t) for t in capT])
    capn = [Vector(n) for n in np.cross(capV[capT[:, 1]] - capV[capT[:, 0]], capV[capT[:, 2]] - capV[capT[:, 0]])]
    me = fb.data
    col = me.color_attributes.new("fit", "FLOAT_COLOR", "POINT")
    Mw = fb.matrix_world; R3 = Mw.to_3x3()
    lo_z = cc_w[inner, 2].min() - 0.03
    vals = []
    cols = np.tile(np.array([0.62, 0.62, 0.62, 1.0], np.float32), (len(me.vertices), 1))
    for v in me.vertices:
        p = Mw @ v.co
        if p.z > lo_z:
            n = (R3 @ v.normal).normalized()
            hit = capw.ray_cast(p - n * 0.04, n, 0.12)
            if hit[0] is not None and capn[hit[2]].dot(n) < 0 and inner[hit[2]]:
                d = (hit[3] - 0.04) * 1000
                vals.append(d)
                if d < 80: cols[v.index, :3] = next(b[2] for b in BANDS if b[0] <= d < b[1])
    col.data.foreach_set("color", cols.ravel())
    log("fit map: %d skin points under the cap, min %.1f mm" % (len(vals), min(vals) if vals else float("nan")))
    m, nt, b = principled("fitskin")
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "fit"
    nt.links.new(at.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.8
    nt.links.new(at.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.25
    me.materials.clear(); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    gm, nt, b = principled("ghost")
    b.inputs["Base Color"].default_value = (0.2, 0.3, 0.4, 1); b.inputs["Alpha"].default_value = 0.12; b.inputs["Roughness"].default_value = 0.4
    cap = D0["shoulder_cap"]; cap.data.materials.clear(); cap.data.materials.append(gm)
    capc = Vector(cc_w[inner].mean(0))
    bdrop.inputs[0].default_value = (0.93, 0.93, 0.94, 1)
    scene.view_settings.view_transform = "Standard"; scene.view_settings.exposure = -1.2
    amb.inputs[1].default_value = 0.9                               # even light only: the colours are the data
    halves = []
    for k, view in enumerate(((-0.75, -1.0, 0.75), (-0.75, 1.0, 0.75))):
        studio(view)
        for l in lights: l.data.energy *= 0.12
        f = -Vector(view).normalized()
        cam.data.lens = 60
        cam.location = capc - f * 0.75
        cam.rotation_euler = f.to_track_quat("-Z", "Y").to_euler()
        scene.render.resolution_x, scene.render.resolution_y = 1000, 1100
        scene.cycles.samples = min(SAMPLES, 64)
        path = os.path.join(out_dir, "_fit%d.png" % k)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        halves.append(bpy.data.images.load(path))
    # legend: swatches and labels in front of an orthographic camera, rendered as a strip
    for o in scene.objects: o.hide_render = True
    lcol = bpy.data.collections.new("legend"); scene.collection.children.link(lcol)
    def flat(rgb):
        m, nt, b = principled("flat"); b.inputs["Base Color"].default_value = (*rgb, 1)
        b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = 1.0
        return m
    lc = Vector((50, 50, 50))                                       # far from everything
    def label(txt, x, y, size, rgb=(0.1, 0.1, 0.12)):
        cu = bpy.data.curves.new("t", "FONT"); cu.body = txt; cu.size = size
        o = bpy.data.objects.new("t", cu); lcol.objects.link(o); o.location = lc + Vector((x, y, 0)); cu.materials.append(flat(rgb))
    for i, bnd in enumerate(BANDS):
        x, y = -9.6 + (i % 3) * 6.6, 0.15 - (i // 3) * 0.75
        bpy.ops.mesh.primitive_plane_add(size=0.45, location=lc + Vector((x, y + 0.15, 0)))
        sw = bpy.context.object; sw.users_collection[0].objects.unlink(sw); lcol.objects.link(sw); sw.data.materials.append(flat(bnd[2]))
        label(bnd[3], x + 0.4, y, 0.3)
    label("Skin under the shoulder cap (translucent), coloured by its distance to the cap's inner face along the skin normal.", -9.8, 1.55, 0.32)
    label("%s.  Grey: no inner face within 80 mm.  Left: from the front, right and above.  Right: from the back, right and above." % CAP_LABEL, -9.8, 1.0, 0.255)
    for o in lcol.objects: o.hide_render = False
    cam.data.type = "ORTHO"; cam.data.ortho_scale = 20.4; cam.data.sensor_fit = "HORIZONTAL"
    cam.location = lc + Vector((0, 0.55, 10)); cam.rotation_euler = (0, 0, 0)
    scene.render.resolution_x, scene.render.resolution_y = 2000, 260
    bdrop.inputs[0].default_value = (1, 1, 1, 1)
    scene.render.filepath = os.path.join(out_dir, "_legend.png"); scene.cycles.samples = 8
    bpy.ops.render.render(write_still=True)
    leg = bpy.data.images.load(os.path.join(out_dir, "_legend.png"))
    W, H, LH = 2000, 1100, 260
    px = np.ones((H + LH, W, 4), np.float32)
    for k, im in enumerate(halves):
        px[LH:, k * 1000:(k + 1) * 1000] = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)
    px[:LH] = np.array(leg.pixels[:], np.float32).reshape(LH, W, 4)
    px[..., 3] = 1
    out = bpy.data.images.new("fitmap", W, H + LH, alpha=False)
    out.pixels = px.ravel()
    out.filepath_raw = os.path.join(out_dir, "pechand-shoulder-person-fit%s.png" % FIT_TAG)
    out.file_format = "PNG"; out.save()
    if not os.environ.get("KEEP"):
        for f in ("_fit0.png", "_fit1.png", "_legend.png"): os.remove(os.path.join(out_dir, f))
    log("fit map written")
log("done")
