<!-- pechand-version: 0.57.0 (2026-12-02) -->
# PEC HAND 2.0 — bench ergonomic test protocol: wrist and gauntlet

A plan for testing the 2.0 wrist joint and gauntlet (sunk hinge, slimmer gauntlet; see
[`pechand-v2.md`](pechand-v2.md#wrist-and-gauntlet)) on a forearm model and, later, on a person.
**It records no results.** The digital checks of the model are listed in `pechand-v2.md`; whether
the device is comfortable, holds, or works is what these tests are for, and their results are the
author's to record.

PEC HAND is an experimental bench prototype. Tests on a person should be planned and supervised
by a qualified professional (prosthetist, occupational therapist or physician), with the person's
informed consent. Stop a test at once on pain, numbness, tingling, skin damage or redness that
does not fade (see T5). Start every test on a forearm model or a mock-up, never with an untested
print on a person.

## Before the tests

Record for the parts tested: the model version and parameters (at least `wrist_width`,
`wrist_thick`, `forearm_sections`, `pad_t`, `shell_t`, `arm_t`, `lug_t_ref`, `strap_w`,
`strap_t`, `gauntlet_strap_w`, `gauntlet_strap_t`, `wrist_flex_max`), printer, material, layer height, wall count and infill, the liner
(material and thickness), the straps (width, type) and the pins (printed snap pin, size).

Measure the forearm or the model with a tape and calipers at the same stations as the model's
inputs: width and thickness at the wrist crease (the hinge axis) and at the `forearm_sections`
distances. Compare them with the parameters: a difference of more than about 3 mm at any station
is a reason to re-export the parts before testing. Mark the estimated wrist flexion axis on the
skin or the model (on both sides).

## Tests

| ID | What | How | Record |
|---|---|---|---|
| T1 | Fit at rest | Put the device on with the liner. Check that the hinge axis lies over the marked wrist axis, the gauntlet rim and the palm rim do not press, and the arms do not touch the liner. Measure the gap between the gauntlet's distal rim and the palm's rim on the back of the wrist | Axis offset (mm, front/back, up/down); contact points; rim gap (mm) |
| T2 | Donning and doffing | With `palm_cover` off, put the residual hand into the palm shell from the palmar side, strap the gauntlet, snap `palm_cover` on. Then take it off. Three trials each, one-handed (the other hand only) and with help | Time per trial (s); steps that needed the other hand or help; any part that had to be forced; drops |
| T3 | Wrist flexion achieved | With a goniometer on the marked axis, measure the active wrist flexion reached with the device on, from straight, and the finger closure at that angle (fingertip-to-palm gap per finger, or the pose reached) | Flexion achieved (deg) vs needed for full closure (model: 38.0°) and range (`wrist_flex_max` 48°); fingertip gaps (mm) |
| T4 | Hinge rubbing | Mark the arm and lug faces with a washable marker or dust them with talc. Do 50 slow flexion–extension cycles over the full range. Look for witness marks on the liner, the skin and the parts | Where marks are; whether the arms touch the liner or skin; noises; play at the pins |
| T5 | Comfort and pressure | Wear the device for 15 min sitting, then 15 min with a light task (lifting a 200 g cup to the mouth 20 times). Take it off and mark red areas at once; time how long each takes to fade. Ask for a 0–10 discomfort score at 5, 15 and 30 min | Map of red areas; fading time per area (a mark that lasts more than about 20 min ends the test); discomfort scores; numbness or tingling (stop) |
| T6 | Straps | Draw a line on the skin or model at the gauntlet's proximal rim. After T4 and T5, measure how far the rim has moved. Note how easy each strap is to tighten one-handed | Migration (mm); slip; strap pressure points; ease (easy / with effort / not possible) |
| T7 | Look | Photograph the device on the forearm from the back, the side and the palm, at rest and at full flexion, next to the other forearm and hand at the same distance and light | Photos; silhouette width at the wrist (mm, from the photo with a scale) vs the other wrist; observer remarks (optional) |
| T8 | Parts after the tests | Inspect the wrist pins, lugs, arms, palm_cover snap and strap slots | Cracks, whitening, wear, loose pins, a cover that no longer snaps |

## Record sheet

Copy one sheet per session.

```
PEC HAND 2.0 wrist/gauntlet test — date ______  tester ______  supervisor ______
Model version ______  parameters changed from default ______
Forearm: model / person (consent on file: y/n)   side: R / L
Measured: wrist w ____ t ____ mm   sections ____ / ____ / ____ mm
Liner ______ mm   straps ______ mm   material/infill ______

T1  axis offset ____ mm   contact points ______________   rim gap ____ mm
T2  don (s): ___ ___ ___   doff (s): ___ ___ ___   help needed at: ______________
T3  flexion achieved ____ deg (needed 38.0, range 48)   fingertip gaps ____ ____ ____ ____ mm
T4  witness marks at ______________   arm on liner/skin: y/n   play/noise ______
T5  discomfort 5' __ 15' __ 30' __   red areas ______________   fading ____ min   stop: y/n
T6  migration ____ mm   slip y/n   strap pressure ______   ease ______
T7  photos taken y/n   wrist silhouette ____ mm (other wrist ____ mm)   remarks ______
T8  damage ______________
Notes ____________________________________________________________
```

## What a result would change

| Result | Parameter or part to look at |
|---|---|
| Hinge axis off the anatomical wrist by more than a few mm (T1) | Re-measure `wrist_thick` and the axis height; the axis position in the model is set by the limb section at the hinge |
| Rim pressure at the gauntlet's distal or proximal end (T1, T5) | `forearm_sections` (measured again), `pad_t`, `rim_round`, `brim_flare` |
| Arms or lugs touch the liner or skin, witness marks (T4) | `pad_t` at the wrist, `arm_gap`, `wrist_width` |
| Flexion achieved below the 38° needed for full closure (T3) | Tensioner adjustment first; then the tendon path or `wrist_flex_max`; report the achieved angle |
| Donning needs help or force (T2) | `palm_cover` snap (`cover_lip`, `cover_fit`), `palm_cover_start`, strap layout |
| Gauntlet migrates or straps slip (T6) | `gauntlet_strap_w`, `gauntlet_strap_t` (16 × 3 mm slots for 16 mm webbing), strap positions, liner friction |
| Wrist still looks too wide (T7) | The hinge width is set by the printed pin and its minimum bearing (see `pechand-v2.md`, wrist and gauntlet) |
| Cracks or wear at pins, lugs or arms (T8) | `lug_t_ref`, `lug_r_ref`, `arm_t`, `wrist_pin_d_ref`, material and print orientation |
