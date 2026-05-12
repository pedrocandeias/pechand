include <parameters.scad>

use <parts/palm.scad>
use <parts/finger.scad>
use <parts/thumb.scad>
use <parts/wrist-connector.scad>
use <parts/socket.scad>

pec_hand_version = "0.1.0";

/* [Preview Toggles] */

show_socket = true;
show_wrist_connector = true;
show_palm = true;
show_fingers = true;
show_thumb = true;
show_connector_pins = true;

/* [Finger Part Toggles] */

show_finger_proximal_phalanx = true;
show_finger_middle_phalanx = true;
show_finger_distal_phalanx = true;

/* [Thumb Part Toggles] */

show_thumb_base_phalanx = true;
show_thumb_distal_phalanx = true;

// Top-level PEC HAND preview assembly.

if (show_socket) {
    socket();
}

if (show_wrist_connector) {
translate([0, socket_length / 2 + wrist_connector_length / 2, 0])
wrist_connector();
}

if (show_palm) {
translate([0, socket_length / 2 + wrist_connector_length + palm_length / 2, 0])
palm();
}

finger_profiles = [
    [-1.5, 0.82, 0.86],
    [-0.5, 0.98, 0.96],
    [0.5, 1.08, 1.0],
    [1.5, 0.96, 0.98]
];

if (show_fingers) {
    for (profile = finger_profiles) {
        translate([
            profile[0] * (finger_width + finger_spacing),
            socket_length / 2 + wrist_connector_length + palm_length + finger_length / 2,
            4
        ])
        finger(
            length = finger_length * profile[1],
            width = finger_width * profile[2],
            thickness = finger_thickness * profile[2],
            show_connectors = show_connector_pins,
            show_proximal = show_finger_proximal_phalanx,
            show_middle = show_finger_middle_phalanx,
            show_distal = show_finger_distal_phalanx
        );
    }
}

if (show_thumb) {
translate([
    -palm_width / 2 - thumb_width / 2,
    socket_length / 2 + wrist_connector_length + palm_length * 0.55,
    0
])
rotate([0, 0, thumb_angle])
thumb(
    show_connectors = show_connector_pins,
    show_base = show_thumb_base_phalanx,
    show_distal = show_thumb_distal_phalanx
);
}
