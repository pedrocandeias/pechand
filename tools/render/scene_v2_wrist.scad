// pechand-version: 0.62.0 (2026-12-07)
// PEC HAND 2.0 wrist scene for the person and studio illustrations. Appended to the standalone model.
scene_part = "none";
scene_steps = 40;
assert(arm_style == "wrist" && side == "right" && drive == "body" && flex,
       "The v2 wrist scene uses the right, body-powered wrist with flexure joints.");
module scene_part_make(id) {
    if (id == "palm") { palm_make(); if (flex_elastic) for (i = [0:3]) multmatrix(Mf(i)) fx_cap_palm(i); }
    if (id == "thumb_swivel") thumb_swivel_make();       // in the swivel frame (frames.json "swivel")
    if (id == "pins_thumb") rotate([90, 0, 0]) y_cyl(pin_d, sw_W - 0.4);   // the swivel pin (swivel frame; heads sunk in the fork)
    if (id == "palm_cover") translate([0, 0, z_pb]) palm_cover_make();
    if (id == "palm_plate") translate([0, 0, z_pb]) palm_plate_make();
    if (id == "gauntlet") gauntlet_make();
    if (id == "act_sliders") multmatrix(M_deck) for (j = [-2:2]) translate([4, j * act_pitch, act_floor]) act_slider_make();
    if (id == "act_cover") multmatrix(M_deck) translate([0, 0, act_h]) act_cover_make();
    if (id == "pins_wrist") for (sy = [-1, 1]) scene_wrist_pin_in(sy);
    for (i = [0:4]) {
        if (id == str(digit_names[i], "_prox")) { digit_prox_make(i); if (i == 4 && !flex_elastic) fx_cap_prox(); }
        if (id == str(digit_names[i], "_dist")) { digit_dist_make(i); if (flex_elastic) fx_cap_dist(i); }
        if (id == str(digit_names[i], "_pad")) digit_pad_place(i);
    }
}
// A wrist pin of the 2.0 sunk hinge: it goes in from inside the palm, head at the palm lug's inner face, shank
// through lug and arm, barbs in the arm's outer counterbore.
module scene_wrist_pin_in(sy) {
    translate([0, sy * y_lug0, 0]) rotate([0, 0, sy * 90]) translate([0, 0, -wrist_pin_d * pin_flat_ratio / 2]) wrist_pin_make();
}
// Tendon path of digit i at pose c, in the palm frame (same points as aids()), wrist variant, body drive.
function scene_tendon(i, c) = let (Re = dRe[i], p = p2uv(i), y_fl = fl_slot[i] * fairlead_pitch,
        R2 = fj_Rk(i), R1 = fj_Rk(5 + i),
        fx2 = sqrt(pow(R2 + 1, 2) - rt * rt), fx1 = sqrt(pow(R1 + 1, 2) - rt * rt), MG = M_gauntlet(c)) [
    xf(Md(i, c), [knot_x(i), 0, -rt]), xf(Md(i, c), [fx2, 0, -rt]),
    xf(Mp(i, c), [dL1[i] + bore_end_x(R2, dRest2[i] + dFlex2[i]), 0, -rt]), xf(Mp(i, c), [fx1, 0, -rt]),
    xf(Mf(i, c), [bore_end_x(R1, dFlex1[i]), 0, -rt]),
    each (i == 4 ? concat(sw_path(c), thumb_route()) : [xf(Mf(i), [-(Re + joint_gap + palm_run), 0, -rt]), xf(M_D, [p[0], p[1], -run_ctr])]),
    xf(M_D, [u_fl, y_fl, -run_ctr]), xf(M_D, [0, y_fl, -run_ctr]),
    xf(MG * M_deck, [act_len / 2, fl_slot[i] * act_pitch, act_axis_z]),
    xf(MG * M_deck, [8, fl_slot[i] * act_pitch, act_axis_z])];
// gauntlet facts for the person script: limb sections, liner, shell, rim, strap slots
if (scene_part == "frames") {
    echo(SCENE = [for (k = [0:scene_steps]) let (c = k / scene_steps)
        [c, M_gauntlet(c), [for (i = [0:4]) Mp(i, c)], [for (i = [0:4]) Md(i, c)], [for (i = [0:4]) scene_tendon(i, c)], tendon_d,
         wrist_for(c * travel_max), [M_sw(c)]]]);
    echo(GFACTS = [drive_sections, pad_t, shell_t, g_zcut, g_d0, g_d1, strap_w, strap_t,
                   [for (f = [0.2, 0.86]) -lerp(g_d0, g_d1, f)], stump_len, z_cut]);
}
else if (scene_part != "none") scene_part_make(scene_part);   // right hand only: frames are not mirrored
