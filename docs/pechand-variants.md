<!-- pechand-version: 0.61.1 (2026-12-06) -->
# PEC HAND — limb-level variants

This document defines the variants of the PEC HAND reference prototype by the level of the
residual limb. It is a plan and a record of assumptions, not a clinical specification. Every
variant is an experimental bench prototype that needs physical testing and professional
assessment before use on a person. No statement here is a claim about fit, comfort, strength
or function.

The variants are alternatives. The wrist-powered device described in
`docs/pechand-reference.md` stays the default and is not replaced.

## 1. Why separate variants

The level of the residual limb decides three things that cannot be shared between devices:

- where the device is suspended (which limb segment carries it);
- which body movement is left to pull the tendons;
- which joints the device has to replace.

Wrist-powered, elbow-powered and externally powered devices are therefore separate
architectures. They share the hand, not the structure behind it.

## 2. Overview

| ID | `arm_style` | Assumed residual limb | Suspension | Finger actuation | Joints replaced | Status |
|---|---|---|---|---|---|---|
| W | `"wrist"` | Wrist present with active flexion; partial palm or carpus | Forearm gauntlet | Wrist flexion | none | Modelled (default); checks pass for the default, left, small and large hand; also grip metrics, calibration coupon, servo pod (`drive = "servo"`) and a parametric FreeCAD port in progress |
| WL | `"wrist_long"` | As W, when more support is wanted | Forearm gauntlet plus upper-arm cuff, free elbow hinge | Wrist flexion | none | Planned |
| E | `"elbow"` | Transradial: elbow present with active flexion, no wrist | Forearm socket plus upper-arm cuff | Elbow flexion | wrist (rigid) | Modelled (0.31.0); checks pass for the default, left, small and large elbow configurations; elbow travel check |
| H | `"humeral"` | Transhumeral: residual upper arm, no elbow | Upper-arm socket, harness | Harness control cable pulls a tendon carriage on the forearm; elbow positioned by hand and pinned | elbow, wrist | Modelled (0.32.0); checks pass for the default and left arm at elbow 0°–90°; harness described, not designed |
| S | `"shoulder"` | Shoulder disarticulation: no usable residual arm | Shoulder cap, chest harness | Servos in the forearm part, board, cell and button in the closed upper arm, operated by a button; elbow positioned by hand and pinned | shoulder (free hinge), elbow, wrist | Modelled (0.32.0; turned and motorised in 0.47.0, cap 0.49.0, carrying angle 0.50.0, closed shells 0.51.0); checks pass for the right and left arm at elbow 0°–90° and shoulder 0°–50°; cap set against five generated bodies; harness not designed |

`arm_style` is the Customizer switch in `openscad/pechand.scad` that selects the variant.

**Status words.** This column is the single source for the status of each variant; the README,
the project pages and `TODO.md` repeat it. It describes the model and the digital checks only:

- **Planned:** described here, not in `pechand.scad`; `arm_style` does not accept it yet.
- **Modelled:** selectable with `arm_style`; every part exports, and the mesh check (watertight,
  single body, build volume) and the interference check pass for the configurations named
  (`tests/export_parts.sh`). Further digital checks are listed after it.

None of these words says anything about printing, assembly, fit or use; that physical record is
the author's to keep. The checks are not mechanical or clinical validation.

## 3. What every variant shares

Unchanged across variants, and to be kept in one place in `pechand.scad`:

- the five digits, their pins, pads, tendon tie bars and elastic channels;
- the palm with its knuckle block, dorsal tendon runs and fairleads at the proximal rim;
- the tensioner (block, five sliders, M3 adjusters, flush lid), wherever it is mounted;
- the tendon travel required to close the digits, computed from the joint geometry;
- the checks: `assert()` relationships, part export, mesh check, interference view.

What changes per variant is the structure proximal of the palm, the place where the tensioner
sits, and the function that gives the tendon travel available from the driving joint.

## 4. Variant W — wrist-powered (modelled)

See `docs/pechand-reference.md`. Wrist flexion moves the palm relative to the forearm
gauntlet; the tensioner is on the gauntlet; the tendons cross the wrist on the dorsal side.

Digital checks beyond export, mesh and interference (records in the reference, section 11):
the grip metrics echoed by the model (apertures, pinch pose, fingertip-to-palm gap), the
calibration coupon, `auto_fit` sizes, the experimental servo pod (`drive = "servo"`,
`docs/pechand-electronics.md`) and the parametric FreeCAD port, which is in progress.

## 5. Variant WL — wrist-powered with upper-arm cuff (planned)

- **Anatomy assumed:** as W.
- **Idea:** the W gauntlet plus an upper-arm cuff, joined by a free elbow hinge, to spread the
  suspension over two limb segments. Actuation is unchanged.
- **New parts:** upper-arm cuff, two elbow side bars or arms, elbow pins.
- **Depends on:** the cuff and elbow hinge of variant E; it is E's structure with W's actuation.
- **Open decisions:** whether the added weight and bulk are justified; this needs a reason
  from an actual fitting, not from the model.

## 6. Variant E — elbow-powered, transradial (modelled)

- **Anatomy assumed:** a residual forearm long enough to sit in a socket, an elbow with active
  flexion, no wrist. The residual forearm ends proximal of the device's wrist position.
- **Actuation:** elbow flexion. The tensioner sits on the upper-arm cuff; the tendons leave the
  palm fairleads, run along the dorsal side of the forearm part and cross the elbow on its
  posterior side, so the path lengthens when the elbow flexes and the digits close.
- **Consequence of the principle:** the hand closes as the elbow flexes and opens as it
  extends. The hand cannot be held open with the elbow flexed. This is inherent to the
  architecture, not a defect of this model.
- **Structure:**
  - forearm part: the forearm shell, joined rigidly to the palm (no wrist movement), with
    tendon guides on its dorsal side and hinge lugs at its proximal end;
  - upper-arm cuff: an open shell over the posterior upper arm with the tensioner block,
    hinge arms to the elbow, strap slots;
  - elbow pins: printed snap pins of the wrist-pin type.
- **As modelled (0.31.0):**
  - part `forearm`: shell through `forearm_sections`, arms inside the palm lugs held by the
    wrist pin and a second lock pin `wrist_lock_x` distal of it, lugs to the elbow axis at
    `elbow_dist`, a covered five-bore tendon duct along its crown (0.31.1), two strap slots per side;
  - part `gauntlet` is reused as the upper-arm cuff: same module, built on `upper_sections`
    and hinged at the elbow, carrying the tensioner and lid unchanged;
  - six `wrist_pin` (two wrist pivots, two locks, two elbow pivots);
  - parameters `elbow_dist`, `elbow_width`, `elbow_flex_max`, `upper_sections`;
  - the travel check uses the span from the forearm tendon guide to the tensioner entry;
    at the defaults 33.3 mm is available at 60° against 16.5 mm required, and full closure
    is reached at 24.2° of elbow flexion;
  - the interference view also checks palm/forearm and forearm/cuff, up to full closure.
- **Checked (digital):** export, mesh and interference for default, left, small and large elbow
  configurations. These checks say nothing about printing, fit or loads; slicing and WASM
  builds are not part of them.
- **Still exposed:** the tendon span across the elbow, between the duct and the tensioner.
- **Known limitation:** the elbow cannot flex beyond the angle of full closure without
  overloading the tendons; a compliant element or a lower travel ratio is not designed.
- **Open decisions:**
  - the fixed wrist angle (0° assumed first);
  - whether the palm's limb cavity, unused at this level, should be closed or kept as a
    lightening void;
  - how the socket is retained on the forearm (straps assumed first);
  - alignment of the device's elbow axis with the anatomical elbow, which is not a pure hinge.

## 7. Variant H — transhumeral (modelled)

- **Anatomy assumed:** a residual upper arm that can carry a socket; no elbow.
- **Structure:** upper-arm socket, artificial elbow, artificial forearm (a closed or ribbed
  tube, not a shell around a limb), rigid wrist, the shared hand.
- **Elbow:** not decided. Candidates: friction joint positioned by the other hand; ratchet or
  detent positions with a manual release; fixed angle set by a parameter.
- **Finger actuation:** not decided. There is no joint of the user's left to drive the tendons
  directly. Candidates: a control cable to a harness on the opposite shoulder (the classic
  body-powered arrangement; the harness is not a printed part); a passive hand positioned by
  the other hand; a motor module.
- **Depends on:** the forearm structure and rigid wrist of variant E.
- **Decisions taken for the first build (0.32.0):** the hand is driven by a Bowden control cable
  from a shoulder harness and is independent of the elbow; the elbow is the printed hinge of
  variant E, positioned by the other hand and pinned at 0°, 30°, 60° or 90°. A cable-operated
  elbow and an elbow lock worked from the prosthesis side are not designed.
- **As modelled:** `forearm` carries a dovetail track with a housing stop, and a lock sector on each
  elbow lug; part `tendon_carriage` holds the five tendon knots and the cable end; `gauntlet`
  loses the tensioner and gains a lock tab on each arm and a housing guide; part `cable_hanger`
  joins the cable to the harness. 33 parts (no `act_slider`, no `act_cover`).
- **Checked (digital):** export, mesh and interference for the default and left configurations, at
  elbow angles 0°, 60° and 90°; on 0.52.0 also for the default configuration at 0°, 30°, 60° and
  90° (33 parts each, interference 0 mm³ at all five poses).
- **Not designed:** the harness itself (described as an arrangement in the reference document),
  per-tendon adjusters, a differential between tendons.

## 8. Variant S — shoulder disarticulation (modelled)

- **Anatomy assumed:** no residual arm that can carry a socket. The shells hold no limb.
- **Structure:** shoulder cap held by a chest harness, free shoulder hinge, artificial upper
  arm that carries the electronics, elbow pinned at an angle, artificial forearm that carries the
  two servos, rigid wrist, the shared hand. Both shells are closed (0.51.0): no limb is inside them.
- **Orientation (0.47.0):** with the arm hanging, the palm faces the body, the thumb points
  forward and the elbow flexes forward, bringing the hand in front of the trunk. The palm and
  the wrist connection are those of variants E and H; what turns is the elbow and shoulder
  axes, which are the palm frame's Z axis (lateral–medial) instead of its Y axis. The forearm
  and upper-arm shells are open towards the body. Before 0.47.0 every axis was parallel to the
  wrist pin, so the palm and the open sides of the shells faced forward.
- **Finger actuation (0.47.0, phase 1):** at shoulder level no body movement is left to pull
  a cable, so the hand is closed by the servo drive of the wrist variant
  (`docs/pechand-electronics.md`): the same servos and stepped drums in the forearm part, and
  since 0.51.0 the same 121.5 × 21 mm electronics board (ATtiny3224, CH340N, USB-C breakout,
  charger module), 18650 cell, button and main switch in the upper-arm shell. The control input
  is the button, pressed by the other hand; the firmware is the same. The elbow is passive and pinned; a motorised elbow is out of scope. The tendon
  carriage, the cable hanger and the harness control cable stay in variant H only.
- **Depends on:** the palm, the wrist connection and the elbow lock positions of variants E
  and H; the electronics of the wrist variant's servo drive.
- **As modelled (0.51.0):**
  - `forearm`: a closed housing through `forearm_sections`, from 12 mm to 119 mm proximal of
    the wrist (`elbow_dist` minus the upper arm's widest half, so that the upper arm clears it
    at 90° of elbow flexion), cut flat on the palm bed plane and open there towards the body,
    with 2.4 mm walls (`shoulder_shell_t`). The wrist arms and the two pins per side are those of
    variant E. Proximally it carries the elbow tongue, behind (posterior of) the line 8 mm in front
    of the elbow axis, with the elbow pivot and one lock hole; the tongue is hollow (about 3 mm
    walls), open into the housing, and solid round the pivot, the lock hole and the tray screws.
    Inside: the two servos and five tendon bores through the distal end wall at the fairlead
    pitch; on the tongue's back face, a stub for the sleeve of the servo leads.
    211 × 90 × 49 mm in print, 100.0 cm³ (model volume).
  - `forearm_cover`: the tray, a 2.4 mm plate that closes the medial side and carries the two
    servos standing on posts under their tabs (shafts lateral, in two rows in tandem, the
    proximal one 4 mm further back so that its tendons pass the distal drum), with the drums on
    the horns just under the crown. Four countersunk M3 screws: two into bosses on the distal end
    wall, two into the underside of the tongue.
  - `servo_drum`: the part of the wrist variant, one per servo.
  - `gauntlet` is the upper-arm shell: a closed shell through `upper_sections`, lengthened by
    `upper_arm_ext` (45 mm, so 143 mm long), with end walls and 2.4 mm walls, open towards the
    body for its lid. Its bed is 4.5 mm medial of the forearm's. At the elbow it carries a fork of
    two plates perpendicular to the tilted elbow axis (see the carrying angle), each with the pivot
    and the four lock holes at 0°, 30°, 60° and 90°; at the shoulder two lugs, one on the bed and
    one at the crown. On its front wall: seats for the button (inside a guard ring) and the main
    switch. In the back half of its proximal end wall: the opening for a USB-C plug into the
    board's breakout, under the cap. In its back wall: the light hole of the status LED and a stub
    for the sleeve of the servo leads. 217 × 112 × 71 mm in print.
  - `upper_cover`: the lid, a 2.4 mm plate that closes the medial side of the upper arm and
    carries the 121.5 × 21 mm electronics board on edge in two slot posts (the pod's board turned
    over, copper face to the back wall, USB-C end proximal; its end sits in a groove of the end
    wall), the 18650 cell in two saddles, and posts that hold the button and the switch in their
    seats. Four countersunk M3 screws into the medial webs of the shell.
  - Only the two servo leads cross the elbow, in a sleeve on its back between the two stubs; the
    stubs move about 18 mm apart between 0° and 90°, so the sleeve needs that much slack. The
    route is drawn as an aid (`sleeve_aid`).
  - `elbow_pin`: a printed Ø6 mm snap pin, 64.4 mm shank at the default carrying angle
    (56.6 mm before 0.50.0), through the fork and the tongue, head on the lateral face. The
    elbow is set by an M3 × 80 screw with nut (or a 3 mm rod)
    through the lock holes of the fork and the tongue.
  - `shoulder_cap`: unchanged in shape, turned with the hinge: its arms lie inside the shell's
    lugs, and `shoulder_flex` swings the arm forward (before 0.47.0 it swung it backward).
  - 36 parts; six `wrist_pin` (two wrist pivots, two wrist locks, two shoulder pivots).
- **Mass (0.51.0, estimates):** PETG at 1.27 g/cm³ times an assumed print fill of 0.75–0.9, and
  the purchased parts at catalogue masses (micro servo 9 g each, 18650 cell 47 g, board with its
  modules 16 g, button, switch, wires, screws and sleeve 15 g). Upper arm with its contents about
  256 g, centre of mass about 99 mm below the shoulder axis; forearm with the servos about 145 g
  at about 270 mm; hand about 121 g at about 443 mm. The arm: about 523 g, centre of mass about
  226 mm below the shoulder axis (about 1.2 N·m about the shoulder hinge with the arm held
  horizontal). The cap (about 155 g, estimated for the 130 mm cap) rests on the body. Estimates, not weighed parts.
- **Placement against the body:** the cap's assumed side of the trunk is 3 mm medial of the
  most medial point of the arm, the fingertips of the open hand at rest, so the hanging hand
  clears the hip. Since the 0.60.0 thumb, which hangs below the palm, that point is the thumb tip
  and the arm hangs about 51 mm off the chest at the upper arm (34 mm before). The 0.61.0 thumb's
  tip at rest lies 0.8 mm less far below, so the arm comes 0.8 mm closer (body check re-run on
  two bodies, section 8). The
  default `shoulder_cap_depth` is 147 mm (130 mm from 0.49.0 to 0.59.3), so the lateral end of the cap is flush with
  the upper-arm shell's lateral face. With the shorter `shoulder_cap_reach` (25 mm), that is all the cap must
  cover where no limb is.
- **Carrying angle (0.50.0):** with the elbow straight the forearm angles outwards by
  `carry_angle` (default 12°, 0–15°), as the carrying angle of a natural elbow. The elbow axis
  is tilted by that angle in the upper-arm shell and stays perpendicular to the forearm, so the
  angle disappears as the elbow flexes: at 90° the forearm points straight forward and the hand
  stays in front of the trunk. The forearm part and the tray are unchanged. The fork plates of
  the upper-arm shell are perpendicular to the tilted axis: the medial plate is a wedge, flat on
  the bed, 4 mm thick at its root and about 16 mm at the lock sector; the lateral plate is
  tilted and needs support as before. The forearm sits 9 mm further out along the axis. Measured with `tools/render/person.py` on five generated bodies, the hanging hand clears the body by 22–67 mm with the hand closed in 0.51.0 (26–75 mm in 0.50.0; before 0.50.0 it reached up to 37 mm into the hip of the 1600 mm bodies); at 90° it clears by 118–129 mm. Geometric comparison with generated bodies, not a fitting.
  The angle is fixed per print; whether 12° suits a given person is to be decided at fitting.
- **Cap shape (0.34.0):** the cap is a saddle: a closed lateral part with the floor and the hinge
  arms, and a top band and anterior and posterior wings over the trunk (`shoulder_cap_reach`,
  `shoulder_slope`, `shoulder_wing_drop`). The body shape behind it is assumed, symmetric front
  to back, and not taken from a person. Since 0.49.0 the sections are ellipses
  (`shoulder_cap_exp` = 2; up to 0.48.0 a fixed exponent of 2.5). The rise towards the neck
  (`shoulder_slope`) applies only over the trunk; lateral of the side of the trunk the cap is a
  dome over the hinge.
- **Checked (digital, 0.51.0):** export, mesh and interference for the right and left arm, with
  the elbow at 0°, 30°, 60° and 90°, the shoulder at 0° and 50°, and `carry_angle` 0°, 12° and
  13°; the cap meets the upper-arm shell between 52° and 54° of shoulder flexion (0.47.0). The
  servos, the board, the cell, the button and the switch, drawn at their assumed sizes, do not
  intersect the printed parts at elbow 0°, 30°, 60° and 90°. With `upper_arm_ext` 45 the
  upper-arm shell fits a 220 mm bed up to `carry_angle` 13° (the assert stops 14° and 15°). The
  other variants export byte-identical parts.
- **Printing:** the forearm prints on its open rim and the tray flat on its outer face; the
  upper-arm shell prints on its bed and its lid flat on its outer face. The plates at the upper
  arm's crown (the lateral elbow plate and the lateral shoulder lug) need support, as do the roofs
  of the button and switch seats; the roof of the hollow tongue is a bridge. Load paths and
  stiffness of the plate hinges and of the 2.4 mm walls are not analysed.
- **Open decisions:**
  - the harness that carries the arm (not designed), a shoulder lock or friction, abduction;
  - a motorised elbow (phase 2) and an input other than the button (for example a sensor on
    the trunk);
  - the weight of the arm (about 523 g estimated, mostly the shells and the hand), which hangs
    from the cap;
  - the arm is still shorter than a natural arm: the prosthesis fingertips hang above the natural
    ones (table below); a longer upper arm needs a split part on a 220 mm bed;
  - the sleeve of the servo leads (material, strain relief at the stubs) and the wire routes
    inside the shells;
  - the forearm housing ends where the upper arm's widest half clears it at 90°, so a wider upper
    arm shortens it; since the board and the cell left it (0.51.0) it still holds the two servos
    with `auto_fit` and an upper arm 106 mm wide (checked), but the margin is small;
  - the carrying angle is a fixed setting (`carry_angle`); whether 12° suits a given person is
    to be decided at fitting;
  - shaping the cap to a body, which a parametric superellipse loft may not describe well enough.

![Shoulder variant on a schematic mannequin, front](../assets/renders/pechand-shoulder-body-front.png)

The mannequin in `assets/renders/pechand-shoulder-body-*.png` is a set of ellipsoids sized from
the device (stature = shoulder-to-fingertip length / 0.44). It shows scale and placement only;
it is not a body model and says nothing about fit.

### On a generated person

| | | |
|---|---|---|
| ![Shoulder variant on a generated person, front three-quarter](../assets/renders/pechand-shoulder-person-front.png) | ![Back three-quarter](../assets/renders/pechand-shoulder-person-back.png) | ![Elbow at 90°](../assets/renders/pechand-shoulder-person-elbow.png) |

Render: a generated 3D model of a person (MakeHuman/MPFB, male macro 1, 1700 mm, right arm
removed at the shoulder joint) wearing the PEC HAND shoulder device with its default cap, for
illustration. Not a fitting and not evidence of fit. The device is placed
as the model exports it, and the body is placed against it: the trunk side (`sh_yw`) at the
body's most lateral point, the top band 3 mm (`pad_t`) above the skin, and the wings balanced
front to back. The clothes, the strap and its path are drawn for illustration; the harness is
not designed. Made with `tools/render/person.py` (needs the MPFB extension in Blender).

**Cap defaults (0.49.0).** The defaults `shoulder_cap_ap` 180, `shoulder_cap_reach` 25,
`shoulder_wing_drop` 25, `shoulder_cap_len` 65, `shoulder_slope` 25, `shoulder_cap_exp` 2 and
`shoulder_cap_depth` 130 mm were chosen against five generated bodies (0.60.0 raised the depth to 147 mm for the new thumb; the body check was re-run on B4 and on the male illustration figure only, see below). Until 0.48.0 they were
120, 45, 40, 90, 15, 2.5 (fixed) and 175. All bodies are MPFB, placed by the same rules:

| Body | MPFB macros, stature | Wings, smallest clearance (0.48.0) | Wings, smallest clearance (0.49.0) | Top band min / median | Lateral part median / max | Prosthetic fingertips above the natural ones (0.49.0 / 0.51.0) |
|---|---|---|---|---|---|---|
| B1 | default, 1700 mm | −20.3 mm | 11.0 mm | 3.0 / 15 mm | 61 / 104 mm | 124 / 81 mm |
| B2 | gender 0, 1600 mm | −16.2 mm | 12.9 mm | 3.0 / 15 mm | 62 / 106 mm | 54 / 11 mm |
| B3 | gender 1, 1800 mm | −25.4 mm | 8.0 mm | 3.0 / 15 mm | 60 / 102 mm | 195 / 152 mm |
| B4 | gender 1, weight 0.8, muscle 0.7, 1800 mm | −27.3 mm | 6.5 mm | 3.0 / 16 mm | 61 / 103 mm | 204 / 160 mm |
| B5 | gender 0, weight 0.8, 1600 mm | −17.3 mm | 11.7 mm | 3.0 / 15 mm | 62 / 105 mm | 53 / 10 mm |

The distance is signed, from the cap's inner face to the skin; a negative value means the cap
is inside the body. With the 0.48.0 defaults the wings reached into every body at their medial
rim. The 0.49.0 cap clears all five by at least `pad_t`; B4 limits the front-to-back size. The
fit maps of that comparison showed B1 and B4; since 0.60.0 they show the male figure and B4
(see below).

The cap is a low dome: its top is 93 mm above the shoulder axis at the side of the trunk
(118 mm up to 0.48.0). It cannot come lower without lifting the arm, because the body rests on
the top band: each millimetre taken off `shoulder_cap_len` lifts the arm by one. The empty
lateral part, where there is no limb, still stands a median 60–62 mm and at most about 105 mm
off the closed shoulder, because the hinge lies about 69 mm lateral of the side of the trunk.

With the arm hanging straight (no carrying angle, before 0.50.0) the hand was inside the hip of
B1 (5.5 mm open, 8.0 mm closed), B2 (27.5 / 32.4 mm) and B5 (29.2 / 36.7 mm). With the 12°
carrying angle (0.50.0) it clears all five, hand open / closed: B1 74.0 / 55.0 mm, B2
52.2 / 29.6, B3 90.7 / 74.5, B4 86.3 / 73.1, B5 50.6 / 25.9; the forearm part clears by 66–83 mm
and the upper-arm shell by 34–42 mm. With the closed shells and the 45 mm longer upper arm
(0.51.0) the hand hangs lower, where the hip is wider, and still clears all five: B1 70.2 / 46.6 mm,
B2 53.1 / 23.2, B3 88.5 / 67.4, B4 83.3 / 66.3, B5 51.7 / 21.6; the forearm part clears by
63–87 mm and the upper-arm shell by 34–42 mm. With the elbow at 90° the hand clears by
118–129 mm. The prosthetic fingertips now hang 10–160 mm above the natural ones (table). The
three illustrations above use a separate 1700 mm male figure. On that figure the closed hand cleared the trunk by 63.2 mm (0.59).

**With the 0.61.1 thumb and the 147 mm cap** (`tools/render/person.py`, re-run on two bodies
only): on the 1700 mm male figure of the illustrations the hand clears the body by 80.9 mm open
and 71.5 mm closed, the upper-arm shell by 45.8 mm and the forearm by 93.3 mm; on B4 by 78.7 /
73.4, 44.4 and 91.5 mm (0.61.0 thumb: 84.1 / 74.0, 51.2, 98.7 and 84.4 / 75.9, 49.8, 96.9 mm;
0.60.0 thumb: 70.2 / 71.4, 52.0, 99.5 and 72.6 / 72.2, 50.6, 97.7 mm). The cap stays outside both bodies: wings at least 10.0 mm (figure) and
6.5 mm (B4), top band 3.0 mm minimum (median 14.5 / 15.2 mm), lateral part median 67–68 mm and
at most 120 mm off the shoulder (it is 17 mm deeper). B1, B2, B3 and B5 were not re-run. The
first fit map now shows the 1700 mm male figure
([fit map](../assets/renders/pechand-shoulder-person-fit.png)), the second B4
([fit map](../assets/renders/pechand-shoulder-person-fit-body2.png)).

These are geometric comparisons with five generated bodies, not evidence of comfort, of how
well the cap holds the arm, or of load transfer. A real cap still has to be set from
measurements, a cast or a scan.

## 9. Build order

1. E — forearm part, upper-arm cuff, elbow hinge, elbow travel check.
2. WL — reuses E's cuff and hinge with W's gauntlet and actuation.
3. H — modelled with a cable-driven hand and a pinned elbow; a cable-operated elbow remains open.
4. S — modelled with a free shoulder hinge and a saddle cap over an assumed shoulder; since 0.47.0 turned so that the palm faces the body, with the hand closed by servos in the forearm part; fit to a real body, the harness and a motorised elbow remain open.

Each variant is added behind `arm_style`, with its own part IDs, export list in
`tests/export_parts.sh`, parameter table and limitations in `docs/pechand-reference.md`, and
an entry in `CHANGELOG.md`. A variant counts as modelled (section 2) when its export, mesh and
interference checks pass; the aim is the default, left, small and large test configurations,
and its section names the ones run.

## 10. Conventions for all variants

- One file, native OpenSCAD only, as for W.
- Origin stays on the wrist position of the hand (the palm frame does not move); proximal
  joints are placed along −X from it with their own 4×4 frames.
- Enclosures follow the limb: shells are lofts through limb sections, not boxes.
- Hardware sizes, clearances and minimum structural dimensions do not scale with limb size.
- Every assumed limb dimension is a Customizer parameter with an `assert()`, and is stated as
  an assumption in the reference document.
