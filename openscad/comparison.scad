// Temporary comparison: PEC HAND finger vs Danger Creations tip cover.
// Not part of the PEC HAND design — delete after evaluation.

include <parameters.scad>
use <parts/finger.scad>
use <dangercreations_finger_v3_5_5.scad>

// ── PEC HAND index finger ──────────────────────────────────────────────────
color("steelblue")
    finger_make(index_length, finger_widths[0]);

// ── Danger Creations tip cover (ref, CC BY-NC-SA 4.0) ─────────────────────
// Rotated so the DC finger axis (+Z) aligns with the PEC convention (+X).
// Offset in Y for side-by-side view; Z=7 centres the cross-section vertically.
color("coral")
translate([0, finger_widths[0] + 20, 7])
rotate([0, 90, 0])
    make_tipcover();
