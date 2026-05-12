include <../parameters.scad>

module fastener_hole(depth) {
    cylinder(h = depth, d = fastener_diameter + print_clearance, center = true);
}
