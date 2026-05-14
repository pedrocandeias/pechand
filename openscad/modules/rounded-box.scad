// PEC HAND — modules/rounded-box.scad
// All-edges-rounded box via Minkowski sum with a sphere.
// All dimensions in millimetres.


// Box of size [x, y, z] with every edge and corner rounded to radius r.
// r must be less than half the smallest dimension.
// Centred at origin.
module rounded_box(size, r) {
    minkowski() {
        cube([size[0] - 2 * r, size[1] - 2 * r, size[2] - 2 * r], center = true);
        sphere(r = r);
    }
}


// ── Preview ────────────────────────────────────────────────────────────────
PREVIEW = false;
if (PREVIEW) {
    rounded_box([40, 20, 15], 2);
}
