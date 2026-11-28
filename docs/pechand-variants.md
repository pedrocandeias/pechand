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
| W | `"wrist"` | Wrist present with active flexion; partial palm or carpus | Forearm gauntlet | Wrist flexion | none | Built (default) |
| WL | `"wrist_long"` | As W, when more support is wanted | Forearm gauntlet plus upper-arm cuff, free elbow hinge | Wrist flexion | none | Planned |
| E | `"elbow"` | Transradial: elbow present with active flexion, no wrist | Forearm socket plus upper-arm cuff | Elbow flexion | wrist (rigid) | Built as geometry (0.31.0), not printed |
| H | `"humeral"` | Transhumeral: residual upper arm, no elbow | Upper-arm socket, harness | Shoulder harness cable, passive, or motor (open) | elbow, wrist | Planned |
| S | `"shoulder"` | Shoulder disarticulation: no usable residual arm | Shoulder cap, chest harness | Harness cable, passive, or motor (open) | shoulder (passive), elbow, wrist | Planned |

`arm_style` is the Customizer switch in `openscad/pechand.scad` that selects the variant.
Only the values marked Built exist in the file.

## 3. What every variant shares

Unchanged across variants, and to be kept in one place in `pechand.scad`:

- the five digits, their pins, pads, tendon tie bars and elastic channels;
- the palm with its knuckle block, dorsal tendon runs and fairleads at the proximal rim;
- the tensioner (block, five sliders, M3 adjusters, flush lid), wherever it is mounted;
- the tendon travel required to close the digits, computed from the joint geometry;
- the checks: `assert()` relationships, part export, mesh check, interference view.

What changes per variant is the structure proximal of the palm, the place where the tensioner
sits, and the function that gives the tendon travel available from the driving joint.

## 4. Variant W — wrist-powered (built)

See `docs/pechand-reference.md`. Wrist flexion moves the palm relative to the forearm
gauntlet; the tensioner is on the gauntlet; the tendons cross the wrist on the dorsal side.

## 5. Variant WL — wrist-powered with upper-arm cuff (planned)

- **Anatomy assumed:** as W.
- **Idea:** the W gauntlet plus an upper-arm cuff, joined by a free elbow hinge, to spread the
  suspension over two limb segments. Actuation is unchanged.
- **New parts:** upper-arm cuff, two elbow side bars or arms, elbow pins.
- **Depends on:** the cuff and elbow hinge of variant E; it is E's structure with W's actuation.
- **Open decisions:** whether the added weight and bulk are justified; this needs a reason
  from an actual fitting, not from the model.

## 6. Variant E — elbow-powered, transradial (built as geometry)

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
- **As built (0.31.0):**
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
- **Checked:** export, mesh and interference for default, left, small and large elbow
  configurations. Not checked: slicing, printing, fit, loads, WASM.
- **Still exposed:** the tendon span across the elbow, between the duct and the tensioner.
- **Known limitation:** the elbow cannot flex beyond the angle of full closure without
  overloading the tendons; a compliant element or a lower travel ratio is not designed.
- **Open decisions:**
  - the fixed wrist angle (0° assumed first);
  - whether the palm's limb cavity, unused at this level, should be closed or kept as a
    lightening void;
  - how the socket is retained on the forearm (straps assumed first);
  - alignment of the device's elbow axis with the anatomical elbow, which is not a pure hinge.

## 7. Variant H — transhumeral (planned)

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
- **Main risks to record when it is designed:** the lever arm from socket to hand is several
  times longer than in W, so bending loads on printed parts and on the socket are much higher;
  suspension of a socket on the upper arm; weight.

## 8. Variant S — shoulder disarticulation (planned)

- **Anatomy assumed:** no residual arm that can carry a socket.
- **Structure:** shoulder cap held by a chest harness, passive shoulder joint, artificial upper
  arm, then as variant H.
- **Finger actuation:** as H, with fewer body movements available for a harness cable.
- **Depends on:** variant H in full.
- **Main risks to record when it is designed:** the whole arm hangs from the harness; the cap
  must be shaped to a body, which a parametric superellipse loft may not describe well enough;
  weight is the dominant constraint. A motor is the likely actuation and is out of scope of
  the body-powered brief.

## 9. Build order

1. E — forearm part, upper-arm cuff, elbow hinge, elbow travel check.
2. WL — reuses E's cuff and hinge with W's gauntlet and actuation.
3. H — artificial forearm and elbow; decide elbow type and actuation first.
4. S — shoulder cap and passive shoulder; decide actuation first.

Each variant is added behind `arm_style`, with its own part IDs, export list in
`tests/export_parts.sh`, parameter table and limitations in `docs/pechand-reference.md`, and
an entry in `CHANGELOG.md`. A variant counts as built only when its export, mesh and
interference checks pass for the default, left, small and large test configurations.

## 10. Conventions for all variants

- One file, native OpenSCAD only, as for W.
- Origin stays on the wrist position of the hand (the palm frame does not move); proximal
  joints are placed along −X from it with their own 4×4 frames.
- Enclosures follow the limb: shells are lofts through limb sections, not boxes.
- Hardware sizes, clearances and minimum structural dimensions do not scale with limb size.
- Every assumed limb dimension is a Customizer parameter with an `assert()`, and is stated as
  an assumption in the reference document.
