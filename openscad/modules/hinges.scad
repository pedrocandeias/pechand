include <../parameters.scad>

module hinge_bar(width, diameter) {
    difference() {
        rotate([0, 90, 0])
        cylinder(h = width, d = diameter, center = true);

        rotate([0, 90, 0])
        cylinder(h = width + 2, d = hinge_pin_diameter + print_clearance, center = true);
    }
}

module hinge_knuckle(width, diameter) {
    difference() {
        hinge_bar(width, diameter);

        translate([0, 0, -diameter / 2])
        cube([width + 2, diameter + 2, diameter], center = true);
    }
}

module tendon_channel(length, diameter = tendon_channel_diameter) {
    rotate([90, 0, 0])
    cylinder(h = length, d = diameter + print_clearance, center = true);
}
