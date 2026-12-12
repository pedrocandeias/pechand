<!-- pechand-version: 0.66.0 (2026-12-11) -->
# PEC HAND 2.1 — assembly guide (in development)

How the parts of `openscad/pechandv21.scad` go together, for the wrist-powered hand with covered
joints (`joint_type = "flex"`, the default). PEC HAND 2.1 is work in progress (see
[`pechand-v21.md`](pechand-v21.md); until 0.66.0 this model and this guide were PEC HAND 2.0): its parts and this guide may still change. Like every output of
this project it describes an experimental bench prototype that needs physical testing and
professional assessment before use on a person.

This guide covers **what differs from 1.x**. Steps that are the same link to the 1.x
[visual assembly guide](pechand-assembly.md) and to section 6 of
[`pechand-reference.md`](pechand-reference.md) (pin types, tendon threading, knots, adjustment,
purchased items) instead of repeating them.

How to read the images: as in the 1.x guide. Parts already assembled are in place; parts added in
a step are held off their places along the direction they go in, with a red arrow. The images are
Blender renders of the model's own parts (`tools/render/render.py`, `build` mode). The TPU strips
of the covered joints lie inside the parts and are **not drawn** in the hand images (the coupon
images show them); elastic cords, straps, liner and M3 adjusters are not drawn either. Colours
are presentation choices. The images show a right hand; a left hand is the mirror image.

## What is different in 2.1

| | 1.x (`pechand.scad`) | 2.1 (`pechandv21.scad`, covered joints) |
|---|---|---|
| Finger and thumb joints | Printed snap pins (`<digit>_pin`, `thumb_base_pin`) and two knuckle rods (`knuckle_pin_r`, `knuckle_pin_u`) | No pins or rods. Each joint is a drum on its proximal part in a socket of its distal part, held by two TPU strips (`flex_strip`, 2 per joint, 20 per hand) |
| Finger base joints | Fingers hinge on the shared knuckle rods | Each finger slides onto its own stub on the palm |
| Return force | Elastic cord over the back of each digit | The strips (whether they reopen the hand alone is a bench question); optional hidden cord in closed tunnels (`flex_elastic`) |
| Grip pads | Flat pad bonded to the palmar flat | Domed pulp pad bonded into a pocket of the fingertip, flush with the flat; it covers the opening of the tendon tie bar |
| Palm underside | Two flat TPU plates (0.55.0) | The same two plates on the 2.1 palm: glued `palm_plate` over the pocket, removable `palm_cover` over the residual palm |
| Tendon windows | On the back of the palm | Under `palm_plate`, opened from the palmar side |
| Test pieces | `coupon`, `coupon_lid` | Also `flex_coupon_prox`, `flex_coupon_dist` (the index middle joint) and `flex_strip_card` (strips in four thicknesses) |

With `joint_type = "pin"` the 2.1 hand keeps pin joints: assemble the digits as in steps 1 and 2 of
the [1.x guide](pechand-assembly.md#1-wrist-powered-hand-arm_style--wrist-default) and see
[Pin joints](#pin-joints-joint_type--pin) below for the elastic caps.

### Parts and printing (differences only)

| Part | Count | Material (assumed) | Print orientation | Note |
|---|---|---|---|---|
| `flex_strip` | 20 | TPU 95A | On edge, as exported | Thickness step chosen with the strip card (`flex_strip_step`) |
| `flex_strip_card` | 1 | TPU 95A | As exported | Fit test, before the strips |
| `flex_coupon_prox`, `flex_coupon_dist` | 1 each | As the digits | On their palmar flat | Fit test of one real joint |
| `<digit>_prox`, `<digit>_dist` | 5 each | As 1.x | On the palmar flat | Drums and sockets print with the part; no support inside the strip slots |
| `<digit>_pad` | 5 | TPU 95A | Bond face down, domed face up | Pulp pads |
| `palm` | 1 | As 1.x | On the palm's underside (`z_pb`) | Carries the five base-joint stubs |
| `palm_plate`, `palm_cover` | 1 each | TPU 95A | Flat, as exported | As in 0.55.0 |
| `elastic_cap` | 10 | As the digits | As exported | Only with `joint_type = "pin"` or `flex_elastic = true` |
| Pins and knuckle rods | — | — | — | Not used with covered joints; `wrist_pin` ×2 as in 1.x |

Materials are those assumed in the reference BOM; the TPU grade, the strip fit and the adhesive are
bench-test items (no strength claim).

## Before starting

Print and use the 1.x calibration coupon, set the clearances, print the parts and clear every
tendon passage, as in the 1.x guide.

**Strip fit test.** Print `flex_coupon_prox`, `flex_coupon_dist` and `flex_strip_card` first. The
card holds strips in four thickness steps (−0.05, 0, +0.05 and +0.1 mm per face). Assemble the
coupon as in step 1 below with each step in turn and choose the thinnest strips that stay in their
slots and let the joint move between its stops. Set `flex_strip_step` to that step and print the 20
`flex_strip` parts.

| | |
|---|---|
| ![Strip card with four thickness steps](../assets/site/v21/c5-strip-card.jpg) | ![Coupon assembly: strips into the proximal slots from the side, distal piece slid on](../assets/site/v21/c3-insertion.jpg) |

## 1. Wrist-powered hand, covered joints

**Step 1 — each digit (middle joints).** On the proximal phalanx, lay the head of a strip into each
of the two proximal strip slots beside the drum, from the side, as in the coupon image above. With
both strips in place and the joint straight, slide the distal phalanx onto the drum along the
proximal phalanx's axis: its socket takes the drum, the free strip ends go into the closed slots of
the distal part until their bulbs sit in their pockets, and its cheeks close the proximal slots over
the strip heads. Check that the joint moves freely between its stops. Repeat for the five digits
(the thumb's tip joint is built the same way).

![Step 1: one digit](../assets/assembly/pechand-v21-wrist-01-finger.png)

**Step 2 — digits to the palm (base joints).** Each finger's base joint is a stub on the palm with
the same drum and strip slots. Lay two strips into the slots of each stub, then slide the finger's
proximal phalanx onto its stub along the stub's axis; the thumb goes onto its stub at the thumb base
the same way. There are no knuckle rods or pins to fit. Check each joint between its stops.

![Step 2: digits to the palm](../assets/assembly/pechand-v21-wrist-02-digits.png)

*Optional hidden elastic (`flex_elastic = true`).* The palm and each fingertip then have a knot
pocket on the back, closed by an `elastic_cap`, and closed tunnels under the hoods. Thread the
cord through the tunnels while the joints are assembled, knot it in the two pockets and press the
caps in. With `flex_elastic = false` (default) there is no cord.

**Step 3 — gauntlet.** In 2.1 the gauntlet arms go **outside** the palm lugs (the lugs lie at the
palm wall line, hidden under the arms). Push each wrist pin in from **inside** the palm, through the
lug and then the arm, until its barbs snap into the counterbore in the arm's outer face; the head
sits sunk in the lug's inner face. To take a pin out, press the barbs together from outside. (The
image holds the pins beside their places; the arrows show where they go, not the side they go in
from.)

![Step 3: gauntlet and wrist pins](../assets/assembly/pechand-v21-wrist-03-shell.png)

**Step 4 — tendons.** One tendon per digit, with the palmar plates still off: in at the fairlead at
the palm's proximal rim, along the closed run under the back of the hand to the bend. The access
window at each bend opens from the palmar side, inside the lightening pocket: take the tendon out
there and feed it on into the knuckle block. From the knuckle block it passes the base joint through
the slot in the drum, runs through the proximal phalanx, passes the middle joint through that drum's
slot, and ends at the tie bar in the pulp pocket of the fingertip, where it is knotted (the pad
covers it in step 8). Lead the free ends to the tensioner on the gauntlet. Knots and tensions as in
the reference, section 6.

*Thumb tendon (0.66.0).* The thumb's base lies beside the residual palm, so its tendon does not
pass the bend window: from the bend on the back it runs down a closed bore inside the rib on the
radial side of the palm to the thumb's base block. Push it from the dorsal run down the rib to the
base (a stiff leader, such as a length of fishing line, helps), then on through the drum slot into
the thumb.

![Step 4: tendons](../assets/assembly/pechand-v21-wrist-04-tendons.png)

**Step 5 — palmar plates.** With the tendons checked, glue `palm_plate` over the lightening pocket
(it closes the tendon windows), then snap the removable `palm_cover` in over the residual palm, as in
step 5 of the [1.x guide](pechand-assembly.md#1-wrist-powered-hand-arm_style--wrist-default). For
donning, `palm_cover` comes off, the residual palm and liner go into the palm shell, and
`palm_cover` is snapped back on under it; `palm_plate` stays glued.

![Step 5: palmar plates](../assets/assembly/pechand-v21-wrist-05-cover.png)

**Steps 6 and 7 — sliders and tensioner lid**, as steps 6 and 7 of the
[1.x guide](pechand-assembly.md#1-wrist-powered-hand-arm_style--wrist-default).

| | |
|---|---|
| ![Step 6: sliders](../assets/assembly/pechand-v21-wrist-06-sliders.png) | ![Step 7: lid](../assets/assembly/pechand-v21-wrist-07-lid.png) |

**Step 8 — pulp pads.** Bond each `<digit>_pad` into the pocket on the palmar flat of its fingertip,
bond face down, so that its edge lies flush with the flat and it covers the tie bar's opening
(adhesive as assumed in the reference BOM, to be checked on the bench). Fit straps and liner (not
drawn).

![Step 8: pulp pads](../assets/assembly/pechand-v21-wrist-08-pads.png)

![Assembled](../assets/assembly/pechand-v21-wrist-09-done.png)

## Pin joints (`joint_type = "pin"`)

The digits are assembled with pins and knuckle rods as in steps 1 and 2 of the 1.x guide. The
elastic cord runs over the back of each digit as in 1.x, but its knot pockets on the palm and on
each fingertip are closed by printed caps (`elastic_cap`, 10): knot the cord in the pocket, then
press the cap in until it sits on its ledge. Tendons, plates, sliders, lid and pads follow steps 4
to 8 above.

## Regenerating the images

```bash
OPENSCAD=/path/to/openscad tools/render/export_scene.sh /tmp/scene-v2 --v2-wrist
blender -b -P tools/render/render.py -- /tmp/scene-v2 /tmp/render pechand-v2-wrist build
# copy /tmp/render/pechand-v2-wrist-*.png to assets/assembly/ as pechand-v21-wrist-*.png
```

The strip card and coupon images are those of [`pechand-v21.md`](pechand-v21.md).
