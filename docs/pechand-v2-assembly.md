<!-- pechand-version: 0.62.0 (2026-12-07) -->
# PEC HAND 2.0 — assembly guide (in development)

How the parts of `openscad/pechandv2.scad` go together, for the wrist-powered hand with covered
joints (`joint_type = "flex"`, the default). PEC HAND 2.0 is work in progress (see
[`pechand-v2.md`](pechand-v2.md)): its parts and this guide may still change. Like every output of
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

## What is different in 2.0

| | 1.x (`pechand.scad`) | 2.0 (`pechandv2.scad`, covered joints) |
|---|---|---|
| Finger and thumb joints | Printed snap pins (`<digit>_pin`, `thumb_base_pin`) and two knuckle rods (`knuckle_pin_r`, `knuckle_pin_u`) | No pins or rods. Each joint is a drum on its proximal part in a socket of its distal part, held by two TPU strips (`flex_strip`, 2 per joint, 20 per hand) |
| Finger base joints | Fingers hinge on the shared knuckle rods | Each finger slides onto its own stub on the palm |
| Thumb (0.62.0) | Two-motion thumb: `thumb_swivel` on `thumb_swivel_pin`, thumb pinned to the swivel with `thumb_base_pin` | The same swivel and swivel pin, with the pin heads sunk in the fork; the thumb slides onto a stub on the swivel; its base joint always has a hidden elastic cord |
| Return force | Elastic cord over the back of each digit | The strips (whether they reopen the hand alone is a bench question); optional hidden cord in closed tunnels (`flex_elastic`) |
| Grip pads | Flat pad bonded to the palmar flat | Domed pulp pad bonded into a pocket of the fingertip, flush with the flat; it covers the opening of the tendon tie bar |
| Palm underside | Two flat TPU plates (0.55.0) | The same two plates on the 2.0 palm: glued `palm_plate` over the pocket, removable `palm_cover` over the residual palm |
| Tendon windows | On the back of the palm | Under `palm_plate`, opened from the palmar side |
| Test pieces | `coupon`, `coupon_lid` | Also `flex_coupon_prox`, `flex_coupon_dist` (the index middle joint) and `flex_strip_card` (strips in four thicknesses) |

With `joint_type = "pin"` the 2.0 hand keeps pin joints: assemble the digits as in steps 1 and 2 of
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
| `palm` | 1 | As 1.x | On the palm's underside (`z_pb`) | Carries the four finger base-joint stubs, the swivel tongue and the knot post |
| `thumb_swivel`, `thumb_swivel_pin` | 1 each | As the digits | As exported | Carries the thumb's base-joint stub; the pin's heads sit sunk in the fork |
| `palm_plate`, `palm_cover` | 1 each | TPU 95A | Flat, as exported | As in 0.55.0 |
| `elastic_cap` | 1 (9 with `joint_type = "pin"` or `flex_elastic = true`) | As the digits | As exported | The one cap closes the knot pocket of the thumb's proximal phalanx |
| Pins and knuckle rods | — | — | — | Not used with covered joints, except `thumb_swivel_pin`; `wrist_pin` ×2 as in 1.x |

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
| ![Strip card with four thickness steps](../assets/site/v2/c5-strip-card.jpg) | ![Coupon assembly: strips into the proximal slots from the side, distal piece slid on](../assets/site/v2/c3-insertion.jpg) |

## 1. Wrist-powered hand, covered joints

**Step 1 — each digit (middle joints).** On the proximal phalanx, lay the head of a strip into each
of the two proximal strip slots beside the drum, from the side, as in the coupon image above. With
both strips in place and the joint straight, slide the distal phalanx onto the drum along the
proximal phalanx's axis: its socket takes the drum, the free strip ends go into the closed slots of
the distal part until their bulbs sit in their pockets, and its cheeks close the proximal slots over
the strip heads. Check that the joint moves freely between its stops. Repeat for the five digits
(the thumb's tip joint is built the same way).

![Step 1: one digit](../assets/assembly/pechand-v2-wrist-01-finger.png)

**Step 2 — digits to the palm (base joints).** Each finger's base joint is a stub on the palm with
the same drum and strip slots. Lay two strips into the slots of each stub, then slide the finger's
proximal phalanx onto its stub along the stub's axis. The thumb's base-joint stub is on
`thumb_swivel`: lay its two strips in, then thread the elastic cord (2.0 keeps it on this joint even
with `flex_elastic = false`) through the tunnel of the swivel, slide the thumb's proximal phalanx onto
the stub, knot the cord in the pocket on the back of the phalanx and press its `elastic_cap` in. Slide
the swivel's fork onto the palm's swivel tongue and push `thumb_swivel_pin` through until both heads
sit sunk in the fork; tie the cord's other end at the knot post on the radial palm wall. There are no
knuckle rods to fit. Check each joint between its stops, and that the swivel turns freely.

![Step 2: digits to the palm](../assets/assembly/pechand-v2-wrist-02-digits.png)

*Optional hidden elastic (`flex_elastic = true`).* The palm and each fingertip then have a knot
pocket on the back, closed by an `elastic_cap`, and closed tunnels under the hoods. Thread the
cord through the tunnels while the joints are assembled, knot it in the two pockets and press the
caps in. With `flex_elastic = false` (default) there is no cord.

**Step 3 — gauntlet.** In 2.0 the gauntlet arms go **outside** the palm lugs (the lugs lie at the
palm wall line, hidden under the arms). Push each wrist pin in from **inside** the palm, through the
lug and then the arm, until its barbs snap into the counterbore in the arm's outer face; the head
sits sunk in the lug's inner face. To take a pin out, press the barbs together from outside. (The
image holds the pins beside their places; the arrows show where they go, not the side they go in
from.)

![Step 3: gauntlet and wrist pins](../assets/assembly/pechand-v2-wrist-03-shell.png)

**Step 4 — tendons.** One tendon per digit, with the palmar plates still off: in at the fairlead at
the palm's proximal rim, along the closed run under the back of the hand to the bend. The access
window at each bend opens from the palmar side, inside the lightening pocket: take the tendon out
there and feed it on into the knuckle block. From the knuckle block it passes the base joint through
the slot in the drum, runs through the proximal phalanx, passes the middle joint through that drum's
slot, and ends at the tie bar in the pulp pocket of the fingertip, where it is knotted (the pad
covers it in step 8). Lead the free ends to the tensioner on the gauntlet. Knots and tensions as in
the reference, section 6.

![Step 4: tendons](../assets/assembly/pechand-v2-wrist-04-tendons.png)

**Step 5 — palmar plates.** With the tendons checked, glue `palm_plate` over the lightening pocket
(it closes the tendon windows), then snap the removable `palm_cover` in over the residual palm, as in
step 5 of the [1.x guide](pechand-assembly.md#1-wrist-powered-hand-arm_style--wrist-default). For
donning, `palm_cover` comes off, the residual palm and liner go into the palm shell, and
`palm_cover` is snapped back on under it; `palm_plate` stays glued.

![Step 5: palmar plates](../assets/assembly/pechand-v2-wrist-05-cover.png)

**Steps 6 and 7 — sliders and tensioner lid**, as steps 6 and 7 of the
[1.x guide](pechand-assembly.md#1-wrist-powered-hand-arm_style--wrist-default).

| | |
|---|---|
| ![Step 6: sliders](../assets/assembly/pechand-v2-wrist-06-sliders.png) | ![Step 7: lid](../assets/assembly/pechand-v2-wrist-07-lid.png) |

**Step 8 — pulp pads.** Bond each `<digit>_pad` into the pocket on the palmar flat of its fingertip,
bond face down, so that its edge lies flush with the flat and it covers the tie bar's opening
(adhesive as assumed in the reference BOM, to be checked on the bench). Fit straps and liner (not
drawn).

![Step 8: pulp pads](../assets/assembly/pechand-v2-wrist-08-pads.png)

![Assembled](../assets/assembly/pechand-v2-wrist-09-done.png)

## Pin joints (`joint_type = "pin"`)

The digits are assembled with pins and knuckle rods as in steps 1 and 2 of the 1.x guide. The
elastic cord runs over the back of each digit as in 1.x, but its knot pockets on the palm and on
each fingertip are closed by printed caps (`elastic_cap`, 9; the thumb's cord ends at the knot post
on the palm): knot the cord in the pocket, then
press the cap in until it sits on its ledge. Tendons, plates, sliders, lid and pads follow steps 4
to 8 above.

## Regenerating the images

```bash
OPENSCAD=/path/to/openscad tools/render/export_scene.sh /tmp/scene-v2 --v2-wrist
blender -b -P tools/render/render.py -- /tmp/scene-v2 /tmp/render pechand-v2-wrist build
# copy /tmp/render/pechand-v2-wrist-*.png to assets/assembly/
```

The strip card and coupon images are those of [`pechand-v2.md`](pechand-v2.md).
