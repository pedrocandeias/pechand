# pechand-version: 0.64.0 (2026-12-09)
"""Photographic marketing stills of PEC HAND 2.0 (wrist variant) from an exported scene folder.

Usage (from the repository root):
    tools/render/export_scene.sh <scene> --v2-wrist
    blender -b -P tools/render/marketing.py -- <scene> [hero grip table macro]
Use a fresh scene folder for the 2.0 wrist. It holds the STL parts in their moving frames, frames.json and gauntlet.json. Each shot is built in
a fresh Blender scene, rendered with Cycles (CPU, OpenImageDenoise), then given a light vignette and
film grain, and written as
    assets/renders/marketing/pechand-<shot>.png   3000 px on the long side
    assets/site/marketing/pechand-<shot>.jpg      1800 px on the long side, JPEG quality 85
Environment: SAMPLES (default 320), PCT (resolution percent, for tests), OUT, WEB (output folders),
ASSETS (asset cache, default ~/.cache/pechand-render-assets), STATURE (mm, default 1700).

Shots:
    hero   3:2  the hand and gauntlet lying on their ulnar side on a seamless paper backdrop
    grip   4:5  the person holding a plain drink can in front of the body, all digits closed round it
    table  3:2  the person at a kitchen counter, the hand relaxed on its little-finger side
    macro  4:5  the fingers and flexure joints from close by, shallow depth of field
The person is a male MPFB body (gender macro 1, other macros at their defaults, scaled to STATURE); the
right hand is removed and the device placed on the wrist joint as in person_wrist.py (the person,
residual end and placement code is taken from there). Faces are kept out of frame. The grip pose
and the can (330 ml or slim 250 ml) are chosen from the exported meshes by plan_grasp: no device
point inside the can, smallest worst pad-to-surface gap; the gaps and any intersection with the
device or the person are logged. The picture illustrates the hand closed round a can, nothing more.

Assets (downloaded by hand into ASSETS, never into the repository; licences in docs/third-party.md):
    hdri/studio_small_09_4k.hdr, hdri/lebombo_4k.hdr                       Poly Haven, CC0
    tex/{cotton_jersey,denim_fabric,wood_table_001}/{Diffuse,nor_gl,Rough}.jpg   Poly Haven, CC0
    makehuman/data/  (makehuman_system_assets_cc0.zip unpacked)            MakeHuman, CC0:
        clothes/male_casualsuit06 (mesh, normal map, jeans texture), skins/young_caucasian_male
Missing assets fall back to procedural materials and a plain grey world.
Materials (FDM layer lines along each part's print Z, which is the local Z of every exported part),
colours, lights, clothes, straps, the mug and the room are presentation choices, not part of the model.
"""
import bpy, bmesh, importlib, json, math, os, sys, time
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index("--") + 1:]
scene_dir = args[0]
SHOTS = args[1:] or ["hero", "grip", "table", "macro"]
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.environ.get("OUT", os.path.join(REPO, "assets", "renders", "marketing"))
WEB = os.environ.get("WEB", os.path.join(REPO, "assets", "site", "marketing"))
ASSETS = os.path.expanduser(os.environ.get("ASSETS", "~/.cache/pechand-render-assets"))
MH = os.path.join(ASSETS, "makehuman", "data")
SAMPLES = int(os.environ.get("SAMPLES", 320))
PCT = int(os.environ.get("PCT", 100))
STATURE = float(os.environ.get("STATURE", 1700)) / 1000
LONG, WEB_LONG = 3000, 1800
FR = json.load(open(os.path.join(scene_dir, "frames.json")))
GF = json.load(open(os.path.join(scene_dir, "gauntlet.json")))
PAD = GF["pad_t"]
DIGITS = ["index", "middle", "ring", "little", "thumb"]
T0 = time.time()
def log(*a): print("[marketing %6.1fs]" % (time.time() - T0), *a, flush=True)
def asset(*p):
    f = os.path.join(ASSETS, *p)
    if not os.path.exists(f): log("asset missing, procedural fallback:", f); return None
    return f
def upd(): bpy.context.view_layer.update()

# ---------------------------------------------------------------------------------------------
# Materials
def srgb(rgb): return (*[pow(c / 255, 2.2) for c in rgb], 1)

def principled(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"]

def node(nt, kind, **inputs):
    n = nt.nodes.new(kind)
    for k, v in inputs.items(): n.inputs[k].default_value = v
    return n

def math_node(nt, op, a=None, b=None, c=None):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n.outputs[0]

def image_tex(nt, path, vec, non_color=False):
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True)
    if non_color: t.image.colorspace_settings.name = "Non-Color"
    nt.links.new(vec, t.inputs["Vector"])
    return t

def fdm(name, rgb, rough, amp=1.0, sss=0.0, sheen=0.0, layer=0.2, spec=0.5):
    """FDM print: layer beads along the local Z (print direction, mm), slight wobble between layers,
    rounded edges (Bevel node), small colour variation, roughness higher in the bead valleys."""
    m, nt, b = principled(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    wob = node(nt, "ShaderNodeTexNoise", Scale=0.15, Detail=2.0); nt.links.new(tc.outputs["Object"], wob.inputs["Vector"])
    z = math_node(nt, "MULTIPLY_ADD", wob.outputs["Fac"], 0.04, sep.outputs["Z"])
    ph = math_node(nt, "MULTIPLY", z, math.pi / layer)
    bead = math_node(nt, "ABSOLUTE", math_node(nt, "SINE", ph))
    bead = math_node(nt, "POWER", bead, 0.6)                          # flat bead tops, narrow valleys
    bev = node(nt, "ShaderNodeBevel"); bev.samples = 8; bev.inputs["Radius"].default_value = 0.4                 # tuned by eye (soft printed edges)
    fine = node(nt, "ShaderNodeTexNoise", Scale=4.0, Detail=6.0); nt.links.new(tc.outputs["Object"], fine.inputs["Vector"])
    h = math_node(nt, "MULTIPLY_ADD", fine.outputs["Fac"], 0.1, bead)
    bp = node(nt, "ShaderNodeBump", Distance=0.006)                   # tuned by eye on test renders
    # weaker where the surface faces the print axis (domed tops), where the rings spread out
    geo = nt.nodes.new("ShaderNodeNewGeometry"); vt = nt.nodes.new("ShaderNodeVectorTransform")
    vt.vector_type = "NORMAL"; vt.convert_from = "WORLD"; vt.convert_to = "OBJECT"
    nt.links.new(geo.outputs["Normal"], vt.inputs[0])
    sz = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(vt.outputs[0], sz.inputs[0])
    nz2 = math_node(nt, "POWER", math_node(nt, "ABSOLUTE", sz.outputs["Z"]), 2.0)
    nt.links.new(math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY_ADD", nz2, -0.85, 1.0), 0.35 * amp), bp.inputs["Strength"])
    nt.links.new(h, bp.inputs["Height"]); nt.links.new(bev.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    col = node(nt, "ShaderNodeTexNoise", Scale=0.03, Detail=3.0); nt.links.new(tc.outputs["Object"], col.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    c0, c1 = srgb([c * 0.95 for c in rgb]), srgb([min(255, c * 1.04) for c in rgb])
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = c0, c1
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.3, 0.7
    nt.links.new(col.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    mr = node(nt, "ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 1.0; mr.inputs["From Max"].default_value = 0.0
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough - 0.04, rough + 0.08
    nt.links.new(bead, mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = spec
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.8, 0.6)
        b.inputs["Subsurface Scale"].default_value = 0.0008
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen; b.inputs["Sheen Roughness"].default_value = 0.5
    return m

def simple(name, rgb, rough, metal=0.0):
    m, nt, b = principled(name)
    b.inputs["Base Color"].default_value = srgb(rgb)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m

def braided(name, rgb):
    """Braided UHMWPE line: diagonal strands (two crossing helices in object space)."""
    m, nt, b = principled(name)
    b.inputs["Base Color"].default_value = srgb(rgb); b.inputs["Roughness"].default_value = 0.5
    b.inputs["Sheen Weight"].default_value = 0.4
    tc = nt.nodes.new("ShaderNodeTexCoord")
    w1 = node(nt, "ShaderNodeTexWave", Scale=900.0, Distortion=0.0); w1.wave_type = "BANDS"; w1.bands_direction = "DIAGONAL"
    w2 = node(nt, "ShaderNodeTexWave", Scale=900.0, Distortion=0.0); w2.wave_type = "RINGS"
    for w in (w1, w2): nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    h = math_node(nt, "MULTIPLY", w1.outputs["Fac"], w2.outputs["Fac"])
    bp = node(nt, "ShaderNodeBump", Strength=0.6, Distance=0.0001)
    nt.links.new(h, bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

def skin_mat():
    """MakeHuman CC0 skin texture (UV) under a random-walk subsurface skin, pores and fine wrinkles
    as bump, roughness varying with them."""
    m, nt, b = principled("skin")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tex = asset("makehuman", "data", "skins", "young_caucasian_male", "young_lightskinned_male_diffuse.png")
    if tex:
        t = image_tex(nt, tex, tc.outputs["UV"])
        hsv = node(nt, "ShaderNodeHueSaturation", Hue=0.49, Saturation=0.78, Value=0.82)
        nt.links.new(t.outputs["Color"], hsv.inputs["Color"])
        tint = node(nt, "ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"
        tint.inputs["Factor"].default_value = 1.0; tint.inputs[7].default_value = srgb((232, 212, 196))
        nt.links.new(hsv.outputs["Color"], tint.inputs[6])
        # mottling: blotches a little redder and a little browner, freckles
        mot = node(nt, "ShaderNodeTexNoise", Scale=60.0, Detail=6.0, Roughness=0.65); nt.links.new(tc.outputs["Object"], mot.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB"); E = ramp.color_ramp.elements
        E[0].position, E[1].position = 0.38, 0.62
        E[0].color, E[1].color = srgb((255, 236, 232)), srgb((238, 226, 214))
        nt.links.new(mot.outputs["Fac"], ramp.inputs["Fac"])
        mx = node(nt, "ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
        nt.links.new(tint.outputs[2], mx.inputs[6]); nt.links.new(ramp.outputs["Color"], mx.inputs[7])
        frk = node(nt, "ShaderNodeTexVoronoi", Scale=260.0, Randomness=1.0); nt.links.new(tc.outputs["Object"], frk.inputs["Vector"])
        fm = math_node(nt, "MULTIPLY", math_node(nt, "LESS_THAN", frk.outputs["Distance"], 0.09), math_node(nt, "GREATER_THAN", frk.outputs["Color"], 0.0))
        fx = node(nt, "ShaderNodeMix"); fx.data_type = "RGBA"; fx.inputs[7].default_value = srgb((150, 98, 70))
        nt.links.new(math_node(nt, "MULTIPLY", fm, 0.25), fx.inputs["Factor"])
        nt.links.new(mx.outputs[2], fx.inputs[6]); nt.links.new(fx.outputs[2], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = srgb((190, 140, 112))
    b.inputs["Subsurface Weight"].default_value = 1.0
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.42, 0.25)
    b.inputs["Subsurface Scale"].default_value = 0.002
    b.inputs["Specular IOR Level"].default_value = 0.5
    b.inputs["Coat Weight"].default_value = 0.08; b.inputs["Coat Roughness"].default_value = 0.35
    por = node(nt, "ShaderNodeTexVoronoi", Scale=1800.0); por.feature = "F1"
    nt.links.new(tc.outputs["Object"], por.inputs["Vector"])
    wr = node(nt, "ShaderNodeTexNoise", Scale=300.0, Detail=10.0, Roughness=0.6)
    nt.links.new(tc.outputs["Object"], wr.inputs["Vector"])
    h = math_node(nt, "MULTIPLY_ADD", wr.outputs["Fac"], 0.6, math_node(nt, "POWER", por.outputs["Distance"], 0.5))
    bp = node(nt, "ShaderNodeBump", Strength=0.35, Distance=0.0002)
    nt.links.new(h, bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    big = node(nt, "ShaderNodeTexNoise", Scale=40.0, Detail=4.0); nt.links.new(tc.outputs["Object"], big.inputs["Vector"])
    mr = node(nt, "ShaderNodeMapRange"); mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.36, 0.55
    nt.links.new(big.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    return m

def fabric_tex(name, folder, tint=None, scale=1.0, uv=True, sheen=0.5, extra_normal=None):
    """Poly Haven fabric scan (diffuse, GL normal, roughness), tiled; optional MakeHuman normal map
    on the garment UV for the folds; falls back to a plain colour."""
    m, nt, b = principled(name)
    b.inputs["Sheen Weight"].default_value = sheen; b.inputs["Sheen Roughness"].default_value = 0.45
    b.inputs["Specular IOR Level"].default_value = 0.3
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["UV" if uv else "Object"], mp.inputs["Vector"])
    d = asset("tex", folder, "Diffuse.jpg")
    if not d:
        b.inputs["Base Color"].default_value = srgb(tint or (120, 120, 120)); b.inputs["Roughness"].default_value = 0.85
        return m
    td = image_tex(nt, d, mp.outputs["Vector"])
    if tint:
        bw = node(nt, "ShaderNodeRGBToBW"); nt.links.new(td.outputs["Color"], bw.inputs[0])
        g = math_node(nt, "MULTIPLY", bw.outputs[0], 2.2)
        mx = node(nt, "ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1
        cmb = nt.nodes.new("ShaderNodeCombineColor")
        for i in range(3): nt.links.new(g, cmb.inputs[i])
        nt.links.new(cmb.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = srgb(tint)
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    else:
        nt.links.new(td.outputs["Color"], b.inputs["Base Color"])
    tr = image_tex(nt, asset("tex", folder, "Rough.jpg"), mp.outputs["Vector"], True)
    nt.links.new(tr.outputs["Color"], b.inputs["Roughness"])
    tn = image_tex(nt, asset("tex", folder, "nor_gl.jpg"), mp.outputs["Vector"], True)
    nm = node(nt, "ShaderNodeNormalMap", Strength=0.8); nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
    if extra_normal:
        te = image_tex(nt, extra_normal, tc.outputs["UV"], True)
        nm2 = node(nt, "ShaderNodeNormalMap", Strength=1.6); nt.links.new(te.outputs["Color"], nm2.inputs["Color"])
        # combine: detail normal perturbs the fold normal (approximate, by adding the offsets)
        add = node(nt, "ShaderNodeVectorMath"); add.operation = "ADD"
        sub = node(nt, "ShaderNodeVectorMath"); sub.operation = "SUBTRACT"
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        nt.links.new(nm.outputs[0], sub.inputs[0]); nt.links.new(geo.outputs["Normal"], sub.inputs[1])
        nt.links.new(nm2.outputs[0], add.inputs[0]); nt.links.new(sub.outputs[0], add.inputs[1])
        nrm = node(nt, "ShaderNodeVectorMath"); nrm.operation = "NORMALIZE"; nt.links.new(add.outputs[0], nrm.inputs[0])
        nt.links.new(nrm.outputs[0], b.inputs["Normal"])
    else:
        nt.links.new(nm.outputs[0], b.inputs["Normal"])
    return m

def jeans_mat():
    """Jeans: the MakeHuman casualsuit06 denim texture (photographic, on the garment UV) with its
    normal map, a Poly Haven denim weave on top."""
    d = asset("makehuman", "data", "clothes", "male_casualsuit06", "male_casualsuit06_diffuse.png")
    m = fabric_tex("jeans", "denim_fabric", None, 14.0, True, 0.3,
                   asset("makehuman", "data", "clothes", "male_casualsuit06", "male_casualsuit06_normal.png"))
    if d:
        nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        t = image_tex(nt, d, nt.nodes["Texture Coordinate"].outputs["UV"])
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    return m

def webbing_mat():
    """Nylon webbing (UV: x across the width 0..1, y along the strap in mm): twill ribs, two lines of
    lock stitching near the edges, hook-and-loop on the last 40 mm of each tail (UV y > Y_VELCRO)."""
    m, nt, b = principled("webbing")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["UV"], sep.inputs[0])
    u, v = sep.outputs["X"], sep.outputs["Y"]
    rib = math_node(nt, "ABSOLUTE", math_node(nt, "SINE", math_node(nt, "MULTIPLY", math_node(nt, "ADD", v, math_node(nt, "MULTIPLY", u, 18.0)), 2 * math.pi / 0.9)))
    # stitches: dashes 2.5 mm long, 1 mm gaps, 1.6 mm in from each edge
    edge = math_node(nt, "MINIMUM", u, math_node(nt, "SUBTRACT", 1.0, u))
    band = math_node(nt, "LESS_THAN", math_node(nt, "ABSOLUTE", math_node(nt, "SUBTRACT", edge, 0.09)), 0.018)
    dash = math_node(nt, "LESS_THAN", math_node(nt, "FLOORED_MODULO", v, 3.5), 2.5)
    st = math_node(nt, "MULTIPLY", band, dash)
    vel = math_node(nt, "GREATER_THAN", v, 0.0); vel.node.name = "velcro"
    loops = node(nt, "ShaderNodeTexNoise", Scale=4000.0, Detail=8.0); nt.links.new(tc.outputs["Object"], loops.inputs["Vector"])
    h = math_node(nt, "ADD", math_node(nt, "MULTIPLY", rib, 0.5), math_node(nt, "MULTIPLY", st, 1.2))
    h = math_node(nt, "ADD", math_node(nt, "MULTIPLY", h, math_node(nt, "SUBTRACT", 1.0, vel)), math_node(nt, "MULTIPLY", loops.outputs["Fac"], vel))
    bp = node(nt, "ShaderNodeBump", Strength=0.7, Distance=0.0003)
    nt.links.new(h, bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    c = node(nt, "ShaderNodeMix"); c.data_type = "RGBA"
    c.inputs[6].default_value = srgb((36, 37, 40)); c.inputs[7].default_value = srgb((70, 72, 76))
    nt.links.new(st, c.inputs["Factor"])
    c2 = node(nt, "ShaderNodeMix"); c2.data_type = "RGBA"; c2.inputs[7].default_value = srgb((28, 28, 30))
    nt.links.new(c.outputs[2], c2.inputs[6]); nt.links.new(vel, c2.inputs["Factor"])
    nt.links.new(c2.outputs[2], b.inputs["Base Color"])
    r = math_node(nt, "MULTIPLY_ADD", vel, 0.25, 0.62); nt.links.new(r, b.inputs["Roughness"])
    b.inputs["Sheen Weight"].default_value = 0.6; b.inputs["Specular IOR Level"].default_value = 0.4
    return m

def ceramic_mat():
    """Glazed stoneware: speckled off-white glaze; the foot ring (Object z < 5 mm) unglazed."""
    m, nt, b = principled("ceramic")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = node(nt, "ShaderNodeTexVoronoi", Scale=0.6); nt.links.new(tc.outputs["Object"], sp.inputs["Vector"])
    dots = math_node(nt, "LESS_THAN", sp.outputs["Distance"], 0.06)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    foot = math_node(nt, "LESS_THAN", sep.outputs["Z"], 4.5)
    c = node(nt, "ShaderNodeMix"); c.data_type = "RGBA"
    c.inputs[6].default_value = srgb((226, 221, 208)); c.inputs[7].default_value = srgb((92, 80, 70))
    nt.links.new(math_node(nt, "MULTIPLY", dots, 0.7), c.inputs["Factor"])
    c2 = node(nt, "ShaderNodeMix"); c2.data_type = "RGBA"; c2.inputs[7].default_value = srgb((176, 150, 122))
    nt.links.new(c.outputs[2], c2.inputs[6]); nt.links.new(foot, c2.inputs["Factor"])
    nt.links.new(c2.outputs[2], b.inputs["Base Color"])
    nt.links.new(math_node(nt, "MULTIPLY_ADD", foot, 0.6, 0.07), b.inputs["Roughness"])
    wv = node(nt, "ShaderNodeTexNoise", Scale=0.05, Detail=3.0); nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    bp = node(nt, "ShaderNodeBump", Strength=0.15, Distance=0.0005)
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

def wood_mat():
    m, nt, b = principled("wood")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.7, 0.7, 0.7)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    d = asset("tex", "wood_table_001", "Diffuse.jpg")
    if not d:
        b.inputs["Base Color"].default_value = srgb((150, 110, 76)); b.inputs["Roughness"].default_value = 0.5
        return m
    for name, inp, nc in (("Diffuse.jpg", "Base Color", False), ("Rough.jpg", "Roughness", True)):
        t = image_tex(nt, asset("tex", "wood_table_001", name), mp.outputs["Vector"], nc); t.projection = "BOX"; t.projection_blend = 0.2
        if nc: nt.links.new(t.outputs["Color"], b.inputs[inp]); continue
        hsv = node(nt, "ShaderNodeHueSaturation", Hue=0.52, Saturation=0.7, Value=1.45)    # lighter oak-like tone
        nt.links.new(t.outputs["Color"], hsv.inputs["Color"]); nt.links.new(hsv.outputs["Color"], b.inputs[inp])
    t = image_tex(nt, asset("tex", "wood_table_001", "nor_gl.jpg"), mp.outputs["Vector"], True); t.projection = "BOX"
    nm = node(nt, "ShaderNodeNormalMap", Strength=0.6); nt.links.new(t.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value = 0.15; b.inputs["Coat Roughness"].default_value = 0.3
    return m

def make_mats():
    return {
        "hand": fdm("hand", (214, 158, 108), 0.48, sss=0.12),          # project skin tone, PLA
        "shell": fdm("shell", (66, 96, 116), 0.38, spec=0.55),         # blue-grey PETG
        "dark": fdm("dark", (52, 54, 58), 0.5),
        "accent": fdm("accent", (238, 200, 62), 0.45, sss=0.1),
        "tpu_skin": fdm("tpu_skin", (226, 178, 150), 0.72, amp=0.35, sss=0.25, sheen=0.25),
        "rubber": fdm("rubber", (34, 35, 38), 0.78, amp=0.2, sheen=0.2),
        "tendon": braided("tendon", (196, 30, 34)),
    }

def dev_mat(M, part):
    if part == "act_cover": return M["dark"]
    if part == "act_sliders": return M["accent"]
    if "pin" in part: return M["dark"]                                 # printed pins
    if part.endswith("_pad"): return M["rubber"]
    if part == "gauntlet": return M["shell"]
    if part in ("palm_cover", "palm_plate"): return M["tpu_skin"]
    return M["hand"]

def frame_of(part):
    if part == "thumb_shoe": return ("shoe", 0)   # 2.0 opposition rail: frames.json "shoe"
    for i, d in enumerate(DIGITS):
        if part == d + "_prox": return ("prox", i)
        if part in (d + "_dist", d + "_pad"): return ("dist", i)
    if part in ("gauntlet", "act_sliders", "act_cover"): return ("gauntlet", 0)
    return ("palm", 0)

def part_matrix(F, part):
    """Part frame -> gauntlet frame (mm)."""
    kind, i = frame_of(part)
    M = {"palm": Matrix.Identity(4), "gauntlet": Matrix(F["gauntlet"])}.get(kind) or Matrix(F[kind][i])
    return Matrix(F["gauntlet"]).inverted() @ M

def read_stl(path):
    bpy.ops.wm.stl_import(filepath=path); o = bpy.context.selected_objects[0]
    for c in o.users_collection: c.objects.unlink(o)
    bpy.context.scene.collection.objects.link(o)
    return o

def stl_np(path):
    o = read_stl(path); V = np.array([v.co[:] for v in o.data.vertices]); o.data.calc_loop_triangles()
    T = np.array([t.vertices[:] for t in o.data.loop_triangles]); bpy.data.objects.remove(o, do_unlink=True)
    return V, T

def load_device(M, pose, root):
    """Every STL of the scene folder at the pose index, root: gauntlet frame (mm) -> world (m)."""
    F = FR[pose]; D = {}
    for fn in sorted(os.listdir(scene_dir)):
        if not fn.endswith(".stl"): continue
        part = fn[:-4]
        o = read_stl(os.path.join(scene_dir, fn)); o.name = part
        o.data.materials.append(dev_mat(M, part))
        o.matrix_world = root @ part_matrix(F, part)
        o.data.set_sharp_from_angle(angle=math.radians(32))
        D[part] = o
    Gp = Matrix(F["gauntlet"]).inverted()
    for i, pts in enumerate(F["tendons"]):
        cu = bpy.data.curves.new("tendon_%d" % i, "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", 0.5 * F["tendon_d"] * 0.001, 4, True
        sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for q, p in zip(sp.points, pts): q.co = (*(root @ Gp @ Vector(p)), 1)
        cu.materials.append(M["tendon"])
        o = bpy.data.objects.new("tendon_%d" % i, cu); bpy.context.scene.collection.objects.link(o)
        D["tendon_%d" % i] = o
    upd()
    return D

def mesh_arrays(o):
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles()
    Mw = o.matrix_world
    V = np.array([(Mw @ v.co)[:] for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles])
    e.to_mesh_clear()
    return V, T

def bvh_of(objs):
    Vs, Ts, n = [], [], 0
    for o in objs:
        V, T = mesh_arrays(o); Vs.append(V); Ts.append(T + n); n += len(V)
    return BVHTree.FromPolygons([tuple(p) for p in np.concatenate(Vs)], [tuple(t) for t in np.concatenate(Ts)])

# ---------------------------------------------------------------------------------------------
# Props
def lathe(name, prof, seg=128):
    me = bpy.data.meshes.new(name); verts, faces = [], []
    n = len(prof)
    for k in range(seg):
        a = 2 * math.pi * k / seg
        verts += [(r * math.cos(a), r * math.sin(a), z) for r, z in prof]
    for k in range(seg):
        k1 = (k + 1) % seg
        for j in range(n - 1):
            faces.append((k * n + j, k1 * n + j, k1 * n + j + 1, k * n + j + 1))
    me.from_pydata(verts, [], faces)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me

MUG_R, MUG_H, HANDLE_X, HANDLE_Z = 41.0, 96.0, 30.0, 50.0           # mm; the handle bar's centre line at x = R + HANDLE_X
def make_mug(mat, thick=7.0, liquid=True):
    """A stoneware mug in mm (axis Z, base on Z = 0, handle on +X); returns the object (unscaled)."""
    R, H, w = MUG_R, MUG_H, 4.0
    prof = [(0, 0.6), (R - 7, 0.6), (R - 5.5, 0), (R - 3.2, 0), (R - 1.2, 1.4), (R - 0.2, 4), (R, 8), (R, H - 3),
            (R - 0.4, H - 0.8), (R - 1.6, H), (R - w + 1.2, H), (R - w + 0.2, H - 1.2), (R - w, H - 5), (R - w, 12),
            (R - w - 4, 8.6), (0, 8.2)]
    me = lathe("mug", prof)
    # handle: an ellipse (thick along Y, 12 mm in the XZ plane) swept along a D-shaped path
    path = [(R - 3, 80), (R + 10, 83), (R + 22, 79), (R + HANDLE_X - 1, 66), (R + HANDLE_X, HANDLE_Z), (R + HANDLE_X - 1, 35),
            (R + 22, 22), (R + 10, 17), (R - 3, 18)]
    P = [Vector((x, 0, z)) for x, z in path]
    pts = []
    for i in range(len(P) - 1):                                     # Catmull-Rom
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 10, endpoint=False):
            pts.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    pts.append(P[-1])
    bm = bmesh.new(); bm.from_mesh(me)
    rings = []
    K = 24
    for i, p in enumerate(pts):
        tdir = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        nrm = Vector((0, 1, 0)).cross(tdir).normalized()
        rings.append([bm.verts.new(p + Vector((0, 1, 0)) * (thick / 2) * math.sin(2 * math.pi * k / K) + nrm * 5.0 * math.cos(2 * math.pi * k / K))
                      for k in range(K)])
    for a, b_ in zip(rings, rings[1:]):
        for k in range(K):
            f = bm.faces.new((a[k], a[(k + 1) % K], b_[(k + 1) % K], b_[k])); f.smooth = True
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new("mug", me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    if liquid:
        c = bpy.data.meshes.new("coffee")
        bmc = bmesh.new(); bmesh.ops.create_circle(bmc, cap_ends=True, radius=R - w - 0.05, segments=96)
        bmesh.ops.translate(bmc, verts=bmc.verts, vec=(0, 0, H - 22)); bmc.to_mesh(c); bmc.free()
        lq = bpy.data.objects.new("coffee", c); bpy.context.scene.collection.objects.link(lq); lq.parent = o
        cm, nt, b = principled("coffee"); b.inputs["Base Color"].default_value = srgb((40, 22, 12)); b.inputs["Roughness"].default_value = 0.05
        c.materials.append(cm)
    return o

# ---------------------------------------------------------------------------------------------
# World, camera, render, post
def hdri_world(name, strength=1.0, rot=0.0, background=None, bg_strength=1.0):
    """HDRI for lighting and reflections; background (RGB) replaces it for camera rays when given."""
    w = bpy.data.worlds.new(name); w.use_nodes = True; bpy.context.scene.world = w
    nt = w.node_tree; out = nt.nodes["World Output"]
    path = asset("hdri", name + "_4k.hdr")
    bg = nt.nodes["Background"]; bg.inputs[1].default_value = strength
    if path:
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0, 0, rot)
        env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(path, check_existing=True)
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.6, 0.6, 0.62, 1)
    if background is not None:
        lp = nt.nodes.new("ShaderNodeLightPath")
        b2 = nt.nodes.new("ShaderNodeBackground"); b2.inputs[0].default_value = (*background, 1); b2.inputs[1].default_value = bg_strength
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(b2.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
    return w

def hdri_peak(name, rot=0.0):
    """World direction of the brightest region of the HDRI (window or softbox), mapped as above."""
    path = asset("hdri", name + "_4k.hdr")
    if not path: return Vector((1, -1, 1)).normalized()
    im = bpy.data.images.load(path, check_existing=True)
    w, h = im.size
    px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px)
    L = px.reshape(h, w, 4)[:, :, :3].mean(2)
    s = 16; L = L[: h // s * s, : w // s * s].reshape(h // s, s, w // s, s).mean((1, 3))
    j, i = np.unravel_index(np.argmax(L), L.shape)
    u, v = (i + 0.5) / L.shape[1], (j + 0.5) / L.shape[0]
    phi, th = (u - 0.5) * 2 * math.pi, (v - 0.5) * math.pi            # equirectangular, row 0 at the bottom
    d = Vector((-math.cos(th) * math.cos(phi), -math.cos(th) * math.sin(phi), math.sin(th)))
    return (Matrix.Rotation(rot, 3, "Z") @ d).normalized()

def area_light(name, loc, target, energy, size, size_y=None, temp=None):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")); bpy.context.scene.collection.objects.link(l)
    l.data.energy = energy
    if size_y: l.data.shape = "RECTANGLE"; l.data.size, l.data.size_y = size, size_y
    else: l.data.size = size
    if temp:
        l.data.use_temperature = True; l.data.temperature = temp
    l.location = loc; l.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return l

def camera(loc, target, lens, fstop, focus=None, aspect=(3, 2)):
    sc = bpy.context.scene
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(c); sc.camera = c
    c.data.sensor_fit = "HORIZONTAL" if aspect[0] >= aspect[1] else "VERTICAL"
    c.data.sensor_width, c.data.sensor_height = 36, 24
    if aspect[0] < aspect[1]: c.data.sensor_height = 36
    c.data.lens = lens
    c.location = loc; c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop
    c.data.dof.focus_distance = (Vector(focus if focus is not None else target) - Vector(loc)).length
    c.data.dof.aperture_blades = 9; c.data.dof.aperture_rotation = 0.3
    if aspect[0] >= aspect[1]: sc.render.resolution_x, sc.render.resolution_y = LONG, LONG * aspect[1] // aspect[0]
    else: sc.render.resolution_x, sc.render.resolution_y = LONG * aspect[0] // aspect[1], LONG
    return c

def fit_distance(cam, pts, margin=1.1):
    """Distance along the current view that frames the points (world) with a margin."""
    sc = bpy.context.scene
    R = cam.rotation_euler.to_matrix(); f = -R.col[2]; rt = R.col[0]; up = R.col[1]
    P = np.array([p[:] for p in pts]); c = P.mean(0)
    u, v = (P - c) @ np.array(rt[:]), (P - c) @ np.array(up[:])
    ax = sc.render.resolution_x / sc.render.resolution_y
    fw = 36 if ax >= 1 else 36 * ax
    fh = fw / ax
    return max((u.max() - u.min()) / 2 * margin / (fw / 2 / cam.data.lens), (v.max() - v.min()) / 2 * margin / (fh / 2 / cam.data.lens))

def render_settings():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.cycles.samples = SAMPLES; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.008
    sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"; sc.cycles.denoising_prefilter = "ACCURATE"
    sc.cycles.max_bounces = 12; sc.cycles.diffuse_bounces = 6; sc.cycles.glossy_bounces = 6
    sc.cycles.transmission_bounces = 8; sc.cycles.transparent_max_bounces = 16
    sc.cycles.sample_clamp_indirect = 6.0
    sc.view_settings.view_transform = "AgX"
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError: pass
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"
    sc.render.resolution_percentage = PCT
    sc.render.film_transparent = False

def post(path, vignette=0.22, grain=0.010, seed=1):
    """Light lens vignette and luminance film grain on the written PNG; then the web JPEG."""
    im = bpy.data.images.load(path); w, h = im.size
    px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4)
    y, x = np.mgrid[0:h, 0:w]
    r2 = ((x - w / 2) / (w / 2)) ** 2 * 0.6 + ((y - h / 2) / (h / 2)) ** 2 * 0.6
    vg = 1 - vignette * np.clip(r2, 0, 1.6) ** 1.5 / 1.6 ** 1.5
    rng = np.random.default_rng(seed)
    g = rng.normal(0, grain, (h, w)).astype(np.float32)
    lum = px[:, :, :3].mean(2)
    g *= np.clip(4 * lum * (1 - lum), 0.25, 1)                         # grain strongest in the midtones
    for k in range(3): px[:, :, k] = np.clip(px[:, :, k] * vg + g, 0, 1)
    im.pixels.foreach_set(px.ravel()); im.save()
    os.makedirs(WEB, exist_ok=True)
    s = WEB_LONG / max(w, h)
    if s < 1: im.scale(int(round(w * s)), int(round(h * s)))
    im.file_format = "JPEG"
    jpg = os.path.join(WEB, os.path.basename(path)[:-4] + ".jpg")
    im.save(filepath=jpg, quality=85)
    bpy.data.images.remove(im)
    return jpg

def shoot(tag):
    t = time.time()
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "pechand-%s.png" % tag)
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    jpg = post(path)
    log("rendered", path, "and", jpg, "in %.0f s" % (time.time() - t))

def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    render_settings()

# ---------------------------------------------------------------------------------------------
# Person (from person_wrist.py): MPFB male body with the casualsuit06 clothes, posed by the rig and
# baked; right hand removed, residual end closed; the device placed on the wrist joint.
ZS = STATURE / 1.7
HAND_BONES = ("wrist", "metacarpal", "finger")
def bone_kind(n): return n.split(".")[0].rstrip("0123456789-")

def build_person(UA, FA, back):
    sc = bpy.context.scene
    hs = importlib.import_module("bl_ext.blender_org.mpfb.services.humanservice").HumanService
    ts = importlib.import_module("bl_ext.blender_org.mpfb.services.targetservice").TargetService
    macro = ts.get_default_macro_info_dict(); macro.update({"gender": 1.0})
    h = hs.create_human(macro_detail_dict=macro)
    r = hs.add_builtin_rig(h, "default")
    clo_f = asset("makehuman", "data", "clothes", "male_casualsuit06", "male_casualsuit06.mhclo")
    clo = hs.add_mhclo_asset(clo_f, h, asset_type="Clothes", subdiv_levels=0, material_type="MAKESKIN") if clo_f else None
    upd()
    P = r.pose.bones
    def aim(n, d):
        upd(); pb = P[n]; M = pb.matrix.copy()
        R = M.to_3x3().col[1].normalized().rotation_difference(Vector(d).normalized()).to_matrix().to_4x4()
        T = Matrix.Translation(M.translation); pb.matrix = T @ R @ T.inverted() @ M
    def twist(n, axis, a):
        upd(); pb = P[n]; M = pb.matrix.copy()
        T = Matrix.Translation(M.translation); pb.matrix = T @ Matrix.Rotation(a, 4, axis) @ T.inverted() @ M
    for n in ("upperarm01.L", "upperarm02.L"): aim(n, (0.12, 0.02, -1))
    for n in ("lowerarm01.L", "lowerarm02.L"): aim(n, (0.05, -0.15, -1))
    aim("wrist.L", (0.03, -0.12, -1))
    for s in ("L", "R"):
        k = 1 if s == "L" else -1
        for n in ("upperleg01.", "upperleg02."): aim(n + s, (k * 0.035, 0.0, -1))
        for n in ("lowerleg01.", "lowerleg02."): aim(n + s, (k * 0.01, 0.03, -1))
    for n in ("upperarm01.R", "upperarm02.R"): aim(n, UA)
    for n in ("lowerarm01.R", "lowerarm02.R", "wrist.R"): aim(n, FA)
    upd()
    thumb_g = {g.index for g in h.vertex_groups if g.name.startswith(("finger1-", "metacarpal1")) and g.name.endswith(".R")}
    for it in range(4):
        upd()
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(h.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        pts = [h.matrix_world @ v.co for v in me.vertices if sum(e.weight for e in v.groups if e.group in thumb_g) > 0.5]
        bpy.data.meshes.remove(me)
        th = sum(pts, Vector()) / len(pts)
        wh, lh = r.matrix_world @ P["wrist.R"].head, r.matrix_world @ P["lowerarm01.R"].head
        X = (wh - lh).normalized()
        rad = th - wh; rad = (rad - X * rad.dot(X)).normalized()
        Zd = Vector(back); Zd = (Zd - X * Zd.dot(X)).normalized()
        Yd = Zd.cross(X)
        a = math.atan2(X.dot(rad.cross(Yd)), rad.dot(Yd))
        log("forearm twist step %d: %.1f deg" % (it, math.degrees(a)))
        if abs(a) < math.radians(0.5): break
        twist("lowerarm01.R", X, a / 2); twist("lowerarm02.R", X, a / 2)
    upd()
    J = {n: (r.matrix_world @ P[n].head).copy() for n in ("wrist.R", "lowerarm01.R", "upperarm01.R", "upperarm01.L", "lowerarm01.L")}
    dg = bpy.context.evaluated_depsgraph_get()
    def bake(src, name):
        me = bpy.data.meshes.new_from_object(src.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
        for vg in src.vertex_groups: o.vertex_groups.new(name=vg.name)
        o.matrix_world = src.matrix_world.copy()
        return o
    body = bake(h, "person")
    cl = bake(clo, "clothes") if clo else None
    for name in dict.fromkeys(o.name for o in [*r.children, h, r]):
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    v = np.array([x.co[:] for x in body.data.vertices])
    s = STATURE / (v[:, 2].max() - v[:, 2].min())
    body.data.transform(Matrix.Scale(s, 4))
    if cl: cl.data.transform(Matrix.Scale(s, 4))
    J = {k: p * s for k, p in J.items()}
    return body, cl, J, th * s

def residual_end(person, WJ, GX):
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
    dome = [v for ring in rings[1:] for v in ring] + [tip]
    for it in range(10):
        bmesh.ops.smooth_vert(bm, verts=dome, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update(); bm.to_mesh(me); bm.free()

def sstep(t): c = min(1, max(0, t)); return c * c * (3 - 2 * c)

def gauntlet_inner():
    """Gauntlet inner faces (gauntlet frame, mm) by region, as person_wrist.py."""
    S = GF["sections"]
    def fsec(d):
        if d <= S[0][0]: return S[0][1:]
        if d >= S[-1][0]: return S[-1][1:]
        k = max(j for j in range(len(S) - 1) if d >= S[j][0])
        t = sstep((d - S[k][0]) / (S[k + 1][0] - S[k][0]))
        return [a + (b - a) * t for a, b in zip(S[k][1:], S[k + 1][1:])]
    gV, gT = stl_np(os.path.join(scene_dir, "gauntlet.stl"))
    a_, b_, c_ = gV[gT[:, 0]], gV[gT[:, 1]], gV[gT[:, 2]]
    gn = np.cross(b_ - a_, c_ - a_); ga = np.linalg.norm(gn, axis=1) / 2; gn = gn / np.maximum(2 * ga, 1e-12)[:, None]
    gc = (a_ + b_ + c_) / 3
    inner = np.zeros(len(gc), bool)
    for k, (p, n) in enumerate(zip(gc, gn)):
        d = -p[0]
        if not (GF["g_d0"] < d < GF["g_d1"] - 3) or p[2] < GF["g_zcut"] + 0.5: continue
        w, t, e = fsec(d)
        q = (abs(p[1]) / (w / 2 + PAD + 1.5)) ** e + (abs(p[2]) / (t / 2 + PAD + 1.5)) ** e
        rr = np.array([0, p[1], p[2]]); rn = np.linalg.norm(rr)
        inner[k] = q <= 1 and rn > 0 and n @ rr < -0.5 * rn
    region = np.where(np.abs(gn[:, 2]) >= np.abs(gn[:, 1]), "crown", np.where(gc[:, 1] > 0, "radial", "ulnar"))
    return gV, gT, gc, inner, region

def person_scene(UA, FA, back, pose):
    """Build the person and device, then return their objects, frame, joints and materials."""
    person, clothes, J, thumb_c = build_person(UA, FA, back)
    # MPFB purges unused materials when loading the figure. Create the scene materials afterwards.
    M = make_mats()
    person_mats(M)
    WJ = J["wrist.R"]
    GX = (WJ - J["lowerarm01.R"]).normalized()
    GY = thumb_c - WJ; GY = (GY - GX * GY.dot(GX)).normalized()
    GZ = GX.cross(GY)
    def frame(dy=0.0, dz=0.0):
        o = WJ + (GY * dy + GZ * dz) * 0.001
        return Matrix(((GX.x, GY.x, GZ.x, o.x), (GX.y, GY.y, GZ.y, o.y), (GX.z, GY.z, GZ.z, o.z), (0, 0, 0, 1))) @ Matrix.Scale(0.001, 4)
    residual_end(person, WJ, GX)
    m = person.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = 2
    for p in person.data.polygons: p.use_smooth = True
    person.data.materials.clear(); person.data.materials.append(M["skin"])
    upd()
    gV, gT, gc, inner, region = gauntlet_inner()
    bvh = BVHTree.FromPolygons(*[[tuple(x) for x in a] for a in mesh_arrays(person)])
    def sd(sel, dy, dz):
        Fm = frame(dy, dz); out = []
        for p in gc[sel]:
            q = Fm @ Vector(p); loc, nrm, idx, d = bvh.find_nearest(q)
            out.append(d if (q - loc).dot(nrm) >= 0 else -d)
        return np.array(out) * 1000
    def bisect(f, lo, hi):
        flo = f(lo)
        for it in range(22):
            mid = (lo + hi) / 2
            if (f(mid) >= 0) == (flo >= 0): lo = mid
            else: hi = mid
        return (lo + hi) / 2
    crown, radw, ulnw = inner & (region == "crown"), inner & (region == "radial"), inner & (region == "ulnar")
    dy = dz = 0.0
    for rnd in range(2):
        dy = bisect(lambda y: sd(radw, y, dz).min() - sd(ulnw, y, dz).min(), -20, 20)
        dz = bisect(lambda z: sd(crown, dy, z).min() - PAD, -20, 20)
    log("device shift across the forearm: %.1f mm radial, %.1f mm dorsal" % (dy, dz))
    G = frame(dy, dz); Gi = G.inverted()
    wdeg = FR[pose]["wrist_deg"]
    for v in person.data.vertices:
        p = Gi @ (person.matrix_world @ v.co)
        wgt = sstep((p.x + 8) / 14)
        if wgt > 0: v.co = person.matrix_world.inverted() @ (G @ (Matrix.Rotation(math.radians(wdeg * wgt), 4, "Y") @ p))
    person.data.update()
    if clothes:
        slots = {mm.name: i for i, mm in enumerate(clothes.data.materials)}
        clothes.data.materials.clear()
        clothes.data.materials.append(M["shirt"]); clothes.data.materials.append(M["jeans"])
        uv = clothes.data.uv_layers.active.data
        for p in clothes.data.polygons:                                 # shirt in the upper half of the UV map
            vm = sum(uv[l].uv[1] for l in p.loop_indices) / p.loop_total
            p.material_index = 0 if vm > 0.55 else 1
            p.use_smooth = True
        m = clothes.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = 2
        tx = bpy.data.textures.new("wrinkles", "CLOUDS"); tx.noise_scale = 0.035; tx.noise_depth = 3
        m = clothes.modifiers.new("wrinkles", "DISPLACE"); m.texture = tx; m.texture_coords = "GLOBAL"
        m.strength = 0.004; m.mid_level = 0.5; m.direction = "NORMAL"
        # folds: banded displacement running round the body (wood bands turned to the vertical,
        # distorted by turbulence), a few millimetres deep
        ax = bpy.data.objects.new("fold_axis", None); bpy.context.scene.collection.objects.link(ax)
        ax.rotation_euler = Vector((1, 1, 1)).normalized().rotation_difference(Vector((0, 0, 1))).to_euler()
        fx = bpy.data.textures.new("folds", "WOOD"); fx.wood_type = "BANDNOISE"; fx.noise_basis_2 = "SIN"
        fx.turbulence = 5.0; fx.noise_scale = 0.25
        m = clothes.modifiers.new("folds", "DISPLACE"); m.texture = fx; m.texture_coords = "OBJECT"; m.texture_coords_object = ax
        m.strength = 0.0012; m.mid_level = 0.5; m.direction = "NORMAL"
        m = clothes.modifiers.new("thick", "SOLIDIFY"); m.thickness = 0.0012; m.offset = 1
    D = load_device(M, pose, G)
    straps = [strap(x, G, gV, gT, bvh, M["webbing"]) for x in GF["strap_x"]]
    upd()
    return person, G, D, J, M

def strap(xs, G, gV, gT, bvh, mat):
    """Webbing round the palmar side of the forearm at a strap station, through the slot in each side
    wall. On the ulnar side the end comes back out of the slot and is sewn flat onto the strap (a
    25 mm loop); on the radial side it comes out, folds down the outside of the wall and lies flat
    on the strap for 60 mm, closed by hook-and-loop (UV y > 0 on its last 40 mm)."""
    Gi = G.inverted()
    GY = (G.to_3x3() @ Vector((0, 1, 0))).normalized()
    GX = (G.to_3x3() @ Vector((1, 0, 0))).normalized()
    STRAP_W, STRAP_T = (GF["strap_w"] - 2) * 0.001, 1.8 * 0.001
    T = STRAP_T * 1000
    gb = BVHTree.FromPolygons([tuple(G @ Vector(p)) for p in gV], [tuple(t) for t in gT])
    zs = GF["g_zcut"] + 5 + GF["strap_t"] / 2
    def wall(side, z, outer):
        if outer: hit = gb.ray_cast(G @ Vector((xs - GF["strap_w"] / 2 - 3, side * 200, z)), (GY * -side), 1.0)
        else: hit = gb.ray_cast(G @ Vector((xs - GF["strap_w"] / 2 - 3, 0, z)), (GY * side), 1.0)
        if hit[0] is None: return None
        q = Gi @ hit[0]
        return Vector((xs, q.y + side * (1 if outer else -1) * (T / 2 + 0.3), z))
    def skin(o, d):
        hh = bvh.ray_cast(G @ (o + d * 70), (G.to_3x3() @ -d).normalized(), 0.2)
        return Gi @ hh[0], hh[1]
    ctr = Vector((xs, 0, zs - 8))
    pr, pu = wall(1, zs, False), wall(-1, zs, False)
    ang0 = math.atan2(pr.z - ctr.z, pr.y - ctr.y)
    ang1 = math.atan2(pu.z - ctr.z, pu.y - ctr.y)
    if ang1 > ang0: ang1 -= 2 * math.pi
    loop = []
    for k in range(1, 48):
        a = ang0 + (ang1 - ang0) * k / 48
        p, n = skin(ctr, Vector((0, math.cos(a), math.sin(a))))
        loop.append(p + Gi.to_3x3().normalized() @ n * (T / 2 + 0.6))
    def out_n(p):
        d = Vector((0, p.y - ctr.y, p.z - ctr.z)); return d.normalized()
    def overlay(side, length):
        """The end folded back: down the outside of the wall, then flat on the strap below it."""
        seq = loop if side == 1 else loop[::-1]
        pts = [wall(side, zs, True)]
        for z in np.linspace(zs - 2, GF["g_zcut"] + 1, 3):
            w = wall(side, z, True)
            if w: pts.append(w)
        run = 0.0; prev = None
        for p in seq:
            if p.z > GF["g_zcut"] - 3: continue
            q = p + out_n(p) * (T + 0.3)
            if prev is not None: run += (q - prev).length
            if run > length: break
            pts.append(q); prev = q
        return pts
    o_r, o_u = overlay(1, 60), overlay(-1, 25)
    pts = o_r[::-1] + [pr] + loop + [pu] + o_u
    P = [G @ p for p in pts]
    for it in range(3):
        P = [P[0]] + [(P[i - 1] + 2 * P[i] + P[i + 1]) / 4 for i in range(1, len(P) - 1)] + [P[-1]]
    L = [0.0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length * 1000)
    me = bpy.data.meshes.new("strap"); verts, faces = [], []
    wv = GX * STRAP_W / 2
    for i, p in enumerate(P):
        verts += [p - wv, p + wv]
        if i: faces.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    me.from_pydata([v[:] for v in verts], [], faces)
    uvl = me.uv_layers.new(name="UV")
    for f in me.polygons:
        for li in f.loop_indices:
            vi = me.loops[li].vertex_index; i = vi // 2
            uvl.data[li].uv = (vi % 2, (40 - L[i]) if L[i] < 40 else -L[i])   # hook-and-loop at the radial end
    o = bpy.data.objects.new("strap", me); bpy.context.scene.collection.objects.link(o)
    for f in me.polygons: f.use_smooth = True
    m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = STRAP_T; m.offset = 0; m.use_even_offset = True
    m = o.modifiers.new("b", "BEVEL"); m.width = 0.0004; m.segments = 2
    me.materials.append(mat)
    return o

# ---------------------------------------------------------------------------------------------
# Shots
def floor_sweep(mat, w=4.0, depth=3.0, height=2.2, r=0.6):
    """A paper sweep: flat floor running into a curved wall (Y+ at the back)."""
    me = bpy.data.meshes.new("sweep"); verts, faces = [], []
    prof = [(y, 0.0) for y in np.linspace(-depth, 0, 8)]
    prof += [(r * math.sin(a), r - r * math.cos(a)) for a in np.linspace(0, math.pi / 2, 16)[1:]]
    prof += [(r, z) for z in np.linspace(r, height, 6)[1:]]
    for x in (-w / 2, w / 2):
        verts += [(x, y, z) for y, z in prof]
    n = len(prof)
    for j in range(n - 1): faces.append((j, j + 1, n + j + 1, n + j))
    me.from_pydata(verts, [], faces)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new("sweep", me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    return o

def device_upright(M, pose, yaw):
    """The device standing on the proximal brim of the gauntlet (forearm axis vertical, fingers up),
    turned by yaw about the vertical, lowest point on Z = 0."""
    root = Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(-90), 4, "Y") @ Matrix.Scale(0.001, 4)
    D = load_device(M, pose, root)
    zmin = min((o.matrix_world @ v.co).z for o in D.values() if o.type == "MESH" for v in o.data.vertices)
    for o in D.values(): o.matrix_world = Matrix.Translation((0, 0, -zmin)) @ o.matrix_world
    upd()
    return D

def bbox(D):
    return [o.matrix_world @ Vector(c) for o in D.values() for c in o.bound_box]

def mid(P):
    A = np.array([p[:] for p in P]); return Vector((A.min(0) + A.max(0)) / 2)

def mdir(v):
    """A direction of the model (gauntlet frame) in the studio set."""
    return (Matrix.Rotation(math.radians(HERO_YAW), 3, "Z") @ Matrix.Rotation(math.radians(-90), 3, "Y") @ Vector(v)).normalized()

def paper_mat():
    m, nt, b = principled("paper")
    b.inputs["Base Color"].default_value = srgb((168, 164, 158)); b.inputs["Roughness"].default_value = 0.92
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = node(nt, "ShaderNodeTexNoise", Scale=600.0, Detail=6.0); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = node(nt, "ShaderNodeBump", Strength=0.05, Distance=0.0002)
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

def studio_lights(c, key_dir, scale=1.0):
    """Large soft key, a strip rim behind, a white card fill (product photography)."""
    k = Vector(key_dir).normalized()
    area_light("key", c + k * 1.6 * scale, c, 110 * scale ** 2, 1.4 * scale, 1.0 * scale, 5200)
    rim = Vector((-k.x, -k.y, 0)).normalized() * 1.3 + Vector((0, 0, 0.9))
    area_light("rim", c + rim * scale, c, 70 * scale ** 2, 0.25 * scale, 1.6 * scale, 6000)
    fill = Vector((k.y, -k.x, 0.15)).normalized()
    area_light("fill", c + fill * 1.4 * scale, c, 14 * scale ** 2, 1.6 * scale, 1.6 * scale, 5600)

HERO_POSE, HERO_YAW = 10, 120

def studio_set(M):
    D = device_upright(M, HERO_POSE, HERO_YAW)
    floor_sweep(paper_mat()).location = (0, 0.35, 0)
    hdri_world("studio_small_09", 0.3, math.radians(40))
    return D

def device_lying(M, pose, yaw, roll):
    """The device lying on its ulnar side (thumb side up), rolled by roll towards the dorsal side and
    turned by yaw about the vertical; lowest point on Z = 0."""
    root = (Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(90 + roll), 4, "X")
            @ Matrix.Scale(0.001, 4))
    D = load_device(M, pose, root)
    zmin = min((o.matrix_world @ v.co).z for o in D.values() if o.type == "MESH" for v in o.data.vertices)
    for o in D.values(): o.matrix_world = Matrix.Translation((0, 0, -zmin)) @ o.matrix_world
    upd()
    return D, root

def shot_hero():
    """Product shot: the device lying on its side on the paper, three-quarter view from above,
    filling about two thirds of the frame width."""
    new_scene(); M = make_mats()
    D, root = device_lying(M, 8, -25, -20)
    floor_sweep(paper_mat()).location = (0, 0.45, 0)
    hdri_world("studio_small_09", 0.3, math.radians(40))
    P = bbox(D); c = mid(P)
    view = Vector((0.05, -1.0, 0.62)).normalized()
    cam = camera(c + view, c, 90, 7.1, aspect=(3, 2))
    d = fit_distance(cam, P, 1.42)
    cam.location = c + view * d; cam.data.dof.focus_distance = d
    studio_lights(c, (-0.9, -0.5, 1.0))
    shoot("hero")

def shot_macro():
    new_scene(); M = make_mats()
    D = studio_set(M)
    fing = {k: v for k, v in D.items() if k.startswith(("index", "middle", "ring")) and not k.endswith("_pad")}
    fing = {k: v for k, v in D.items() if k.startswith(("index", "thumb"))}
    P = bbox(fing); tgt = mid(P)
    knu = D["index_prox"].matrix_world @ Vector((30, 9, 0))
    view = (mdir((0.1, 1, -0.45)) + Vector((0, 0, 0.1))).normalized()
    cam = camera(tgt + view, tgt, 100, 5.6, aspect=(4, 5))
    d = fit_distance(cam, P, 1.05)
    cam.location = tgt + view * d; cam.data.dof.focus_distance = (knu - cam.location).length
    studio_lights(tgt, (-0.9, -0.7, 0.9), 0.6)
    shoot("macro")

def person_mats(M):
    M["skin"] = skin_mat()
    M["shirt"] = fabric_tex("shirt", "cotton_jersey", (52, 58, 66), 9.0, True, 0.5,
                            asset("makehuman", "data", "clothes", "male_casualsuit06", "male_casualsuit06_normal.png"))
    M["jeans"] = jeans_mat()
    M["webbing"] = webbing_mat()
    M["ceramic"] = ceramic_mat()

def nelder_mead(f, x0, step, iters=300):
    n = len(x0); X = [np.array(x0, float)] + [np.array(x0, float) + np.eye(n)[k] * step[k] for k in range(n)]
    Fv = [f(x) for x in X]
    for it in range(iters):
        o = np.argsort(Fv); X = [X[k] for k in o]; Fv = [Fv[k] for k in o]
        c = np.mean(X[:-1], 0); xr = c + (c - X[-1]); fr = f(xr)
        if fr < Fv[0]:
            xe = c + 2 * (c - X[-1]); fe = f(xe)
            X[-1], Fv[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < Fv[-2]: X[-1], Fv[-1] = xr, fr
        else:
            xc = c + 0.5 * (X[-1] - c); fc = f(xc)
            if fc < Fv[-1]: X[-1], Fv[-1] = xc, fc
            else:
                X = [X[0]] + [X[0] + 0.5 * (x - X[0]) for x in X[1:]]; Fv = [Fv[0]] + [f(x) for x in X[1:]]
    k = int(np.argmin(Fv)); return X[k], Fv[k]

CANS = {"330 ml": (33.0, 115.0), "250 ml slim": (26.5, 115.0)}           # radius, height (mm)
def plan_grasp():
    """Power grasp round a drink can, from the exported meshes (gauntlet frame, mm). For each can
    size and each pose from 0.6 to 1, the can (a cylinder, axis free near the palm's width) is placed
    where no device point is closer than 0.3 mm to its axis than its radius, and where the worst
    distance from a pad to its surface is smallest. Returns the best (can, pose) with its gaps."""
    ARR = {fn[:-4]: stl_np(os.path.join(scene_dir, fn)) for fn in os.listdir(scene_dir) if fn.endswith(".stl")}
    best = None
    for k in range(24, 41, 2):
        F = FR[k]
        P = {part: (np.c_[V, np.ones(len(V))] @ np.array(part_matrix(F, part)).T)[:, :3] for part, (V, T) in ARR.items()}
        allp = np.concatenate(list(P.values()))
        pads = [P[d + "_pad"] for d in DIGITS]
        palmar = np.concatenate([P[q] for q in ("palm_cover", "palm_plate") if q in P])   # the palm's underside
        pc = np.mean([q.mean(0) for q in pads], 0)
        for name, (R, H) in CANS.items():
            def geom(x):
                a1, a2, u, v = x
                ax = np.array([math.sin(a1) * math.cos(a2), math.cos(a1) * math.cos(a2), math.sin(a2)])
                e1 = np.cross(ax, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
                c = pc + e1 * u + e2 * v
                def rad(Q):
                    d = Q - c; t = d @ ax
                    return np.linalg.norm(d - np.outer(t, ax), axis=1), t
                t0 = float(np.mean([rad(q)[1].mean() for q in pads]))
                rA, tA = rad(allp); sel = np.abs(tA - t0) < H / 2
                clear = float(rA[sel].min()) - R                             # >= 0.3: nothing inside
                gaps = [float(rad(q)[0].min() - R) for q in pads]
                rP, tP = rad(palmar); selP = np.abs(tP - t0) < H / 2
                palm = float(rP[selP].min()) - R if selP.any() else 99.0     # can surface to the palm plates
                return clear, gaps, ax, c, t0, palm
            def obj(x):
                clear, g, ax, c, t0, palm = geom(x)
                # a power grasp: the can lies in the palm (small palm gap) and the pads close on it
                return max(g) + 0.2 * float(np.mean(g)) + 0.6 * palm + 60 * max(0.0, 0.3 - clear)
            bk = None
            for u0 in (-30, 0, 30):
                for v0 in (-30, 0, 30):
                    for a20 in (-0.2, 0.2):
                        x, fv = nelder_mead(obj, [0, a20, u0, v0], [0.15, 0.15, 8, 8])
                        if bk is None or fv < bk[1]: bk = (x, fv)
            clear, g, ax, c, t0, palm = geom(bk[0])
            ok = clear >= 0.29
            log("grasp pose %.3f, can %s: clearance %.2f mm, palm gap %.2f mm, axis %s, pad gaps (index middle ring little thumb) %s mm%s"
                % (F["pose"], name, clear, palm, np.round(ax, 2), np.round(g, 2), "" if ok else "  [rejected: intersects]"))
            if ok and (best is None or bk[1] < best[8]): best = (k, name, R, g, ax, c, t0, H, bk[1], palm)
    return best

def make_can(R, H):
    """A plain, unbranded drink can (mm, axis Z, base at Z = 0): brushed aluminium, domed base,
    necked top with a lid and a ring pull."""
    prof = [(0, 4.5), (R - 9, 2.2), (R - 6, 0.0), (R - 3.5, 0.0), (R - 0.6, 2.5), (R, 7.0), (R, H - 13), (R - 1.5, H - 8),
            (R - 5.5, H - 2.2), (R - 5.6, H - 0.4), (R - 6.8, H), (R - 7.6, H - 1.2), (R - 8.0, H - 3.0), (0, H - 3.0)]
    me = lathe("can", prof)
    o = bpy.data.objects.new("can", me); bpy.context.scene.collection.objects.link(o)
    m, nt, b = principled("aluminium")
    b.inputs["Base Color"].default_value = srgb((214, 216, 220)); b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.28; b.inputs["Anisotropic"].default_value = 0.7
    tg = nt.nodes.new("ShaderNodeTangent"); tg.direction_type = "RADIAL"; tg.axis = "Z"
    nt.links.new(tg.outputs[0], b.inputs["Tangent"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = node(nt, "ShaderNodeTexNoise", Detail=4.0); br.inputs["Scale"].default_value = 1.0
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.02, 0.02, 30.0)   # streaks round the can
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    mr = node(nt, "ShaderNodeMapRange"); mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.22, 0.34
    nt.links.new(br.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    me.materials.append(m)
    # ring pull: a flat ring on the lid, offset from the centre
    tab = bpy.data.meshes.new("tab"); bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=False, radius=6.5, segments=32)
    bmesh.ops.create_circle(bm, cap_ends=False, radius=3.8, segments=32)
    bm.verts.ensure_lookup_table(); outer, inner = bm.verts[:32], bm.verts[32:]
    for k in range(32): bm.faces.new((outer[k], outer[(k + 1) % 32], inner[(k + 1) % 32], inner[k]))
    bm.to_mesh(tab); bm.free()
    t = bpy.data.objects.new("tab", tab); bpy.context.scene.collection.objects.link(t); t.parent = o
    t.location = (0, R * 0.3, H - 2.6)
    s_ = t.modifiers.new("t", "SOLIDIFY"); s_.thickness = 0.5
    tab.materials.append(m)
    return o

def shot_grip():
    """Power grasp (all digits closing together) round a plain drink can, as planned by plan_grasp;
    forearm level in front of the body, elbow about 90 degrees, palm facing the body's midline."""
    new_scene()
    k, name, R, gaps, ax, c, t0, H, _, palm = plan_grasp()
    log("grip: pose %.3f, can %s (diameter %.0f mm), palm gap %.2f mm, pad gaps index %.2f, middle %.2f, ring %.2f, little %.2f, thumb %.2f mm"
        % (FR[k]["pose"], name, 2 * R, palm, *gaps))
    for o in list(bpy.context.scene.objects): bpy.data.objects.remove(o, do_unlink=True)
    axv = Vector(ax)
    pitch = math.asin(max(-0.6, min(0.6, axv.x)))                      # forearm pitched so that the can stands upright
    h = Vector((0.12, -1, 0)).normalized(); up = Vector((0, 0, 1))
    FA = h * math.cos(pitch) + up * math.sin(pitch)
    e1 = Vector((1, 0, 0)); e2 = (axv - e1 * axv.x).normalized(); e3 = e1.cross(e2)
    f1 = FA; f2 = (up - FA * up.dot(FA)).normalized(); f3 = f1.cross(f2)
    Z = Vector((0, 0, 1)); back = f1 * Z.dot(e1) + f2 * Z.dot(e2) + f3 * Z.dot(e3)
    person, G, D, J, M = person_scene((-0.06, -0.10, -1), FA, back, k)
    zg = axv.normalized(); xg = Vector((1, 0, 0)); xg = (xg - zg * xg.dot(zg)).normalized(); yg = zg.cross(xg)
    Mg = Matrix.Translation(Vector(c) + zg * (t0 - H / 2)) @ Matrix((xg, yg, zg)).transposed().to_4x4()
    can = make_can(R, H)
    can.matrix_world = G @ Mg; upd()
    cb = bvh_of([can])
    hits = {kk: len(cb.overlap(bvh_of([o]))) for kk, o in D.items() if o.type == "MESH"}
    hits["person"] = len(cb.overlap(bvh_of([person])))
    log("grip: can axis %.1f deg from vertical; intersecting triangle pairs: %s"
        % (math.degrees((can.matrix_world.to_3x3() @ Vector((0, 0, 1))).angle(up)), {kk: v for kk, v in hits.items() if v} or "none"))
    lp = hdri_peak("lebombo", math.radians(150))
    hdri_world("lebombo", 1.0, math.radians(150))
    cm = can.matrix_world @ Vector((0, 0, H / 2))
    # from the thumb side and a little above: the thumb lies over the can, which shows above and below the fist
    radial = (G.to_3x3() @ Vector((0, 1, 0))).normalized()
    view = (radial * float(os.environ.get("GRIP_RADIAL", "1.0")) + Vector((-0.35, -0.55, 0.35))).normalized()
    cam = camera(cm + view * 0.8, cm, 85, 3.5, aspect=(4, 5))
    pts = bbox({kk: v for kk, v in D.items() if not kk.startswith("tendon")}) + [can.matrix_world @ Vector(b) for b in can.bound_box]
    d = fit_distance(cam, pts, 1.3)
    cam.location = cm + view * d
    cam.data.dof.focus_distance = (cm - cam.location).length
    area_light("window", cm + lp * 2.5, cm, 900, 1.6, 2.2, 6200)
    area_light("bounce", cm + Vector((view.y, -view.x, -0.2)).normalized() * 1.2, cm, 60, 1.5, 1.5, 4800)
    shoot("grip")

def shot_table():
    new_scene()
    pose = 4
    # hand relaxed on its ulnar side (thumb up, back of the hand outwards), forearm level, resting on
    # the counter with the little-finger edge of the hand
    FA = Vector((0.20, -1, -0.03)).normalized()
    person, G, D, J, M = person_scene((-0.10, -0.10, -1), FA, (-1, 0, 0), pose)
    # counter: top just under the lowest point of the device and the forearm in front of the body
    devV = np.concatenate([mesh_arrays(o)[0] for k, o in D.items() if o.type == "MESH"])
    Vb = mesh_arrays(person)[0]
    elbow = J["lowerarm01.R"]
    torso = Vb[(Vb[:, 2] > 0.85 * ZS) & (Vb[:, 2] < 1.15 * ZS) & (np.abs(Vb[:, 0]) < 0.17)]
    front = torso[:, 1].min()
    fa = Vb[(Vb[:, 1] < front - 0.03) & (np.linalg.norm(Vb[:, :2] - np.array(elbow[:2]), axis=1) < 0.4)]
    ztop = min(devV[:, 2].min(), fa[:, 2].min() if len(fa) else 9)
    back_y = front - 0.03
    top = bpy.data.objects.new("counter", bpy.data.meshes.new("counter")); bpy.context.scene.collection.objects.link(top)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(top.data); bm.free()
    top.scale = (2.2, 0.75, 0.04); top.location = (elbow.x + 0.25, back_y - 0.375, ztop - 0.02)
    bv = top.modifiers.new("b", "BEVEL"); bv.width = 0.004; bv.segments = 3
    top.data.materials.append(wood_mat())
    cab = bpy.data.objects.new("cabinet", bpy.data.meshes.new("cabinet")); bpy.context.scene.collection.objects.link(cab)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(cab.data); bm.free()
    cab.scale = (2.1, 0.66, ztop - 0.04); cab.location = (elbow.x + 0.25, back_y - 0.36, (ztop - 0.04) / 2)
    cab.data.materials.append(simple("cabinet", (228, 226, 220), 0.55))
    floor = bpy.data.objects.new("floor", bpy.data.meshes.new("floor")); bpy.context.scene.collection.objects.link(floor)
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=4.0); bm.to_mesh(floor.data); bm.free()
    floor.data.materials.append(simple("floor", (150, 118, 88), 0.45))
    hand_c = sum(bbox({k: v for k, v in D.items() if k in ("palm", "middle_dist")}), Vector()) / 16
    mug = make_mug(M["ceramic"])
    mug.matrix_world = Matrix.Translation((hand_c.x + 0.16, back_y - 0.13, ztop)) @ Matrix.Rotation(math.radians(200), 4, "Z") @ Matrix.Scale(0.001, 4)
    lp = hdri_peak("lebombo", math.radians(95))
    hdri_world("lebombo", 1.0, math.radians(95))
    chest = 0.74 * STATURE
    sel = Vb[(Vb[:, 2] > ztop - 0.05) & (Vb[:, 2] < chest)]
    pts = [Vector(p) for p in sel[::9]] + bbox({k: v for k, v in D.items() if not k.startswith("tendon")})
    pts += [hand_c + Vector((dx, -0.22, -0.03)) for dx in (-0.2, 0.3)]
    view = Vector((-0.6, -1.0, 0.18)).normalized()
    tgt = mid(pts)
    cam = camera(tgt + view * 2, tgt, 85, 2.8, focus=hand_c, aspect=(3, 2))
    d = fit_distance(cam, pts, 1.08)
    cam.location = tgt + view * d; cam.data.dof.focus_distance = (hand_c - cam.location).length
    area_light("window", hand_c + lp * 3.0, hand_c, 1400, 2.0, 2.6, 6300)
    shoot("table")

for s in SHOTS:
    log("shot", s)
    {"hero": shot_hero, "macro": shot_macro, "grip": shot_grip, "table": shot_table}[s]()
log("done")
