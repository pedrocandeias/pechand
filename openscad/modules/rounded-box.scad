module rounded_box(size, radius) {
    hull() {
        for (x = [-1, 1], y = [-1, 1]) {
            translate([
                x * (size[0] / 2 - radius),
                y * (size[1] / 2 - radius),
                0
            ])
            cylinder(h = size[2], r = radius, center = true);
        }
    }
}
