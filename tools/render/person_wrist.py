# pechand-version: 0.64.0 (2026-12-09)
"""PEC HAND 2.0, wrist variant, on a generated person (MakeHuman / MPFB), for illustration only.

Usage:
    tools/render/export_scene.sh <scene> --v2-wrist           (PEC HAND 2.0, defaults: wrist variant,
                                                               body-powered tensioner, joint_type = "flex")
    blender -b -P tools/render/person_wrist.py -- <scene> <out_dir> [front close fitonly]
Writes <out_dir>/pechand-wrist-person-{front,close}.png (1600 x 2000, Cycles) and the fit numbers to
FIT_JSON (default <scene>/../person-wrist-fit.json). Environment: SAMPLES (default 256), PCT
(resolution percent), POSE (frame index of the pose sweep, default 10 = pose 0.25), STATURE (mm,
default 1700), MACRO (MPFB macro overrides on top of the default body; the images use none).

Dependency: the MPFB extension (MakeHuman for Blender, enabled; imported as `bl_ext.blender_org.mpfb`).
Only its base mesh, macro targets and "default" rig are used; skin, clothes and straps are built here.

The person: a male body, MPFB macro gender = 1 with the other macros at their MPFB defaults, scaled
uniformly to STATURE, left arm hanging, right elbow flexed with
the forearm held forward, between neutral and pronation (back of the hand turned outwards and up, the
thumb on top). The anatomy assumed
is the one of the wrist variant: an absent right hand at transcarpal level with a mobile wrist; the
forearm is the person's own. The right hand is removed by the rig's bone weights (wrist, metacarpal and
finger bones) and the opening closed by rings that bulge distally into a rounded residual end, which
then follows the device's wrist flexion (it lies inside the palm shell). The MPFB forearm is the
generated one: it is not the forearm that forearm_sections describes.

Placement: the device is never scaled. Its wrist hinge axis (gauntlet frame origin, local Y) is put on
the MPFB wrist joint (head of wrist.R), the gauntlet's X axis along the forearm (wrist joint minus the
head of lowerarm01.R) and its Y axis on the thumb side. The device is then shifted across the forearm
(the hinge stays on the joint's plane across the arm): sideways until the radial and ulnar inner walls
come equally close to the skin, and dorsally until the closest point of the crown (the roof of the
shell) is the liner allowance pad_t from the skin, as if the straps pull the shell onto the liner.
Fit numbers: signed distance from the centres of the gauntlet's inner faces to the nearest skin point
(+ gap, - shell inside the skin), area-weighted, per region (crown, radial wall, ulnar wall); the
design value is pad_t (a liner). A geometric comparison with one generated body; not a fitting.
Colours, lights, clothes and the straps are presentation choices; the straps (through the gauntlet's
strap slots) and their path are not part of the model.
"""
import bpy, bmesh, importlib, json, math, os, sys, time
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index("--") + 1:]
scene_dir, out_dir = args[:2]
views = args[2:] or ["front", "close"]
MACRO = {"gender": 1.0}                                            # the default body is male
MACRO.update({k: float(v) for k, v in (x.split("=") for x in os.environ.get("MACRO", "").split(",") if x)})
STATURE = float(os.environ.get("STATURE", 1700)) / 1000
SAMPLES = int(os.environ.get("SAMPLES", 256))
POSE = int(os.environ.get("POSE", 10))
FIT_JSON = os.environ.get("FIT_JSON", os.path.join(os.path.dirname(os.path.abspath(scene_dir.rstrip("/"))), "person-wrist-fit.json"))
T0 = time.time()
def log(*a): print("[person_wrist %6.1fs]" % (time.time() - T0), *a, flush=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
def upd(): bpy.context.view_layer.update()

FR = json.load(open(os.path.join(scene_dir, "frames.json")))
F = FR[POSE]
GF = json.load(open(os.path.join(scene_dir, "gauntlet.json")))
PAD = GF["pad_t"]                                                   # mm
DIGITS = ["index", "middle", "ring", "little", "thumb"]

# ---------------------------------------------------------------------------------------------
# Materials (as tools/render/person.py)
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
    "dark": plastic("dark", (58, 60, 64)),
    "tpu_skin": plastic("tpu_skin", (226, 178, 150), 0.75),   # the palm cover: TPU in a skin tone
    "accent": plastic("accent", (238, 200, 62)),
    "rubber": simple("rubber", (34, 35, 38), 0.8),
    "tendon": simple("tendon", (196, 30, 34), 0.55),
    "steel": simple("steel", (200, 202, 206), 0.32, 1.0),
}

def dev_mat(part):
    if part == "tendon": return MAT["tendon"]
    if part == "act_cover": return MAT["dark"]
    if part == "act_sliders": return MAT["accent"]
    if "pin" in part: return MAT["steel"]
    if part.endswith("_pad"): return MAT["rubber"]
    if part == "gauntlet": return MAT["shell"]
    if part == "palm_cover": return MAT["tpu_skin"]
    return MAT["hand"]

def frame_of(part):
    if part == "thumb_shoe": return ("shoe", 0)   # 2.0 opposition rail: frames.json "shoe"
    for i, d in enumerate(DIGITS):
        if part == d + "_prox": return ("prox", i)
        if part in (d + "_dist", d + "_pad"): return ("dist", i)
    if part in ("gauntlet", "act_sliders", "act_cover"): return ("gauntlet", 0)
    return ("palm", 0)

# ---------------------------------------------------------------------------------------------
# Person, posed by the MPFB rig and baked
ZS = STATURE / 1.7
HAND_BONES = ("wrist", "metacarpal", "finger")
def bone_kind(n):
    return n.split(".")[0].rstrip("0123456789-")

def build_person():
    hs = importlib.import_module("bl_ext.blender_org.mpfb.services.humanservice").HumanService
    ts = importlib.import_module("bl_ext.blender_org.mpfb.services.targetservice").TargetService
    macro = ts.get_default_macro_info_dict(); macro.update(MACRO)
    h = hs.create_human(macro_detail_dict=macro)
    r = hs.add_builtin_rig(h, "default")
    upd()
    P = r.pose.bones
    def aim(n, d):
        upd(); pb = P[n]; M = pb.matrix.copy()
        R = M.to_3x3().col[1].normalized().rotation_difference(Vector(d).normalized()).to_matrix().to_4x4()
        T = Matrix.Translation(M.translation); pb.matrix = T @ R @ T.inverted() @ M
    def twist(n, axis, a):
        upd(); pb = P[n]; M = pb.matrix.copy()
        T = Matrix.Translation(M.translation); pb.matrix = T @ Matrix.Rotation(a, 4, axis) @ T.inverted() @ M
    # left arm hanging beside the body, palm towards the thigh; legs closer (as person.py)
    for n in ("upperarm01.L", "upperarm02.L"): aim(n, (0.12, 0.02, -1))
    for n in ("lowerarm01.L", "lowerarm02.L"): aim(n, (0.05, -0.15, -1))
    aim("wrist.L", (0.03, -0.12, -1))
    for s in ("L", "R"):
        k = 1 if s == "L" else -1
        for n in ("upperleg01.", "upperleg02."): aim(n + s, (k * 0.035, 0.0, -1))
        for n in ("lowerleg01.", "lowerleg02."): aim(n + s, (k * 0.01, 0.03, -1))
    # right arm: upper arm slightly forward and out, elbow flexed, forearm forward and a little inwards
    UA, FA = (-0.12, -0.08, -1), (0.30, -1, 0.10)
    for n in ("upperarm01.R", "upperarm02.R"): aim(n, UA)
    for n in ("lowerarm01.R", "lowerarm02.R", "wrist.R"): aim(n, FA)
    upd()
    # forearm rotation: back of the hand outwards and up, thumb on top. The thumb side is measured
    # on the mesh (thumb bones) and the forearm twisted, half on each forearm bone.
    thumb_g = {g.index for g in h.vertex_groups if g.name.startswith(("finger1-", "metacarpal1")) and g.name.endswith(".R")}
    for it in range(3):
        upd()
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(h.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        pts = [h.matrix_world @ v.co for v in me.vertices if sum(e.weight for e in v.groups if e.group in thumb_g) > 0.5]
        bpy.data.meshes.remove(me)
        th = sum(pts, Vector()) / len(pts)
        wh, lh = r.matrix_world @ P["wrist.R"].head, r.matrix_world @ P["lowerarm01.R"].head
        X = (wh - lh).normalized()
        rad = th - wh; rad = (rad - X * rad.dot(X)).normalized()
        Zd = Vector((-0.8, 0.0, 0.6)); Zd = (Zd - X * Zd.dot(X)).normalized()     # back of the hand: lateral (-X) and up
        Yd = Zd.cross(X)
        a = math.atan2(X.dot(rad.cross(Yd)), rad.dot(Yd))
        log("forearm twist step %d: %.1f deg" % (it, math.degrees(a)))
        if abs(a) < math.radians(1): break
        twist("lowerarm01.R", X, a / 2); twist("lowerarm02.R", X, a / 2)
    upd()
    J = {n: (r.matrix_world @ P[n].head).copy() for n in ("wrist.R", "lowerarm01.R", "upperarm01.R", "upperarm01.L", "lowerarm01.L")}
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(h.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    body = bpy.data.objects.new("person", me); scene.collection.objects.link(body)
    for vg in h.vertex_groups: body.vertex_groups.new(name=vg.name)
    body.matrix_world = h.matrix_world.copy()
    bpy.data.objects.remove(h, do_unlink=True); bpy.data.objects.remove(r, do_unlink=True)
    v = np.array([x.co[:] for x in me.vertices])
    s = STATURE / (v[:, 2].max() - v[:, 2].min())
    me.transform(Matrix.Scale(s, 4))
    J = {k: p * s for k, p in J.items()}
    log("MPFB stature %.1f mm, scale %.4f" % ((v[:, 2].max() - v[:, 2].min()) * 1000, s))
    return body, s, J, th * s

person, body_scale, J, thumb_c = build_person()
upd()

# forearm frame: origin on the wrist joint, X distal along the forearm, Y radial, Z dorsal (Z = X x Y)
WJ = J["wrist.R"]
GX = (WJ - J["lowerarm01.R"]).normalized()
GY = thumb_c - WJ; GY = (GY - GX * GY.dot(GX)).normalized()
GZ = GX.cross(GY)
def frame(dy=0.0, dz=0.0):
    """Gauntlet frame (model mm) -> world (m), with the device shifted by dy, dz (mm) across the forearm."""
    o = WJ + (GY * dy + GZ * dz) * 0.001
    return Matrix(((GX.x, GY.x, GZ.x, o.x), (GX.y, GY.y, GZ.y, o.y), (GX.z, GY.z, GZ.z, o.z), (0, 0, 0, 1))) @ Matrix.Scale(0.001, 4)

# ---------------------------------------------------------------------------------------------
# Remove the right hand by the bone weights, close the opening with a rounded residual end
def residual_end():
    me = person.data
    names = {g.index: g.name for g in person.vertex_groups}
    hand = lambda n: n.endswith(".R") and bone_kind(n) in HAND_BONES
    hw = np.array([sum(e.weight for e in vx.groups if hand(names[e.group])) for vx in me.vertices])
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(hw > 0.5)[0]], context="VERTS")
    bnd = [e for e in bm.edges if e.is_boundary and (e.verts[0].co - WJ).length < 0.09]
    nxt = {}
    for e in bnd:
        for v0, v1 in ((e.verts[0], e.verts[1]), (e.verts[1], e.verts[0])): nxt.setdefault(v0, []).append(v1)
    loop, prev = [bnd[0].verts[0]], None
    while True:
        cur = loop[-1]
        step = [v for v in nxt[cur] if v is not prev][0]
        if step is loop[0]: break
        prev = cur; loop.append(step)
    Pl = [v.co.copy() for v in loop]
    c = sum(Pl, Vector()) / len(Pl)
    rad = sum((p - c).length for p in Pl) / len(Pl)
    K, H = 8, 0.75 * rad
    rings = [loop]
    for k in range(1, K):
        t = k / K
        rings.append([bm.verts.new(p.lerp(c, t) + GX * H * math.sin(t * math.pi / 2)) for p in Pl])
    tip = bm.verts.new(c + GX * H)
    fill = []
    for k in range(K - 1):
        a0, a1 = rings[k], rings[k + 1]
        for i in range(len(Pl)):
            j = (i + 1) % len(Pl)
            fill.append(bm.faces.new((a0[j], a0[i], a1[i], a1[j])))
    for i in range(len(Pl)):
        fill.append(bm.faces.new((rings[-1][(i + 1) % len(Pl)], rings[-1][i], tip)))
    bmesh.ops.recalc_face_normals(bm, faces=fill)
    # smooth the closure only (smoothing the forearm itself would shrink it)
    dome = [v for ring in rings[1:] for v in ring] + [tip]
    for it in range(10):
        bmesh.ops.smooth_vert(bm, verts=dome, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update(); bm.to_mesh(me); bm.free()
    cut = (c - WJ).dot(GX) * 1000
    log("hand removed: opening %d vertices, radius %.0f mm, centre %.1f mm from the wrist joint along the forearm, end %.1f mm"
        % (len(Pl), rad * 1000, cut, cut + H * 1000))
    return {"opening_radius_mm": round(rad * 1000, 1), "opening_centre_from_wrist_joint_mm": round(cut, 1),
            "residual_end_from_wrist_joint_mm": round(cut + H * 1000, 1)}
residual = residual_end()
m = person.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = 2
for p in person.data.polygons: p.use_smooth = True
person.data.materials.append(MAT["skin"])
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

def signed_dist(bvh, pts):
    out = np.empty(len(pts))
    for k, p in enumerate(pts):
        loc, nrm, idx, d = bvh.find_nearest(Vector(p))
        out[k] = d if (Vector(p) - loc).dot(nrm) >= 0 else -d
    return out

# ---------------------------------------------------------------------------------------------
# Gauntlet inner faces (gauntlet frame, mm): faces that look towards the limb axis, inside the limb
# section grown by pad_t + half the shell, between the hinge arms and the proximal brim
def sstep(t): c = min(1, max(0, t)); return c * c * (3 - 2 * c)
S = GF["sections"]
def fsec(d):
    if d <= S[0][0]: return S[0][1:]
    if d >= S[-1][0]: return S[-1][1:]
    k = max(j for j in range(len(S) - 1) if d >= S[j][0])
    t = sstep((d - S[k][0]) / (S[k + 1][0] - S[k][0]))
    return [a + (b - a) * t for a, b in zip(S[k][1:], S[k + 1][1:])]
def read_stl(path):
    bpy.ops.wm.stl_import(filepath=path); o = bpy.context.selected_objects[0]
    return o
g_obj = read_stl(os.path.join(scene_dir, "gauntlet.stl"))
gV = np.array([v.co[:] for v in g_obj.data.vertices]); g_obj.data.calc_loop_triangles()
gT = np.array([t.vertices[:] for t in g_obj.data.loop_triangles])
bpy.data.objects.remove(g_obj, do_unlink=True)
a_, b_, c_ = gV[gT[:, 0]], gV[gT[:, 1]], gV[gT[:, 2]]
gn = np.cross(b_ - a_, c_ - a_); ga = np.linalg.norm(gn, axis=1) / 2; gn = gn / np.maximum(2 * ga, 1e-12)[:, None]
gc = (a_ + b_ + c_) / 3
inner = np.zeros(len(gc), bool)
for k, (p, n) in enumerate(zip(gc, gn)):
    d = -p[0]
    if not (GF["g_d0"] < d < GF["g_d1"] - 3) or p[2] < GF["g_zcut"] + 0.5: continue
    w, t, e = fsec(d)
    q = (abs(p[1]) / (w / 2 + PAD + 1.5)) ** e + (abs(p[2]) / (t / 2 + PAD + 1.5)) ** e
    r = np.array([0, p[1], p[2]]); rn = np.linalg.norm(r)
    inner[k] = q <= 1 and rn > 0 and n @ r < -0.5 * rn
region = np.where(np.abs(gn[:, 2]) >= np.abs(gn[:, 1]), "crown", np.where(gc[:, 1] > 0, "radial wall", "ulnar wall"))
region[~inner] = ""
log("gauntlet inner faces: %d of %d, %.0f cm2" % (inner.sum(), len(gc), ga[inner].sum() / 100))

# ---------------------------------------------------------------------------------------------
# Placement: shift the device across the forearm (equivalently, move the body against it)
bvh = BVHTree.FromPolygons(*[[tuple(x) for x in a] for a in mesh_arrays(person)])
def sd(sel, dy, dz):                     # mm
    M = frame(dy, dz)
    return signed_dist(bvh, [M @ Vector(p) for p in gc[sel]]) * 1000
def bisect(f, lo, hi):                   # f(lo) >= 0 > f(hi), or the other way round
    flo = f(lo)
    for it in range(26):
        mid = (lo + hi) / 2
        if (f(mid) >= 0) == (flo >= 0): lo = mid
        else: hi = mid
    return (lo + hi) / 2
crown, radw, ulnw = inner & (region == "crown"), inner & (region == "radial wall"), inner & (region == "ulnar wall")
def report(dy, dz):
    d_all = sd(inner, dy, dz)
    fit = {}
    for reg in ("crown", "radial wall", "ulnar wall", "all inner faces"):
        sel = (region == reg)[inner] if reg != "all inner faces" else np.ones(inner.sum(), bool)
        d, w = d_all[sel], ga[inner][sel]
        o = np.argsort(d); cw = np.cumsum(w[o]) / w.sum()
        pct = lambda q: float(d[o][min(len(d) - 1, np.searchsorted(cw, q))])
        fit[reg] = {"area_cm2": round(float(w.sum()) / 100, 1), "min_mm": round(float(d.min()), 1), "p10_mm": round(pct(0.1), 1),
                    "median_mm": round(pct(0.5), 1), "p90_mm": round(pct(0.9), 1), "max_mm": round(float(d.max()), 1),
                    "area_under_pad_t_pct": round(100 * float(w[d < PAD].sum() / w.sum()), 1),
                    "area_shell_inside_skin_pct": round(100 * float(w[d < 0].sum() / w.sum()), 1)}
    return fit
fit0 = report(0, 0)
log("as placed on the wrist joint:", json.dumps(fit0["all inner faces"]))
dy = dz = 0.0
for rnd in range(3):
    dy = bisect(lambda y: sd(radw, y, dz).min() - sd(ulnw, y, dz).min(), -20, 20)
    dz = bisect(lambda z: sd(crown, dy, z).min() - PAD, -20, 20)
log("device shifted across the forearm by dy %.1f mm (radial), dz %.1f mm (dorsal)" % (dy, dz))
fit = report(dy, dz)
# the generated forearm at the stations of forearm_sections: width (radial-ulnar) and thickness
# (dorsal-palmar) of the skin, measured by rays across the forearm in the gauntlet frame
def skin_extent(x, axis):
    o, d = Vector((x, 0, 0)), Vector((0, 1, 0) if axis == "y" else (0, 0, 1))
    ends = []
    for sgn in (1, -1):
        h = bvh.ray_cast(G @ (o + d * sgn * 80), (G.to_3x3() @ (d * -sgn)).normalized(), 0.2)
        ends.append((Gi_world_fit @ h[0]).y if axis == "y" else (Gi_world_fit @ h[0]).z)
    return round(ends[0] - ends[1], 1)
G = frame(dy, dz); Gi_world_fit = G.inverted()
mpfb_sections = [[s_[0], skin_extent(-s_[0], "y"), skin_extent(-s_[0], "z")] for s_ in S]
log("generated forearm [distance from the hinge, width, thickness] mm:", mpfb_sections, " model forearm_sections:", [s_[:3] for s_ in S])
for k, v in fit.items(): log(k, json.dumps(v))
G = frame(dy, dz)

# ---------------------------------------------------------------------------------------------
# Residual end follows the wrist flexion of the pose (rotation about the hinge axis, blended in
# from 8 mm proximal to 6 mm distal of it); it lies inside the palm shell
wdeg = F["wrist_deg"]
Gi_world = G.inverted()
for v in person.data.vertices:
    p = Gi_world @ (person.matrix_world @ v.co)                      # gauntlet frame, mm
    wgt = sstep((p.x + 8) / 14)
    if wgt > 0:
        v.co = person.matrix_world.inverted() @ (G @ (Matrix.Rotation(math.radians(wdeg * wgt), 4, "Y") @ p))
person.data.update(); upd()

# ---------------------------------------------------------------------------------------------
# Device
dev = bpy.data.collections.new("device"); scene.collection.children.link(dev)
Gp = Matrix(F["gauntlet"]).inverted()                                # palm frame -> gauntlet frame
D = {}
for fn in sorted(os.listdir(scene_dir)):
    if not fn.endswith(".stl"): continue
    part = fn[:-4]
    o = read_stl(os.path.join(scene_dir, fn))
    for c in o.users_collection: c.objects.unlink(o)
    dev.objects.link(o); o.name = part
    o.data.materials.append(dev_mat(part))
    kind, i = frame_of(part)
    M = {"palm": Matrix.Identity(4), "gauntlet": Matrix(F["gauntlet"])}.get(kind) or Matrix(F[kind][i])
    o.matrix_world = G @ Gp @ M
    o.data.set_sharp_from_angle(angle=math.radians(35))
    D[part] = o
for i, pts in enumerate(F["tendons"]):
    cu = bpy.data.curves.new("tendon_%d" % i, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", 0.5 * F["tendon_d"] * 0.001, 3, True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for q, p in zip(sp.points, pts): q.co = (*(G @ Gp @ Vector(p)), 1)
    cu.materials.append(MAT["tendon"])
    o = bpy.data.objects.new("tendon_%d" % i, cu); dev.objects.link(o)
upd()

# the residual end must stay covered: rays from its skin outwards along the normal must hit the device
DV = {n: mesh_arrays(o) for n, o in D.items() if n in ("palm", "palm_cover", "gauntlet")}
dvb = BVHTree.FromPolygons(*[[tuple(x) for x in a] for a in (
    np.concatenate([v for v, t in DV.values()]),
    np.concatenate([t + sum(len(DV[m][0]) for m in list(DV)[:k]) for k, (v, t) in enumerate(DV.values())]))])
dg = bpy.context.evaluated_depsgraph_get(); pe = person.evaluated_get(dg); pm = pe.to_mesh()
end_pts = unc = 0
for v in pm.vertices:
    p = person.matrix_world @ v.co
    if (Gi_world @ p).x > 7:                                          # distal of the palm shell's start (palm_x0)
        end_pts += 1
        n = (person.matrix_world.to_3x3() @ v.normal).normalized()
        if dvb.ray_cast(p + n * 0.0002, n, 0.08)[0] is None: unc += 1
pe.to_mesh_clear()
residual.update({"skin_points_7mm_or_more_distal_of_hinge": end_pts, "of_them_not_covered_by_palm_or_cover": unc})
log("residual end:", residual)

out = {"anatomy": "MPFB macros %s over the defaults, stature %.0f mm; right hand removed at the wrist (transcarpal level assumed by the model)" % (MACRO, STATURE * 1000),
       "pose": F["pose"], "wrist_flexion_deg": round(wdeg, 1),
       "placement": {"hinge_axis_on": "MPFB wrist joint (head of wrist.R)", "device_shift_radial_mm": round(dy, 1), "device_shift_dorsal_mm": round(dz, 1),
                     "rule": "radial and ulnar inner walls equally close to the skin; closest point of the crown pad_t from the skin"},
       "design_gap_pad_t_mm": PAD, "forearm_sections_model": [s_[:3] for s_ in S], "forearm_generated_width_thickness_mm": mpfb_sections, "fit_signed_distance_inner_face_to_skin_mm": fit, "as_placed_on_wrist_joint": fit0, "residual_end": residual,
       "body_scale": round(body_scale, 4)}
json.dump(out, open(FIT_JSON, "w"), indent=1)
log("fit numbers written to", FIT_JSON)
if views == ["fitonly"]: sys.exit(0)

# ---------------------------------------------------------------------------------------------
# Clothes: a short-sleeved T-shirt and trousers cut from the body surface (as person.py's garments,
# with sleeves: upper-arm vertices up to SLEEVE of the way from the shoulder joint to the elbow)
gidx = {g.name: g.index for g in person.vertex_groups}
UPPER = {s: {gidx[n] for n in gidx if n.endswith("." + s) and n.startswith(("upperarm", "shoulder01"))} for s in "LR"}
LOWER = {gidx[n] for n in gidx if n.endswith((".L", ".R")) and n.startswith(("lowerarm", "wrist", "finger", "metacarpal"))}
ARMS = UPPER["L"] | UPPER["R"] | LOWER
SLEEVE = 0.42
def sleeve_t(co, s):
    a, b = J["upperarm01." + s], J["lowerarm01." + s]
    return (co - a).dot(b - a) / (b - a).length_squared
def arm_r(co, s):                       # distance from the upper arm's axis
    a, b = J["upperarm01." + s], J["lowerarm01." + s]
    return (co - a - (b - a) * sleeve_t(co, s)).length
def garment(name, keep, cuts, gap, thick, mat):
    me = person.data.copy(); o = bpy.data.objects.new(name, me); scene.collection.objects.link(o)
    o.matrix_world = person.matrix_world.copy()
    bm = bmesh.new(); bm.from_mesh(me)
    dl = bm.verts.layers.deform.active
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not any(keep(v.co, {}) for v in f.verts)], context="FACES")
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context="FACES")
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    for z, below in cuts:
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, z * ZS), plane_no=(0, 0, 1), clear_inner=below, clear_outer=not below)
    # faces outside the garment; small islands of them (holes where a rule catches a few vertices of
    # the trunk, e.g. mixed arm weights on the chest) are kept, so the cloth has no holes
    drop = {f for f in bm.faces if not all(keep(v.co, dict(v[dl].items())) for v in f.verts)}
    seen = set()
    for f0 in list(drop):
        if f0 in seen: continue
        stack, isl = [f0], []
        seen.add(f0)
        while stack:
            f = stack.pop(); isl.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g in drop and g not in seen: seen.add(g); stack.append(g)
        if len(isl) < 400: drop.difference_update(isl)
    bmesh.ops.delete(bm, geom=list(drop), context="FACES")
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
    bv = [v for v in bm.verts if v.is_boundary and all(abs(v.co.z - z * ZS) > 0.002 for z, _ in cuts)]
    nb = {v: [e.other_vert(v) for e in v.link_edges if e.is_boundary] for v in bv}
    for it in range(40):
        new = {v: v.co * 0.5 + (nb[v][0].co + nb[v][1].co) * 0.25 for v in bv if len(nb[v]) == 2}
        for v, c in new.items(): v.co = c
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    for mo in list(o.modifiers): o.modifiers.remove(mo)
    m = o.modifiers.new("weld", "WELD"); m.merge_threshold = 0.0005     # degenerate faces of the generated mesh
    m = o.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = 2
    m = o.modifiers.new("off", "DISPLACE"); m.direction = "NORMAL"; m.mid_level = 0; m.strength = gap
    m = o.modifiers.new("smooth", "SMOOTH"); m.factor = 0.5; m.iterations = 4
    m = o.modifiers.new("thick", "SOLIDIFY"); m.thickness = thick; m.offset = 1; m.use_rim = True
    me.materials.clear(); me.materials.append(mat)
    return o
def wsum(w, groups): return sum(x for g, x in w.items() if g in groups)
def top_keep(co, w):
    x, y, z = co.x, co.y, co.z / ZS
    if z < 0.90 or z > 1.52 - 0.4 * max(0, y): return False
    if wsum(w, LOWER) > 0.25: return False
    for s in "LR":
        if wsum(w, UPPER[s]) > 0.3 and sleeve_t(co, s) > SLEEVE and arm_r(co, s) < 0.065: return False
    return (x / 0.072) ** 2 + ((y + 0.03) / 0.115) ** 2 + ((z - 1.505) / 0.105) ** 2 > 1   # scoop neck
def trousers_keep(co, w):
    z = co.z / ZS
    return 0.08 < z < 1.0 and wsum(w, ARMS) < 0.3
top = garment("top", top_keep, [(0.925, True)], 0.004, 0.0012, MAT["top"])
trousers = garment("trousers", trousers_keep, [(0.975, False), (0.10, True)], 0.0025, 0.0014, MAT["trousers"])
log("clothes", len(top.data.polygons), len(trousers.data.polygons))

# ---------------------------------------------------------------------------------------------
# Straps (illustration: the straps are not designed in the model). Plain webbing, a little narrower
# than the slots (strap_w x strap_t), through the slot in each side wall of the gauntlet at both strap
# stations, round the palmar side of the forearm on the skin; on the outside of each wall a short tail
# rises from the slot (its fastening is not drawn).
STRAP_W, STRAP_T = (GF["strap_w"] - 2) * 0.001, 1.8 * 0.001
gb = BVHTree.FromPolygons([tuple(G @ Vector(p)) for p in gV], [tuple(t) for t in gT])
bvh = BVHTree.FromPolygons(*[[tuple(x) for x in a] for a in mesh_arrays(person)])
zs = GF["g_zcut"] + 5 + GF["strap_t"] / 2                          # middle of the slots, gauntlet frame mm
def strap(xs):
    def wall(side, z, outer):                                     # a point on a side wall, gauntlet frame mm
        if outer:
            hit = gb.ray_cast(G @ Vector((xs - GF["strap_w"] / 2 - 3, side * 200, z)), (GY * -side), 1.0)
        else:
            hit = gb.ray_cast(G @ Vector((xs - GF["strap_w"] / 2 - 3, 0, z)), (GY * side), 1.0)
        q = Gi_world @ hit[0]
        return Vector((xs, q.y + side * (1 if outer else -1) * (STRAP_T * 500 + 0.3), z))
    # skin centre of this section: the middle of the skin hits along Y and Z
    def skin(o, d):
        h = bvh.ray_cast(G @ (o + d * 70), (G.to_3x3() @ -d).normalized(), 0.2)
        return Gi_world @ h[0], h[1]
    pts = []
    for z in np.linspace(zs + 24, zs, 6): pts.append(wall(1, z, True))      # radial tail, down to the slot
    pts.append(wall(1, zs, False))                                           # through the radial slot
    ctr = Vector((xs, 0, zs - 8))
    ang0 = math.atan2(pts[-1].z - ctr.z, pts[-1].y - ctr.y)
    pu = wall(-1, zs, False)
    ang1 = math.atan2(pu.z - ctr.z, pu.y - ctr.y)
    if ang1 > ang0: ang1 -= 2 * math.pi                                       # round the palmar side (-Z)
    N = 40
    for k in range(1, N):
        a = ang0 + (ang1 - ang0) * k / N
        d = Vector((0, math.cos(a), math.sin(a)))
        p, n = skin(ctr, d)
        pts.append(p + Gi_world.to_3x3().normalized() @ n * (STRAP_T * 500 + 0.6))
    pts.append(pu)
    for z in np.linspace(zs, zs + 24, 6): pts.append(wall(-1, z, True))      # ulnar tail
    P = [G @ p for p in pts]
    for it in range(4):                                                      # ease the bends at the slots
        P = [P[0]] + [(P[i - 1] + 2 * P[i] + P[i + 1]) / 4 for i in range(1, len(P) - 1)] + [P[-1]]
    me = bpy.data.meshes.new("strap"); verts, faces = [], []
    wv = GX * STRAP_W / 2
    for i, p in enumerate(P):
        verts += [p - wv, p + wv]
        if i: faces.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    me.from_pydata([v[:] for v in verts], [], faces)
    o = bpy.data.objects.new("strap", me); scene.collection.objects.link(o)
    for f in me.polygons: f.use_smooth = True
    m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = STRAP_T; m.offset = 0; m.use_even_offset = True
    m = o.modifiers.new("b", "BEVEL"); m.width = 0.0004; m.segments = 2
    me.materials.append(MAT["strap"])
    return o
straps = [strap(x) for x in GF["strap_x"]]

# ---------------------------------------------------------------------------------------------
# Studio: neutral backdrop (camera rays only), soft ambient, three large area lights (as person.py)
world_ = bpy.data.worlds.new("studio"); world_.use_nodes = True; scene.world = world_
nt = world_.node_tree
lp = nt.nodes.new("ShaderNodeLightPath")
amb = nt.nodes.new("ShaderNodeBackground"); amb.inputs[0].default_value = (0.8, 0.82, 0.85, 1); amb.inputs[1].default_value = 0.18
bdrop = nt.nodes.new("ShaderNodeBackground"); bdrop.inputs[0].default_value = (0.42, 0.43, 0.45, 1); bdrop.inputs[1].default_value = 1.0
mx = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); nt.links.new(amb.outputs[0], mx.inputs[1]); nt.links.new(bdrop.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], nt.nodes["World Output"].inputs[0])

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scene.collection.objects.link(cam); scene.camera = cam
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
lights = []
def studio(view, c, dist=2.6):
    """Key from the camera's left and above, fill from its right, rim from behind."""
    for l in lights: bpy.data.objects.remove(l, do_unlink=True)
    lights.clear()
    f = Vector(view).normalized(); f.z = 0; f.normalize()
    side = f.cross(Vector((0, 0, 1)))
    for d, h, e, size in ((f - 0.9 * side, 1.3, 620, 1.6), (f + 1.1 * side, 0.6, 170, 2.2), (-f + 0.4 * side, 1.6, 420, 1.0)):
        l = bpy.data.objects.new("light", bpy.data.lights.new("light", "AREA")); scene.collection.objects.link(l)
        l.data.energy, l.data.size = e * (dist / 2.6) ** 2, size * dist / 2.6
        l.location = c + d.normalized() * dist + Vector((0, 0, h * dist / 2.6))
        l.rotation_euler = (c - l.location).to_track_quat("-Z", "Y").to_euler()
        lights.append(l)

def aim_cam(view, pts, lens, margin=1.08, shift=(0, 0)):
    """Camera along view (from the subject), framing the points pts (world) in 1600 x 2000."""
    f = -Vector(view).normalized()
    rt = f.cross(Vector((0, 0, 1))).normalized(); up = rt.cross(f)
    P = np.array([p[:] for p in pts])
    u, v, w = P @ np.array(rt[:]), P @ np.array(up[:]), P @ np.array(f[:])
    tgt = rt * ((u.min() + u.max()) / 2 + shift[0]) + up * ((v.min() + v.max()) / 2 + shift[1]) + f * float(np.median(w))
    hv, hu = (v.max() - v.min()) / 2 * margin, (u.max() - u.min()) / 2 * margin
    dist = max(hv / (12 / lens), hu / (9.6 / lens)) + (w.max() - w.min()) / 2
    cam.data.lens = lens
    cam.location = tgt - f * dist
    cam.rotation_euler = f.to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = 1600, 2000
    return tgt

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

def shoot(tag):
    t = time.time()
    path = os.path.join(out_dir, "pechand-wrist-person-%s.png" % tag)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    log("rendered", path, "%.0f s" % (time.time() - t))

os.makedirs(out_dir, exist_ok=True)
devpts = [o.matrix_world @ Vector(c) for o in D.values() for c in o.bound_box]
chin = 0.835 * STATURE                                              # a crop under the chin
if "front" in views:
    v = (-0.8, -1, 0.12)
    Vb = mesh_arrays(person)[0]
    sel = Vb[(Vb[:, 2] > 0.80 * ZS) & (Vb[:, 2] < chin)]
    pts = [Vector(p) for p in sel[::7]] + devpts
    c = aim_cam(v, pts, 70, 1.0)
    studio(v, Vector((0, 0, 1.15 * ZS)))
    shoot("front")
if "close" in views:
    v = (-0.95, -0.75, 0.6)
    pts = devpts + [G @ Vector((-GF["g_d1"] - 30, 0, 0))]
    c = aim_cam(v, pts, 85, 1.12)
    studio(v, c, 1.4)
    shoot("close")
log("done")
