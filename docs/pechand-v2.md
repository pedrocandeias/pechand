<!-- pechand-version: 0.53.0 (2026-11-30) -->
# PEC HAND 2.0 — in development

PEC HAND 2.0 is a redesign of the hand for a more natural look. It is developed in
`openscad/pechandv2.scad`, a copy of `openscad/pechand.scad` taken at 0.50.0. **It is work in
progress:** the released model, the STL files and the documents describe `pechand.scad`; nothing
in 2.0 is final, and its parameters and parts may still change. The FreeCAD port follows at the
end of 2.0. As for 0.52, the checks below are digital (export, mesh, interference, echoed grip
metrics); physical status is the author's to record.

Order of work: the hand first (this document), then the shoulder variant (the closed upper arm
of 0.51.0, an arm split into as many parts as needed to fit any adult), then the FreeCAD port.

The ideas learned from the Kwawu arm (Jacquin Buchanan) are listed in `docs/third-party.md`; no
Kwawu geometry, code or dimensions were copied.

![Back of the hand: 0.50.0, end of phase 2, phase 3](../assets/site/v2/compare-dorsal.jpg)

## What changes from 0.52

| Area | 0.52 (`pechand.scad`) | 2.0 (`pechandv2.scad`) |
|---|---|---|
| Rest posture | Fingers nearly parallel | A cascade: flexion grows towards the little finger (`mcp_rest_ulnar_extra`, `pip_rest_extra`) |
| Palm | Widest at the wrist lugs, straight distal cut, five tendon windows on the back | Narrowest at the wrist, distal edge along the curved knuckle line (`palm_warp`), no openings on the back: the tendon windows open under `palm_cover` |
| Thumb | Abducted in the palm plane | Lower and turned towards the index; thumb and index pads meet within 0.40 mm at pose 0.70 (1.26 mm in 0.50.0) |
| Finger section | Near-round tube | Fuller on the palm side, narrower and flatter on the back (`dring()`) |
| Finger shape | Two straight blocks | Rounded segments that swell between the joints; the distal part reads as two segments with a crease (`finger_swell_h`, `finger_swell_w`, `finger_crease`) |
| Fingertip | Straight, flat grey pad plate | Curled towards the palm (`finger_tip_curl`), domed pulp recessed flush in a pocket (`pad_pocket`, `pad_dome`) |
| Joints | Pins, ears and tongues, proud heels and pin heads | Covered flexure joints (`joint_type = "flex"`): a drum under a hood and two TPU strips, no pins or knuckle rods; with `joint_type = "pin"` the pin joints with rounded heels and sunk wrist-pin heads |
| Elastics | Open knot pockets and grooves, cords over the back | None with covered joints (optional hidden cord, `flex_elastic`); with pin joints, knot pockets closed by printed caps (`elastic_cap`) and the cord over each joint still visible |

![Fingers close-up: 0.50.0, end of phase 2, phase 3](../assets/site/v2/compare-close-three.jpg)

![Index finger: phase 2 against phase 3, with sections](../assets/site/v2/finger.jpg)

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
