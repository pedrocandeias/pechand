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
    if (id == "servo_drums" && servo_on) servo_drums_place();
    // purchased components as blocks of the assumed sizes (illustration only)
    for (w = ["servo", "metal", "board", "battery"]) if (id == str("aid_", w) && servo_on) servo_parts_aid(4, w);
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
        [c, M_gauntlet(c), [for (i = [0:4]) Mp(i, c)], [for (i = [0:4]) Md(i, c)], [for (i = [0:4]) scene_tendon(i, c)], tendon_d, M_trk * Tm([car_u(c), 0, 0])]]);
else if (scene_part != "none") scene_part_make(scene_part);   // right hand only: frames are not mirrored
