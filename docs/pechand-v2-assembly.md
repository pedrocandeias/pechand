<!-- pechand-version: 0.66.0 (2026-12-11) -->
# PEC HAND 2.0 — assembly guide (in development)

How the parts of `openscad/pechandv2.scad` go together. From 0.66.0, 2.0 keeps the mechanics of
`openscad/pechand.scad` 0.65.2, so it is assembled as the reference model: follow the 1.x
[visual assembly guide](pechand-assembly.md) and section 6 of
[`pechand-reference.md`](pechand-reference.md) (pin types, tendon threading, knots, adjustment,
purchased items). This page lists only **what differs in 2.0**. PEC HAND 2.0 is work in progress
(see [`pechand-v2.md`](pechand-v2.md)); its parts and this guide may still change. Like every
output of this project it describes an experimental bench prototype that needs physical testing and
professional assessment before use on a person.

The guide of the hand with covered flexure joints, which was 2.0 until 0.66.0, is now the
[2.1 assembly guide](pechand-v21-assembly.md). The images of the 1.x guide show the 1.x skin: open
joints, grooves and holes that 2.0 closes.

## What is different in 2.0

| Step of the 1.x guide | 2.0 |
|---|---|
| 1–2, digits and knuckle pins | The same pins and order. Each part slides onto the tongue from behind, straight, as on 1.x; behind the joint axis the slot is open only up to the top of the tongue's knuckle round, so the hood carries on over it as a 1 mm bridge and the tongue does not show from the back. |
| After 2, elastic cords | The cord runs in closed tunnels, not over the back: from the knot pocket on the palm, through a tunnel to the knuckle, round the knuckle in a groove under the hood, through the proximal phalanx, round the middle joint the same way, and through a tunnel to the knot pocket on the back of the fingertip. Push a thin wire loop through from the fingertip pocket towards the palm pocket with the finger straight, pull the cord back through, knot it in both pockets and press an `elastic_cap` onto the ledge of each pocket (ten caps: four on the palm, five fingertips, one on top of the thumb's elastic post). The thumb's cord runs from the post down through it, over to the swivel link, into the link's tunnel and on through the thumb. Threading through the tunnels is untried: a bench item. |
| 3, gauntlet | As 1.x: arms inside the palm lugs, a wrist pin from outside each lug; the pin heads sit in counterbores in the lugs' outer faces. |
| 4, tendons | As 1.x, but the access window at each finger's bend (where the line is taken out and fed on into the knuckle block) opens on the palmar side, inside the lightening pocket, not on the back of the hand. Thread the tendons with both palm plates off. The thumb tendon has no window. |
| 5, palmar plates | As 1.x. `palm_cover` has no ventilation holes by default (`cover_vent = false`). |
| 6–7, sliders and lid | As 1.x. |
| 8, pads | The pulp pads are domed and go into a pocket on the palmar flat of each fingertip, flush with it, over the tendon's knot. |

## Printing

As 1.x (section 7 of the reference). The palm prints on its flat palmar side. The ten
`elastic_cap` parts are 1 mm discs with a lead-in; print them in the same material as the hand.
