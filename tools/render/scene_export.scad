// Scene export for rendering (tools/render/export_scene.sh appends this file to a temporary
// copy of openscad/pechand.scad; the model itself never includes it).
// It emits one part in the frame it moves with, or the frame matrices for a pose sweep.
// Pins are shown as plain cylinders and tendons as polylines through the same points as the
// model's visual aids; elastics are not exported.
scene_part = "none";
scene_steps = 40;
module scene_part_make(id) {
    if (id == "palm") palm_make();
    if (id == "palm_cover") translate([0, 0, z_cut]) palm_cover_make();
    if (id == "palm_pad") translate([0, 0, z_cut - pad_t_tpu]) palm_pad_make();
    if (id == "forearm" && elbow) forearm_make();
    if (id == "gauntlet") gauntlet_make();
    if (id == "shoulder_cap" && shoulder) multmatrix(M_cap()) shoulder_cap_make();
    if (id == "tendon_carriage" && humeral) tendon_carriage_make();
    if (id == "servo_tray" && servo_on) servo_tray_make();
    if (id == "servo_cover" && servo_on) servo_cover_make();
    for (k = [0:servo_count - 1]) if (id == str("servo_drum", k) && servo_on)
        multmatrix(M_tray) scene_row(k) translate([tr_xs, tr_hb + 1, tr_zax]) rotate([-90, 0, 0]) servo_drum_make();
    scene_fasteners(id);
    scene_inputs(id);
    // purchased components as blocks of the assumed sizes (illustration only)
    for (w = ["servo", "shaft", "board", "metal", "pads", "charger", "battery", "tape", "leadp", "leadn"]) if (id == str("aid_", w) && servo_on) servo_parts_aid(4, w);
    if (id == "act_sliders") multmatrix(M_deck) for (j = [-2:2]) translate([4, j * act_pitch, act_floor]) act_slider_make();
    if (id == "act_cover") multmatrix(M_deck) translate([0, 0, act_h]) act_cover_make();
    if (id == "pins_palm") {
        multmatrix(M_thumb) y_cyl(pin_d, dW[4]);
        multmatrix(M_grp_r) translate([0, grp_len[0] / 2, 0]) y_cyl(pin_d, grp_len[0]);
        multmatrix(M_grp_u) translate([0, -grp_len[1] / 2, 0]) y_cyl(pin_d, grp_len[1]);
        for (sy = [-1, 1], x = elbow ? [0, wrist_lock_x] : [0])
            translate([x, sy * (y_arm0 + (lug_t + arm_gap + arm_t) / 2), 0]) y_cyl(wrist_pin_d, lug_t + arm_gap + arm_t + 2);
        if (elbow) for (sy = [-1, 1]) translate([-elbow_dist, sy * (yd_arm0 + (lug_t + arm_gap + arm_t) / 2), 0])
            y_cyl(wrist_pin_d, lug_t + arm_gap + arm_t + 2);
    }
    for (i = [0:4]) {
        if (id == str(digit_names[i], "_prox")) digit_prox_make(i);
        if (id == str(digit_names[i], "_dist")) digit_dist_make(i);
        if (id == str(digit_names[i], "_pad")) translate([0, 0, -dZb[i] - pad_t_tpu]) digit_pad_make(i);
        if (id == str(digit_names[i], "_pinviz")) translate([dL1[i], 0, 0]) y_cyl(pin_d, dWp[i]);
    }
}
module scene_row(k) { translate([k == 0 ? tr_x1 : -tr_x1, 0, 0]) mirror([0, k, 0]) children(); }
// Fasteners of the servo pod as plain cylinders (illustration only).
module scene_fasteners(id) {
    if (servo_on) multmatrix(M_tray) {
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
        if (id == "aid_button") { translate([-3, -3, pod_zt - 3.5]) cube([6, 6, 3.5]); translate([0, 0, pod_zt]) cylinder(d = 3.4, h = tr_wall + 2.5, $fn = 16); }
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
        if (id == "aid_sensor") translate([-(g_d0 + 15), -hw - 2.2, 0]) cube([10, 2.4, 8]);
        if (id == "aid_magnet") translate([-2, -(y_arm0 + lug_t + arm_gap + arm_t + 1), 5]) y_cyl(5, 2);
        if (id == "aid_cable") channel([xf(M_tray, [tr_len / 2 + tr_nose - 4, sens_y, tr_zax]), xf(M_tray, [tr_len / 2 + tr_nose + 3, sens_y, tr_zax - 3]),
                                        [-(g_d0 + 10), -0.8 * hw, 0.74 * hz + 2], [-(g_d0 + 10), -hw - 1.5, 8]], 2.6);
    }
    if (servo_on && servo_input == "emg") {
        if (id == "aid_sensor") translate([-(g_d1 + 46), -17, ze + 2]) cube([36, 34, 4]);
        if (id == "aid_electrode") for (p = [[-10, -9], [-10, 9], [-36, 0]]) translate([-g_d1 + p[0] - 8, p[1], ze]) cylinder(d = 10, h = 2, $fn = 24);
        if (id == "aid_cable") channel([xf(M_tray, [-tr_len / 2 - tr_nose + 4, sens_y, tr_zax]), xf(M_tray, [-tr_len / 2 - tr_nose - 3, sens_y, tr_zax - 2]),
                                        [-(g_d1 + 4), sens_y, ze + pad_t + shell_t + 3], [-(g_d1 + 12), sens_y, ze + 5]], 2.6);
    }
}
// Tendon path of digit i at pose c, in the palm frame (same points as aids()).
function scene_tendon(i, c) = let (Re = dRe[i], p = p2uv(i), y_fl = fl_slot[i] * fairlead_pitch,
        fx = sqrt(pow(Re + 1, 2) - rt * rt), MG = M_gauntlet(c)) concat([
    xf(Md(i, c), [knot_x(i), 0, -rt]), xf(Md(i, c), [fx, 0, -rt]),
    xf(Mp(i, c), [dL1[i] + bore_end_x(Re, dRest2[i] + dFlex2[i]), 0, -rt]), xf(Mp(i, c), [fx, 0, -rt]),
    xf(Mf(i), [bore_end_x(Re, dFlex1[i]), 0, -rt]), xf(Mf(i), [-(Re + joint_gap + (i == 4 ? 4 : palm_run)), 0, -rt]),
    xf(M_D, [p[0], p[1], -run_ctr]), xf(M_D, [u_fl, y_fl, -run_ctr]), xf(M_D, [0, y_fl, -run_ctr])],
    elbow ? [for (k = [0:4:fa_duct_n]) [-fa_duct_s(k), fl_slot[i] * fa_duct_pitch, fa_tz(fa_duct_s(k))]] : [],
    servo_on ? let (r = i == 4 ? drum_rt : drum_rf)
               [xf(MG * M_tray, [tr_len / 2 + tr_nose - 2, drum_y(i), tr_zax + r]), xf(MG * M_tray, [drum_x(i), drum_y(i), tr_zax + r])] :
    humeral ? [xf(M_trk, [car_u(c) + car_len, fl_slot[i] * fa_duct_pitch, 0.4])]
            : [xf(MG * M_deck, [act_len / 2, fl_slot[i] * act_pitch, act_axis_z]),
               xf(MG * M_deck, [8, fl_slot[i] * act_pitch, act_axis_z])]);
if (scene_part == "frames")
    echo(SCENE = [for (k = [0:scene_steps]) let (c = k / scene_steps)
        [c, M_gauntlet(c), [for (i = [0:4]) Mp(i, c)], [for (i = [0:4]) Md(i, c)], [for (i = [0:4]) scene_tendon(i, c)], tendon_d, M_trk * Tm([car_u(c), 0, 0]), servo_on ? M_tray : Tm([0, 0, 0])]]);
else if (scene_part != "none") scene_part_make(scene_part);   // right hand only: frames are not mirrored
