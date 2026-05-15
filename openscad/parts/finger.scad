// PEC HAND — parts/finger.scad
// Parametric two-phalanx finger (proximal + distal).
//
// Shape inspired by Phoenix Hand (Jason Bryant / Team UnLimbited, CC BY-NC-SA 4.0).
// See docs/third-party.md for attribution.
//
// Key geometry insight from Phoenix STL analysis:
//   - Body walls are ~37 % of finger width each (body_arm_w), NOT just the prong-ear width.
//   - Prong ears at MCP and PIP joints narrow to joint_ear_w (needed for the pin hardware).
//   - Channel inner width ≈ 26 % of total width — much narrower than a simple 2×arm_w gap.
//   - Body is a rounded rectangular prism (BODY_R corner radius) minus palmar U-channel.
//   - U-channel depth ≈ 38 % of body height (CHAN_RATIO), leaving 62 % solid dorsal cap.
//
// Coordinate convention:
//   +X = distal   +Y = dorsal   +Z = pin axis (lateral / ulnar)
// Palmar face at Y = 0.   X = 0 = proximal face of each phalanx in local coords.

include <../parameters.scad>
use <../modules/rounded-box.scad>

// ── Constants ──────────────────────────────────────────────────────────────────

PIP_FD = joint_ear_w * 2;   // PIP fork depth along X
MCP_FD = mcp_ear_w  * 2;   // MCP fork depth along X

THICKNESS_RATIO = 0.72;     // t = width × ratio  (Phoenix proportion)
function _t(w) = w * THICKNESS_RATIO;

function _baw(w) = w * 0.37;  // body wall width in Z (≈37% of finger width)

CHAN_RATIO      = 0.38;    // U-channel depth (fraction of t) — ~38 % leaves 62 % solid cap
MCP_PRONG_RATIO = 0.70;   // MCP fork: dorsal 70 % of t
PIP_PRONG_RATIO = 0.84;   // PIP fork / tongue height: palmar 84 % of t

BODY_R = 4.5;              // body corner rounding radius (mm)


// ── _prong_ear ─────────────────────────────────────────────────────────────────
// One side of a prong ear, hulled from a body-region anchor to prong spheres.
// The anchor cube is placed fully inside the body to avoid coplanar face artifacts.
//
// anchor_x0 : X start of anchor (inside body)
// anchor_len : X length of anchor (into body)
// prong_x0  : X start of prong cluster (outside body)
// prong_len : X length of prong cluster
// h         : height of prong in Y
// y0        : Y base of prong (0 for PIP, mcp_y0 for MCP)
// z_cw      : Z centre of this prong ear
// arm_w     : prong ear width in Z

module _prong_ear(anchor_x0, anchor_len, prong_x0, prong_len,
                  h, y0, z_cw, arm_w) {
    r_w = arm_w / 2 - 0.05;
    e   = 0.05;   // epsilon: keeps anchor faces off body-cube faces → no CGAL coplanar artefacts
    hull() {
        translate([anchor_x0 + e, y0 + e, z_cw - arm_w / 2 + e])
            cube([anchor_len - 2*e, h - 2*e, arm_w - 2*e]);
        for (x = [prong_x0 + r_w, prong_x0 + prong_len - r_w])
            for (y = [y0 + r_w, y0 + h - r_w])
                translate([x, y, z_cw]) sphere(r = r_w);
    }
}


// ── phalanx_proximal ──────────────────────────────────────────────────────────

module phalanx_proximal(length, width) {
    t      = _t(width);
    arm_w  = joint_ear_w;
    baw    = _baw(width);
    ch     = t * CHAN_RATIO;

    mcp_h  = t * MCP_PRONG_RATIO;
    mcp_y0 = t - mcp_h;
    pip_h  = t * PIP_PRONG_RATIO;

    r_w = arm_w / 2 - 0.05;

    mcp_pin_y = mcp_y0 + mcp_h * 0.50;
    pip_pin_y = pip_h  * 0.55;

    // Anchor depth into body for prong hull (avoids coplanar face at body end)
    anch = baw;

    difference() {
        union() {
            // Body: rounded slab minus palmar U-channel
            difference() {
                hull()
                    for (bx = [BODY_R, length - BODY_R])
                        for (by = [BODY_R, t - BODY_R])
                            for (bz = [BODY_R, width - BODY_R])
                                translate([bx, by, bz]) sphere(r = BODY_R, $fn = 16);
                translate([-0.01, -0.01, baw])
                    cube([length + 0.02, ch + 0.01, width - 2 * baw]);
            }

            // MCP prong ears (both Z sides)
            for (z_cw = [arm_w / 2, width - arm_w / 2])
                _prong_ear(0, anch, -MCP_FD, MCP_FD,
                           mcp_h, mcp_y0, z_cw, arm_w);

            // PIP prong ears (both Z sides)
            for (z_cw = [arm_w / 2, width - arm_w / 2])
                _prong_ear(length - anch, anch, length, PIP_FD,
                           pip_h, 0, z_cw, arm_w);
        }

        translate([-MCP_FD / 2, mcp_pin_y, -1])
            cylinder(d = mcp_hole_d, h = width + 2);

        translate([length + PIP_FD / 2, pip_pin_y, -1])
            cylinder(d = joint_hole_d, h = width + 2);

        translate([-MCP_FD - 1, tendon_channel_d / 2, width / 2])
            rotate([0, 90, 0])
            cylinder(d = tendon_channel_d, h = length + MCP_FD + PIP_FD + 2);

        translate([-1, t - elastic_channel_d / 2, width / 2])
            rotate([0, 90, 0])
            cylinder(d = elastic_channel_d, h = length + 2);
    }
}


// ── phalanx_distal ────────────────────────────────────────────────────────────

module phalanx_distal(length, width) {
    t      = _t(width);
    arm_w  = joint_ear_w;
    baw    = _baw(width);
    ch     = t * CHAN_RATIO;

    pip_h     = t * PIP_PRONG_RATIO;
    pip_pin_y = pip_h * 0.55;

    // Tongue sized by prong ear (must slide between proximal prong ears)
    shoulder  = arm_w + fit_clearance;
    tongue_z  = width - 2 * shoulder;
    r_tongue  = min(PIP_FD * 0.48, pip_h * 0.48, tongue_z * 0.48);

    body_x0  = PIP_FD;
    body_end = PIP_FD + length;

    anch = baw;

    // Fingertip dome
    tip_ext = baw * 1.2;
    tip_r   = min(t * 0.38, width * 0.24);

    difference() {
        union() {
            // PIP tongue
            translate([PIP_FD / 2, pip_h / 2, shoulder + tongue_z / 2])
                rounded_box([PIP_FD, pip_h, tongue_z], r_tongue);

            // Body: rounded slab minus palmar U-channel (channel stops before body_end)
            difference() {
                translate([body_x0, 0, 0])
                    hull()
                        for (bx = [BODY_R, length - BODY_R])
                            for (by = [BODY_R, t - BODY_R])
                                for (bz = [BODY_R, width - BODY_R])
                                    translate([bx, by, bz]) sphere(r = BODY_R, $fn = 16);
                translate([body_x0 - 0.01, -0.01, baw])
                    cube([length - 0.02, ch + 0.01, width - 2 * baw]);
            }

            // Fingertip dome: four body-end sphere columns tapering to dome sphere
            hull() {
                r_b = baw / 2 - 0.05;
                for (y = [r_b, t - r_b])
                    for (z = [r_b, width - r_b])
                        translate([body_end - r_b, y, z]) sphere(r = r_b);
                translate([body_end + tip_ext, t * 0.45, width / 2])
                    sphere(r = tip_r);
            }
        }

        // PIP pin hole through tongue
        translate([PIP_FD / 2, pip_pin_y, shoulder - 1])
            cylinder(d = joint_hole_d, h = tongue_z + 2);

        translate([-1, tendon_channel_d / 2, width / 2])
            rotate([0, 90, 0])
            cylinder(d = tendon_channel_d, h = body_end + baw * 2 + 2);

        translate([body_x0 - 1, t - elastic_channel_d / 2, width / 2])
            rotate([0, 90, 0])
            cylinder(d = elastic_channel_d, h = length + 2);
    }
}


// ── finger_make ───────────────────────────────────────────────────────────────

module finger_make(total_length, width, side = "right") {
    two_ph = pp_ratio + dp_ratio;
    pp_len = total_length * pp_ratio / two_ph;
    dp_len = total_length * dp_ratio / two_ph;

    phalanx_proximal(pp_len, width);
    translate([pp_len, 0, 0])
        phalanx_distal(dp_len, width);
}


// ── Preview ───────────────────────────────────────────────────────────────────
PREVIEW = false;
if (PREVIEW) {
    finger_make(index_length, finger_widths[0]);
}
