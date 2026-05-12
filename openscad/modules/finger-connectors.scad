include <../parameters.scad>

module rounded_tab(width, length, thickness, radius) {
    hull() {
        for (x = [-1, 1], y = [-1, 1]) {
            translate([
                x * (width / 2 - radius),
                y * (length / 2 - radius),
                0
            ])
            cylinder(h = thickness, r = radius, center = true);
        }
    }
}

module pull_paddle(width, length, thickness, radius) {
    difference() {
        rounded_tab(width, length, thickness, radius);

        for (x = [-1, 1]) {
            translate([x * width * 0.97, 0, 0])
            cylinder(
                h = thickness + 0.2,
                d = finger_connector_tab_grip_depth * 2,
                center = true
            );
        }
    }
}

module round_connector_pin(width = finger_hinge_width) {
    shaft_diameter = hinge_pin_diameter - finger_connector_pin_clearance;
    head_offset = width / 2 + finger_connector_head_thickness / 2;

    rotate([0, 90, 0])
    union() {
        cylinder(h = width + finger_connector_head_thickness * 2, d = shaft_diameter, center = true);

        for (x = [-1, 1]) {
            translate([0, 0, x * head_offset])
            cylinder(
                h = finger_connector_head_thickness,
                d = finger_connector_head_diameter,
                center = true
            );
        }
    }
}

module phoenix_connector_pin(width = finger_hinge_width) {
    shaft_diameter = hinge_pin_diameter - finger_connector_pin_clearance;
    shaft_length = width + finger_connector_tab_thickness;
    tab_x = shaft_length / 2 - finger_connector_tab_thickness / 2;
    stop_x = -shaft_length / 2 + finger_connector_stop_thickness / 2;
    rib_spacing = shaft_length / (finger_connector_rib_count + 2);

    rotate([0, 90, 0])
    union() {
        translate([0, 0, (finger_connector_tip_taper_length - finger_connector_tab_thickness) / 2])
        cylinder(
            h = shaft_length - finger_connector_tab_thickness - finger_connector_tip_taper_length,
            d = shaft_diameter,
            center = true
        );

        translate([0, 0, -shaft_length / 2 + finger_connector_tip_taper_length / 2])
        cylinder(
            h = finger_connector_tip_taper_length,
            d1 = shaft_diameter * 0.72,
            d2 = shaft_diameter,
            center = true
        );

        hull() {
            translate([0, 0, tab_x - finger_connector_tab_thickness * 0.45])
            cylinder(h = finger_connector_tab_thickness * 0.25, d = shaft_diameter, center = true);

            translate([0, 0, tab_x])
            pull_paddle(
                finger_connector_tab_width,
                finger_connector_tab_length,
                finger_connector_tab_thickness,
                finger_connector_tab_rounding
            );
        }

        hull() {
            translate([0, 0, stop_x - finger_connector_stop_thickness * 0.18])
            cylinder(
                h = finger_connector_stop_thickness * 0.65,
                d = finger_connector_stop_diameter,
                center = true
            );

            translate([0, 0, stop_x + finger_connector_stop_thickness * 0.28])
            cylinder(
                h = finger_connector_stop_thickness * 0.22,
                d = finger_connector_stop_diameter * 0.82,
                center = true
            );
        }

        for (i = [1:finger_connector_rib_count]) {
            translate([0, 0, -shaft_length / 2 + rib_spacing * (i + 0.55)])
            cylinder(
                h = finger_connector_rib_width,
                d = shaft_diameter + finger_connector_rib_height * 2,
                center = true
            );
        }
    }
}

module finger_connector_pin(width = finger_hinge_width, style = finger_connector_style) {
    if (style == "phoenix") {
        phoenix_connector_pin(width);
    } else {
        round_connector_pin(width);
    }
}

module finger_connector_pair(spacing, width = finger_hinge_width) {
    for (y = [-spacing / 2, spacing / 2]) {
        translate([0, y, 0])
        finger_connector_pin(width);
    }
}
