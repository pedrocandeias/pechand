<!-- pechand-version: 0.65.0 (2026-12-09) -->
# PEC HAND 2.0 — in development

PEC HAND 2.0 is a redesign of the hand for a more natural look. It is developed in
`openscad/pechandv2.scad`, a copy of `openscad/pechand.scad` taken at 0.50.0. **It is work in
progress:** the reference model and its assembly guide follow `pechand.scad` on main. The downloadable STL sets use v0.52.0. Nothing
in 2.0 is final, and its parameters and parts may still change. The FreeCAD port follows at the
end of 2.0. As for 0.52, the checks below are digital (export, mesh, interference, echoed grip
metrics); physical status is the author's to record.

Order of work: the hand first (this document), then the shoulder variant (the closed upper arm
of 0.51.0, an arm split into as many parts as needed to fit any adult), then the FreeCAD port.

The ideas learned from the Kwawu arm (Jacquin Buchanan) are listed in `docs/third-party.md`; no
Kwawu geometry, code or dimensions were copied.

![Back of the hand: 0.50.0, 2.0 with pin joints, 2.0 now](../assets/site/v2/compare-dorsal.jpg)

## Gallery

Photographic-style renders of 2.0 made with `tools/render/marketing.py` (CC0 lighting, textures
and MakeHuman assets, listed in `docs/third-party.md`): `assets/site/marketing/pechand-hero.jpg`,
`pechand-macro.jpg` and `pechand-table.jpg`. The grip scene (`pechand-grip.jpg`) is off the page: seen from
the camera the can stood beside the closed fingers instead of inside the hand, and it is to be redone. The
scenes illustrate the look of the device; they are not evidence of grip function.

## On a person

| | |
|---|---|
| ![Render: PEC HAND 2.0 on a generated person](../assets/site/v2/person-wrist-front.jpg) | ![Render: gauntlet and hand, closer view](../assets/site/v2/person-wrist-close.jpg) |

Render: PEC HAND 2.0, wrist-powered variant, on a generated figure (MakeHuman/MPFB, male adult of 1700 mm) with the right hand absent at the wrist; the gauntlet is on the forearm, the hand at a relaxed pose, the straps are illustrative. A computer illustration, not a fitting. Made with `tools/render/person_wrist.py`
(the anatomy, placement rule and fit method are in its docstring). On this generated body the
gauntlet's inner faces stay 3.0–12.8 mm from the skin (median 8.2 mm, none inside it): the
generated forearm is slimmer than the model's default `forearm_sections`. This is a geometric
comparison with one generated body, not a fit.

## What changes from 0.52

| Area | 0.52 (`pechand.scad`) | 2.0 (`pechandv2.scad`) |
|---|---|---|
| Rest posture | Fingers nearly parallel | Straight fingers on the palm's plane (0.63.0: `mcp_rest_flex`, `pip_rest_flex`, `mcp_rest_ulnar_extra`, `pip_rest_extra` and `palm_arch_angle` 0; from 0.51.1 to 0.62 a cascade in which flexion grew towards the little finger) |
| Palm | Widest at the wrist lugs, straight distal cut, five tendon windows on the back | One palmar plane from the wrist rim to the fingertips with the hand open (0.63.0); narrowest at the wrist, distal edge along the curved knuckle line (`palm_warp`), no openings on the back: the tendon windows open under `palm_cover` |
| Thumb | Abducted in the palm plane | On a separate base (`thumb_shoe`) that slides 52° along a curved rail on the radial side of the palm before the thumb's joints flex (0.64.0); since 0.65.0 the thumb base is 49 mm from the wrist axis (64 mm in 0.64.0); thumb and index form a closed ring, pads 1.67 mm apart at pose 0.72 |
| Finger section | Near-round tube | Fuller on the palm side, narrower and flatter on the back (`dring()`); the print flat underneath is narrow and runs into the sides through elliptical corners (`finger_flat_w`, `finger_flat_w_pad`, `finger_flat_exp`) |
| Finger shape | Two straight blocks | Rounded segments that swell between the joints; the distal part reads as two segments with a crease (`finger_swell_h`, `finger_swell_w`, `finger_crease`) |
| Fingertip | Straight, flat grey pad plate | Curled towards the palm (`finger_tip_curl`), domed pulp recessed flush in a pocket (`pad_pocket`, `pad_dome`); a nail outline drawn as a 0.6 × 0.4 mm groove on the back, from the cuticle round to the tip, which is its free edge (`nail_depth`, `nail_w`; 0.59.0) |
| Joints | Pins, ears and tongues, proud heels and pin heads | Covered flexure joints (`joint_type = "flex"`): a drum under a hood and two TPU strips, no pins or knuckle rods; with `joint_type = "pin"` the pin joints with rounded heels and sunk wrist-pin heads |
| Wrist and gauntlet | Palm lugs outside the gauntlet arms; palm flared to 84 mm at the wrist | Palm lugs inside the gauntlet arms at the palm wall line (palm 72 mm at the wrist); no brim flare, a rounded tensioner block that blends into the shell (0.59.0), 16 × 3 mm strap slots |
| Elastics | Open knot pockets and grooves, cords over the back | None with covered joints (optional hidden cord, `flex_elastic`); with pin joints, knot pockets closed by printed caps (`elastic_cap`) and the cord over each joint still visible |

![Fingers close-up: 0.50.0, 2.0 with pin joints, 2.0 now](../assets/site/v2/compare-close-three.jpg)

![Index finger open; the fingers closed](../assets/site/v2/finger.jpg)

![Palm side: rounder finger undersides and the two TPU palm plates](../assets/site/v2/palmar.jpg)

Animations: [back of the hand](../assets/site/v2/v2-hand.mp4), [palm side](../assets/site/v2/v2-hand-palmar.mp4).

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
10. **Opposition rail** (0.64.0; thumb closer to the wrist in 0.65.0): see below.

## One palmar plane (0.63.0)

The underside of the palm and of the fingers is one horizontal plane: where the palm had to be
deeper than the fingers, it now grows upwards, not downwards.

- **Fingers lowered.** The knuckle axis is no longer `mcp_axis_z`: it lies at `mcp_z_e`, so that
  the palmar flat of the deepest finger lies on the palm's underside (`z_pb`). At the defaults the
  axis is 11.8 mm lower (−16.8 mm). `mcp_axis_z` and `palm_thick` still set the palm's planes
  (`z_cut`, `z_pb`), so the limb cavity and the wrist hinge do not move. The knuckle top follows the
  fingers down (`zfB`), and the dorsal ramp from the back of the hand to the knuckles is steeper.
- **Straight fingers.** The rest flexions (`mcp_rest_flex`, `pip_rest_flex`, the cascade
  `mcp_rest_ulnar_extra`, `pip_rest_extra`) and the transverse arch (`palm_arch_angle`) are 0, so
  the open fingers lie on the plane.
- **No palmar heel slope.** The palm is `palm_deep` deeper than `z_cut` from the proximal rim
  (`deep_x1 = palm_x0`); the heel slope of 0.59.0 is gone, and the bed cut is one plane.
- **Travel.** With straight fingers the travel starts from 0°: `mcp_flex_max` 95° (was 80°) and
  `pip_flex_max` 100° (was 85°), with an assert on their ranges. The tendon travel rises to 18.5 mm
  (middle finger) of 19.4 mm available; wrist flexion needed 45.5° of 48°.
- **Closing.** With the knuckle on the palm's plane the closed fingers curl below the palm, not
  against it: at pose 1 the fingertips are 15.6–21.9 mm from the plates (1–3 mm before). This was
  accepted.
- **Thumb.** To bring the thumb back to the index, the thumb turns less about its own axis and
  lies closer to the fingers: `thumb_abduction` 15° (was 25°), `thumb_pitch` 20° (was 27°),
  `thumb_opposition` 25° (was 33°), chosen from a search of 83 combinations against the echoed pad
  distance. Thumb pad to index pad: 63.2 mm open, 35.1 mm at pose 0.5, closest 0.68 mm at pose
  0.94. Rotating the thumb further out (abduction 40–55°) left the pads 9.7–14.1 mm apart.
  With `auto_fit` the small hand's pads come within 4.2 mm, the large hand's within 8.0 mm.
  (Replaced in 0.64.0 by the opposition rail.)

## Opposition rail (0.64.0)

*The figures in the list are those of 0.64.0; 0.65.0 moved the thumb closer to the wrist and changed
the rail and the rest pose (last paragraph of this section).*

The task: thumb and index close into a ring (the "OK" sign), the thumb's pad against the index's
pad with the thumb's tip joint bent and the web between them open, as in a tip-to-tip pinch.
The thumb keeps its length (`thumb_prox_len` 36 mm, `thumb_dist_len` 32 mm); it reaches the index
by turning, not by growing.

- **Thumb base on a rail.** The thumb's base joint is no longer on the palm: it is on a separate
  part, `thumb_shoe`, that slides on a curved rail round the palm's radial-palmar corner. The rail
  turns about a virtual axis that lies inside the palm block, outside the limb cavity
  (`thumb_opp_az` 157.7°, `thumb_opp_el` 11.1°, through a point `thumb_opp_centre` from the thumb base,
  not scaled by `auto_fit`). Over the shoe's path the palm is cut back to a seat; on the seat stand
  two ridges with a slot between them, and the shoe's groove runs on the ridges (`slide_clear`).
  At rest the shoe's trailing face lies against the end of the seat; at the end of its turn its
  leading face lies against a stop block on the rail.
- **One tendon, two stages.** The thumb tendon runs from the shoe down into the slot, wraps round
  the slot floor (radius `opp_rg`, 5.07 mm at the defaults) and leaves through a bore beyond the
  stop to the dorsal run. The shoe's return elastic wraps the other way and leaves through the palm
  wall behind the shoe (knot outside). Assumption: that elastic is weaker than the return of the
  thumb's own joints, so the tendon first turns the shoe to its stop (pose 0 to `thumb_opp_end`,
  0.79, `thumb_opp_turn` 78°) and only then flexes the thumb (`thumb_mcp_flex_max` 14°,
  `thumb_ip_flex_max` 10°). `opp_rg` is derived so that the wrap takes that share of the tendon's
  travel; the thumb needs 8.7 mm of tendon in all. This order is the model's schedule; whether the
  real parts follow it is a bench question.
- **Rest pose.** The thumb rests further out and turned (`thumb_pos_x` 64, `thumb_pos_z` 2.5,
  `thumb_standoff` 7, `thumb_abduction` 46°, `thumb_pitch` 15°, `thumb_opposition` 90°), chosen
  with the axis and the turn from a search against the echoed pad distance, the ring's roundness
  and the limb cavity.
- **Index.** The index's middle joint flexes 60° (`index_pip_flex_max`; the other fingers keep
  `pip_flex_max` 100°), so the index closes into a ring instead of a fist. All digits still close
  on one drive: the index closes in proportion over the whole pose.
- **Result.** Thumb pad to index pad: 67.8 mm open, 39.4 mm at pose 0.5, 1.35 mm at pose 0.78.
  With `auto_fit`: 2.8 mm on the small hand (palm 70 × 78 mm), 1.4 mm on the large hand
  (palm 100 × 112 mm). At pose 1 the index tip is 29.9 mm from the plates (it no longer curls
  under the palm). These are geometric measures, not evidence of grip function.
- **Parts.** New part `thumb_shoe` (prints on its proximal face). The palm loses the thumb's stub
  and gains the seat, ridges, slot, stop and the tendon and elastic bores; the palmar plates are
  trimmed along the shoe's path. With `joint_type = "pin"` the `thumb_base_pin` goes through the shoe.

**Thumb closer to the wrist (0.65.0).** The thumb base moved from 64 to 49 mm from the wrist axis
(`thumb_pos_x`). Over the residual palm there is no room for the 0.64.0 rail: its seat would have
cut into the limb cavity from about 60 mm on. A new search placed the rail axis further from the
thumb (`thumb_opp_centre` [−29.4, −45.8, −14.4] mm, `thumb_opp_az` 151.6°, `thumb_opp_el` −18.6°),
so the rail is a flatter arc (radius 55.7 mm at the thumb base) that runs diagonally down the radial
side of the palm, and the shoe turns 52° (`thumb_opp_turn`, end at pose 0.80). Rest pose:
`thumb_pos_z` 9, `thumb_standoff` 11, `thumb_abduction` 52°, `thumb_pitch` 23°, `thumb_opposition`
82°; `thumb_mcp_flex_max` 20°, `thumb_ip_flex_max` 5°. The slot floor radius `opp_rg` is 8.3 mm and
the thumb needs 9.4 mm of tendon. Thumb pad to index pad: 87.1 mm open, 35.0 mm at pose 0.5,
1.67 mm at pose 0.72; with `auto_fit` 5.8 mm (small hand) and 6.2 mm (large hand), worse than in
0.64.0 (2.8 and 1.4 mm): one set of rail values serves every size, and a refinement over the three
sizes found no better compromise. The interference view now also reports any part of the rail's seat
inside the limb cavity, and the thumb base must lie at least 4 mm beyond the cavity
(`thumb_x_e`, asserted; it was 12 mm when the thumb sat on the knuckle block). The rail sweeps are
built with enough fragments for chords of at most 0.05 mm at the ridges (`opp_fn`).

Assembly: [PEC HAND 2.0 assembly guide](pechand-v2-assembly.md).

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

![The hand with pin joints and with covered joints](../assets/site/v2/c8-hand-compare-half.jpg)

| | |
|---|---|
| ![Index finger with covered joints, open](../assets/site/v2/c7-finger-open.jpg) | ![Index finger with covered joints, closed](../assets/site/v2/c7-finger-closed.jpg) |

**Test coupon.** `flex_coupon_prox` and `flex_coupon_dist` are a crop of this hand's real index
middle joint, and `flex_strip_card` holds strips in four thicknesses, to tune the strip fit on the
bench before printing a hand.

| | |
|---|---|
| ![Coupon, open](../assets/site/v2/c1-open.jpg) | ![Coupon, fully flexed](../assets/site/v2/c2-flexed.jpg) |
| ![Coupon assembly: strips into the proximal slots from the side, distal piece slid on](../assets/site/v2/c3-insertion.jpg) | ![Section through a strip band at mid-flexion](../assets/site/v2/c4-section.jpg) |
| ![Strip card with four thickness steps](../assets/site/v2/c5-strip-card.jpg) | ![Coupon pieces and strip card on the bed](../assets/site/v2/c6-bed.jpg) |

**Return force.** With an assumed TPU 95A modulus of 20–60 MPa (not measured), the two strips
of a joint give an estimated 0.13–0.39 N·mm at the extension stop and 0.9–4.5 N·mm at full
flexion, with a largest bending strain of 16 %. That is likely less than the moment of a
phalanx's own weight, so whether the strips alone reopen the hand is the first bench question;
`flex_elastic` is the fallback.

## Checks recorded

Thumb closer to the wrist (0.65.0): the same nine configurations with the interference view now including the rail's seat against the limb cavity: every part watertight as one body, 0 mm³ at all five poses. Palm 69.9 cm³, `thumb_shoe` 3.45, `palm_plate` 2.35, `palm_cover` 2.65.

Opposition rail (0.64.0): export, mesh and interference (five poses, with the shoe checked against the palm, the plates, the gauntlet and every phalanx) with the copy of `tests/export_parts.sh` for the 2.0 parts, now with `thumb_shoe`, for the default (covered joints), `joint_type = "pin"`, left, elbow, humeral, shoulder, servo drive and the `auto_fit` small and large hands: every part watertight as one body, 0 mm³ at all five poses. Neither the shoe nor the thumb lies in the limb cavity at poses 0, 0.5, 0.79 and 1 (default hand); between the seat and the cavity at least 2 mm of palm remain at the defaults. Palm 66.9 cm³, `thumb_shoe` 2.59, `palm_plate` 2.37, `palm_cover` 2.65.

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
(`PECHAND_SCAD=openscad/pechandv2.scad`), for the right and left hand, the elbow, humeral and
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
- With `auto_fit` the thumb and index pads come within 5.8 mm on the small hand and 6.2 mm on the
  large hand (1.67 mm at the defaults).
- Opposition rail: nothing holds the shoe against being pulled off its seat (the tendon and the
  elastic pull it on; a keeper is to be designed); the turn-then-flex order rests on the
  elastic being weaker than the thumb's joint return; the index middle joint flexes only 60°, so
  the fist is less closed; the grasp of an upright glass was not checked with this thumb.
- The closed fingers curl below the palm (fingertips 15.6–21.9 mm from the plates at pose 1).
- `pechandv2.scad` does not yet have the closed upper arm of the shoulder variant (0.51.0).
