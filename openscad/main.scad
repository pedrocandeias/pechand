// PEC HAND — main.scad
// Single-part render entry point. Set PART to select what to render.

include <parameters.scad>

use <parts/palm.scad>
use <parts/finger.scad>
use <parts/thumb.scad>
use <parts/wrist-connector.scad>
use <parts/socket.scad>

pec_hand_version = "0.1.0";

/* [Part] */

// Part to render: "finger" | "thumb" | "palm" | "socket" | "wrist" | "all"
PART = "finger"; // [finger, thumb, palm, socket, wrist, all]


// ── Render ─────────────────────────────────────────────────────────────────

if (PART == "finger")
    finger_make(index_length, finger_widths[0]);

if (PART == "thumb")
    thumb_make(thumb_length, finger_widths[4]);

if (PART == "palm")
    palm_make();

if (PART == "socket")
    socket_make();

if (PART == "wrist")
    wrist_make();

if (PART == "all") {
    // Full assembly — additional parts render automatically once implemented.
    finger_make(index_length, finger_widths[0]);
    thumb_make(thumb_length, finger_widths[4]);
    palm_make();
    socket_make();
    wrist_make();
}
