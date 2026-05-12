include <../parameters.scad>

use <../modules/rounded-box.scad>

module socket() {
    difference() {
        rounded_box([socket_width, socket_length, socket_height], 10);

        translate([0, 0, socket_wall_thickness])
        rounded_box([
            socket_width - socket_wall_thickness * 2,
            socket_length - socket_wall_thickness * 2,
            socket_height
        ], 8);
    }
}
