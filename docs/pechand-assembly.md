<!-- pechand-version: 0.61.0 (2026-12-06) -->
# PEC HAND — visual assembly guide

Step-by-step images of how the printed parts go together, for the four variants selected by
`arm_style`. This guide shows **order and direction only**. The full instructions (pin
types, tendon threading, knots, adjustment, purchased items) are in section 6 of
[`pechand-reference.md`](pechand-reference.md); the motorised pod has its own illustrated
steps in section 8 of [`pechand-electronics.md`](pechand-electronics.md).

How to read the images:

- Parts already assembled are in place. Parts added in the step are held off their places
  along the direction they go in, and a red arrow shows that direction.
- The images are Blender renders of the model's own parts, made by
  `tools/render/render.py` in `build` mode. Hinge pins are drawn as the printed snap pins and tendons
  as red lines. The elastic return cords, the straps, the liner, the M3 adjusters, the
  control cable, the harness, and the wires and screws of the shoulder device are **not
  drawn**. Its servos, board, cell, button and switch are simple shapes of the assumed sizes.
- Colours are presentation choices and say nothing about materials.
- The images show a right hand. A left hand is the mirror image.

Before starting: print and use the calibration coupon, set the clearances, print the parts,
remove supports and clear every tendon passage (reference, sections 6 to 8).

## 1. Wrist-powered hand (`arm_style = "wrist"`, default)

**Step 1 — each digit.** Push the distal phalanx onto the proximal phalanx and join them
with the middle-joint pin from the side. Repeat for the five digits and check that each
joint moves freely between its stops.

![Step 1: one digit](../assets/assembly/pechand-wrist-01-finger.png)

**Step 2 — digits to the palm.** Bring the four fingers and the thumb to their knuckles.
Push the index+middle pin in from the thumb side, the ring+little pin from the other side,
and pin the thumb to its swivel, then slide the swivel's fork onto the palm's swivel tongue and pin it
(the pin goes in from either side).

![Step 2: digits and knuckle pins](../assets/assembly/pechand-wrist-02-digits.png)

Now fit the elastic cord along the back of each digit (not drawn; reference, section 6,
step 6).

**Step 3 — gauntlet.** Put the two gauntlet arms inside the palm lugs and push a wrist pin
in from outside each lug.

![Step 3: gauntlet and wrist pins](../assets/assembly/pechand-wrist-03-shell.png)

**Step 4 — tendons.** Thread one tendon per digit: in at the fairlead at the palm's proximal
rim, along the back of the hand, down through the knuckle, through both phalanges, and tie
it at the fingertip anchor. The thumb tendon leaves the back of the hand at the radial edge and
runs down the rib on the outside of the radial wall to a guide beside the swivel, round the
swivel's boss and along its link to the thumb's base joint. Lead the free ends to the tensioner on the gauntlet.

![Step 4: tendons](../assets/assembly/pechand-wrist-04-tendons.png)

**Step 5 — palmar plates.** With the tendons checked, glue the TPU plate over the lightening
pocket (`palm_plate`) to the land round the pocket mouth, flush with the palm's underside
(adhesive assumed in the reference BOM, to be checked on the bench). Then press the removable
plate (`palm_cover`) up into the mouth over the residual palm until it snaps past the lip onto
its seat. In the wrist-powered hand the residual palm is wider than the opening between the
gauntlet's hinge arms, so it goes in from the palmar side: `palm_cover` comes off each time the
hand is put on, residual palm and liner go into the palm shell, then `palm_cover` is snapped back
on under it.

![Step 5: palmar plates](../assets/assembly/pechand-wrist-05-cover.png)

**Step 6 — sliders.** Pass each tendon through the distal wall of the tensioner, knot it in
its slider (with an M3 nut in the slider), drop the slider into its channel and slide it
forward. Fit the five M3 adjusters through the proximal wall (not drawn) and turn each until
its tendon is just taut with the wrist straight.

![Step 6: sliders](../assets/assembly/pechand-wrist-06-sliders.png)

**Step 7 — tensioner lid.** Slide the lid in from the rear until it stops.

![Step 7: lid](../assets/assembly/pechand-wrist-07-lid.png)

**Step 8 — pads.** Bond the grip pads to the palmar flats of the digits, if used. Fit straps
and liner (not drawn).

![Step 8: pads](../assets/assembly/pechand-wrist-08-pads.png)

![Assembled](../assets/assembly/pechand-wrist-09-done.png)

## 2. Elbow-powered device (`arm_style = "elbow"`)

Steps 1 and 2 are those of the wrist-powered hand. Then:

**Forearm part.** Put the arms of the forearm part inside the palm lugs and fix it with two
pins on each side: the wrist pin and the second pin beside it, which stops the wrist from
turning.

![Forearm part and its four pins](../assets/assembly/pechand-elbow-03-forearm.png)

**Upper-arm shell.** Join the upper-arm shell, which carries the tensioner, to the forearm
part with one pin on each side of the elbow.

![Upper-arm shell and elbow pins](../assets/assembly/pechand-elbow-04-shell.png)

Tendons, palmar plates, sliders, lid and pads follow as in steps 4 to 8 above; the tendons run
through the duct along the forearm part and across the back of the elbow to the tensioner.

![Assembled](../assets/assembly/pechand-elbow-10-done.png)

## 3. Transhumeral device (`arm_style = "humeral"`)

Steps 1 and 2 are those of the wrist-powered hand. Then:

**Forearm part.** As in the elbow-powered device.

![Forearm part](../assets/assembly/pechand-humeral-03-forearm.png)

**Upper-arm shell.** Join it to the forearm part with the two elbow pins. The elbow is set
at the wanted angle with an M3 screw or 3 mm pin through the lock holes (not drawn).

![Upper-arm shell](../assets/assembly/pechand-humeral-04-shell.png)

**Tendon carriage.** Thread the five tendons through the forearm duct, drop the carriage
into the entry pocket of its track and knot each tendon in the carriage. The control cable
then goes through the housing stop into the slot of the carriage, and its free end to the
`cable_hanger` on the harness (cable, hanger and harness not drawn; reference, section 6).

![Tendon carriage](../assets/assembly/pechand-humeral-07-carriage.png)

Palmar plates and pads follow as in steps 5 and 8 above.

![Assembled](../assets/assembly/pechand-humeral-09-done.png)

## 4. Shoulder device (`arm_style = "shoulder"`)

The shoulder device has no tensioner and no control cable: two servos in the forearm part
close the hand, and a button on the upper arm operates them. The electronics board, the cell,
the button and the main switch are in the upper-arm shell; only the two servo leads cross the
elbow. With the arm hanging, the palm faces the body and the thumb points forward, so in these
images the hand lies on its palm side as in the other variants while the arm shells lie on
their medial side, where their lids are.

Steps 1 and 2 are those of the wrist-powered hand. Then:

**Step 3 — forearm tray.** On the `forearm_cover` tray: stand the two servos on it with their
tabs on the posts and screw them with their own screws; push a drum onto each horn with the
servo at the open end of its stroke.

![Step 3: servos and drums on the forearm tray](../assets/assembly/pechand-shoulder-03-tray.png)

**Step 4 — forearm part.** Bring the forearm part down onto the palm from the back of the
hand, its arms sliding inside the palm lugs, and fix it with the wrist pin and the lock pin on
each side. Thread the tendons (step 7) and lead the two servo leads out through the hollow
elbow tongue and its stub before the tray is closed; then close the tray onto the open side of
the forearm part and fix it with four countersunk M3 screws (not drawn).

![Step 4: forearm part, wrist pins and tray](../assets/assembly/pechand-shoulder-04-forearm.png)

**Step 5 — upper-arm shell.** Slide the fork of the upper-arm shell over the tongue at the
proximal end of the forearm part, push the elbow pin in from the lateral face, and set the
elbow with an M3 screw or 3 mm rod through the lock holes for the wanted angle (not drawn).

![Step 5: upper-arm shell and elbow pin](../assets/assembly/pechand-shoulder-05-shell.png)

**Step 6 — upper-arm lid.** Put the button and the main switch into their seats on the front
wall of the upper-arm shell. On the `upper_cover` lid: stand the electronics board in its two
slot posts, turned over with its copper face to the back wall and its USB-C end proximal; lay
the cell in its saddles. Pass the servo leads in the sleeve (grey) from the tongue's stub to the
stub on the upper arm's back wall, with slack for the elbow, and plug the servos, the cell, the
switch and the button into the board (wires not drawn). Close the lid, the board's end going
into the groove of the proximal end wall, and fix it with four countersunk M3 screws (not drawn).

![Step 6: the upper arm's lid with the board, the cell, the button and the switch](../assets/assembly/pechand-shoulder-06-upper.png)

**Step 7 — tendons.** Thread one tendon per digit as in the wrist-powered hand, then on from
the palm fairlead through its bore in the distal end wall of the forearm part and tie it to
its drum: index and thumb on the distal drum, middle, ring and little on the proximal drum.
In practice this is done in step 4, with the tray still open.

![Step 7: tendons](../assets/assembly/pechand-shoulder-07-tendons.png)

**Step 8 — palmar plates**, as in step 5 of the wrist-powered hand.

**Step 9 — shoulder cap.** Bring the two arms of the cap to the two lugs at the proximal end of
the upper-arm shell and join them with a wrist pin from outside each lug: this is the free
flexion hinge of the shoulder. The chest strap through the slots of the cap carries the arm
(straps and harness not drawn).

![Step 9: shoulder cap and its pins](../assets/assembly/pechand-shoulder-09-cap.png)

Pads follow as in step 8 of the wrist-powered hand.

![Assembled](../assets/assembly/pechand-shoulder-11-done.png)

The assumptions behind the cap, the shells, the turned axes and the carrying angle, and what is
not designed, are in section 8 of [`pechand-variants.md`](pechand-variants.md); the electronics
are those of [`pechand-electronics.md`](pechand-electronics.md).

## Regenerating the images

```bash
OPENSCAD=/path/to/openscad tools/render/export_scene.sh /tmp/scene-wrist
blender -b -P tools/render/render.py -- /tmp/scene-wrist assets/assembly pechand-wrist build
# other variants: add -D 'arm_style="elbow"' (or humeral, shoulder) to export_scene.sh, and
# name the steps wanted after `build`, for example: build forearm shell done
```

These images are illustrations of the digital model. They are not evidence of fit, strength
or function; see the limitations in section 10 of the reference document.
