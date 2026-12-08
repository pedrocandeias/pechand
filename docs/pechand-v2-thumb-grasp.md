<!-- pechand-version: 0.63.0 (2026-12-08) -->
# PEC HAND 2.1 — thumb and grasp study

A design study for the thumb of PEC HAND 2.1. **Superseded (0.62.0):** this saddle thumb is no longer
the plan for 2.1. (0.62.0 took the two-motion thumb of `openscad/pechand.scad` 0.61 into 2.0; 0.63.0
withdrew it and restored the thumb of 0.59.0, see [pechand-thumb-studies.md](pechand-thumb-studies.md).) The study is kept as a record. The geometry described here
lives in a copy, `openscad/studies/pechandv2-thumb-cmc.scad`; it was never taken into the model. Every check below is digital (geometry, mesh, interference,
simulation). Physical status is the author's to record. Nothing here is a claim about grip function,
grip force on a person, comfort or strength.

## The task

The study designs from a user task rather than from a model metric:

- **Task:** pick up an upright glass from a table. The hand approaches with the thumb up, and the
  forearm is between level and 30° down.
- **Glasses:** diameters 55, 65 and 75 mm.
- **Priority:** grasping an object outranks pinch; pinch is a tie-breaker.
- **Thumb:** stays one of the shortest digits (36 + 32 mm, as in 0.59) and is attached to the palm.

## Assumptions

- **Glass placement:** the glass stands against the palm plates (0.5 mm gap). For each case the glass
  position along the hand is the one that gives the best hold.
- **Closing:** a digit stops when it touches the glass.
- **Holding:** the glass is held when all five digits touch it and the contacts surround it, that is,
  no angular gap between neighbouring contacts (the palm included) exceeds 180°.
- **Force simulation:** a 200 g empty glass with 100 mm of water. Friction is assumed, not measured:
  PLA on glass 0.3, TPU on glass 0.6 (a second set: 0.2 and 0.4). The elastic returns are ignored.

## Three hands with the fingers open

![Cyborg Beast, PEC HAND 0.59 and Phoenix, open](../assets/studies/thumb-grasp/00-three-hands-open.png)

The three hands are shown as right hands at one scale. The Cyborg Beast and the Phoenix are scaled to
the PEC HAND index-to-little knuckle spacing. Their thumb rest poses come from the assemblies used
(the Cyborg Beast layout, the Phoenix assembly tuned in HandFab), not from measured hands.

| | Thumb base from the wrist axis | Open thumb tip | Points |
|---|---|---|---|
| Cyborg Beast v7.2 | about 18 mm | 52 mm below the palm | down, on the palmar side |
| Phoenix v3 | about 47 mm | 68 mm below the palm | down, out and a little back |
| PEC HAND 0.59 | 58 mm | at the palm plane | forward, along the index |

In both e-NABLE hands the thumb hangs below the palm and forms a "C" with the fingers. The PEC HAND
0.59 thumb lies in the palm plane beside the index.

## What did not work

Images 01–12 record the first experiments with a 53 mm can and then with the glass on the table:

| Image | Experiment |
|---|---|
| 01 | Can placement against the 0.59 hand: the thumb pushes the can instead of holding it |
| 02–05 | Other thumb orientations, a reversed thumb, an oblique can and a lower thumb base, with the base kept on the 0.59 palm |
| 06 | The Cyborg Beast closed round the same can |
| 07–08 | A Cyborg Beast-style thumb on the PEC HAND palm, and a base with two positions |
| 09–10 | Searched candidates, first with the can and then with the glass on the table; they needed a long thumb and were rejected |
| 11 | A thumb attached to the palm wall |
| 12 | Adaptive closing (each digit stops on contact): holds with a short, Cyborg Beast-like thumb |

Two causes come out of these:

- **Thumb base too far forward.** With the base at 57 mm or more from the wrist axis, no short thumb
  holds the glass.
- **One rigid drive.** All tendons are pulled the same amount, so the first digit that touches the
  glass stops the hand.

![Can placement](../assets/studies/thumb-grasp/01-can-placement.png)
![Thumb orientations](../assets/studies/thumb-grasp/02-thumb-orientations.png)
![Reversed thumb](../assets/studies/thumb-grasp/03-reversed-thumb.png)
![Oblique can](../assets/studies/thumb-grasp/04-oblique-can.png)
![Low thumb base](../assets/studies/thumb-grasp/05-low-thumb-base.png)
![Cyborg Beast](../assets/studies/thumb-grasp/06-cyborg-beast.png)
![Cyborg Beast-style thumb](../assets/studies/thumb-grasp/07-cyborg-style-thumb.png)
![Two-position base](../assets/studies/thumb-grasp/08-two-position-base.png)
![Searched candidate](../assets/studies/thumb-grasp/09-search-candidate.png)
![Glass on the table](../assets/studies/thumb-grasp/10-glass-on-table.png)
![Thumb attached to the palm wall](../assets/studies/thumb-grasp/11-glass-attached-thumb.png)
![Adaptive closing](../assets/studies/thumb-grasp/12-adaptive-closing.png)

## Rotating thumb base

The thumb keeps its length (36 + 32 mm). Its base moves to the radial palm wall, 13.5 mm from the
wrist axis. The base also turns about an oblique axis while the thumb flexes. The first solution,
shown in images 13–18:

- **Axis:** azimuth 121.1°, elevation 24.8°, through a pivot 7.8 mm inside the radial wall
  (`cmc_*`).
- **Rotation:** 24.5° over the full pose (`cmc_flex_max`).
- **Joints:** 48.6° at the thumb base, 36.7° at the tip.

Its bearing lay in the room of the residual hand; the current solution is in
[Bearing outside the residual hand](#bearing-outside-the-residual-hand).

With the thumb open, its tip hangs 77 mm below the palm, like the e-NABLE thumbs.

![Rotating thumb base: one rigid drive, glasses on the table](../assets/studies/thumb-grasp/13-rotating-thumb-base.png)

**The saddle.** On the 0.59 palm, the fixed thumb lug cannot follow the rotation. The thumb pin tilts
24° out of it at pose 1, and the overlap reaches 115 mm³ (image 14). The study therefore adds a part,
`thumb_saddle`:

- **Palm:** a solid boss with a Ø12 mm socket and a pin hole on the oblique axis, and the room the
  saddle and the thumb's proximal phalanx sweep.
- **Saddle:** the thumb's neck, joint tongue, base pin hole, tendon passage and elastic seat. It turns
  with the pose, so the thumb pin stays in its seat.

![Overlap on the 0.59 palm](../assets/studies/thumb-grasp/14-base-joint-overlap.png)
![Thumb saddle](../assets/studies/thumb-grasp/15-thumb-saddle.png)

## Bearing outside the residual hand

**The problem.** In the first solution the saddle and the boss that held it lay partly in the palm
cavity, the room of the residual hand, up to 12 mm inside it. Near the thumb base they took about
1900 mm³ of it; the unchanged palm takes about 100 mm³ there, all of it thin skins along the cavity
wall. The part-to-part interference view did not show this, because the cavity is not a part; it
is now checked directly, as the intersection of each part with `palm_cavity()`.

**Sliding the pivot is not enough.** Any point on the saddle axis gives the same motion, so the
pivot was slid 14 mm outward along the axis (`cmc_slide`). The saddle then left the cavity, but its
hub hung outside the palm with almost no palm material round it, and it met the gauntlet's radial
wrist arm (40–47 mm³ at every pose). That axis ran from outside the palm, past the wrist arm, steeply
into the cavity, with no room for a support between the two.

**The e-NABLE way.** In the UnLimbited Phoenix the residual hand also goes into the palm shell, and
the thumb is held on a tab outside the shell wall at the radial-palmar corner, with the thumb's fork
round it (image 19, left; right: the first study saddle, cavity in red).

![Phoenix thumb mount and the first study saddle, from behind](../assets/studies/thumb-grasp/19-phoenix-thumb-mount.png)

**New search.** The thumb motion was searched again (thumb lengths fixed at 35.7 + 32 mm) with the
glass task as before and these added limits, checked against a 1 mm grid of the model's cavity and
palm:

- the bearing (a palm tab between two saddle cheeks, Ø12 mm over 11 mm of axis) stays out of the
  cavity, out of the reach of the wrist arm, and within 9 mm of the palm shell;
- the bearing lies 14.5–24 mm from the thumb base, so the tab clears the base knuckle;
- the thumb's base knuckle keeps 8.5 mm from the cavity above the plates, and the phalanges 5.5 mm.

**Result** (`openscad/studies/pechandv2-thumb-cmc.scad`):

| | First solution | Now |
|---|---|---|
| Thumb base from the wrist axis, height | 13.5 mm, −21.7 mm | 12.0 mm, −26.9 mm |
| Saddle axis azimuth, elevation | 121.1°, 24.8° | 114.4°, 23.5° |
| Saddle turn at pose 1 | 24.5° | 17.3° |
| Thumb base / tip joint | 48.6° / 36.7° | 37.2° / 32.3° |
| Bearing | hub and pin inside the palm | palm tab outside the shell, saddle fork round it |

The palm grows a tab, 4 mm thick (`cmc_tab_t`), from its shell out to the axis (`cmc_tab_ang`,
`cmc_tab_len`). The tab is trimmed at the palm bed plane, and the cavity is cut from it. The saddle
has two 3 mm cheeks (`cmc_cheek_t`) round the tab, with a slot swept for the tab along its turn.
The pin runs through the cheeks and is held in the tab. The cavity, as the saddle sees it along its
turn, is cut from the saddle.

![The palm tab in the saddle fork, poses 0 and 1](../assets/studies/thumb-grasp/20-saddle-fork.png)

**Checks of the study copy:**

- Palm and saddle are each watertight as one body.
- The 15 pairs of saddle, thumb, fingers, palm, gauntlet and palmar plates show 0 mm³ at 11 poses from
  0 to 1.
- The saddle shows 0 mm³ in the cavity at the same 11 poses.
- The palm's overlap with the cavity near the thumb is 163 mm³, the same as the unchanged palm (thin
  skins).
- The thumb enters the cavity only at the end of an empty-hand closure (pose 0.8–1, at most 13 mm³).

With the real meshes and adaptive closing, all five digits touched the glass in 11 of 12 cases. The
75 mm glass with the forearm 30° down failed because the open little finger already lay inside the
glass: the graded rest cascade (`mcp_rest_ulnar_extra` 5°, `pip_rest_extra` 0/3/6/9°) curls the
ring and little fingers further at rest. With the cascade off in the study copy (all 0), all five
digits touch the glass in all 12 cases. The index rest is unchanged, so the pinch pair is too. The
table gives the largest angular gap between contacts:

| Glass | Level | 10° | 20° | 30° down |
|---|---|---|---|---|
| 55 mm | 125° | 122° | 121° | 122° |
| 65 mm | 118° | 121° | 127° | 139° |
| 75 mm | 135° | 137° | 146° | 158° |

### Thumb tendon, saddle bed face and fork pin

![Thumb tendon route (red), poses 0 and 1](../assets/studies/thumb-grasp/21-thumb-tendon-route.png)

Two animations of the study copy (pin joints):
[sections](../assets/studies/thumb-grasp/22-thumb-section.mp4), first across the saddle axis through
the palm tab and the fork pin, then in the thumb's flexion plane with the tendon; and
[assembly and motion](../assets/studies/thumb-grasp/23-assembly-motion.mp4), the parts put
together one by one, then the hand closing and opening with wrist flexion.

- **Tendon route.** The thumb tendon leaves its proximal phalanx into a bore in the saddle. The
  bore rises from the palmar side of the joint to the top of the saddle (`tt_exit_z`). From there
  the cord crosses about 21 mm in the open to a guide on the radial wall of the palm. It then runs
  up the wall in a rib (`tt_path`, `tt_rib_wall`) and along the back (`tt_dors_x`, `tt_dors_v`) to
  the outer fairlead slot. The thumb tendon no longer crosses the palm cavity.
- **Saddle turn.** The saddle exit moves with the saddle, and over its 17.3° turn the open span
  shortens by 2.6 mm (an arm of about 8.5 mm about the saddle axis). So one tendon turns the
  saddle as well as flexing the thumb. The force simulation used 4 mm before; it now uses 2.6 mm.
- **Bearing size.** The bearing is now Ø10 mm (`cmc_hub_d`, was 12) so the tendon bore stays clear
  of the tab slot.
- **Print orientation.** The saddle prints upside down: its top, with the tendon exit, goes on the
  bed (`saddle_bed_n`, chosen from the resting orientations for the largest contact and the least
  overhang). A 0.8 mm cut (`saddle_bed_cut`) makes the bed face, about 182 mm², 24.5 mm high.
  About 180 mm² still overhang more than 45° and need supports. The cut stops short of the
  tendon bore and the pin bore.
- **Fork pin.** `thumb_fork_pin` is a snap pin across both cheeks and the tab, 10.4 mm long, Ø3.5 mm,
  with its head and barbs in counterbores in the cheek faces. The pin runs free in the tab and in
  the cheeks and is held axially. Asserts keep 1.2 mm of cheek under each counterbore and 2 mm of
  bearing round it.

## Rigid drive: the little finger touches first

With the real meshes and one rigid drive, the little finger and the thumb touch the glass first in
every case:

| Glass | Forearm | First contact | Index / middle / ring still short by |
|---|---|---|---|
| 55 mm | level | pose 0.44 | 11 / 13 / 7 mm |
| 65 mm | level | pose 0.36 | 11 / 13 / 6 mm |
| 75 mm | level | pose 0.28 | 13 / 14 / 8 mm |
| all | 30° down | pose 0.10 | 12–23 mm |

![First contact with one rigid drive](../assets/studies/thumb-grasp/16-first-contact-rigid-drive.png)

**Is it the palm?** Partly. The table gives the worst finger gap at first contact:

| Palm | 55 / 65 / 75 mm |
|---|---|
| 0.59: arch 4°, ulnar sweep 5°, ring and little +5° rest flexion | 12 / 12 / 12 mm |
| Without the extra rest flexion | 9 / 10 / 10 mm |
| Straight knuckle line (no arch, sweep or extra rest flexion; `little_mcp_flex_cut` 8) | 7 / 6 / 7 mm |

About half the shortfall comes from the arched, swept knuckle line, which suits an object held
across the palm, not an upright glass. The rest comes from the finger lengths: the middle finger
(46 + 44 mm) and the little finger (34 + 32 mm) trace different curves at the same joint angles. The
palm is left as it is; the drive is changed instead.

## Adaptive closing

With each digit closing until it touches the glass and the 0.59 palm unchanged, all five digits
touch the glass in 11 of the 12 cases. The table gives the largest angular gap between contacts:

| Glass | Level | 10° | 20° | 30° down |
|---|---|---|---|---|
| 55 mm | 116° | 118° | 121° | 124° |
| 65 mm | 131° | 129° | 135° | 149° |
| 75 mm | 143° | 147° | 153° | not held |

![Adaptive closing, real parts](../assets/studies/thumb-grasp/17-adaptive-closing-real-parts.png)

## Whiffletree in the tensioner block

The five sliders are replaced by a whiffletree, a tree of plates on which the cords are knotted:

- **Bars:** bar A joins index and middle, bar B joins ring and little, bar C joins A and B, and the
  root bar joins C and the thumb (`act_bar_s` ×2, `act_bar_c`, `act_bar_r`).
- **Mounting:** the root bar is tied through the block's proximal wall.
- **Force split:** the arms are equal, so the thumb carries 1/2 of the cord force and each finger
  1/8.
- **Friction:** plates were chosen over pulleys because a cord sliding round a fixed pin needs about
  1.9 times the force on one side over half a turn (friction coefficient about 0.2), which would stop
  the tree from balancing.
- **Tendon order:** the thumb takes the outer slot and the index the next (`fl_slot`), so no cords
  cross in the block or in the palm.

![Whiffletree in the tensioner block](../assets/studies/thumb-grasp/18-whiffletree-block.png)

**Bar travel.** In the 11 glass cases the bars move at most ±4 mm. When one branch is blocked they
can move up to ±9 mm; at their stops the tree behaves like the rigid drive.

**Tendon travel at the wrist.** The wrist must pull 3.3–5.5 mm to reach contact. Closing the empty
hand to the stops needs 12.9 mm. This counts 4 mm of thumb tendon travel for the saddle rotation, an
assumed value. The wrist gives about 19.5 mm at its 48° of flexion.

## Grip force simulation

The force check uses MuJoCo (4.1). The model is set up as follows:

- **Digits:** each phalanx is a capsule on the model's joint frames, with the model's joint limits.
  The thumb has the saddle as a third joint.
- **Tendons:** one per digit, with the model's mean moment arms (from `joint_travel()`). Their forces
  are split as in the whiffletree.
- **Glass:** a free cylinder, standing on a table while the hand closes. The table is then removed;
  the glass is held if it then moves less than 3 mm.

The first run used the first thumb solution. The run with the current thumb, the 2.6 mm saddle
arm and the fingers without the rest cascade gives the cord force at which the glass no longer
slips, with friction PLA 0.3 / TPU 0.6 (thumb 1/2 of it, each finger 1/8):

| Glass | Level | 10° | 20° | 30° down |
|---|---|---|---|---|
| 55 mm (412 g) | 61 N | 95 N | 192 N | not held up to 400 N |
| 65 mm (502 g) | 145 N | 92 N | not held | not held |
| 75 mm (607 g) | not held | not held | 266 N | not held |

With friction PLA 0.2 / TPU 0.4 only the 55 mm glass is held, level (277 N) and at 10° (319 N).
The first thumb solution needed about 75 N for the 55 mm glass, level.

At 40 N on the cord, each digit presses on the glass with only 0.6–1.6 N. The tendon passes
3.8 mm from each joint axis, at the wall limit (`tendon_axis_offset`), and gives moment arms of
about 5 mm at the base joints and 6.7 mm at the middle joints. The contacts are 40–60 mm further
out. Doubling the moment arms halves the cord force for the 55 mm glass (36 N). TPU on the
proximal phalanges changes nothing, because the contacts are at the fingertips and the palm.

**What the force costs.** The tendons cross the wrist about 26 mm from its axis. So 61 N on the
cord needs about 1.6 N·m at the wrist, and 150 N about 3.9 N·m. The study does not say whether a
user can provide this. The tendons, pins and bars carry tens of newtons, which is unchecked.

**Limits of the simulation.**

- Capsules stand in for the meshes, and the moment arms are taken as constant.
- Friction is assumed.
- Elastics, friction in the bores and tendon stretch are ignored.
- The simulation compares alternatives; it does not predict absolute values.

## Next: counter-cord

Any gain in grip force per unit of wrist effort costs tendon travel. There is spare travel: the
glasses need 3–6 mm of the 19.5 mm the wrist gives at its 48° limit, and the empty hand needs
12.9 mm.

The tendons themselves cross the wrist over its back, so pulleys after that point gain nothing.
The next step is a counter-cord: the root bar is no longer tied to the block but hangs on a cord
that crosses the wrist below its axis, from a point on the palm to a guide on the gauntlet. When
the wrist flexes, that cord shortens while the tendons lengthen, and the bar moves with the
difference.

The gain is not constant. The tendons' arm about the wrist shrinks as the wrist flexes, and the
counter-cord's grows. The table gives the result for a cord from the palm (12 mm distal of the
axis) to the gauntlet (15 mm proximal), at r below the axis, from the model's tendon path:

| r below the axis | Gain at the start of flexion | Gain at 25° | Net travel at 48° | Empty hand closes at |
|---|---|---|---|---|
| 0 (now) | 1 | 1 | 19.5 mm | 41° |
| 3 mm | 1.13 | 1.33 | 14.7 mm | 40° |
| 4 mm | 1.19 | 1.41 | 13.9 mm | 43° |
| 5 mm | 1.24 | 1.50 | 13.1 mm | 47° |
| 6 mm | 1.30 | 1.60 | 12.3 mm | does not close |

With r = 5 mm the gain is about 1.25 where the glass is reached and 1.5 at 25°, and the empty
hand closes at 47° of the 48°. Every turn of the counter-cord round a fixed guide costs force to
friction, so its turns need pulleys.

## Open items

- **Thumb tendon span:** about 21 mm of the thumb tendon is in the open between the saddle and the
  guide on the radial wall.
- **Saddle supports:** about 180 mm² of the saddle overhang more than 45° in its print orientation.
- **Thumb near the residual hand:** at the end of an empty-hand closure (pose 0.8–1) the edge of the
  thumb's base knuckle enters the cavity above the plates (0.15 mm³ at pose 0.8, 13 mm³ at pose 1).
  The thumb reaches the glass between pose 0.26 and 0.74.
- **Force:** in the simulation the 55 mm glass at 30°, the 65 mm glass at 20–30° and the 75 mm glass
  level to 10° and at 30° are not held up to 400 N on the cord, although all five digits touch them.
  The counter-cord and larger moment arms are the next steps.
- **Rest posture:** the graded rest cascade is off in the study copy; how the open hand looks without
  it is to be reviewed.
- **Export script:** `tests/export_parts.sh` does not list the study-only parts (`thumb_saddle`,
  `thumb_fork_pin`, `act_bar_*`); they are exported and checked separately.
- **Joint type:** the saddle is built for pin joints only (an assert in the study file).
- **Tension:** the whiffletree has no adjuster screw; tension is set at the knots.
- **Appearance:** the straighter knuckle line and the longer tensioner block (55 mm instead of
  42 mm) are to be reviewed after the function.

## Third-party references

The Cyborg Beast and Phoenix geometry appears only in the comparison images (00, 06), for study.
No geometry was copied. See `docs/third-party.md`.
