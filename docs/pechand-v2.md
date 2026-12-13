<!-- pechand-version: 0.66.3 (2026-12-12) -->
# PEC HAND 2.0 — in development

From 0.66.0, PEC HAND 2.0 is the hand of the reference model with a more human skin. It keeps
the mechanics of `openscad/pechand.scad` at 0.66.0 (printed pins, ears and tongues, elastic cord
return, the two-motion swivel thumb, the dorsal tendon runs, the tensioner block) and changes only
what the hand looks like: no openings, covered joints, nails, rounded fingers. It is developed in
`openscad/pechandv2.scad`. **It is work in progress:** its parameters and parts may still change,
and the checks below are digital (export, mesh, interference, echoed grip metrics); physical status
is the author's to record.

The redesigned hand that was called 2.0 until 0.66.0 (covered flexure joints with TPU strips, the
thumb after the user's reference hand, contact between the digits) is now PEC HAND 2.1:
[pechand-v21.md](pechand-v21.md), `openscad/pechandv21.scad`.

**How the file was made.** `pechandv2.scad` is `pechand.scad` of 0.65.2 (commit 7423def) with the
skin of the 2.0 development file merged in with `git merge-file`: 0.51.1 (palm plan shape, closed
back, sunk wrist-pin heads, rest cascade) and 0.52.0 (finger section, segments, curled fingertip,
pulp pads, elastic caps), then the nail outline of 0.59.0, then the work of 0.66.0 below. In 0.66.1
the thumb moved to its place and lengths of `pechand.scad` 0.66.0 (`thumb_pos_x` 38, phalanges 32
and 28 mm), with that release's two fixes for coincident faces, so the mechanics are those of
`pechand.scad` 0.66.0. The
flexure joints, the flex coupons and the 2.1 thumb were left out. The ideas learned from the Kwawu
arm (Jacquin Buchanan) are listed in `docs/third-party.md`; no Kwawu geometry, code or dimensions
were copied.

## What changes from the reference model

| Area | `pechand.scad` 0.66.0 | 2.0 (`pechandv2.scad`) |
|---|---|---|
| Mechanics | Pins, ears and tongues; elastic cords; swivel thumb; dorsal tendon runs | Unchanged |
| Palm, palmar side | Deeper under the plates, with a heel slope towards the wrist | One flat plane from the wrist rim to the knuckles (`deep()` constant, `palm_arch_angle` 0), so that the palm can be thermoformed open later to fit a residual hand |
| Palm, back | Five tendon access windows on the back | No openings: the access windows are drilled from the palmar side, inside the lightening pocket under `palm_plate` (thumb: none, its passage lies in the rib) |
| Palm cover | 20 Ø3 ventilation holes | No holes by default (`cover_vent` false; true restores them) |
| Palm shape | Widest at the wrist lugs | Narrowest at the wrist, distal edge along the knuckle line (`palm_warp`), wrist-pin heads sunk in counterbores (`wrist_head_seat`) |
| Rest posture | Fingers nearly parallel | Graded cascade towards the little finger (`mcp_rest_ulnar_extra` 5°, `pip_rest_extra` [0, 3, 6, 9]°) |
| Finger section and shape | Near-round blocks | Fuller on the palm side, narrower back (`dring()`), segments that swell between the joints, a crease on the distal part (`finger_swell_h`, `finger_swell_w`, `finger_crease`) |
| Fingertip | Straight, flat pad plate | Curled towards the palm (`finger_tip_curl` 20°), domed pulp flush in a pocket (`pad_pocket`, `pad_dome`), the tendon knot under the pad, a nail outline drawn as a 0.6 × 0.4 mm groove (`nail_depth`, `nail_w`) |
| Joints | Open slot on the back of each joint, tongue and gap visible | Covered: the tongue's knuckle round is 1.35 mm smaller and the next part closes over it with a 1 mm hood that stays within the ear radius, flush with the skin; behind the axis the slot stays open up to the round's top, so the part still slides on from behind (`joint_hood_t`; 0 restores the open joints) |
| Elastic cord | Open grooves and knot pockets, the cord over every joint | Closed tunnels from the palm to each fingertip; at each joint the cord wraps the smaller knuckle round in a groove under the hood; ten knot pockets closed by printed caps (`elastic_cap`): four on the palm (tilted flush with the knuckle slope, `pocket_slope`), five fingertips and the thumb's post |
| Thumb swivel link | Open elastic groove on its back | Closed tunnel from the cord's entry to the thumb base |
| Thumb orientation | The pulp faces the palm, as on the fingers | Turned 45° about its own long axis at the base joint (`thumb_roll` −45): the nail faces outwards and the pulp towards the fingers, as in a human thumb; the base joint axis turns with it, so the thumb flexes towards the fingers; the link's cut for the thumb's ears runs 14 mm further along the phalanx |
| Thumb swivel link and its support | A flat plate with square edges; the palm's support a cylinder with square rims | A slab round at both ends with rounded rims (`thumb_link_round` 3 mm), ending 3 mm short of the base joint axis; the base joint's tongue is trimmed to the link and its knuckle round, so the turned thumb's tongue does not stand out; the support on the palm has the same rounded rims |

| Metric (defaults, echoed) | `pechand.scad` 0.66.0 | 2.0 |
|---|---|---|
| Tendon travel needed, index / little / thumb | 16.4 / 16.2 / 18.7 mm | 17.1 / 14.9 / 18.7 mm |
| Wrist flexion needed for full closure | 45.7° of 48° | 45.7° of 48° |
| Thumb pad to index pad: open / pose 0.5 / closest | 67.3 / 90.1 / 26.7 mm | 57.5 / 82.9 / 19.2 mm |
| Thumb pad to little-finger pad: open / closest | 92.8 / 63.2 mm | 78.9 / 67.0 mm |
| Fingertip to palm underside at pose 1 (index … little) | 17.9 / 20.7 / 19.1 / 13.8 mm | 11.6 / 13.7 / 12.2 / 10.4 mm |

The little finger closes 6° less than the others at its base joint (`little_mcp_flex_cut`): with
the flat palm and the fuller fingertip it touched the palm at pose 1 with 4° and 5°.

## Phases (0.66.0)

1. **Palm (A).** No dorsal openings: the access windows move under the palm plates; the cover
   has no vents by default; the 0.51.1 palm shape and sunk wrist-pin heads.
2. **Fingers (B).** Section, segments, curled fingertip, pulp pads and elastic caps of 0.52.0;
   nails of 0.59.0.
3. **Joints (C).** Covered middle joints, knuckles and thumb base (`joint_hood_t`), with the
   elastic in closed tunnels and grooves under the hoods.
4. **Tendon openings (D).** The palm's knot pockets lie flush with the skin. Kept on purpose: the
   palmar slit of each joint (about 1.6 mm wide), where the tendon drops towards the palm as the
   joint flexes; closing it would change the tendon's lever arm and travel, i.e. the mechanics.
   The tendon exits at the wrist rim stay; the tendons run from there to the tensioner.
5. **Thumb (E).** The swivel link's elastic runs in a tunnel; the knot pocket on top of the
   elastic post is closed by a cap (post radius `sw_post_r` 4.05 mm, was 3.85). Kept: the tendon
   groove round the swivel boss (it sequences the thumb's two motions) and the sunk pin heads.
6. **Flat palmar side.** See the table above.

## Assembly

[PEC HAND 2.0 assembly guide](pechand-v2-assembly.md): the 1.x guide with the differences of
2.0 (elastic through tunnels, caps, access windows under the plates).

## Checks recorded

0.66.3 (thumb of `pechand.scad` 0.66.0, `thumb_roll` −45, rounded thumb link): `PECHAND_SCAD=openscad/pechandv2.scad tests/export_parts.sh` (which adds
`elastic_cap` when the model has it) for right, left, the `auto_fit` small (70 × 78 mm) and large
(100 × 112 mm) hands, elbow, humeral, shoulder and servo drive. All except the large hand: every
part watertight as one body, 0 mm³ at all five poses (the thumb/index pair to pose 0.5, as the
script checks it). Large hand: see the limits.

## Known limits so far

- **Large `auto_fit` hand (100 × 112 mm).** With `thumb_roll` −45: interference 141.4 mm³ at pose 0 (the
  turned thumb on the radial side of the palm beside the index), 2.2–2.5 mm³ at poses 0.25–1 (12.4 mm³ at pose 1
  before the rounded link of 0.66.3); with the thumb unturned it was 21.8 mm³ at pose 0 (thumb on the index) and
  198.7 mm³ at pose 1 (the folded thumb in the lower half of the swivel fork, whose height follows
  the thumb width, 27 mm). `pechand.scad` 0.65.2 and 0.66.0 fail the same
  configuration (0.66.0: 147 mm³ in its interference view at pose 1). Clearing it
  by `thumb_pitch`, `thumb_standoff` and `thumb_swing_max` alone took the thumb's opposition away;
  it needs a change to the swivel thumb's mechanics and is recorded as a limit inherited from the reference model.
- **Elastic threading.** The cord runs through closed tunnels about 40 mm long on the proximal
  phalanx and about 30 mm from the palm pocket to the knuckle; threading it is harder than over
  open grooves. Bench item.
- **Thermoforming.** The flat palmar side is for the author's process of thermoforming the palm
  open to fit a residual hand; nothing in the model checks the formed shape, the material's
  behaviour or the wall thickness after forming.
- **Palmar slits** at the joints and the tendon exits at the wrist rim stay visible (phase D).
- **Covered joints.** With the joint flexed, the top of the smaller knuckle round shows; the hood
  is 1 mm thick; the cord bears on the groove floor round the knuckle. Bench items.
- The wrist pin bears on 2.6 mm of the palm lug instead of 4 mm; the pads stand 0.6 mm proud at
  their centre. Bench items.
