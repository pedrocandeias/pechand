// pechand-version: 0.61.0 (2026-12-06)
// Scene export for rendering (tools/render/export_scene.sh appends this file to a temporary
// copy of openscad/pechand.scad; the model itself never includes it).
// It emits one part in the frame it moves with, or the frame matrices for a pose sweep.
// Pins are the printed pins of the model and tendons are polylines through the same points as the
// model's visual aids; elastics are not exported.
scene_part = "none";
scene_steps = 40;
module scene_part_make(id) {
    if (id == "palm") palm_make();
    if (id == "palm_cover") translate([0, 0, z_pb]) palm_cover_make();
    if (id == "palm_plate") translate([0, 0, z_pb]) palm_plate_make();
    if (id == "forearm" && elbow) forearm_make();
    if (id == "gauntlet") gauntlet_make();
    if (id == "shoulder_cap" && shoulder) multmatrix(M_cap()) shoulder_cap_make();
    if (id == "tendon_carriage" && carriage) tendon_carriage_make();
    if (id == "forearm_cover" && shoulder) forearm_cover_make();
    if (id == "upper_cover" && shoulder) upper_cover_make();                 // upper-arm frame
    if (id == "aid_sleeve" && shoulder) sleeve_aid();                         // palm frame, at the exported elbow angle
    if (id == "servo_tray" && servo_on) servo_tray_make();
    if (id == "servo_cover" && servo_on) servo_cover_make();
    if (id == "button_cap" && servo_on) button_cap_make();
    for (k = [0:servo_count - 1]) if (id == str("servo_drum", k) && servo_on)
        multmatrix(M_pod) scene_row(k) translate([tr_xs, tr_hb + 1, tr_zax]) rotate([-90, 0, 0]) servo_drum_make();
    for (k = [0:servo_count - 1]) if (id == str("servo_drum", k) && shoulder) translate([sf_dx(k), sf_sy(k), sf_zd0]) servo_drum_make();
    scene_fasteners(id);
    scene_inputs(id);
    // purchased components as blocks of the assumed sizes (illustration only)
    for (w = ["servo", "shaft", "pcb", "board", "metal", "pads", "charger", "connectors", "battery", "tape", "leadp", "leadn"]) if (id == str("aid_", w) && servo_on) servo_parts_aid(4, w);
    // shoulder variant: the servos in the forearm housing (palm frame); the board, the cell, the button and the main
    // switch in the upper-arm shell (upper-arm frame)
    for (w = ["servo", "shaft", "pcb", "board", "metal", "pads", "charger", "connectors", "battery", "tape", "leadp", "leadn", "button", "switch"])
        if (id == str("aid_", w) && shoulder) { if (w == "servo" || w == "shaft") sf_parts_aid(4, w); else su_parts_aid(w); }
    if (id == "act_sliders") multmatrix(M_deck) for (j = [-2:2]) translate([4, j * act_pitch, act_floor]) act_slider_make();
    if (id == "act_cover") multmatrix(M_deck) translate([0, 0, act_h]) act_cover_make();
    // the printed pins themselves (snap pins, or plain rod with pin_style = "rod"), in their places
    if (id == "pins_knuckle") {
        multmatrix(M_swj) scene_pin(sw_W, 1);                              // thumb swivel pin
        multmatrix(M_grp_r) translate([0, grp_len[0] / 2, 0]) scene_pin(knuckle_span[0], 1);
        multmatrix(M_grp_u) translate([0, -grp_len[1] / 2, 0]) scene_pin(knuckle_span[1], -1);
    }
    if (id == "pins_wrist") for (sy = [-1, 1], x = elbow ? [0, wrist_lock_x] : [0]) translate([x, 0, 0]) scene_wrist_pin(sy, y_arm0);
    if (id == "pins_elbow" && elbow && !shoulder) for (sy = [-1, 1]) translate([-elbow_dist, 0, 0]) scene_wrist_pin(sy, yd_arm0);
    // shoulder variant: the elbow pin goes in from the lateral face; one wrist pin from outside each shoulder lug
    if (id == "pins_elbow" && shoulder) translate([-elbow_dist, 0, su_zt]) rotate([0, 90, 0]) translate([0, 0, -wrist_pin_d * pin_flat_ratio / 2]) elbow_pin_make();
    if (id == "pins_shoulder" && shoulder) for (sz = [-1, 1]) translate([-g_d1 - sh_off, 0, sz > 0 ? su_ztop : g_zcut])
        rotate([0, sz * 90, 0]) translate([0, 0, -wrist_pin_d * pin_flat_ratio / 2]) wrist_pin_make();
    // the thumb swivel and its base-joint pin move with the swivel (frame M_sw)
    if (id == "thumb_swivel") thumb_swivel_make();
    if (id == "pins_thumb") multmatrix(Tm([thumb_link_len, 0, 0]) * Rym(thumb_pitch)) scene_pin(dW[4], thumb_pin_side);
    for (i = [0:4]) {
        if (id == str(digit_names[i], "_prox")) digit_prox_make(i);
        if (id == str(digit_names[i], "_dist")) digit_dist_make(i);
        if (id == str(digit_names[i], "_pad")) translate([0, 0, -dZb[i] - pad_t_tpu]) digit_pad_make(i);
        if (id == str(digit_names[i], "_pinviz")) translate([dL1[i], 0, 0]) scene_pin(dWp[i], 1);
    }
}
// A hinge pin across a joint of width w, centred on the joint axis (local Y), head on side s.
module scene_pin(w, s) { rotate([0, 0, -s * 90]) translate([-pin_len(w) / 2, 0, -pin_t / 2]) pin_make(w); }
// A wrist-type pin: head outside the lug, shank through lug and arm, barbs in the arm's counterbore.
module scene_wrist_pin(sy, y0) {
    translate([0, sy * (y0 + arm_t + arm_gap + lug_t), 0]) rotate([0, 0, -sy * 90]) translate([0, 0, -wrist_pin_d * pin_flat_ratio / 2]) wrist_pin_make();
}
// the thumb pin goes in from the side of the thumb hinge that faces away from the palm
thumb_pin_side = let (M = M_thumb(0)) [M[0][1], M[1][1], M[2][1]] * (xf(M, [0, 0, 0]) - [palm_len / 2, 0, 0]) > 0 ? 1 : -1;
module scene_row(k) { translate([k == 0 ? tr_x1 : -tr_x1, 0, 0]) mirror([0, k, 0]) children(); }
// Fasteners of the servo pod as plain cylinders (illustration only).
module scene_fasteners(id) {
    w = tr_zf + servo_body[1] + 0.3 + spine_h / 2;
    ys = spine_y + spine_w / 2;
    xe = -tr_len / 2 + 2.5;
    // each lead runs over the board's upper edge and ends at the upper end of its plug (z0)
    function over(x, z0 = conn_top) = [[x, pcb_y0 - 1, w + 0.6], [x, brd_y0 + plug_size[1] / 2, pcb_zt + 1.6], [x, brd_y0 + plug_size[1] / 2, z0]];
    function lower(k) = pcb_x0 + conn_hdr[[0, 3, 1, 2][k]][0] - 1.2;   // upright plugs: cell, switch, button, sensor
    // the four leads of the USB-C breakout in the port (VBUS, D-, D+, GND at d = -1.8 .. 1.8): from under its board,
    // proximally between the rails, across the base, up past the charger module and over the board's edge to J7
    function usbl(d) = let (x = pcb_x0 + 5.5 + d, zb = tr_zax - 0.8)
        [[usb_px, pod_yc + d, zb], [x, pod_yc + d, zb], [x, chg_y0 - 1.5, zb], [x, chg_y0 - 1.5, pcb_zt + 1.6],
         [x, brd_y0 + plug_size[1] / 2, pcb_zt + 1.6], [x, brd_y0 + plug_size[1] / 2, pcb_z0 + 14.5]];
    if (servo_on) multmatrix(M_pod) {
        if (id == "aid_nut") for (sx = [-1, 1]) translate([sx * tr_x1, 0, tr_zf - 2.6]) cylinder(d = 5.5 / cos(30), h = 2.4, $fn = 6);
        if (id == "aid_podscrew") for (sx = [-1, 1]) translate([sx * tr_x1, 0, -pad_t - shell_t - 3]) {
            cylinder(d = 3, h = pad_t + shell_t + 3 + tr_zf - 0.4, $fn = 16);
            cylinder(d = 5.6, h = 1.6, $fn = 20);
        }
        for (k = [0:servo_count - 1]) if (id == str("aid_sscrew", k)) scene_row(k) for (sx = [-1, 1])
            translate([sx * servo_tab_holes / 2, tr_ytab + servo_tab[1], tr_zax]) {
                translate([0, -3.4, 0]) y_cyl(2, 8.8, $fn = 12);
                translate([0, 0.6, 0]) y_cyl(3.8, 1.2, $fn = 16);
            }
        if (id == "aid_button") translate([btn_x, btn_y, btn_sz]) { translate([-3, -3, -3.5]) cube([6, 6, 3.5]); cylinder(d = 3.4, h = button_height - btn_h, $fn = 16); }
        if (id == "aid_switch") { translate([sw_x - switch_size[0] / 2, -switch_size[1] / 2, pod_zt - switch_size[2]]) cube(switch_size); translate([sw_x - 2.8, -1, pod_zt]) cube([2.4, 2, tr_wall + 2]); }
        // wires, as drawn for the routing image: w = centre height of the channel over the servos.
        // Every lead runs to a connector on the outer face of the electronics board: over the board's
        // upper edge, then down outside the connectors (the places of the KiCad layout, as in pcb_parts_aid).
        if (id == "aid_wirep") {      // battery positive to the board; the main switch to the board; USB VBUS
            channel(concat([[-battery_size[0] / 2 + 1, -cell_y + 4, cell_z + 6], [xe, -cell_y + 8, w + 1], [xe, ys + 1, w + 1], [lower(0), ys + 1, w + 1]], over(lower(0))), 1.4);
            channel(usbl(-1.8), 1.2);
            for (d = [-1.2, 1.2]) channel(concat([[sw_x + d, 0, pod_zt - switch_size[2] - 0.5], [sw_x + d, ys + 1 + d, w], [lower(1) + d / 2, ys + 1 + d, w]], over(lower(1) + d / 2)), 1.2);
        }
        if (id == "aid_wiren") {      // battery negative, the button's ground and USB ground to the board
            channel(concat([[-battery_size[0] / 2 + 1, -cell_y - 2, cell_z + 6], [xe + 1.6, -cell_y + 6, w - 0.6], [xe + 1.6, ys - 0.6, w - 0.6], [lower(0) + 2.4, ys - 0.6, w - 0.6]], over(lower(0) + 2.4)), 1.4);
            channel(usbl(1.8), 1.2);
            channel(concat([[btn_x + 1.2, btn_y, btn_sz - btn_h - 0.5], [btn_x + 1.2, ys - 1.2, w], [lower(2) + 2.4, ys - 1.2, w]], over(lower(2) + 2.4)), 1.2);
        }
        if (id == "aid_wires") {      // the button's signal and the USB data lines to the board
            for (d = [-0.6, 0.6]) channel(usbl(d), 1.2);
            channel(concat([[btn_x, btn_y, btn_sz - btn_h - 0.5], [btn_x, ys, w + 1.2], [lower(2), ys, w + 1.2]], over(lower(2))), 1.2);
        }
        if (id == "aid_wirel") {      // the servos' own three-wire leads, into the distal end of the servo plugs (servo 1: J1)
            for (k = [0:servo_count - 1]) let (x0 = (k == 0 ? tr_x1 : -tr_x1) - 6, xc = pcb_x0 + srv_plug_u[k] + conn_hh + plug_size[2] + 1.5)
                channel(concat([[x0, (k == 0 ? -1 : 1) * (tr_hb - 2), w - 0.8], [x0, ys + 2.6, w - 0.8], [xc, ys + 2.6, w - 0.8]], over(xc, pcb_z0 + srv_plug_v)), 2.4);
        }
        if (id == "aid_coverscrew") for (sx = [-1, 1]) translate([sx * tr_cov, pod_yc, tr_zax - 5]) {
            cylinder(d = 3, h = 8, $fn = 16);
            translate([0, 0, 8]) cylinder(d = 5.6, h = 2, $fn = 20);
        }
    }
}
// Input devices of the servo drive, as blocks at an indicative place (illustration only: their
// mounts are not part of the model). Wrist variant: Hall sensor on the side of the gauntlet near
// the wrist, magnet on the palm lug. Muscle variant: sensor module with three electrodes on the
// limb, proximal of the gauntlet. Both with a cable from the pod's exit.
module scene_inputs(id) {
    hw = fsec(g_d0 + 10)[0] / 2 + pad_t + shell_t;
    hz = g_hz(g_d0 + 10);
    ze = g_hz(g_d1) - pad_t - shell_t;
    if (servo_on && servo_input == "wrist") {
        if (id == "aid_sensor") translate([-(g_d0 + 17), -hw - 6, -1]) cube([12, 3, 10]);
        if (id == "aid_magnet") translate([-2, -(y_arm0 + lug_t + arm_gap + arm_t + 1), 5]) y_cyl(5, 2);
        if (id == "aid_cable") channel([xf(M_pod, [tr_len / 2 + tr_nose - 4, sens_y, tr_zax]), xf(M_pod, [tr_len / 2 + tr_nose + 3, sens_y, tr_zax - 3]),
                                        [-(g_d0 + 10), -0.8 * hw, 0.74 * hz + 2], [-(g_d0 + 11), -hw - 4.5, 9]], 2.6);
    }
    if (servo_on && servo_input == "emg") {
        if (id == "aid_sensor") translate([-(g_d1 + 46), -17, ze + 2]) cube([36, 34, 4]);
        if (id == "aid_electrode") for (p = [[-10, -9], [-10, 9], [-36, 0]]) translate([-g_d1 + p[0] - 8, p[1], ze]) cylinder(d = 10, h = 2, $fn = 24);
        if (id == "aid_cable") channel([xf(M_pod, [-tr_len / 2 - tr_nose + 4, sens_y, tr_zax]), xf(M_pod, [-tr_len / 2 - tr_nose - 3, sens_y, tr_zax - 2]),
                                        [-(g_d1 + 4), sens_y, ze + pad_t + shell_t + 3], [-(g_d1 + 12), sens_y, ze + 5]], 2.6);
    }
}
// Tendon path of digit i at pose c, in the palm frame (same points as aids()).
function scene_tendon(i, c) = let (Re = dRe[i], p = p2uv(i), y_fl = fl_slot[i] * fairlead_pitch,
        fx = sqrt(pow(Re + 1, 2) - rt * rt), MG = M_gauntlet(c)) concat([
    xf(Md(i, c), [knot_x(i), 0, -rt]), xf(Md(i, c), [fx, 0, -rt]),
    xf(Mp(i, c), [dL1[i] + bore_end_x(Re, dRest2[i] + dFlex2[i]), 0, -rt]), xf(Mp(i, c), [fx, 0, -rt]),
    xf(Mf(i, c), [bore_end_x(Re, dFlex1[i]), 0, -rt]),
    each (i == 4 ? concat(sw_path(c), thumb_route()) : [xf(Mf(i), [-(Re + joint_gap + palm_run), 0, -rt]), xf(M_D, [p[0], p[1], -run_ctr])]),
    xf(M_D, [u_fl, y_fl, -run_ctr]), xf(M_D, [0, y_fl, -run_ctr])],
    shoulder ? [[-sf_d0 + 2, y_fl, sf_bore_z], [-(sf_d0 + sf_wall) - 2, y_fl, sf_bore_z], sf_tan(i)] :
    elbow ? [for (k = [0:4:fa_duct_n]) [-fa_duct_s(k), fl_slot[i] * fa_duct_pitch, fa_tz(fa_duct_s(k))]] : [],
    shoulder ? [] :
    servo_on ? let (r = i == 4 ? drum_rt : drum_rf)
               [xf(MG * M_pod, [tr_len / 2 + tr_nose - 2, drum_y(i), tr_zax + r]), xf(MG * M_pod, [drum_x(i), drum_y(i), tr_zax + r])] :
    carriage ? [xf(M_trk, [car_u(c) + car_len, fl_slot[i] * fa_duct_pitch, 0.4])]
            : [xf(MG * M_deck, [act_len / 2, fl_slot[i] * act_pitch, act_axis_z]),
               xf(MG * M_deck, [8, fl_slot[i] * act_pitch, act_axis_z])]);
if (scene_part == "frames")
    echo(SCENE = [for (k = [0:scene_steps]) let (c = k / scene_steps)
        [c, M_gauntlet(c), [for (i = [0:4]) Mp(i, c)], [for (i = [0:4]) Md(i, c)], [for (i = [0:4]) scene_tendon(i, c)], tendon_d, M_trk * Tm([car_u(c), 0, 0]), servo_on ? M_pod : Tm([0, 0, 0]),
         shoulder ? sh_zc - sh_yw : 0, [M_sw(c)]]]);
else if (scene_part != "none") scene_part_make(scene_part);   // right hand only: frames are not mirrored
