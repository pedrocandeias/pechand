# pechand-version: 0.55.0 (2026-12-01)
"""Check the parametric FreeCAD port against openscad/pechand.scad, part by part, case by case.

Run from the repository root with the system Python (needs trimesh and manifold3d), after
tools/freecad/build_parametric.py:

    python3 tools/freecad/check_parametric.py

Environment: OPENSCAD (default /home/pec/bin/openscad, else `openscad`), FREECADCMD (default
`freecad.cmd`), PECHAND_FCSTD (default exports/freecad/pechand-parametric.FCStd),
PECHAND_SCRATCH (default exports/_fc; must be readable by the FreeCAD snap, so not /tmp),
PECHAND_CASES (comma separated case names; default all), PECHAND_SWEEP (0 = none, or the first
aliases of the sweeps to run; default all). With the palm in the document a full run takes hours:
any digit dimension recomputes the palm (about a minute).

For every case in CASES and every part the case lists, the script
  1. exports the OpenSCAD part with the case's values (-D), in print orientation;
  2. in ONE FRESH FreeCAD process per run, opens the saved .FCStd once, sets the same values in
     the `Params` spreadsheet (putting back those of the previous case), recomputes, and records: objects in error, shape validity, number of
     solids, exact volume and bounding box, recompute time, and a fine tessellation;
  3. compares the two: bounding box, volume, the symmetric difference volume (both cuts,
     Manifold booleans on the OpenSCAD mesh and the FreeCAD tessellation), and the largest
     distance between the two surfaces (8000 sampled points each way; "dev mm", reported only).
  4. unless PECHAND_SWEEP=0, steps the parameters in SWEEPS in FreeCAD alone and reports any step
     that leaves an object in error, an empty boolean or a part that is not one solid.
The FreeCAD stage also lists the object types (no scripted FeaturePython objects allowed) and
checks that every listed part of a non-default case differs from its default solid.

This compares geometry only. It is no mechanical, ergonomic or clinical validation.
"""
import json
import os
import subprocess
import sys
import time

DIGITS = ["index", "middle", "ring", "little", "thumb"]
FPROX = [d + "_prox" for d in DIGITS[:4]]
PROX = FPROX + ["thumb_prox"]
FPINS = [d + "_pin" for d in DIGITS[:4]]
KPINS = ["knuckle_pin_r", "knuckle_pin_u"]
TPINS = ["thumb_pin", "thumb_base_pin"]
PINS = FPINS + TPINS + KPINS
DIST = [d + "_dist" for d in DIGITS]
FDIST = DIST[:4]
PADS = [d + "_pad" for d in DIGITS]
PRISM = ["act_slider", "act_cover", "coupon", "coupon_lid"]
PALM = ["palm", "palm_cover", "palm_pad"]
GAUNT = ["gauntlet"]
ALL = PROX + DIST + PADS + PINS + ["wrist_pin"] + PRISM + PALM + GAUNT
# vector parameters of pechand.scad and their defaults; the spreadsheet holds <name>_<index>
VECTORS = {"finger_prox_len": [42, 46, 43, 34], "finger_dist_len": [40, 44, 41, 32],
           "finger_width": [17, 18, 17, 15], "finger_thick": [14, 14.5, 14, 13]}
FOREARM_SECTIONS = [[12, 58, 40, 2.8], [75, 68, 52, 2.6], [135, 80, 64, 2.5]]      # the cells fs<row>_<d|w|h|e>


def vec(name, values):
    return {"%s_%d" % (name, i): v for i, v in enumerate(values)}


# (case, spreadsheet cells, parts compared, values passed to OpenSCAD only)
# The OpenSCAD-only values are parameters that the FreeCAD document does not have; they are
# needed where an assert() of pechand.scad about ANOTHER part rejects the case (wide fingers
# do not fit the default palm, the gauntlet sections do not fit another wrist, ...). They do not
# enter the parts compared: auto_fit stays false except in the wrist_big case, where the only part
# compared is the wrist pin, which depends on the wrist size factor and not on auto_fit.
CASES = [
    ("default", {}, ALL, {}),
    ("finger_len", vec("finger_prox_len", [50, 52, 47, 38]), FPROX + FDIST + PADS[:4] + FPINS, {}),
    ("finger_dist_len", vec("finger_dist_len", [46, 48, 45, 36]), FPROX + FDIST + PADS[:4] + FPINS, {}),
    ("finger_wide_thick", dict(vec("finger_width", [19, 19.5, 18.5, 16.5]), **vec("finger_thick", [15.5, 16, 15, 14])),
     FPROX + FDIST + PADS[:4] + FPINS + KPINS, {"palm_width": 80, "palm_thick": 17.5}),
    ("all_digits_x1.1", dict(vec("finger_width", [18.7, 19.8, 18.7, 16.5]), thumb_width=20.9, thumb_thick=16.5,
                             **vec("finger_thick", [15.4, 15.95, 15.4, 14.3])), PROX + DIST + PADS + PINS + ["coupon"],
     {"palm_width": 80, "palm_thick": 18}),
    ("index_small", {"finger_prox_len_0": 36, "finger_width_0": 15.5, "finger_thick_0": 13.2, "pip_rest_flex": 30},
     PROX + DIST + ["index_pad"] + PINS, {}),
    ("exp_3.2", {"finger_exp": 3.2}, PROX + DIST + PADS, {}),
    ("exp_2.5", {"finger_exp": 2.5}, PROX + DIST + PADS, {}),
    ("exp_4", {"finger_exp": 4}, PROX + DIST + PADS, {}),
    ("taper_0.8", {"finger_taper": 0.8}, PROX + DIST + PADS + FPINS + ["thumb_pin"], {}),
    ("tip_thick_0.4", {"finger_tip_thick": 0.4}, DIST + PADS, {}),
    ("tip_thick_0.8", {"finger_tip_thick": 0.8}, DIST + PADS, {}),
    ("finger_limits", {"pip_flex_max": 70, "pip_rest_flex": 10, "mcp_flex_max": 60}, FPROX + FDIST, {}),
    ("finger_limits_wide", {"pip_flex_max": 90, "pip_rest_flex": 0, "mcp_flex_max": 90}, FPROX + FDIST, {}),
    ("finger_limits_narrow", {"pip_flex_max": 40, "pip_rest_flex": 35, "mcp_flex_max": 40}, FPROX + FDIST, {}),
    ("finger_pip_56", {"pip_flex_max": 56}, FPROX + FDIST, {}),
    ("finger_rest_30", {"pip_rest_flex": 30}, FPROX, {}),
    ("finger_rest_33", {"pip_rest_flex": 33}, FPROX, {}),
    ("thumb_len", {"thumb_prox_len": 42}, ["thumb_prox", "thumb_dist", "thumb_pad", "thumb_pin"], {}),
    ("thumb_dist_len", {"thumb_dist_len": 38}, ["thumb_prox", "thumb_dist", "thumb_pad", "thumb_pin"], {}),
    ("thumb_wide_thick", {"thumb_width": 21, "thumb_thick": 16.5}, ["thumb_prox", "thumb_dist", "thumb_pad"] + TPINS, {}),
    ("thumb_limits", {"thumb_mcp_flex_max": 60, "thumb_ip_flex_max": 70, "thumb_ip_rest_flex": 5}, ["thumb_prox", "thumb_dist"], {}),
    ("thumb_limits_narrow", {"thumb_mcp_flex_max": 25, "thumb_ip_flex_max": 25, "thumb_ip_rest_flex": 30}, ["thumb_prox"], {}),   # thumb_dist: no change below about 55 degrees,
    ("thumb_ip_90", {"thumb_ip_flex_max": 90}, ["thumb_prox", "thumb_dist"], {}),
    ("pin_d_ref_3.7", {"pin_d_ref": 3.7, "tendon_axis_offset": 3.9}, PROX + DIST + PINS + ["coupon"], {}),
    ("snap_refs", {"snap_lip_ref": 0.3, "snap_head_ref": 1.3, "snap_barb_ref": 1.4}, PROX + DIST + PINS, {}),
    ("pin_flat_0.7", {"pin_flat_ratio": 0.7}, PINS + ["wrist_pin"], {}),
    ("gaps", {"joint_gap": 0.5, "side_gap": 0.4, "finger_gap": 2.5}, PROX + DIST + KPINS, {"palm_width": 76}),
    ("tendon_elastic", {"tendon_hole_d": 1.8, "elastic_d": 1.6, "elastic_w": 2.4}, PROX + DIST, {}),
    ("anchor_big", {"anchor_d": 5.2, "anchor_bar_w": 2.8, "anchor_bar_h": 2.2, "knot_d": 5}, DIST + PADS, {}),
    ("anchor_small", {"anchor_d": 4.5, "anchor_bar_w": 2, "anchor_bar_h": 1.6, "knot_d": 3.9}, DIST + PADS, {}),
    ("wrist_big", {"wrist_width": 66, "wrist_thick": 46}, ["wrist_pin"], {"auto_fit": "true"}),
    ("wrist_small", {"wrist_width": 50, "wrist_thick": 34, "arm_t": 7}, ["wrist_pin"], {}),
    # tensioner slider and lid, calibration coupon. Only the parameters these four parts read: act_pitch,
    # pin_run_clear and pin_press_allow do not enter them. The last two cases change constants of
    # pechand.scad that are not Customizer parameters.
    ("slider_clear_0.35", {"slide_clear": 0.35}, ["act_slider"], {"act_pitch": 9.5, "act_width": 52}),
    ("slider_clear_0.3", {"slide_clear": 0.3}, ["act_slider"], {}),
    ("slider_clear_0.15", {"slide_clear": 0.15}, ["act_slider"], {}),
    ("knot_tendon_big", {"knot_d": 5, "tendon_hole_d": 2.2, "pin_run_clear": 0.05}, ["act_slider", "coupon"], {"palm_dorsal_t": 5}),
    ("tendon_hole_1.6", {"tendon_hole_d": 1.6}, ["act_slider", "coupon"], {}),
    ("screw_nut", {"screw_d": 3.5, "nut_af": 6, "nut_h": 2.8, "hole_comp": 0.3, "tendon_axis_offset": 3.9}, ["act_slider", "coupon", "coupon_lid"], {}),
    ("hole_comp_0", {"hole_comp": 0}, ["act_slider", "coupon", "coupon_lid"], {}),
    ("act_wide_long", {"act_width": 56, "act_len": 50}, ["act_cover"], {}),
    ("act_len_45", {"act_len": 45}, ["act_cover"], {}),
    ("coupon_fits", {"cover_fit": 0.3, "screw_pilot_d": 2.4, "pin_d_ref": 3.3, "snap_lip_ref": 0.3}, ["coupon"], {}),
    ("cover_fit_0.1", {"cover_fit": 0.1}, ["coupon"], {}),
    ("lid_constants", {"lid_t": 2.0, "lid_clear": 0.3, "lid_front": 3, "lid_catch": 0.3, "lid_guide": 2.4, "lid_sink": 0.2}, ["act_cover"], {}),
    ("coupon_constants", {"cover_t": 2, "groove_depth": 2.8, "cp_h": 14, "cp_w": 24}, ["coupon", "coupon_lid"], {}),
    ("wrist_pin_refs", {"wrist_pin_d_ref": 7, "arm_t": 6.5, "lug_t_ref": 5, "wrist_pin_lip_ref": 0.7}, ["wrist_pin"], {}),
]
# Robustness sweeps (FreeCAD only, no OpenSCAD comparison): one parameter (or a tied pair) stepped
# through values that move faces onto or past one another. Values outside the Customizer ranges or
# the assert() limits of pechand.scad are included on purpose; only the state of the document is
# judged: no object in error, no empty boolean, every part one valid solid.
# palm cases: palm, palm cover and palm pad; the proximal phalanges are also placed in the palm (MATE).
# Values are chosen inside what the assert()s of pechand.scad accept without auto_fit (a shorter
# palm needs a shorter stump_len; palm_width cannot go below the knuckle row, 71.5 mm; palm_exp
# below 3 and a shallower facet fail the dorsal-run check; thumb_pos_x must stay on the block).
CASES += [(n, c, PALM, x) for n, c, x in [
    ("palm_len_105", {"palm_len": 105}, {}),
    ("palm_len_80", {"palm_len": 80, "stump_len": 32}, {}),
    ("palm_width_84", {"palm_width": 84}, {}),
    ("palm_width_73", {"palm_width": 73}, {}),
    ("palm_thick_20", {"palm_thick": 20}, {}),
    ("palm_exp_3.5", {"palm_exp": 3.5}, {}),
    ("palm_exp_4", {"palm_exp": 4}, {}),
    ("crown_0", {"palm_crown": 0}, {}),
    ("facet_5_crown_2", {"palm_facet_depth": 5, "palm_crown": 2}, {}),
    ("edge_round_0", {"edge_round": 0}, {}),
    ("edge_round_3", {"edge_round": 3}, {}),
    ("ramp_axis", {"knuckle_ramp_len": 20, "palm_back_z": 16, "mcp_axis_z": -3}, {}),
    ("mcp_axis_z_-7", {"mcp_axis_z": -7}, {}),
    ("sweep_8_arch_8", {"knuckle_sweep_angle": 8, "palm_arch_angle": 8}, {}),
    ("sweep_0_arch_0", {"knuckle_sweep_angle": 0, "palm_arch_angle": 0}, {}),
    ("stump_44", {"stump_len": 44}, {}),
    ("stump_30", {"stump_len": 30}, {}),
    ("thumb_pos", {"thumb_pos_x": 64, "thumb_pos_z": -2}, {}),
    ("thumb_angles", {"thumb_abduction": 40, "thumb_pitch": 20, "thumb_opposition": 40}, {}),
    ("wrist_54x37", {"wrist_width": 54, "wrist_thick": 37}, {}),
    ("wrist_62x44", {"wrist_width": 62, "wrist_thick": 44}, {}),
    ("shell_pad", {"shell_t": 4, "pad_t": 4.5, "palm_dorsal_t": 6}, {}),
    ("cover_start_0", {"palm_cover_start": 0}, {}),
    ("cover_start_24", {"palm_cover_start": 24}, {}),
    ("cover_fit_0.35", {"cover_fit": 0.35}, {}),
]]
# gauntlet cases: the gauntlet against OpenSCAD; the slider, the lid and the palm are also placed in or
# against it inside FreeCAD (fit and hinge). forearm_sections is set by the fs<row>_<d|w|h|e> cells.
CASES += [(n, c, GAUNT, x) for n, c, x in [
    ("g_wrist_62x44", {"wrist_width": 62, "wrist_thick": 44}, {}),
    ("g_wrist_54x37", {"wrist_width": 54, "wrist_thick": 37}, {}),
    ("g_act_wide_long", {"act_width": 56, "act_len": 50}, {}),
    ("g_act_pitch_9.5", {"act_pitch": 9.5, "act_width": 52}, {}),
    ("g_act_offset_38", {"act_deck_offset": 38}, {}),
    ("g_shell_pad", {"shell_t": 4, "pad_t": 4.5}, {}),
    ("g_rim_flare", {"rim_round": 0.8, "brim_flare": 4}, {}),
    ("g_sections", {"fs1_w": 72, "fs1_h": 56, "fs2_w": 86, "fs2_h": 68, "fs2_e": 2.3}, {}),
    ("g_arm_t_7", {"arm_t": 7}, {}),
    ("g_tendon_slide", {"tendon_hole_d": 2.4, "slide_clear": 0.3}, {"tendon_axis_offset": 4.05, "finger_thick_3": 14, "palm_dorsal_t": 5}),     # (the digits' bore-wall asserts)
    ("g_strap", {"strap_w": 26, "strap_t": 4.5}, {}),
    ("g_lid_constants", {"lid_t": 2.0, "lid_clear": 0.3, "lid_front": 3, "lid_guide": 2.4}, {}),
]]
G_REGIONS = ["hinge arms: flat faces, pin holes, counterbores", "slider channels, lid pocket and block top", "hinge arms: rims and roots",
             "tensioner block and ramp", "shell skin, rims, cavity and strap slots"]
G_TIGHT = (0, 1)        # regions held to the bounding-box limit (0.05 mm) instead of the 0.5 mm band
MATE = ("default", "palm_len_80", "ramp_axis", "mcp_axis_z_-7", "sweep_8_arch_8", "sweep_0_arch_0", "thumb_pos", "thumb_angles", "palm_thick_20")
REGIONS = ["bed face, cover seat and lip", "wrist lugs and gussets", "radial flank and thumb stub", "knuckle block", "skin, pocket and tendon runs"]

SWEEPS = [
    (("palm_len",), [80, 85, 95, 100, 110]),
    (("palm_width",), [64, 68, 76, 80, 90]),
    (("palm_thick",), [14, 18, 22, 26]),
    (("mcp_axis_z",), [-8, -6, -4, -2]),
    (("knuckle_sweep_angle",), [0, 2, 6, 10]),
    (("palm_arch_angle",), [0, 2, 6, 10]),
    (("thumb_pos_x",), [50, 55, 65]),
    (("thumb_abduction",), [20, 40, 50]),
    (("palm_cover_start",), [0, 16, 20, 30]),
    (("pip_rest_flex", "thumb_ip_rest_flex"), [0, 5, 10, 15, 20, 25, 28, 29, 30, 31, 32, 35]),
    (("pip_flex_max", "thumb_ip_flex_max"), [20, 30, 40, 50, 54, 55, 56, 60, 70, 80, 90]),
    (("mcp_flex_max", "thumb_mcp_flex_max"), [20, 40, 60, 80, 90]),
    (("finger_tip_thick",), [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]),
    (("finger_taper",), [0.5, 0.6, 0.7, 0.8, 0.9, 1.0]),
    (("finger_exp",), [2, 2.5, 3, 3.5, 4]),
    (("anchor_d",), [4.5, 4.8, 5.2, 5.5, 6]),
    (("anchor_bar_w",), [2, 2.6, 3, 3.5, 4]),
    (("anchor_bar_h",), [1.6, 2.2, 2.6, 3]),
    (("knot_d",), [3.5, 4, 5, 5.5, 6]),
    (("slide_clear",), [0.1, 0.2, 0.3, 0.4, 0.5]),
    (("act_width",), [48.5, 55, 62, 70]),
    (("act_len",), [40, 50, 60, 70]),
    (("cover_fit",), [0.05, 0.2, 0.35, 0.5]),
    (("tendon_hole_d",), [1.4, 1.8, 2.2, 2.6, 3]),
    (("hole_comp",), [0, 0.25, 0.5]),
    (("screw_d",), [2.5, 3, 3.5, 4]),
    (("wrist_width",), [50, 54, 62, 66]),
    (("shell_t",), [2, 2.5, 4, 5]),
    (("pad_t",), [0, 1.5, 4.5, 6]),
    (("act_deck_offset",), [22, 26, 40, 60]),
    (("act_pitch",), [8.5, 9.5]),
    (("brim_flare",), [0, 1, 3.5, 5]),
    (("rim_round",), [0, 0.5, 1, 2]),
    (("arm_t",), [3, 4.5, 7, 8]),
    (("fs1_w",), [62, 72, 78]),
]
if os.environ.get("PECHAND_CASES"):
    CASES = [c for c in CASES if c[0] == "default" or c[0] in os.environ["PECHAND_CASES"].split(",")]
if os.environ.get("PECHAND_PARTS"):       # compare only these parts (cases without any of them are dropped)
    _keep = os.environ["PECHAND_PARTS"].split(",")
    CASES = [(n, c, [p for p in parts if p in _keep], x) for n, c, parts, x in CASES]
    CASES = [c for c in CASES if c[2]]
LIMITS = {"bbox": 0.05, "volume": 1.0, "symdiff": 2.0, "band": 0.5}     # mm, %, %, mm (band: palm, cover and pad, reported per region)

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FCSTD = os.path.abspath(os.environ.get("PECHAND_FCSTD", os.path.join(ROOT, "exports", "freecad", "pechand-parametric.FCStd")))
SCRATCH = os.path.abspath(os.environ.get("PECHAND_SCRATCH", os.path.join(ROOT, "exports", "_fc")))


SOLIDS = ("Part::Cut", "Part::Common", "Part::MultiFuse", "Part::MultiCommon", "Part::Extrusion", "Part::Loft", "Part::Revolution",
          "Part::Box", "Part::Cylinder", "Part::Sphere", "Part::Cone", "Part::Mirroring", "Part::Prism")


def errors(doc):
    """Objects in error, null or invalid shapes, empty booleans (objects named *_2d are planar: one face)."""
    bad = [o.Name for o in doc.Objects if not o.isValid()]
    bad += [o.Name for o in doc.Objects if o.TypeId.startswith("Part::") and (o.Shape.isNull() or not o.Shape.isValid())]
    bad += [o.Name for o in doc.Objects if o.TypeId in SOLIDS and not o.Name.endswith("_2d") and not o.Shape.isNull() and not o.Shape.Solids]
    bad += [o.Name for o in doc.Objects if o.Name.endswith("_2d") and not o.Shape.isNull() and len(o.Shape.Faces) != 1]
    for o in doc.Objects:               # solve() marks a sketch touched: purge, or the next recompute redoes the document
        if o.TypeId == "Sketcher::SketchObject":
            if o.solve() != 0:
                bad.append(o.Name)
            else:                       # errors() runs right after a recompute, so nothing else is pending
                o.purgeTouched()
    import Part
    for o in doc.Objects:               # a fuse that lost one of its members
        if o.TypeId == "Part::MultiFuse" and o.Name not in bad and o.Shape.Volume < 0.999 * max(Part.getShape(c).Volume for c in o.Shapes):
            bad.append(o.Name)
    return sorted(set(bad))


def palm_measure(doc, sheet, mate, gaps):
    """Measured on the FreeCAD shapes, in the palm frame (runs inside FreeCAD)."""
    import FreeCAD as App
    import Part

    def cell(a):
        v = sheet.get(a)
        return float(getattr(v, "Value", v))

    def bare(name):
        sh = doc.getObject(name).Shape.copy()
        sh.Placement = App.Placement()
        return sh

    palm = bare("palm")
    out = {"cells": {a: cell(a) for a in ("z_cut", "cover_x0", "palm_x0", "pw_x", "y_lug0", "palm_len", "Re_max", "joint_gap", "palm_run",
                                           "lighten_wall", "palm_cover_t", "cover_fit", "pad_margin", "pin_hold_d", "wrist_hole_d", "po0_hy")},
           "holes": [], "mate": []}
    out["cells"]["wall_min"] = min(cell("po%d_hy" % k) for k in range(3, 20))
    frames = {"r": doc.palm_trim_r.Placement, "u": doc.palm_trim_u.Placement, "t": doc.palm_shoulder_t.Placement}
    # round holes: diameter and axis of the cylindrical faces found on the palm, against Params
    for label, pl, d in (("knuckle pin hole, radial group", frames["r"], cell("pin_hold_d")), ("knuckle pin hole, ulnar group", frames["u"], cell("pin_hold_d")),
                         ("thumb base pin hole", frames["t"], cell("pin_hold_d")), ("wrist pin hole", App.Placement(), cell("wrist_hole_d"))):
        org, ax = pl.Base, pl.Rotation.multVec(App.Vector(0, 1, 0))
        best = None
        for f in palm.Faces:
            if f.Surface.__class__.__name__ != "Cylinder" or abs(2 * f.Surface.Radius - d) > 0.3:
                continue
            off = (f.Surface.Center - org).cross(f.Surface.Axis).Length          # distance of the frame origin from the face's axis
            tilt = abs(f.Surface.Axis.cross(ax).Length)
            if off < 0.5 and tilt < 0.02 and (best is None or f.Area > best[0]):
                best = (f.Area, 2 * f.Surface.Radius - d, off, tilt)
        out["holes"].append([label, d] + (list(best[1:]) if best else [None, None, None]))
    # cover in its seat and pad on the cover: same frame, no layout placement
    cover, pad = bare("palm_cover"), bare("palm_pad")
    out["cover_overlap"] = palm.common(cover).Volume
    out["cover_gap_min"] = palm.distToShape(cover)[0]
    mouth = doc.palm_mouth_2d.Shape

    def band(inner, outer):          # distance from points along the inner outline to the outer outline
        d = [Part.Vertex(pt).distToShape(outer)[0] for e in inner.Edges for pt in e.discretize(Number=max(2, int(e.Length / 0.5) + 1))]
        return [min(d), max(d)]
    out["cover_to_mouth"] = band(doc.palm_cover_body_outline_2d.Shape.Wires[0], mouth.Wires[0])
    out["cover_bevel_to_seat"] = [band(doc.getObject("palm_cover_body_bevel_outline_%d_2d" % k).Shape.Wires[0],
                                       doc.getObject("palm_seat_outline_%d_2d" % k).Shape.Wires[0]) for k in (1, 2, 3, 4)]
    out["cover_to_lip"] = band(doc.palm_cover_body_lip_outline_2d.Shape.Wires[0], doc.palm_lip_outline_2d.Shape.Wires[0])
    out["pad_to_cover"] = band(doc.palm_pad_outline_2d.Shape.Wires[0], doc.palm_pad_cover_outline_2d.Shape.Wires[0])
    # proximal phalanges in their joint frames, at rest and at full flexion: Mp(i, c) = Mf(i) * Ry(c * dFlex1[i])
    if mate:
        for i, digit in enumerate(DIGITS):
            f = frames["t"] if i == 4 else frames["r" if i < 2 else "u"].multiply(App.Placement(App.Vector(0, cell("dyl_%d" % i), 0), App.Rotation()))
            for c in (0, 1):
                prox = bare(digit + "_prox")
                prox.Placement = f.multiply(App.Placement(App.Vector(), App.Rotation(App.Vector(0, 1, 0), c * cell("dFlex1_%d" % i))))
                out["mate"].append([digit, c, palm.common(prox).Volume, palm.distToShape(prox)[0] if gaps else None])
    return out


def gauntlet_measure(doc, sheet):
    """Cells for the regions of the comparison, and three checks inside FreeCAD: a slider in a channel,
    the lid in its pocket, and the palm on the hinge at rest and at full wrist flexion."""
    import FreeCAD as App

    def cell(a):
        v = sheet.get(a)
        return float(getattr(v, "Value", v))

    def bare(name):
        s = doc.getObject(name).Shape.copy()
        s.Placement = App.Placement()
        return s

    out = {"cells": {a: cell(a) for a in ("z_cut", "g_d0", "y_arm0", "arm_t", "lug_r", "edge_r", "wrist_cb_d", "arm_blend_len", "blk_xr",
                                          "blk_yf", "blk_z0", "ramp_d0", "dk_x0", "z_deck", "dk_c", "dk_s", "act_len", "act_width",
                                          "act_edge", "act_floor", "act_top", "adj_access", "slide_clear", "lid_clear", "wrist_flex_max",
                                          "act_pitch", "act_h", "lid_plate_t", "slider_len", "act_wall_end")}}
    k = out["cells"]
    g = bare("gauntlet")
    deck = App.Placement(App.Vector(k["dk_x0"], 0, k["z_deck"]), App.Rotation(App.Vector(0, 1, 0), cell("deck_ang")))
    if doc.getObject("act_slider"):
        out["slider"] = []
        L = k["act_len"] - 2 * k["act_wall_end"]
        for j in (-2, 0, 2):
            for where, x in (("loading window", -L / 2 + k["slider_len"] / 2 + 0.25), ("under the lips, front", L / 2 - k["slider_len"] / 2 - 0.25)):
                sl = bare("act_slider")
                sl.Placement = deck.multiply(App.Placement(App.Vector(x, j * k["act_pitch"], k["act_floor"]), App.Rotation()))
                out["slider"].append([j, where, g.common(sl).Volume, g.distToShape(sl)[0]])
    if doc.getObject("act_cover"):
        # act_cover is modelled top face down; in the pocket its underside lies on the pocket floor (deck z = act_h)
        lid = bare("act_cover")
        lid.Placement = deck.multiply(App.Placement(App.Vector(0, 0, k["act_h"] + k["lid_plate_t"]), App.Rotation(App.Vector(1, 0, 0), 180)))
        out["lid"] = [g.common(lid).Volume, g.distToShape(lid)[0]]
        lid.Placement = deck.multiply(App.Placement(App.Vector(0, 0, k["act_h"] + k["lid_plate_t"] + 0.02), App.Rotation(App.Vector(1, 0, 0), 180)))
        out["lid"] += [g.common(lid).Volume, g.distToShape(lid)[0]]          # lifted 0.02 mm off the pocket floor
    if doc.getObject("palm"):
        palm = bare("palm")
        out["hinge"] = []
        for a in (0, k["wrist_flex_max"] / 2, k["wrist_flex_max"]):
            gg = g.copy()
            gg.Placement = App.Placement(App.Vector(), App.Rotation(App.Vector(0, 1, 0), -a))       # M_gauntlet(): Rym(-wrist angle)
            out["hinge"].append([a, palm.common(gg).Volume, palm.distToShape(gg)[0]])
    return out


def freecad_stage():
    """Runs inside freecad.cmd: one fresh process, the saved document, one case after another."""
    import FreeCAD as App
    import MeshPart

    out = {"version": " ".join(App.Version()[:4]), "cases": {}}
    default_volume = {}
    doc = App.openDocument(FCSTD)
    sheet = doc.getObject("Params")
    t = time.time()
    doc.recompute()                                        # what a freshly opened document recomputes anyway (its sketches)
    out["recompute_open_s"] = time.time() - t
    restore = {}
    for name, cells, parts, _ in CASES:
        for alias, content in restore.items():             # back to the saved values of the previous case
            sheet.set(sheet.getCellFromAlias(alias), content)
        restore = {alias: sheet.getContents(sheet.getCellFromAlias(alias)) for alias in cells}
        if name == "default":
            out["types"] = sorted(set(o.TypeId for o in doc.Objects))
            out["objects"] = len(doc.Objects)
            out["python_objects"] = [o.Name for o in doc.Objects if "Python" in o.TypeId or hasattr(o, "Proxy")]
            for o in doc.Objects:                          # recompute(None, True) alone skips untouched objects
                o.touch()
            t = time.time()
            doc.recompute()
            out["recompute_full_s"] = time.time() - t
        for alias, value in cells.items():
            sheet.set(sheet.getCellFromAlias(alias), str(value))
        t = time.time()
        doc.recompute()                                    # only what depends on the changed and the restored cells
        dt = time.time() - t
        res = {"errors": errors(doc), "recompute_s": dt, "parts": {}}
        if "palm" in parts:
            res["palm"] = palm_measure(doc, sheet, name in MATE, name == "default")
        if "gauntlet" in parts:
            res["gauntlet"] = gauntlet_measure(doc, sheet)
        for part in parts:
            shape = doc.getObject(part).Shape.copy()
            shape.Placement = App.Placement()   # the part's own frame, without its place in the print layout
            if part.endswith("_prox") or part.endswith("_dist"):          # print orientation of part_print()
                shape.translate(App.Vector(0, 0, float(sheet.get("dZb_%d" % DIGITS.index(part[:-5])))))
            if part in GAUNT:                   # palm frame -> bed face on Z = 0
                shape.translate(App.Vector(0, 0, -float(sheet.get("z_cut"))))
            if part in PALM:                    # palm frame -> bed face on Z = 0; cover and pad: cover_x0 at the origin
                shape.translate(App.Vector(0 if part == "palm" else -float(sheet.get("cover_x0")), 0, -float(sheet.get("z_cut"))))
            bb = shape.optimalBoundingBox(False, False)
            fine = (0.01, 0.1) if part in ("palm", "gauntlet") else (0.004, 0.05)
            mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=fine[0], AngularDeflection=fine[1], Relative=False)
            stl = os.path.join(SCRATCH, "fc_%s__%s.stl" % (name, part))
            mesh.write(stl)
            if name == "default":
                default_volume[part] = shape.Volume
            res["parts"][part] = {
                "valid": shape.isValid(), "solids": len(shape.Solids), "volume": shape.Volume, "stl": stl,
                "bbox": [bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax],
                "changed": name == "default" or part not in default_volume or abs(shape.Volume - default_volume[part]) > 1e-6,
            }
        out["cases"][name] = res
    App.closeDocument(doc.Name)
    if os.environ.get("PECHAND_SWEEP", "1") != "0":
        out["sweeps"] = []
        doc = App.openDocument(FCSTD)
        sheet = doc.getObject("Params")
        parts = [p for p in ALL if doc.getObject(p)]
        only = [a for a in os.environ.get("PECHAND_SWEEP", "").split(",") if a not in ("", "1")]      # PECHAND_SWEEP=alias,alias: those only
        for aliases, values in [sw for sw in SWEEPS if not only or sw[0][0] in only]:
            default = {a: sheet.getContents(sheet.getCellFromAlias(a)) for a in aliases}
            rows, prev = [], None
            for v in values:
                for a in aliases:
                    sheet.set(sheet.getCellFromAlias(a), str(v))
                doc.recompute()
                bad = errors(doc)
                bad += [p for p in parts if len(doc.getObject(p).Shape.Solids) != 1]
                vol = {p: doc.getObject(p).Shape.Volume for p in parts}
                jump = max(((abs(vol[p] - prev[p]) / prev[p] * 100, p) for p in parts), default=(0, "")) if prev else (0, "")
                prev = vol
                rows.append({"value": v, "errors": sorted(set(bad)), "jump": jump})
            for a, c in default.items():
                sheet.set(sheet.getCellFromAlias(a), c)
            doc.recompute()
            out["sweeps"].append({"aliases": aliases, "rows": rows})
        App.closeDocument(doc.Name)
    with open(os.path.join(SCRATCH, "check_parametric.json"), "w") as f:
        json.dump(out, f, indent=1)


def scad_defines(cells):
    d = []
    vectors = {}
    for alias, value in cells.items():
        base, _, idx = alias.rpartition("_")
        if base in VECTORS:
            vectors.setdefault(base, list(VECTORS[base]))[int(idx)] = value
        elif len(alias) == 5 and alias[:2] == "fs" and alias[2] in "012" and alias[3] == "_" and alias[4] in "dwhe":
            sec = vectors.setdefault("forearm_sections", [list(r) for r in FOREARM_SECTIONS])
            sec[int(alias[2])]["dwhe".index(alias[4])] = value
        else:
            d += ["-D", "%s=%s" % (alias, value)]
    for base, v in vectors.items():
        d += ["-D", "%s=%s" % (base, json.dumps(v))]
    return d


def scad_export(job):
    openscad, name, part, cells, extra = job
    out = os.path.join(SCRATCH, "ref_%s__%s.stl" % (name, part))
    cmd = [openscad, "--backend", "Manifold", "-o", out, "-D", 'view="part"', "-D", 'part="%s"' % part,
           "-D", 'quality="export"'] + scad_defines(dict(cells, **extra)) + [os.path.join(ROOT, "openscad", "pechand.scad")]
    if os.path.exists(out):
        os.remove(out)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode or not os.path.exists(out):
        return name, part, None, "\n".join(l for l in r.stderr.splitlines() if "ERROR" in l or "WARNING" in l)[-600:]
    return name, part, out, ""


def scad_accepts(job):
    """Does pechand.scad accept these values (no assert() fails)? An echo export evaluates the asserts only."""
    openscad, key, cells = job
    out = os.path.join(SCRATCH, "assert_%s.echo" % key)
    subprocess.run([openscad, "-o", out] + scad_defines(cells) + [os.path.join(ROOT, "openscad", "pechand.scad")], capture_output=True)
    return key, os.path.exists(out) and "Assertion" not in open(out).read()


def compare(job):
    import warnings
    import trimesh
    warnings.simplefilter("ignore")
    import numpy as np
    name, part, ref_path, c, info = job
    ref = trimesh.load(ref_path)
    mesh = trimesh.load(c["stl"])
    r = {"ref_volume": float(ref.volume), "notes": [], "why": []}
    r["dbb"] = max(abs(a - b) for a, b in zip(c["bbox"], list(ref.bounds[0]) + list(ref.bounds[1])))
    r["dvol"] = 100 * (c["volume"] - ref.volume) / ref.volume
    sym = None
    if not ref.is_watertight:
        r["notes"].append("OpenSCAD mesh has edges not shared by exactly two faces")
    if not mesh.is_watertight:           # hairline gaps of the mesher at sliver faces: close them and say so
        mesh.merge_vertices(digits_vertex=4)
        mesh.update_faces(mesh.nondegenerate_faces())
        r["notes"].append("FreeCAD tessellation closed by merging vertices closer than 1e-4 mm")
    if not mesh.is_watertight:
        r["why"].append("FreeCAD tessellation not watertight")     # a boolean on an open mesh means nothing
    else:
        try:      # check_volume=False: an OpenSCAD export may hold edges shared by four faces
            sym = sum(abs(trimesh.boolean.difference([a, b], engine="manifold", check_volume=False).volume)
                      for a, b in ((mesh, ref), (ref, mesh)))
        except Exception as e:
            r["notes"].append("boolean failed: %s" % e)
    r["sym"] = sym if sym is not None else float("nan")
    r["symp"] = 100 * r["sym"] / ref.volume
    dev = 0.0
    for a, b in ((ref, mesh), (mesh, ref)):
        pts, _ = trimesh.sample.sample_surface(a, 8000, seed=1)
        if b.edges_unique_length.max() > 8:       # same surface, shorter triangles: the search is far quicker
            b = trimesh.Trimesh(*trimesh.remesh.subdivide_to_size(b.vertices, b.faces, 8), process=False)
        dev = max(dev, float(trimesh.proximity.closest_point(b, pts)[1].max()))
    r["dev"] = dev
    if part in PALM + GAUNT:
        # 0.5 mm band at a fixed density of one sample per mm2 of surface, both ways, by region; and
        # the area of the outline 0.02 mm above the bed
        k = info["cells"]
        dist, where = [], []
        for a, b in ((ref, mesh), (mesh, ref)):
            pts, _ = trimesh.sample.sample_surface(a, int(a.area), seed=2)
            if b.edges_unique_length.max() > 8:
                b = trimesh.Trimesh(*trimesh.remesh.subdivide_to_size(b.vertices, b.faces, 8), process=False)
            dist.append(trimesh.proximity.closest_point(b, pts)[1])
            x, y, z = pts[:, 0], pts[:, 1], pts[:, 2]
            if part == "palm":
                reg = np.full(len(pts), 4)
                reg[x > k["palm_len"] - (k["Re_max"] + k["joint_gap"] + k["palm_run"] + k["lighten_wall"])] = 3
                reg[(y > k["wall_min"] + 0.5) & (x > k["pw_x"])] = 2
                reg[(x < k["pw_x"]) & (abs(y) > k["y_lug0"] - 0.5)] = 1
                reg[(z < k["palm_cover_t"] + 1.2) & (x >= k["palm_x0"] - 0.01)] = 0
            elif part == "gauntlet":
                zp = z + k["z_cut"]                                   # palm frame
                xd = (x - k["dk_x0"]) * k["dk_c"] - (zp - k["z_deck"]) * k["dk_s"]          # deck frame
                zd = (x - k["dk_x0"]) * k["dk_s"] + (zp - k["z_deck"]) * k["dk_c"]
                rr = np.hypot(x, zp)
                reg = np.full(len(pts), 4)
                reg[(x > k["blk_xr"] - 1) & (x < -k["ramp_d0"] + 1) & (abs(y) < k["blk_yf"] + 1) & (zp > k["blk_z0"])] = 3
                reg[(abs(y) > k["y_arm0"] - 0.5) & (x > -(k["g_d0"] + k["arm_blend_len"])) & (abs(zp) < k["lug_r"] + 1)] = 2
                reg[(x > -k["g_d0"] + 0.5) & (abs(y) > k["y_arm0"] - 0.5)] = 2
                flat = (abs(abs(y) - k["y_arm0"]) < 0.01) | (abs(abs(y) - k["y_arm0"] - k["arm_t"]) < 0.01)
                reg[(x > -k["g_d0"] + 0.5) & (rr < k["lug_r"] - k["edge_r"] - 0.3) & flat] = 0
                reg[(abs(y) > k["y_arm0"] - 0.5) & (rr < k["wrist_cb_d"] / 2 + 0.1)] = 0
                reg[(abs(xd) < k["act_len"] / 2 - k["act_edge"] - 0.3) & (abs(y) < k["act_width"] / 2 - k["act_edge"] - 0.3)
                    & (zd > k["act_floor"] - 0.3) & (zd < k["act_top"] + 0.3)] = 1
            else:
                reg = np.zeros(len(pts), int)
            where.append(reg)
        dist, where = np.concatenate(dist), np.concatenate(where)
        r["regions"] = [[int((where == g).sum()), float(dist[where == g].max()), float(np.percentile(dist[where == g], 99)),
                         float((dist[where == g] > 0.5).mean() * 100)] for g in sorted(set(where))]
        r["region_ids"] = [int(g) for g in sorted(set(where))]
        area = []
        for m in (mesh, ref):
            sec = m.section(plane_origin=[0, 0, 0.02], plane_normal=[0, 0, 1])
            area.append(float(sec.to_planar()[0].area) if sec is not None else float("nan"))
        r["outline"] = area
        if max(q[1] for q in r["regions"]) > LIMITS["band"]:
            r["notes"].append("outside the %.1f mm band" % LIMITS["band"])
        if part == "gauntlet" and any(q[1] > LIMITS["bbox"] for g, q in zip(r["region_ids"], r["regions"]) if g in G_TIGHT):
            r["why"].append("functional surface beyond %.2f mm" % LIMITS["bbox"])
    if not c["valid"] or c["solids"] != 1:
        r["why"].append("not one valid solid")
    if not c["changed"]:
        r["why"].append("shape did not change")
    if r["dbb"] > LIMITS["bbox"]:
        r["why"].append("bbox")
    if abs(r["dvol"]) > LIMITS["volume"]:
        r["why"].append("volume")
    if not r["symp"] <= LIMITS["symdiff"]:
        r["why"].append("symdiff")
    return name, part, r


def main():
    from multiprocessing import Pool

    os.makedirs(SCRATCH, exist_ok=True)
    openscad = os.environ.get("OPENSCAD", "/home/pec/bin/openscad" if os.path.exists("/home/pec/bin/openscad") else "openscad")
    jobs = [(openscad, name, part, cells, extra) for name, cells, parts, extra in CASES for part in parts]
    refs = {}
    with Pool(min(8, os.cpu_count() or 2)) as pool:
        seen = set()
        for name, part, path, err in pool.map(scad_export, jobs):
            if path is None and (name, err) not in seen:
                seen.add((name, err))
                print("OpenSCAD export failed for case %s (first part %s):\n%s" % (name, part, err))
            refs[(name, part)] = path
    if None in refs.values():
        sys.exit("OpenSCAD export failed")
    # sweep steps that pechand.scad itself rejects: still run, reported, not counted as failures
    sweep_jobs = [(openscad, "%s_%s" % (aliases[0], v), {a: v for a in aliases}) for aliases, values in SWEEPS for v in values]
    with Pool(min(8, os.cpu_count() or 2)) as pool:
        accepted = dict(pool.map(scad_accepts, sweep_jobs))

    env = dict(os.environ, PECHAND_FC_STAGE="1", PECHAND_FCSTD=FCSTD, PECHAND_SCRATCH=SCRATCH)
    result = os.path.join(SCRATCH, "check_parametric.json")
    if os.path.exists(result):
        os.remove(result)
    r = subprocess.run([os.environ.get("FREECADCMD", "freecad.cmd"), os.path.abspath(__file__)], env=env, capture_output=True, text=True)
    if not os.path.exists(result):
        print(r.stdout[-3000:], r.stderr[-3000:])
        sys.exit("FreeCAD stage failed")
    fc = json.load(open(result))

    with Pool(min(8, os.cpu_count() or 2)) as pool:
        cmp = {(n, p): r for n, p, r in pool.map(
            compare, [(n, p, refs[(n, p)], fc["cases"][n]["parts"][p], fc["cases"][n].get("gauntlet" if p == "gauntlet" else "palm")) for n, _, parts, _ in CASES for p in parts])}

    # A part that keeps its default shape fails only when the OpenSCAD part did change: several cases
    # set a parameter that does not act on every part they list.
    for (n, p), r in cmp.items():
        d = cmp.get(("default", p))
        if "shape did not change" in r["why"] and d and abs(r["ref_volume"] - d["ref_volume"]) <= 1e-9 * d["ref_volume"]:
            r["why"].remove("shape did not change")
            r["notes"].append("unchanged, as the OpenSCAD part")

    print("FreeCAD %s, document %s (%d bytes, %d objects)" % (fc["version"], FCSTD, os.path.getsize(FCSTD), fc["objects"]))
    print("Object types: " + ", ".join(fc["types"]))
    print("Scripted (FeaturePython / Proxy) objects: %s" % (fc["python_objects"] or "none"))
    print("Recompute of the reopened document with every object touched: %.2f s" % fc["recompute_full_s"])
    if "recompute_open_s" in fc:
        print("First recompute after opening the saved document (nothing changed): %.2f s" % fc["recompute_open_s"])
    failed = []
    worst = {"dvol": 0, "dbb": 0, "symp": 0, "dev": 0}
    for name, cells, parts, extra in CASES:
        c = fc["cases"][name]
        print()
        print("CASE %s  %s%s  recompute %.2f s%s" % (
            name, json.dumps(cells) if cells else "", "  OpenSCAD only: %s" % json.dumps(extra) if extra else "",
            c["recompute_s"], "  OBJECTS IN ERROR: %s" % c["errors"] if c["errors"] else ""))
        print("  %-15s %5s %6s %9s %9s %7s %8s %8s %7s %7s  %s" % (
            "part", "valid", "solids", "vol FC", "vol SCAD", "dvol %", "bbox mm", "symdiff", "sym %", "dev mm", "result"))
        if c["errors"]:
            failed.append(name)
        for part in parts:
            p, r = c["parts"][part], cmp[(name, part)]
            for k in worst:
                if abs(r[k]) > abs(worst[k]) or r[k] != r[k]:
                    worst[k] = r[k]
            if r["why"]:
                failed.append("%s/%s" % (name, part))
            print("  %-15s %5s %6d %9.2f %9.2f %+7.3f %8.4f %8.2f %7.3f %7.3f  %s" % (
                part, p["valid"], p["solids"], p["volume"], r["ref_volume"], r["dvol"], r["dbb"], r["sym"], r["symp"], r["dev"],
                ("ok" if not r["why"] else "FAIL: " + "; ".join(r["why"])) + ("  [%s]" % "; ".join(r["notes"]) if r["notes"] else "")))
        for part in parts:
            r = cmp[(name, part)]
            if "regions" in r:
                print("  %s: outline area on the bed %.2f mm2 (OpenSCAD %.2f, %+.3f %%); surface distance at 1 sample/mm2:" % (
                    part, r["outline"][0], r["outline"][1], 100 * (r["outline"][0] - r["outline"][1]) / r["outline"][1]))
                for g, (n, mx, p99, over) in zip(r["region_ids"], r["regions"]):
                    print("      %-34s %6d samples  max %.3f mm  99 %% within %.3f mm  %.2f %% beyond 0.5 mm" % (
                        REGIONS[g] if part == "palm" else G_REGIONS[g] if part == "gauntlet" else "whole part", n, mx, p99, over))
        if "gauntlet" in c:
            m = c["gauntlet"]
            for j, where, vol, gap in m.get("slider", []):
                print("  slider in channel %+d (%s): overlap %.4f mm3, smallest gap %.4f mm (slide_clear %.2f)" % (j, where, vol, gap, m["cells"]["slide_clear"]))
                if vol > 0.01:
                    failed.append("%s/slider overlap" % name)
            if "lid" in m:
                print("  lid in its pocket: overlap %.4f mm3, smallest gap %.4f mm; lifted 0.02 mm: overlap %.4f mm3, smallest gap %.4f mm "
                      "(lid_clear %.2f, horizontal)" % (m["lid"][0], m["lid"][1], m["lid"][2], m["lid"][3], m["cells"]["lid_clear"]))
                if m["lid"][2] > 0.01:
                    failed.append("%s/lid overlap" % name)
            for a, vol, gap in m.get("hinge", []):
                print("  palm on the hinge, wrist flexed %g deg: overlap %.4f mm3, smallest gap %.4f mm" % (a, vol, gap))
                if vol > 0.05:
                    failed.append("%s/hinge overlap" % name)
        if "palm" in c:
            m = c["palm"]
            for label, d, dd, off, tilt in m["holes"]:
                if dd is None:
                    print("  %-32s NOT FOUND as a cylindrical face (expected diameter %.3f)" % (label, d))
                    failed.append("%s/%s" % (name, label))
                else:
                    print("  %-32s diameter %.3f%+.4f mm, axis %.4f mm from the frame origin, %.5f off the frame Y direction (sine)" % (label, d, dd, off, tilt))
                    if abs(dd) > LIMITS["bbox"] or off > LIMITS["bbox"]:
                        failed.append("%s/%s" % (name, label))
            k = m["cells"]
            print("  cover in its seat (FreeCAD, palm frame): overlap %.4f mm3, smallest gap %.4f mm; cover edge to mouth outline %.4f..%.4f mm "
                  "(cover_fit %.2f); bevel steps to seat steps %s; lip step to lip %.4f..%.4f mm" % (
                      m["cover_overlap"], m["cover_gap_min"], m["cover_to_mouth"][0], m["cover_to_mouth"][1], k["cover_fit"],
                      ", ".join("%.4f..%.4f" % tuple(b) for b in m["cover_bevel_to_seat"]), m["cover_to_lip"][0], m["cover_to_lip"][1]))
            print("  pad on the cover (FreeCAD): pad edge to the cover's palmar edge %.4f..%.4f mm (pad_margin %.2f)" % (
                m["pad_to_cover"][0], m["pad_to_cover"][1], k["pad_margin"]))
            if m["cover_overlap"] > 0.01:
                failed.append("%s/cover overlap" % name)
            for digit, cpose, vol, gap in m["mate"]:
                print("  %-6s proximal phalanx in the palm at %s: overlap %.4f mm3%s" % (
                    digit, "full flexion" if cpose else "rest", vol, "" if gap is None else ", smallest gap %.4f mm" % gap))
                if vol > 0.05:
                    failed.append("%s/%s_prox overlap" % (name, digit))
    print()
    print("Limits: bounding box %.2f mm, volume %.1f %%, symmetric difference %.1f %% of the OpenSCAD volume." % (
        LIMITS["bbox"], LIMITS["volume"], LIMITS["symdiff"]))
    print("Worst over all rows: volume %+.3f %%, bounding box %.4f mm, symmetric difference %.3f %%, surface distance %.3f mm." % (
        worst["dvol"], worst["dbb"], worst["symp"], worst["dev"]))
    for sw in fc.get("sweeps", []):
        ok = lambda r: accepted.get("%s_%s" % (sw["aliases"][0], r["value"]), True)
        errs = [(r["value"], r["errors"]) for r in sw["rows"] if r["errors"] and ok(r)]
        outside = [(r["value"], r["errors"]) for r in sw["rows"] if r["errors"] and not ok(r)]
        j = max(sw["rows"], key=lambda r: r["jump"][0])
        print("SWEEP %-36s %2d steps %s%s: %d with errors%s%s; largest volume step %.1f %% (%s, at %s)" % (
            " + ".join(sw["aliases"]), len(sw["rows"]), [r["value"] for r in sw["rows"]],
            " (rejected by pechand.scad: %s)" % [r["value"] for r in sw["rows"] if not ok(r)] if not all(ok(r) for r in sw["rows"]) else "",
            len(errs), " %s" % errs if errs else "", "; outside the asserts, with errors (not counted): %s" % outside if outside else "",
            j["jump"][0], j["jump"][1], j["value"]))
        if errs:
            failed.append("sweep " + sw["aliases"][0])
    print("All cases were set one after another in the spreadsheet of the saved file, opened once in a fresh FreeCAD process; "
          "the cells of a case are put back before the next one, so a recompute time includes undoing the previous case.")
    print("RESULT %d cases, %d part comparisons, %d failed %s" % (len(CASES), len(cmp), len(failed), failed))
    sys.exit(1 if failed or fc["python_objects"] else 0)


if os.environ.get("PECHAND_FC_STAGE"):
    freecad_stage()
elif __name__ == "__main__":
    main()
