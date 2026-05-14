// PEC HAND — parameters.scad
// All dimensions in millimetres unless noted.
//
// Measurements to take with a flexible tape or caliper:
//
//   hand_length      Wrist crease (palmar) → tip of middle finger, hand flat
//   hand_breadth     Knuckle-to-knuckle width across MCP row (index–pinky), fist closed
//   middle_fngr_w    Widest diameter of middle finger at proximal phalanx
//   stump_circ       Circumference of residual limb at the planned socket brim
//   stump_length     Distance from wrist crease to distal end of residual limb
//
// Optional overrides (leave at 0 to use anthropometric estimate):
//   index_l_override  Tip-to-knuckle length of index finger  (0 = derive from ratios)
//   ring_l_override   Tip-to-knuckle length of ring finger   (0 = derive from ratios)
//   pinky_l_override  Tip-to-knuckle length of pinky finger  (0 = derive from ratios)
//   thumb_l_override  Tip-to-knuckle length of thumb         (0 = derive from ratios)


// ════════════════════════════════════════════════════════════════════════════
//  TIER 1 — USER MEASUREMENTS  (edit these; nothing else for a standard fit)
//  Measure the sound (contra-lateral) hand; prosthetic will match these dims.
// ════════════════════════════════════════════════════════════════════════════

hand_length      = 185;     // wrist crease → tip of middle finger (mm)
hand_breadth     = 82;      // knuckle row width, index MCP → pinky MCP (mm)
middle_fngr_w    = 19;      // widest diameter of middle finger, proximal phalanx (mm)

stump_circ       = 165;     // residual limb circumference at socket brim (mm)
stump_length     = 55;      // wrist crease → distal stump end (mm)

side             = "right"; // "right" | "left"  — mirrored at assembly level

// ── Optional per-finger overrides ──────────────────────────────────────────
// Set to 0 to use the anthropometric estimate (recommended).
// Set to a measured value (mm) to override that finger only.
index_l_override  = 0;
ring_l_override   = 0;
pinky_l_override  = 0;
thumb_l_override  = 0;


// ════════════════════════════════════════════════════════════════════════════
//  TIER 2 — DERIVED DIMENSIONS  (do not edit; change Tier 1 inputs above)
//  Ratios from Garrett (1971), Buchholz et al. (1992), Greiner (1991),
//  ISO 7250-1. Middle finger is the reference digit.
// ════════════════════════════════════════════════════════════════════════════

// ── Palm ───────────────────────────────────────────────────────────────────
// Palm length ≈ 0.504 × hand_length  (Buchholz 1992, Table 3)
palm_depth       = hand_length * 0.504;

// Palm width = hand_breadth (directly measured)
palm_width       = hand_breadth;

// Palm thickness ≈ 0.268 × hand_breadth
palm_thickness   = hand_breadth * 0.268;

// Transverse arch height ≈ 9.5 % of palm width (arch spans index–pinky MCP)
palm_arch_h      = palm_width * 0.095;

// ── Finger total lengths (tip to MCP joint centre) ─────────────────────────
// Ratios relative to hand_length (Garrett 1971, dominant hand, mixed-sex means):
//   Middle 0.432  Ring 0.408  Index 0.394  Pinky 0.318  Thumb 0.284
// Middle is derived from hand_length; others from middle via inter-digit ratios.

middle_length    = hand_length * 0.432;

index_length     = (index_l_override  > 0) ? index_l_override  : middle_length * 0.912;
ring_length      = (ring_l_override   > 0) ? ring_l_override   : middle_length * 0.945;
pinky_length     = (pinky_l_override  > 0) ? pinky_l_override  : middle_length * 0.736;
thumb_length     = (thumb_l_override  > 0) ? thumb_l_override  : hand_length   * 0.284;

// Convenience vector — index order: [index, middle, ring, pinky, thumb]
finger_lengths   = [index_length, middle_length, ring_length, pinky_length, thumb_length];

// ── Phalanx segment ratios ─────────────────────────────────────────────────
// Approximate Fibonacci/golden-ratio proportions (Littler 1973; Hahn et al. 2009).
// Consistent across digits; thumb uses pp+dp only (no middle phalanx).
pp_ratio         = 0.450;   // proximal phalanx / total finger length
mp_ratio         = 0.325;   // middle phalanx
dp_ratio         = 0.225;   // distal phalanx  (pp_ratio + mp_ratio + dp_ratio = 1.0)

// Thumb segments
pp_ratio_t       = 0.540;
dp_ratio_t       = 0.460;

// ── Finger widths ──────────────────────────────────────────────────────────
// Middle finger width = measured (middle_fngr_w).
// Others scale via inter-digit width ratios (Greiner 1991):
//   index 0.93×, ring 0.96×, pinky 0.75×, thumb 0.95×  — all relative to middle.
finger_widths    = [
    middle_fngr_w * 0.93,   // index
    middle_fngr_w,           // middle
    middle_fngr_w * 0.96,   // ring
    middle_fngr_w * 0.75,   // pinky
    middle_fngr_w * 0.95    // thumb
];

// ── MCP knuckle spacing (medial-lateral) ──────────────────────────────────
// Centre positions from ulnar border as a fraction of hand_breadth.
// Index–middle gap is wider than middle–ring–pinky (Buchholz 1992).
knuckle_x        = [
    hand_breadth * 0.79,    // index
    hand_breadth * 0.57,    // middle
    hand_breadth * 0.35,    // ring
    hand_breadth * 0.13     // pinky
];

// ── Wrist / socket ─────────────────────────────────────────────────────────
wrist_tube_id    = stump_circ / PI;                    // circumference → inner diameter
wrist_tube_l     = max(40, stump_length);              // socket at least as long as stump
wrist_tube_t     = max(3.5, wrist_tube_id * 0.07);    // wall ~7 % of bore, min 3.5 mm
wrist_flare      = wrist_tube_id * 0.08;               // retention lip ~8 % of bore diameter
wrist_strap_w    = 25;                                 // Velcro strap slot width (fixed hardware)
wrist_strap_t    = 4;                                  // Velcro strap slot thickness


// ════════════════════════════════════════════════════════════════════════════
//  JOINT PARAMETERS  (sized to chosen hardware, not anatomy)
//  IP joints (PIP & DIP): M3 bolt or 3 mm brass rod
//  MCP joints:            M4 bolt or 4 mm brass rod  (higher load)
// ════════════════════════════════════════════════════════════════════════════

joint_pin_d      = 3.0;
joint_hole_d     = joint_pin_d + 0.3;   // 0.3 mm printed-hole clearance
joint_ear_w      = 4.5;                 // hinge ear width along pin axis
joint_gap        = 0.25;               // face-to-face clearance (never below 0.2)
joint_flex_angle = 90;                 // hard-stop flexion angle [70–100°]
joint_fillet_r   = 1.5;

mcp_pin_d        = 4.0;
mcp_hole_d       = mcp_pin_d + 0.3;
mcp_ear_w        = 6.0;


// ════════════════════════════════════════════════════════════════════════════
//  TENDON PARAMETERS  (sized to chosen cord material)
// ════════════════════════════════════════════════════════════════════════════

tendon_d         = 1.2;                  // flexion cord OD — measure actual cord used
tendon_channel_d = tendon_d + 0.6;      // channel ID; generous for threading
tendon_exit_r    = 3.0;                  // guide eyelet radius at palm exit
elastic_d        = 2.5;                  // elastic return cord OD
elastic_channel_d= elastic_d + 0.8;     // elastic channel ID



// ════════════════════════════════════════════════════════════════════════════
//  PRINT / TOLERANCE PARAMETERS  (tune to your printer and hardware)
// ════════════════════════════════════════════════════════════════════════════

fit_clearance    = 0.2;   // sliding fit clearance; tune in 0.05 mm steps
press_clearance  = 0.0;   // press fit (no extra gap)
palm_shell_t     = 3.0;   // palm wall thickness [2.5–4.0 mm]
layer_h          = 0.2;   // layer height (informs minimum chamfer size)
nozzle_d         = 0.4;   // nozzle diameter (minimum wall = 2 × nozzle_d)

$fn              = 48;    // curve resolution; use 16 for preview speed
