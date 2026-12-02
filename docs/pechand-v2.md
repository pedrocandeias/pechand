<!-- pechand-version: 0.58.0 (2026-12-02) -->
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
`pechand-grip.jpg`, `pechand-macro.jpg` and `pechand-table.jpg`. The grip scene holds a slim 250 ml can
(Ø 53 mm) at pose 0.60, placed so that no part meets the can; in the exported meshes the pads stand 1.2 mm
(thumb) to 4.6 mm (middle, little) off its surface. The scenes illustrate the look of the device; they are
not evidence of grip function.

## On a person

| | |
|---|---|
| ![Render: PEC HAND 2.0 on a generated person](../assets/site/v2/person-wrist-front.jpg) | ![Render: gauntlet and hand, closer view](../assets/site/v2/person-wrist-close.jpg) |

Render: PEC HAND 2.0, wrist-powered variant, on a generated figure (MakeHuman/MPFB, male adult of 1700 mm) with the right hand absent at the wrist; the gauntlet is on the forearm, the hand at a relaxed pose, the straps are illustrative. A computer illustration, not a fitting. Made with `tools/render/person_wrist.py`
(the anatomy, placement rule and fit method are in its docstring). On this generated body the
gauntlet's inner faces stay 3.0–13.3 mm from the skin (median 8.0 mm, none inside it): the
generated forearm is slimmer than the model's default `forearm_sections`. This is a geometric
comparison with one generated body, not a fit.

## What changes from 0.52

| Area | 0.52 (`pechand.scad`) | 2.0 (`pechandv2.scad`) |
|---|---|---|
| Rest posture | Fingers nearly parallel | A cascade: flexion grows towards the little finger (`mcp_rest_ulnar_extra`, `pip_rest_extra`) |
| Palm | Widest at the wrist lugs, straight distal cut, five tendon windows on the back | Narrowest at the wrist, distal edge along the curved knuckle line (`palm_warp`), no openings on the back: the tendon windows open under `palm_cover` |
| Thumb | Abducted in the palm plane | Lower and turned towards the index; thumb and index pads meet within 0.40 mm at pose 0.70 (1.26 mm in 0.50.0) |
| Finger section | Near-round tube | Fuller on the palm side, narrower and flatter on the back (`dring()`); the print flat underneath is narrow and runs into the sides through elliptical corners (`finger_flat_w`, `finger_flat_w_pad`, `finger_flat_exp`) |
| Finger shape | Two straight blocks | Rounded segments that swell between the joints; the distal part reads as two segments with a crease (`finger_swell_h`, `finger_swell_w`, `finger_crease`) |
| Fingertip | Straight, flat grey pad plate | Curled towards the palm (`finger_tip_curl`), domed pulp recessed flush in a pocket (`pad_pocket`, `pad_dome`) |
| Joints | Pins, ears and tongues, proud heels and pin heads | Covered flexure joints (`joint_type = "flex"`): a drum under a hood and two TPU strips, no pins or knuckle rods; with `joint_type = "pin"` the pin joints with rounded heels and sunk wrist-pin heads |
| Wrist and gauntlet | Palm lugs outside the gauntlet arms; palm flared to 84 mm at the wrist | Palm lugs inside the gauntlet arms at the palm wall line (palm 72 mm at the wrist); no brim flare, smaller tensioner foot and tail, 16 × 3 mm strap slots |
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

Assembly: [PEC HAND 2.0 assembly guide](pechand-v2-assembly.md).

## Wrist and gauntlet

The palm lugs now lie at the palm wall line, inside the hinge arms of the gauntlet (and of the
forearm part in the elbow, transhumeral and shoulder variants), so the palm needs no flare at the
wrist and the lugs are hidden under the arms. The wrist pin goes in from inside the palm: its head
is sunk in the lug's inner face, its barbs sit in a counterbore in the arm's outer face. The
gauntlet has no brim flare, a smaller tensioner foot (3 mm instead of 8 mm each side) and tail
(8 mm instead of 14 mm), and 16 × 3 mm strap slots for 16 mm (5/8 in) hook-and-loop webbing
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
| Wrist flexion needed / range | 38.0° / 48° | unchanged |
| Donning gap between the innermost hinge parts | 64 mm | 64 mm |
| Volume: palm + gauntlet + palm_cover | 182.2 cm³ | 185.5 cm³ |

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
at all five poses. Grip metrics at the defaults: pinch 0.40 mm at pose 0.70; fingertip to palm at
pose 1 11.6 / 13.7 / 12.8 / 9.2 mm; tendon travel up to 17.1 mm of 19.5 mm available.

## Known limits so far

- With the pin joints the elastic cord over each joint stays visible; the covered joints remove it.
- Covered joints: the strips alone may not reopen the hand; seen from the palm, the strips show
  through windows of about 2.5 × 3 mm between the parts; the strip head is held over 2.2 mm; the
  distal strip end slides 7 mm into a closed slot while bent; with `flex_elastic` the cord's exit
  slot shows on the knuckle top late in flexion. Bench-test items.
- The wrist pin bears on 2.6 mm of the palm lug instead of 4 mm; the extension-stop face of the
  finger joints is 3.5–4.2 mm high; the pads stand 0.6 mm proud at their centre. These are
  bench-test items.
- With `auto_fit` the small hand pinches with a 3.5 mm gap (2.7 mm in 0.50.0).
- `pechandv2.scad` does not yet have the closed upper arm of the shoulder variant (0.51.0).
