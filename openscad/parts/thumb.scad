include <../parameters.scad>

use <finger.scad>
use <../modules/finger-connectors.scad>

module thumb(
    length = thumb_length,
    width = thumb_width,
    thickness = finger_thickness,
    show_connectors = true,
    show_base = true,
    show_distal = true
) {
    base_length = length * thumb_base_ratio;
    tip_length = length * thumb_tip_ratio;
    base_center = -length / 2 + base_length / 2;
    tip_center = -length / 2 + base_length + thumb_segment_gap + tip_length / 2;

    union() {
        if (show_base) {
            translate([0, base_center, -finger_curvature * 0.18])
            rotate([3, 0, 0])
            finger_segment(
                base_length,
                width,
                thickness,
                0.92,
                "fork",
                "leaf"
            );
        }

        if (show_distal) {
            translate([0, tip_center, -finger_curvature * 0.8])
            rotate([-8, 0, 0])
            finger_tip(tip_length, width * 0.78, thickness * 0.88);
        }

        if (show_connectors) {
            translate([0, base_center, -finger_curvature * 0.18])
            rotate([3, 0, 0])
            translate([0, base_length / 2, 0])
            finger_connector_pin(width = finger_hinge_width * 0.96);
        }
    }
}
