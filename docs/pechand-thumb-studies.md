<!-- pechand-version: 0.66.0 (2026-12-11) -->
# PEC HAND — thumb studies

This document collects the thumb studies made between 0.59 and 0.62: the five thumbs that were
modelled (sections 1–5), what each one was for, the problems found and what was done about them.
Each one answered problems of the one before and found new ones. It ends with
section cuts through the two-motion mechanism as it was in PEC HAND 2.0 (0.62.1). In 0.63.0 the
two-motion thumb was withdrawn from 2.0, which is back to the thumb of 0.59.0 (section 1). The details of each step are in
`CHANGELOG.md`, in `docs/pechand-reference.md` ("Thumb"), in `docs/pechand-v2.md`
(git history at 0.62.1, "Two-motion thumb") and in [pechand-v2-thumb-grasp.md](pechand-v2-thumb-grasp.md) (the saddle
study).

Every check named here is digital: geometry, mesh, interference, echoed grip metrics, and one
simulation with assumed friction. None of it is evidence of grip function, grip force, comfort or
strength on a person. Physical status is the author's to record.

All views of the versions below use the same camera, from the palmar and radial side, at pose 0
(open), 0.5 and 1 (closed); they are OpenSCAD renders of each version's model from git.

## 1. Starting point: the abducted thumb (to 0.59)

The thumb sat on a base pin on the knuckle block, abducted in the palm plane and turned towards
the index (`thumb_opposition` 26°, `thumb_abduction` 30°, `thumb_pos_x` 60 mm). It was tuned for
pinch: the thumb and index pads met at pose 0.8.

![0.59: open, pose 0.5, closed](../assets/studies/thumb/v0590.jpg)

Problem: a pinch between two pads does not help with the task the project ranks first, holding an
upright glass on a table (see [pechand-v2-thumb-grasp.md](pechand-v2-thumb-grasp.md), "The task").

## 2. Saddle thumb for 2.1 (0.59.1–0.59.3, superseded)

A study copy, `openscad/studies/pechandv2-thumb-cmc.scad`, put the thumb on a saddle that turns
17.3° about an oblique axis as the hand closes, with a whiffletree in the tensioner block so that
each digit can stop on the glass while the others close.

| | |
|---|---|
| ![Glass on a table, the task](../assets/studies/thumb-grasp/10-glass-on-table.png) | ![Rotating thumb base](../assets/studies/thumb-grasp/13-rotating-thumb-base.png) |
| ![Saddle fork round the palm tab](../assets/studies/thumb-grasp/20-saddle-fork.png) | ![Thumb tendon route over the saddle](../assets/studies/thumb-grasp/21-thumb-tendon-route.png) |

Problems and what was done:

- **Saddle inside the residual hand's room.** The first saddle and its boss lay up to 12 mm inside
  the palm cavity, which the part-to-part interference view does not show. The search was run
  again with limits on the bearing (out of the cavity, near the palm shell), and the saddle became
  a fork round a tab on the outside of the palm.
- **Little finger inside the largest glass.** With the graded rest cascade the open little finger
  lay inside the 75 mm glass with the forearm 30° down. The cascade was switched off in the study
  copy; all five digits then touched the glass in all 12 geometric cases.
- **Grip force.** In a MuJoCo simulation with assumed friction the 55 mm glass was held level from
  about 61 N on the cord, and several cases were not held up to 400 N. The next step proposed was a
  counter-cord across the wrist.
- **Outcome.** In 0.62.0 the saddle was dropped for 2.1: 2.0 takes the two-motion thumb (section
  5). The study is kept as a record.

## 3. Phoenix-principle thumb (0.60.0)

`pechand.scad` took the principle of the e-NABLE Phoenix Hand thumb with its own values: one
fixed base pin whose axis lies in the palm plane, low on the radial side near the wrist, the thumb
hanging below the palm. The values came from a search against a geometric grasp model (glasses of
55, 65 and 75 mm, forearm level to 30° down).

![0.60: open, pose 0.5, closed](../assets/studies/thumb/v0600.jpg)

![A 0.60 search candidate against the glass model](../assets/studies/thumb/glass-phoenix.jpg)

Problems and what was done:

- **Partial glass result.** The thumb met all three glasses with the forearm level and 10° down,
  none at 20° or 30°.
- **Pinch given up.** The thumb and index pads came no closer than 40 mm; no base near the wrist
  found in the search met the glasses and also reached the index.
- **Tendon across the limb room.** The thumb tendon was routed out of the base lug and up a rib on
  the outside of the radial palm wall to the back of the hand (`thumb_rib()`, `thumb_route()`).
- **Shoulder variant.** The hanging thumb became the most medial point of the arm; the shoulder
  cap was made deeper (147 mm) so the arm hangs further off the chest.

## 4. Two-motion thumb (0.61.0 and 0.61.1)

One tendon now gives two motions in sequence. At rest the thumb lies straight beside the index. A
new part, `thumb_swivel`, first turns about a pin normal to the palm until the thumb points
radially (94°); the thumb then folds over the palm about its base joint at the end of the swivel
link. One elastic returns both. The values came from a geometric search for an open ring between
the thumb and the little finger, with no collision over the stroke and within the wrist travel.

![One candidate of the 0.61 search: from the fingertips and from above; grey at rest, orange at the end of the swivel, red closest to the little finger](../assets/studies/thumb/search-two-motion.jpg)

![0.61.0: open, pose 0.5, closed](../assets/studies/thumb/v0610.jpg)

Problems found in 0.61.0 and what was done:

- **Which motion comes first.** The order relies on lever arms only (one tendon, one elastic, no
  latch). Asserts keep the tendon's and the elastic's arms about the swivel pin, and the ratio
  `sw_seq_ratio` below 1, so that the swivel moves first. Friction, elastic preload and the
  thumb's weight are not in this estimate.
- **Servo pod.** The thumb now needs a longer stroke than the fingers; the thumb flange of the
  drum met the pod cover. The larger drum step (`drum_rmax`) now sizes the pod.
- **Thumb against the closed index.** At full closure the thumb tip met the side of the closed
  index (23.4 mm³ of modelled overlap at pose 1).
- **No glass, no pinch.** The upright-glass test of 0.60.0 no longer passed, and the pads did not
  meet.

0.61.1 answered a review of the 0.61.0 shape: the thumb was too long and its base sat at the level
of the finger knuckles. The base joint moved from 92 mm to 58 mm from the wrist axis
(`thumb_pos_x` 38) and the phalanges became shorter (32 + 28 mm, was 36 + 32 mm). The thumb then
cleared all four fingers over the whole stroke. Two export faults showed up and were fixed: a
zero-thickness sheet where the swivel stub was tangent to the tongue's flat, and a sliver at the
elbow-variant lock bosses.

![0.61.1: open, pose 0.5, closed](../assets/studies/thumb/v0611.jpg)

## 5. The two-motion thumb in 2.0 (0.62.0 and 0.62.1)

PEC HAND 2.0 took the 0.61.1 thumb, with its values, onto its covered joints.

![2.0: open, pose 0.5, closed](../assets/studies/thumb/v20.jpg)

Problems and what was done:

- **Strips too weak to hold the thumb.** The covered joints' TPU strips give about 0.13 N·mm at
  the extension stop, too little to keep the thumb straight while the swivel turns. The thumb's
  base joint always has the hidden elastic cord: from a knot pocket in the proximal phalanx (closed
  by an `elastic_cap`) through a tunnel in the swivel to the knot post on the palm.
- **Order of the motions.** The covered joint has a smaller cord radius, and the ratio rose above
  1 (the thumb would fold first). The knot post was moved 9 mm distally; the ratio is now about
  0.74.
- **Swivel pin visible.** The pin's heads are sunk in counterbores of the fork, as the wrist pins
  are.
- **Swivel against the palm.** The first covered stub on the swivel was too long and rose into
  the fork and the knot post (47–89 mm³ of interference); it was shortened.
- **Large hand export (0.62.1).** The knuckle chins met the cut under them on one coincident face,
  and the large `auto_fit` palm exported with two loose degenerate triangles; the cut now lies
  0.05 mm lower.
- **Large hand (0.62.1).** With `auto_fit` the thumb and the swivel fork grow with the thumb width
  while the palm keeps its depth; on the large hand the open thumb met the palm wall and the
  closed thumb the support behind the swivel pin. The pin now stands further from the wall and the
  support starts higher, each by the thumb's extra width; the default and smaller hands are
  unchanged.

Grip metrics at the defaults (geometric only): thumb pad to little-finger pad 84.1 mm open,
63.3 mm closest; the thumb does not overlap any finger from pose 0 to 1 and is 14.5 mm from the
index at pose 1.

**Withdrawn (0.63.0).** `openscad/pechandv2.scad` is back to the thumb of 0.59.0: no swivel and no
turn across the palm. The lower cut under the knuckle chins of 0.62.1 stays; the thumb fixes of
0.62.1 for the large hand went with the swivel. `pechand.scad` keeps the two-motion thumb.

From 0.64.0 to 0.65.1 the 2.0 thumb sat on a separate base that turned round the palm's corner on
a rail before the thumb flexed (the opposition rail, `thumb_shoe`; git history at 0.64.0). It was
withdrawn in 0.66.0: the model, since 0.66.0 PEC HAND 2.1 (`openscad/pechandv21.scad`), starts again from 0.61.0 with one palmar plane and a thumb modelled on
photographs of the user's 2.0 hand (base at the palm's palmar corner near the wrist, lying in front
of the index at rest), which stops where it touches the fingers; see [pechand-v21.md](pechand-v21.md). From 0.66.0, PEC HAND 2.0 is `pechand.scad` 0.65.2 with a more human skin, and keeps the two-motion swivel thumb of the reference model ([pechand-v2.md](pechand-v2.md)).

## 6. Section cuts through the 2.0 mechanism (0.62.1, withdrawn)

Colours: palm light brown, `thumb_swivel` orange-brown, thumb proximal phalanx pale yellow, distal
phalanx tan, pulp pad dark grey, swivel pin grey, `elastic_cap` gold; the tendon is red and the
elastic cord blue, drawn whole. The TPU strips lie beside the plane and are hidden.

**In the thumb's flexion plane** (it contains the swivel pin's axis and follows the thumb), at
pose 0, 0.58 (the swivel at its stop) and 1. The swivel's fork sits round the palm tongue on the
pin; the base joint's drum is at the end of the link. The tendon runs from the fingertip through
both drums, along the link and round the swivel boss to the palm. The cord runs from the knot
pocket under the gold cap, over the base joint's drum and through the swivel to the knot post.

![Section in the thumb's flexion plane at pose 0, 0.58 and 1](../assets/studies/thumb/section-flexion.jpg)

**Across the swivel pin**, at the level of the tendon groove, fixed to the palm and seen from the
back of the hand (distal to the right, radial up), at pose 0, 0.58 and 1. The swivel turns the
thumb from distal to radial (94°); then the thumb folds and is seen end-on. The tendon wraps the
boss and leaves it towards the guide and the rib on the radial wall; the cord runs from the knot
post to the link.

![Section across the swivel pin at pose 0, 0.58 and 1](../assets/studies/thumb/section-swivel.jpg)

## Making the images

The version views and the section cuts are OpenSCAD renders of each version's model (for the
older ones, `git show <commit>:openscad/pechand.scad`) with a fixed camera; the section cuts
append a short study file to `openscad/pechandv21.scad` (before 0.66.0 `openscad/pechandv2.scad`) and `tools/render/scene_v2_wrist.scad`.
Those files are local working files in `tmp/thumb-page/` (git-ignored). The two search images
come from the local search scripts of 0.60 and 0.61 (`tmp/thumb-05/`).
