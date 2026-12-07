<!-- pechand-version: 0.61.1 (2026-12-06) -->
# PEC HAND reference prototype — design notes

Source: `openscad/pechand.scad` (standalone, no includes). Brief and progress: `TODO.md`.

**Status: experimental bench prototype.** Nothing here is evidence of fit, strength or
function. No medical, ergonomic or strength claim is made. The design needs physical testing
and assessment by qualified clinical and engineering professionals before any use on a person.

![Open pose](../assets/previews/pechand-open.png)

Other previews in `assets/previews/`: `pechand-half.png`, `pechand-thumb.png` (0.61.0 thumb, from the palmar side: open, after the swivel at pose 0.58, closed),
`pechand-closed.png`, `pechand-tensioner.png`, `pechand-tensioner-rear.png`, `pechand-wrist-hinge.png`, `pechand-elastic-anchors.png`, `pechand-palm-arch.png`, `pechand-wrist-hinge-top.png`, `pechand-side-level.png`, `pechand-exploded.png`, `pechand-section.png`,
`pechand-print-layout.png`.

---

## 1. Reference architecture and assumptions

**Architecture: wrist-powered, body-powered, tendon-driven.**

- **Assumed anatomy:** partial hand / transcarpal absence, with a mobile wrist and a residual
  palm about `stump_len` (42 mm) long that sits inside the palm shell. The user must be able to
  flex the wrist by about 39.6° for full closure with the default geometry.
- **Deeper palm and palmar plates (0.55.0):** the model assumes the residual palm reaches 5 mm
  below `z_cut` (the limb cavity, which includes the `pad_t` liner, reaches `palm_under` = 8 mm
  below it). The palm is therefore `palm_deep` = `palm_under + palm_cover_t` = 10.4 mm deeper than
  `z_cut` from `palm_cover_start` (12 mm) to the knuckle block (bed plane `z_pb`, 23.15 mm below
  the wrist axis), and two flat TPU plates close its palmar side flush with that underside: the
  removable `palm_cover` over the residual palm and the glued `palm_plate` over the lightening
  pocket. Their top faces lie at the bottom of the limb cavity, so they keep `pad_t` (3 mm) from
  the assumed residual palm. The residual palm (up to 72 mm wide in the model) cannot pass the
  64 mm between the gauntlet's hinge arms, so it goes in from the palmar side: `palm_cover` comes
  off to put the hand on. The plates replace the palmar strap (its slots are omitted where the
  removable plate lies under them). In wrist flexion the residual palm pushes on the palmar side
  of the shell, which is now `palm_cover`: that reaction is carried by its snap lip, not by a
  strap. Whether it holds is a bench-test item; with `palm_cover_start = 0` there is no removable
  plate, the residual palm stays open and the palmar strap returns (section 10, palmar plates).
- **User without a residual hand:** the intended user may have no residual palm at all. The model
  then has two open points. (1) The plates: they close the whole palm in any case.
  (2) The actuation: the palm shell is driven by the residual
  palm pushing it round the wrist axis, so with nothing inside the shell this wrist-powered
  mechanism has no input and the hand does not close. `stump_len` cannot go below 20 mm and the
  model does not provide another way to drive the palm. Whether a given limb can drive it has to
  be assessed on the person; if not, see the next point.
- **Other limb levels:** an elbow-powered device (for a limb with no usable wrist) is a different
  architecture — rigid forearm socket, upper-arm cuff, elbow hinge, longer tendon path. It and
  the transhumeral and shoulder devices are separate variants selected by `arm_style`, with
  their own assumptions in `docs/pechand-variants.md`; they are not obtained by re-parameterising
  the wrist-powered device.

**Load path, input to finger flexion**

1. The forearm sits in the gauntlet; the residual palm sits in the palm shell. Both are
   strapped. The two parts pivot on the wrist axis (two printed Ø6 mm snap pins).
2. Five tendons are anchored to sliders in the actuation module on the gauntlet's dorsal deck.
   Each runs forward over the wrist, enters a fairlead hole in the palm's proximal rim, follows
   a closed straight run under the dorsal skin of the palm (there is no palm cover) to an access
   window, dives through the knuckle block and passes on the
   palmar side of each hinge pin to a tie bar in a pocket of the distal phalanx.
3. The tendons cross the wrist about 26 mm dorsal of the hinge axis. Flexing the wrist
   lengthens that span, which pulls the tendons and flexes both joints of every digit.
4. A dorsal elastic cord per digit, anchored in the palm and the distal phalanx, extends the
   digit when the wrist returns.

**Tendon travel estimate** (echoed by the model on every run; default configuration):

| Digit | Base joint travel | Middle joint travel | Tendon travel required |
|---|---|---|---|
| Index | 80° | 85° | 16.4 mm |
| Middle | 80° | 85° | 16.5 mm |
| Ring | 80° | 85° | 16.4 mm |
| Little | 80° | 85° | 16.2 mm |
| Thumb | swivel 94°, then base joint 84° | 10° | 18.7 mm (swivel 10.4 mm) |

Wrist travel available at 48° flexion: 19.5 mm. Wrist flexion needed for full closure (the thumb's 18.7 mm): 45.7°.

**Rest posture and grip** (geometric, from the model; not a measured grip):

- The extension stops hold the hand slightly cupped: knuckles 12° flexed (`mcp_rest_flex`),
  finger middle joints 18° (`pip_rest_flex`), thumb tip joint 10° (`thumb_ip_rest_flex`).
  The joint travel above is added to these angles.
- The knuckle axis sits 5 mm below the wrist axis, so the palmar flats of the open fingers lie
  within about 1.5 mm of the palm's underside (one near-flat palmar surface, as on the Phoenix
  Hand palm). The back of the hand keeps its height over the limb and then drops to the
  knuckles over a 24 mm ramp (`knuckle_ramp_len`, `palm_back_z`). The cost: at full closure
  the fingertips now stop 14–21 mm short of the palm underside (was 6–13 mm).
- **Two-motion thumb (0.61.0; base moved towards the wrist in 0.61.1).** At rest the thumb lies
  straight beside the palm, pointing distally and tilted 38° below the palm plane (`thumb_pitch`).
  Its base joint is at 58 mm from the wrist axis, about two thirds of the way to the index
  knuckle (90 mm), and its tip reaches 100 mm, along the index's proximal phalanx (the index's
  middle joint is at 131 mm). In 0.61.0 the base joint sat at the knuckles (92 mm) and the tip
  reached 142 mm. It closes in two motions, one
  after the other, driven by its one tendon:
  1. **Swivel:** the part `thumb_swivel` turns about a pin normal to the palm
     (`thumb_pos_x` 38 mm, `thumb_pos_z` −13.5 mm, `thumb_standoff` 10 mm off the radial wall)
     until the thumb points radially, against a stop after `thumb_swing_max` 94°.
  2. **Fold:** the thumb then flexes over the palm about its base joint, at the end of the
     20 mm swivel link (`thumb_link_len`), whose axis is then roughly parallel to the fingers:
     84° at the base joint (`thumb_mcp_flex_max`) and 10° at the tip joint (`thumb_ip_flex_max`).

  `thumb_seq` (0.58) is the share of the closing stroke given to the swivel in the model's pose
  (the views and checks). In the hand the order comes from the lever arms: one return elastic
  serves both motions, and the tendon turns the swivel at a lower pull than it folds the thumb
  (ratio `sw_seq_ratio` 0.58, asserted below 1). So the swivel moves first when closing and
  returns last when opening. Friction and elastic preload are not in this estimate.
- **Task: a ring with the little finger.** The values come from a search for a thumb that,
  with the little finger, forms a ring under the palm, closed or open as a C, so that an
  object passing through it is held (`tmp/thumb-05/search09.py`; geometric model). In the
  search each digit closes at its own pace: the thumb pad comes to 51 mm from the little-finger
  pad, 29 mm below the palm plates. The search also requires:
  - the thumb clear of the palm, its own swivel and the closing fingers over the whole stroke;
  - its tendon travel within the wrist stroke;
  - the swivel's palm tongue above the bed plane.

  The geometric ball test (65 and 97 mm balls in front of the palm, thumb pad opposite the
  fingertips) passes. The upright-glass test of 0.60.0 is no longer the target: it does not
  pass.

  0.61.1 leaves the search result: the swivel pin moves from 72 to 38 mm (`thumb_pos_x`) and the
  phalanges shorten from 36 and 32 mm to 32 and 28 mm (`thumb_prox_len`, `thumb_dist_len`), so
  that the thumb no longer starts at the finger knuckles. The search was not re-run with these
  values. With every digit at the same pose, as in the model, the thumb pad comes closest to the
  little-finger pad at pose 1, 63.2 mm apart (echoed; 55.8 mm in 0.61.0).
- **Pinch is not a target.** Thumb pad to index pad is 67.3 mm open and 90.1 mm at half
  closure; the pads come closest at pose 1, 26.7 mm apart. The interference view still leaves
  the thumb/index pair out above pose 0.5. Checked separately with every digit at the same pose,
  the thumb is clear of all four fingers at every pose checked (0 to 1; in 0.61.0 its distal
  phalanx pressed into the side of the closed index at pose 1).

Simplifying assumptions: at each joint the tendon is a straight chord between the end of the
closed bore in the proximal part and the start of the bore in the distal part; across the
wrist it is a straight line from fairlead to module. Friction, stretch, knot settling, wrap
around surfaces and elastic preload are ignored. All tendons are pulled by the same amount, so
digits that need less travel (thumb, little) reach their stops first; there is no
differential. The per-tendon sliders only set initial slack.

**Joints and stops.** Each joint is a three-knuckle hinge: the proximal part carries one
central knuckle, the distal part two ears. The ears have a square dorsal heel that meets the
proximal shoulder (extension stop, 0°) and a palmar flat that meets a chin left on the proximal
part by the swept clearance cut (flexion stop after `*_flex_max` of travel). Because every swept
surface carries `joint_gap`, each stop engages about 3° beyond its nominal angle.

**Thumb swivel.** The palm carries a tongue at the swivel pin; `thumb_swivel` has a fork
(ears above and below the tongue, 19 mm high, boss radius 7.5 mm) and, at the end of its link,
the tongue of the thumb's base joint. The stops come from the swept cuts, as at every other
joint: extension against the palm's shoulder, the swing limited to `thumb_swing_max` by the
fork's heel.

The thumb tendon runs as follows:
- it leaves the base joint through the swivel;
- it runs back along an open groove on the radial face of the link, in the lower fork plate;
- it wraps the proximal side of the boss (lever arm 6.5 mm, `sw_rg`);
- it reaches a guide on the palm, from which a rib on the outside of the radial wall
  (`thumb_rib()`, wall `thumb_rib_wall` 1.6 mm round the bore, route `thumb_route()`) takes it
  to the dorsal run.

Towards the stop the tendon leaves the boss; its lever arm there is 5.0 mm (`sw_arm`,
asserted ≥ 2 mm at rest and at the stop). The swivel adds 10.4 mm to the thumb's tendon
travel.

The single return elastic runs:
- from the thumb's distal phalanx over the base joint;
- along a groove on the link's dorsal face;
- to a knot post on the radial wall above the link (`sw_post()`).

Its turning moment returns the swivel at rest and at the stop (lever arms 6.5 and 2.1 mm,
`sw_el_arm`, asserted ≥ 1 mm).

The swivel's palm tongue is blended into the radial palm wall by a tapered mound that runs
back towards the wrist lug (derived `thenar_len`, `thenar_r0`, `thenar_z0`). This is a styling
blend; whether it stiffens the thumb root has not been analysed or tested.

**Coordinates.** Origin on the wrist axis; +X distal, +Y radial (thumb side of a right hand),
+Z dorsal. Every joint axis is the local Y axis of its joint frame; flexion is a positive
rotation about +Y. A left hand is the mirror image (`side = "left"`).

---

## 2. Code

`openscad/pechand.scad` — about 2900 lines, native OpenSCAD only (polyhedron lofts through
superelliptical rings, 2D hinge profiles, local hulls). No `include`, `use`, `import`,
`text()` or `minkowski()`.

Views (`view`): `assembled`, `exploded`, `section`, `print_layout`, `part`, `interference`, `none`
(nothing is drawn; the assertions and echoes still run). `layout_plate` shows one plate of the print
layout alone at the origin (0 hand, 1 arm shell and drive, 2 pads and pins, 3 forearm part and,
in the shoulder variant, its tray, 4 shoulder cap; in the shoulder variant plate 1 also holds the upper arm's lid and the coupon moves to plate 2); the parts in the print layout carry the colours of the assembled view.
`pose` runs from 0 (open) to 1 (all joints at their flexion stops, wrist at the angle that
delivers the required travel). `quality` is `preview` or `export`. Tendons, elastics and pins
are drawn only in the `assembled` view when `show_aids` is true.

---

## 3. Parameters

All user-facing parameters are in Customizer sections 1–12 at the top of the file. Everything
under "DERIVED DIMENSIONS" is a formula and must not be edited. Hardware, clearances and
minimum structural sizes (sections 7–9) do not change with hand size.

Ranges are the Customizer slider limits; `assert()` checks the relationships between values.
Three configurations were exported and checked (see section 11): the default, a smaller hand
(palm 78 × 68 mm) and a larger hand (palm 105 × 96 mm).

| Parameter | Default | Range | Unit | Notes |
|---|---|---|---|---|
| `side` | right | right / left | – | mirror |
| `palm_len` | 90 | 70–120 | mm | wrist axis to index/middle knuckle axis |
| `palm_width` | 72 | 60–110 | mm | must exceed finger widths + gaps |
| `palm_thick` | 16 | 12–40 | mm | at the knuckle block; with `mcp_axis_z` it sets how flush the finger flats are with the palm underside |
| `palm_exp` | 3.0 | 2–5 | – | section squareness (curvature) |
| `palm_arch_angle` | 3 | 0–15 | deg | roll of ring/little knuckle axis |
| `knuckle_sweep_angle` | 4 | 0–15 | deg | sweep-back of ring/little axis |
| `mcp_axis_z` | −5 | −12–16 | mm | knuckle axis above wrist axis |
| `knuckle_ramp_len` | 24 | 10–40 | mm | dorsal ramp from the back of the hand down to the knuckles; must start distal of the dorsal tendon runs |
| `palm_back_z` | 13 | 5–30 | mm | height of the back of the hand where the ramp starts |
| `knuckle_round` | 2.5 | 0–3.5 | mm | round-over of the palm's top edge above the knuckles; shortens the extension stop face |
| `stump_len` | 42 | 20–70 | mm | sets cavity depth with `pad_t` |
| `palm_cover_start` | 12 | 0, or 10.5 … `stump_len + pad_t` | mm | proximal edge of the palm cover from the wrist axis; 12 = the removable plate covers the residual palm from here to the end of the limb cavity (no palmar strap slots); 0 = no removable plate: the residual palm stays open, the palmar strap slots return and the `palm_cover` part is empty (export it only with a start above 0) |
| `finger_prox_len` | 42, 46, 43, 34 | ≥ 2.6 × thickness/2 | mm | index, middle, ring, little |
| `finger_dist_len` | 40, 44, 41, 32 | ≥ 3.4 × thickness/2 | mm | middle joint to tip |
| `finger_width` | 17, 18, 17, 15 | ≥ 14 | mm | at the knuckle |
| `finger_thick` | 14, 14.5, 14, 13 | ≥ 12.5 | mm | at the knuckle |
| `finger_gap` | 1.5 | 0.8–4 | mm | spacing at the knuckles |
| `finger_taper` | 0.72 | 0.5–1 | – | tip width / knuckle width |
| `finger_tip_thick` | 0.55 | 0.3–1 | – | tip height ratio |
| `thumb_prox_len`, `thumb_dist_len` | 32, 28 | 24–50, 20–45 | mm | |
| `thumb_width`, `thumb_thick` | 19, 15 | 14–26, 12–20 | mm | |
| `thumb_pos_x` | 38 | 20–90; between the wrist lug + 20 and `palm_len` − 7.5 (swivel boss radius) | mm | swivel pin, from the wrist axis |
| `thumb_pos_z`, `thumb_standoff` | −13.5, 10 | −16–12 (the swivel's palm tongue at least 1.6 mm above the bed plane), 4–18 (≥ swivel boss radius + 2) | mm | swivel pin height and its stand-off from the radial wall |
| `thumb_link_len` | 20 | 14–30 (≥ boss radius + `joint_gap` + thumb joint radius + 2) | mm | swivel pin to the thumb's base joint |
| `thumb_swing_max`, `thumb_pitch` | 94, 38 | 45–100 (the tendon must still turn the swivel at the stop), −10–45 | deg | motion 1: swing to the stop; tilt of the thumb below the palm plane at its base joint |
| `thumb_seq` | 0.58 | 0.1–0.7 | – | share of the model's closing stroke given to the swivel (views and checks) |
| `mcp_rest_flex`, `pip_rest_flex`, `thumb_ip_rest_flex` | 12, 18, 10 | 0–30, 0–35, 0–60 | deg | flexion at the extension stop |
| `mcp_flex_max`, `pip_flex_max` | 80, 85 | 40–90 | deg | finger travel from rest |
| `thumb_mcp_flex_max`, `thumb_ip_flex_max` | 84, 10 | 10–150, 10–90 | deg | motion 2: thumb travel from rest |
| `wrist_flex_max` | 48 | 20–70 | deg | must deliver the required travel |
| `wrist_width`, `wrist_thick` | 58, 40 | 40–80, 28–60 | mm | limb at the hinge |
| `forearm_sections` | [12,58,40,2.8], [75,68,52,2.6], [135,80,64,2.5] | ≥ 2 stations | mm | [distance, width, thickness, exponent] |
| `arm_style` | wrist | wrist, elbow, humeral, shoulder | – | Limb-level variant, see `docs/pechand-variants.md` |
| `elbow_dist` | 175 | 150–260 | mm | Elbow variant: wrist position of the hand to the elbow axis (assumed, to be measured) |
| `elbow_width` | 84 | 60–110 | mm | Elbow variant: limb width at the elbow hinge (assumed) |
| `elbow_flex_max` | 60 | 20–110 | deg | Elbow variant: elbow flexion available for actuation (assumed) |
| `upper_sections` | [22,84,70,2.6], [70,90,84,2.5], [120,96,92,2.5] | ≥ 2 stations | mm | Elbow variant: upper-arm sections from the elbow axis (assumed) |
| `elbow_angle` | 0 | 0, 30, 60, 90 | deg | Transhumeral and shoulder variants: angle of the artificial elbow in the assembly and interference views (the lock positions) |
| `carry_angle` | 12 | 0–15 | deg | Shoulder variant: carrying angle — the forearm angles outwards by this much with the elbow straight (elbow axis tilted in the upper-arm shell, whose medial fork plate is a wedge); it vanishes at 90° of flexion. The tilted fork lengthens the upper-arm shell: with `upper_arm_ext` 45 it fits a 220 mm bed up to 13° |
| `upper_arm_ext` | 45 | 0–60 | mm | Shoulder variant: the upper-arm shell is this much longer than `upper_sections` (its sections after the first move proximally), so the 121.5 mm electronics board fits inside (it needs about 45) and the hand hangs lower; the shell must fit `build_volume[0]` (217 mm long at the defaults) |
| `shoulder_shell_t` | 2.4 | 2–`shell_t` | mm | Shoulder variant: wall of the closed forearm housing and upper-arm shell (no limb inside; the outer surface is unchanged). Strength is not assessed |
| `shoulder_cap_ap`, `shoulder_cap_depth` | 180, 147 | 80–200, 120–240 | mm | Shoulder variant: anterior-posterior size of the cap, and its depth from the medial rim to the lateral end (assumed; to be set from measurements). Defaults since 0.49.0: the wings clear five generated MPFB bodies of 1600–1800 mm by at least `pad_t`; the lateral end is flush with the upper-arm shell. The depth is 147 since 0.60.0 (was 130): the new thumb hangs 16.7 mm further towards the trunk; the body check was not redone |
| `shoulder_cap_len` | 65 | 60–140 | mm | Shoulder variant: height of the cap above its floor at the side of the trunk (assumed; to be set from measurements; 90 before 0.49.0). Each millimetre less lifts the arm by one, because the body rests on the top band |
| `shoulder_cap_reach` | 25 | 20–80 | mm | Shoulder variant: how far the top band and the wings reach over the trunk (assumed; to be set from measurements; 45 before 0.49.0: further medially the trunk is deeper and the wings met the generated bodies) |
| `shoulder_slope` | 25 | 0–30 | deg | Shoulder variant: rise of the top band towards the neck, over the trunk only (assumed; to be set from measurements; 15 before 0.49.0, when it also tilted the lateral part) |
| `shoulder_cap_exp` | 2 | 2–4 | – | Shoulder variant: superellipse exponent of the cap's sections and of its lateral end; 2 is elliptic (fixed 2.5 before 0.49.0) |
| `shoulder_wing_drop` | 25 | 0–80 | mm | Shoulder variant: how far the anterior and posterior wings hang below the floor of the cap (assumed; to be set from measurements; 40 before 0.49.0) |
| `drive` | `body` | `body`, `servo` | – | Wrist variant: body-powered tensioner, or the experimental covered servo pod (section 12 of the Customizer; parameters in `docs/pechand-electronics.md`) |
| Servo drive parameters (`servo_count`, `servo_body`, `servo_tab`, `battery_size`, `pcb_size`, `usb_breakout_size`, `usb_vert_size`, `usb_plug_size`, `usb_lead`, button and switch sizes) | see `docs/pechand-electronics.md` | | | Also used by the shoulder variant, whose forearm housing always carries the servo drive (`drive` is ignored there); `servo_input` must be `button` in that variant, and its housing keeps the 74 × 19 mm board envelope of the earlier, pre-layout design (`sf_pcb_size`, derived) |
| `servo_tray_offset` | 46 | 28–60 | mm | Wrist variant with `drive = "servo"`: wrist axis to the distal end of the pod's cavity; the gauntlet is lengthened automatically to carry the pod (a station the size of the last one is added at 187.5 mm, gauntlet 195.5 mm long) |
| `shoulder_flex` | 0 | 0–50 | deg | Shoulder variant: angle of the free shoulder hinge in the assembly and interference views; positive swings the arm forward (since 0.47.0; it swung it backward before) |
| `pad_t` | 3 | 0–6 | mm | liner allowance, radial |
| `shell_t` | 3 | 2–5 | mm | ≥ 4 × nozzle |
| `palm_dorsal_t` | 4.6 | 4–8 | mm | dorsal wall over the limb cavity; houses the closed tendon runs (1.2 mm roof, `run_roof`) |
| `palm_crown` | 4 | 0–`palm_facet_depth` | mm | rise of the arch across the back of the palm at its centre line; 0 = flat facet |
| `edge_round` | 1.5 | 0–3 | mm | height over which the palm facet edges are rounded; the surface next to the edge sits up to a quarter of this below the facet plane |
| `rim_round` | 1.5 | 0–2 | mm | roll-over of the palm's proximal rim; ≤ `shell_t` / 2 |
| `lug_t_ref`, `lug_r_ref`, `arm_t` | 4, 8, 5.5 | – | mm | wrist hinge reinforcement; lug thickness and radius are given at the reference wrist (58 × 40 mm) and follow the wrist size |
| `wrist_pin_d_ref`, `wrist_pin_lip_ref` | 6, 0.6 | 5–8, 0.4–1 | mm | printed wrist pin shank diameter and barb/head overhang **per side**, at the reference wrist |
| `anchor_d` | 5 | 4.5–6 | mm | width of the fingertip anchor pocket = free span of the tie bar; must leave `min_wall` each side on the palmar flat |
| `anchor_bar_w`, `anchor_bar_h` | 2.4, 2 | 2–4, 1.6–3 | mm | tie bar across the fingertip pocket: width along the finger and height; do not scale with hand size |
| `wrist_fit_min`, `wrist_fit_max` | 0.85, 1.2 | 0.75–1, 1–1.4 | – | limits of the factor by which the wrist lugs and the wrist pin follow the wrist size |
| `pin_d_ref` | 3.5 | 2–4 | mm | finger hinge pin diameter at the reference digit size (snap style), or the rod stock diameter (rod style) |
| `pin_fit_min`, `pin_fit_max` | 0.97, 1.15 | 0.9–1, 1–1.3 | – | limits of the factor by which printed finger pins and their snap features follow the digit size |
| `pin_style` | snap | snap, rod | – | printed snap pin in counterbores, or plain rod in a tight hole |
| `snap_lip_ref`, `snap_head_ref`, `snap_barb_ref` | 0.4, 1.0, 1.2 | 0.3–0.8, 0.8–2, 0.8–2 | mm | head/barb overhang **per side**, and axial lengths |
| `pin_flat_ratio` | 0.8 | 0.6–0.9 | – | printed pin thickness across its two flats ÷ `pin_d` |
| `tendon_d`, `tendon_hole_d` | 0.8, 2.0 | – | mm | line and passage |
| `tendon_axis_offset` | 3.8 | 3–6 | mm | tendon below pin axis |
| `elastic_d`, `elastic_w` | 2.0, 2.8 | – | mm | cord and groove |
| `hole_comp` | 0.2 | 0–0.5 | mm | **diametral**, every printed hole |
| `pin_run_clear` | 0.25 | 0.05–0.6 | mm | **diametral**, rotating pin fit |
| `pin_press_allow` | −0.05 | −0.2–0.2 | mm | **diametral**, retaining fit |
| `joint_gap` | 0.35 | 0.2–0.8 | mm | **radial, per side**, swept hinge surfaces |
| `side_gap` | 0.3 | 0.15–0.6 | mm | **per side**, knuckle to ear |
| `slide_clear` | 0.25 | 0.1–0.5 | mm | **per side**, sliders |
| `cover_fit` | 0.2 | 0.05–0.5 | mm | **per side**, covers |
| `act_deck_offset`, `act_len`, `act_width`, `act_pitch` | 30, 42, 48.5, 9 | – | mm | integrated tensioner block (48.1 mm is the minimum width for five sliders) |
| `build_volume` | 220 × 220 × 250 | – | mm | checked by `assert` and by the mesh check |
| `fn_preview`, `fn_export` | 20, 56 | – | – | resolution sets |

Dependencies worth knowing: the palm's wrist end follows `wrist_width`, `wrist_thick`, `pad_t`
and the wall thicknesses; its knuckle end follows `palm_width`, `mcp_axis_z` and the largest
finger thickness. Hinge radius is half the digit thickness. Pin lengths follow digit widths
and are echoed on every run.

---

### Automatic fit and size limits

With `auto_fit = false` (default) every value is used as given and the exports are unchanged.
With `auto_fit = true` the values that are not measurements follow the measured ones. The
scaling rules are geometric assumptions, not anthropometric data.

| What | Rule with `auto_fit = true` |
|---|---|
| `finger_width`, `thumb_width` | Taken as proportions: the four fingers fill `palm_width` less the gaps; a finger that would fall below 14 mm stays at 14 mm |
| `palm_thick` | Multiplied by (thickest digit / 15), never reduced |
| `thumb_pos_x` | Multiplied by `palm_len` / 90 (the assert keeps it between the wrist lug + 20 and `palm_len` − 20) |
| `forearm_sections`, `upper_sections`, `act_deck_offset`, `servo_tray_offset` | Moved proximally by 1.5 × the growth of the wrist lug radius over `lug_r_ref` |
| `shoulder_cap_ap`, `shoulder_cap_depth` | Multiplied by (thickness of the last upper-arm section / 92), never reduced; the depth is limited to the build height |

`stump_len` is a measurement and is never changed; the assert now states the largest value
the palm length allows. The phalanx length check is per digit (proximal ≥ 2.6 × and distal
≥ 3.4 × the digit's own hinge radius), so a short little finger no longer limits the others.

Limits found by running the assertions (`view = "none"`), other values at their defaults:

- Palm width: the assertions pass from 68 mm with `auto_fit`; below that the tendon anchor
  pocket no longer fits the palmar flat of the little finger (`anchor_d`). Passing the
  assertions is not enough: palm 68 × 78 mm (`stump_len = 30`) passes them but its `palm`
  export fails the mesh check (three bodies, not watertight), while 70 × 78, 72 × 82 and
  68 × 90 pass. The cause is not yet found; run `tests/export_parts.sh` for every new size.
- Phalanx length: about 24.5 mm (proximal) and 25.3 mm (distal) at the minimum digit thickness
  of 12.5 mm. The hinge, tendon passage and elastic channel set this; the model does not reach
  child-sized hands.
- Thin wrist: below 48 mm wide the dorsal tendon runs leave the flat facet; below about 34 mm
  thick the wrist gives less tendon travel than the fingers need at `wrist_flex_max = 48`
  (raise `wrist_flex_max` only if the user has that flexion).
- Wide wrist: above about 64 mm wide the first forearm section must move away from the hinge
  (`auto_fit` does it); checked up to 80 mm.
- Servo pod: with the default `forearm_sections` the assertions pass for `drive = "servo"` from
  the same wrist width as the body-powered gauntlet (53 mm; at 52 mm the first forearm section is
  too close to the hinge in both). Only the assertions were run for this (0.50.0).
- Elbow variant: the `forearm` part is one piece, so `elbow_dist` plus the hinge lugs must fit
  `build_volume[0]`; with a 220 mm bed that is about 185 mm. A split forearm part is an open decision.

## 4. Components and export

| Part ID | Qty | Description |
|---|---|---|
| `palm` | 1 | Palm shell, knuckle block, hinge knuckles, swivel tongue and elastic post of the thumb, wrist lugs |
| `palm_cover` | 1 | Removable flat TPU plate under the residual palm, flush with the palm's underside, from `palm_cover_start` to the end of the limb cavity (default 29.6 × 64.0 × 2.4 mm); 20 Ø3 mm ventilation holes; its stepped edge snaps past a lip in the palm mouth onto a 45° seat; off for donning |
| `palm_plate` | 1 | Flat TPU plate over the lightening pocket, flush with the palm's underside (default 15.9 × 57.6 × 2.4 mm), glued to a land round the pocket mouth |
| `gauntlet` | 1 | Forearm shell, hinge arms, integrated tensioner body (slider channels) |
| `forearm` | 1 (elbow variant only) | Forearm shell fixed to the palm by two pins per side, elbow lugs, covered five-bore tendon duct along the crown; in this variant `gauntlet` is the upper-arm cuff and 6 `wrist_pin` are needed |
| `servo_tray`, `servo_cover`, `servo_drum` | 1, 1, and 1 per servo (`drive = "servo"`, wrist variant; `servo_drum` also in the shoulder variant) | Base and cover of the rounded pod (149.5 × 81.9 mm, 28.7 mm above the crown at the defaults; 26.5 mm before the 0.61.0 thumb) for servos, the 121.5 × 21 mm electronics board with its charger module, and the 18650 cell on the gauntlet, with a USB-C port on top (a vertical-mount breakout in a tower under the roof, with a lead-in for one-handed plugging) and a light hole for the status LED; and the stepped tendon drum. The pod is the same for both hands. They replace the five `act_slider` and the `act_cover` (`docs/pechand-electronics.md`) |
| `button_cap` | 1 (`drive = "servo"`, wrist variant) | Printed cap over the pod's tactile switch: an 11.4 mm disc in the bore of the guard ring on the cover's roof (0.3 mm radial gap per side), its top 0.5 mm above the roof and following it, a 14 mm flange under the roof that keeps it in, and a pocket over the switch's actuator; 0.5 mm of free travel before the flange lands on a ledge over the switch (`docs/pechand-electronics.md`, section 8). Sized so that the pad of a fingertip covers it (assumed about 12 mm or wider); no claim is made about how it feels to press |
| `tendon_comb` | 1 (`drive = "servo"`, wrist variant) | Printed comb in the distal nose of the pod (10 × 41.1 mm, 10.9 mm high at the defaults): one slot per tendon, 1.2 mm wide (0.4 mm diametral clearance round a 0.8 mm tendon), open at the top, at the height where the tendon leaves the top of its drum step (the thumb's slot lower), in the order the tendons have at the palm, so they do not cross over the wrist. The tendons are laid in from above before the cover goes on; the cover's two slots close over it with 0.2 mm clearance. Its 1.6 mm plate lies in a recess in the nose of `servo_tray`, and the distal cover screw passes through it. The distal edge of each slot floor is rounded (2 mm radius) where the tendon turns down to the palm. Handed: its slots follow the drums, which change sides on a left hand |
| `tendon_carriage` | 1 (transhumeral variant) | Dovetail slider on the forearm part that holds the five tendon knots and the end of the control cable; replaces the five `act_slider` and the `act_cover` |
| `cable_hanger` | 1 (transhumeral variant) | Plate that joins the control cable to the harness strap |
| `shoulder_cap` | 1 (shoulder variant only) | Saddle over the shoulder: closed lateral cap with a floor and two hinge arms, top band and two wings over the trunk, flat medial rim; 6 `wrist_pin` in this variant |
| `forearm` (shoulder variant) | 1 | Closed housing for the two servos through `forearm_sections` (walls `shoulder_shell_t`), open on the medial side; wrist arms and pins as in the elbow variant; hollow elbow tongue (about 3 mm walls) with the pivot and one lock hole, open into the housing, with a stub on its back face for the sleeve of the servo leads; five tendon bores (`docs/pechand-variants.md`, section 8) |
| `forearm_cover` | 1 (shoulder variant only) | Tray that closes the medial side of the forearm housing and carries the two servos on posts under their tabs, with the drums on their horns; four countersunk M3 screws |
| `upper_cover` | 1 (shoulder variant only) | Lid that closes the medial side of the upper-arm shell and carries the 121.5 × 21 mm electronics board (on edge, copper face to the back wall, in two slot posts), the 18650 cell in two saddles and posts under the button and the main switch; four countersunk M3 screws into the medial webs of the shell |
| `elbow_pin` | 1 (shoulder variant only) | Printed Ø6 mm snap pin through the upper-arm shell's elbow fork and the forearm's tongue; 64.4 mm shank at the default carrying angle |
| `gauntlet` (shoulder variant) | 1 | Upper-arm shell: closed shell with end walls (walls `shoulder_shell_t`), 143 mm long (`upper_arm_ext` added), open on the medial side for `upper_cover`; elbow fork and shoulder lugs; seats for the button (guard ring) and the main switch on the front wall; USB-C opening in the back half of the proximal end wall; light hole for the status LED in the back wall; stub on the back wall for the sleeve of the servo leads |
| `act_slider` | 5 | Tendon tension slider |
| `act_cover` | 1 | Flat lid that slides into the dovetail pocket on top of the tensioner block, flush with it |
| `<digit>_prox` | 1 each | Proximal phalanx; `<digit>` = index, middle, ring, little, thumb |
| `<digit>_dist` | 1 each | Distal phalanx |
| `<digit>_pad` | 1 each | Optional flexible grip pad (print separately in TPU); follows the outline of the palmar flat of the distal phalanx up to the fingertip |
| `<digit>_pin` | 1 each | Printed pin for the middle joint of that digit |
| `thumb_swivel` | 1 | Thumb swivel (motion 1): fork round the palm's swivel tongue, 20 mm link, tongue of the thumb's base joint; tendon groove round its boss. Prints on the underside of the fork (35.0 × 15.0 × 19.0 mm, 4.2 cm³); the base-joint tongue is tilted 38° and its underside overhangs |
| `thumb_swivel_pin` | 1 | Printed pin for the swivel (19 mm across the fork) |
| `thumb_base_pin` | 1 | Printed pin for the thumb's base joint, in the swivel |
| `wrist_pin` | 2 | Printed Ø6 mm snap pin for each wrist pivot |
| `knuckle_pin_r`, `knuckle_pin_u` | 1 each | Printed knuckle pins (index+middle, ring+little) |
| `coupon`, `coupon_lid` | 1 each | Calibration coupon |

Export one part, in print orientation with its bed face on Z = 0:

```bash
tools/bin/openscad --backend Manifold -o exports/palm.stl \
  -D 'view="part"' -D 'part="palm"' -D 'quality="export"' openscad/pechand.scad
```

Export everything and run the checks (set `OPENSCAD=/path/to/openscad` if the pinned wrapper
is not installed; add `-D 'side="left"'` after the output directory for a left hand):

```bash
tests/export_parts.sh exports
```

---

### FreeCAD

`tools/freecad/stl_to_fcstd.py` turns the exported STL files into solids in one FreeCAD
document (`pechand.FCStd`, one object per part ID, print orientation, laid out in rows), and
into one STEP file per part with `PECHAND_STEP=1`:

```bash
tests/export_parts.sh exports
PECHAND_IN=exports PECHAND_OUT=exports/freecad freecadcmd tools/freecad/stl_to_fcstd.py
```

The solids are the triangle meshes sewn into shells with coplanar triangles merged. They are
faceted (the palm has about 16 000 faces), not true curved surfaces, and carry no parameters:
the parametric source stays `pechand.scad`. Run for the default hand with the FreeCAD 27.1
development build (snap, `freecad.cmd`): 32 of 32 parts valid, each volume within 0.1 % of
its mesh, document 15.7 MB. With `PECHAND_STEP=1` all 32 STEP files were written and read back in FreeCAD: one valid
solid each, volume equal to the solid in the document. The files of the default hand are
attached to the GitHub release. Opening the document in the stable FreeCAD release was not checked.

#### Parametric FreeCAD port (in progress)

`tools/freecad/build_parametric.py` builds `pechand-parametric.FCStd`: a FreeCAD document in
which the measurements are variables. A spreadsheet (`Params`) holds the parameters under the
names used in `pechand.scad` (vectors as `<name>_<digit>`, digits 0 to 4) and the derived
values as formulas; sketches, lofts, extrusions and booleans read them through expressions.
Only built-in FreeCAD features are used, so the file needs no macro or add-on: change a cell,
recompute, and the solids follow.

```bash
freecad.cmd tools/freecad/build_parametric.py     # writes exports/freecad/pechand-parametric.FCStd
python3 tools/freecad/check_parametric.py         # compares every part with a fresh OpenSCAD export
```

All 32 parts of the wrist variant are now in the document: the proximal and distal phalanges,
the fingertip pads, the nine printed snap pins, the tensioner slider (one object; five are
printed) and lid, and the calibration coupon with its lid, laid out in rows with the bed face
on Z = 0, the palm, palm cover and palm pad, and, newest, the gauntlet (`drive = "body"`). The full comparison with the OpenSCAD export, including the gauntlet, has no recorded result yet. The figures below come from earlier checks.

Since 0.53.0 the OpenSCAD palm and its palmar closure have changed (since 0.55.0 a deeper palm with
two flat TPU plates, `palm_cover` and `palm_plate`, and no `palm_pad`), so the document's palm, palm
cover and palm pad no longer match the model; the port is to be redone at the end of PEC HAND 2.0. The palm, palm
cover and palm pad (0.48.0) matched OpenSCAD 0.48.0 at the default values: palm volume
−0.68 %, bounding box 0.007 mm, symmetric difference 1.19 %; cover and pad −0.015 % and
0.05 %. The pin holes have the scad diameters on the frame axes, the cover sits in its seat
with the `cover_fit` gap all round, and the five proximal phalanges do not overlap the palm at
rest or at full flexion. **The palm is not robust yet:** of 25 palm cases (palm length, width,
thickness, exponent, crown and facet, knuckle axis and ramp, wrist, thumb, walls, cover start)
14 pass, and 11 fail with booleans that drop a member, offsets that fail or a palm in several
solids (FreeCAD's booleans work with a small tolerance and lose near-coincident faces); 9 of
36 sweep steps fail the same way. `palm_cover_start = 0` does not work for the pad. The thumb
mound and the wrist-lug gussets, which OpenSCAD builds with `hull()`, are approximated: up to
4.4 mm surface deviation on the radial flank. A full build takes about 15 minutes and the first
recompute after opening about 60–80 s. The earlier digit, pin and tensioner cases were not run
again against this document. `pechand.scad` remains the reference.

The check sets cells in the saved file reopened in a fresh FreeCAD process, exports the same
values from OpenSCAD and compares the two solids. Limits: bounding box 0.05 mm, volume 1 %,
symmetric difference 2 % of the volume. Result for 34 cases (lengths, widths, thicknesses,
section exponent, taper, tip thickness, joint limits and rest angles, gaps, pin, snap and anchor
sizes, wrist size), 350 part comparisons: all within the limits; worst volume difference
0.51 %, worst bounding-box difference 0.048 mm (thumb distal phalanx at `finger_exp` 3.2, close
to the limit), worst symmetric difference 0.59 %. The phalanges come out 0.25 to 0.51 % smaller
because each superelliptical section is four cubic Bezier quadrants; the largest surface
deviation, 0.24 mm, is local to the edge of the palmar flat at the fingertip. The pins are
about 0.1 % larger because they are true solids of revolution. Ten sweeps of single parameters
(rest and limit angles, tip thickness, taper, exponent, anchor sizes) left no object in error
and no part without a solid. The slider, lid and coupon parts were checked in 16 further cases
(26 comparisons): worst volume difference 0.07 %, bounding box equal. A default pass over all
28 parts is within the limits.

Only the parts that read a changed cell are recomputed: about 0.06 s for a tensioner value,
1.7 s for one digit's length, 7.6 s for `finger_exp` (15 parts). The first recompute after
opening the file takes about 9.4 s.

Known differences from `pechand.scad`: right hand only, `pin_style = "snap"` only, no
`auto_fit`, and no equivalent of the `assert()` checks, so the spreadsheet accepts values that
the OpenSCAD file rejects. The joint cuts are closed-form profiles instead of the stepped
sweeps. The document was written and checked with a FreeCAD 27.1 development build from the
command line; opening it in the graphical interface and in the stable release was not checked.

## 5. Bill of materials

Printed: the parts in section 4 (5 sliders; pads optional).

Purchased (default configuration; lengths are echoed by the model):

| Item | Qty | Use |
|---|---|---|
| *Only with `pin_style = "rod"` (set `pin_d_ref` to the stock, e.g. 3):* Ø3 mm stainless rod or dowel, about 36.5 mm and 33.5 mm | 1 each | Knuckle rods (index+middle, ring+little) |
| *Rod style only:* Ø3 mm rod, about 14.6 / 15.4 / 14.6 / 12.8 / 16.2 mm | 1 each | Middle joints (index … thumb) |
| *Rod style only:* Ø3 mm rod, 19 mm | 2 | Thumb swivel and thumb base joint |
| M3 × 30 screw + M3 hex nut | 5 | Tension adjusters |
| Braided polyethylene line, about 0.8 mm | 5 × 400 mm | Tendons |
| Round elastic cord, 2 mm | 5 × 150 mm | Return |
| Hook-and-loop strap, 20 mm wide | 2 (3 with `palm_cover_start = 0`) | Two on the gauntlet; one on the palm only when the residual palm is left open (with the default plates, `palm_cover` closes the palm instead) |
| Closed-cell foam, 3 mm | as needed | Liner (`pad_t`) |
| Flexible adhesive | – | `palm_plate` to the palm, and the optional TPU grip pads on the digits. Assumed, to be checked on the bench (no strength claim): a flexible cyanoacrylate with a polyolefin primer, or a flexible MS-polymer or polyurethane adhesive, for TPU on PETG or PLA |

---

## 6. Assembly and tendon threading

A visual step-by-step guide for the four variants is in
[`pechand-assembly.md`](pechand-assembly.md). The servo pod (`drive = "servo"`) is assembled as
described in `docs/pechand-electronics.md`, section 8: the `button_cap` goes into the bore of
the guard ring from inside the cover, flange last, before the button is fixed in its seat
under the ledge; once the button is in, the cap cannot come out. The `tendon_comb` goes into
its recess in the nose of the base before the tendons are knotted to the drums; each tendon is
laid into its own slot from above, and the cover closes over the comb.

Pin insertion directions and fastener access:

With the default `pin_style = "snap"` all eight hinge pins are printed. Each has a head at one
end and a split, barbed tip at the other; both sit in counterbores in the outer ear faces, so
nothing stands proud. All pin holes are a running fit and the pin is held axially only. The
idea follows the snap pins of the e-NABLE Phoenix Hand; the geometry is this project's own.

- **Knuckle pins** push in along the knuckle axis from the outer side of the hand: the
  index+middle pin from the radial side, the ring+little pin from the ulnar side, until the
  barb clicks into the seat on the far finger.
- **Middle-joint pins** push in from either side of the finger.
- **Thumb swivel pin** goes in from either side through the fork and the palm's swivel tongue (snap seats at both ends).
- **Thumb base pin** goes in from either side of the thumb's base joint on the swivel.
- **Removal:** squeeze the two legs of the tip together and push the pin back. The knuckle
  tips face each other across the 1.5 mm gap between middle and ring finger, and the thumb
  tip faces the palm relief, so there the pin may have to be cut or drilled out. Print spares.
- With `pin_style = "rod"` the pins are plain rod: a retaining fit in the central knuckle
  and a running fit in the ears, pushed out with a punch.
- **Wrist pins** go in from outside each palm lug, through the gauntlet arm that lies inside it,
  until the barbs click into the counterbore on the inner face of the arm. To remove one, squeeze
  the two barbed legs together from inside the gauntlet arm and push it out.
- The **tensioner lid** has no fasteners: it slides in from the rear between the two guides on top of
  the block until it meets the front stop and its detent drops behind the proximal wall. Push it
  back out with a fingernail in the groove.

Sequence:

1. Print and use the calibration coupon (section 8); set the clearances; print the parts.
2. Remove supports. Clear every tendon passage with a Ø1.8–2 mm drill or wire and check that
   line runs freely.
3. (No inserts: the design no longer uses heat-set inserts.)
4. Join each distal phalanx to its proximal phalanx with a middle-joint pin. Check free travel
   between the stops.
5. Fit the fingers to the palm with the two knuckle rods. Pin the thumb to the swivel, then the swivel to the palm's swivel tongue.
6. Elastic: knot one end and seat the knot in the palm's dorsal pocket behind the knuckle. Lay the
   cord over the knuckle, pull it through the covered channel of the proximal phalanx with a wire
   hook, lay it over the middle joint, thread it through the short tunnel in the distal phalanx
   and knot it in the dorsal pocket beyond the tunnel with light preload. Repeat for each finger.
   Thumb: knot one end on top of the post on the palm's radial wall, pass the cord down through
   the post, along the groove on the swivel link's dorsal face and over the thumb's base joint,
   then on as for a finger. Its preload sets both returns (swivel and fold).
7. Tendon, for each digit: feed the line into the fairlead hole at the palm's proximal rim and
   push it along the closed straight run (about 45 mm) until it shows in the round access window
   on the back of the hand. Pick it up there with tweezers, turn it down into the passage through
   the knuckle block, out under the knuckle, through
   the proximal phalanx bore, and through the distal phalanx bore into the palmar anchor pocket
   (a slot 8.4 × 5 mm with a printed tie bar across its middle). Pull the end out through the
   opening on the joint side of the bar, pass it back in through the opening on the tip side,
   over the bar and out again, and tie it to the standing part (two half hitches or similar).
   Trim the end and tuck the knot into the pocket; the turn under the bar lies in a 1.4 mm
   recess, below the grip pad. Under each knuckle the
   slot is only 1.4 mm wide at the palmar face; steer the line into the next bore through that
   slot with a wire hook or a needle. Thumb: from the access window the passage runs down the rib
   on the outside of the radial wall to a guide beside the swivel. From there lay the line round
   the proximal side of the swivel boss in its groove, along the open groove on the link's radial
   face, and into the bore under the thumb's base joint.
8. (The dorsal runs are closed and the access windows stay open; nothing covers them.)
9. Put the gauntlet arms inside the palm lugs and join them with the two printed wrist pins.
   Glue `palm_plate` into the pocket mouth after the tendons are threaded and checked (the
   pocket is closed afterwards): adhesive on the land round the mouth, plate pressed up until
   its outer face is flush with the palm's underside; 0.2 mm per side is left at its edge for
   squeezed-out adhesive. Fit `palm_cover` from the palmar side: press it up until its stepped
   edge snaps past the lip along the side walls and both crossbars and sits on the seat. To
   remove it, lift one side edge past the lip.
10. Pass each tendon through its hole in the distal wall of the tensioner and pull the end
    back out through the lip-free window at the proximal end of its channel. Put an M3 nut in
    each slider, drop the tendon into the slider slot and knot it in the slider pocket. Drop
    the slider into the window and slide it forward under the lips. Fairlead and slider order from the radial side: index, thumb, middle, ring,
    little.
11. Fit the M3 × 30 adjusters through the proximal wall into the slider nuts.
12. With the wrist straight, turn each adjuster until its tendon is just taut and the digit
    stays against its extension stop. Adjustment range is 19.5 mm per slider.
13. Slide the tensioner lid in from the rear until it stops. The adjuster heads stay exposed, so
    the lid can stay on while they are turned.
14. Bond the TPU pads to the palmar flats if used. Fit straps and liner.
15. Putting the hand on (default plates): take `palm_cover` off, put the forearm in the gauntlet
    and the residual palm, with its liner, into the palm shell from the palmar side (it cannot
    pass between the gauntlet's hinge arms), strap the gauntlet, then snap `palm_cover` back on
    under the residual palm. Taking it off is the reverse; `palm_plate` stays glued. With
    `palm_cover_start = 0` the palm is strapped instead.

Maintenance access: tendons are replaced through the dorsal access windows, with the tensioner lid slid out;
elastics are fully exposed; every pin can be pushed out; each printed part can be reprinted
on its own.

---

### Transhumeral variant: carriage, control cable and harness

Purchased for this variant, in addition to the hand's own items and instead of the five M3
adjusters: one Bowden cable (inner cable up to 1.6 mm with a soldered or crimped end of about
4 mm, housing of 5 mm outer diameter, about 600 mm), one M3 × 20 screw with nut or a 3 mm
pin for the elbow, and 25 mm webbing with buckles for the harness.

1. Thread the five tendons through the forearm duct. Drop `tendon_carriage` into the entry
   pocket at the proximal end of the track, pass each tendon through its hole and knot it in
   the pocket on the proximal face with the hand open and the carriage at the distal end of
   the track.
2. Pass the inner cable through the housing stop on the forearm part and drop it into the
   slot of the carriage, with the cable end seated on the distal face.
3. Seat the housing in the stop, lead it across the back of the elbow with enough slack for
   90° of flexion, and through the guide on the upper-arm shell.
4. Fix the free end of the inner cable in `cable_hanger` and the hanger on the control strap.
5. Set the elbow with the M3 screw or pin through the hole for the wanted angle.

The harness is not part of the model. The arrangement assumed is the usual one for
body-powered arms: a strap loop around the opposite shoulder, crossing on the back, with a
control strap from the cross to the `cable_hanger`, so that rounding the shoulders or
reaching forward pulls the cable. Which movement gives 16.5 mm of cable travel with acceptable force
for a given person has to be found at fitting.

### Shoulder variant: forearm housing, upper arm, elbow and cap

Purchased for this variant, in addition to the hand's own items: the servo drive of the wrist
variant (two micro servos, the 121.5 × 21 mm electronics board with its charger module and
USB-C breakout, one 18650 cell, a 6 × 6 mm tactile switch, a slide switch;
`docs/pechand-electronics.md`), eight countersunk M3 × 10 screws (four for the forearm tray,
four for the upper arm's lid), one M3 × 80 screw with nut or a 3 mm rod for the elbow lock, a
braided or spiral sleeve of about 7 mm outer diameter and 80 mm length for the servo leads
across the elbow, a right-angle USB-C cable for charging, and 25 mm webbing with buckles for
the chest strap through the cap. No M3 adjusters, Bowden cable or cable hanger.

1. Fix the forearm part to the palm with the two wrist pins and the two lock pins, as in the
   elbow variant.
2. On the forearm tray: stand the two servos on it, tabs on their posts, and screw them with
   their own screws; fit the drums on the horns with the servos at the open end of their stroke.
3. Thread each tendon from the palm fairlead through its bore in the distal end wall of the
   forearm part and tie it to its drum (index and thumb on the distal drum, front side; middle,
   ring and little on the proximal drum, back side), each just taut with the hand open.
4. Lead the two servo leads through the hollow elbow tongue and out through its stub, close the
   tray onto the forearm part and fix it with four screws.
5. Slide the fork of the upper-arm shell over the tongue, push the elbow pin in from the
   lateral face, and set the elbow with the M3 screw through the lock holes for 0°, 30°, 60° or
   90°.
6. Put the main switch and the button into their seats on the front wall of the upper-arm
   shell, lever and actuator through the wall. On its lid: stand the electronics board in its
   two slot posts, turned over with its copper face to the back wall and its USB-C end at the
   proximal end; lay the cell in its saddles. Pass the servo leads in the sleeve from the
   tongue's stub to the stub on the upper arm's back wall, leaving the slack the elbow needs
   (the stubs move about 18 mm apart between 0° and 90°), and plug the servos, the cell, the
   switch and the button into the board. Close the lid, the board's end going into the groove
   of the proximal end wall and the breakout into the USB-C opening, and fix it with four screws.
7. Join the cap's arms to the shoulder lugs with a wrist pin from outside each lug.

The directions in which the two servos close the hand are opposite (their drums wind on
opposite sides); the open and closed pulse widths in `firmware/pechand_wrist/config.h` are set
on the bench as for the pod. The USB-C opening is in the proximal end wall of the upper arm,
under the cap: a right-angle plug goes in from above, at any elbow angle.

---

## 7. Printing

Design assumptions, not validated settings: FDM, 0.4 mm nozzle, 0.2 mm layers,
220 × 220 × 250 mm build volume. All parts export in the orientation below.

| Part | Orientation / bed contact | Supports | Material (bench) | Proposed slicer settings |
|---|---|---|---|---|
| `palm_cover`, `palm_plate` | Outer (palmar) face down, flat | None | TPU 95A (PLA or PETG is the builder's option: a rigid `palm_cover` cannot snap past the lip by deforming; it then needs the lip filed off or `cover_lip` set to `cover_fit` and is held by adhesive tape or friction, which is untested) | 100 % (2.4 mm), slow (20–30 mm/s), retraction low |
| `palm` | Palmar rim and knuckle block down (flat cut plane, `z_pb`) | Cavity roof and lightening pocket roof; under the four hinge knuckles and the thumb base; since 0.55.0 also under the wrist lugs (about 10 mm above the bed, about 80 mm²) and under the glue land round the pocket mouth (2.4 mm above the bed). All reachable from the open palmar side. | PETG | 4 perimeters, 5 top/bottom, 30–40 % gyroid |
| `gauntlet` | Open rim down (two rim strips and arm undersides); use a brim | Inside the crown of the arch; reachable from both ends and below | PETG | 4 perimeters, 25–30 % |
| `forearm` | Open rim down, as the gauntlet; use a brim; 209 mm long at the defaults (shoulder variant: 211 mm), close to a 220 mm bed | Inside the crown of the arch; shoulder variant: also the roof of the hollow elbow tongue (a bridge) | PETG | as gauntlet |
| `forearm_cover`, `upper_cover` | Outer (medial) face down, flat | None | PETG | as gauntlet |
| `elbow_pin` | Lying on one of its two flats, as the other pins | None | PETG | as the pins |
| `gauntlet` (shoulder variant: upper-arm shell) | Bed face down: the medial elbow plate, the medial shoulder lug and the two rim strips; 217 × 112 × 71 mm at the defaults, close to a 220 mm bed | Under the lateral elbow plate and the lateral shoulder lug, inside the crown, and under the roofs of the button and switch seats | PETG | as gauntlet |
| `servo_tray` | Upside down on the split plane | Inside the cavity | PETG | as gauntlet |
| `servo_cover` | Split plane down | Inside the cavity | PETG | as gauntlet |
| `servo_drum` | Horn face down | None | PETG | 100 % |
| `button_cap` | Underside of the flange down (14 mm disc, 3.5 mm high) | None (the 4.2 mm pocket ceiling is bridged) | PETG | 100 % |
| `tendon_comb` | Plate down | None (slots open at the top) | PETG | 100 % |
| `tendon_carriage` | Wide face down | None | PETG | 100 % |
| `cable_hanger` | Flat | None | PETG | 100 % |
| `shoulder_cap` | Medial rim down (flat C-shaped rim); 113 × 180 × 147 mm at the defaults | Under the medial hinge arm and the floor edge, and inside the lateral end | PETG | as gauntlet |
| `<digit>_prox`, `<digit>_dist` | Palmar flat down | None expected (3 mm horizontal pin holes; 2 mm bores) | PETG | 4 perimeters, 40 % or solid |
| `act_slider` | Nut slot up | None | PETG | 100 % |
| `act_cover` | Top face down (detent up) | None | PETG or PLA | 100 % (1.5 mm plate) |
| `<digit>_pad` | Flat | None | TPU 95A | 100 %, slow |
| `*_pin` (8 finger pins and 2 `wrist_pin`) | Lying on one of the two flats, axis along the bed, so layers run along the pin | None | PETG (tougher legs than PLA expected; a bench-test item) | 100 % (perimeters only at this size), slow, brim if they lift |
| `coupon`, `coupon_lid` | As exported | None | Same as the parts it calibrates | Same as phalanges |

Layer direction: in every load-bearing part the layers lie in the plane of the hinge ears and
arms, so pin loads and finger bending act along the layers rather than peeling them apart.
The gauntlet arms and palm lugs are printed flat for the same reason.

CAD walls versus slicer settings: CAD thicknesses (`shell_t` 3 mm, ear thickness ≥ 1.2 mm,
passage skins ≥ 0.8 mm) are geometry; perimeters and infill are chosen in the slicer. With a
0.4 mm nozzle, 4 perimeters make walls up to 3.2 mm solid, so `shell_t` walls, hinge ears and
knuckles print as solid plastic and the material around pin holes and tendon bores is
perimeter loops rather than infill. Raise perimeters, not infill, if hinge roots look sparse
in the slicer preview.

Materials: PETG is the suggested starting point for bench parts (tougher and less brittle
than PLA, tolerates snap loads at ears better; strings more and holes run tighter). PLA is
acceptable for the coupon and first fit checks (accurate, stiff, but brittle and it softens
in a hot car). Nylon or PA-CF would suit hinges but needs a dry, enclosed printer. TPU 95A is
only for the grip pads. These are bench-prototype suggestions, not material qualifications.

Wear parts: pins, tendons, elastics, sliders and each phalanx are individually replaceable.

---

## 8. Calibration coupon

Print `coupon` and `coupon_lid` first, in the same material and settings as the hand.

1. **Pin holes.** Five horizontal holes at the nominal pin size, marked by 1–5 notches, with diametral offsets
   of −0.1, 0, +0.1, +0.2, +0.3 mm relative to `pin_d + hole_comp`. Try the pin (a printed `little_pin`, or the rod stock) in each. Snap pins only need the running fit.
   - The hole that holds the pin firmly by hand is the retaining fit: set `pin_press_allow` to
     its offset.
   - The smallest hole in which the pin spins freely is the running fit: set `pin_run_clear`
     to its offset.
   - If no hole is right, shift `hole_comp` and reprint.
2. **Tendon passage.** A level bore with a 45°-class rise to an open groove, at
   `tendon_hole_d`. Thread the line; it should pass without snagging and slide under light
   tension. Increase `tendon_hole_d` if not.
3. **Cover interface.** Hook the lid's bevelled edge under the lip and lower it. It should
   seat flush without force and without rattle; adjust `cover_fit`. Drive a cover screw into
   the pilot hole; adjust `screw_pilot_d` if it strips or binds.

---

## 9. Bench-testing plan

Do these on the bench, off-body, and record the results with the date and the model version.

1. **Joint movement.** Each joint, unloaded, should swing freely between its stops. Measure
   both stop angles; record side play. Recheck after 24 h (moisture, creep).
2. **Tendon friction.** With elastics removed, hang weights on each tendon at the module
   end and record the force needed to start closing each digit; then with elastics fitted.
   Compare against the force the wrist span can deliver.
3. **Travel.** Measure tendon pull for full closure per digit and compare with the estimate
   in section 1. Measure wrist angle at full closure.
4. **Return action.** Release from full closure; every digit should return to its extension
   stop without help. Record elastic preload and length.
5. **Stops and anchors under load.** Pull each tendon to a stated load against the flexion
   stop; inspect ears, knuckle roots, tendon tie bars, knot pockets and the fairlead rim for whitening or
   cracks.
6. **Wear and repeated operation.** Cycle open–close (by hand or with a simple rig) in blocks
   of 1000 cycles. After each block inspect tendon fray at the fairlead and bore mouths, pin
   hole ovalisation, slider and nut movement, and elastic set. Record the cycle count at first
   visible damage.
7. **Grip.** Hold reference objects (cylinder, card, small sphere) and note which digits
   contact first; adjust slider tensions.
8. **Palmar plates (TPU).** Off-body first: snap `palm_cover` in and out by hand and note
   whether it stays in when pushed palmarly at the middle of the plate by a stated load (this is
   the direction the residual palm pushes in wrist flexion). Glue `palm_plate` with the chosen
   adhesive and check the bond after a stated number of flexing cycles. Check that a liner of
   `pad_t` thickness clears the plates, and look at the plate edges and the ventilation holes
   for sharp edges. Any on-body check is for a qualified professional.

---

## 10. Motorisation strategy and limitations

**Mechanical provisions that exist now**

- **Mounting (changed in 0.9.0):** the tensioner body is now part of the gauntlet, sunk 1.5 mm
  into the shell wall, so there is no longer a bolt-on module interface. This departs from the
  brief's interchangeable actuation module: a motorised version needs a different gauntlet
  print (same hinge, same tendon line).
- **Tendon connection:** five tendons arrive at the distal edge of the deck on a 9 mm pitch,
  4.7 mm above the underside of the tensioner block, in the order index, thumb, middle, ring, little from the radial side.
- **Stroke:** at least 16.5 mm per tendon for the default hand (echoed per configuration),
  plus slack take-up.
- **Envelope and enclosure:** the body-powered gauntlet has no enclosure for a motor; the
  tensioner has only a flush lid (`act_cover`). With `drive = "servo"` (since 0.35.0) the
  tensioner is replaced by a covered pod that follows the limb, with two servos, stepped drums,
  the electronics board and an 18650 cell; it is described in `docs/pechand-electronics.md`.
- The body-powered device does not depend on a cover: the sliders are held by the channel lips.

**Not designed yet (motorised module):** force sizing of the servos against measured tendon
forces, a differential between the fingers on one drum, end stops and overload protection
beyond the firmware's pulse limits, cable clips, and the wrist behaviour (a motorised version
would normally lock or decouple the wrist-to-tendon span).

**Additional work a myoelectric system would need beyond mechanics:** electrode or sensor
placement and socket integration, signal conditioning and control software, battery and
electrical safety, fail-safe and release behaviour, user training, and the corresponding
testing and regulatory assessment. None of that is addressed here.

**Known limitations**

- Clearances are starting values for the coupon.
- Support volume, bridging and thin-wall behaviour are not covered by the digital checks (no
  slicer is part of them).
- Two segments per digit (the distal part stands for the middle and distal phalanges).
- No differential between tendons; digits reach their stops at different wrist angles.
- The thumb's swivel position, link and tilt are fixed at print time.
- Grip is described by geometry only (apertures and clearances in section 1). Whether the
  hand holds a given object depends on friction, tendon force and compliance, none of which
  is modelled or tested. The fist closes to within 14–21 mm of the palm. The thumb and the
  little finger form an open ring: with every digit at the same pose their pads come no closer
  than 63.2 mm (0.61.1). Thumb and index pads stay 27 mm apart, so there is no pinch;
  thin and small objects are not held between thumb and index.
- The 0.61.0 thumb is set for a ring with the little finger and for balls in front of the palm
  (geometric tests, no forces or friction). It does not meet the upright-glass cases of 0.60.0.
- The order of the two thumb motions depends on lever arms only: one tendon, one return
  elastic, no latch. The swivel starts at about 0.58 of the tendon pull that starts the fold.
  Friction in the swivel, the elastic's preload and the thumb's own weight are not in this
  estimate; the two motions may overlap. This is a bench-test item. The swivel has no lock:
  a side load on the swung thumb is held by the tendon and the stop only.
- The thumb tendon travel is now the largest (18.7 mm, swivel 10.4 mm). With the wrist drive the
  default needs 45.7° of the 48° wrist flexion for full closure. A smaller wrist range will not
  close the thumb fully: `wrist_flex_max` is checked against it by an assert.
- The thumb tendon lies in open grooves on the swivel (along the link and round the boss); a
  slack tendon can leave them. It turns about 90° round the boss and then runs free to the guide
  on the palm. Friction and wear there are bench-test items.
- The tensioner block with its cover stands about 9 mm above the shell crown and remains a
  visible step on the forearm; only its front comes down on a ramp. The adjuster screw heads and
  their grooves behind the block are exposed and can catch on clothing.
- The finger tendon passages in the palm have one bend each (two straight segments); the thumb
  passage (0.61.0) runs from the guide beside the swivel up the rib outside the radial wall in
  three straight segments, after the turn round the swivel boss. Friction there is unmeasured.
- The fairlead mouths and bore mouths are flared but are still printed plastic edges; tendon
  wear there is expected and is a bench-test item.
- The tendon stands slightly proud of the palmar surface at the joints when flexed
  (bowstringing across the hinge slot).
- The palm cavity is a generic superelliptical shell sized from wrist dimensions and
  `stump_len`; it is not a fitted socket. Skin contact, pressure and suspension are not
  designed.
- Wrist pins (0.11.0): the wrist pivots are printed Ø6 mm snap pins (legs 2.3 mm wide, barbs 0.6 mm) instead of M4 screws. They carry the whole reaction of the tendon pull in shear across the 0.5 mm gap between arm and lug, and nothing clamps the arm to the lug any more, so the arms can spread sideways until the head or the barbs stop them. Shear strength, wear of the running fit and barb retention are bench-test items; this is the most loaded joint in the device. The barbs sit recessed 0.2 mm in counterbores on the inner lug faces, next to the limb; the heads stand 1.5 mm proud of the gauntlet arms. A metal pivot is no longer modelled; if bench tests show the printed pin is not enough, the wrist needs a metal pin or screw again.
- The interference check covers listed neighbouring pairs at fixed poses with all joints
  moving in proportion; it is not a tolerance or collision analysis. The thumb/index pair is
  only checked up to pose 0.5 (a rule from the earlier pinch thumb). With the pair included the
  thumb is clear of the index at every pose since 0.61.1 (in 0.61.0 its tip met the side of the closed index at pose 1, 23.4 mm³). The thumb against the middle, ring and little fingers is
  not in the pair list; the thumb search checked it with capsule models over the whole stroke.
- Printed snap pins are bench-test items: leg strength at insertion, wear, and creep of the barbs are unknown. The legs are 1.25 mm wide by default.
- The small test hand (14 mm little finger) leaves too little ear for the snap-pin counterbore and needs `pin_style = "rod"`.
- The knuckle flexion stop is the palm's distal palmar face; its lowest 3–4 mm is chamfered back to the bed plane, so the stop bears on the upper part of that face only. Its load capacity is a bench-test item.
- With the lowered knuckles the tendon passages bend more sharply inside the knuckle block (they climb about 25 mm to the dorsal grooves); the effect on tendon friction is a bench-test item.
- Edge rounding is partial: lug and hinge-arm rims, the palm's proximal rim and the dorsal facet edges are rounded, but strap-slot edges, the cavity rim and every edge on a print bed face are still sharp and must be deburred by hand. No edge has been assessed for skin safety.
- The extension stop face above each knuckle is now about 4.5 mm high (was about 7 mm) because the palm's top edge is rounded, and the hinge knuckle roots are slimmer. Both are bench-test items.
- The dorsal tendon runs are closed bores about 45 mm long and Ø2.2 mm, printed as near-horizontal holes with a 1.2 mm roof. Whether they print clear, and whether a tendon can be pushed through and fished out at the access window, is a bench-test item. They can only be inspected from the two ends.
- The tendon exits are drawn towards the centre line (they were placed to fit the former cover), so the index and little finger tendons bend sideways by roughly 9 mm inside the knuckle block, on top of the climb to the dorsal runs; friction is a bench-test item.
- The palm height at the wrist end is set by the limb (`wrist_thick` / 2 + `pad_t` + `palm_dorsal_t`), so it cannot be lowered without a thinner liner or wall. The dorsal wall is 4.6 mm with a Ø2.2 mm bore in it, leaving about 1.2 mm above and below each tendon run; a bench-test item.
- Gauntlet: both end rims are rolled over (`rim_round`), and the hinge arms fade into the shell wall over 48 mm (`arm_blend_len`); the distal strap slot now passes through that thicker blend. The long underside rims (bed face), the strap slot edges and the fairing mouth are still square edges.
- Fairing (0.8.0): the tensioner stack was thinned (floor 1.6 to 1.2 mm, cover 2 to 1.4 mm, air gap under the roof 1.5 to 0.8 mm) so the roof sits 13 mm above the deck instead of 16. The section is an arch standing on the shell and clamped at the roof; roof and width come down in one S-curve to a tail rounded in plan. The tensioner is still 50 mm wide (slider pitch cannot go below 8.9 mm), so the hood is still a wide saddle over the forearm. A slim forearm needs `fairing_exp` 3. The thinner floor and cover, the 0.8 mm roof gap, and the two internal screw bosses (printed as 45° teardrops with the fairing standing on its mouth, now 101 mm tall) are bench-test items. The fairing screws now sit in wells about 3 mm deep; the seat is still 2 mm above the mount pad, so the M3 × 8 screws are unchanged. On a slim forearm the hood skirt is wider than the shell and is cut off flat just above the hinge arms.
- Actuation deck (0.8.1): the deck is tilted about 7° to follow the forearm taper, so it stands `deck_raise` (3.7 mm, set by the 5.5 mm heat-set inserts in a 3 mm shell) above the shell crown along its length instead of 9 mm at its distal end. The deck is flat and 50 mm wide on a curved shell, so its side edges still stand higher. The deck is not an electronics volume; electronics space is the bay behind the module. The lower tendon line gives less travel per degree of wrist flexion: 43.4° is now needed for full closure (limit 45°), and the small test hand needs `wrist_flex_max` 50. The fairing mount pad is still level.
- Integrated tensioner (0.9.0): the slider channels are cut into a block that is part of the gauntlet; 2.7 mm of material remain between the channel floors and the limb cavity at the crown. The tensioner top is about 5 mm lower than in 0.8.1. Costs: no interchangeable module; a worn channel or stripped cover pilot means reprinting the gauntlet; the cover is held by self-tapping screws in printed pilots (a bench-test item); the adjuster screw heads run in shallow channels cut about 0.4 mm into the shell crown behind the block. The lower tendon line needs 45.5° of wrist flexion for full closure (`wrist_flex_max` raised to 48; the small test hand needs 51.4°). Whether a user can produce that flexion is not assessed.
- Tensioner without a cover (0.9.1): each slider channel has a 45° retaining lip along both top edges (1.2 mm wide, 0.4 mm land) and the sliders have matching top chamfers, with 0.3 mm of lift play. The lips stop 13 mm short of the proximal end: a slider (with its nut already in) drops in through that window and slides forward. A slider at the proximal end of its adjustment is therefore not held by the lips, only by its screw; 6.5 mm of the 19.5 mm adjustment range is fully under the lips. The tendon now enters through a closed Ø2.2 mm hole in the distal wall. The lips print as overhangs on top of the gauntlet; lip strength, fit and wear are bench-test items. The fairing roof is 11.5 mm above the tensioner underside.
- Tensioner block size (0.9.2): 42 × 48.5 mm. The end walls are 5 mm (they held the cover screws at 7 mm), the outer side walls 2.2 mm, the top edge is rolled over 1.2 mm and the foot spreads 1.5 mm on the shell. The proximal 5 mm wall takes the adjuster screw reaction; a bench-test item. The width is set by five 7.6 mm sliders on a 9 mm pitch and cannot shrink further without thinner sliders.
- Fitted fairing (0.9.4, widened in 0.10.0): the hood is 4.3 mm wider than the tensioner block on each side (`fair_side`: foot, clearance, snap rail and 2 mm wall), 57.1 mm overall, with 0.4 mm of air over the block (`fair_gap`) and a squarer section (`fairing_exp` 3.2) so its walls run close to the block's sides. Its rim follows the shell with the 0.2 mm fit clearance all round (measured on the exported meshes). These clearances are tight for FDM and a bench-test item: if the hood binds, raise `fair_side` or `fair_gap`. The free bay behind the tensioner is correspondingly small.
- Snap-fit fairing (0.10.0): the mount pad, the two heat-set inserts and the two screws are gone. Each side of the tensioner block carries a 30 mm rail (0.9 mm proud, 45° underside); each hood wall carries a bead that overlaps the rail by 0.5 mm with 0.25 mm of play. Fitting or removing the hood spreads each wall by 0.5 mm. Retention force, wall fatigue after repeated removals, and whether the 2 mm PETG walls spring enough are bench-test items; tune `hood_engage`. The hood is 75 mm long and held only over the 30 mm of the rails: its tail rests on the shell but is not latched. The hood tail no longer tapers low, because the adjuster screws (M3 × 30, up to about 19 mm behind the block) sit under it.
- Pins follow the digits (0.12.0): with `pin_style = "snap"` the finger pin diameter, head, barb and tip slot are multiplied by a factor equal to the smallest ratio of any digit's width or thickness to the reference digits (widths 17/18/17/15/19, thicknesses 14/14.5/14/13/15 mm), limited to 0.97–1.15: Ø3.4 to Ø4.0 mm for the default Ø3.5. The lower limit is where the pin legs reach three extrusion widths, so printed pins can shrink by only 3 %; a hand with slimmer digits is limited at 0.97 and then stopped by the ear-thickness assert, and needs rod pins. The tendon line moves out with the pin radius to keep the wall between them, so a larger pin needs more tendon travel: the thick-fingered test hand (factor 1.10) needs 52° of wrist flexion. Clearances, rod pins, the tensioner lips and the fairing snap do not scale: they sit in features whose size does not depend on the hand. Scaling exported STL files in a slicer is not covered by any of this and changes every clearance.
- Wrist follows the limb (0.13.0): the wrist lug radius and thickness and the wrist pin (diameter, head, barbs) are multiplied by the smaller ratio of `wrist_width` or `wrist_thick` to the reference wrist (58 × 40 mm), limited to 0.85–1.2: pin Ø5.1 to Ø7.2 mm, lug radius 6.8 to 9.6 mm. The arm thickness `arm_t`, the 0.5 mm arm gap and the hole clearances do not scale. Larger lugs need the first forearm section further from the wrist axis (the assert states the distance; 22 mm for the thick test hand). Whether a Ø5.1 mm printed pin is enough for a small wrist is a bench-test item, like the default.
- Fixed in 0.13.0: `thumb_prox` left zero-thickness slivers at `thumb_thick` 17.5 (two steps of the swept shoulder cut met on a shared edge). The swept joint cuts are now closed by a 0.02 mm grow-and-shrink; the same class of defect (coincident rims or tangent planes) was removed from the palm lug band and the gauntlet arm blend.
- Tensioner cover and front ramp (0.23.0): the dorsal fairing is removed. `act_cover` is a flat lid (54.1 × 42 mm, 1.6 mm roof and skirts, 4.6 cm³ against 12.4 cm³ for the fairing) that reuses the block's side rails: 0.5 mm bead overlap per side, 0.25 mm play, held lengthwise by four stops that butt against the rail ends. It keeps fingers and clothing out of the slider channels but is open at both ends and is not sealed; snap retention is a bench-test item. The front of the tensioner block now comes down on a diagonal to the distal rim of the gauntlet (about 22 mm from the wrist axis); five open slots through the ramp leave each tendon free from the block face down to the shell, so the tendon exit point used in the travel calculation is unchanged. The ramp ribs between the slots are 6.6 mm wide. Whether the palm's dorsal rim or the tendons touch the ramp in use is checked only by the interference view at five poses.
- No tensioner cover (0.23.1): `act_cover` is removed again, pending a return of the fairing. The slider channels, sliders, nuts and tendon knots are open on the dorsal side, as they were in 0.9.1; fingers, clothing and dirt can reach them.
- Sloped tensioner block (0.24.0): the block is one convex hull from its rounded top down to a foot on the shell that is 8 mm wider on each side (`act_flare`) and 14 mm longer at the rear (`act_tail`), so the sides and the rear come down on a slope instead of vertical walls. Where the shell is narrower than the foot (small hands) the foot is clipped by the shell and the sides stay steeper. The adjuster grooves are now open upwards and cut through the rear slope, leaving 2.5 mm fins between the screw heads (`act_pitch` − `adj_head_d`, asserted ≥ 2 mm); the heads still bear on the block's proximal wall. The top edges of the six front ramp ribs are rounded (`rib_round` 1.5 mm, approximated with three facets), leaving a 3.6 mm flat on each 6.6 mm rib. The side snap rails are removed, so a future fairing needs a new attachment. The gauntlet grows from 61.8 to 66.7 cm³. Fin strength, and whether the fins hinder a screwdriver or catch on clothing, are bench-test items.
- Flush tensioner lid (0.25.0): the block is 1.6 mm taller (`lid_t`) and its top carries a dovetail pocket with two 45° guides, open at the rear and closed 2.5 mm short of the front edge. `act_cover` is a flat lid (38.8 × 44.2 mm, 1.5 mm thick, 2.5 cm³) that slides in from the rear over the adjuster fins, rests on the channel lips and sits 0.1 mm below the block top. Clearance to the guides is 0.25 mm horizontal per side (about 0.18 mm normal to the 45° faces). A 0.35 mm detent under the lid drops into the middle channel behind the proximal wall; the lid has to bow by that amount to pass, and the detent stays 0.05 mm above a fully retracted slider. A nail groove on top helps to push it back out. The guides are 2 mm wide at the top and leave a 1.6 mm wall outside the pocket floor. The lid covers the channels only: the front slots, the tendon exits and the adjuster heads stay open. Sliding fit, detent retention, guide strength and whether the lid rattles are bench-test items. The gauntlet is now 68.3 cm³.
- Level underside (0.26.0): the gauntlet's open rim is no longer set by `gauntlet_wrap` (removed; it was 6 mm below the wrist axis). It now lies in the palm's bed plane (`g_zcut = z_cut`, 12.75 mm below the axis for the default hand), so with the wrist straight the underside of the gauntlet and the palmar face of the palm are level. The side walls are 6.75 mm deeper, so they wrap further round the forearm and the opening underneath is narrower than the widest part of the forearm sections; whether the forearm can still be laid in from below, or has to be slid in from the end, is a bench-test item. The strap slots move down with the rim. The gauntlet grows from 68.3 to 75.5 cm³ and is 53.6 mm tall on the bed.
- Gauntlet arms inside the palm lugs (0.27.0): the wrist hinge stack is reversed. Each gauntlet arm now lies against the limb padding (inner face at `wrist_width`/2 + `pad_t`), in line with the gauntlet shell wall, and the palm lug sits outside it with the same 0.5 mm gap. The palm is cut away between the lug faces over the envelope of an arm from the straight wrist to `wrist_flex_max` + 2° (`arm_swing_r` = lug radius + 1 mm), and each lug is a wedge that leaves the palm side wall and stands 8.5 mm outside it at the pivot. The wrist pins are unchanged in design but go in from outside each palm lug, and their barbs now seat in a counterbore on the inner face of the gauntlet arm; `arm_t` is raised from 4.5 to 5.5 mm so that 3 mm of arm is left behind the counterbore (asserted), which makes the pin 1 mm longer and the hinge 2 mm wider overall (88 mm for the default hand). The pin barbs and the inner faces of the arms face the limb padding. Lug stiffness now that the lug stands off the wall, arm bending, and rubbing of the arms on the liner are bench-test items.
- Thinner palm lugs (0.27.1): `lug_t_ref` is reduced from 6 to 4 mm (3.4 mm for the smallest wrist factor, asserted ≥ 3 mm), since the barb counterbore is no longer in the lug. The lug now stands 6.5 mm outside the palm wall at the pivot, the wrist pin is 2 mm shorter and the hinge is 84 mm wide overall for the default hand. The lug carries the pin over 4 mm of bearing length instead of 6; lug and pin strength are bench-test items.
- Palm flared at the wrist (0.28.0): the palm half-width (`hyp()`) gains a local flare at the wrist end that reaches the outer faces of the lugs and fades out over 40 mm (`wrist_flare_len`), so the lugs lie in the side walls instead of standing off them on wedges. For the default hand the palm is 84 mm wide at the wrist rim against 72 mm at the knuckles. The cavity follows the wall, so beyond the arm pockets there is up to about 7 mm of empty space per side between the limb padding and the palm wall at the wrist; the palm side walls no longer bear on the padding there. The palm drops from 68.5 to 64.3 cm³. Whether the wider wrist end catches on sleeves, and how the limb is located sideways in the palm, are bench-test items.
- Gauntlet closer to the palm (0.28.1): the default first forearm section, where the gauntlet shell starts, moves from 20 to 12 mm proximal of the wrist axis, so the gap between the gauntlet rim and the palm rim with the wrist straight is 19 mm instead of 27. This is possible because the palm lugs now swing outside the gauntlet arms; the check on the first section is now: at least `arm_swing_r` + 2 mm (11 mm) from the axis, and the old lug-swing limit (18.1 mm) only if the shell there is not at least 1 mm narrower than the gap between the lugs. The section dimensions are unchanged, so the model assumes the limb has the same 58 × 40 mm section 12 mm behind the wrist axis; this must be measured on the actual limb. The front ramp of the tensioner block is 8 mm longer. The dorsal rim of the shell is closer to the wrist crease: pressure on the limb in wrist extension is not modelled (the model only flexes) and is a bench-test item.
- Gauntlet flared to the arms (0.28.2): the outer skin of the gauntlet widens sideways at its distal end (`g_wide()`, 2.8 mm per side for the default hand, fading out over `arm_blend_len`) to 0.3 mm outside the outer faces of the hinge arms, so seen from above the arms run straight out of the shell wall. The cavity is unchanged, so the side walls are up to 5.8 mm thick at the distal rim; the crown height and the tensioner deck do not move. The palm lugs pass 0.2 mm outside the widest point of the rim in the model (more where they actually swing, lower on the section); this is covered only by the interference view at five poses. A ridge remains on each side where the flat arm meets the curved wall. The gauntlet is 76.7 cm³.
- Covered elastic channel on the digits (0.29.0, revised in 0.29.1): the elastic groove and knot pockets were open at the top and held the cord and knots only by tension. On each proximal phalanx the groove is now a closed tunnel (2.8 mm wide, 2.3 mm high, under a 1.2 mm skin) along the body between the two joints, about 24 mm long on the index; the groove floor ramps down 0.9 mm into it at both ends and the groove stays open only over the joints. On each distal phalanx a 3 mm long bridge of the same section closes the groove next to the knot pocket, measured from the back of the finger, so the distal knot cannot lift out when the cord is slack; that pocket is about 1 mm deeper than before. The palm is unchanged: its knot pockets behind the knuckles are still open at the top (a proud hoop tried in 0.29.0 was removed), so the palm-end knot is still held only by cord tension, with the cord now captive in the proximal phalanx 9 mm beyond the knuckle axis. The covers span 2.8 mm and print without support. Threading a 2 mm cord through the long tunnels (a wire puller is assumed), cord friction in them, cover strength, and whether the palm knot stays seated are bench-test items.
- Arched back of the palm (0.30.0): the flat dorsal facet is replaced by an arch with the same superelliptical section as the palm sides, as on the gauntlet. `palm_crown` (default 4 mm, at most `palm_facet_depth`) is the rise at the centre line above the old facet plane; 0 restores the flat facet. The arch fades out over the knuckle ramp, so the knuckle block and the elastic pockets are unchanged. The tendon runs, fairleads and the cavity roof stay in the old flat plane, so the dorsal wall is up to 8.6 mm thick at the centre line and the access windows are up to 4 mm deeper. The palm grows from 64.4 to 74.4 cm³ (about 15 %) and is 3.6 mm taller on the bed; its crown at the wrist is 31.6 mm above the wrist axis against 26 mm for the gauntlet. Arching the cavity roof to recover the weight would cut into the tendon runs and was not done.
- Elbow-powered variant (0.31.0, `arm_style = "elbow"`, see `docs/pechand-variants.md`): assumes a
  residual forearm, an elbow with active flexion and no wrist. All limb dimensions are assumed
  defaults, not measurements. At the defaults the digits are fully closed at 24.2° of elbow
  flexion; there is no compliant element, so the elbow cannot flex further without overloading
  the tendons, and the hand cannot stay open with the elbow flexed. The ratio is set by the
  height of the tendon guide above the elbow axis, which cannot go below the limb. The model
  assumes that the dorsal side of the hand faces the posterior side of the elbow (no forearm
  rotation) and that the elbow is a single fixed axis. The wrist is rigid at 0°. The palm keeps
  its unused limb cavity. Interference is checked only up to the elbow angle of full closure.
  The lever arm from the cuff to the hand is much longer than in the wrist-powered device, and
  the printed lugs and pins are not analysed for it.
- Transhumeral variant (0.32.0, `arm_style = "humeral"`): assumes a residual upper arm that can
  carry the upper-arm shell as a socket, and no elbow. The forearm part is empty.
  - Hand: the five tendons end in `tendon_carriage`, which slides in a dovetail track on the
    crown of the forearm part and is pulled by a Bowden control cable. The cable housing stops
    on the forearm part, so the hand does not depend on the elbow angle. Cable stroke for full
    closure is the tendon travel (16.5 mm at the defaults) and the cable carries the sum of the
    five tendon forces, with no mechanical advantage; that force is a bench-test item. There
    are no per-tendon adjusters in this variant: each tendon is set by its knot.
  - Elbow: the printed hinge, positioned by the other hand or by gravity and held by an M3
    screw or 3 mm pin through one of four holes (0°, 30°, 60°, 90°) in a sector on each forearm
    lug and a tab on each shell arm. This is a positioning lock, not an elbow lock that can be
    worked with the prosthesis side; the load a 3 mm pin in printed holes can hold is not
    assessed.
  - The tensioner block is omitted from the upper-arm shell, which carries a guide for the
    cable housing instead.
  - Unchecked: the sliding fit of the carriage (0.25 mm per side) and the 28° dovetail walls,
    the friction of the tendons at the end of the duct, the slack the cable housing needs to
    cross the elbow, the cable seats (5.4 mm housing, 5 mm cable end).
- Shoulder variant (0.32.0, `arm_style = "shoulder"`; turned and motorised in 0.47.0): no
  residual arm; a `shoulder_cap` on a free hinge, an upper-arm shell, an elbow pinned at an
  angle, and a forearm part that houses the servo drive of the wrist variant. With the arm
  hanging the palm faces the body and the thumb points forward: the elbow and shoulder axes
  are the palm frame's Z axis. Details in `docs/pechand-variants.md`, section 8.
  - Since 0.34.0 the cap is a saddle over an assumed shoulder. Lateral of the assumed side of
    the trunk it is a closed cap with a floor that carries the two hinge arms. Medial of it, a
    top band (rising towards the neck by `shoulder_slope`) and an anterior and a posterior wing
    lie over the trunk for `shoulder_cap_reach`, and the wings hang `shoulder_wing_drop` below
    the floor. The trunk passes through the open underside. Strap slots are in both wings.
  - Since 0.47.0 the side of the trunk is placed 3 mm medial of the fingertips of the open
    hand, the most medial point of the hanging arm, so the hand clears the hip; the arm then
    hangs about 46 mm off the chest (34 mm before the 0.60.0 thumb, 52 mm with it, 51 mm with the 0.61.0 thumb; body check re-run on two bodies, `docs/pechand-variants.md` section 8). Since 0.50.0 the forearm has a carrying angle
    (`carry_angle`, 12°) that takes the hanging hand clear of the hip.
  - Assumed anatomy: a shoulder with a rounded end, a top that slopes up to the neck, and the
    same shape front and back. Sections are superellipses; the front and the back of a real
    trunk differ (chest, scapula, clavicle) and none of that is modelled. All six sizes are
    assumptions to be replaced by measurements, and a real fit still needs a cast or a scan.
  - 113 × 180 × 147 mm and 160 cm³ at the defaults (0.60.0; the 130 mm depth of 0.49.0 was fitted against five generated bodies; for 147 mm the fit was re-run on one of them (B4) and on the male figure of the illustrations, see `docs/pechand-variants.md` section 8). Where it bears on the body, whether the
    wings hold the arm, and the pressure under the top band are not assessed. The hinge allows
    flexion only, has no friction or lock, and is checked for overlap at 0°, 20°, 30° and 50°
    (`shoulder_flex` is limited to 50°; the cap meets the upper-arm shell between 52° and 54°).
  - Elbow: a solid tongue on the forearm part between a fork of two plates on the upper-arm
    shell, one plate on its bed and one at its crown; a printed `elbow_pin` through all three
    and an M3 screw or 3 mm rod through one of four lock holes (0°, 30°, 60°, 90°). The tongue
    stays behind a line 8 mm in front of the elbow axis and the forearm housing ends 56 mm from
    it, so that the upper arm folds in front of them up to 90°. The load the lock holds and the
    stiffness of the plates are not assessed; the lateral plates need support in print.
  - Hand: two servos in the forearm housing wind the tendons on stepped drums, as in the wrist
    variant's pod. Since 0.51.0 the shells are closed (no limb is inside them) and the
    electronics are in the upper arm: the 121.5 × 21 mm board (the pod's board, turned over, copper
    face to the back wall), the 18650 cell, the button and the main switch, on the lid
    `upper_cover`; only the two servo leads cross the elbow, in a sleeve on its back between two
    stubs. The USB-C opening is in the upper arm's proximal end wall under the cap, so charging
    works at any elbow angle, with a right-angle plug. The parts are held by posts, saddles and
    slot posts; their sizes are the assumed ones of the pod and must be measured. Purchased parts
    drawn at these sizes do not intersect the printed parts at elbow 0°, 30°, 60° and 90°. Wire
    routing inside the shells is not modelled; the sleeve route is drawn as an aid.
  - The upper-arm shell is 45 mm longer since 0.51.0 (`upper_arm_ext`) so that the board fits;
    the hand hangs lower by the same amount. The closed shells have 2.4 mm walls
    (`shoulder_shell_t`) and the elbow tongue is hollow.
  - Model volumes at the defaults (0.51.0): `forearm` 100.0 cm³, `forearm_cover` 23.8 cm³,
    upper-arm shell 127.9 cm³, `upper_cover` 34.7 cm³. Estimated masses (PETG at 1.27 g/cm³
    times an assumed print fill of 0.75–0.9; purchased parts at catalogue masses: servos 9 g each,
    cell 47 g, board 16 g, small parts 15 g): upper arm with its contents about 256 g, centre of
    mass about 99 mm below the shoulder axis; forearm with servos about 145 g at about 270 mm;
    hand about 121 g at about 443 mm; the arm about 523 g, centre of mass about 226 mm below the
    shoulder axis, about 1.2 N·m about the shoulder hinge with the arm held horizontal. The cap
    (about 155 g, estimated for the 130 mm cap) rests on the body. These are estimates, not weighed parts; the load on the
    hinge and on the harness is not assessed.
- Harness and control cable (0.32.0): not printed parts, described in section 6 as an
  arrangement to be built and adjusted on the person by someone qualified. The model provides
  the strap slots, the cable seats and the `cable_hanger`. Strap layout, strap tension, cable
  length and the body movement used are not designed or tested here.
- Transhumeral and shoulder variants, digital checks (status words in
  `docs/pechand-variants.md`, section 2): export, mesh and interference checks pass for the
  default and left configurations at several elbow angles from 0° to 90°; small and large
  configurations are not in their record. For the shoulder variant as built in 0.47.0 the same
  checks pass for the right and left arm at elbow 0°, 30°, 60° and 90° with the shoulder at 0°,
  20°, 30° and 50°, and with one servo.
- Renders (0.31.2): the images and animations in `assets/renders/` are Blender renders of the
  exported meshes, moved with the model's own joint matrices. They show printed parts, pins
  and tendons (drawn 1.5 times thicker than `tendon_d`; no elastics, straps or liner), right hand only, and are a kinematic
  illustration, not a simulation or evidence of function.
- Covered tendon duct on the forearm part (0.31.1): the five tendons run in separate 2.4 mm
  bores under a 1.2 mm cover along the crown, at the palm fairlead pitch, from the distal rim to
  the proximal end. The idea of an enclosed guide along the forearm follows the UnLimbited Arm
  v2.1 (see `docs/third-party.md`); no geometry is copied. The duct adds 11.7 cm³ to the part
  (90.3 cm³). The bores are about 119 mm long and printed horizontally: whether they print
  open and whether a tendon can be threaded through them is a bench-test item. The span across the
  elbow, from the end of the duct to the tensioner, and the short span between palm and
  forearm part remain exposed.
- Tendon anchor tie bar (0.22.0, replaces the plug of 0.21.0): the tendon is tied round a bar printed in one piece with the distal phalanx (2.4 mm along the finger × 2 mm high, 5 mm span, underside 1.4 mm above the palmar flat, pocket 5.2 mm deep). In print orientation the bar is a 5 mm bridge 1.4 mm above the bed with layers running along it; bridge quality, the bar's strength under tendon load and wear of the tendon on its chamfered edges are bench-test items. The knot is no longer limited by a bore or slot, but it and the trimmed end must fit in the 3 mm openings under the pad. The pocket is longer than before, so each grip pad starts 5.7 mm (was 4 mm) behind the pocket centre; on narrow digits the pocket may need a smaller `anchor_d` (the small test hand uses 4.8).
- Section view (0.21.0): the finger pads are cut individually as rendered meshes because the F5 preview did not subtract the section half-space from these thin plates; F6 and exports were never affected.
- Grip pads (0.14.0): each pad now follows the outline of the distal phalanx's palmar flat, 0.4 mm inside it, from 4 mm behind the knot pocket to the fingertip (index: 21.2 × 7.4 mm, about 142 mm², was 103 mm²). It is still a flat 1.6 mm TPU plate held only by adhesive, it covers the tendon knot pocket, and it does not wrap the tip or the sides. The pads are not part of the interference view; grip friction and bond strength are bench-test items.
- Tendon guard (0.15.0): under each knuckle the tendon slot is narrowed at the palmar face to a 1.4 mm mouth (`tendon_mouth_w`, tendon 0.8 mm) by two 0.8 mm lips (the Ø4 mm access holes of 0.15.0 were removed in 0.15.2), and the closed bore runs 1.2–3.6 mm further into the knuckle (`bore_end_x()`). Since 0.15.3 the slot has a half-tube roof (an arch of the slot width) instead of a flat one, so it prints without a flat bridge. The slot cannot be closed: the neighbouring phalanx swings through that space and the tendon moves to the palmar side as the joint flexes, so the tendon is still visible through the mouth and exposed in the crease of a flexed joint. Moving the bore end forward shortens the estimated tendon travel (16.5 mm instead of 18.6 mm; 39.6° of wrist flexion instead of 45.7°), which also means a shorter average lever arm at the joints, so more tendon tension for the same joint torque. The 1.4 mm mouth lies on the bed face and may close with first-layer squish (clear it with a blade); lip strength, tendon wear on the lip edges and threading through the 1.4 mm slot are bench-test items.
- Palm lightening pocket (0.16.0): the block between the limb cavity and the knuckle block is hollowed from the palmar (bed) side with the cavity's own section, leaving the dorsal skin (`palm_dorsal_t`) and side walls (`shell_t`). Kept solid: the knuckle block back to 2 mm behind the level tendon runs, a cylinder of radius thumb hinge radius + 10 mm around the thumb base axis, and a 6 mm rib from each rising tendon passage up to the dorsal skin. Model volume of the default palm drops from 97.0 to 65.4 cm³; the printed mass saving is smaller because the block was infill, not solid (rough estimate about 10 g at 4 perimeters and 35 % infill, not weighed). The palm is now a shell in that region: the knuckle and thumb loads reach the wrist lugs through the dorsal skin, the side walls and the ribs only; stiffness and strength are not analysed or tested. The pocket roof needs support like the cavity roof, and the rib undersides are overhangs of roughly 45°.
- Palmar plates (0.55.0; replace the TPU cover shell introduced in 0.53.0 and revised in 0.54.0, which stood 10.4 mm below a palm of the old depth and read as a box): the palm is `palm_deep` = `palm_under + palm_cover_t` (10.4 mm) deeper than `z_cut` from `palm_cover_start` to the knuckle block. Only the lower halves of the palm's outer and cavity sections are stretched by that depth (`deep()`), so the back of the hand, the tendon runs and the knuckle axes are unchanged; towards the wrist the extra depth fades out at 45° over 10.4 mm, and the knuckle chins run down to the deeper bed plane. Two flat 2.4 mm TPU plates close the palmar side flush with the underside: `palm_cover` (removable, 29.6 × 64.0 mm, 3.7 cm³, 20 Ø3 mm ventilation holes over the residual palm) and `palm_plate` (glued over the lightening pocket, 15.9 × 57.6 mm, 2.1 cm³). Their top faces lie at the bottom of the limb cavity, so they keep 3.00 mm (= `pad_t`) from the assumed residual palm (measured, default, small and large hand). `palm_cover` is held as the 0.17.0 PETG plate was: a 45° seat 1 mm wide (`cover_seat_w`) takes loads that push it in, a lip 0.8 × 0.6 mm (`cover_lip`, `cover_lip_h`; 0.6 mm engagement after `cover_fit`, more than the 0.3 mm of the PETG plate because the TPU snaps in by deforming) along the side walls and both crossbars holds it; seat, lip and the wrist-side crossbar stay within the plate's thickness. A crossbar at the end of the limb cavity (`cover_xj`) separates the two plates: it carries the removable plate's seat and lip and, being clear of the residual palm by `pad_t`, rises to the glue land. `palm_plate` is glued to a land 3 mm wide and 1.6 mm thick (`plate_land_w`, `plate_land_t`) round the pocket mouth, with 0.1 mm for the adhesive layer (`plate_glue`) and 0.2 mm per side at its edge for squeezed-out adhesive (`plate_gap`); no lip. Consequences: the palm grows from 73.4 to 101.5 cm³ (about +36 g in PETG) and stands 54.0 mm on the bed (was 43.6); from the side it reads about 10 mm thicker, with nothing protruding. Closed-hand clearance at pose 1, distal phalanx to the palm and plates: index 7.5, middle 10.3, ring 8.6, little 3.3 mm, thumb tip 8.2 mm (about 10 mm less than with the 0.52 palm); grip aperture and pinch are unchanged. The wrist lugs and the hinge tongues no longer stand on the bed and need support, and so does the glue land. Open points, all bench-test items: whether the lip holds the wrist-flexion reaction of the residual palm (the strap used to carry it; a soft 64 mm plate may bow and pop out); the snap force with the hand inside; the glue bond (adhesive named in the BOM as an assumption); the plate edges against the liner; dirt and sweat in the holes. A rigid (PLA or PETG) `palm_cover` cannot snap past the lip and needs another retention (section 7). The forearm skin (gauntlet limb sections) does not reach the deeper palm up to pose 1 (checked at 0, 0.5 and 1, default). The gauntlet and the forearm parts keep `z_cut`.
- Strength, fatigue and creep are not analysed.

---

## 11. Verification actually performed

Software: OpenSCAD 2026.04.26 (Manifold backend) on Linux, command line; trimesh 4.12.2 (Python).

| Check | Result |
|---|---|
| `assert()` parameter and dimensional-relationship checks | Pass for default, left and large. The small hand needed `fairing_h=18` and `wrist_flex_max=48`; with the defaults the asserts stop it (fairing clearance, then wrist travel 17.4 mm against 17.5 mm required) |
| Full render and STL export of all 32 unique parts (23 + 9 printed pins), export quality | Done (`exports/`) |
| Mesh check per part: watertight, consistent winding, positive volume, single body, fits build volume, bed face at Z = 0 | Pass, 32/32, for default, left, large, default with rod pins, and small (adjusted as above, rod pins) |
| Modelled overlap between neighbouring parts at pose 0, 0.25, 0.5, 0.75, 1 (thumb/index pair to 0.5 only) | 0 mm³ for all four configurations |
| Thumb/index overlap with the pair included | 0 mm³ at pose 0.6; 275 mm³ at 0.7 (intended contact) |
| `auto_fit = true`: full export, mesh and interference checks | Pass for palm 70 × 78 (`stump_len = 30`), 72 × 82 (34) and 68 × 90; **fail for palm 68 × 78** (`palm` in three bodies, not watertight); pass for palm 100 × 112 with wrist 72 × 50; palm 84 × 100 with thicker digits, wrist 64 × 44, left; servo pod on wrist 72 × 50; elbow variant with wrist 72 × 50; shoulder variant with a larger upper arm (106 mm wide; it failed from 0.47.0 to 0.50.0 because the forearm housing became too short, and passes again since 0.51.0). Default exports are byte-identical to those before the change |
| Per-digit phalanx check: little finger 28 + 27 mm, others default | Pass (export, mesh, interference) |
| Visual inspection of assembled (open, half, closed), exploded, section and print-layout renders | Done |
| Palmar plates (0.55.0): export, mesh and interference for right, left, elbow, humeral, shoulder, `drive = "servo"`, small (palm 70 × 78, `stump_len = 30`) and large (palm 100 × 112, wrist 72 × 50) hands; both plates against palm and digits in the interference view | Pass, 0 mm³ at all five poses |
| Plates and palm against the assumed residual palm (limb cavity minus `pad_t`, sampled surface); deeper palm against the forearm skin (gauntlet limb sections) at pose 0, 0.5, 1 | Plates 3.00 mm, no overlap (default, small, large); palm 2.81–2.88 mm at its closest, on the dorsal side of the cavity as before 0.55.0; no overlap with the forearm (default) |
| Residual palm through the wrist opening (model widths) | Not possible: residual palm up to 72 mm wide, opening between the gauntlet's hinge arms 64 mm |
| Button cap: export, mesh and interference for the default hand and `drive = "servo"`; cap 0.05 mm below its rest place against the cover in the interference view | Pass, 0 mm³ at all five poses; with `drive = "servo"` only `servo_cover` changed and `button_cap` is new, every other STL byte-identical; default exports byte-identical. Before/after study of the pod top: `assets/previews/pechand-button-cap.png` |
| Tendon comb (0.58.0): export, mesh and interference for the default hand and `drive = "servo"` (right, left, one servo); comb against the base as placed (0.1 mm under its plate) and 0.05 mm below the cover in the interference view; straight tendon lines from the palm fairlead over the comb to the drums against the base, the cover, the servos, board and cell at pose 0, 0.5 and 1 | Pass, 0 mm³ at all five poses in each; no tendon line meets the base, the cover or the servos, board and cell. Against 0.57.0 only `servo_tray` changed (the recess: 74.61 → 73.88 cm³); `servo_cover` has the same geometry (volume and faces equal; the STL differs only by rounding); `tendon_comb` is new; default exports byte-identical. Study: `assets/previews/pechand-tendon-comb.png` |
| Tendon passage clearances inside the palm (waypoint distances; before 0.60.0) | Default configuration only: closest pair is thumb/index at 4.9 mm between centres (2.9 mm wall); every passage stays at least 5.7 mm distal of the cavity end |
| Phoenix-principle thumb (0.60.0): export, mesh and interference for right, left, `drive = "servo"`, elbow, humeral and shoulder (`shoulder_cap_depth` 147); thumb against palm, palm plates, gauntlet and fingers, and against the limb room above the bed plane, at pose 0, 0.25, 0.5, 0.75, 1; the thumb rib against the limb room; geometric grasp model with ±1 mm / ±2° random variation | Pass, all parts watertight as one body, interference 0 mm³ at all five poses in each; every thumb pair empty at all five poses; the rib meets the limb room at its dorsal end only, 3.4 mm³ where it joins the dorsal run under the back of the palm (the cavity cut removes that part of the rib); the palm against the limb room is unchanged (85.1 mm³ in the thumb region, as before). Grasp model: glasses 55, 65, 75 mm with the forearm level and 10° down, none at 20° or 30°; 60–82 % of the varied thumbs keep each of those cases |
| Two-motion thumb (0.61.0): export, mesh and interference for right, left, `drive = "servo"`, elbow, humeral and shoulder; swivel against palm, palm plates and thumb at pose 0, 0.25, 0.5, 0.75, 1; thumb against each finger at pose 0, 0.25, 0.5, 0.6, 0.75, 0.8, 0.85, 0.9, 0.95, 1; thumb search model (ring with the little finger, swivel and finger collisions over the stroke, travel within the wrist stroke, ball test) | Pass, all parts (with `thumb_swivel` and `thumb_swivel_pin`) watertight as one body, interference 0 mm³ at all five poses in each. The first servo run showed 0.5 mm³ between the thumb drum flange and the pod cover (the thumb step had become the larger one); fixed with `drum_rmax`, re-run passes. Thumb against the fingers: 0 mm³ up to pose 0.95; at pose 1 the thumb's distal phalanx meets the side of the index, 23.4 mm³ (middle, ring, little clear). Ring: thumb pad 51 mm from the little-finger pad in the search (digits at their own pace), 55.8 mm at the same pose (model echo). The upright-glass cases of 0.60.0 are not met |
| Thumb base towards the wrist (0.61.1): export, mesh and interference for right, left, `drive = "servo"`, elbow, humeral and shoulder; thumb against each finger, and thumb and swivel against the palm, at pose 0, 0.25, 0.5, 0.6, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1 (export quality); person fit on two bodies | Pass, all parts watertight as one body, interference 0 mm³ at all five poses in each. The first runs showed a zero-thickness sheet in the palm (swivel stub tangent to the tongue flat) and, in the elbow variants, a degenerate sliver at the forearm lock boss; both fixed, re-runs pass. Thumb against the fingers: 0 mm³ at every pose. Swivel against the palm: 0.34 mm³ from pose 0.6 (the swivel on its stop; the same in 0.61.0, below the 0.5 mm³ limit of `tests/check_interference.py`). Ring: thumb pad 63.2 mm from the little-finger pad at pose 1 (echo). Arm clearances in `docs/pechand-variants.md` section 8; cap distances unchanged. The thumb search was not re-run |

Not part of these checks: slicing; browser/WASM execution (the file uses only native
features); the legacy CGAL backend. Physical prints, fitting, mechanical and clinical tests
are outside this digital record; their status is the author's to record.

`assert()` checks validate parameters and stated dimensional relationships only. They are
separate from the mesh check, the interference check, mechanical testing and clinical
assessment, and passing them implies none of those.
