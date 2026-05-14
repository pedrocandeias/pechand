// PEC HAND — hand.scad
// Assembly entry point. Includes all parameters and uses all part modules.
// Edit the Tier 1 block in parameters.scad to refit for a new user.

include <parameters.scad>
use <utils.scad>
use <parts/finger.scad>


// ── Assembly preview ───────────────────────────────────────────────────────
// Only finger_make() is implemented. Additional parts are added here as they
// are implemented in their respective files.

finger_make(index_length, finger_widths[0]);
