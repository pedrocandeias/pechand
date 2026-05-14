// PEC HAND — modules/fasteners.scad
// Screw holes, nut traps, and clearance bores.
// All dimensions in millimetres.


// Clearance bore for a fastener of diameter d, cutting to depth deep.
// Centred at origin, axis along Z.
module fastener_hole(d, deep) {
    // TODO: implement
}


// Countersink hole: through-bore + conical recess for a flathead screw.
// head_d = screw head diameter, head_angle = included half-angle (typically 45°).
module countersink(d, deep, head_d, head_angle) {
    // TODO: implement
}


// Hex nut trap: hexagonal recess for a nut of wrench size across_flats, depth deep.
module nut_trap(across_flats, deep) {
    // TODO: implement
}
