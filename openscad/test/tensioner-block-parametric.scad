// First-pass project-owned rebuild of the Phoenix tensioner block.
// This is feature-aware and parameterized, but still being tuned against
// the isolated STEP reference under test/isolated-parts/tensioner-block/.

$fn = 96;

tensioner_block_length = 23.279;
tensioner_block_width = 11.033;
tensioner_block_height = 28.000;

outer_profile_length = 23.176;
outer_profile_width = 11.032;

outer_x_offset = 0.051;
outer_y_offset = 0.000;

center_bump_radius = 0.450;
center_bump_center_x = 11.639;
center_bump_center_y = 10.250;

notch_depth = 1.700;
notch_span = 2.350;
left_notch_tip = [8.900, 11.032];
right_notch_tip = [14.380, 0.000];

lower_bore_diameter = 3.000;
lower_bore_centers = [
    [5.493, 4.936],
    [11.639, 4.634],
    [17.786, 4.936]
];

upper_pocket_size_lr = [5.421, 5.421];
upper_pocket_size_mid = [4.898, 5.004];
upper_pocket_center_y_lr = 4.935;
upper_pocket_center_y_mid = 4.634;
upper_pocket_centers_x = [5.493, 11.639, 17.786];
upper_pocket_corner_radius = 0.950;

lower_bore_height = 1.300;
blend_height = 1.250;
upper_pocket_start_z = lower_bore_height + blend_height;


module rounded_rect_2d(size_xy, radius) {
    width = size_xy[0];
    height = size_xy[1];
    hull() {
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * (width / 2 - radius), sy * (height / 2 - radius)])
                circle(r = radius);
        }
    }
}


module obround_2d(length, width) {
    hull() {
        translate([width / 2, width / 2]) circle(r = width / 2);
        translate([length - width / 2, width / 2]) circle(r = width / 2);
    }
}


module outer_plan_2d() {
    difference() {
        union() {
            translate([outer_x_offset, outer_y_offset])
                obround_2d(outer_profile_length, outer_profile_width);
            translate([center_bump_center_x, center_bump_center_y])
                circle(r = center_bump_radius);
        }

        polygon([
            [left_notch_tip[0] - notch_span / 2, outer_profile_width],
            [left_notch_tip[0] + notch_span / 2, outer_profile_width],
            [left_notch_tip[0], outer_profile_width - notch_depth]
        ]);

        polygon([
            [right_notch_tip[0] - notch_span / 2, 0],
            [right_notch_tip[0] + notch_span / 2, 0],
            [right_notch_tip[0], notch_depth]
        ]);
    }
}


module lower_bores() {
    for (center = lower_bore_centers) {
        translate([center[0], center[1], -0.1])
            cylinder(h = lower_bore_height + 0.2, d = lower_bore_diameter);
    }
}


module upper_pockets() {
    for (i = [0 : 2]) {
        size_xy = i == 1 ? upper_pocket_size_mid : upper_pocket_size_lr;
        center_y = i == 1 ? upper_pocket_center_y_mid : upper_pocket_center_y_lr;
        translate([
            upper_pocket_centers_x[i],
            center_y,
            upper_pocket_start_z
        ])
            linear_extrude(height = tensioner_block_height - upper_pocket_start_z + 0.1)
                rounded_rect_2d(size_xy, upper_pocket_corner_radius);
    }
}


module pocket_blends() {
    for (i = [0 : 2]) {
        size_xy = i == 1 ? upper_pocket_size_mid : upper_pocket_size_lr;
        center_y = i == 1 ? upper_pocket_center_y_mid : upper_pocket_center_y_lr;
        lower_d = lower_bore_diameter;

        translate([upper_pocket_centers_x[i], center_y, lower_bore_height])
            linear_extrude(height = blend_height, scale = [
                size_xy[0] / lower_d,
                size_xy[1] / lower_d
            ])
                circle(d = lower_d);
    }
}


module tensioner_block_parametric() {
    difference() {
        linear_extrude(height = tensioner_block_height)
            outer_plan_2d();

        lower_bores();
        pocket_blends();
        upper_pockets();
    }
}


tensioner_block_parametric();
