include <../parameters.scad>

use <../modules/rounded-box.scad>
use <../modules/fasteners.scad>

module palm() {
    difference() {
        rounded_box([palm_width, palm_length, palm_thickness], 8);

        for (x = [-palm_width / 4, palm_width / 4]) {
            translate([x, -palm_length / 4, 0])
            fastener_hole(palm_thickness + 2);
        }
    }
}
