// PEC HAND — parts/finger.scad
// Finger geometry copied verbatim from Flexy-Beast:
//   finger_base.scad, finger_mid.scad, finger_tip.scad
//   by Dale Price / Steve Wood / Gyrobot
//   (see docs/third-party.md for attribution and license notes)
//
// TODO: parametrize finger_make() to total_length and width.

include <../parameters.scad>
use <../modules/rounded-box.scad>


// ── Flexy-Beast config (verbatim from config.scad) ────────────────────────────

knuckleR       = 4.85;
knucklePadding = 0.5;
knuckleW       = 9.5;
jointDia       = 7;
jointThick     = 4;
xScaleFactor   = 1.5;
yScaleFactor   = 1.5;
zScaleFactor   = 1.6;


// ── fingerbasesolid (verbatim from finger_base.scad) ─────────────────────────

module fingerbasesolid(length=50, cutout=true) {
	difference() {
		//cubic part
		translate([0,0.001 + knucklePadding/2,1]) cube([length, knuckleW - knucklePadding - 0.002, 8]);
	}

	//cylindrical-ish part around finger
	intersection() {
		//overly large shape to get the cross section in the XZ plane from
		difference() {
			union() {
				translate([length-4,-5,5]) rotate([-90,0,0]) cylinder(r=8,h=knuckleW + 10);
				translate([0,-5,-5]) cube([length,knuckleW + 10,20]);
			}
			//cutout for the side "guards" of the previous knuckle
			if(cutout) {
				translate([-4,-knuckleW+0.001,5.3]) rotate([-90,0,0]) cylinder(r=11,h=10);
				translate([-4,knuckleW - knucklePadding*(1/xScaleFactor),5.3]) rotate([-90,0,0]) cylinder(r=11,h=10);
			}
		}

		hull() {
			for(i=[-1,1], j=[-1,1]) {
				//angled cylinders to provide the outer shape of the finger
				translate([length/10,i*2.4 + knuckleW/2,j*2.2 + 5]) rotate([i*j*-4,j*86,0]) cylinder(d=6,h=20,center=true);
				translate([length+4, i*2.4 + knuckleW/2, j*2.2 + 5]) rotate([i*j*-4,j*-86,0]) cylinder(d=6,h=20,center=true);
			}
		}
	}
}


// ── fingerhardwarecutouts (verbatim from finger_base.scad) ───────────────────

module fingerhardwarecutouts(jointDia,jointThick,knuckleW,fingerLen,holeCutoff=100) {
	//slot for flex joint
	translate([7 - (15/jointDia),0,6*zScaleFactor - (1.8/jointThick)]) {
		rotate([90,0,0]) translate([-0.25,0,-knuckleW*xScaleFactor]) cylinder(d=jointDia, h=knuckleW*xScaleFactor, $fn=50);
		translate([-25,(knuckleW*xScaleFactor) / 2,0]) cube([50,knuckleW*xScaleFactor,jointThick], center=true);
	}
	//cubic parts
	translate([-100,0,0]) cube([100,knuckleW*xScaleFactor,100]);
	translate([-13/zScaleFactor,0,0]) rotate([0,45,0]) translate([-50,0,0]) cube([100,knuckleW * xScaleFactor, 10]);

	//channel for string/tendon
	translate([-fingerLen/2 * yScaleFactor, knuckleW/2 * xScaleFactor, 2.3]) rotate([0,90,0]) cylinder(d=2.5, h=holeCutoff, $fn=50);
}


// ── fingerbase (verbatim from finger_base.scad) ──────────────────────────────

module fingerbase(length=20, proximalHole=true, distalHole=true)
{
	difference() {
		scale([yScaleFactor,xScaleFactor,zScaleFactor]) {
			fingerbasesolid(length);
		}
		if(proximalHole) {
			translate([0,knucklePadding/2 * xScaleFactor,0]) fingerhardwarecutouts(jointDia, jointThick, knuckleW=knuckleW-knucklePadding, fingerLen=length);
		}
		if (distalHole) {
			translate([length * yScaleFactor,0,0]) mirror([1,0,0]) fingerhardwarecutouts(jointDia, jointThick, knuckleW=knuckleW, fingerLen=length);
		}
	}
}


// ── fingermid (verbatim from finger_mid.scad) ────────────────────────────────

module fingermid(length=19, proximalHole=true, distalHole=true)
{
	difference() {
		scale([yScaleFactor,xScaleFactor,zScaleFactor]) {
			fingerbasesolid(length);
		}
		if(proximalHole) {
			translate([0,knucklePadding/2 * xScaleFactor,0]) fingerhardwarecutouts(jointDia, jointThick, knuckleW=knuckleW-knucklePadding, fingerLen=length);
		}
		if(distalHole) {
			translate([length * yScaleFactor,0,0]) mirror([1,0,0]) fingerhardwarecutouts(jointDia, jointThick, knuckleW=knuckleW, fingerLen=length);
		}
	}
}


// ── fingertip (distal phalanx — hull from full cross-section to ellipsoid tip) ─

module fingertip(length=15, proximalHole=true, cutout=true)
{
	TIP_WIDTH_RATIO  = 0.28;   // tip ellipsoid Y semi-axis as fraction of width_dp/2
	TIP_HEIGHT_RATIO = 0.35;   // tip ellipsoid Z semi-axis as fraction of width_dp/2

	dp_length = length * yScaleFactor;     // phalanx length in mm
	width_dp  = knuckleW * xScaleFactor;   // full cross-section width
	height_dp = 8 * zScaleFactor;          // full cross-section height (cube portion of fingerbasesolid)
	corner_r  = joint_fillet_r;            // all-edge rounding radius

	difference() {
		hull() {
			// proximal face flush with DIP joint at x = 0
			translate([dp_length/2, width_dp/2, height_dp/2])
				rounded_box([dp_length, width_dp, height_dp], r = corner_r);
			// distal tip: small ellipsoid centred at x = dp_length
			translate([dp_length, width_dp/2, height_dp/2])
				scale([1, TIP_WIDTH_RATIO, TIP_HEIGHT_RATIO])
				sphere(r = width_dp/2);
		}
		if(proximalHole) {
			translate([0,knucklePadding/2 * xScaleFactor,0]) fingerhardwarecutouts(jointDia, jointThick, knuckleW=knuckleW-knucklePadding, fingerLen=length, holeCutoff=(length-0.5)*2);
			translate([(length - 5) * yScaleFactor,(knuckleW/2) * xScaleFactor,0])
				rotate([0,30,0]) translate([0,0,2]) cylinder(d=2.5, h=100, $fn=50);
		}
	}
}


// ── fingertip_curved_solid (verbatim from finger_tip.scad) ───────────────────

module fingertip_curved_solid(length=17, pad=false, hole=true) {
		render() difference() {
			union() {
				fingermid(length=length+3, proximalHole=true, distalHole=false);
				translate([length*yScaleFactor - 0.5,0,1.6*zScaleFactor]) rotate([0,30,0]) fingertip(length=15, proximalHole=false, cutout=false);
			}
			//hole for string
			if(hole) translate([0,xScaleFactor * knuckleW/2,2]) rotate([0,90,0]) cylinder(d=2.5,h=100, $fn=50);
		}
}


// ── PEC HAND wrapper ──────────────────────────────────────────────────────────
// TODO: parametrize to total_length and width.
// Renders the Flexy-Beast index finger at indexProp=0.8 proportions.

module finger_make(total_length, width, side = "right") {
	base_len = 20 * 0.8;
	tip_len  = 17 * 0.8;
	base_x   = base_len * yScaleFactor;

	fingerbase(length = base_len);
	translate([base_x, 0, 0])
		fingertip_curved_solid(length = tip_len, pad = false);
}


// ── Preview ────────────────────────────────────────────────────────────────────
PREVIEW = true;
if (PREVIEW) {
	finger_make(index_length, finger_widths[0]);
}
