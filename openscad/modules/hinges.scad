// PEC HAND — modules/hinges.scad
// Three-ear knuckle hinge geometry for finger and thumb joints.
// All dimensions in millimetres.
//
// Coordinate convention (matches finger_make):
//   +X = distal   +Y = dorsal   +Z = radial/ulnar (pin axis)
//
// Hinge structure:  [fork ear] [gap] [leaf ear] [gap] [fork ear]
//   Fork (two outer ears) belongs to one phalanx.
//   Leaf (one inner ear) belongs to the adjacent phalanx.
//   Total Z span: 2 * ear_w + 2 * gap + leaf_w  (leaf_w == ear_w).
//
// Travel stop and ear-edge fillets are applied by the calling phalanx
// module (finger_make), not here.


// Three-ear barrel at the joint centre (pin along Z).
//
// barrel_r: outer radius of the ear cylinders in the XY plane.
//   Pass body_h / 2 + protrusion (e.g. pp_t/2 + 2.0) so the knuckle
//   protrudes visibly beyond the phalanx body face.
//   Defaults to hole_d / 2 + 2.0 when not specified (hidden inside body).
module hinge_joint(pin_d, hole_d, ear_w, gap, flex_angle, fillet_r, barrel_r = -1) {
    _br    = (barrel_r > 0) ? barrel_r : hole_d / 2 + 2.0;
    leaf_w = ear_w;
    fork_w = ear_w;
    total_z = 2 * fork_w + 2 * gap + leaf_w;

    difference() {
        union() {
            // Inner leaf ear (centred at Z = 0)
            cylinder(h = leaf_w, r = _br, center = true);
            // Outer fork ears (at ±Z)
            for (s = [-1, 1])
                translate([0, 0, s * (leaf_w / 2 + gap + fork_w / 2)])
                    cylinder(h = fork_w, r = _br, center = true);
        }
        // Pin bore along Z
        cylinder(h = total_z + 1, r = hole_d / 2, center = true);
    }
}


// Pin bore subtraction — use inside difference() on the phalanx body.
// Length is generous to cut through any body geometry at the joint face.
module hinge_holes(pin_d, hole_d, ear_w) {
    cylinder(h = 4 * ear_w + 10, r = hole_d / 2, center = true);
}


// ── Preview ────────────────────────────────────────────────────────────────
PREVIEW = false;
if (PREVIEW) {
    hinge_joint(3.0, 3.3, 4.5, 0.25, 90, 1.5, 8.0);
    color("red", 0.5)
        hinge_holes(3.0, 3.3, 4.5);
}
