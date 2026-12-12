<!-- pechand-version: 0.66.0 (2026-12-11) -->
# PEC HAND 2.1 — in development

PEC HAND 2.1 is the redesigned hand: covered flexure joints, the thumb after the user's reference
hand and contact between the digits. It is developed in `openscad/pechandv21.scad`, which is the
2.0 model as it stood at 0.66.0 (until then `openscad/pechandv2.scad`; first copied from
`openscad/pechand.scad` at 0.50.0). From 0.66.0, 2.0 is a different, nearer step: the mechanics of
`pechand.scad` 0.65.2 with a more human skin ([pechand-v2.md](pechand-v2.md)). **2.1 is work in
progress:** nothing in it is final, and its parameters and parts may still change. The checks
below are digital (export, mesh, interference, echoed grip metrics); physical status is the
author's to record. Up to "Checks recorded", the history below (phases 1–10) is the history of
this model while it was called 2.0.

Order of work: the hand first (this document), then the shoulder variant (the closed upper arm
of 0.51.0, an arm split into as many parts as needed to fit any adult), then the FreeCAD port.

The ideas learned from the Kwawu arm (Jacquin Buchanan) are listed in `docs/third-party.md`; no
Kwawu geometry, code or dimensions were copied.

![Back of the hand: 0.50.0, the model with pin joints (0.52), the model with covered joints](../assets/site/v21/compare-dorsal.jpg)

## Gallery

Photographic-style renders of this model (before 0.66.0, as 2.0) made with `tools/render/marketing.py` (CC0 lighting, textures
and MakeHuman assets, listed in `docs/third-party.md`): `assets/site/marketing/pechand-hero.jpg`,
`pechand-macro.jpg` and `pechand-table.jpg`. The grip scene (`pechand-grip.jpg`) is off the page: seen from
the camera the can stood beside the closed fingers instead of inside the hand, and it is to be redone. The
scenes illustrate the look of the device; they are not evidence of grip function.

## On a person

| | |
|---|---|
| ![PEC HAND 2.1 on a generated person](../assets/site/v21/person-wrist-front.jpg) | ![Gauntlet and hand, closer view](../assets/site/v21/person-wrist-close.jpg) |

PEC HAND 2.1 (0.66.0 thumb), wrist-powered variant, on a generated figure (MakeHuman/MPFB, male adult of 1700 mm) with the right hand absent at the wrist; the gauntlet is on the forearm, the hand at pose 0.25, the straps are illustrative. A computer illustration, not a fitting. Made with `tools/render/person_wrist.py`
(the anatomy, placement rule and fit method are in its docstring). On this generated body the
gauntlet's inner faces stay 3.0–12.8 mm from the skin (median 8.2 mm, none inside it): the
generated forearm is slimmer than the model's default `forearm_sections`. This is a geometric
comparison with one generated body, not a fit.

## What changes from 0.52

| Area | 0.52 (`pechand.scad`) | 2.1 (`pechandv21.scad`) |
|---|---|---|
| Rest posture | Fingers nearly parallel | Straight knuckles on the palm's plane, the middle joints in a cascade that grows towards the little finger (0.66.0: `pip_rest_extra` [0, 4, 8, 12]; `mcp_rest_flex`, `pip_rest_flex`, `mcp_rest_ulnar_extra` and `palm_arch_angle` 0) |
| Palm | Widest at the wrist lugs, straight distal cut, five tendon windows on the back | One palmar plane from the wrist rim to the fingertips with the hand open (0.63.0); narrowest at the wrist, distal edge along the curved knuckle line (`palm_warp`), no openings on the back: the tendon windows open under `palm_cover` |
| Thumb | Abducted in the palm plane | After the user's reference hand (0.66.0): base at the palmar corner near the wrist (`thumb_pos_x` 33, `thumb_pos_z` −24), lying in front of the index at rest (`thumb_abduction` 10°, `thumb_pitch` 10°, `thumb_opposition` 60°), longer and nearly cylindrical with a flat end; it stops where it touches the fingers, and they stop on it |
| Finger section | Near-round tube | Fuller on the palm side, narrower and flatter on the back (`dring()`); the print flat underneath is narrow and runs into the sides through elliptical corners (`finger_flat_w`, `finger_flat_w_pad`, `finger_flat_exp`) |
| Finger shape | Two straight blocks | Rounded segments that swell between the joints; the distal part reads as two segments with a crease (`finger_swell_h`, `finger_swell_w`, `finger_crease`) |
| Fingertip | Straight, flat grey pad plate | Curled towards the palm (`finger_tip_curl`), domed pulp recessed flush in a pocket (`pad_pocket`, `pad_dome`); a nail outline drawn as a 0.6 × 0.4 mm groove on the back, from the cuticle round to the tip, which is its free edge (`nail_depth`, `nail_w`; 0.59.0) |
| Joints | Pins, ears and tongues, proud heels and pin heads | Covered flexure joints (`joint_type = "flex"`): a drum under a hood and two TPU strips, no pins or knuckle rods; with `joint_type = "pin"` the pin joints with rounded heels and sunk wrist-pin heads |
| Wrist and gauntlet | Palm lugs outside the gauntlet arms; palm flared to 84 mm at the wrist | Palm lugs inside the gauntlet arms at the palm wall line (palm 72 mm at the wrist); no brim flare, a rounded tensioner block that blends into the shell (0.59.0), 16 × 3 mm strap slots |
| Elastics | Open knot pockets and grooves, cords over the back | None with covered joints (optional hidden cord, `flex_elastic`); with pin joints, knot pockets closed by printed caps (`elastic_cap`) and the cord over each joint still visible |

![Fingers close-up: 0.50.0, 2.0 with pin joints, 2.0 now](../assets/site/v21/compare-close-three.jpg)

![Index finger open; the fingers closed](../assets/site/v21/finger.jpg)

![Palm side: rounder finger undersides and the two TPU palm plates](../assets/site/v21/palmar.jpg)

Animations: [back of the hand](../assets/site/v21/v2-hand.mp4), [palm side](../assets/site/v21/v2-hand-palmar.mp4).

## Phases

1. **Palm and posture** (committed in 0.51.1): new defaults, the rest cascade, the palm plan shape,
   hidden tendon windows and closed elastic grooves on the palm, sunk wrist-pin heads.
2. **Fingers** (0.52.0): asymmetric section, curled fingertip, pulp pad, smoother joints,
   proportions, and a covered flexure-joint test coupon (`flex_coupon_prox`, `flex_coupon_dist`,
   `flex_strip_card`).
3. **Rounded segments and hidden elastics** (0.52.0): segment swell and crease; caps over the ten
   knot pockets.
4. **Covered joints** (0.53.0): `joint_type = "flex"` (the default) replaces pins, knuckle rods,
   ears, tongues and dorsal cords at every finger and thumb joint by a covered flexure joint;
   `joint_type = "pin"` gives the pin joints of 0.52.0 unchanged (byte-identical parts).
5. **Rounder finger underside** (0.54.0): the flat each phalanx prints on stays, but it is
   narrower and blends into the sides with elliptical corners instead of an edge (see below).
6. **Palm in TPU plates** (0.56.0): as in 0.55, the palm is 10.4 mm deeper and closed by two
   flat TPU plates flush with its underside: a removable, ventilated `palm_cover` over the residual
   palm (18 Ø3 holes) and a glued `palm_plate` over the pocket, both 3.00 mm from the assumed
   residual palm. The closed fingertips clear the plates by at least 0.86 mm (little finger, which
   closes 4° less: `little_mcp_flex_cut`).
7. **Wrist and gauntlet** (in progress): sunk wrist hinge and a slimmer gauntlet (see below), with
   a bench test protocol.
8. **Two-motion thumb withdrawn** (0.62.0–0.63.0): 0.62.0 took the two-motion thumb of
   `pechand.scad` 0.61 into 2.0; 0.63.0 withdrew it and restored the thumb of 0.59.0 (no swivel,
   no turn across the palm). The record is in [pechand-thumb-studies.md](pechand-thumb-studies.md).
9. **One palmar plane** (0.63.0): see below.
10. **Thumb after the reference hand, contact** (0.66.0): see "Thumb (0.66.0)" below.

## One palmar plane (0.63.0)

The underside of the palm and of the fingers is one horizontal plane: where the palm had to be
deeper than the fingers, it now grows upwards, not downwards.

- **Fingers lowered.** The knuckle axis is no longer `mcp_axis_z`: it lies at `mcp_z_e`, so that
  the palmar flat of the deepest finger lies on the palm's underside (`z_pb`). At the defaults the
  axis is 11.8 mm lower (−16.8 mm). `mcp_axis_z` and `palm_thick` still set the palm's planes
  (`z_cut`, `z_pb`), so the limb cavity and the wrist hinge do not move. The knuckle top follows the
  fingers down (`zfB`), and the dorsal ramp from the back of the hand to the knuckles is steeper.
- **Straight knuckles.** The knuckle rest flexions (`mcp_rest_flex`, `mcp_rest_ulnar_extra`),
  `pip_rest_flex` and the transverse arch (`palm_arch_angle`) are 0, so the proximal phalanges of
  the open fingers lie on the plane. From 0.66.0 the middle joints keep a cascade, as in the user's
  reference hand: `pip_rest_extra` [0, 4, 8, 12]° (index to little finger).
- **Back of the hand (0.66.0).** The back falls in one nearly straight line from the wrist to the
  knuckles instead of rising over the lowered fingers: `palm_back_z` 1 mm (was 13) and
  `knuckle_ramp_len` 28 mm (was 24); facet about 25°, ramp about 31°. The room over the residual
  palm is lower towards the knuckles: about 30 mm at 45 mm from the wrist axis (about 39 mm
  before). This assumes a residual palm that tapers towards the knuckles.
- **No palmar heel slope.** The palm is `palm_deep` deeper than `z_cut` from the proximal rim
  (`deep_x1 = palm_x0`); the heel slope of 0.59.0 is gone, and the bed cut is one plane.
- **Travel.** With straight fingers the travel starts from 0°: `mcp_flex_max` 95° (was 80°) and
  `pip_flex_max` 100° (was 85°), with an assert on their ranges. The tendon travel rises to 18.5 mm
  (middle finger) of 19.4 mm available; wrist flexion needed 45.5° of 48°. With the middle-joint
  cascade of 0.66.0: 18.3 mm (index) and 45.0°.
- **Closing.** With the knuckle on the palm's plane the closed fingers curl below the palm, not
  against it: at pose 1 the fingertips are 15.6–21.9 mm from the plates (1–3 mm before). This was
  accepted. From 0.66.0 the index, middle and ring fingers stop on the thumb (see below), so their
  fingertips stay 30.6–36.1 mm from the plates; the little finger's stays at 15.6 mm.

## Thumb (0.66.0)

0.66.0 starts again from 2.0 as it was at 0.61.0, keeps the palmar plane above, and shapes the
thumb after photographs of the user's 2.0 hand (2026-12-10): there the thumb's base sits in a
wedge at the radial, palmar corner of the palm, the thumb lies in front of the index at rest and,
closing, lies across the index and middle fingers.

- **Placement.** Base 33 mm from the wrist axis (`thumb_pos_x`; it follows the palm length with
  `auto_fit`), at the palmar corner (`thumb_pos_z` −24 mm, the palm's underside is at −23.2 mm),
  11 mm out from the palm side (`thumb_standoff`; with `thumb_standoff_e` the stand-off is at least
  half the thumb width plus 0.5 mm). `thumb_abduction` 10°, `thumb_pitch` 10°,
  `thumb_opposition` 60°, `thumb_ip_rest_flex` 15°. At rest the thumb tip lies 108 mm from the
  wrist axis, in front of the index and 42 mm below the wrist axis. The base block on the palm
  corner is a protruding wedge, not a recess cut into the palm as on the reference hand.
- **Shape.** Longer and nearly cylindrical, with a flat end: `thumb_prox_len` 42 mm and
  `thumb_dist_len` 36 mm (were 36 and 32), `thumb_taper` 0.92, `thumb_tip_thick` 0.85,
  `thumb_tip_curl` 0. The end face (`thumb_tip_flat` 35°, tilted towards the palm, crossing the
  joint plane at `thumb_tip_at` 0.9 of the distal length) leaves a thumb pad of 69.9 mm² bond area
  (65.6 mm² on the small hand; `pad_bond_min` is 60 mm²).
- **Contact.** Digits stop where they touch. The closure is followed along its path in
  `thumb_contact_steps` (12) fixed steps: in each step every finger moves on towards the pose and
  stops where it first touches the thumb as it stands, then the thumb moves on towards its own
  drive and stops where it first touches the fingers as they now stand. Each phalanx is taken as a
  rounded box of five capsules (`digit_caps()`); `thumb_contact_gap` (1.0 mm) is the gap that counts
  as touching. `thumb_lag` (0) would let the thumb start later, as slack in its tendon would; with
  the fingers closing first they block the thumb near its start, so it is 0. Touching is the grasp,
  passing through is not; this is a geometric model, not a force model.
- **Closure at pose 1.** Index 0.85, middle 0.81 and ring 0.85 of their travel, stopped on the thumb;
  the little finger closes fully; the thumb stops at 0.83, under the curled fingers (on the
  reference hand it appears to lie over them). Thumb pad to index pad: 69.2 mm open, 38.5 mm at
  pose 0.5, closest 23.6 mm; with `auto_fit` 23.0 mm (small hand) and 30.6 mm (large hand).
- **Thumb tendon.** The thumb's base lies beside the residual palm, so its tendon cannot cross the
  limb cavity: it climbs the radial wall outside the cavity inside a rib on the palm (`thumb_rib()`,
  `thumb_rib_off` from the cavity wall), rises to the height of its bend on the back and only then
  turns in to its dorsal run, which lies outermost on the radial side (`fl_slot`). It has no palmar
  access window. `bed_skin` (1 mm) keeps a palm wall on the bed between the thumb's and the
  index's joint cuts.
- **Interference view.** Also checks the thumb against the middle finger at every pose, the thumb
  against the gauntlet, and the thumb's tendon passage and base joint cut against the limb cavity.
- **TPU membrane over the joints.** The reference hand shows TPU bands across its thumb joint and
  dog-bone straps on the sides. Studied only, not modelled: over a finger joint the dorsal skin
  stretches about 12 mm (about 200 % over a 6 mm free band) and the palmar skin shortens about
  10 mm, so a band there would tear or buckle into the grip; on the sides, at axis height, the
  length barely changes, so side bands are the option to try first, as a bench coupon.

Assembly: [PEC HAND 2.1 assembly guide](pechand-v21-assembly.md).

## Wrist and gauntlet

The palm lugs now lie at the palm wall line, inside the hinge arms of the gauntlet (and of the
forearm part in the elbow, transhumeral and shoulder variants), so the palm needs no flare at the
wrist and the lugs are hidden under the arms. The wrist pin goes in from inside the palm: its head
is sunk in the lug's inner face, its barbs sit in a counterbore in the arm's outer face. The
gauntlet has no brim flare, a rounded tensioner block that blends into the shell (see below; 0.56–0.58
had a block with flat sloped sides, a 3 mm foot and an 8 mm tail), and 16 × 3 mm strap slots for 16 mm (5/8 in) hook-and-loop webbing
(`gauntlet_strap_w`, `gauntlet_strap_t`; the palmar strap, the forearm part, the shoulder cap and
the cable hanger keep `strap_w` × `strap_t`, 20 × 3.5 mm). The printed wrist pin and the 84 mm
hinge stay (a metal pin was considered and not chosen).

| | Before (0.56) | Now |
|---|---|---|
| Palm width at the wrist rim | 84 mm | 72 mm |
| Hinge width over the arms | 84 mm | 84 mm |
| Gauntlet width at its distal end | 75.6 mm | 84.6 mm |
| Closest moving hinge part to the residual hand (lateral) | 3.0 mm (gauntlet arm) | 7.5 mm (gauntlet arm); the palm lug, which moves with the hand, keeps 3.0 mm |
| Lug / arm / pin | Ø16 × 4 mm / 5.5 mm / Ø6 | unchanged |
| Bearing behind the pin head / behind the barbs | 2.6 mm (lug) / 3.5 mm (arm) | unchanged |
| Wrist flexion needed / range | 38.0° / 48° | 45.5° / 48° (0.63.0; 38.3° before) |
| Donning gap between the innermost hinge parts | 64 mm | 64 mm |
| Volume: palm + gauntlet + palm_cover | 182.2 cm³ | 163.9 cm³ (0.63.0: palm 70.9, gauntlet 90.4, palm_cover 2.65; 182.7 cm³ in 0.59.0) |

**Lower palm, palmar heel and arched tensioner block (0.59.0).** The back of the palm is nearly flat:
its arch rises 1 mm (`palm_crown`, was 5) and the dorsal wall is 4.4 mm (`palm_dorsal_t`, was 4.6,
the least the tendon runs allow), so the back is about 3.5 mm lower at its centre line and the palm
stands 51.2 mm on the bed (was 54.7). The limb cavity keeps its width and height: its top follows
the dorsal facet less the wall, not the crown, so the residual hand goes in as before. Under the plates the palm is still 10.4 mm deeper than `z_cut`, but
towards the wrist that depth ran out on one straight heel slope (removed in 0.63.0: see "One palmar plane") that reaches `z_cut` at the
proximal rim (43.4° at the defaults, at most 45°), instead of a vertical step at the rim, and under the
knuckles it rises in one 45° slope from the bed plane to the knuckle stop faces instead of ending in a
vertical wall below the chins; the
removable `palm_cover` therefore starts at 18 mm (`palm_cover_start`, was 12) and is 23.6 mm long
with 11 holes. The residual palm is assumed to reach `palm_under - pad_t` below `z_cut`, so the
slope keeps the 3.00 mm (`pad_t`) to it. The tensioner block is one rounded body instead of a box with flat sloped sides: its top is arched with
the palm's dorsal arch (0.4 mm over its 48.5 mm width), and from a rounded shoulder at the lid guides its
sides, its rear (over 18 mm) and its front ramp (down to the distal rim, with the five tendon slots) come
down to the shell in smooth S-curves that end tangent to it, the sides 1 mm inside the shell's widest
line, so that it reads as a fuller forearm rather than a box on it. Channels, sliders, the lid guides,
the adjuster holes and the tendon exits are unchanged. The lid (`act_cover`) follows the arch and prints standing on its proximal
end. A stronger arch on the block needs a stronger palm arch (`palm_crown`) or a wider block.

The hinge itself is not narrower: per side it stacks the liner (`pad_t` 3 mm), the lug (at least
1.4 mm head counterbore + 2.5 mm bearing), `arm_gap` (0.5 mm) and the arm (at least 2.0 mm barb
counterbore + 3.0 mm bearing at the largest wrist size), 13 mm outside the limb. A metal pin
without head or barb counterbores (for example a Ø4 steel dowel with flush printed caps) would allow
3 mm lug and arm and about 77 mm over the arms; it was considered and not chosen.

Bench test protocol: [wrist and gauntlet tests](pechand-v2-tests.md).

## Rounder finger underside

Each phalanx keeps one flat face to print on, but the palmar half of its section now ends in a
straight bottom of `finger_flat_w` (0.25) of the half-width with elliptical corners
(`finger_flat_exp` 2.0) that run tangentially into it. On the distal phalanx the bottom widens
towards the fingertip to `finger_flat_w_pad` (0.45) at the tendon tie bar, which keeps the pulp
pad's bond area and the walls beside the tie-bar pocket. `finger_flat_min` (4 mm) is the least
flat width allowed (asserted; the value is an assumption, about ten extrusion lines).

| | Before | Now |
|---|---|---|
| Least flat, proximal phalanges | 9.7–12.3 mm | 5.9–7.2 mm |
| Least flat, distal phalanges (to the pad end) | 7.1–9.0 mm | 4.9–6.0 mm |
| Pulp pad bond area | 90–154 mm² | 70.6–114.9 mm² (little finger of the small hand 68.3 mm², limit `pad_bond_min` 60) |

The limit on rounding further is the room beside the drum for the TPU strips of the covered
joints (1.59 mm, 1.41 mm on the small hand, for a 1.4 mm strip). Pinch, fingertip-to-palm and
tendon travel are unchanged.

## Covered joints

Each joint has a drum on its proximal part and a socket on its distal part whose hood carries the
skin over the joint, so the open hand shows one crease and no step. Two TPU strips (`flex_strip`,
20 per hand) lie in side bands beside the drum: their head is laid into the proximal slot from the
side before the distal part slides on, and the distal cheek then holds it. The tendon runs over the
drum. The base joints of the fingers become separate stubs on the palm, one per finger, so the
shared knuckle rods go. An optional elastic cord in closed tunnels under the hoods
(`flex_elastic`, off by default) can add return force.

Sizes that do not scale with the hand (strip thickness and width, fits, walls) are parameters with
minimums; the strip width is derived from the narrowest joint (`flex_strip_w`, never below
`flex_strip_w_min`), the drum radii from each digit's skin height, and the strip clamp from where
the distal cheek still covers it at every pose (2.18 mm, set by the little finger's middle joint).

![The hand with pin joints and with covered joints](../assets/site/v21/c8-hand-compare-half.jpg)

| | |
|---|---|
| ![Index finger with covered joints, open](../assets/site/v21/c7-finger-open.jpg) | ![Index finger with covered joints, closed](../assets/site/v21/c7-finger-closed.jpg) |

**Test coupon.** `flex_coupon_prox` and `flex_coupon_dist` are a crop of this hand's real index
middle joint, and `flex_strip_card` holds strips in four thicknesses, to tune the strip fit on the
bench before printing a hand.

| | |
|---|---|
| ![Coupon, open](../assets/site/v21/c1-open.jpg) | ![Coupon, fully flexed](../assets/site/v21/c2-flexed.jpg) |
| ![Coupon assembly: strips into the proximal slots from the side, distal piece slid on](../assets/site/v21/c3-insertion.jpg) | ![Section through a strip band at mid-flexion](../assets/site/v21/c4-section.jpg) |
| ![Strip card with four thickness steps](../assets/site/v21/c5-strip-card.jpg) | ![Coupon pieces and strip card on the bed](../assets/site/v21/c6-bed.jpg) |

**Return force.** With an assumed TPU 95A modulus of 20–60 MPa (not measured), the two strips
of a joint give an estimated 0.13–0.39 N·mm at the extension stop and 0.9–4.5 N·mm at full
flexion, with a largest bending strain of 16 %. That is likely less than the moment of a
phalanx's own weight, so whether the strips alone reopen the hand is the first bench question;
`flex_elastic` is the fallback.

## Checks recorded

Thumb after the reference hand, contact and back of the hand (0.66.0): export, mesh and interference (five poses) with the copy of `tests/export_parts.sh` for the 2.0 parts, for the default (covered joints), `joint_type = "pin"`, left, elbow, humeral, shoulder, servo drive and the `auto_fit` small (70 × 78 mm) and large (100 × 112 mm) hands: every part watertight as one body, 0 mm³ at all five poses. The thumb/index pair, which that script checks only up to pose 0.5, was also checked at all five poses for the default: 0 mm³. Palm 59.9 cm³, gauntlet 90.4, palm_cover 2.70, thumb_prox 9.46, thumb_dist 6.86.

Thumb of 0.59.0 restored and one palmar plane (0.63.0): export, mesh and interference (five poses) with the copy of `tests/export_parts.sh` for the 2.0 parts, for the default (covered joints), `joint_type = "pin"`, left, elbow, humeral, shoulder, servo drive and the `auto_fit` small and large hands, run three times: on the restored 0.59.0 thumb, after the palmar plane and after the thumb angles. Every part watertight as one body, 0 mm³ at all five poses each time. Palm 70.9 cm³ (89.7 before: the knuckle top is lower), gauntlet 90.4, palm_cover 2.65.

Rounder finger underside (0.54.0): export, mesh and interference for right, left, elbow, humeral,
servo drive, shoulder, small and large hands, `joint_type = "pin"` (right and small) and
`flex_elastic` (right and small).

Covered joints (0.53.0): export, mesh and interference with the strips included, for right, left,
elbow, humeral, servo drive, shoulder, small and large hands and with `flex_elastic`; the strips
clear both parts at nine poses at all ten joints; each distal part slides on over 0.5–10 mm
without touching; both stops engage at the ends of the range. Tendon travel falls from 17.1 to
15.8 mm at the index (wrist flexion needed 38.0° of 48°). The pinch and fingertip-to-palm figures
are those of the pin joints.


Each phase was checked with a copy of `tests/export_parts.sh` that adds the 2.0 parts
(`PECHAND_SCAD=openscad/pechandv2.scad`, now `openscad/pechandv21.scad`), for the right and left hand, the elbow, humeral and
shoulder variants, the servo drive, and an `auto_fit` small (palm 70 × 78 mm) and large (palm
100 × 112 mm) hand: every part exported watertight as one body and the interference was 0 mm³
at all five poses. Grip metrics at the defaults before 0.63.0: pinch 0.40 mm at pose 0.70; fingertip to palm at
pose 1 11.6 / 13.7 / 12.8 / 9.2 mm; tendon travel up to 17.1 mm of 19.5 mm available.

## Thumb and grasp study (superseded)

Superseded in 0.62.0; the saddle thumb is no longer planned for 2.1. A study for the thumb of 2.1, designed from a user task (an upright glass on a table), is recorded in
[pechand-v2-thumb-grasp.md](pechand-v2-thumb-grasp.md). It proposes a rotating thumb base on a
saddle, a whiffletree instead of the five sliders, and a counter-cord at the wrist. It is
developed in a copy, `openscad/studies/pechandv2-thumb-cmc.scad`, and was not taken into the model.

## Known limits so far

- With the pin joints the elastic cord over each joint stays visible; the covered joints remove it.
- Covered joints: the strips alone may not reopen the hand; seen from the palm, the strips show
  through windows of about 2.5 × 3 mm between the parts; the strip head is held over 2.2 mm; the
  distal strip end slides 7 mm into a closed slot while bent; with `flex_elastic` the cord's exit
  slot shows on the knuckle top late in flexion. Bench-test items.
- The wrist pin bears on 2.6 mm of the palm lug instead of 4 mm; the extension-stop face of the
  finger joints is 3.5–4.2 mm high; the pads stand 0.6 mm proud at their centre. These are
  bench-test items.
- The thumb and index pads do not meet: closest 23.6 mm at the defaults, 23.0 mm on the small and
  30.6 mm on the large `auto_fit` hand (0.66.0).
- The thumb closes under the curled fingers, which stop on it; on the reference hand it appears to
  lie over them. The contact is geometric (capsules, a 1.0 mm gap), with no forces or tendon slack.
- The closed fingers curl below the palm (fingertips 15.6–36.1 mm from the plates at pose 1; the
  index, middle and ring fingers stop on the thumb).
- The lower back of the hand leaves about 30 mm over the residual palm at 45 mm from the wrist axis.
- `pechandv21.scad` does not yet have the closed upper arm of the shoulder variant (0.51.0).
