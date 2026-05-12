include <../parameters.scad>

module wrist_connector() {
    difference() {
        rotate([90, 0, 0])
        cylinder(h = wrist_connector_length, d = wrist_outer_diameter, center = true);

        rotate([90, 0, 0])
        cylinder(h = wrist_connector_length + 2, d = wrist_inner_diameter, center = true);
    }
}
