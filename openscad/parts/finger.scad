include <../parameters.scad>

use <../modules/finger-connectors.scad>

// Copied finger geometry from anthropometric_cyborgbeast.scad.
// PEC wrappers below only place and scale the copied modules for the current assembly API.

fn = $fn;
pin_r = (hinge_pin_diameter + print_clearance) / 2;
tendon_r = tendon_channel_diameter / 2;
elastic_r = elastic_channel_diameter * 0.55;

module fingermidsolid(len=0, rad=5) {
    difference() {
        union() {
            hull() {
                translate([0, (13+rad*2+len/3*2)/-2, 7.5])
                    rotate([0,-90,0])
                    intersection() {
                        cylinder(r=5, h=4.6, center=true, $fn=fn);
                        translate([0, 0, -50]) cube(100, center=false);
                    }
                translate([0, 0, 1])
                    cube([4.4, (11.5+len/3)*2, 2], center=true);
            }
            hull() {
                for (i=[-1,1])
                    translate([0, (-11.5-len/3)*i, 5])
                    rotate([0,90,0])
                    cylinder(r=4.9, h=4.4, center=true, $fn=fn);
                translate([0, 0, 1])
                    cube([4.4, (11.5+len/3)*2, 2], center=true);
            }
            hull()
                translate([0, 0, 5.5])
                intersection() {
                    scale([1, 2, 1]) rotate([90,0,0])
                        cylinder(r2=5.75, r1=6.75,
                                 h=11.5+rad+len/3, center=true, $fn=fn*2);
                    cube([11, (11.5+len/3)*2, 11], center=true);
                }
        }
        for (j=[0:1]) mirror([0,j,0])
            for (i=[0:1]) mirror([i,0,0])
            hull() {
                translate([2.2, -(11.5+len/3), 5]) {
                    rotate([-150, 0, 0])
                        translate([0, 0, -10])
                        rotate([0,90,0])
                        cylinder(r=5.4, h=10, center=false, $fn=fn);
                    translate([0, 0, -10])
                        rotate([0,90,0])
                        cylinder(r=5.4, h=10, center=false, $fn=fn);
                    rotate([0,90,0])
                        cylinder(r=5.4, h=10, center=false, $fn=fn);
                }
            }
    }
}

module fingermid(s=1, len=0, rad=5) {
    difference() {
        scale([s, s, s]) fingermidsolid(len=len, rad=rad);
        for (i=[-1,1])
            translate([0, (-11.5-len/3)*s*i, 5*s])
            rotate([0,90,0])
            cylinder(r=pin_r, h=20, center=true, $fn=fn/2);
        for (i=[-1,1])
            translate([0, 0, 5*s + 3.25*s*i])
            rotate([90,0,0])
            cylinder(r=tendon_r, h=40+len, $fn=fn/2, center=true);
        for (i=[0,1]) mirror([0,i,0])
            hull() for (j=[0,1])
                translate([0, (-6-len/3)*s, (1.75-3.25*j)*s])
                rotate([90,0,0])
                cylinder(r=tendon_r, h=20+len, $fn=fn/2, center=false);
    }
}

module fingertipsolid(len=0, grip=1, rad=5) {
    difference() {
        union() {
            translate([0, len/3, 0]) rotate([30,0,0])
                translate([0, 10.4, -0.5]) {
                    hull() {
                        translate([0, 0.5, 0])
                            sphere(r=rad-0.25, $fn=fn);
                        if (len > 0) {
                            translate([0, 8.5+len/3, 0])
                                sphere(r=rad-0.25, $fn=fn);
                            translate([0, 8.5+len/3, 0])
                                intersection() {
                                    cylinder(r=4.75, h=10, center=true, $fn=fn);
                                    rotate([90,0,0])
                                        cylinder(r=rad-0.25, h=10, center=true, $fn=fn);
                                    translate([0, 0, -50])
                                        cube(100, center=true);
                                }
                        } else {
                            translate([0, 8.5, 0])
                                sphere(r=rad-0.25, $fn=fn);
                            translate([0, 8.5, 0])
                                intersection() {
                                    cylinder(r=rad-0.25, h=10, center=true, $fn=fn);
                                    rotate([90,0,0])
                                        cylinder(r=rad-0.25, h=10, center=true, $fn=fn);
                                    translate([0, 0, -50])
                                        cube(100, center=true);
                                }
                        }
                    }
                }
            union() {
                translate([0, 0, 0.95])
                    hull()
                    for (i=[-1,1])
                        translate([(rad-0.5)*i, -8, 0])
                        rotate([90,0,0])
                        cylinder(r=1, h=8+len/3, $fn=fn/2, center=false);
                hull() {
                    translate([0, 0, 0.95])
                        for (i=[-1,1])
                            translate([(rad-0.5)*i, -8, 0])
                            rotate([90,0,0])
                            cylinder(r=1, h=(8+len/3)/2, $fn=fn/2, center=false);
                    translate([0, -11-len/3, 5])
                        rotate([0,90,0])
                        cylinder(r=4.75, h=10, center=true, $fn=fn);
                    translate([0, len/3, 0]) rotate([30,0,0])
                        translate([0, rad*2+0.3, -0.5])
                        translate([0, 0.5, 0])
                        sphere(r=rad-0.25, $fn=fn);
                }
            }
        }
        hull()
            for (j=[0,5]) for (i=[5,10])
                translate([0, -11-len/3-j, i])
                rotate([0,90,0])
                cylinder(r=5.1, h=4.6, center=true, $fn=fn);
    }
}

module fingertip(s=1, len=0, grip=1) {
    difference() {
        scale([s, s, s]) fingertipsolid(len=len, grip=grip);
        translate([0, (-11-len/3)*s, 5*s])
            rotate([0,90,0])
            cylinder(r=pin_r, h=20, center=true, $fn=fn/2);
        translate([0, 0, 3*s])
            rotate([90,0,0])
            cylinder(r=elastic_r, h=(40+len*4)*s, center=true, $fn=fn/2);
        translate([0, 8.5*s, 3*s])
            rotate([-90,0,0])
            cylinder(r=elastic_r*1.4, h=(40+len*4)*s, center=false, $fn=fn/2);
        hull()
            for (i=[-1,3])
                translate([0, -1.5*s, i*s])
                rotate([90,0,0])
                cylinder(r=elastic_r, h=(40+len*4)*s, center=false, $fn=fn/2);
        hull()
            for (i=[0:1])
                translate([0, 5*s, 8*s+10*s*i])
                rotate([90,0,0])
                cylinder(r=tendon_r, h=(40+len*4)*s, center=false, $fn=fn/2);
        translate([0, (17+len/3)*s, 8*s]) {
            rotate([90,0,0])
                cylinder(r=tendon_r, h=(40+len*4)*s, center=false, $fn=fn/2);
            rotate([30,0,0]) {
                rotate([-90,0,0])
                    cylinder(r=tendon_r*1.5, h=(40+len*4)*s,
                             center=false, $fn=fn/2);
                rotate([-90,0,0])
                    sphere(r=tendon_r*1.5, $fn=fn/2);
            }
        }
    }
}

function cyborg_source_len(target_length, scale) = max(0, (target_length / scale - 23) * 1.5);

module pin_hole_edge_reliefs(length, width, scale_factor, relief_scale = 1) {
    relief = finger_connector_blend_radius * relief_scale;
    source_len = cyborg_source_len(length, scale_factor);
    hole_y = (11.5 + source_len / 3) * scale_factor;
    hole_z = 0;
    side_x = width / 2;

    for (y_side = [-1, 1]) {
        for (x_side = [-1, 1]) {
            hull() {
                translate([x_side * (side_x + 0.04), y_side * hole_y, hole_z])
                rotate([0, 90, 0])
                cylinder(h = 0.08, r = pin_r + relief, center = true, $fn = max(24, fn / 2));

                translate([x_side * (side_x - relief * 1.25), y_side * hole_y, hole_z])
                rotate([0, 90, 0])
                cylinder(h = 0.08, r = pin_r, center = true, $fn = max(24, fn / 2));
            }
        }
    }
}

module finger_segment(
    length,
    width,
    thickness,
    taper = 1,
    hinge_start = "none",
    hinge_end = "none",
    pin_relief_scale = 1
) {
    scale_factor = width / 10;
    source_len = cyborg_source_len(length, scale_factor);

    difference() {
        translate([0, 0, -5 * scale_factor])
        fingermid(s = scale_factor, len = source_len);

        pin_hole_edge_reliefs(length, width, scale_factor, pin_relief_scale);
    }
}

module finger_tip(length, width, thickness) {
    scale_factor = width / 10;
    source_len = cyborg_source_len(length, scale_factor);
    hinge_y = (-11 - source_len / 3) * scale_factor;

    translate([0, -length / 2 - hinge_y, -5 * scale_factor])
    fingertip(s = scale_factor, len = source_len, grip = 1);
}

module finger_connectors(length = finger_length, width = finger_width, thickness = finger_thickness) {
    proximal_length = length * finger_proximal_ratio;
    middle_length = length * finger_middle_ratio;
    tip_length = length * finger_tip_ratio;
    base_y = -length / 2;
    proximal_center = base_y + proximal_length / 2;
    middle_center = base_y + proximal_length + finger_segment_gap + middle_length / 2;
    tip_center = base_y + proximal_length + middle_length + finger_segment_gap * 2 + tip_length / 2;

    translate([0, proximal_center, -finger_curvature * 0.05])
    rotate([2, 0, 0])
    translate([0, proximal_length / 2, 0])
    finger_connector_pin(width = finger_hinge_width);

    translate([0, middle_center, -finger_curvature * 0.42])
    rotate([-3, 0, 0])
    translate([0, middle_length / 2, 0])
    finger_connector_pin(width = finger_hinge_width * 0.94);
}

module finger(
    length = finger_length,
    width = finger_width,
    thickness = finger_thickness,
    show_connectors = true,
    show_proximal = true,
    show_middle = true,
    show_distal = true
) {
    proximal_length = length * finger_proximal_ratio;
    middle_length = length * finger_middle_ratio;
    tip_length = length * finger_tip_ratio;
    base_y = -length / 2;
    proximal_center = base_y + proximal_length / 2;
    middle_center = base_y + proximal_length + finger_segment_gap + middle_length / 2;
    tip_center = base_y + proximal_length + middle_length + finger_segment_gap * 2 + tip_length / 2;

    union() {
        if (show_proximal) {
            translate([0, proximal_center, -finger_curvature * 0.05])
            rotate([2, 0, 0])
            finger_segment(
                proximal_length,
                width,
                thickness,
                0.96,
                "fork",
                "leaf"
            );
        }

        if (show_middle) {
            translate([0, middle_center, -finger_curvature * 0.42])
            rotate([-3, 0, 0])
            finger_segment(
                middle_length,
                width,
                thickness,
                0.9,
                "fork",
                "leaf",
                finger_middle_pin_relief_scale
            );
        }

        if (show_distal) {
            translate([0, tip_center, -finger_curvature])
            rotate([-7, 0, 0])
            finger_tip(tip_length, width * 0.84, thickness * 0.88);
        }

        if (show_connectors) {
            finger_connectors(length, width, thickness);
        }
    }
}
