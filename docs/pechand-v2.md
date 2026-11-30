<!-- pechand-version: 0.52.2 (2026-11-30) -->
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
| Joints | Proud heel, square corners, proud wrist-pin heads | Heel trimmed to the crown and rounded (`heel_round`), thinner gap, wrist-pin heads in counterbores |
| Elastics | Open knot pockets and grooves | Knot pockets closed by printed caps (`elastic_cap`); the cord over each joint is still visible |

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
4. **Covered joints** (in progress): flexure joints with TPU strips in slots under a continuous
   outer skin, so that no elastic cord crosses a joint; selectable against today's pin joints by a
   `joint_type` switch until the coupon has been tried on the bench.

![Flexure-joint test coupon](../assets/site/v2/flex-coupon.jpg)

## Checks recorded

Each phase was checked with a copy of `tests/export_parts.sh` that adds the 2.0 parts
(`PECHAND_SCAD=openscad/pechandv2.scad`), for the right and left hand, the elbow, humeral and
shoulder variants, the servo drive, and an `auto_fit` small (palm 70 × 78 mm) and large (palm
100 × 112 mm) hand: every part exported watertight as one body and the interference was 0 mm³
at all five poses. Grip metrics at the defaults: pinch 0.40 mm at pose 0.70; fingertip to palm at
pose 1 11.6 / 13.7 / 12.8 / 9.2 mm; tendon travel up to 17.1 mm of 19.5 mm available.

## Known limits so far

- The elastic cord over each joint stays visible with the pin joints; hiding it needs the covered
  joints of phase 4.
- The wrist pin bears on 2.6 mm of the palm lug instead of 4 mm; the extension-stop face of the
  finger joints is 3.5–4.2 mm high; the pads stand 0.6 mm proud at their centre. These are
  bench-test items.
- With `auto_fit` the small hand pinches with a 3.5 mm gap (2.7 mm in 0.50.0).
- The flexure-joint coupon does not fit the index of the small hand: its strip and slot sizes do
  not scale, and the wall beside the slot would be 0.59 mm.
- `pechandv2.scad` does not yet have the closed upper arm of the shoulder variant (0.51.0).
