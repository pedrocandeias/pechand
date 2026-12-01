# pechand-version: 0.55.0 (2026-12-01)
"""Build a natively parametric FreeCAD document for PEC HAND parts.

Run with FreeCAD's command-line interpreter from the repository root:

    freecad.cmd tools/freecad/build_parametric.py
    PECHAND_OUT=exports/freecad freecad.cmd tools/freecad/build_parametric.py

(`freecadcmd` outside the snap package. A snap cannot read /tmp: keep the output folder under
the home directory.) The result is `pechand-parametric.FCStd` in PECHAND_OUT.

Parts in the document (object name = part ID of openscad/pechand.scad):

    <digit>_prox                                  digit_prox_make(i)     joint frame
    <digit>_dist                                  digit_dist_make(i)     joint frame
    <digit>_pad                                   digit_pad_make(i)      as modelled, flat on Z = 0
    <digit>_pin, thumb_base_pin, knuckle_pin_r/u  pin_make(w)            print orientation
    wrist_pin                                     wrist_pin_make()       print orientation
    act_slider, act_cover, coupon, coupon_lid     *_make()               print orientation
    palm                                          palm_make()            palm frame (origin on the wrist axis)
    palm_cover, palm_pad                          palm_*_make()          palm frame, on the palm's mouth outline

with <digit> = index, middle, ring, little, thumb. Every part is modelled in its own frame (the
phalanges in their joint frame: pin on the origin, +X distal, +Y radial, +Z dorsal). Only the
Placement of the final object lays the parts out in rows for printing, the phalanges lifted by
dZb_<i> so their palmar flat lies on Z = 0 as in the OpenSCAD export. Nothing is assembled yet.
Right hand, `pin_style = "snap"` and `auto_fit = false` only.

The document uses built-in features only (Spreadsheet, Sketcher, Part loft / extrusion /
revolution / 2D offset / primitives / booleans, App::Link). The spreadsheet `Params` carries the user
parameters under the names used in pechand.scad (vector parameters as `<name>_<digit index>`,
0 index .. 3 little; the thumb keeps its scad names) and the derived dimensions as formulas
(per digit `<name>_<i>`, 4 = thumb). Change a cell, recompute, and the solids follow. Every
part keeps its features in a group `<part>_features`.

Differences from the OpenSCAD construction are listed in NOTES at the end of this file; the
comparison against the OpenSCAD exports is tools/freecad/check_parametric.py. The parametric
source of the project stays openscad/pechand.scad; this is an experimental port.
"""
import math
import os
import re

import FreeCAD as App
import Part
import Sketcher

OUT = os.path.abspath(os.environ.get("PECHAND_OUT", os.path.join("exports", "freecad")))
# Bezier spans per quadrant of a superelliptical section: 1 (default) or 2 (closer, twice the constraints)
SPANS = int(os.environ.get("PECHAND_SPANS", "1"))
os.makedirs(OUT, exist_ok=True)
doc = App.newDocument("pechand_parametric")
DIGITS = ["index", "middle", "ring", "little", "thumb"]

# ---------------------------------------------------------------------------------------
#  Spreadsheet: user parameters (names of pechand.scad) and derived dimensions (formulas)
# ---------------------------------------------------------------------------------------
USER = []
for _n, _v, _t in (("finger_prox_len", [42, 46, 43, 34], "proximal phalanx length, pin to pin"),
                   ("finger_dist_len", [40, 44, 41, 32], "distal phalanx length"),
                   ("finger_width", [17, 18, 17, 15], "width at the base joint"),
                   ("finger_thick", [14, 14.5, 14, 13], "thickness")):
    USER += [("%s_%d" % (_n, i), _v[i], "%s: %s (%s[%d])" % (DIGITS[i], _t, _n, i)) for i in range(4)]
USER += [
    ("finger_gap", 1.5, "gap between neighbouring fingers"),
    ("finger_taper", 0.72, "tip width / base width"),
    ("finger_exp", 2.6, "superellipse exponent of the digit sections"),
    ("finger_tip_thick", 0.55, "tip thickness / base thickness"),
    ("thumb_prox_len", 36, ""),
    ("thumb_dist_len", 32, ""),
    ("thumb_width", 19, ""),
    ("thumb_thick", 15, ""),
    ("pip_rest_flex", 18, "rest pitch of the finger middle joints, degrees"),
    ("thumb_ip_rest_flex", 15, "rest pitch of the thumb middle joint, degrees"),
    ("mcp_flex_max", 80, "flexion limit of the finger base joints, degrees"),
    ("pip_flex_max", 85, "flexion limit of the finger middle joints, degrees"),
    ("thumb_mcp_flex_max", 45, "flexion limit of the thumb base joint, degrees"),
    ("thumb_ip_flex_max", 50, "flexion limit of the thumb middle joint, degrees"),
    ("wrist_width", 58, "wrist width; here only the wrist size factor"),
    ("wrist_thick", 40, "wrist thickness; here only the wrist size factor"),
    ("lug_t_ref", 4, "palm lug thickness, reference wrist"),
    ("arm_t", 5.5, "gauntlet arm thickness"),
    ("tongue_ratio", 0.42, "knuckle width / digit width"),
    ("finger_flat_ratio", 0.88, "palmar flat below the axis / hinge radius"),
    ("pin_d_ref", 3.5, "printed pin diameter of the reference digits"),
    ("pin_fit_min", 0.97, "lower limit of the pin size factor"),
    ("pin_fit_max", 1.15, "upper limit of the pin size factor"),
    ("snap_lip_ref", 0.4, "snap pin barb height, reference"),
    ("snap_head_ref", 1.0, "snap pin head height, reference"),
    ("snap_barb_ref", 1.2, "snap pin barb length, reference"),
    ("pin_flat_ratio", 0.8, "pin thickness across the flats / diameter"),
    ("wrist_pin_d_ref", 6, "wrist pin diameter, reference wrist"),
    ("wrist_fit_min", 0.85, "lower limit of the wrist size factor"),
    ("wrist_fit_max", 1.2, "upper limit of the wrist size factor"),
    ("wrist_pin_lip_ref", 0.6, "wrist pin barb height, reference"),
    ("tendon_d", 0.8, "tendon diameter"),
    ("tendon_hole_d", 2.0, "tendon bore diameter"),
    ("knot_d", 4.5, "elastic knot pocket: knot diameter"),
    ("anchor_d", 5, "fingertip tendon anchor: pocket width = free span of the tie bar"),
    ("anchor_bar_w", 2.4, "tie bar width"),
    ("anchor_bar_h", 2, "tie bar height"),
    ("tendon_axis_offset", 3.8, "tendon line below the joint axis"),
    ("elastic_d", 2.0, "elastic cord diameter"),
    ("elastic_w", 2.8, "elastic channel width"),
    ("hole_comp", 0.2, "hole compensation, diametral"),
    ("pin_run_clear", 0.25, "running clearance of a pin in its hole, diametral"),
    ("joint_gap", 0.35, "gap between swinging joint surfaces, radial"),
    ("side_gap", 0.3, "gap between knuckle and ears, per side"),
    ("nozzle_d", 0.4, "nozzle diameter"),
    ("screw_d", 3, "screw diameter (M3)"),
    ("nut_af", 5.5, "nut across the flats"),
    ("nut_h", 2.4, "nut height"),
    ("screw_pilot_d", 2.6, "pilot hole for a self-tapping screw"),
    ("slide_clear", 0.25, "slider to channel, per side"),
    ("cover_fit", 0.2, "cover to its pocket, per side"),
    ("act_len", 42, "length of the tensioner block"),
    ("act_width", 48.5, "width of the tensioner block"),
    ("palm_len", 90, "wrist axis to the knuckle line"),
    ("palm_width", 72, "palm width at the knuckles"),
    ("palm_thick", 16, "palm thickness at the knuckles"),
    ("palm_exp", 3.0, "superellipse exponent of the palm sections"),
    ("mcp_axis_z", -5, "height of the knuckle axis"),
    ("knuckle_ramp_len", 24, "length of the dorsal ramp down to the knuckles"),
    ("palm_back_z", 13, "height of the dorsal facet where the ramp starts"),
    ("knuckle_round", 2.5, "round-over at the knuckle shoulder"),
    ("stump_len", 42, "length of the residual hand inside the palm"),
    ("mcp_rest_flex", 12, "rest pitch of the finger base joints, degrees"),
    ("pad_t", 3, "padding thickness"),
    ("shell_t", 3, "shell thickness"),
    ("palm_dorsal_t", 4.6, "dorsal wall thickness over the limb"),
    ("palm_facet_depth", 4, "depth of the dorsal facet below the section top"),
    ("palm_crown", 4, "rise of the arched back above the facet plane"),
    ("edge_round", 1.5, "blend between the arched back and the section"),
    ("rim_round", 1.5, "roll-over of the proximal rim"),
    ("lug_r_ref", 8, "wrist lug radius, reference wrist"),
    ("knuckle_cover", 1, "skin over the finger tops at the knuckles"),
    ("knuckle_sweep_angle", 4, "sweep of the ulnar knuckle group, degrees"),
    ("palm_arch_angle", 3, "arch of the ulnar knuckle group, degrees"),
    ("thumb_pos_x", 60, "thumb base joint: distance from the wrist axis"),
    ("thumb_pos_z", -4, "thumb base joint: height"),
    ("thumb_standoff", 9, "thumb base joint: distance from the palm wall"),
    ("thumb_abduction", 30, "degrees"),
    ("thumb_pitch", 30, "degrees"),
    ("thumb_opposition", 26, "degrees"),
    ("wrist_flex_max", 48, "wrist flexion limit, degrees"),
    ("strap_w", 20, "strap slot width"),
    ("strap_t", 3.5, "strap slot height"),
    ("fairlead_pitch", 6, "pitch of the tendon fairleads at the wrist rim"),
    ("palm_cover_start", 12, "proximal edge of the palm cover from the wrist axis; 0 = end of the limb cavity"),
]


DIST_NS = 32          # 2 * NS loft intervals of digit_dist_make() at quality = "export"
# stations of that loft kept in the nose (s > 0.72 starts between stations 24 and 25 for usual digits)
NOSE = [int(k) for k in os.environ.get("PECHAND_NOSE", "24,25,26,27,28,29,30,31,32").split(",")]
NOSE_SMOOTH = os.environ.get("PECHAND_NOSE_SMOOTH", "") == "1"    # experiment: smooth loft through the nose
PAD_N = 24            # intervals of the pad outline in digit_pad_make()


def station_rows(tag, x, note, pad=False):
    """Section of the distal phalanx at x: s, nose(s), dist_hy, dist_top, dist_zc (and pad_hw)."""
    rows = [
        (tag + "_x", x, note),
        (tag + "_s", "max(0; %s_x) / dL2_@" % tag, "s = max(0, x) / L"),
        (tag + "_n", "sqrt(max(0; 1 - (max(0; %s_s - 0.72) / 0.28) ^ 2))" % tag, "nose(s)"),
        (tag + "_hy", "(dWp_@ + (dW_@ * finger_taper - dWp_@) * %s_s) / 2 * (0.3 + 0.7 * %s_n)" % (tag, tag), "dist_hy"),
        (tag + "_top", "(3 - dZb_@) + (dRe_@ * (1 + (finger_tip_thick - 1) * %s_s) - (3 - dZb_@)) * %s_n" % (tag, tag), "dist_top"),
        (tag + "_zc", "min(0; %s_top - 2)" % tag, "dist_zc"),
    ]
    if pad:
        rows.append((tag + "_hw", "%s_hy * (1 - min(1; (dZb_@ + %s_zc) / dRe_@) ^ finger_exp) ^ (1 / finger_exp)" % (tag, tag),
                     "pad_hw: half width of the palmar flat"))
    return rows


def per_digit(i):
    """Derived dimensions of digit i; '@' stands for the digit index."""
    f = i < 4
    rows = [
        ("dL1_@", "finger_prox_len_@" if f else "thumb_prox_len", "dL1[@]"),
        ("dL2_@", "finger_dist_len_@" if f else "thumb_dist_len", "dL2[@]"),
        ("dW_@", "finger_width_@" if f else "thumb_width", "dW[@] (auto_fit = false)"),
        ("dT_@", "finger_thick_@" if f else "thumb_thick", "dT[@]"),
        ("dFlex1_@", "mcp_flex_max" if f else "thumb_mcp_flex_max", "dFlex1[@]"),
        ("dFlex2_@", "pip_flex_max" if f else "thumb_ip_flex_max", "dFlex2[@]"),
        ("dRest2_@", "pip_rest_flex" if f else "thumb_ip_rest_flex", "dRest2[@]"),
        ("dRe_@", "dT_@ / 2", "hinge / ear radius"),
        ("dZb_@", "dRe_@ * finger_flat_ratio", "palmar flat below the axis"),
        ("dWp_@", "dW_@ * (1 + (finger_taper - 1) * dL1_@ / (dL1_@ + dL2_@))", "width at the middle joint"),
        ("dWt1_@", "dW_@ * tongue_ratio", "knuckle width, base joint"),
        ("dWt2_@", "dWp_@ * tongue_ratio", "knuckle width, middle joint"),
        # helpers of this port (no counterpart by name in pechand.scad)
        ("cos_rest2_@", "cos(dRest2_@)", "middle joint: rest pitch"),
        ("sin_rest2_@", "sin(dRest2_@)", ""),
        ("cos_end2_@", "cos(dRest2_@ + dFlex2_@)", "middle joint: rest pitch + flexion limit"),
        ("sin_end2_@", "sin(dRest2_@ + dFlex2_@)", ""),
        ("cos_mid2_@", "cos(dRest2_@ + dFlex2_@ / 2)", "middle joint: rest pitch + half the flexion range"),
        ("sin_mid2_@", "sin(dRest2_@ + dFlex2_@ / 2)", ""),
        ("cos_flex1_@", "cos(dFlex1_@)", "base joint: flexion limit"),
        ("sin_flex1_@", "sin(dFlex1_@)", ""),
        ("ear_R_@", "dRe_@ + joint_gap", "ear2d grown by joint_gap: radius"),
        ("ear_Z_@", "dZb_@ + joint_gap", "ear2d grown by joint_gap: palmar flat"),
        ("ear_X_@", "dRe_@ + 8 + joint_gap", "ear2d grown by joint_gap: length"),
        ("ear_apex_@", "ear_Z_@ / cos(dFlex2_@ / 2)", "radius at which the palmar flats of the ear at rest and at the limit cross"),
        ("root_len_@", "dRe_@ + 2 * joint_gap + 3", "tongue2d grown by joint_gap: root length behind the axis"),
        ("bore_start_x2_@", "sqrt((dRe_@ + 1) ^ 2 - rt ^ 2) * cos_end2_@ - rt * sin_end2_@", "bore_start(Re, rest + flex)[0]"),
        ("bore_end_x2_@", "max(-(dRe_@ + joint_gap); min(bore_start_x2_@; -rt) - 0.5)", "bore_end_x(Re, rest + flex)"),
        ("ts_x0_@", "-(dRe_@ + joint_gap + 0.5)", "tendon_slot: x0"),
        ("ts_len_@", "2 * dRe_@ + joint_gap + 1.5", "tendon_slot: len"),
        ("el_zfl_@", "dRe_@ - elastic_depth", "elastic: floor of the open groove"),
        ("el_zt_@", "dRe_@ - elastic_bridge_t - elastic_tunnel_h", "elastic: floor of the tunnel"),
        ("el_xa_@", "dRe_@ + 1.5", "elastic: start of the covered channel (elastic_cover_x0)"),
        ("el_xb_@", "dL1_@ - el_xa_@ - 0.5", "elastic: end of the covered channel"),
        ("pin_len_@", "dWp_@ - 2 * snap_cb + snap_play", "pin_len(dWp[@]): middle joint pin"),
        # distal phalanx and pad
        ("cos_flex2_@", "cos(dFlex2_@)", "middle joint: flexion limit"),
        ("sin_flex2_@", "sin(dFlex2_@)", ""),
        ("knot_x_@", "dL2_@ * 0.55", "knot_x(@): middle of the tie bar"),
        ("elastic_x_@", "dRe_@ + 6.5", "elastic_x(@): dorsal knot pocket"),
        ("el2_xg_@", "elastic_x_@ - elastic_anchor_x0", "distal elastic: end of the open groove, start of the bridge"),
    ] + station_rows("dz@", "elastic_x_@", "at the dorsal knot pocket") + [
        ("elastic_zs_@", "dz@_top", "elastic_zs(@): back of the distal phalanx at the knot pocket"),
        ("el2_zt_@", "elastic_zs_@ - elastic_bridge_t - elastic_tunnel_h", "distal elastic: floor of the tunnel"),
        ("pad_xa_@", "knot_x_@ - anchor_len / 2 - 1.5", "pad: proximal end"),
    ]
    rows += station_rows("ds@_0", "-dRe_@", "distal loft station 0 (and the base axis)")
    for k in NOSE:
        rows += station_rows("ds@_%d" % k, "-dRe_@ + (dL2_@ + dRe_@) * %d / %d" % (k, DIST_NS), "distal loft station %d of %d" % (k, DIST_NS))
    for j in range(PAD_N + 1):
        rows += station_rows("pd@_%d" % j, "pad_xa_@ + (dL2_@ - pad_xa_@) * %d / %d" % (j, PAD_N), "pad outline point %d" % j, pad=True)
    return [tuple(s.replace("@", str(i)) for s in r) for r in rows]


BASICS = [   # needed before the pin size factor
    row for i in range(5) for row in per_digit(i)[:4]]
GLOBAL = [
    ("pin_fit_raw", "min(dW_0 / 17; dW_1 / 18; dW_2 / 17; dW_3 / 15; dW_4 / 19; dT_0 / 14; dT_1 / 14.5; dT_2 / 14; dT_3 / 13; dT_4 / 15)",
     "smallest ratio of any digit to the reference digits (pin_ref_w, pin_ref_t)"),
    ("pin_fit", "min(pin_fit_max; max(pin_fit_min; pin_fit_raw))", "pin size factor (snap pins)"),
    ("pin_d", "pin_d_ref * pin_fit", ""),
    ("snap_lip", "snap_lip_ref * pin_fit", ""),
    ("snap_head_h", "snap_head_ref * pin_fit", ""),
    ("snap_barb_len", "snap_barb_ref * pin_fit", ""),
    ("rt", "tendon_axis_offset + (pin_d - pin_d_ref) / 2", "tendon line below the joint axis"),
    ("pin_run_d", "pin_d + hole_comp + pin_run_clear", ""),
    ("pin_hold_d", "pin_run_d", "snap pins are held axially (pin_style = snap)"),
    ("snap_cb", "max(snap_head_h; snap_barb_len) + 0.2", "counterbore depth in the ear faces"),
    ("snap_cb_d", "pin_d + 2 * snap_lip + 0.6", "counterbore diameter"),
    ("snap_slot_w", "2 * snap_lip + 0.2", "tip slot of the snap pins"),
    ("snap_play", "0.3", "axial play between head and barb"),
    ("pin_t", "pin_d * pin_flat_ratio", "printed pin thickness across the flats"),
    ("wrist_fit_raw", "min(wrist_width / 58; wrist_thick / 40)", "ratio to the reference wrist (wrist_ref)"),
    ("wrist_fit", "min(wrist_fit_max; max(wrist_fit_min; wrist_fit_raw))", "wrist size factor"),
    ("lug_t", "lug_t_ref * wrist_fit", ""),
    ("wrist_pin_d", "wrist_pin_d_ref * wrist_fit", ""),
    ("wrist_pin_lip", "wrist_pin_lip_ref * wrist_fit", ""),
    ("wrist_head_h", "1.5 * wrist_fit", ""),
    ("wrist_barb_len", "1.8 * wrist_fit", ""),
    ("wrist_cb", "wrist_barb_len + 0.2", "counterbore for the barbs in the arm"),
    ("arm_gap", "0.5", "gap between gauntlet arm and palm lug"),
    ("wrist_pin_len", "arm_t + arm_gap + lug_t - wrist_cb + snap_play", ""),
    ("wrist_slot_w", "2 * wrist_pin_lip + 0.2", "tip slot of the wrist pin"),
    ("wrist_pin_t", "wrist_pin_d * pin_flat_ratio", "wrist pin thickness across the flats"),
    ("knuckle_span_0", "dW_0 + dW_1 + finger_gap", "knuckle_span[0] = grp_len[0] - finger_gap"),
    ("knuckle_span_1", "dW_2 + dW_3 + finger_gap", "knuckle_span[1]"),
    ("pin_len_thumb_base", "dW_4 - 2 * snap_cb + snap_play", "pin_len(dW[4])"),
    ("pin_len_knuckle_r", "knuckle_span_0 - 2 * snap_cb + snap_play", "pin_len(knuckle_span[0])"),
    ("pin_len_knuckle_u", "knuckle_span_1 - 2 * snap_cb + snap_play", "pin_len(knuckle_span[1])"),
    ("elastic_depth", "elastic_d + 0.6", ""),
    ("elastic_bridge_t", "1.2", "bridge thickness over the tunnel"),
    ("elastic_tunnel_h", "elastic_d + 0.3", ""),
    ("elastic_bridge_len", "3", "bridge length along the cord"),
    ("elastic_anchor_depth", "elastic_bridge_t + elastic_tunnel_h + 0.3", "knot pocket floor below the back of the finger"),
    ("elastic_anchor_x0", "(knot_d + 1) / 2 + elastic_bridge_len", "start of the bridge from the pocket centre"),
    ("anchor_open", "3", "opening each side of the tie bar"),
    ("anchor_under", "tendon_d + 0.4", "bar underside above the palmar flat"),
    ("anchor_over", "tendon_d + 0.8", "room above the bar"),
    ("anchor_len", "anchor_bar_w + 2 * anchor_open", ""),
    ("anchor_depth", "anchor_under + anchor_bar_h + anchor_over", ""),
    ("pad_t_tpu", "1.6", "pad thickness"),
    ("pad_margin", "0.4", "pad outline inside the flat's outline, per side"),
    ("pad_corner", "1.5", "corner radius of the pad outline"),
    ("tendon_slot_w", "tendon_hole_d + 0.4", ""),
    ("tendon_mouth_w", "max(tendon_d + 0.6; 3 * nozzle_d)", ""),
    ("tendon_lip", "0.8", ""),
    ("ts_zr", "-rt + tendon_hole_d / 2 - tendon_slot_w / 2", "tendon_slot: axis of the half-tube roof"),
    # tensioner slider and lid, calibration coupon (constants and formulas of pechand.scad)
    ("eps", "0.01", ""),
    ("screw_clear_d", "screw_d + hole_comp + 0.2", ""),
    ("cover_t", "1.6", "cover plate thickness"),
    ("groove_depth", "2.4", ""),
    ("ch_depth", "cover_t + groove_depth", "groove floor below facet"),
    ("ch_ctr", "ch_depth - tendon_hole_d / 2", ""),
    ("act_wall_end", "5", "end walls of the tensioner block"),
    ("slider_w", "7.6", ""),
    ("slider_h", "7.0", ""),
    ("slider_len", "12.5", ""),
    ("act_chan_h", "slider_h + 0.4", ""),
    ("act_lip", "1.2", "45 deg retaining lip on each side of a slider channel"),
    ("act_land", "0.4", "vertical land at the lip tip"),
    ("slider_cham", "act_lip + act_land - slide_clear - (act_chan_h - slider_h) + 0.3", "slider top chamfer: 0.3 mm lift play under the lips"),
    ("act_edge", "1.2", "rounding of the tensioner block's top edge"),
    ("lid_t", "1.6", "depth of the lid pocket"),
    ("lid_guide", "2", "width of each guide at the top of the block"),
    ("lid_front", "2.5", "block top left in front of the pocket (end stop)"),
    ("lid_clear", "0.25", "lid to guides (horizontal) and to the end stop, per side"),
    ("lid_sink", "0.1", "lid top below the block top"),
    ("lid_catch", "0.35", "height of the detent under the lid"),
    ("lid_wb", "act_width - 2 * act_edge - 2 * lid_guide + 2 * lid_t", "pocket width at its floor"),
    ("lid_plate_t", "lid_t - lid_sink", "act_cover_make(): local t, lid thickness"),
    ("lid_hb", "lid_wb / 2 - lid_clear - 0.3", "act_cover_make(): local hb, half width of the lid at its underside"),
    ("cp_h", "12", "coupon height"),
    ("cp_w", "22", "coupon width"),
    ("cp_lid_0", "20", "cp_lid[0], coupon lid length"),
    ("cp_lid_1", "14", "cp_lid[1], coupon lid width"),
    ("cp_rise_dz", "cp_h / 2 - ch_ctr + cover_t", "coupon_make(): rise of the tendon passage over 12 mm"),
    ("cp_rise_len", "sqrt(12 ^ 2 + cp_rise_dz ^ 2)", "length of the rising run"),
    # helpers of this port: Bezier handles of a superellipse quadrant
    ("bez_k", "(8 * 2 ^ (-1 / finger_exp) - 4) / 3", "one span per quadrant: handle factor (curve exact on the diagonal)"),
    ("bez_m", "2 ^ (-1 / finger_exp)", "two spans: the diagonal point"),
    ("bez_h2", "(8 * cos(22.5) ^ (2 / finger_exp) - 4 - 4 * bez_m) / 3", "two spans: handle at the diagonal point"),
    ("bez_h1", "(8 * sin(22.5) ^ (2 / finger_exp) - 4 * bez_m) / 3 + bez_h2", "two spans: handle at the axis point"),
]



# ---------------------------------------------------------------------------------------
#  Palm: the sections of palm_outer() and palm_cavity() are the same NR = 64 point rings as in
#  pechand.scad (quality = "export"); every ring point is a cell that evaluates the section law.
# ---------------------------------------------------------------------------------------
def sstep_e(t):
    c = "min(1; max(0; %s))" % t
    return "(%s ^ 2 * (3 - 2 * %s))" % (c, c)


def smin_e(a, b):
    """smin(a, b, edge_round) of pechand.scad (er_s = edge_round, kept just above zero)."""
    hh = "min(1; max(0; 0.5 + 0.5 * ((%s) - (%s)) / er_s))" % (b, a)
    return "((%s) + ((%s) - (%s)) * %s - er_s * %s * (1 - %s))" % (b, a, b, hh, hh, hh)


def zf_e(X):
    return ("(%(X)s <= ramp_x0 ? zfA + (palm_back_z - zfA) * (%(X)s - palm_x0) / (ramp_x0 - palm_x0) : "
            "(%(X)s <= ramp_x1 ? palm_back_z + (zfB - palm_back_z) * (%(X)s - ramp_x0) / (ramp_x1 - ramp_x0) : "
            "zfB - (knuckle_round - sqrt(knuckle_round ^ 2 - min(knuckle_round; max(0; %(X)s - knuckle_x0)) ^ 2))))" % {"X": X})


def hyp_e(X):
    return "hyp_wrist + (palm_width / 2 - hyp_wrist) * %s + hyp_flare * (1 - %s)" % (
        sstep_e("(%s - palm_x0) / (palm_len - palm_x0)" % X), sstep_e("(%s - palm_x0) / wrist_flare_len" % X))


def ring_q(tag, jj):
    """Height of ring point jj (0..32 <-> sin from -1 to 1) on the superellipse of station `tag`."""
    j = jj - 16
    return "%s_zc" % tag if j == 0 else "%s_zc %s %s_h * pc_%d" % (tag, "+" if j > 0 else "-", tag, 16 - abs(j))


def outer_rows(tag, x, inset):
    X = tag + "_x"
    rows = [(X, x, "palm_outer() station"), (tag + "_in", inset, "inset (rim roll-over)"),
            (tag + "_zf", zf_e(X), "zf(x)"), (tag + "_hyp", hyp_e(X), "hyp(x)"),
            (tag + "_hy", "%s_hyp - %s_in" % (tag, tag), "half width"),
            (tag + "_top", "%s_zf + palm_facet_depth - %s_in" % (tag, tag), ""),
            (tag + "_h", "(%s_top - z_cut + palm_under) / 2" % tag, "half height"),
            (tag + "_zc", "(%s_top + z_cut - palm_under) / 2" % tag, "section centre"),
            (tag + "_zm", "%s_zf - %s_in" % (tag, tag), "facet plane"),
            (tag + "_kk", "palm_crown / palm_facet_depth * (1 - %s)" % sstep_e("(%s - ramp_x0) / (ramp_x1 - ramp_x0)" % X), "crown factor")]
    for jj in range(33):
        Q = "%s_q%d" % (tag, jj)
        rows.append((Q, ring_q(tag, jj), ""))
        rows.append(("%s_z%d" % (tag, jj), "max(z_cut - bed_dip; %s)" % smin_e("%s_zm + %s_kk * max(0; %s - %s_zm)" % (tag, tag, Q, tag), Q), ""))
    return rows


def cavity_rows(tag, x, f, inset="0"):
    """inset: the pocket loft shares its wall and roof law with the cavity where the two overlap
    (8 mm before cav_end); drawn in by `inset` there is no pair of faces 0 mm apart in their fuse,
    and the pocket mouth has no corners of 0.01 degrees."""
    X = tag + "_x"
    rows = [(X, x, "palm_cavity() station"), (tag + "_zf", zf_e(X), ""), (tag + "_hyp", hyp_e(X), ""),
            (tag + "_hy", "(%s_hyp - shell_t) * %s - %s" % (tag, f, inset), "half width"),
            (tag + "_h", "(%s_zf + palm_facet_depth - palm_dorsal_t - z_cut + palm_under) / 2" % tag, ""),
            (tag + "_zc", "(%s_zf + palm_facet_depth - palm_dorsal_t + z_cut - palm_under) / 2" % tag, ""),
            (tag + "_zmax", "z_cut + (%s_zf - palm_dorsal_t - z_cut) * %s - %s" % (tag, f, inset), "roof")]
    for jj in range(33):
        rows.append(("%s_z%d" % (tag, jj), "max(z_cut - 1; min(%s_zmax; %s))" % (tag, ring_q(tag, jj)), ""))
    return rows


PALM = [
    ("bed_dip", "0.05", "port only: solids end this far under the bed plane; one final cut makes the bed face"),
    ("bend_back", "0.3", "port only: tendon bores end this far before a bend; the bend ball (bore radius + 0.1) closes it, so no two bores of one radius end on each other"),
    ("mouth_r", "2", "pocket_mouth2d(): corner radius, offset(r = 2) offset(r = -2)"),
    ("fuse_in", "0.05", "port only: solids that would lie on the outer skin are drawn in by this much"),
    ("Re_max", "max(dRe_0; dRe_1; dRe_2; dRe_3)", ""),
    ("zfA", "wrist_thick / 2 + pad_t + palm_dorsal_t", "facet height, wrist end"),
    ("zfB", "mcp_axis_z + Re_max + knuckle_cover", "facet height, knuckles"),
    ("palm_thick_e", "palm_thick", "auto_fit = false"),
    ("z_cut", "zfB - palm_thick_e", "palm bed plane"),
    ("palm_x0", "7", "palm shell starts here"),
    ("palm_under", "8", "virtual depth below z_cut"),
    ("ramp_x0", "palm_len - knuckle_ramp_len", "the dorsal facet ends and the knuckle ramp starts here"),
    ("knuckle_x1", "palm_len - (Re_max + joint_gap) * cos(mcp_rest_flex) + Re_max * sin(mcp_rest_flex)", ""),
    ("knuckle_x0", "knuckle_x1 - knuckle_round", "round-over starts"),
    ("ramp_x1", "knuckle_x0 - 2", "ramp ends"),
    ("y_arm0", "wrist_width / 2 + pad_t", "arm inner face"),
    ("y_lug0", "y_arm0 + arm_t + arm_gap", "lug inner face"),
    ("lug_r", "lug_r_ref * wrist_fit", ""),
    ("lug_blend_len", "26", "length over which the wrist lugs fade into the palm wall"),
    ("wrist_flare_len", "14 + lug_blend_len", ""),
    ("cav_end", "stump_len + pad_t", "end of the limb cavity"),
    ("hyp_wrist", "wrist_width / 2 + pad_t + shell_t", "hyp0(palm_x0)"),
    ("hyp_flare", "max(0; y_lug0 + lug_t - hyp_wrist)", "flare out to the outer faces of the lugs"),
    ("er_s", "max(edge_round; 0.000001)", "port: edge_round kept above zero (division in smin)"),
    ("rim_e", "max(rim_round; 0.01)", "port: rim stations kept apart"),
    ("knr_e", "max(knuckle_round; 0.01)", "port: knuckle round stations kept apart"),
] + [("pc_%d" % j, "cos(%r) ^ (2 / palm_exp)" % (5.625 * j) if j < 16 else "0", "ring: |cos|^(2/n) at %g deg" % (5.625 * j)) for j in range(17)]
PALM += [
    ("knuckle_row", "dW_0 + dW_1 + dW_2 + dW_3 + 3 * finger_gap", ""),
    ("y_split", "knuckle_row / 2 - dW_0 - finger_gap - dW_1 - finger_gap / 2", "y of the knuckle frame"),
    ("dyl_0", "finger_gap / 2 + dW_1 + finger_gap + dW_0 / 2", "dyl[0]"),
    ("dyl_1", "finger_gap / 2 + dW_1 / 2", "dyl[1]"),
    ("dyl_2", "-(finger_gap / 2 + dW_2 / 2)", "dyl[2]"),
    ("dyl_3", "-(finger_gap / 2 + dW_2 + finger_gap + dW_3 / 2)", "dyl[3]"),
    ("grp_len_0", "dW_0 + dW_1 + 2 * finger_gap", "grp_len[0]"),
    ("grp_len_1", "dW_2 + dW_3 + 2 * finger_gap", "grp_len[1]"),
    ("chin_edge", "Re_max + 5", "depth of the chamfer start below the knuckle axis"),
    ("chin_drop", "mcp_axis_z - z_cut + 8", ""),
    ("arm_swing_r", "lug_r + 1", "pocket in the palm for each gauntlet arm"),
    ("wrist_hole_d", "wrist_pin_d + hole_comp + pin_run_clear", "running fit in arm and lug"),
    ("edge_r", "1.2", "rim radius on lugs (not modelled in this port)"),
    # wrist lugs: side outline (2D hull of the pivot disc, the bed foot and the wall patch) - port helpers
    ("lg_top", "lug_r + 4", "top of the wall patch"),
    ("lg_a1", "atan2(lg_top; palm_x0) + acos(min(1; lug_r / sqrt(palm_x0 ^ 2 + lg_top ^ 2)))", "tangent from the patch corner to the pivot disc"),
    ("lg_fx", "-lug_r / 3 + 3", "bed foot centre"),
    ("lg_fz", "z_cut + 2", ""),
    ("lg_a2", "atan2(lg_fz; lg_fx) - acos(min(1; (lug_r - 3) / sqrt(lg_fx ^ 2 + lg_fz ^ 2)))", "common tangent of pivot disc and bed foot"),
    ("lb_r", "lug_r - 0.05", "palm_lug_band(): disc just inside the lug disc"),
    ("lb_a1", "atan2(lg_top; po3_x) + acos(min(1; lb_r / sqrt(po3_x ^ 2 + lg_top ^ 2)))", ""),
    ("lb_a2", "atan2(z_cut; -lug_r / 3) - acos(min(1; lb_r / sqrt((lug_r / 3) ^ 2 + z_cut ^ 2)))", ""),
    # thumb frame M_thumb = T * Rz(abduction) * Ry(pitch) * Rx(-opposition): rotation matrix
    ("thumb_hyp", hyp_e("thumb_pos_x"), "hyp(thumb_x_e)"),
    ("tTy", "thumb_hyp + thumb_standoff", "thumb frame origin, y"),
    ("tR11", "cos(thumb_abduction) * cos(thumb_pitch)", ""),
    ("tR12", "-cos(thumb_abduction) * sin(thumb_pitch) * sin(thumb_opposition) - sin(thumb_abduction) * cos(thumb_opposition)", ""),
    ("tR13", "cos(thumb_abduction) * sin(thumb_pitch) * cos(thumb_opposition) - sin(thumb_abduction) * sin(thumb_opposition)", ""),
    ("tR21", "sin(thumb_abduction) * cos(thumb_pitch)", ""),
    ("tR22", "-sin(thumb_abduction) * sin(thumb_pitch) * sin(thumb_opposition) + cos(thumb_abduction) * cos(thumb_opposition)", ""),
    ("tR23", "sin(thumb_abduction) * sin(thumb_pitch) * cos(thumb_opposition) + cos(thumb_abduction) * sin(thumb_opposition)", ""),
    ("tR31", "-sin(thumb_pitch)", ""),
    ("tR32", "-cos(thumb_pitch) * sin(thumb_opposition)", ""),
    ("tR33", "cos(thumb_pitch) * cos(thumb_opposition)", ""),
    ("thenar_r0", "4", "radius of the thumb mound at its proximal end"),
    ("thenar_z0", "z_cut + 5 + strap_t + thenar_r0 + 1.5", ""),
    ("thenar_len", "thumb_pos_x + 6 - (palm_x0 + 20)", ""),
]
for _t, _n in ((0, "a"), (0.5, "b"), (1, "c")):
    PALM += [("th%s_x" % _n, "thumb_pos_x + 6 - thenar_len * %g" % _t, "thumb mound sphere, t = %g" % _t),
             ("th%s_r" % _n, "dRe_4 + (thenar_r0 - dRe_4) * %g - fuse_in" % (_t * _t), "pechand.scad: tangent to the wall from inside; here fuse_in smaller"),
             ("th%s_y" % _n, "%s - th%s_r" % (hyp_e("th%s_x" % _n), _n), ""),
             ("th%s_z" % _n, "thumb_pos_z + 2 + (thenar_z0 - thumb_pos_z - 2) * %g" % _t, "")]
# thumb_stub() is the hull of the neck loft and the three spheres. Here: the intersection of half-spaces,
# one per direction u of the thumb frame, each bounded by the plane u.p = support of the hull in u (closed
# form: superelliptical neck ends, spheres; cells ths_<j>) plus an outward stagger of 0.02..0.05 mm, so that
# no three planes meet in one point where the support lies on an edge of the neck. The directions are fixed
# numbers chosen at build time (thumb_dirs()); the support values follow the parameters.
PALM += [("th_q", "finger_exp / (finger_exp - 1)", "dual exponent of the neck's superellipse (support function)"),
         ("th_neck_x", "-(dRe_4 + joint_gap + 9)", "rear end of the thumb neck, thumb frame")]
for _n in "abc":
    PALM += [("thl%s_%s" % (_n, "xyz"[_r]), "tR1%d * (th%s_x - thumb_pos_x) + tR2%d * (th%s_y - tTy) + tR3%d * (th%s_z - thumb_pos_z)"
              % (_r + 1, _n, _r + 1, _n, _r + 1, _n), "thumb mound sphere %s in the thumb frame" % _n) for _r in range(3)]
TH_TARGET = 0.15        # mm: largest distance of a corner of the half-space polytope from the hull, default parameters


def th_stagger(j):
    return 0.02 + 0.01 * (j % 4)


def th_support_cell(j, u):
    ux, uy, uz = u
    s = " + ".join("(%s * %.9f) ^ th_q" % (h, abs(c)) for h, c in (("dW_4 / 2", uy), ("dRe_4", uz)) if abs(c) > 1e-12)
    neck = "max(%.9f * th_neck_x; 0)%s" % (ux, " + (%s) ^ (1 / th_q)" % s if s else "")
    balls = ["%.9f * thl%s_x + %.9f * thl%s_y + %.9f * thl%s_z + th%s_r + fuse_in" % (ux, n, uy, n, uz, n, n) for n in "abc"]
    return ("ths_%d" % j, "max(%s) + %g" % ("; ".join([neck] + balls), th_stagger(j)),
            "thumb mound: support in direction %d (%.6f, %.6f, %.6f) + stagger" % (j, ux, uy, uz))


def half_space(u, h):
    """The half-space u.p <= h as a 400 mm box (Part shape, build time only)."""
    u = App.Vector(*u)
    ax = App.Vector(0, 0, 1).cross(u)
    bx = Part.makeBox(400, 400, 400, App.Vector(-200, -200, -400))
    bx.Placement = App.Placement(u * h, App.Rotation(ax if ax.Length > 1e-9 else App.Vector(1, 0, 0), math.degrees(math.acos(max(-1, min(1, u.z))))))
    return bx


def greedy_dirs(H, target):
    """Directions for a polytope of half-spaces around a convex body with support function H (numpy, rows of
    unit vectors): the six axes and eight diagonals, then, one at a time, the direction that cuts off the corner
    of the polytope farthest outside the body, until no corner is more than `target` outside (measured against
    20000 directions). Evaluated once at build time, at the default parameters."""
    import numpy as np
    N = 20000
    k = np.arange(N)
    z = 1 - 2 * (k + 0.5) / N
    phi = math.pi * (3 - math.sqrt(5)) * k
    D = np.stack([np.sqrt(1 - z * z) * np.cos(phi), np.sqrt(1 - z * z) * np.sin(phi), z], axis=1)
    HD = H(D)
    dirs = [(1., 0., 0.), (-1., 0., 0.), (0., 1., 0.), (0., -1., 0.), (0., 0., 1.), (0., 0., -1.)]
    dirs += [tuple(float(c) / math.sqrt(3) for c in (s1, s2, s3)) for s1 in (-1, 1) for s2 in (-1, 1) for s3 in (-1, 1)]
    poly = None
    for j, u in enumerate(dirs):
        hb = half_space(u, float(H(np.array([u]))[0]) + th_stagger(j))
        poly = hb if poly is None else poly.common(hb)
    while len(dirs) < 600:
        V = np.array([[v.X, v.Y, v.Z] for v in poly.Vertexes])
        over = V @ D.T - HD[None, :]
        w = int(np.argmax(over.max(axis=1)))
        if over[w].max() < target:
            break
        m = int(np.argmax(over[w]))
        dirs.append(tuple(float(c) for c in D[m]))
        poly = poly.common(half_space(dirs[-1], float(HD[m]) + th_stagger(len(dirs) - 1))).removeSplitter()
    return dirs


def thumb_dirs(g):
    """Directions for the thumb mound, thumb frame (g: cell value)."""
    import numpy as np
    n = g("finger_exp")
    q, a, b, nx, fi = n / (n - 1), g("dW_4") / 2, g("dRe_4"), g("th_neck_x"), g("fuse_in")
    C = np.array([[g("thl%s_%s" % (k, c)) for c in "xyz"] for k in "abc"])
    R = np.array([g("th%s_r" % k) + fi for k in "abc"])

    def H(U):
        s = ((a * np.abs(U[:, 1])) ** q + (b * np.abs(U[:, 2])) ** q) ** (1 / q)
        return np.max(np.stack([np.maximum(U[:, 0] * nx, 0) + s] + [U @ C[k] + R[k] for k in range(3)]), axis=0)
    return greedy_dirs(H, TH_TARGET)


for _i in range(5):
    PALM += [(a.replace("@", str(_i)), f.replace("@", str(_i)), n) for a, f, n in (
        ("ear_X1_@", ("dRe_@ + chin_drop" if _i < 4 else "dL1_@ + dRe_@") + " + joint_gap", "palm shoulder cut: ear length grown by joint_gap"),
        ("ear_apex1_@", "ear_Z_@ / cos(dFlex1_@ / 2)", ""),
        ("cos_mid1_@", "cos(dFlex1_@ / 2)", ""),
        ("sin_mid1_@", "sin(dFlex1_@ / 2)", ""))]
_st = [("palm_x0 + rim_e * %g" % u, "rim_round * %.12g" % (1 - math.sqrt(1 - (1 - u) ** 2))) for u in (0, 0.3, 0.65)]
_st += [("palm_x0 + rim_e + (ramp_x0 - palm_x0 - rim_e) * %d / 16" % k, "0") for k in range(17)]
_st += [("ramp_x0 + (ramp_x1 - ramp_x0) * %d / 8" % k, "0") for k in range(1, 9)]
_st += [("knuckle_x0 + knr_e * %g" % u, "0") for u in (0, 0.35, 0.6, 0.8, 0.93, 1)]
_st += [("palm_len + 0.01", "0")]
N_OUTER = len(_st)
for _k, (_x, _in) in enumerate(_st):
    PALM += outer_rows("po%d" % _k, _x, _in)
# frames of the knuckle groups (rotation matrices), dorsal facet frame, tendon routing points
_cr, _sr, _cw, _sw, _ca, _sa = ("cos(mcp_rest_flex)", "sin(mcp_rest_flex)", "cos(knuckle_sweep_angle)", "sin(knuckle_sweep_angle)",
                                "cos(palm_arch_angle)", "sin(palm_arch_angle)")
PALM += [
    ("kr11", _cr, "M_grp_r = T * Ry(rest)"), ("kr12", "0", ""), ("kr13", _sr, ""),
    ("kr21", "0", ""), ("kr22", "1", ""), ("kr23", "0", ""),
    ("kr31", "-" + _sr, ""), ("kr32", "0", ""), ("kr33", _cr, ""),
    ("ku11", "%s * %s + %s * %s * %s" % (_cw, _cr, _sw, _sa, _sr), "M_grp_u = T * Rz(-sweep) * Rx(arch) * Ry(rest)"),
    ("ku12", "%s * %s" % (_sw, _ca), ""), ("ku13", "%s * %s - %s * %s * %s" % (_cw, _sr, _sw, _sa, _cr), ""),
    ("ku21", "-%s * %s + %s * %s * %s" % (_sw, _cr, _cw, _sa, _sr), ""), ("ku22", "%s * %s" % (_cw, _ca), ""),
    ("ku23", "-%s * %s - %s * %s * %s" % (_sw, _sr, _cw, _sa, _cr), ""),
    ("ku31", "-%s * %s" % (_ca, _sr), ""), ("ku32", _sa, ""), ("ku33", "%s * %s" % (_ca, _cr), ""),
    ("facet_ang", "atan((zfA - palm_back_z) / (ramp_x0 - palm_x0)) / 1 deg", "pitch of the dorsal facet, degrees"),
    ("palm_run", "12", "level tendon run in the knuckle block"),
    ("palm_rise", "14", "rising tendon run in the block"),
    ("cover_pinch", "0.66", "tendon exits drawn in towards the centre line"),
    ("lighten_wall", "2", "material kept around tendon passages"),
    ("rib_d", "tendon_hole_d + 2 * lighten_wall", "palm_lighten(): dk"),
    ("u_fl", "5 + 1.5", "fl_rim + 1.5"),
    ("run_roof", "1.2", "skin left over the closed dorsal tendon runs"),
    ("run_depth", "run_roof + tendon_hole_d", ""),
    ("run_ctr", "run_roof + tendon_hole_d / 2", ""),
    ("access_d", "tendon_hole_d + 2", "access window at each dorsal tendon bend"),
    ("palm_cover_t", "2", "palm cover: plate thickness"),
    ("cover_seat_w", "1", "width of the 45 deg seat, per side"),
    ("cover_seat_z", "1", "the seat starts this far above the palmar face"),
    ("cover_lip", "0.5", "retaining lip, radial"),
    ("cover_lip_h", "0.5", "retaining lip height"),
    ("cover_hex", "6", "honeycomb opening across flats"),
    ("cover_web", "1.6", "web between openings"),
    ("cover_border", "2.4", "solid border inside the bevel"),
    ("cover_x0", "palm_cover_start > 0 ? palm_cover_start : cav_end", "proximal edge of the cover"),
    ("cover_bar_w", "3", "crossbar on the wrist side of the cover"),
    ("cover_bar_h", "palm_cover_t + 1.2", ""),
    ("cover_step", "(palm_cover_t - cover_seat_z) / 4", "height of one of the four seat steps"),
    ("lip_kx", "Re_max + joint_gap + palm_run + lighten_wall + 3", "cover_lip_zone2d(): kx"),
    ("hex_pitch", "cover_hex + cover_web", "cover_holes2d(): p"),
]
for _i in range(5):
    _k = ("kr", "kr", "ku", "ku", "tR")[_i]
    _o = ("palm_len", "y_split", "mcp_axis_z") if _i < 4 else ("thumb_pos_x", "tTy", "thumb_pos_z")
    _ly = "dyl_@" if _i < 4 else "0"
    def _pt(lx, lz, r):
        return "%s + %s%d1 * (%s) + %s%d2 * %s + %s%d3 * (%s)" % (_o[r - 1], _k, r, lx, _k, r, _ly, _k, r, lz)
    _rows = [("tb_x0_@", "-(dRe_@ + joint_gap + %s)" % ("palm_run" if _i < 4 else "4"), "tendon: end of the level run (joint frame x)")]
    _rows += [("tB%s_@" % "xyz"[r - 1], _pt("tb_x0_@", "-rt", r), "tendon: point B, palm frame") for r in (1, 2, 3)]
    if _i < 4:
        _g = "-(dRe_@ + joint_gap + palm_run + palm_rise)"
        _rows += [("tu_@", "(%s - palm_x0) / cos(facet_ang)" % _pt(_g, "0", 1), "p2uv(@)[0]"),
                  ("tv_@", "(%s) * cover_pinch" % _pt(_g, "0", 2), "p2uv(@)[1]")]
    else:
        _rows += [("tu_@", "(thumb_pos_x - 6 - palm_x0) / cos(facet_ang)", "p2uv(4)[0]"), ("tv_@", "tv_0 + 4.7", "p2uv(4)[1]")]
    _rows += [
        ("tCx_@", "palm_x0 + tu_@ * cos(facet_ang) - run_ctr * sin(facet_ang)", "tendon: point C (start of the dorsal run), palm frame"),
        ("tCy_@", "tv_@", ""),
        ("tCz_@", "zfA - tu_@ * sin(facet_ang) - run_ctr * cos(facet_ang)", ""),
        ("rib_L_@", "sqrt((tCx_@ - tBx_@) ^ 2 + (tCy_@ - tBy_@) ^ 2)", "rising run: horizontal length"),
        ("rib_psi_@", "atan2(tCy_@ - tBy_@; tCx_@ - tBx_@) / 1 deg", "rising run: heading, degrees"),
        ("rib_beta_@", "atan2(tCz_@ - tBz_@; rib_L_@) / 1 deg", "rising run: elevation, degrees"),
        ("rib_len_@", "sqrt(rib_L_@ ^ 2 + (tCz_@ - tBz_@) ^ 2)", "rising run: length"),
        ("fl_y_@", "%d * fairlead_pitch" % (2, 0, -1, -2, 1)[_i], "fairlead slot of this digit"),
        ("run_yaw_@", "atan2(fl_y_@ - tv_@; u_fl - tu_@) / 1 deg", "dorsal run: heading in the facet frame, degrees"),
        ("run_len_@", "sqrt((fl_y_@ - tv_@) ^ 2 + (u_fl - tu_@) ^ 2)", "dorsal run: length"),
        ("bore_start_x1_@", "sqrt((dRe_@ + 1) ^ 2 - rt ^ 2) * cos_flex1_@ - rt * sin_flex1_@", "bore_start(Re, dFlex1)[0]"),
        ("bore_end_x1_@", "max(-(dRe_@ + joint_gap); min(bore_start_x1_@; -rt) - 0.5)", "bore_end_x(Re, dFlex1)")]
    PALM += [(a.replace("@", str(_i)), f.replace("@", str(_i)), n) for a, f, n in _rows]
for _k2 in range(5):
    PALM += cavity_rows("pl%d" % _k2, "cav_end - 8 + (palm_len - cav_end + 8) * %d / 4" % _k2, "1", "fuse_in")
# lug gusset (port): the part of the lug hull that fills in over the side wall, as a ruled loft
# between two 12 point sections at x = palm_x0 and at the end of the wall patch
PALM += outer_rows("pw", "palm_x0 + wrist_flare_len", "0")[:9]
def wall_y(tag, z):
    return "%s_hy * (1 - min(1; abs((%s - %s_zc) / %s_h)) ^ palm_exp) ^ (1 / palm_exp)" % (tag, z, tag, tag)
for _m, _z in enumerate(("z_cut", "lg_fz", "lg_fz / 2", "0", "lug_r - edge_r", "lg_top")):
    PALM += [("gz_%d" % _m, _z, "gusset level %d" % _m),
             ("gb_%d" % _m, wall_y("pw", "gz_%d" % _m), "side wall at the end of the wall patch"),
             ("gw_%d" % _m, wall_y("po0" if _m == 5 else "po3", "gz_%d" % _m), "side wall at the wrist end"),
             ("gf_%d" % _m, "lug_r - edge_r" if _m >= 3 else "lug_r - edge_r + (lg_fx + 3 - edge_r - lug_r + edge_r) * %s" % ("1" if _m < 2 else "0.5"),
              "front edge of the flat lug face at this level"),
             ("ga_%d" % _m, "gw_5" if _m == 5 else "y_lug0 + lug_t - (palm_x0 - gf_%d) / (pw_x - gf_%d) * (y_lug0 + lug_t - gb_%d)" % (_m, _m, _m),
              "hull line from the lug face to the end of the patch, at x = palm_x0")]
_cv = [("palm_x0 - 1 + (cav_end - 8 - palm_x0 + 1) * %d / 3" % k, "1") for k in range(4)]
_cv += [("cav_end - 8 + 8 * %g" % u, "%.12g" % (0.45 + 0.55 * math.sqrt(1 - u * u))) for u in (0.3, 0.55, 0.75, 0.9, 1)]
N_CAV = len(_cv)
for _k, (_x, _f) in enumerate(_cv):
    PALM += cavity_rows("pv%d" % _k, _x, _f)

sheet = doc.addObject("Spreadsheet::Sheet", "Params")
ALIASES = []
row = 1


# ---------------------------------------------------------------------------------------
#  Gauntlet (gauntlet_make; arm_style = "wrist", drive = "body"): the stations of g_loft() and
#  the section law fsec() as cells; three forearm sections (forearm_sections has three rows).
# ---------------------------------------------------------------------------------------
USER += [
    ("brim_flare", 2, "flare of the proximal rim of the gauntlet"),
    ("act_deck_offset", 30, "distance of the tensioner block from the wrist axis"),
    ("act_pitch", 9, "pitch of the slider channels"),
]
for _k, _row in enumerate(([12, 58, 40, 2.8], [75, 68, 52, 2.6], [135, 80, 64, 2.5])):
    USER += [("fs%d_%s" % (_k, _c), _v, "forearm_sections[%d][%d]: %s" % (_k, _j, _t)) for _j, (_c, _v, _t) in enumerate(zip(
        "dwhe", _row, ("distance from the wrist axis", "width", "thickness", "superellipse exponent")))]


def fsec_e(d, col):
    """fsec(d)[col]: smoothstep interpolation between the three forearm sections."""
    return "(%s >= fs1_d ? fs1_%s + (fs2_%s - fs1_%s) * %s : fs0_%s + (fs1_%s - fs0_%s) * %s)" % (
        d, col, col, col, sstep_e("(%s - fs1_d) / (fs2_d - fs1_d)" % d), col, col, col, sstep_e("(%s - fs0_d) / (fs1_d - fs0_d)" % d))


def gsec_rows(tag, d, rim=False):
    """Outer section of the gauntlet shell at distance d: half width _hy and crown height _hz
    (g_ring(d, pad_t + shell_t, ..), with the rim roll-over if rim)."""
    D = tag + "_d"
    rows = [(D, d, "distance from the wrist axis"), (tag + "_w", fsec_e(D, "w"), ""), (tag + "_h", fsec_e(D, "h"), ""),
            (tag + "_e", fsec_e(D, "e"), ""),
            (tag + "_fl", "brim_flare * " + sstep_e("(%s - (g_d1 - 12)) / 12" % D), "g_flare(d)"),
            (tag + "_wd", "g_wide0 * (1 - %s)" % sstep_e("(%s - g_d0) / arm_blend_len" % D), "g_wide(d)")]
    if rim:
        rows += [(tag + "_u", "min(1; max(0; 1 - min(%s - g_d0; g_d1 - %s) / rim_e))" % (D, D), ""),
                 (tag + "_rm", "rim_round * (1 - sqrt(1 - %s_u ^ 2))" % tag, "|g_rim(d)|"),
                 (tag + "_cy", "%s_w / 2 + pad_t + %s_fl + %s_rm" % (tag, tag, tag), "cavity half width"),
                 (tag + "_cz", "%s_h / 2 + pad_t + %s_fl + %s_rm" % (tag, tag, tag), "cavity half height")]
    rm = " - %s_rm" % tag if rim else ""
    rows += [(tag + "_hy", "%s_w / 2 + pad_t + shell_t + %s_fl + %s_wd%s" % (tag, tag, tag, rm), "outer half width"),
             (tag + "_hz", "%s_h / 2 + pad_t + shell_t + %s_fl%s" % (tag, tag, rm), "outer half height")]
    return rows


G_U = (0, 0.07, 0.2, 0.4, 0.7)
G_N = 48                                    # 3 * NS intervals between the rim zones (quality = "export")
G_ST = (["g_d1 - rim_e * %r" % u for u in G_U]
        + ["g_d1 - rim_e + (g_d0 - g_d1 + 2 * rim_e) * %d / %d" % (k, G_N) for k in range(G_N + 1)]
        + ["g_d0 + rim_e * %r" % u for u in reversed(G_U)])
GAUNT = [
    ("g_d0", "fs0_d", "distal end of the gauntlet"), ("g_d1", "fs2_d", "proximal end"),
    ("arm_blend_len", "48", "length over which the hinge arms fade into the shell"),
    ("g_wide0", "max(0; y_arm0 + arm_t + 0.3 - (fs0_w / 2 + pad_t + shell_t))", "side flare at the distal end"),
    ("act_off", "act_deck_offset", "auto_fit = false: sec_shift = 0"),
    ("act_floor", "1.2", ""), ("act_h", "act_floor + act_chan_h", ""), ("act_window", "slider_len + 0.5", "lip-free loading window"),
    ("act_axis_z", "act_floor + slider_h / 2", ""), ("act_foot", "1.5", ""), ("act_flare", "8", ""), ("act_tail", "14", ""),
    ("act_top", "act_h + lid_t", "top of the block (deck frame)"), ("rib_round", "1.5", ""), ("adj_head_d", "6.5", ""),
    ("adj_access", "20", ""), ("ramp_d0", "g_d0 + rim_round + 1", "where the ramp meets the shell"), ("ramp_w", "act_width - 10", ""),
    ("wrist_cb_d", "wrist_pin_d + 2 * wrist_pin_lip + 0.6", ""), ("lug_swing_r", "sqrt(lug_r ^ 2 + z_cut ^ 2) + 1", ""),
    ("blk_in", "0.15", "port only: the roots of the arms lie this far under the shell skin"),
    ("blk_k", "0.95", "port only: a foot point of the block lies within this fraction of the shell's half width (a wide block: "
     "OpenSCAD's hull is tangent to the flank lower down; here the face meets the skin at this point and crosses it)"),
    ("blk_ext", "1", "port only: the block's faces run on under the shell skin by this length"),
    ("blk_z0", "4", "port only: level of the block's flat base inside the shell (the 4 of act_block_hull())"),
]
for _k, _d in enumerate(G_ST):
    GAUNT += gsec_rows("g%d" % _k, _d, rim=True)
    GAUNT += [("g%d_p%d" % (_k, _j), "cos(%r) ^ (2 / g%d_e)" % (5.625 * _j, _k), "") for _j in range(1, 16)]
# deck frame: g_top() at five points along the block
for _k in range(5):
    GAUNT += gsec_rows("gt%d" % _k, "act_off + act_len * %r" % (_k / 4))
GAUNT += [
    ("deck_ang", "atan((gt4_hz - gt0_hz) / act_len) / 1 deg", "tilt of the deck, degrees"),
    ("z_deck", "(gt0_hz + gt4_hz) / 2 - 1.5 + max(0; gt1_hz - (gt0_hz + (gt4_hz - gt0_hz) * 0.25); gt2_hz - (gt0_hz + gt4_hz) / 2; "
               "gt3_hz - (gt0_hz + (gt4_hz - gt0_hz) * 0.75))", "deck centre, top face (deck_sink = 1.5)"),
    ("dk_c", "cos(deck_ang)", ""), ("dk_s", "sin(deck_ang)", ""), ("dk_x0", "-(act_off + act_len / 2)", "deck origin"),
    ("blk_xr", "-(act_off + act_len + act_tail)", "foot of the block: rear"), ("blk_xf", "-act_off + act_foot", "front corners"),
    ("blk_xt", "-ramp_d0", "toe"), ("blk_yf", "act_width / 2 + act_flare", "half width of the foot"), ("blk_yt", "ramp_w / 2", "half width of the toe"),
    ("blk_yc", "0.5 * blk_yf", "port only: the part of the rear foot edge that the straight rear edge of the top is joined to"),
    ("blk_gr", "1", "port only: spacing exponent of the foot points joined to the rear corners of the top"),
    ("blk_gf", "0.55", "port only: spacing exponent of the foot points joined to the front corners of the top"),
]
# the 64 points of the block's foot on the shell, in the order of the top outline (see block_top())
BLK_FOOT = ([("blk_xr", "-blk_yc + 2 * blk_yc * %d / 10" % j, "s") for j in range(11)]
            + [("blk_xr", "blk_yc + (blk_yf - blk_yc) * (%d / 8) ^ blk_gr" % k, "s") for k in range(1, 8)]
            + [("blk_xr + (blk_xf - blk_xr) * %d / 6" % j, "blk_yf", "s") for j in range(7)]
            + [("blk_xf + (blk_xt - blk_xf) * (%d / 8) ^ blk_gf" % k, "blk_yf + (blk_yt - blk_yf) * (%d / 8) ^ blk_gf" % k, "d") for k in range(1, 8)]
            + [("blk_xt", "blk_yt - 2 * blk_yt * %d / 10" % j, "") for j in range(11)]
            + [("blk_xf + (blk_xt - blk_xf) * (%d / 8) ^ blk_gf" % (8 - k), "-blk_yf - (blk_yt - blk_yf) * (%d / 8) ^ blk_gf" % (8 - k), "d") for k in range(1, 8)]
            + [("blk_xf + (blk_xr - blk_xf) * %d / 6" % j, "-blk_yf", "s") for j in range(7)]
            + [("blk_xr", "-blk_yc - (blk_yf - blk_yc) * (%d / 8) ^ blk_gr" % (8 - k), "s") for k in range(1, 8)])
assert len(BLK_FOOT) == 64


def shell_z_rows(tag, x, y, mode):
    """A point on the outer skin of the gauntlet (rim = 0) at plan position (x, y). A foot wider than
    blk_k of the shell's half width is drawn in: mode "s" scales y (rear edge and sides), mode "d"
    scales its distance from the toe corner (the diagonals), "" leaves it (the toe)."""
    lim = "min(blk_yf; blk_k * %s_hy)" % tag
    yy = {"s": "%s_yr * %s / blk_yf" % (tag, lim),
          "d": "(%s_yr < 0 ? -1 : 1) * (blk_yt + (abs(%s_yr) - blk_yt) * (%s - blk_yt) / (blk_yf - blk_yt))" % (tag, tag, lim),
          "": "%s_yr" % tag}[mode]
    return ([(tag + "_x", x, ""), (tag + "_yr", y, "")] + gsec_rows(tag, "-%s_x" % tag) + [
        (tag + "_y", yy, "kept on the crown side of the shell's flank"),
        (tag + "_z", "%s_hz * (1 - min(1; abs(%s_y) / %s_hy) ^ %s_e) ^ (1 / %s_e)" % (tag, tag, tag, tag, tag), "shell surface")])


for _k, (_x, _y, _m) in enumerate(BLK_FOOT):
    GAUNT += shell_z_rows("bf%d" % _k, _x, _y, _m)
# roots of the hinge arms: the shell wall at the end of the blend, at four heights
ROOT_Z = ("-(lug_r - edge_r)", "(lug_r - edge_r)", "(lug_r - 0.05)", "-(lug_r - 0.05)")
GAUNT += gsec_rows("rt", "g_d0 + arm_blend_len")
GAUNT += [("rt_y%d" % _k, "rt_hy * (1 - (abs(%s) / rt_hz) ^ rt_e) ^ (1 / rt_e) - blk_in" % _z, "shell wall less blk_in at z = %s" % _z)
          for _k, _z in enumerate(ROOT_Z)]
# the wall between its distal end (behind the rim roll) and the end of the blend, at eight heights
GAUNT += gsec_rows("ra", "g_d0 + rim_e")
# (the lowest row lies on the bed and rw_in0 under the skin: the hull has nothing to fill at the bed, below
#  the pivot disc, and the slab comes out of the skin between that row and the next, at the disc's underside)
GAUNT += [("rw_in0", "0.4", "port only: the root slab's bed row lies this far under the shell skin"),
          ("rw_z0", "z_cut - bed_dip", ""), ("rw_z1", "max(rw_z0 + 0.5; -lug_r)", "")]
GAUNT += [("rw_z%d" % _k, "rw_z1 + (lug_r - 0.05 - rw_z1) * %d / 6" % (_k - 1), "") for _k in range(2, 8)]
for _k in range(8):
    GAUNT += [("%s_w%d" % (_t, _k), "%s_hy * (1 - (abs(rw_z%d) / %s_hz) ^ %s_e) ^ (1 / %s_e) - %s" % (_t, _k, _t, _t, _t, "rw_in0" if _k == 0 else "0.1"),
               "shell wall less %s" % ("rw_in0" if _k == 0 else "0.1")) for _t in ("ra", "rt")]


def block_top(i):
    """Outline of the block top drawn in by i (deck frame x, y): rbox([act_len - 2 i, act_width - 2 i], 5 - i)
    as 64 points: rear edge (11), corner (7), side (7), corner (7), front edge (11), and back."""
    a, b, r = "(act_len / 2 - %s)" % i, "(act_width / 2 - %s)" % i, "(5 - %s)" % i
    cs = lambda phi: (repr(round(math.cos(math.radians(phi)), 9)), repr(round(math.sin(math.radians(phi)), 9)))
    pts = [("-" + a, "-(%s - %s) + 2 * (%s - %s) * %d / 10" % (b, r, b, r, j)) for j in range(11)]
    pts += [("-(%s - %s) + %s * %s" % (a, r, r, cs(180 - 11.25 * k)[0]), "(%s - %s) + %s * %s" % (b, r, r, cs(180 - 11.25 * k)[1])) for k in range(1, 8)]
    pts += [("-(%s - %s) + 2 * (%s - %s) * %d / 6" % (a, r, a, r, j), b) for j in range(7)]
    pts += [("(%s - %s) + %s * %s" % (a, r, r, cs(90 - 11.25 * k)[0]), "(%s - %s) + %s * %s" % (b, r, r, cs(90 - 11.25 * k)[1])) for k in range(1, 8)]
    pts += [(a, "(%s - %s) - 2 * (%s - %s) * %d / 10" % (b, r, b, r, j)) for j in range(11)]
    pts += [("(%s - %s) + %s * %s" % (a, r, r, cs(-11.25 * k)[0]), "-(%s - %s) + %s * %s" % (b, r, r, cs(-11.25 * k)[1])) for k in range(1, 8)]
    pts += [("(%s - %s) - 2 * (%s - %s) * %d / 6" % (a, r, a, r, j), "-" + b) for j in range(7)]
    pts += [("-(%s - %s) + %s * %s" % (a, r, r, cs(-90 - 11.25 * k)[0]), "-(%s - %s) + %s * %s" % (b, r, r, cs(-90 - 11.25 * k)[1])) for k in range(1, 8)]
    assert len(pts) == 64
    return pts


# The three levels of the rolled top edge (inset, drop below act_top). A level is part of the hull only
# where it stands out of the line from the foot to the level above; elsewhere (the shallow front and
# rear slopes) its point is moved onto that line, at its own height. Deck frame; bt<k>_x<l>, _y<l>.
BLK_TOP = [block_top(i) for i in ("0", "act_edge * 0.292893219", "act_edge")]
BLK_DROP = ("act_edge", "act_edge * 0.292893219", "0")
for _k in range(64):
    _t = "bt%d" % _k
    (_x1, _y1), (_x2, _y2), (_x3, _y3) = [lv[_k] for lv in BLK_TOP]
    _z1, _z2, _z3 = ["(act_top - %s)" % d for d in BLK_DROP]
    GAUNT += [
        (_t + "_fx", "(bf%d_x - dk_x0) * dk_c - (bf%d_z - z_deck) * dk_s" % (_k, _k), "foot point %d in the deck frame" % _k),
        (_t + "_fz", "(bf%d_x - dk_x0) * dk_s + (bf%d_z - z_deck) * dk_c" % (_k, _k), ""),
        (_t + "_x3", _x3, ""), (_t + "_y3", _y3, ""),
        (_t + "_t2", "(%s - %s_fz) / (%s - %s_fz)" % (_z2, _t, _z3, _t), ""),
        (_t + "_p2x", "%s_fx + (%s_x3 - %s_fx) * %s_t2" % (_t, _t, _t, _t), ""), (_t + "_p2y", "bf%d_y + (%s_y3 - bf%d_y) * %s_t2" % (_k, _t, _k, _t), ""),
        (_t + "_s2", "(%s - %s_p2x) * (%s_fx - %s_x3) + (%s - %s_p2y) * (bf%d_y - %s_y3)" % (_x2, _t, _t, _t, _y2, _t, _k, _t), "> 0: level 2 stands out"),
        (_t + "_x2", "%s_s2 > 0 ? %s : %s_p2x" % (_t, _x2, _t), ""), (_t + "_y2", "%s_s2 > 0 ? %s : %s_p2y" % (_t, _y2, _t), ""),
        (_t + "_t1", "(%s - %s_fz) / (%s - %s_fz)" % (_z1, _t, _z2, _t), ""),
        (_t + "_p1x", "%s_fx + (%s_x2 - %s_fx) * %s_t1" % (_t, _t, _t, _t), ""), (_t + "_p1y", "bf%d_y + (%s_y2 - bf%d_y) * %s_t1" % (_k, _t, _k, _t), ""),
        (_t + "_s1", "(%s - %s_p1x) * (%s_fx - %s_x2) + (%s - %s_p1y) * (bf%d_y - %s_y2)" % (_x1, _t, _t, _t, _y1, _t, _k, _t), "> 0: level 1 stands out"),
        (_t + "_x1", "%s_s1 > 0 ? %s : %s_p1x" % (_t, _x1, _t), ""), (_t + "_y1", "%s_s1 > 0 ? %s : %s_p1y" % (_t, _y1, _t), ""),
        # the line from level 1 through the foot point, carried on under the skin
        (_t + "_L", "sqrt((%s_fx - %s_x1) ^ 2 + (bf%d_y - %s_y1) ^ 2 + (%s_fz - %s) ^ 2)" % (_t, _t, _k, _t, _t, _z1), ""),
        (_t + "_gx", "%s_fx + (%s_fx - %s_x1) * blk_ext / %s_L" % (_t, _t, _t, _t), "sunk foot point, deck frame"),
        (_t + "_gy", "bf%d_y + (bf%d_y - %s_y1) * blk_ext / %s_L" % (_k, _k, _t, _t), ""),
        (_t + "_gz", "%s_fz + (%s_fz - %s) * blk_ext / %s_L" % (_t, _t, _z1, _t), ""),
    ]



def heading(text):
    global row
    row += 1
    sheet.set("A%d" % row, text)
    sheet.setStyle("A%d" % row, "bold")
    row += 1


def put(alias, value, note):
    global row
    sheet.set("A%d" % row, alias)
    sheet.set("B%d" % row, str(value))
    sheet.setAlias("B%d" % row, alias)
    if note:
        sheet.set("C%d" % row, note)
    ALIASES.append(alias)
    row += 1


heading("PEC HAND parametric port - user parameters (names of openscad/pechand.scad; mm and degrees)")
# the model version, read from openscad/pechand.scad at build time (a text cell)
_scad = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "openscad", "pechand.scad"), encoding="utf-8").read()
VERSION = re.search(r'^pechand_version\s*=\s*"([^"]+)"', _scad, re.M).group(1)
put("pechand_version", "'" + VERSION, "version of openscad/pechand.scad this document was built from (text)")
doc.Comment = "PEC HAND %s, parametric port" % VERSION
for a, v, n in USER:
    put(a, v, n)
heading("Derived dimensions (formulas - do not edit)")
for a, f, n in BASICS + GLOBAL:
    put(a, "=" + f, n)
for i in range(5):
    heading("Derived dimensions of digit %d (%s)" % (i, DIGITS[i]))
    for a, f, n in per_digit(i)[4:]:
        put(a, "=" + f, n)
heading("Palm: derived dimensions and ring points of the outer and cavity sections")
for a, f, n in PALM:
    put(a, "=" + f, n)
heading("Gauntlet: derived dimensions, sections of the shell and the foot of the tensioner block")
for a, f, n in GAUNT:
    put(a, "=" + f, n)
TH_DIRS = []
if not os.environ.get("PECHAND_ONLY") or "palm" in os.environ["PECHAND_ONLY"].split(","):
    doc.recompute()
    TH_DIRS = thumb_dirs(lambda a: float(getattr(sheet.get(a), "Value", sheet.get(a))))
    heading("Thumb mound: support planes of the half-spaces (direction in the thumb frame fixed at build time)")
    for j, u in enumerate(TH_DIRS):
        a, f, n = th_support_cell(j, u)
        put(a, "=" + f, n)
sheet.setColumnWidth("A", 150)
sheet.setColumnWidth("B", 90)
sheet.setColumnWidth("C", 520)
doc.recompute()

_alias_re = re.compile(r"\b(" + "|".join(sorted(ALIASES, key=len, reverse=True)) + r")\b")
CUR = {"digit": "", "prefix": "", "features": []}     # the part being built


def E(expr):
    """Expression text: '@' -> current digit index, spreadsheet aliases prefixed by 'Params.'."""
    return _alias_re.sub(r"Params.\1", str(expr).replace("@", CUR["digit"]))


def val(expr):
    v = sheet.evalExpression(E(expr))
    return float(getattr(v, "Value", v))


V = App.Vector
ROT_XY = App.Rotation()                      # sketch (x, y) -> model (X, Y); normal +Z
ROT_XZ = App.Rotation(V(1, 0, 0), 90)        # sketch (x, y) -> model (X, Z); normal -Y
ROT_YZ = App.Rotation(0.5, 0.5, 0.5, 0.5)    # sketch (x, y) -> model (Y, Z); normal +X
ROT_Y = App.Rotation(V(1, 0, 0), -90)        # cylinder axis (local Z) -> +Y
ROT_X = App.Rotation(V(0, 1, 0), 90)         # cylinder axis (local Z) -> +X


# ---------------------------------------------------------------------------------------
#  Shared feature helpers (every dimension is an expression in spreadsheet aliases)
# ---------------------------------------------------------------------------------------
def begin(part, digit=""):
    CUR.update(digit=str(digit), prefix=part + "_", features=[])


def add(type_id, name):
    o = doc.addObject(type_id, CUR["prefix"] + name)
    CUR["features"].append(o)
    return o


def finish(final):
    """Name the final solid by the part ID and file the features in <part>_features."""
    part = CUR["prefix"][:-1]
    CUR["features"].remove(final)
    group = doc.addObject("App::DocumentObjectGroup", part + "_features")
    group.Group = CUR["features"]
    for o in CUR["features"]:
        o.Visibility = False
    assert final.Name == part, final.Name
    return final


def place(o, base, rot):
    """Fixed rotation, position driven by expressions."""
    o.Placement = App.Placement(V(*[val(b) for b in base]), rot)
    for ax, b in zip("xyz", base):
        if str(b) != "0":
            o.setExpression("Placement.Base." + ax, E(b))


def dim(sk, kind, geo, pos, expr, name):
    """Named DistanceX / DistanceY from the sketch origin to a point, driven by an expression."""
    c = sk.addConstraint(Sketcher.Constraint(kind, -1, 1, geo, pos, val(expr)))
    sk.renameConstraint(c, name)
    sk.setExpression("Constraints." + name, E(expr))


def profile(name, base, verts, arcs=None, rot=ROT_XZ):
    """Closed sketch through `verts`, every coordinate driven by an expression.

    base:  (x, y, z) expressions of the sketch origin in the model.
    verts: list of (x, y) or (x, y, fix). x and y are expressions in spreadsheet aliases;
           fix = "xy" (default), "x", "y" or "" tells which coordinates get a constraint
           (an arc end that is already fixed by the arc takes one coordinate or none).
    arcs:  {edge index: dict(ccw=bool, tangent_next=bool, centre=(x, y))} - edge i runs from
           vertex i to vertex i + 1 and is an arc about `centre` (expressions; default the sketch
           origin); all other edges are lines.
    """
    arcs = arcs or {}
    sk = add("Sketcher::SketchObject", name)
    n = len(verts)
    P = [V(val(v[0]), val(v[1]), 0) for v in verts]
    ends = []                                    # per edge: (pos of its start, pos of its end)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        if i in arcs:
            ccw = arcs[i]["ccw"]
            s, e = (a, b) if ccw else (b, a)
            cen = arcs[i].get("centre", ("0", "0"))
            C = V(val(cen[0]), val(cen[1]), 0)
            circle = Part.Circle(C, V(0, 0, 1), (s - C).Length)
            sk.addGeometry(Part.ArcOfCircle(circle, math.atan2(s.y - C.y, s.x - C.x), math.atan2(e.y - C.y, e.x - C.x)), False)
            ends.append((1, 2) if ccw else (2, 1))
            if cen == ("0", "0"):
                sk.addConstraint(Sketcher.Constraint("Coincident", i, 3, -1, 1))
            else:
                for kind, expr, axis, tag in (("DistanceX", cen[0], -2, "cx%d" % i), ("DistanceY", cen[1], -1, "cy%d" % i)):
                    if expr == "0":
                        sk.addConstraint(Sketcher.Constraint("PointOnObject", i, 3, axis))
                    else:
                        dim(sk, kind, i, 3, expr, tag)
        else:
            sk.addGeometry(Part.LineSegment(a, b), False)
            ends.append((1, 2))
    for i in range(n):
        j = (i + 1) % n
        if i in arcs and arcs[i].get("tangent_next"):
            sk.addConstraint(Sketcher.Constraint("Tangent", i, ends[i][1], j, ends[j][0]))
        else:
            sk.addConstraint(Sketcher.Constraint("Coincident", i, ends[i][1], j, ends[j][0]))
    for i, v in enumerate(verts):
        fix = v[2] if len(v) > 2 else "xy"
        if "x" in fix:
            dim(sk, "DistanceX", i, ends[i][0], v[0], "x%d" % i)
        if "y" in fix:
            dim(sk, "DistanceY", i, ends[i][0], v[1], "y%d" % i)
    place(sk, base, rot)
    return sk


def extrude(name, sketch, length_expr, symmetric=True):
    """Extrusion along the sketch normal; symmetric = centred on the sketch plane."""
    ex = add("Part::Extrusion", name)
    ex.Base = sketch
    ex.DirMode = "Normal"
    ex.Symmetric = symmetric
    ex.Solid = True
    ex.setExpression("LengthFwd", E(length_expr))
    return ex


def section(name, x_expr, hy_expr, hz_expr, hz_bottom=None, zc_expr="0"):
    """Superelliptical section |y/hy|^n + |z/hz|^n = 1 (n = finger_exp) in the YZ plane at x.
    As ring() of pechand.scad: half height hz above and hz_bottom (default hz) below z = zc.

    Cubic B-splines with four poles each. One span per quadrant: poles (a, 0), (a, k b),
    (k a, b), (0, b), exact on the axes and on the diagonal. Two spans per quadrant (SPANS = 2):
    split on the diagonal point (m a, m b), each half also exact at its middle parameter."""
    sk = add("Sketcher::SketchObject", name)
    if SPANS == 1:
        unit = [[("1", "0"), ("1", "bez_k"), ("bez_k", "1"), ("0", "1")]]
    else:
        half = [("1", "0"), ("1", "bez_h1"), ("(bez_m + bez_h2)", "(bez_m - bez_h2)"), ("bez_m", "bez_m")]
        unit = [half, [(q, p) for p, q in reversed(half)]]
    quads = [(1, 1, False), (-1, 1, True), (-1, -1, False), (1, -1, True)]   # counter-clockwise
    for q, (sy, sz, rev) in enumerate(quads):
        ya = ("" if sy > 0 else "-") + "(%s)" % hy_expr
        zb = "(%s)" % hz_expr if sz > 0 else "-(%s)" % (hz_bottom or hz_expr)
        spans = [[("0" if u == "0" else ya if u == "1" else "%s * %s" % (u, ya),
                   "0" if w == "0" else zb if w == "1" else "%s * %s" % (w, zb)) for u, w in span] for span in unit]
        if rev:
            spans = [list(reversed(span)) for span in reversed(spans)]
        for s, poles in enumerate(spans):
            pts = [V(val(p[0]), val(p[1]), 0) for p in poles]
            before = len(sk.Geometry)
            spline = sk.addGeometry(Part.BSplineCurve(pts, None, None, False, 3, None, False), False)
            sk.exposeInternalGeometry(spline)       # pole circles (their equal weights come constrained)
            circles = [g for g in range(before + 1, len(sk.Geometry)) if sk.Geometry[g].TypeId == "Part::GeomCircle"]
            for j, g in enumerate(circles[:4]):
                for kind, expr, axis in (("DistanceX", poles[j][0], "y"), ("DistanceY", poles[j][1], "z")):
                    if expr == "0":
                        sk.addConstraint(Sketcher.Constraint("PointOnObject", g, 3, -2 if kind == "DistanceX" else -1))
                    else:
                        dim(sk, kind, g, 3, expr, "q%d_s%d_p%d_%s" % (q, s, j, axis))
    place(sk, (x_expr, "0", zc_expr), ROT_YZ)
    return sk


def cylinder(name, d_expr, h_expr, base, rot):
    """Cylinder from `base` along +Y (ROT_Y), +X (ROT_X) or +Z (App.Rotation())."""
    c = add("Part::Cylinder", name)
    c.setExpression("Radius", E("(%s) / 2" % d_expr))
    c.setExpression("Height", E(h_expr))
    place(c, base, rot)
    return c


def box(name, base, size):
    b = add("Part::Box", name)
    for prop, s in zip(("Length", "Width", "Height"), size):
        b.setExpression(prop, E(s))
    place(b, base, App.Rotation())
    return b


def boolean(kind, name, shapes):
    """kind: Cut or Common (base, tool), MultiFuse or MultiCommon (list)."""
    o = add("Part::" + kind, name)
    if kind in ("Cut", "Common"):
        o.Base, o.Tool = shapes
    else:
        o.Shapes = shapes
    return o


def pitched(name, obj, at_x, angle):
    """Copy of obj turned by `angle` (flexion, about +Y) around the Y axis through x = at_x."""
    lk = add("App::Link", name)
    lk.LinkedObject = obj
    lk.setExpression("Placement", E("placement(vector(%s; 0; 0); rotation(vector(0; 1; 0); %s))" % (at_x, angle)))
    return lk


# rotation by the rest pitch / by rest + flexion limit (middle joint), flexion positive about +Y:
# (x, z) -> (x cos + z sin, -x sin + z cos); and by the base joint limit the other way round
def rot_rest(x, z):
    return ("(%s) * cos_rest2_@ + (%s) * sin_rest2_@" % (x, z), "-(%s) * sin_rest2_@ + (%s) * cos_rest2_@" % (x, z))


def rot_end(x, z):
    return ("(%s) * cos_end2_@ + (%s) * sin_end2_@" % (x, z), "-(%s) * sin_end2_@ + (%s) * cos_end2_@" % (x, z))


def rot_back1(x, z):
    return ("(%s) * cos_flex1_@ - (%s) * sin_flex1_@" % (x, z), "(%s) * sin_flex1_@ + (%s) * cos_flex1_@" % (x, z))


def rot_back2(x, z):
    return ("(%s) * cos_flex2_@ - (%s) * sin_flex2_@" % (x, z), "(%s) * sin_flex2_@ + (%s) * cos_flex2_@" % (x, z))


# ---------------------------------------------------------------------------------------
#  <digit>_prox  (digit_prox_make(i)), joint frame
# ---------------------------------------------------------------------------------------
def prox_make(i):
    part = DIGITS[i] + "_prox"
    begin(part, i)
    O, AT_L = ("0", "0", "0"), ("dL1_@", "0", "0")

    # Body: loft through superelliptical sections at x = -Re, 0 and L. The width is constant behind
    # the base axis and tapers linearly to the middle joint, so three sections and a ruled loft give
    # the width law of the OpenSCAD loft (which samples it at NS + 1 stations).
    loft = add("Part::Loft", "body_loft")
    loft.Sections = [section("section_back", "-dRe_@", "dW_@ / 2", "dRe_@"),
                     section("section_base", "0", "dW_@ / 2", "dRe_@"),
                     section("section_mid", "dL1_@", "dWp_@ / 2", "dRe_@")]
    loft.Solid = True
    loft.Ruled = True

    # Palmar flat (bed_cut). Taken off the body first: it removes the palmar crown of the loft, where
    # the round of the next cut would only touch the surface.
    bed = box("bed_box", ("-100", "-100", "-dZb_@ - 50"), ("400", "200", "50"))
    body0 = boolean("Cut", "body_flat", (loft, bed))

    # intersection with ear2d(Re, zb + 0.5, L + Re): its only effect on this loft is the round under
    # the base axis, modelled as the corner that the intersection removes
    corner = profile("base_round_profile", O, [
        ("-dRe_@", "0"), ("0", "-dRe_@", "x"), ("0", "-dRe_@ - 2"), ("-dRe_@ - 2", "-dRe_@ - 2"), ("-dRe_@ - 2", "0")],
        arcs={0: dict(ccw=True)})
    body1 = boolean("Cut", "body_round", (body0, extrude("base_round_cut", corner, "dW_@ + 4")))

    # shoulder_cut(Re, zb, dFlex2, Wp + 4) at the middle joint, pitched by dRest2: the space swept by
    # the ears of the distal phalanx (ear2d grown by joint_gap) from rest to the flexion limit.
    # Closed form of the sweep on the side of this part: the round + the sector swept by the
    # dorsal heel + the ear at the flexion limit.
    R, Z, X = "ear_R_@", "ear_Z_@", "ear_X_@"
    sweep = profile("shoulder_sweep_profile", AT_L, [
        ("0", "0"),
        rot_rest("-" + R, "0"),
        rot_rest("-" + R, R),                    # heel corner at rest -> arc about the axis ->
        rot_end("-" + R, R) + ("",),             # heel corner at the flexion limit (set by the arc angle)
        rot_end(X, R),
        rot_end(X, "-" + Z),
        rot_end("0", "-" + Z)],
        arcs={2: dict(ccw=False)})
    c = sweep.addConstraint(Sketcher.Constraint("Angle", 2, math.radians(val("dFlex2_@"))))
    sweep.renameConstraint(c, "sweep_angle")
    sweep.setExpression("Constraints.sweep_angle", E("dFlex2_@ * 1 deg"))
    # The round of the ears is flattened at ear_Z; below about 55 degrees of flexion the flats at rest
    # and at the limit cross inside the round and leave a ridge that no ear position reaches.
    ridge = profile("shoulder_ridge_profile", AT_L, [
        ("-ear_apex_@ * sin_mid2_@", "-ear_apex_@ * cos_mid2_@"),
        rot_rest("-2 * " + R, "-" + Z),
        rot_end("2 * " + R, "-" + Z)])
    shoulder_round = boolean("Cut", "shoulder_round", (
        cylinder("shoulder_round_full", "2 * ear_R_@", "dWp_@ + 4", ("dL1_@", "-(dWp_@ + 4) / 2", "0"), ROT_Y),
        extrude("shoulder_ridge", ridge, "dWp_@ + 6")))
    shoulder = boolean("MultiFuse", "shoulder_cut", [extrude("shoulder_sweep", sweep, "dWp_@ + 4"), shoulder_round])
    body2 = boolean("Cut", "body_shoulder", (body1, shoulder))

    # slot_cut(Re, zb, dFlex1, dWt1) at the base joint: round Re + 1, everything behind the axis, and
    # the palm knuckle (tongue2d grown by joint_gap) at the flexion limit - of which only the palmar
    # strip of its root reaches outside the first two.
    wslot = "dWt1_@ + 2 * side_gap"
    strip = profile("slot_root_profile", O, [
        ("0", "0"), rot_back1("-root_len_@", "0"), rot_back1("-root_len_@", "-" + Z), rot_back1("0", "-" + Z)])
    slot = boolean("MultiFuse", "slot_cut", [
        cylinder("slot_round", "2 * (dRe_@ + 1)", wslot, ("0", "-(%s) / 2" % wslot, "0"), ROT_Y),
        box("slot_back", ("-3 * dRe_@", "-(%s) / 2" % wslot, "-3 * dRe_@"), ("3 * dRe_@", wslot, "6 * dRe_@")),
        extrude("slot_root", strip, wslot)])
    body3 = boolean("Cut", "body_slot", (body2, slot))

    # knuckle of the middle joint: tongue(Re, Re + 1, dWt2) pitched by dRest2, kept below the dorsal
    # surface and above the palmar flat (the box carries the bed cut for this solid). The box ends
    # 0.01 mm above z = Re: a face on z = Re touches the round of the knuckle along a line, and the
    # intersection came out empty where the root line of the tongue also lay in that plane.
    qx = "-(dRe_@ + joint_gap + 3)"
    d = math.hypot(val(qx), 0.3 * val("dRe_@"))
    t_ang = math.atan2(0.3 * val("dRe_@"), val(qx)) - math.acos(val("dRe_@") / d) - math.radians(val("dRest2_@"))
    tongue = profile("knuckle_profile", AT_L, [
        rot_rest(qx, "0.3 * dRe_@"),
        rot_rest(qx, "-dRe_@"),
        rot_rest("0", "-dRe_@"),                 # -> arc about the axis, tangent to the root line ->
        (val("dRe_@") * math.cos(t_ang), val("dRe_@") * math.sin(t_ang), "")],
        arcs={2: dict(ccw=True, tangent_next=True)})
    knuckle = boolean("MultiCommon", "knuckle", [
        extrude("knuckle_tongue", tongue, "dWt2_@"),
        box("knuckle_box", ("0", "-dW_@", "-dZb_@"), ("dL1_@ + 2 * dRe_@", "2 * dW_@", "dZb_@ + dRe_@ + 0.01"))])
    blank = boolean("MultiFuse", "blank", [body3, knuckle])

    # pin holes; snap pin seats: both faces on the thumb, the outer face of each knuckle-rod pair
    # on the fingers (+Y for index and ring, -Y for middle and little; right hand)
    cuts = [cylinder("pin_hole_base", "pin_run_d", "dW_@ + 4", ("0", "-(dW_@ + 4) / 2", "0"), ROT_Y),
            cylinder("pin_hole_mid", "pin_hold_d", "dW_@ + 4", ("dL1_@", "-(dW_@ + 4) / 2", "0"), ROT_Y)]
    for sy in ([-1, 1] if i == 4 else [1 if i % 2 == 0 else -1]):
        y0 = "dW_@ / 2 - snap_cb" if sy > 0 else "-(dW_@ / 2 - snap_cb) - 10"
        cuts.append(cylinder("pin_seat_" + ("radial" if sy > 0 else "ulnar"), "snap_cb_d", "10", ("0", y0, "0"), ROT_Y))

    # tendon: closed bore from the base axis to bore_end_x() inside the knuckle, then tendon_slot()
    cuts.append(cylinder("tendon_bore", "tendon_hole_d", "dL1_@ + bore_end_x2_@", ("0", "0", "-rt"), ROT_X))
    # The roof axis is raised by 0.01 mm: at dRest2 = 0 the crown of the roof would otherwise touch the
    # crown of the bore in one point of the wall where the slot starts, which leaves a pinched face.
    ts_sec = profile("tendon_slot_section", ("ts_x0_@", "0", "ts_zr + 0.01"), [
        ("-tendon_slot_w / 2", "-dZb_@ - dRe_@"), ("tendon_slot_w / 2", "-dZb_@ - dRe_@"),
        ("tendon_slot_w / 2", "0"), ("-tendon_slot_w / 2", "0", "y")],
        arcs={2: dict(ccw=True)}, rot=ROT_YZ)
    ts_wide = pitched("tendon_slot_wide_pitched", extrude("tendon_slot_wide", ts_sec, "ts_len_@", symmetric=False),
                      "dL1_@", "dRest2_@")
    ts_upper = boolean("MultiCommon", "tendon_slot_upper", [
        ts_wide, box("tendon_slot_above_lips", ("dL1_@ - 50", "-50", "-dZb_@ + tendon_lip"), ("100", "100", "100"))])
    x0, x1 = "ts_x0_@", "ts_x0_@ + ts_len_@"
    ts_mouth_p = profile("tendon_mouth_profile", AT_L, [
        rot_rest(x0, "-dZb_@ - dRe_@"), rot_rest(x1, "-dZb_@ - dRe_@"), rot_rest(x1, "ts_zr"), rot_rest(x0, "ts_zr")])
    ts_all = boolean("MultiFuse", "tendon_slot_full", [ts_upper, extrude("tendon_mouth", ts_mouth_p, "tendon_mouth_w")])
    cuts.append(boolean("MultiCommon", "tendon_slot", [
        ts_all, box("tendon_slot_front", ("dL1_@ + bore_end_x2_@", "-50", "-50"), ("100", "100", "100"))]))

    # elastic channel: open groove over each joint, tunnel under a bridge between them, floor ramps
    top = "el_zfl_@ + dRe_@"
    elastic_p = profile("elastic_profile", O, [
        ("-dRe_@ - 1", "el_zfl_@"), ("el_xa_@ - 3", "el_zfl_@"), ("el_xa_@", "el_zt_@"), ("el_xb_@", "el_zt_@"),
        ("el_xb_@ + 3", "el_zfl_@"), ("dL1_@ + dRe_@ + 1", "el_zfl_@"), ("dL1_@ + dRe_@ + 1", top), ("el_xb_@", top),
        ("el_xb_@", "el_zt_@ + elastic_tunnel_h"), ("el_xa_@", "el_zt_@ + elastic_tunnel_h"), ("el_xa_@", top),
        ("-dRe_@ - 1", top)])
    cuts.append(extrude("elastic_cut", elastic_p, "elastic_w"))

    tools = boolean("MultiFuse", "cuts", cuts)
    CUR["prefix"] = ""
    final = boolean("Cut", part, (blank, tools))
    CUR["prefix"] = part + "_"
    return finish(final)


# ---------------------------------------------------------------------------------------
#  <digit>_dist  (digit_dist_make(i)), joint frame: middle joint pin on the origin
# ---------------------------------------------------------------------------------------
def dist_make(i):
    part = DIGITS[i] + "_dist"
    begin(part, i)
    O = ("0", "0", "0")

    # Body: the OpenSCAD loft is piecewise linear through 2 * NS + 1 stations. Up to the nose
    # (s <= 0.72) its width and height laws are linear, so the stations at -Re and 0 and the first
    # nose station carry it; through the nose the port keeps the OpenSCAD stations (NOSE) and a
    # ruled loft, which reproduces the facets of the OpenSCAD part rather than the smooth law.
    def sec(name, x, k):
        t = "ds@_%d" % k
        return section(name, x, t + "_hy", "%s_top - %s_zc" % (t, t), "dRe_@", t + "_zc")
    lead = [sec("section_back", "-dRe_@", 0), sec("section_base", "0", 0)]
    nose = [sec("section_%d" % k, "ds@_%d_x" % k, k) for k in NOSE]
    if NOSE_SMOOTH:
        l1, l2 = add("Part::Loft", "body_loft_shaft"), add("Part::Loft", "body_loft_nose")
        l1.Sections, l1.Solid, l1.Ruled = lead + nose[:1], True, True
        l2.Sections, l2.Solid, l2.Ruled = nose, True, False
        loft = boolean("MultiFuse", "body_loft", [l1, l2])
    else:
        loft = add("Part::Loft", "body_loft")
        loft.Sections, loft.Solid, loft.Ruled = lead + nose, True, True

    bed = box("bed_box", ("-100", "-100", "-dZb_@ - 50"), ("400", "200", "50"))
    body0 = boolean("Cut", "body_flat", (loft, bed))
    # intersection with ear2d(Re, zb + 0.5, L + Re): the round under the joint axis (as on the proximal part)
    corner = profile("base_round_profile", O, [
        ("-dRe_@", "0"), ("0", "-dRe_@", "x"), ("0", "-dRe_@ - 2"), ("-dRe_@ - 2", "-dRe_@ - 2"), ("-dRe_@ - 2", "0")],
        arcs={0: dict(ccw=True)})
    body1 = boolean("Cut", "body_round", (body0, extrude("base_round_cut", corner, "dWp_@ + 4")))

    # slot_cut(Re, Re + 1, dFlex2, dWt2): round Re + 1, everything behind the axis, and the knuckle of
    # the proximal phalanx (a full round with its root, grown by joint_gap) at the flexion limit - of
    # which only the palmar strip of its root reaches outside the first two.
    wslot = "dWt2_@ + 2 * side_gap"
    strip = profile("slot_root_profile", O, [
        ("0", "0"), rot_back2("-root_len_@", "0"), rot_back2("-root_len_@", "-ear_R_@"), rot_back2("0", "-ear_R_@")])
    slot = boolean("MultiFuse", "slot_cut", [
        cylinder("slot_round", "2 * (dRe_@ + 1)", wslot, ("0", "-(%s) / 2" % wslot, "0"), ROT_Y),
        box("slot_back", ("-3 * dRe_@", "-(%s) / 2" % wslot, "-3 * dRe_@"), ("3 * dRe_@", wslot, "6 * dRe_@")),
        extrude("slot_root", strip, wslot)])
    body2 = boolean("Cut", "body_slot", (body1, slot))

    # pin hole and snap pin seats on both faces
    cuts = [cylinder("pin_hole", "pin_run_d", "dWp_@ + 4", ("0", "-(dWp_@ + 4) / 2", "0"), ROT_Y),
            cylinder("pin_seat_radial", "snap_cb_d", "10", ("0", "dWp_@ / 2 - snap_cb", "0"), ROT_Y),
            cylinder("pin_seat_ulnar", "snap_cb_d", "10", ("0", "-(dWp_@ / 2 - snap_cb) - 10", "0"), ROT_Y)]

    # tendon bore and palmar anchor: a pocket open to the palmar flat, crossed by the tie bar
    cuts.append(cylinder("tendon_bore", "tendon_hole_d", "knot_x_@ - anchor_len / 2 + 0.5", ("0", "0", "-rt"), ROT_X))
    a, r = "(anchor_len - anchor_d) / 2", "anchor_d / 2"
    pocket = profile("anchor_pocket_profile", ("knot_x_@", "0", "-dZb_@ - 1"), [
        (a, "-" + r), (a, r, "x"), ("-" + a, r), ("-" + a, "-" + r, "x")],
        arcs={0: dict(ccw=True, centre=(a, "0")), 2: dict(ccw=True, centre=("-" + a, "0"))}, rot=ROT_XY)
    w, h = "anchor_bar_w / 2", "anchor_bar_h"
    bar = profile("anchor_bar_profile", ("knot_x_@", "0", "-dZb_@ + anchor_under"), [
        ("-%s + 0.3" % w, "0"), ("%s - 0.3" % w, "0"), (w, "0.3"), (w, h + " - 0.6"),
        ("%s - 0.6" % w, h), ("-%s + 0.6" % w, h), ("-" + w, h + " - 0.6"), ("-" + w, "0.3")])
    cuts.append(boolean("Cut", "anchor_cut", (extrude("anchor_pocket", pocket, "1 + anchor_depth", symmetric=False),
                                              extrude("anchor_bar", bar, "anchor_d + 2"))))

    # elastic: open groove over the joint, ramp down into a tunnel under a bridge, dorsal knot pocket
    cuts.append(box("elastic_groove", ("-dRe_@ - 1", "-elastic_w / 2", "el_zfl_@"), ("dRe_@ + 1 + el2_xg_@", "elastic_w", "dRe_@")))
    tunnel = profile("elastic_tunnel_profile", O, [
        ("el2_xg_@ - 3", "el_zfl_@"), ("el2_xg_@", "el2_zt_@"), ("elastic_x_@", "el2_zt_@"),
        ("elastic_x_@", "el2_zt_@ + elastic_tunnel_h"), ("el2_xg_@", "el2_zt_@ + elastic_tunnel_h"),
        ("el2_xg_@ - 3", "el_zfl_@ + elastic_tunnel_h")])
    cuts.append(extrude("elastic_tunnel", tunnel, "elastic_w"))
    cuts.append(cylinder("elastic_pocket", "knot_d + 1", "dRe_@ + 2",
                         ("elastic_x_@", "0", "elastic_zs_@ - elastic_anchor_depth"), App.Rotation()))

    tools = boolean("MultiFuse", "cuts", cuts)
    CUR["prefix"] = ""
    final = boolean("Cut", part, (body2, tools))
    CUR["prefix"] = part + "_"
    return finish(final)


# ---------------------------------------------------------------------------------------
#  <digit>_pad  (digit_pad_make(i)): outline of the palmar flat of the distal phalanx from behind
#  the anchor pocket to the tip, inset by pad_margin with rounded corners; as modelled (flat on Z = 0)
# ---------------------------------------------------------------------------------------
def pad_make(i):
    part = DIGITS[i] + "_pad"
    begin(part, i)
    pts = [("pd@_%d_x" % j, "pd@_%d_hw" % j) for j in range(PAD_N + 1)]
    outline = profile("flat_outline", ("0", "0", "0"), pts + [(x, "-" + y) for x, y in reversed(pts)], rot=ROT_XY)
    inset = add("Part::Offset2D", "inset")
    inset.Source, inset.Mode, inset.Join = outline, "Pipe", "Intersection"
    inset.setExpression("Value", E("-(pad_corner + pad_margin)"))
    rounded = add("Part::Offset2D", "rounded")
    rounded.Source, rounded.Mode, rounded.Join = inset, "Pipe", "Arc"
    rounded.setExpression("Value", E("pad_corner"))
    CUR["prefix"] = ""
    final = add("Part::Extrusion", part)
    CUR["prefix"] = part + "_"
    final.Base, final.DirMode, final.Dir, final.Solid = rounded, "Custom", V(0, 0, 1), True
    final.setExpression("LengthFwd", E("pad_t_tpu"))
    return finish(final)


# ---------------------------------------------------------------------------------------
#  Printed snap pins  (snap_pin(), barbed), print orientation: axis along +X from the underside
#  of the head, lower flat on Z = 0
# ---------------------------------------------------------------------------------------
def pin_make(part, L, d, lip, head, barb, slot_w, t):
    begin(part)
    axis = ("0", "0", "(%s) / 2" % t)
    r, r_lip, tip = "(%s) / 2" % d, "(%s) / 2 + %s" % (d, lip), "%s + %s" % (L, barb)
    # half section in the XY plane through the axis: head, shank, barb tapering to d - 0.6
    half = profile("half_section", axis, [
        ("-" + head, "0"), (tip, "0"), (tip, r + " - 0.3"), (L, r_lip), (L, r), ("0", r), ("0", r_lip), ("-" + head, r_lip)],
        rot=ROT_XY)
    rev = add("Part::Revolution", "round")
    rev.Source = half
    rev.Axis = V(1, 0, 0)
    rev.Base = V(0, 0, val(axis[2]))
    rev.setExpression("Base.z", E(axis[2]))
    rev.Angle = 360
    rev.Solid = True
    # the two flats
    slab = box("flats", ("-(%s) - 1" % head, "-(%s) - 1" % r_lip, "0"),
               ("%s + %s + 2" % (tip, head), "2 * (%s) + 2" % r_lip, t))
    body = boolean("MultiCommon", "body", [rev, slab])
    # tip slot with a round end, sl = min(L / 2, 10) long on the shank
    sl = "min((%s) / 2; 10)" % L
    slot_p = profile("slot_profile", ("%s - %s" % (L, sl), "0", axis[2]), [
        ("0", "(%s) / 2" % slot_w), ("0", "-(%s) / 2" % slot_w, "x"),
        ("%s + %s + 1" % (sl, barb), "-(%s) / 2" % slot_w), ("%s + %s + 1" % (sl, barb), "(%s) / 2" % slot_w)],
        arcs={0: dict(ccw=True)}, rot=ROT_XY)
    slot = extrude("slot", slot_p, "2 * (%s)" % d)
    CUR["prefix"] = ""
    final = boolean("Cut", part, (body, slot))
    CUR["prefix"] = part + "_"
    return finish(final)


def named(kind, part, shapes):
    """The final boolean of a part, named by the part ID."""
    CUR["prefix"] = ""
    final = boolean(kind, part, shapes)
    CUR["prefix"] = part + "_"
    return finish(final)


def slider_make():
    """act_slider_make(): print orientation = deck frame, underside on Z = 0."""
    part = "act_slider"
    begin(part)
    sec = profile("section", ("-slider_len / 2", "0", "0"), [
        ("-slider_w / 2", "0"), ("slider_w / 2", "0"), ("slider_w / 2", "slider_h - slider_cham"),
        ("slider_w / 2 - slider_cham", "slider_h"), ("-(slider_w / 2 - slider_cham)", "slider_h"),
        ("-slider_w / 2", "slider_h - slider_cham")], rot=ROT_YZ)
    body = extrude("body", sec, "slider_len", symmetric=False)
    knot_x = "slider_len / 2 - 1.6 - knot_d / 2"
    tools = [
        cylinder("screw_bore", "screw_clear_d", "1 + slider_len - 1.6 - knot_d / 2", ("-slider_len / 2 - 1", "0", "slider_h / 2"), ROT_X),
        box("nut_pocket", ("-slider_len / 2 + 2.5", "-(nut_af + 0.3) / 2", "0.6"), ("nut_h + 0.3", "nut_af + 0.3", "slider_h")),
        cylinder("knot_pocket", "knot_d", "slider_h", (knot_x, "0", "1.2"), App.Rotation()),
        box("tendon_slot", ("slider_len / 2 - 2.6", "-tendon_hole_d / 2", "slider_h / 2 - tendon_hole_d / 2"), ("4", "tendon_hole_d", "slider_h"))]
    return named("Cut", part, (body, boolean("MultiFuse", "cuts", tools)))


def cover_make():
    """act_cover_make() as part_print() turns it: top face on the bed (Z = 0), detent upwards."""
    part = "act_cover"
    begin(part)
    x0 = "-act_len / 2 + 0.5"
    sec = profile("section", (x0, "0", "0"), [
        ("-lid_hb", "lid_plate_t"), ("lid_hb", "lid_plate_t"), ("lid_hb", "lid_plate_t - 0.3"),
        ("lid_hb - lid_plate_t + 0.3", "0"), ("-lid_hb + lid_plate_t - 0.3", "0"), ("-lid_hb", "lid_plate_t - 0.3")], rot=ROT_YZ)
    plate = extrude("plate", sec, "act_len - lid_front - lid_clear - 0.5", symmetric=False)
    groove = box("nail_groove", (x0 + " + 3", "-7", "-0.4"), ("1.5", "14", "1"))
    grooved = boolean("Cut", "grooved", (plate, groove))
    xc = "(-act_len / 2 + act_wall_end + 0.4)"
    dp = profile("detent_profile", ("0", "0", "0"), [
        (xc + " - 0.3", "lid_plate_t - 0.2"), (xc, "lid_plate_t"), (xc + " + 0.6", "lid_plate_t + lid_catch"),
        (xc + " + 1.9", "lid_plate_t + lid_catch"), (xc + " + 2.5", "lid_plate_t"), (xc + " + 2.8", "lid_plate_t - 0.2")])
    detent = extrude("detent", dp, "4")
    return named("MultiFuse", part, [grooved, detent])


def lid_shape(name, base, fit, top):
    """coupon_lid_shape(fit): plate with a 45 deg lip at its -X end, as one XZ profile extruded in Y.
    `top` is the height of the profile (cover_t for the lid; more for the pocket cutter)."""
    sec = profile(name + "_profile", base, [
        ("-cover_t - %s" % fit, "0"), ("cp_lid_0 + %s" % fit, "0"), ("cp_lid_0 + %s" % fit, top),
        ("-(%s)" % fit, top), ("-(%s)" % fit, "cover_t - eps"), ("-cover_t - %s" % fit, "eps")])
    return extrude(name, sec, "cp_lid_1 + 2 * %s" % fit)


def coupon_lid_make():
    part = "coupon_lid"
    begin(part)
    plate = lid_shape("plate", ("0", "0", "0"), "0", "cover_t")
    hole = cylinder("screw_hole", "screw_clear_d", "cover_t + 2", ("cp_lid_0 - 4", "0", "-1"), App.Rotation())
    return named("Cut", part, (plate, hole))


def coupon_make():
    part = "coupon"
    begin(part)
    block = box("block", ("0", "-cp_w / 2", "0"), ("118", "cp_w", "cp_h"))
    tools = []
    # 1. five pin holes, pin_d + hole_comp + step; k + 1 notches count the step
    for k, step in enumerate((-0.1, 0, 0.1, 0.2, 0.3)):
        tools.append(cylinder("pin_hole_%d" % k, "pin_d + hole_comp + (%g)" % step, "cp_w + 2",
                              ("%g" % (8 + 9 * k), "-(cp_w + 2) / 2", "cp_h / 2"), ROT_Y))
        for m in range(k + 1):
            tools.append(box("notch_%d_%d" % (k, m), ("%g" % (8 + 9 * k - 3 + 1.4 * m), "-cp_w / 2 - 1", "cp_h - 1"), ("0.7", "4", "2")))
    # 2. tendon passage: a level run and a rising run, each a solid of revolution with one round
    #    end; the ball at the bend is 0.005 mm larger so that no two faces are tangent there
    r = "tendon_hole_d / 2"
    run_p = profile("run_profile", ("68", "0", "cp_h / 2"), [("0", "0"), ("-19 - " + r, "0"), ("-19", r, "x"), ("0", r)],
                    arcs={1: dict(ccw=False, centre=("-19", "0"))})
    rise_p = profile("rise_profile", ("0", "0", "0"), [("0", "0"), ("cp_rise_len + " + r, "0"), ("cp_rise_len", r, "x"), ("0", r)],
                     arcs={1: dict(ccw=True, centre=("cp_rise_len", "0"))})
    for name, sk, z in (("run", run_p, "cp_h / 2"), ("rise_x", rise_p, "0")):
        rev = add("Part::Revolution", name)
        rev.Source = sk
        rev.Axis = V(1, 0, 0)
        rev.Base = V(0, 0, val(z))
        if z != "0":
            rev.setExpression("Base.z", E(z))
        rev.Angle = 360
        rev.Solid = True
        if name == "run":
            tools.append(rev)
    rise = add("App::Link", "rise")
    rise.LinkedObject = rev
    rise.setExpression("Placement", E("placement(vector(68; 0; cp_h / 2); rotation(vector(0; 1; 0); -atan(cp_rise_dz / 12)))"))
    bend = add("Part::Sphere", "bend")
    bend.setExpression("Radius", E(r + " + 0.005"))
    place(bend, ("68", "0", "cp_h / 2"), App.Rotation())
    gw = "tendon_hole_d + 0.2"
    tools += [rise, bend, box("groove", ("80", "-(%s) / 2" % gw, "cp_h - groove_depth"), ("6", gw, "groove_depth + 1"))]
    # 3. cover pocket with lip (open upwards), groove beneath it, screw pilot
    tools += [lid_shape("pocket", ("92", "0", "cp_h - cover_t"), "cover_fit", "cover_t + 5 - eps"),
              box("pocket_groove", ("84", "-(%s) / 2" % gw, "cp_h - cover_t - groove_depth"), ("20", gw, "groove_depth + eps")),
              cylinder("pilot", "screw_pilot_d", "8", ("92 + cp_lid_0 - 4", "0", "cp_h - cover_t - 7"), App.Rotation())]
    return named("Cut", part, (block, boolean("MultiFuse", "cuts", tools)))


def ring_polygon(name, tag, x_expr, inside=False):
    """The 64 point ring of station `tag` as a closed Part::Polygon at x. Its node list is ONE
    expression; node i is ring()'s point i (angle 360 i / 64): y = +-hy * pc, z = the station's
    ring-point cell. (A sketch with 128 expression-driven dimensions costs 0.8 s per recompute.)"""
    nodes = []
    for i in range(64):
        m = i % 32
        jc = m if m <= 16 else 32 - m
        j = i if i <= 16 else (32 - i if i <= 48 else i - 64)
        y = "0" if jc == 16 else "%s%s_hy * pc_%d" % ("" if (i < 16 or i > 48) else "-", tag, jc)
        z = "%s_z%d" % (tag, j + 16)
        if inside:        # drawn in by fuse_in at the sides and on top; the underside stays under the bed plane
            y = "(%s) * (1 - fuse_in / %s_hy)" % (y, tag)
            z = "z_cut - bed_dip + (%s - z_cut + bed_dip) * (1 - fuse_in / (2 * %s_h))" % (z, tag)
        nodes.append("vector(%s; %s; %s)" % (x_expr, y, z))
    pg = add("Part::Polygon", name)
    pg.Close = True
    pg.setExpression("Nodes", E("list(%s)" % "; ".join(nodes)))
    return pg


def rot_fwd1(x, z):
    """Rotation by the base joint limit (flexion positive about +Y)."""
    return ("(%s) * cos_flex1_@ + (%s) * sin_flex1_@" % (x, z), "-(%s) * sin_flex1_@ + (%s) * cos_flex1_@" % (x, z))


PL_R = "placement(vector(palm_len; y_split; mcp_axis_z); rotation(vector(0; 1; 0); mcp_rest_flex))"
PL_U = ("placement(vector(palm_len; y_split; mcp_axis_z); rotation(vector(0; 0; 1); -knuckle_sweep_angle)"
        " * rotation(vector(1; 0; 0); palm_arch_angle) * rotation(vector(0; 1; 0); mcp_rest_flex))")
PL_T = ("placement(vector(thumb_pos_x; tTy; thumb_pos_z); rotation(vector(0; 0; 1); thumb_abduction)"
        " * rotation(vector(0; 1; 0); thumb_pitch) * rotation(vector(1; 0; 0); -thumb_opposition))")


def framed(name, obj, pl):
    """obj (modelled in a joint frame) placed in the palm frame."""
    lk = add("App::Link", name)
    lk.LinkedObject = obj
    lk.LinkTransform = True          # the linked object's own Placement counts (a box placed in the joint frame)
    lk.setExpression("Placement", E(pl))
    return lk


def angle_dim(sk, geo, expr, name):
    c = sk.addConstraint(Sketcher.Constraint("Angle", geo, math.radians(val(expr))))
    sk.renameConstraint(c, name)
    sk.setExpression("Constraints." + name, E("(%s) * 1 deg" % expr))


def base_shoulder(i, yo, w):
    """shoulder_cut(dRe, dZb, dFlex1, w, xlen) in the base joint frame of digit i (see prox_make for
    the closed form). The thumb also gets the ear at rest and the sectors swept by its far corners,
    because the palm wall lies inside that sweep."""
    CUR["digit"] = str(i)
    n = "d%d_" % i
    R, Z, X = "ear_R_@", "ear_Z_@", "ear_X1_@"
    at = ("0", yo, "0")
    sweep = profile(n + "shoulder_sweep_profile", at, [
        ("0", "0"), ("-" + R, "0"), ("-" + R, R), rot_fwd1("-" + R, R) + ("",),
        rot_fwd1(X, R), rot_fwd1(X, "-" + Z), rot_fwd1("0", "-" + Z)], arcs={2: dict(ccw=False)})
    angle_dim(sweep, 2, "dFlex1_@", "sweep_angle")
    ridge = profile(n + "shoulder_ridge_profile", at, [
        ("-ear_apex1_@ * sin_mid1_@", "-ear_apex1_@ * cos_mid1_@"), ("-2 * " + R, "-" + Z), rot_fwd1("2 * " + R, "-" + Z)])
    parts = [extrude(n + "shoulder_sweep", sweep, w),
             boolean("Cut", n + "shoulder_round", (
                 cylinder(n + "shoulder_round_full", "2 * " + R, w, ("0", "%s - (%s) / 2" % (yo, w), "0"), ROT_Y),
                 extrude(n + "shoulder_ridge", ridge, "%s + 2" % w)))]
    if i == 4:
        rest = profile(n + "shoulder_rest_profile", at, [
            ("-" + R, R), (X, R), (X, "-" + Z), ("0", "-" + Z), ("-0.3 * " + R, "-0.1 * " + R)])
        parts.append(extrude(n + "shoulder_rest", rest, w))
        for k, zc in ((1, R), (2, "-" + Z)):
            sec = profile(n + "shoulder_sector%d_profile" % k, at, [("0", "0"), (X, zc), rot_fwd1(X, zc) + ("",)],
                          arcs={1: dict(ccw=False)})
            angle_dim(sec, 1, "dFlex1_@", "sweep_angle")
            parts.append(extrude(n + "shoulder_sector%d" % k, sec, w))
    return boolean("MultiFuse", n + "shoulder_cut", parts)


def base_tongue(i, yo):
    """tongue(dRe, dZb, dWt1): the palm's knuckle for digit i, base joint frame."""
    CUR["digit"] = str(i)
    n = "d%d_" % i
    qx = "-(dRe_@ + joint_gap + 3)"
    d = math.hypot(val(qx), 0.3 * val("dRe_@"))
    t_ang = math.atan2(0.3 * val("dRe_@"), val(qx)) - math.acos(val("dRe_@") / d)
    tongue = profile(n + "knuckle_profile", ("0", yo, "0"), [
        (qx, "0.3 * dRe_@"), (qx, "-dRe_@"), ("0", "-dRe_@"),
        (val("dRe_@") * math.cos(t_ang), val("dRe_@") * math.sin(t_ang), "")],
        arcs={2: dict(ccw=True, tangent_next=True)})
    return boolean("MultiCommon", n + "knuckle", [
        extrude(n + "knuckle_tongue", tongue, "dWt1_@"),
        box(n + "knuckle_box", ("-3 * dRe_@", "%s - dW_@" % yo, "-dZb_@"), ("6 * dRe_@", "2 * dW_@", "dZb_@ + dRe_@ + 1"))])


def base_late(i, yo):
    """Elastic groove over the knuckle and the dorsal knot pocket of digit i, base joint frame."""
    CUR["digit"] = str(i)
    n = "d%d_" % i
    x0 = "-(dRe_@ + joint_gap + 8)"
    return [box(n + "elastic_groove", (x0, "%s - elastic_w / 2" % yo, "dRe_@ - elastic_depth"), ("2 * dRe_@ + joint_gap + 9", "elastic_w", "30")),
            cylinder(n + "knot_pocket", "knot_d + 1", "30", (x0, yo, "dRe_@ - elastic_depth - 0.5"), App.Rotation())]


PL_D = "placement(vector(palm_x0; 0; zfA); rotation(vector(0; 1; 0); facet_ang))"


def ball(name, r, at, rot=App.Rotation()):
    b = add("Part::Sphere", name)
    b.setExpression("Radius", E(r))
    place(b, at, rot)
    return b


def aimed(o, pl):
    """Whole placement of a primitive from one expression."""
    o.setExpression("Placement", E(pl))
    return o


def base_tendon(i, yo):
    """Level tendon run in the knuckle block and tendon_slot(dRe, dZb, 0, dFlex1), base joint frame."""
    CUR["digit"] = str(i)
    n = "d%d_" % i
    r = "tendon_hole_d / 2"
    run = "palm_run" if i < 4 else "4"
    out = [cylinder(n + "tendon_level", "tendon_hole_d", "%s - 0.5 - bend_back" % run, ("tb_x0_@ + bend_back", yo, "-rt"), ROT_X),
           ball(n + "tendon_ball_b", r + " + 0.1", ("tb_x0_@", yo, "-rt")),
           cylinder(n + "tendon_bore", "tendon_hole_d", "bore_end_x1_@ - ts_x0_@ + 0.01", ("ts_x0_@", yo, "-rt"), ROT_X)]
    ts_sec = profile(n + "tendon_slot_section", ("ts_x0_@", yo, "ts_zr + 0.01"), [
        ("-tendon_slot_w / 2", "-dZb_@ - dRe_@"), ("tendon_slot_w / 2", "-dZb_@ - dRe_@"),
        ("tendon_slot_w / 2", "0"), ("-tendon_slot_w / 2", "0", "y")], arcs={2: dict(ccw=True)}, rot=ROT_YZ)
    upper = boolean("MultiCommon", n + "tendon_slot_upper", [
        extrude(n + "tendon_slot_wide", ts_sec, "ts_len_@", symmetric=False),
        box(n + "tendon_slot_above_lips", ("-50", "%s - 50" % yo, "-dZb_@ + tendon_lip"), ("100", "100", "100"))])
    x0, x1 = "ts_x0_@", "ts_x0_@ + ts_len_@"
    mouth = profile(n + "tendon_mouth_profile", ("0", yo, "0"), [
        (x0, "-dZb_@ - dRe_@"), (x1, "-dZb_@ - dRe_@"), (x1, "ts_zr"), (x0, "ts_zr")])
    out.append(boolean("MultiCommon", n + "tendon_slot", [
        boolean("MultiFuse", n + "tendon_slot_full", [upper, extrude(n + "tendon_mouth", mouth, "tendon_mouth_w")]),
        box(n + "tendon_slot_front", ("bore_end_x1_@", "%s - 50" % yo, "-50"), ("100", "100", "100"))]))
    return out


# The balls at the tendon bends are 0.1 mm larger in radius than the bores: two bores of one
# radius whose axes meet touch along their intersection, and the boolean features (which run
# with a fuzzy tolerance) failed with 0.005 mm (empty palm) and with 0.02 mm (palm_len = 80).
def facet_tendon(i):
    """Dorsal run, access window and fairlead of digit i, dorsal facet frame (u, v, w)."""
    CUR["digit"] = str(i)
    n = "d%d_" % i
    r = "tendon_hole_d / 2"
    run = add("Part::Cylinder", n + "tendon_run")
    run.setExpression("Radius", E(r))
    run.setExpression("Height", E("run_len_@ - 2 * bend_back"))
    aimed(run, "placement(vector(tu_@; tv_@; -run_ctr); rotation(vector(0; 0; 1); run_yaw_@) * rotation(vector(0; 1; 0); 90))"
               " * placement(vector(0; 0; bend_back); rotation(vector(0; 0; 1); 0))")
    flare = add("Part::Cone", n + "fairlead_flare")
    flare.setExpression("Radius1", E("0.9 * tendon_hole_d"))
    flare.setExpression("Radius2", E(r + " - 0.02"))       # its small end lies inside the fairlead bore, not on it
    flare.Height = math.hypot(3, 0.4)
    aimed(flare, "placement(vector(-1.5; fl_y_@; -run_ctr + 0.4); rotation(vector(0; 1; 0); %.9g))" % (90 + math.degrees(math.atan(0.4 / 3))))
    return boolean("MultiFuse", n + "tendon_dorsal", [
        run, flare,
        ball(n + "tendon_ball_c", r + " + 0.1", ("tu_@", "tv_@", "-run_ctr")),
        # (turned by 90 degrees about Z: a sphere's seam lies on its +X side, where the run arrives; a run
        #  0.03 degrees off the fairlead axis, palm_arch_angle = 6, then gave an invalid fuse)
        ball(n + "tendon_ball_fl", r + " + 0.1", ("u_fl", "fl_y_@", "-run_ctr"), App.Rotation(V(0, 0, 1), 90)),
        cylinder(n + "fairlead", "tendon_hole_d", "u_fl + 3 - bend_back", ("-3", "fl_y_@", "-run_ctr"), ROT_X),
        # (the inner sphere of the OpenSCAD hull has the bore radius and lies in the bore: not modelled;
        #  the outer one is 0.02 mm larger, so the end circle of the cone is inside it)
        ball(n + "flare_ball_out", "0.9 * tendon_hole_d + 0.02", ("-1.5", "fl_y_@", "-run_ctr + 0.4")),
        # (0.02 mm deeper than the run: its floor would lie on the lowest line of the run)
        cylinder(n + "access_window", "access_d", "run_depth + 10.02", ("tu_@", "tv_@", "-run_depth - 0.02"), App.Rotation())])


def rising_run(i):
    CUR["digit"] = str(i)
    c = add("Part::Cylinder", "d%d_tendon_rise" % i)
    c.setExpression("Radius", E("tendon_hole_d / 2"))
    c.setExpression("Height", E("rib_len_@ - 2 * bend_back"))
    return aimed(c, "placement(vector(tBx_@; tBy_@; tBz_@); rotation(vector(0; 0; 1); rib_psi_@) * rotation(vector(0; 1; 0); 90 - rib_beta_@))"
                    " * placement(vector(0; 0; bend_back); rotation(vector(0; 0; 1); 0))")


def rib(i):
    """Material kept around the rising tendon run of digit i up to the dorsal skin (palm_lighten():
    hull of four spheres). A U section (half round of radius rib_d / 2, straight sides) in the plane
    normal to the run, extruded along it; upright cylinders and balls close the two ends."""
    CUR["digit"] = str(i)
    n = "d%d_" % i
    r = "rib_d / 2"
    u = profile(n + "rib_profile", ("0", "0", "0"), [(r, "0"), (r, "80"), ("-" + r, "80"), ("-" + r, "0", "y")], arcs={3: dict(ccw=True)})
    aimed(u, "placement(vector(tBx_@; tBy_@; tBz_@); rotation(vector(0; 0; 1); rib_psi_@) * rotation(vector(0; 1; 0); -rib_beta_@)"
             " * rotation(vector(1; 1; 1); 120))")
    parts = [extrude(n + "rib_body", u, "rib_len_@", symmetric=False)]
    for e, P in (("b", "tB"), ("c", "tC")):
        at = tuple("%s%s_@" % (P, a) for a in "xyz")
        parts += [cylinder(n + "rib_post_" + e, "rib_d - 0.02", "80", at, App.Rotation()), ball(n + "rib_ball_" + e, r + " - 0.01", at)]
    return boolean("MultiFuse", n + "rib", parts)


# ---- palm cover: one outline (pocket_mouth2d) drives the seat and lip in the palm, the cover and the pad
MOUTH = {}


def flat(name, solid, z):
    """Planar section of a solid at palm z (a face): common with a plane."""
    pl = add("Part::Plane", name + "_plane_2d")
    pl.Length = pl.Width = 600
    place(pl, ("-300", "-300", z), App.Rotation())
    return boolean("Common", name + "_2d", (pl, solid))


def offset2d(name, face, value):
    """Part::Offset2D with arcs at the corners; value > 0 grows the face."""
    o = add("Part::Offset2D", name + "_2d")
    o.Source = face
    o.Mode, o.Join, o.Fill = "Skin", 0, False           # join 0: arcs
    o.setExpression("Value", E(value))
    return o


def mouth_in(name, a):
    """mouth_in2d(a): the pocket mouth drawn in by a (in the plane z = z_cut + 1). One offset of the
    eroded outline (the mouth is that outline grown by mouth_r - 0.01), not an offset of the mouth:
    for palm_facet_depth 5 / palm_crown 2 the mouth could not be offset again."""
    return offset2d(name, MOUTH["inner"], "mouth_r - 0.01 - (%s)" % a)


def slab(name, face, z0, z1, at="z_cut + 1"):
    """Prism over a face lying in the plane z = at, from palm z0 to z1."""
    ex = add("Part::Extrusion", name)
    ex.Base = face
    ex.DirMode, ex.Dir, ex.Solid = "Custom", V(0, 0, 1), True
    ex.setExpression("LengthFwd", E("(%s) - (%s)" % (z1, at)))
    ex.setExpression("LengthRev", E("(%s) - (%s)" % (at, z0)))
    return ex


def cover_body(tag, f, below):
    """cover_body(f, below) of pechand.scad in the palm frame (palmar face on z = z_cut)."""
    out = [slab(tag + "_lip_step", mouth_in(tag + "_lip_outline", "%s + cover_lip + 0.05" % f), "z_cut - (%s)" % below, "z_cut + cover_lip_h + 0.06"),
           slab(tag + "_plate", mouth_in(tag + "_outline", f), "z_cut + cover_lip_h + 0.05", "z_cut + cover_seat_z + 0.01")]
    for k in (1, 2, 3, 4):
        out.append(slab("%s_bevel_%d" % (tag, k), mouth_in("%s_bevel_outline_%d" % (tag, k), "%s + cover_seat_w * %d / 4" % (f, k)),
                        "z_cut + cover_seat_z + %d * cover_step" % (k - 1), "z_cut + cover_seat_z + %d * cover_step%s" % (k, " + 0.01" if k < 4 else "")))
    return boolean("MultiFuse", tag, out)


def cover_seat(outer, lighten, cavity, pl_r, pl_u):
    """pocket_mouth2d() and palm_cover_seat(): returns (solids added to the palm, cover clearance cut)."""
    # pechand.scad takes the section of the pocket and the cavity at z_cut + 1. The section of the
    # two faceted lofts has a vertex wherever the plane passes from one facet row to the next;
    # such a vertex 0.06 mm from a station made every offset of the outline fail (palm_facet_depth
    # 5 / palm_crown 2). Here the outline is built from the wall law itself: the side wall at
    # z_cut + 1 of the cavity stations up to cav_end - 8 and of the pocket stations after it, as a
    # 1 mm slab, less the volumes the pocket keeps.
    st = ["pv%d" % k for k in range(4)] + ["pl%d" % k for k in range(1, 5)]
    foot = add("Part::Polygon", "mouth_foot_outline")
    foot.Close = True
    foot.setExpression("Nodes", E("list(%s)" % "; ".join(
        ["vector(-lug_r - 2; %s; z_cut + 0.5)" % wall_y("pv0", "(z_cut + 1)")] +           # the cavity runs back through the lugs
        ["vector(%s_x; %s; z_cut + 0.5)" % (t, wall_y(t, "(z_cut + 1)")) for t in st] +
        ["vector(%s_x; -(%s); z_cut + 0.5)" % (t, wall_y(t, "(z_cut + 1)")) for t in reversed(st)] +
        ["vector(-lug_r - 2; -(%s); z_cut + 0.5)" % wall_y("pv0", "(z_cut + 1)")])))
    vol = add("Part::Extrusion", "mouth_foot")
    vol.Base = foot
    vol.DirMode, vol.Dir, vol.Solid, vol.LengthFwd = "Custom", V(0, 0, 1), True, 1
    for k, keep in enumerate(MOUTH["keeps"]):
        vol = boolean("Cut", "mouth_volume" if k == len(MOUTH["keeps"]) - 1 else "mouth_volume_%d" % k, (vol, keep))
    raw = flat("mouth_raw", vol, "z_cut + 1")
    sharp = boolean("Common", "mouth_sharp_2d", (raw, box("mouth_clip", ("cover_x0 + cover_bar_w", "-300", "z_cut - 10"), ("600", "600", "20"))))
    MOUTH["inner"] = offset2d("mouth_inner", sharp, "-mouth_r")
    MOUTH["mouth"] = offset2d("mouth", MOUTH["inner"], "mouth_r - 0.01")   # offset(r = 2) offset(r = -2); 0.01 less out than in (the exact pair fails for some outlines)
    bar = boolean("MultiCommon", "cover_bar", [
        slab("cover_bar_prism", flat("bed_outline", outer, "z_cut + 0.05"), "z_cut - 1", "z_cut + cover_bar_h + 1", at="z_cut + 0.05"),
        box("cover_bar_box", ("cover_x0", "-300", "z_cut - 0.5"), ("cover_bar_w + 0.5", "600", "cover_bar_h + 0.5"))])
    # seat: the band rooted 0.4 mm in the wall, less the four nested openings (pechand.scad: four
    # nested rings whose tops differ by 0.03 mm so that no two share a face; one top here)
    top = "z_cut + palm_cover_t + 1.075"
    voids = []
    for k in (1, 2, 3, 4):
        z0 = "z_cut + cover_seat_z + %d * cover_step - %s" % (k - 1, "0.5" if k == 1 else "0.01")
        z1 = "z_cut + cover_seat_z + %d * cover_step" % k if k < 4 else top + " + 0.5"
        voids.append(slab("seat_opening_%d" % k, mouth_in("seat_outline_%d" % k, "cover_seat_w * %d / 4" % k), z0, z1))
    seat = boolean("Cut", "cover_seat", (slab("seat_band", offset2d("seat_root", MOUTH["inner"], "mouth_r - 0.01 + 0.4"), "z_cut + cover_seat_z", top),
                                         boolean("MultiFuse", "seat_openings", voids)))
    # lip: where cover_lip_zone2d() allows it (crossbar, 5 mm band along the outer skin, knuckle block)
    # (Part::Offset2D fails on the section of the outer skin, so the 5 mm band is taken from the
    # section law: side wall at z_cut + 0.3 of every outer station, moved in by 5 mm)
    side = ["max(1; %s - 5)" % wall_y("po%d" % k, "(z_cut + 0.3)") for k in range(N_OUTER)]
    core = add("Part::Polygon", "lip_zone_core_outline")
    core.Close = True
    core.setExpression("Nodes", E("list(%s)" % "; ".join(
        ["vector(po%d_x; %s; z_cut - 5)" % (k, side[k]) for k in range(N_OUTER)] +
        ["vector(po%d_x; -(%s); z_cut - 5)" % (k, side[k]) for k in reversed(range(N_OUTER))])))
    core_solid = add("Part::Extrusion", "lip_zone_core")
    core_solid.Base = core
    core_solid.DirMode, core_solid.Dir, core_solid.Solid, core_solid.LengthFwd = "Custom", V(0, 0, 1), True, 10
    zone = boolean("MultiFuse", "lip_zone", [
        box("lip_zone_bar", ("cover_x0", "-300", "z_cut - 5"), ("cover_bar_w + 3", "600", "10")),
        boolean("Cut", "lip_zone_skin", (box("lip_zone_slab", ("-300", "-300", "z_cut - 4"), ("600", "600", "8")),
                                         core_solid)),
        framed("lip_zone_r", box("lip_zone_r_box", ("-lip_kx", "-300", "-300"), ("600", "600", "600")), pl_r),
        framed("lip_zone_u", box("lip_zone_u_box", ("-lip_kx", "-300", "-300"), ("600", "600", "600")), pl_u)])
    ring = boolean("Cut", "lip_ring", (slab("lip_band", offset2d("lip_root", MOUTH["inner"], "mouth_r - 0.01 + 0.45"), "z_cut - 0.5", "z_cut + cover_lip_h"),
                                       slab("lip_opening", mouth_in("lip_outline", "cover_lip"), "z_cut - 1", "z_cut + cover_lip_h + 0.5")))
    lip = boolean("MultiCommon", "cover_lip", [ring, zone])
    return [bar, seat, lip], cover_body("cover_clear", "0.05", "1")


def palm_cover_make():
    """palm_cover_make(): cover_body(cover_fit) less the honeycomb openings. Modelled in the palm
    frame on the palm's mouth outline; the Placement of the final solid brings it to its print
    position (palmar face on Z = 0, cover_x0 at the part origin)."""
    part = "palm_cover"
    begin(part)
    body = cover_body("body", "cover_fit", "0")
    # honeycomb: a fixed grid of 16 columns x 17 openings clipped by the outline (pechand.scad sizes
    # its grid from palm_len and palm_width)
    column = []
    for j in range(-8, 9):
        h = add("Part::Prism", "hex_%d" % (j + 8))
        h.Polygon = 6
        h.setExpression("Circumradius", E("cover_hex / cos(30) / 2"))
        h.setExpression("Height", E("palm_cover_t + 2"))
        place(h, ("0", "%d * hex_pitch" % j, "z_cut - 1"), App.Rotation())
        column.append(h)
    col = add("Part::Compound", "hex_column")
    col.Links = column
    grid = add("Part::Compound", "hex_grid")
    grid.Links = [framed("hex_column_%d" % i, col, "placement(vector(cover_x0 + %d * hex_pitch * 0.866; %s * hex_pitch; 0); rotation(vector(0; 0; 1); 0))"
                         % (i, "0.5" if i % 2 else "0")) for i in range(16)]
    region = slab("hole_region", mouth_in("hole_outline", "cover_fit + cover_seat_w + cover_border"), "z_cut - 2", "z_cut + palm_cover_t + 2")
    MOUTH["holes"] = boolean("MultiCommon", "holes", [region, grid])
    return named("Cut", part, (body, MOUTH["holes"]))


def palm_pad_make():
    """palm_pad_make(): the cover's palmar outline drawn in by pad_margin with rounded corners, less
    the cover's honeycomb openings."""
    part = "palm_pad"
    begin(part)
    mouth_in("cover_outline", "cover_fit + cover_lip + 0.05")      # the cover's palmar outline, for the fit check
    edge = offset2d("outline", mouth_in("outline_inner", "cover_fit + cover_lip + 0.05 + pad_corner + pad_margin"), "pad_corner")
    return named("Cut", part, (slab("blank", edge, "z_cut", "z_cut + pad_t_tpu"), MOUTH["holes"]))


def ruled(name, sections):
    lf = add("Part::Loft", name)
    lf.Sections, lf.Solid, lf.Ruled = sections, True, True
    return lf


def half_spaces(name, dirs, cell, frame):
    """Common of one half-space per direction (a 400 mm box whose top face is the plane u.p = <cell>_<j>,
    in the frame given by the placement expression prefix `frame`)."""
    halves = []
    for j, (ux, uy, uz) in enumerate(dirs):
        hb = add("Part::Box", "%s_half_%d" % (name, j))
        hb.Length = hb.Width = hb.Height = 400
        ax, ang = (-uy, ux, 0.0), math.degrees(math.acos(max(-1.0, min(1.0, uz))))
        if math.hypot(ax[0], ax[1]) < 1e-9:
            ax = (1.0, 0.0, 0.0)
        aimed(hb, "%splacement(vector(%.9f * %s_%d; %.9f * %s_%d; %.9f * %s_%d); rotation(vector(%.9f; %.9f; 0); %.9f))"
                  " * placement(vector(-200; -200; -400); rotation(vector(0; 0; 1); 0))" % (frame, ux, cell, j, uy, cell, j, uz, cell, j, ax[0], ax[1], ang))
        halves.append(hb)
    return boolean("MultiCommon", name, halves)


def palm_make():
    """palm_make(), palm frame (part_print() lowers it by z_cut). Milestones 1 and 2: outer shell, limb
    cavity, wrist lugs, knuckle block with seats, chins and pin holes, thumb stub and seat."""
    part = "palm"
    begin(part)
    rings = [ring_polygon("outer_s%02d" % k, "po%d" % k, "po%d_x" % k) for k in range(N_OUTER)]
    outer = ruled("outer", rings)
    # the wrist-end section carried back through the lugs, then the stations of the cavity
    cavity = ruled("cavity", [ring_polygon("cavity_back", "pv0", "-lug_r - 2")] + [
        ring_polygon("cavity_s%d" % k, "pv%d" % k, "pv%d_x" % k) for k in range(N_CAV)])

    # wrist lugs. pechand.scad: hull of the pivot disc, a bed foot, a patch of the side wall and the
    # bed strip of the shell. Here: a plate with the side outline of that hull (its inner side is
    # shaped by the cavity and the arm pocket, as there). Not modelled: the rounded outer rim
    # (edge_r) and the part of the hull that fills in over the side wall towards the bed.
    lug_p = profile("lug_profile", ("0", "y_lug0 + lug_t", "0"), [
        ("po3_x", "lg_top"), ("palm_x0", "lg_top"),
        ("lug_r * cos(lg_a1)", "lug_r * sin(lg_a1)"), ("lug_r * cos(lg_a2)", "lug_r * sin(lg_a2)", "y"),
        ("lg_fx + 3 * cos(lg_a2)", "lg_fz + 3 * sin(lg_a2)"), ("lg_fx", "lg_fz - 3", "x"), ("po3_x", "lg_fz - 3")],
        arcs={2: dict(ccw=True), 4: dict(ccw=True, centre=("lg_fx", "lg_fz"))})
    lug = extrude("lug_radial", lug_p, "lug_t + arm_t + arm_gap + 8", symmetric=False)
    gs = []
    for nm, x, yo, yi in (("a", "palm_x0", "ga_%d", "min(ga_%d; gw_%d) - 2"), ("b", "pw_x", "gb_%d", "gb_%d - 2")):
        pg = add("Part::Polygon", "lug_gusset_" + nm)
        pg.Close = True
        pg.setExpression("Nodes", E("list(%s)" % "; ".join(
            ["vector(%s; %s; gz_%d%s)" % (x, yo % m, m, " - 1" if m == 0 else "") for m in range(6)] +      # 1 mm under the bed plane
            ["vector(%s; %s; gz_%d%s)" % (x, yi % ((m, m) if yi.count("%") == 2 else m), m, " - 1" if m == 0 else "") for m in range(5, -1, -1)])))
        gs.append(pg)
    gusset = ruled("lug_gusset", gs)
    mirrored = []
    for src in (lug, gusset):
        mr = add("Part::Mirroring", src.Name[len(CUR["prefix"]):] + "_ulnar")
        mr.Source, mr.Normal, mr.Base = src, V(0, 1, 0), V(0, 0, 0)
        mirrored.append(mr)
    # palm_lug_band(): the wrist-end section carried back to the pivot, inside the lug outline
    back = ruled("back_solid", [ring_polygon("back_s0", "po3", "-lug_r - 1", inside=True), ring_polygon("back_s1", "po3", "po3_x + 0.5", inside=True)])
    band_p = profile("lug_band_profile", ("0", "0", "0"), [
        ("po3_x", "lg_top"), ("lb_r * cos(lb_a1)", "lb_r * sin(lb_a1)"), ("lb_r * cos(lb_a2)", "lb_r * sin(lb_a2)", "y"),
        ("-lug_r / 3", "z_cut"), ("po3_x + 1", "z_cut"), ("po3_x + 1", "lg_top")], arcs={1: dict(ccw=True)})
    band = boolean("MultiCommon", "lug_band", [back, extrude("lug_band_prism", band_p, "400")])

    # thumb_stub(). pechand.scad: hull of the joint neck and three spheres along the palm wall. Here: the
    # common of one half-space per direction of TH_DIRS (thumb frame), its face on the support plane ths_<j>.
    stub = half_spaces("stub", TH_DIRS, "ths", PL_T + " * ")
    blank = boolean("MultiFuse", "blank", [outer, lug, gusset, band, stub] + mirrored)

    # knuckle groups (index + middle, ring + little), modelled in the group frames
    grp = {}
    for g, pl, digits, sgn in (("r", PL_R, (0, 1), ""), ("u", PL_U, (2, 3), "-")):
        k = "01"[g == "u"]
        lo = "min(dRe_%d; dRe_%d)" % digits
        yc = "%sgrp_len_%s / 2" % (sgn, k)
        # chin2d() has its top at -1 in both group frames; the two tops then cross at a very small angle
        # where the prisms overlap, and at the default size that left a needle 0.002 mm wide in the
        # pocket (a face the mesher drops). The ulnar top is 0.03 mm lower.
        top = "-1" if g == "r" else "-1.03"
        chin_p = profile("chin_%s_profile" % g, ("0", yc, "0"), [
            ("-(chin_drop + 6)", top), ("0", top), ("0", "-(chin_edge - 6)"), ("-(chin_drop + 6)", "-(chin_edge + chin_drop)")])
        late = [cylinder("pin_hole_" + g, "pin_hold_d", "grp_len_%s + 2" % k, ("0", "%s - (grp_len_%s + 2) / 2" % (yc, k), "0"), ROT_Y)]
        for i in digits:
            late += base_late(i, "dyl_%d" % i) + base_tendon(i, "dyl_%d" % i)
        keep = "-(Re_max + joint_gap + palm_run + lighten_wall)"
        grp[g] = dict(
            keep=framed("keep_" + g, box("keep_%s_box" % g, (keep, "-300", "-300"), ("600", "600", "600")), pl),
            trim=framed("trim_" + g, box("trim_%s_box" % g, ("-(%s + joint_gap + 0.05)" % lo, "-300", "-300"), ("600", "600", "600")), pl),
            chin=framed("chin_" + g, extrude("chin_%s_prism" % g, chin_p, "grp_len_%s - 0.1" % k), pl),
            shoulder=framed("shoulder_" + g, boolean("MultiFuse", "shoulder_%s_cuts" % g, [
                base_shoulder(i, "dyl_%d" % i, "dW_%d + finger_gap + 2 * eps" % i) for i in digits]), pl),
            tongue=framed("knuckles_" + g, boolean("MultiFuse", "knuckles_%s_local" % g, [base_tongue(i, "dyl_%d" % i) for i in digits]), pl),
            late=framed("late_" + g, boolean("MultiFuse", "late_%s_local" % g, late), pl))
    thumb = dict(
        shoulder=framed("shoulder_t", base_shoulder(4, "0", "dW_4 + 1.5"), PL_T),
        tongue=framed("knuckle_t", base_tongue(4, "0"), PL_T),
        late=framed("late_t", boolean("MultiFuse", "late_t_local", base_late(4, "0") + base_tendon(4, "0") + [
            cylinder("pin_hole_t", "pin_hold_d", "dW_4 + 4", ("0", "-(dW_4 + 4) / 2", "0"), ROT_Y)]), PL_T))
    # palm_lighten(): the cavity section carried on to the knuckles, less what stays solid
    # One cut per kept volume: a single cut with the fuse of all of them returned the loft unchanged
    # for mcp_axis_z = -7 (no error state).
    keeps = [grp["r"]["keep"], grp["u"]["keep"], framed("keep_t", cylinder(
        "keep_t_round", "2 * (dRe_4 + 10)", "dW_4 + 12", ("0", "-(dW_4 + 12) / 2", "0"), ROT_Y), PL_T)] + [rib(i) for i in range(5)]
    MOUTH["keeps"] = keeps
    lighten = ruled("lighten_loft", [ring_polygon("lighten_s%d" % k, "pl%d" % k, "pl%d_x" % k) for k in range(5)])
    for k, keep in enumerate(keeps):
        lighten = boolean("Cut", "lighten" if k == len(keeps) - 1 else "lighten_%d" % k, (lighten, keep))
    # Tendon tools: the fingers' dorsal runs with their rising runs, and the thumb's on its own. The
    # thumb's run can lie almost along the index run (palm_len = 80); one fuse of all five was invalid.
    tendons = [
        boolean("MultiFuse", "tendon_cuts", [framed("tendons_dorsal", boolean("MultiFuse", "tendons_dorsal_local", [
            facet_tendon(i) for i in range(4)]), PL_D)] + [rising_run(i) for i in range(4)]),
        boolean("MultiFuse", "tendon_cuts_thumb", [framed("tendon_dorsal_thumb", facet_tendon(4), PL_D), rising_run(4)])]
    CUR["digit"] = ""

    # palm_make(): shell = blank - (cavity, pocket, knuckle trims), then + (chins inside the outer skin).
    # Here the chins are taken out of the cutting tool instead, which is the same solid as long as no
    # chin reaches a lug or the thumb mound outside the skin, and needs no common with the outer loft
    # (that common was invalid for shell_t 4 / pad_t 4.5 / palm_dorsal_t 6).
    s2 = boolean("Cut", "with_chins", (blank, boolean("Cut", "shell_cuts_less_chins", (
        boolean("MultiFuse", "shell_cuts", [cavity, lighten, grp["r"]["trim"], grp["u"]["trim"]]),
        boolean("MultiFuse", "chin_prisms", [grp["r"]["chin"], grp["u"]["chin"]])))))
    s3 = boolean("Cut", "with_seats", (s2, boolean("MultiFuse", "shoulder_cuts", [grp["r"]["shoulder"], grp["u"]["shoulder"], thumb["shoulder"]])))
    seat, cover_clear = cover_seat(outer, lighten, cavity, PL_R, PL_U)
    s4 = boolean("MultiFuse", "with_knuckles", [s3, grp["r"]["tongue"], grp["u"]["tongue"], thumb["tongue"]] + seat)

    # pockets for the gauntlet arms inside the lugs: the envelope of an arm from the straight wrist
    # to wrist_flex_max + 2 degrees (one profile: disc, level top and tilted lower limit)
    aw = "(wrist_flex_max + 2)"
    arm_p = profile("arm_pocket_profile", ("0", "0", "0"), [
        ("-80", "arm_swing_r"), ("0", "arm_swing_r"), ("arm_swing_r * sin(%s)" % aw, "-arm_swing_r * cos(%s)" % aw, "x"),
        ("-80", "-(80 * sin(%s) + arm_swing_r) / cos(%s)" % (aw, aw))], arcs={1: dict(ccw=False)})
    late = [grp["r"]["late"], grp["u"]["late"], thumb["late"],
            cylinder("wrist_hole", "wrist_hole_d", "4 * y_lug0", ("0", "-2 * y_lug0", "0"), ROT_Y),
            extrude("arm_pocket", arm_p, "2 * y_lug0 + 0.04"),
            box("strap_slot", ("palm_x0 + 15", "-300", "z_cut + 5"), ("strap_w", "600", "strap_t")), cover_clear]
    # (one fuse of all these tools silently lost its largest members; two cuts instead)
    s5 = boolean("Cut", "with_holes", (s4, boolean("MultiFuse", "late_cuts", late)))
    s6 = boolean("Cut", "with_tendons", (boolean("Cut", "with_finger_tendons", (s5, tendons[0])), tendons[1]))
    # nothing may reach below the bed plane; a cut of its own (in one fuse with the other tools the
    # box was lost for palm_cover_start = 0)
    return named("Cut", part, (s6, box("bed_box_2", ("-300", "-300", "z_cut - 300"), ("600", "600", "300"))))


# ---------------------------------------------------------------------------------------
#  gauntlet  (gauntlet_make()), palm frame: origin on the wrist axis, +X distal
# ---------------------------------------------------------------------------------------
PL_DECK = "placement(vector(dk_x0; 0; z_deck); rotation(vector(0; 1; 0); deck_ang))"


def g_ring_polygon(name, tag, x_expr, cavity=False):
    """ring() point i of station `tag` (64 points): outer skin, or the cavity section."""
    hy, hz, zmin = ("_cy", "_cz", "z_cut - 1") if cavity else ("_hy", "_hz", "z_cut - bed_dip")
    nodes = []
    for i in range(64):
        m = i % 32
        jc = m if m <= 16 else 32 - m
        P = lambda j: "" if j == 0 else " * %s_p%d" % (tag, j)
        y = "0" if jc == 16 else "%s%s%s%s" % ("" if (i < 16 or i > 48) else "-", tag, hy, P(jc))
        z = "0" if jc == 0 else "%s%s%s%s" % ("" if i < 32 else "-", tag, hz, P(16 - jc))
        nodes.append("vector(%s; %s; max(%s; %s))" % (x_expr, y, zmin, z))
    pg = add("Part::Polygon", name)
    pg.Close = True
    pg.setExpression("Nodes", E("list(%s)" % "; ".join(nodes)))
    return pg


def polygon(name, nodes):
    pg = add("Part::Polygon", name)
    pg.Close = True
    pg.setExpression("Nodes", E("list(%s)" % "; ".join("vector(%s; %s; %s)" % n for n in nodes)))
    return pg


def gauntlet_make():
    """gauntlet_make() for arm_style = "wrist", drive = "body" (part_print() lowers it by z_cut)."""
    part = "gauntlet"
    begin(part)
    n = len(G_ST)
    outer = ruled("outer", [g_ring_polygon("outer_s%02d" % k, "g%d" % k, "-g%d_d" % k) for k in range(n)])
    cavity = ruled("cavity", [g_ring_polygon("cavity_rear", "g0", "-g_d1 - 1", True)] + [
        g_ring_polygon("cavity_s%02d" % k, "g%d" % k, "-g%d_d" % k, True) for k in range(n)] + [
        g_ring_polygon("cavity_front", "g%d" % (n - 1), "-g_d0 + 1", True)])

    # act_block_hull(). pechand.scad: hull of the rolled top (three levels) and two patches of the shell
    # (foot and toe). Here: one ruled loft from a flat base inside the shell to the three levels of the
    # top. Its faces pass through 64 points on the skin along the outline of the foot and the toe and run
    # on under the skin (blk_ext), so they cross the skin instead of ending on it; the 64 points of each
    # ring are joined in order, so the loft lies inside that hull.
    deck = lambda x, y, z: ("dk_x0 + (%s) * dk_c + (%s) * dk_s" % (x, z), y, "z_deck - (%s) * dk_s + (%s) * dk_c" % (x, z))
    sunk = [deck("bt%d_gx" % k, "bt%d_gy" % k, "bt%d_gz" % k) for k in range(64)]
    rings = [polygon("block_base", [(x, y, "blk_z0") for x, y, z in sunk]), polygon("block_foot", sunk)]
    for lvl in (1, 2, 3):
        rings.append(polygon("block_top_%d" % lvl, [deck("bt%d_x%d" % (k, lvl), "bt%d_y%d" % (k, lvl), "act_top - %s" % BLK_DROP[lvl - 1]) for k in range(64)]))
    hull = ruled("block_hull", rings)
    front = framed("block_front", box("block_front_box", ("act_len / 2", "-200", "-40"), ("act_off + 40", "400", "80")), PL_DECK)
    block = boolean("Cut", "block", (hull, front))

    # ramp_rib(): six ribs; the top edges are rounded by five levels of the hull lowered in the deck frame
    # (pechand.scad: the hull of three; the two added levels lie on its chamfers)
    sw = "(tendon_hole_d + 0.4)"
    spans = [("%d * act_pitch + %s / 2" % (j, sw), "%d * act_pitch - %s / 2" % (j + 1, sw), 1, 1) for j in range(-2, 2)]
    spans += [("2 * act_pitch + %s / 2" % sw, "200", 1, 0), ("-200", "-2 * act_pitch - %s / 2" % sw, 0, 1)]
    levels = []
    for lvl, (fi, fz) in enumerate(((0, 1), (0.146446609, 0.646446609), (0.292893219, 0.292893219), (0.646446609, 0.146446609), (1, 0))):
        low = add("App::Link", "ramp_hull_%d" % lvl)
        low.LinkedObject = hull
        dz = "(rib_round * %r + 0.02)" % fz
        low.setExpression("Placement", E("placement(vector(-%s * dk_s; 0; -%s * dk_c); rotation(vector(0; 0; 1); 0))" % (dz, dz)))
        boxes = [box("rib_%d_slab_%d" % (r, lvl), ("act_len / 2 - 0.3 - %r" % (0.02 * lvl), "%s + %r * rib_round" % (y0, r0 * fi), "-40"),
                     ("act_off + 40", "(%s) - (%s) - %r * rib_round" % (y1, y0, (r0 + r1) * fi), "80"))
                 for r, (y0, y1, r0, r1) in enumerate(spans)]
        slabs = framed("rib_slabs_%d_placed" % lvl, boolean("MultiFuse", "rib_slabs_%d" % lvl, boxes), PL_DECK)
        levels.append(boolean("Common", "ribs_%d" % lvl, (low, slabs)))

    # hinge arms: hull of two pill_disc(). Five nested plates with the outline drawn in and the thickness
    # reduced along the edge_r quarter round (steps of 22.5 degrees, as the 16-sided round of pill_disc()).
    arms = []
    for side, sy in (("r", ""), ("u", "-")):
        for lvl, ang in enumerate((0, 22.5, 45, 67.5, 90)):
            R = "(lug_r - edge_r * %r)" % round(1 - math.cos(math.radians(ang)), 9)
            t = "(arm_t - 2 * edge_r * %r)" % round(1 - math.sin(math.radians(ang)), 9)
            pr = profile("arm_%s_profile_%d" % (side, lvl), ("0", "%s(y_arm0 + arm_t / 2)" % sy, "0"), [
                ("0", R), ("0", "-" + R, "x"), ("-(g_d0 + 8)", "-" + R), ("-(g_d0 + 8)", R, "x")],
                arcs={0: dict(ccw=False), 2: dict(ccw=False, centre=("-(g_d0 + 8)", "0"))})
            arms.append(extrude("arm_%s_%d" % (side, lvl), pr, t))
        # root: the arm fades into the shell wall over arm_blend_len. pechand.scad: hull of the rear disc
        # and a patch of the wall. Here: a ruled loft from the arm's section at the rear disc to the wall
        # at the end of the blend, just under the skin.
        yo, yi = "%s(y_arm0 + arm_t)" % sy, "%s(y_arm0 + 0.3)" % sy
        zs = ["max(z_cut - bed_dip; %s)" % z for z in ROOT_Z]
        r1 = polygon("root_%s_arm" % side, [("-(g_d0 + 8)", yo, zs[0]), ("-(g_d0 + 8)", yo, zs[1]),
                                              ("-(g_d0 + 8)", "%s - %sedge_r" % (yo, sy), zs[2]), ("-(g_d0 + 8)", yi, zs[2]),
                                              ("-(g_d0 + 8)", yi, zs[3]), ("-(g_d0 + 8)", "%s - %sedge_r" % (yo, sy), zs[3])])
        x2 = "-(g_d0 + arm_blend_len)"
        r2 = polygon("root_%s_wall" % side, [(x2, "%srt_y0" % sy, zs[0]), (x2, "%srt_y1" % sy, zs[1]), (x2, "%srt_y2" % sy, zs[2]),
                                               (x2, "%s(rt_y2 - 2)" % sy, zs[2]), (x2, "%s(rt_y3 - 2)" % sy, zs[3]), (x2, "%srt_y3" % sy, zs[3])])
        arms.append(ruled("root_" + side, [r1, r2]))
        # and the wall itself: the hull also fills the hollow of the side flare between the distal end of
        # the wall and the end of the blend (a ruled slab between those two sections, 0.1 mm under the skin)
        arms.append(ruled("root_%s_slab" % side, [polygon("root_%s_slab_%s" % (side, t), [
            (x, "%s%s_w%d" % (sy, t, k), "rw_z%d" % k) for k in range(8)] + [(x, "%s(%s_w%d - 2.5)" % (sy, t, k), "rw_z%d" % k) for k in range(7, -1, -1)])
            for t, x in (("ra", "-ra_d"), ("rt", "-rt_d"))]))
    solid = boolean("MultiFuse", "with_block", [outer, block])
    for lvl, ribs in enumerate(levels):        # one level at a time (one fuse of the five nested levels lost members)
        solid = boolean("MultiFuse", "with_ribs" if lvl == 4 else "with_ribs_%d" % lvl, [solid, ribs])
    solid = boolean("MultiFuse", "with_arms", [solid] + arms)

    hollow = boolean("Cut", "hollow", (solid, cavity))
    # swing clearance between the arms (0.02 mm into their inner faces: no cut face lies on them),
    # barb counterbores, pin hole, strap slots
    late = [cylinder("swing_clear", "2 * lug_swing_r", "2 * y_arm0 + 0.04", ("0", "-(y_arm0 + 0.02)", "0"), ROT_Y),
            cylinder("counterbore_r", "wrist_cb_d", "2 * wrist_cb", ("0", "y_arm0 - wrist_cb", "0"), ROT_Y),
            cylinder("counterbore_u", "wrist_cb_d", "2 * wrist_cb", ("0", "-y_arm0 - wrist_cb", "0"), ROT_Y),
            cylinder("wrist_hole", "wrist_hole_d", "4 * y_lug0", ("0", "-2 * y_lug0", "0"), ROT_Y)]
    late += [box("strap_slot_%d" % k, ("-(g_d0 + (g_d1 - g_d0) * %r) - strap_w / 2" % f, "-300", "z_cut + 5"), ("strap_w", "600", "strap_t"))
             for k, f in enumerate((0.2, 0.86))]
    drilled = boolean("Cut", "drilled", (hollow, boolean("MultiFuse", "late_cuts", late)))

    # act_body_cut() and act_lid_cut(), modelled in the deck frame
    L, cw = "(act_len - 2 * act_wall_end)", "(slider_w + 2 * slide_clear)"
    channels, holes = [], []
    for k in range(5):
        yj = "%d * act_pitch" % (k - 2)
        ch = box("channel_%d_box" % k, ("-%s / 2" % L, "%s - %s / 2" % (yj, cw), "act_floor"), (L, cw, "act_h"))
        for m, sg in (("a", ""), ("b", "-")):
            Y = lambda e: "%s + %s(%s)" % (yj, sg, e)
            lip = profile("channel_%d_lip_%s_profile" % (k, m), ("-%s / 2 + act_window" % L, "0", "0"), [
                (Y("%s / 2 - act_lip" % cw), "act_floor + act_chan_h - act_land"),
                (Y("%s / 2 + 1" % cw), "act_floor + act_chan_h - act_land - act_lip - 1"),
                (Y("%s / 2 + 1" % cw), "act_floor + act_chan_h + 3"), (Y("%s / 2 - act_lip" % cw), "act_floor + act_chan_h + 3")], rot=ROT_YZ)
            ch = boolean("Cut", "channel_%d%s" % (k, "" if m == "b" else "_a"), (ch, extrude("channel_%d_lip_%s" % (k, m), lip, L, symmetric=False)))
        channels.append(ch)
        holes.append(cylinder("tendon_hole_%d" % k, "tendon_hole_d", "act_wall_end + 12", ("%s / 2 - 1" % L, yj, "act_axis_z"), ROT_X))
        holes.append(cylinder("adjuster_hole_%d" % k, "screw_clear_d", "act_wall_end + 2", ("-act_len / 2 - 1", yj, "act_axis_z"), ROT_X))
        gp = profile("adjuster_groove_%d_profile" % k, ("-act_len / 2 - adj_access", "0", "0"), [
            ("%s - adj_head_d / 2" % yj, "act_axis_z"), ("%s + adj_head_d / 2" % yj, "act_axis_z", "y"),
            ("%s + adj_head_d / 2" % yj, "act_axis_z + act_h + adj_head_d"), ("%s - adj_head_d / 2" % yj, "act_axis_z + act_h + adj_head_d")],
            arcs={0: dict(ccw=True, centre=(yj, "act_axis_z"))}, rot=ROT_YZ)
        holes.append(extrude("adjuster_groove_%d" % k, gp, "adj_access", symmetric=False))
    lp = profile("lid_pocket_profile", ("-act_len / 2 - adj_access", "0", "0"), [
        ("-lid_wb / 2", "act_h"), ("lid_wb / 2", "act_h"), ("lid_wb / 2 - lid_t", "act_h + lid_t"), ("lid_wb / 2 - lid_t", "act_h + lid_t + 10"),
        ("-lid_wb / 2 + lid_t", "act_h + lid_t + 10"), ("-lid_wb / 2 + lid_t", "act_h + lid_t")], rot=ROT_YZ)
    lid = extrude("lid_pocket", lp, "adj_access + act_len - lid_front", symmetric=False)
    s1 = boolean("Cut", "with_channels", (drilled, framed("channels_placed", boolean("MultiFuse", "channels", channels), PL_DECK)))
    s2 = boolean("Cut", "with_lid_pocket", (s1, framed("lid_pocket_placed", lid, PL_DECK)))
    s3 = boolean("Cut", "with_adjusters", (s2, framed("adjusters_placed", boolean("MultiFuse", "adjusters", holes), PL_DECK)))
    return named("Cut", part, (s3, box("bed_box", ("-300", "-300", "z_cut - 300"), ("600", "600", "300"))))


SNAP = ("pin_d", "snap_lip", "snap_head_h", "snap_barb_len", "snap_slot_w", "pin_t")
BUILDERS = {}
for i in range(5):
    BUILDERS[DIGITS[i] + "_prox"] = lambda i=i: prox_make(i)
    BUILDERS[DIGITS[i] + "_dist"] = lambda i=i: dist_make(i)
    BUILDERS[DIGITS[i] + "_pad"] = lambda i=i: pad_make(i)
    BUILDERS[DIGITS[i] + "_pin"] = lambda i=i: pin_make(DIGITS[i] + "_pin", "pin_len_%d" % i, *SNAP)
BUILDERS["thumb_base_pin"] = lambda: pin_make("thumb_base_pin", "pin_len_thumb_base", *SNAP)
BUILDERS["knuckle_pin_r"] = lambda: pin_make("knuckle_pin_r", "pin_len_knuckle_r", *SNAP)
BUILDERS["knuckle_pin_u"] = lambda: pin_make("knuckle_pin_u", "pin_len_knuckle_u", *SNAP)
BUILDERS["wrist_pin"] = lambda: pin_make("wrist_pin", "wrist_pin_len", "wrist_pin_d", "wrist_pin_lip", "wrist_head_h",
                                         "wrist_barb_len", "wrist_slot_w", "wrist_pin_t")
BUILDERS.update(palm=palm_make, palm_cover=palm_cover_make, palm_pad=palm_pad_make)
BUILDERS.update(act_slider=slider_make, act_cover=cover_make, coupon=coupon_make, coupon_lid=coupon_lid_make)
BUILDERS.update(gauntlet=gauntlet_make)
# Print layout: rows of parts, bed face on Z = 0, fixed pitch (the parts keep their own frame;
# only the Placement of the final object moves them). Row order = order of the kinds below.
ROWS = [(lambda n: n.endswith("_prox"), 0, 85), (lambda n: n.endswith("_dist"), 45, 85),          # test, y, x pitch
        (lambda n: n.endswith("_pad"), 90, 85), (lambda n: n.endswith("_pin") and n != "wrist_pin", 120, 60),
        (lambda n: n.startswith("knuckle_pin") or n == "wrist_pin", 140, 60)]
PRISM_AT = {"act_slider": 15, "act_cover": 55, "coupon_lid": 95, "coupon": 130}       # x of the part origin, row y = 190
ONLY = [n for n in os.environ.get("PECHAND_ONLY", "").split(",") if n]                  # experiments: a subset of parts
if "palm_pad" in ONLY:
    ONLY.append("palm_cover")          # the pad uses the cover's openings,
if "palm_cover" in ONLY:
    ONLY.append("palm")                # and both use the palm's mouth outline
PARTS = [BUILDERS[n]() for n in BUILDERS if not ONLY or n in ONLY]
for test, y, pitch in ROWS:
    for col, p in enumerate([p for p in PARTS if test(p.Name)]):
        p.Placement = App.Placement(V(15 + col * pitch, y, 0), App.Rotation())
        if p.Name.endswith("_prox") or p.Name.endswith("_dist"):          # joint frame -> palmar flat on the bed
            p.setExpression("Placement.Base.z", "Params.dZb_%d" % DIGITS.index(p.Name.split("_")[0]))
for p in PARTS:                # the prismatic parts: one row (the wrist variant prints five sliders; one object here)
    if p.Name in PRISM_AT:
        p.Placement = App.Placement(V(PRISM_AT[p.Name], 190, 0), App.Rotation())

if doc.getObject("palm"):          # palm frame -> bed plane on Z = 0
    doc.palm.Placement = App.Placement(V(15, 270, 0), App.Rotation())
    doc.palm.setExpression("Placement.Base.z", "-Params.z_cut")
if doc.getObject("gauntlet"):      # palm frame -> bed plane on Z = 0
    doc.gauntlet.Placement = App.Placement(V(160, 420, 0), App.Rotation())
    doc.gauntlet.setExpression("Placement.Base.z", "-Params.z_cut")
for n, x in (("palm_cover", 135), ("palm_pad", 215)):      # palm frame -> palmar face on Z = 0, cover_x0 at the part origin
    if doc.getObject(n):
        doc.getObject(n).Placement = App.Placement(V(x, 270, 0), App.Rotation())
        doc.getObject(n).setExpression("Placement.Base.x", "%d - Params.cover_x0" % x)
        doc.getObject(n).setExpression("Placement.Base.z", "-Params.z_cut")

print("BUILD %d objects created, recomputing" % len(doc.Objects), flush=True)
doc.recompute()
print("BUILD recomputed, checking", flush=True)
SOLIDS = ("Part::Cut", "Part::Common", "Part::MultiFuse", "Part::MultiCommon", "Part::Extrusion", "Part::Loft", "Part::Revolution",
          "Part::Box", "Part::Cylinder", "Part::Sphere", "Part::Mirroring", "Part::Cone")
bad = [o.Name for o in doc.Objects if not o.isValid()
       or (o.TypeId.startswith("Part::") and (o.Shape.isNull() or not o.Shape.isValid()))
       or (o.TypeId in SOLIDS and not o.Name.endswith("_2d") and not o.Shape.Solids)
       or (o.Name.endswith("_2d") and len(o.Shape.Faces) != 1)]
for o in doc.Objects:           # a fuse that lost one of its members (seen with many tools in one fuse)
    if o.TypeId == "Part::MultiFuse" and o.Name not in bad and o.Shape.Volume < 0.999 * max(Part.getShape(c).Volume for c in o.Shapes):
        bad.append(o.Name)
for o in doc.Objects:
    if o.TypeId == "Sketcher::SketchObject" and o.solve() != 0:
        print("SKETCH %-28s solve() = %d" % (o.Name, o.solve()))
        bad.append(o.Name)
for o in doc.Objects:           # solve() marks a sketch touched; saved like that, every sketch (and all that hangs
    if o.TypeId == "Sketcher::SketchObject" and o.Name not in bad:      # on it) recomputes when the document is opened
        o.purgeTouched()
for n in bad[:12]:
    o = doc.getObject(n)
    print("BAD %-28s %s %s" % (n, o.TypeId, "no shape" if not hasattr(o, "Shape") or o.Shape.isNull() else
                               "%s, %d solid(s), valid %s" % (o.Shape.ShapeType, len(o.Shape.Solids), o.Shape.isValid())))
path = os.path.join(OUT, "pechand-parametric.FCStd")
print("BUILD checked, saving", flush=True)
doc.saveAs(path)
for p in PARTS:
    s = p.Shape
    if s.isNull():
        print("PART %-15s has no shape" % p.Name)
        continue
    bb = s.optimalBoundingBox(False, False)
    print("PART %-15s %d solid(s), valid %s, volume %9.2f mm3, x %.3f..%.3f  y %.3f..%.3f  z %.3f..%.3f" % (
        p.Name, len(s.Solids), s.isValid(), s.Volume, bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax))
print("RESULT %s (%d parts, %d objects, %d bytes, %d Bezier span(s) per quadrant), %d object(s) in error %s" % (
    path, len(PARTS), len(doc.Objects), os.path.getsize(path), SPANS, len(bad), bad))

# NOTES - differences from openscad/pechand.scad
# Proximal phalanges (digit_prox_make):
# - Sections are cubic Bezier quadrants, not the exact superellipse (matched on the axes and on
#   the diagonal); OpenSCAD uses a 64-gon on the exact curve.
# - Three loft stations (-Re, 0, L) instead of NS + 1 equally spaced ones.
# - The zmin flat of ring() and the lower limit of ear2d() lie below the bed cut and are omitted;
#   the intersection with ear2d() is modelled as the one corner it removes.
# - The swept joint cuts are closed-form profiles of the continuous sweep instead of the union of
#   5 degree steps; of the swept palm knuckle only the part outside the Re + 1 round and the rear
#   box is modelled; the 0.02 mm grow-and-shrink of the OpenSCAD offsets is not needed.
# - The half-tube roof of the tendon slot sits 0.01 mm higher (see tendon_slot_section).
# - The dorsal limit of the knuckle root is 0.01 mm higher (see knuckle_box).
# - Round bores are true cylinders (OpenSCAD: 16 and 24 sided for the tendon passages).
# Distal phalanges (digit_dist_make):
# - Sections as above; the loft keeps the OpenSCAD stations 24..32 of 32 through the nose (ruled,
#   so the facets of the OpenSCAD nose are reproduced, not the smooth law) and uses the stations at
#   -Re and 0 for the linear part before it. A digit whose nose starts before station 24
#   (hinge radius below about 0.12 of the distal length) would lose a little there.
# - The swept slot for the proximal knuckle, the round under the axis, bores: as above.
# - The elastic groove, its ramp and tunnel are a box and one profile (no 0.01 mm overlaps).
# - The anchor pocket has true half-round ends.
# Pads (digit_pad_make):
# - Same 25-point outline; the two OpenSCAD offsets are Part::Offset2D features (inset with
#   intersection joins, then outwards with arcs: true arcs instead of polygonal ones).
# Pins (snap_pin):
# - True solids of revolution (OpenSCAD: 56-sided); the slot end is a true half round (16-sided);
#   the 0.01 mm overlaps between head, shank and barb are not needed.
# - Barbed pins only (pin_style = "snap").
# Tensioner slider and lid, calibration coupon (act_slider_make, act_cover_make, coupon_make,
# coupon_lid_make; drive = "body", arm_style = "wrist"):
# - One act_slider object; the wrist variant prints five of them.
# - act_cover is modelled directly in the orientation part_print() gives it (top face on the bed).
# - Round holes are true cylinders (OpenSCAD: 56-sided). The coupon's tendon passage is two solids
#   of revolution with true round ends (OpenSCAD: hulls of 12-sided spheres); the ball at its bend
#   is 0.005 mm larger than the passage so that no faces are tangent.
# - The coupon's cover pocket and the clearance above it are one profile (no 0.01 mm overlap).
# - act_pitch, pin_run_clear and pin_press_allow do not enter these four parts (act_pitch and
#   pin_press_allow are therefore not cells of Params yet).
# Palm (palm_make; arm_style = "wrist", drive = "body"):
# - Outer skin and limb cavity: the same 64-point rings as palm_ring_o() / palm_ring_c() at the same
#   stations; every ring point is a cell of Params and each ring is one Part::Polygon, lofted ruled.
# - Wrist lugs: one profile extrusion per side with a lofted gusset to the wall instead of the hull
#   of pill_disc() with the wall patch; the edge_r rounding of the lug rim is not modelled. (The
#   half-space construction of the thumb stub was tried for the lugs too; its common was in error.)
# - Thumb stub: the hull of thumb_stub() is an intersection of half-spaces (Part::Box, one
#   Part::MultiCommon), so it lies OUTSIDE the hull, never inside it. Each plane's offset is a cell: the
#   support of the hull in that direction (closed form for the spheres and the superelliptical neck)
#   plus a stagger of 0.02..0.05 mm, so that no three planes pass through one point on an edge of the
#   neck. The directions are fixed numbers, chosen once at build time (greedy_dirs()) so that at the
#   default parameters no corner of the polytope lies more than TH_TARGET (0.15 mm) outside the hull;
#   for other parameters the planes move with the cells but the directions stay, and the corners can
#   lie further out.
# - The outer skin's flat ends bed_dip (0.05 mm) under the bed plane and one cut at the very end
#   makes the bed face (pechand.scad: the flat lies in the bed plane and is cut there twice).
# - The back solid of the lug band is fuse_in inside the outer skin it copies.
# - The chins are taken out of the cutting tool (cavity, pocket, knuckle trims) instead of being
#   intersected with the outer skin and added; the ulnar chin's top is 0.03 mm lower than the radial.
# - Knuckle seats, chins, tongues and the thumb seat use the closed-form joint profiles of the
#   proximal phalanges, placed in the joint frames by Placement expressions on App::Link.
# - Lightening pocket: the ribs around the rising tendon runs are a U section extruded along the
#   run with posts at both ends instead of the hull of four spheres. The pocket loft is fuse_in
#   narrower and lower than palm_ring_c(.., 1), which it shares with the cavity where they overlap.
#   The kept volumes are cut from it one after the other.
# - Tendon passages are true cylinders, cones and spheres (OpenSCAD: hulls of 12-sided spheres); the
#   balls at the bends are 0.1 mm larger in radius than the bores and the bores stop bend_back
#   (0.3 mm) before a bend. The access windows are 0.02 mm deeper than the runs. Fairlead flare: a
#   cone and its outer sphere (0.02 mm larger); the inner sphere of the hull lies in the bore.
#   The fingers' passages and the thumb's are cut in two steps.
# - Pocket mouth: built from the wall law at z_cut + 1 (straight between the stations) less the kept
#   volumes, not from the section of the faceted lofts; drawn in by mouth_r (2 mm) with one
#   Part::Offset2D. The mouth and every outline of the seat, the lip, the cover and the pad are one
#   Part::Offset2D each of that drawn-in face (the mouth: mouth_r - 0.01 out, so 0.01 mm inside the
#   OpenSCAD mouth). All offsets join with arcs: pechand.scad uses offset(delta), which keeps
#   concave corners sharp where an arc rounds them by the offset distance.
# - Cover seat: one band with four nested openings; its top is one level (palm_cover_t + 1.075)
#   where pechand.scad staggers the four rings by 0.03 mm, and its root is 0.4 mm for all steps.
# - Crossbar: the strip cut by the prism over the outer skin's outline at the bed, not drawn in by
#   0.2 mm as in pechand.scad.
# - Lip zone along the side walls: 5 mm inside the side wall of the section law at z_cut + 0.3,
#   measured across the palm, not the true 5 mm offset of the outline (Part::Offset2D fails on it).
# - palm_cover_start = 0 (cover from the end of the limb cavity) is supported: cover_x0 is a
#   conditional cell.
# - The elbow variant's lock-pin bosses and holes are not modelled.
# Palm cover and pad (palm_cover_make, palm_pad_make):
# - Modelled in the palm frame on the palm's mouth outline; the Placement of the final solid moves
#   them to the print position. The pad uses the cover's openings.
# - Honeycomb: a fixed grid of 16 columns of 17 openings from cover_x0 (pechand.scad sizes its grid
#   from palm_len and palm_width). It covers a hole field up to 102 mm long from cover_x0 and
#   +-61 mm wide; a larger pocket mouth would keep a solid margin beyond that.
# Gauntlet (gauntlet_make; arm_style = "wrist", drive = "body"):
# - forearm_sections is the twelve cells fs<row>_<d|w|h|e> (three rows; the port has no other count).
# - Shell and cavity: the same 64-point rings as g_ring() at the stations of g_loft(), one
#   Part::Polygon each (node list = one expression), lofted ruled. The outer rings end bed_dip under
#   the bed plane; one cut at the end makes the bed face.
# - Tensioner block: pechand.scad takes the hull of the rolled top and two patches of the shell.
#   Here one ruled loft through five 64-point rings (flat base inside the shell, a ring under the skin
#   on the lines from the top through 64 points of the foot and toe outline, three levels of the top).
#   The points are joined in order, so the
#   loft lies inside the hull; where a level of the top does not stand out of the line from the foot
#   to the next level (front and rear slopes) its point is moved onto that line. blk_yc, blk_gr and
#   blk_gf set which foot points the top's edges and corners are joined to (tuned at the default size).
#   A foot point stays within blk_k = 0.95 of the shell's half width: for act_width above about 56 the
#   sides of the block meet the flank of the shell higher than the tangent hull of pechand.scad.
# - Ramp ribs: the common of that loft, lowered in the deck frame, with slabs, at five levels (the
#   three of pechand.scad and two on the chamfers between them); their union is a stair of at most
#   0.2 mm under the hull of the levels.
# - Hinge arms: five nested plates along the edge_r quarter round instead of the hull of two
#   pill_disc() (steps of at most 0.24 mm on the rims; the flat faces are exact).
# - Arm roots: two ruled lofts per side (arm section to the wall at the end of the blend; the wall
#   between its distal end and the end of the blend) instead of the hull of the rear disc and the
#   wall patch.
# - The swing clearance between the arms is 0.02 mm longer on each side than 2 yd_arm0, so it cuts
#   0.02 mm into the inner faces of the arms inside lug_swing_r instead of ending on them.
# - Slider channels, lid pocket, adjuster grooves and holes are modelled in the deck frame and placed
#   by one Placement expression; holes are true cylinders (OpenSCAD: 12-sided tendon holes).
# - Not modelled: the humeral, shoulder and servo branches of gauntlet_make().
# All: right hand, auto_fit = false, no assert() equivalents.
