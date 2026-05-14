// PEC HAND — utils.scad
// Shared geometry helpers used across part modules.
// All dimensions in millimetres.


// Removes material for a concave 90° fillet of radius r, height h.
// Place inside difference() at the corner to relieve. Requires children
// to define the corner region (see fillet pattern in SKILL.md).
module fillet(r, h) {
    // TODO: implement
}


// A rounded slot of width w, height h, depth d, centred at the origin,
// oriented along the X axis. Used for strap slots, cord guides, and pin holes.
module slot(w, h, d) {
    // TODO: implement
}
