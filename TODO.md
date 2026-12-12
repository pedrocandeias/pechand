<!-- pechand-version: 0.66.1 (2026-12-12) -->
# TODO — PEC HAND reference prototype

This file holds the design brief for the standalone reference prototype
(`openscad/pechand.scad`) and tracks progress against it.

Status legend: `[x]` implemented and checked as described in
`docs/pechand-reference.md`, `[~]` implemented but only partly checked or with a
known limitation, `[ ]` not started.

## Progress against the brief

Last updated 2026-12-01. Details and the record of checks: `docs/pechand-reference.md`.
Boxes record the model and its digital checks only. Physical steps (slicing, printing,
assembly, bench tests) are listed without a box under "Physical work": their status is the
author's to record.

### 1. Scope and mechanical architecture
- [x] Reference architecture chosen and stated: wrist-powered, partial hand with mobile wrist
- [x] Palm, four fingers, thumb, hinge axes, replaceable pins
- [x] Tendon routing, anchors (knot pockets), per-tendon tension sliders
- [x] Elastic return (dorsal cord; covered channel on the phalanges since 0.29.1, palm knot pockets still open)
- [x] Physical extension and flexion stops on every joint
- [x] Wrist hinge, forearm gauntlet, strap slots
- [x] Tensioner cover removed (sliders held by channel lips); dorsal palm cover removed (closed dorsal tendon runs with access windows)
- [~] Palmar closure in TPU (0.55.0): the palm is 10.4 mm deeper (`palm_deep`) and two flat plates close it flush with
      its underside, keeping `pad_t` from the assumed residual palm: `palm_cover` (removable, snap lip, ventilation holes,
      off for donning: the residual palm cannot pass the gauntlet's hinge arms) and `palm_plate` (glued over the pocket);
      they replace the palmar strap; whether the lip holds the wrist-flexion reaction, the glue bond and skin contact
      are bench-test items
- [x] Actuation module interface (deck, bolt pattern, tendon line)
- [x] Load path explained; tendon travel estimated in the model with stated assumptions
- [~] Assembly method: pin directions and threading sequence documented and illustrated (`docs/pechand-assembly.md`)
- [~] Fingers have two segments each (distal part stands for middle + distal phalanx)
- [~] Thumb opposition is configurable at design time only
- [x] Cupped rest posture, knuckles level with the palm's bed plane (near-flat palmar surface when open;
      since 0.55.0 the palm itself is 10.4 mm deeper behind the knuckles, closed by flat TPU plates),
      and, since 0.61.0, a two-motion thumb (a swivel normal to the palm, then a fold over the palm, one
      tendon, sequenced by lever arms) set to form an open ring with the little finger; it does not meet
      the index, so there is no pinch; the order of the two motions is a bench-test item; since 0.61.1
      the thumb's base sits two thirds of the way from the wrist to the knuckles, with shorter phalanges
- [~] Grip is assessed by geometry only (apertures, clearances); object and force tests are bench-test items
- [x] Elbow-powered architecture as a separate variant (`arm_style = "elbow"`, 0.31.0; see section 7, limb-level variants)
- [ ] Differential / whippletree between tendons

### 2. Organic geometry
- [x] Superelliptical lofts for palm, digits and forearm shell; tapered digits; local hulls
- [x] Flat faces integrated for printing (digit palmar flats, palm service facet, deck)
- [~] Fingertips round down to the pad; the dorsal fairing that replaced the box-shaped module envelope was removed in 0.23.0, since 0.24.0 the tensioner block's sides, rear and front slope down to the shell, and since 0.25.0 it has a flush sliding lid
- [x] Thumb swivel tongue blends into the radial palm wall through a tapered mound
- [~] Palm wrist lugs blend out of the side walls; since 0.27.0 they stand outside the gauntlet arms (4 mm thick since 0.27.1), and since 0.28.0 the palm flares at the wrist so they lie in the wall again; lug and hinge-arm rims rounded (1.2 mm)
- [ ] Thumb base, palmar side: the relief cut for the thumb leaves a pointed corner at the bed plane
- [ ] Edge audit of every skin-facing edge (gauntlet end rims are now rolled; strap slots, bed-face edges, the rear fins and the foot line of the tensioner block are still sharp)
- [x] Palm top drops to finger height and is rounded above the knuckles; hinge knuckle roots sloped
- [x] Softer edges: rounder palm section, rounded facet and fairing-roof edges, rolled proximal rim, rounded wrist lugs
- [x] Palm underside at the knuckles is one face with a chamfer to the bed plane (no stepped chin blocks)
- [~] Still angular by function (the dorsal facet of the palm is arched since 0.30.0): knuckle stop faces, bed faces; the tensioner block and its cover
- [ ] Curved digit centre lines

### 3. Parametric customisation
- [x] All listed parameter groups present, with inputs separated from derived values
- [x] Hardware, clearances and minimum sizes independent of hand size
- [~] Ranges: default, small and large configurations exported and checked; not exhaustive
- [~] Automatic fit (`auto_fit`): digit widths, palm thickness, thumb position, limb sections and shoulder cap follow the
      measured palm and wrist; size limits listed in `docs/pechand-reference.md`; the rules are geometric assumptions;
      palm 68 × 78 mm fails the mesh check without an assert catching it
- [ ] Per-finger joint limits (currently one MCP and one PIP limit for all four fingers)

### 4. 3D printing
- [x] Print orientation and flat bed face for every part; build-volume asserts and mesh check
- [x] Independent, labelled clearances (diametral / per side)
- [x] Calibration coupon (pin fits, tendon passage, cover interface)
- [x] Flexible pads exported separately
- [~] Printed snap pins (`pin_style = "snap"`, default) with counterbored seats; their strength is a bench-test item,
      and the small hand needs rod pins
- [~] Supports: locations identified by reasoning (section 7 of the reference)

### 5. Future motorisation
- [~] Mounting geometry, tendon connection points, stroke defined; the body-powered gauntlet has no enclosure since the fairing was removed (0.23.0); the servo pod replaces the tensioner (`drive = "servo"`)
- [~] Motorised module design: servo pod with stepped drums, enclosure and electronics board (`drive = "servo"`, from 0.35.0); servo force sizing, a differential between the fingers and cable clips not designed
- [~] Shoulder variant: servos and drums in the forearm part (0.47.0); since 0.51.0 the 121.5 × 21 mm board, the cell, the button and the main switch in the closed upper-arm shell, on its lid, following its form, with the USB-C opening under the cap; only the servo leads cross the elbow, in a sleeve; wire routing inside the shells and a motorised elbow not designed
- [ ] Myoelectric sensing and control (out of scope for the mechanical prototype)
- [x] Visual step-by-step assembly guide for the four variants (0.38.0): `docs/pechand-assembly.md`, images in `assets/assembly/` from the `build` mode of `tools/render/render.py`
- [~] Electronics for the wrist variant (from 0.33.0; details and digital checks in `docs/pechand-electronics.md`): covered pod for one or two servos with stepped drums, an 18650 cell and one electronics board (`drive = "servo"`; 149.5 × 84.9 × 26.5 mm, a USB-C port on top with a lead-in, for one-handed plugging, and a light hole for the status LED, the gauntlet lengthened automatically, the same pod for both hands); three input variants (`servo_input`); the main board `electronics/kicad/pechand-board/` (ATtiny3224, CH340N and USB-C breakout, charger module, 5 V boost; 121.5 × 21 mm, single-sided; what plugs in where in `assets/electronics/board-connections.svg`); a XIAO ESP32 alternative, hand-wired or on its own board, in `docs/pechand-electronics-xiao.md`; a printed `button_cap` in the bore of the guard ring, retained by a flange under the roof; a printed `tendon_comb` in the distal nose with one open slot per tendon, laid in before the cover goes on; firmware with programmed grips, hold-to-close proportional button control (default; toggle and hold modes kept), button guard against knocks, double-tap lock, battery readout (three taps), low-battery warning and cut-off, and `HAND_LEFT`; the differential between fingers is not designed

### 6. OpenSCAD implementation
- [x] Standalone file, native features only
- [x] Assembled, exploded, part, print-layout, section and interference views; open/closed pose
- [x] Preview and export quality; every part individually exportable without visual aids
- [~] Browser/WASM: written to be compatible; a WASM build is not part of the digital checks

### 7. Verification and deliverables
- [x] `assert()` checks for ranges and dimensional relationships
- [ ] Deviation from the brief: the tensioner body is integrated in the gauntlet (0.9.0), so the actuation module is no longer interchangeable without reprinting the gauntlet
- [x] All 32 parts exported and mesh-checked (watertight, single body, fits build volume)
- [x] Interference view checked at five poses (default, left, small, large); thumb/index
      pair only to pose 0.5 because they meet by design
- [x] Small hand passes with `wrist_flex_max=54`, rod pins, `pin_d_ref=3` and `anchor_d=4.8`
- [ ] Deviation from the brief: the dorsal fairing is removed (0.23.0); the tensioner has a flush sliding lid (`act_cover`, 0.25.0); a motorised drive is a separate pod that replaces the tensioner (`drive = "servo"`) rather than an enclosure over it
- [x] Deliverables 1–10 written in `docs/pechand-reference.md`
- [x] Document checks: `tests/check_docs.py` (links, part IDs, parameter defaults, pins, KiCad projects) and version stamps (`tools/version.py check`), run by `tests/export_parts.sh`
- [~] Limb-level variants (`docs/pechand-variants.md`, section 2 defines the status words): W wrist-powered modelled (default); E elbow-powered modelled (33 parts with `forearm`, 0.31.0); H transhumeral modelled (33 parts, 0.32.0; harness described, not designed); S shoulder modelled (36 parts; saddle cap 0.34.0; turned so that with the arm hanging the palm faces the body, pinned elbow, hand closed by two servos in a forearm housing with a tray, 0.47.0; cap defaults set against five generated bodies, 0.49.0; 12° carrying angle, 0.50.0; closed shells with the board, cell, button and switch in a 45 mm longer upper arm, 0.51.0); WL planned. Open for S: harness, shoulder lock, a motorised elbow, the sleeve of the servo leads, the arm still shorter than a natural arm
- [~] PEC HAND 2.0 (`openscad/pechandv2.scad`, `docs/pechand-v2.md`): the mechanics of `pechand.scad` 0.66.0 with a more human skin (no openings, covered joints, nails, flat palmar side for thermoforming, 0.66.0); export, mesh and interference pass in seven configurations, the large `auto_fit` hand fails as in 0.65.2; the closed upper arm of the shoulder variant is still to come
- [~] PEC HAND 2.1 (`openscad/pechandv21.scad`, `docs/pechand-v21.md`): the redesigned hand (covered flexure joints, thumb after the reference hand, contact between the digits), the 2.0 model until 0.66.0
- [~] Parametric FreeCAD port (`tools/freecad/build_parametric.py`): all 32 parts of the wrist variant in the document; the palm is not yet robust to every change; the full comparison with the OpenSCAD export has no recorded result yet

### Physical work (status recorded by the author)
- Slice every part and inspect walls, supports, passages and small features
- Print the coupon, then the hand; tune clearances
- Assemble and try the pin directions and threading sequence
- Bench tests (section 9 of the reference notes); hardware runs of the firmware and the boards

### Housekeeping
- [ ] `tools/bin/openscad` points at `tools/squashfs-root`, which is missing on this machine
- [x] Legacy multi-file sources and third-party reference files moved to the git-ignored
      `openscad/old/`; agent instruction files are kept locally and not tracked

---

## Design brief

Act as an industrial designer, mechanical engineer and OpenSCAD developer experienced in parametric design, tendon-driven mechanisms and design for additive manufacturing.

Create a fully parametric upper-limb prosthesis prototype in OpenSCAD, inspired by the mechanical principles of e-NABLE devices. Design its components specifically for desktop FDM/FFF 3D printing, physical assembly, maintenance and bench testing.

The initial version must be mechanically actuated and operate without electronics. Its architecture must allow future adaptation to motor-driven tendons and myoelectric control.

Use an organic, anatomically inspired design language with curved surfaces, tapered sections and smooth transitions.

## 1. Scope and mechanical architecture

Develop one complete, mechanically coherent reference configuration before adding optional variants.

State the assumed residual limb anatomy and explain the corresponding body-powered actuation method. Treat wrist-powered and elbow-powered configurations as separate architectures with their own attachment and actuation requirements.

Include:

- A palm structure.
- Four fingers with articulated phalanges.
- A thumb with configurable opposition.
- Defined joint axes, hinge features and replaceable pins.
- Tendon routing, anchoring and tension adjustment.
- An elastic return mechanism.
- Physical joint stops.
- The appropriate wrist, forearm and attachment components for the selected architecture.
- Removable covers where required for assembly and maintenance.
- A defined interface for an interchangeable actuation module.

Explain the mechanical path from the user's input movement to finger flexion. Estimate the required tendon travel from the proposed geometry and state any simplifying assumptions.

Every moving component must have a physically achievable assembly method. Show pin insertion directions, fastener access and the sequence for threading and securing tendons.

## 2. Organic geometry

Create the principal shapes procedurally in OpenSCAD using suitable combinations of:

- Variable elliptical or superelliptical cross-sections.
- Tapered lofts.
- Curved centre lines.
- Local hull operations.
- Rounded transitions.
- Procedural polyhedra where useful.

Give the palm a shaped three-dimensional volume, the fingers tapered profiles and the forearm shell a curved, variable cross-section.

Preserve accurate joint alignment, mechanical interfaces and sufficient material around holes and tendon passages as the organic shape changes.

Use flat or chamfered surfaces where they improve printing or assembly, integrating them into the overall design.

Avoid imported STL or OBJ geometry and computationally expensive operations where simpler constructions achieve the same result.

## 3. Parametric customisation

Use millimetres and degrees. Centralise user-facing parameters and document their dependencies.

Include parameters for:

- Left or right hand.
- Palm length, width, thickness and curvature.
- Individual finger and phalanx lengths.
- Finger width, thickness, taper and spacing.
- Thumb position, length and opposition angle.
- Joint travel limits.
- Wrist and forearm dimensions.
- Multiple cross-sections defining the forearm or attachment shell.
- Padding allowance and interface clearance.
- Shell thickness and local reinforcement.
- Pin, screw and tendon dimensions.
- Hole compensation, moving clearances and assembly gaps.
- Printer build volume and rendering resolution.

Customisation must use meaningful dimensional relationships rather than uniform scaling.

Keep hardware sizes, manufacturing clearances and minimum structural dimensions independent of anthropometric scaling.

Clearly identify which dimensions are user inputs and which are derived. Provide one illustrative default configuration and document its supported parameter ranges.

## 4. Mandatory requirements for 3D printing

Assume the following configurable starting conditions:

- FDM/FFF printing.
- A 0.4 mm nozzle.
- A nominal 0.2 mm layer height.
- A 220 × 220 × 250 mm build volume.
- Separately printed components assembled with accessible commercial hardware.

These are design assumptions, not validated manufacturing settings.

For every printed component:

- Define a suitable print orientation.
- Ensure it fits within the configured build volume.
- Provide a stable build-plate contact surface or explain the required adhesion strategy.
- Consider layer direction relative to the expected loads.
- Minimise supports and identify where they remain necessary.
- Ensure all required supports can be physically removed.
- Preserve printable walls and small features.
- Reinforce hinge roots, pin holes, tendon anchors and other load-bearing areas.
- Allow individual replacement after wear or damage.

Use separately printed joints with replaceable pins for the reference design.

Tendon passages must be accessible for threading, inspection and replacement. Use open grooves with removable covers or printable passages that can be cleared and inspected. Avoid enclosed channels requiring inaccessible internal supports.

Include independent parameters for hole compensation, pin clearance, sliding clearance and cover fit. State whether each clearance is per side, radial or diametral.

Provide a small calibration coupon containing representative pin-and-hole fits, a cover interface and a tendon passage so these features can be tested before printing the complete assembly.

Keep CAD wall thickness separate from slicer settings such as perimeter count and infill. Explain how the proposed geometry and slicer settings should work together.

Suggest materials for bench prototypes and explain the relevant trade-offs. Export any optional flexible pads separately from rigid components.

## 5. Future electromechanical and myoelectric adaptation

Provide a concrete mechanical interface through which a future actuator can pull the existing tendon system.

Define:

- The actuation module's mounting geometry.
- Tendon connection points.
- Required tendon stroke.
- An adjustable actuator envelope.
- Access for replacement and maintenance.
- Optional cable routing and removable electronics enclosures.

The mechanical configuration must remain complete and usable without those optional electronic components.

Preserve the hand's tendon interfaces and mounting references wherever practical when replacing the body-powered module with a motorised module.

Clearly distinguish mechanical provisions for future motorisation from the additional sensing, control and testing needed for a myoelectric system.

## 6. OpenSCAD implementation and export

Deliver a complete, executable, standalone `.scad` file organised into reusable modules, with no external library dependencies.

Use native OpenSCAD features and target compatibility with browser-based OpenSCAD/WASM environments. State which execution environment, if any, was actually tested.

Implement:

- An assembled view.
- An exploded view.
- Individual component selection.
- A print layout with components placed in their intended print orientations.
- A cross-section view for inspecting internal features.
- Simple open and closed hand poses.
- Separate preview and export quality settings.

Every physical component must be independently selectable for STL export.

An individual export must contain only the intended printable component. Keep tendon illustrations, hardware reference models, movement guides and other visual aids out of printable exports.

Use consistent coordinates, joint axes and part identifiers. Ensure the exported geometry represents closed, manifold solids without unintended disconnected fragments or zero-thickness features.

## 7. Verification and deliverables

Use `assert()` for parameter ranges and explicit dimensional relationships.

Clearly distinguish these checks from mesh validation, interference inspection, mechanical testing and clinical assessment.

If execution tools are available:

- Perform a full render and export each unique printable component.
- Inspect the exported geometry for errors.
- Check the assembled model in representative open, intermediate and closed poses.
- Inspect sliced parts if a slicer is available, paying particular attention to walls, supports, internal passages and small features.
- Identify the software used and report the checks actually completed.

If a check cannot be performed, state that clearly.

Provide:

1. A brief explanation of the reference architecture and assumptions.
2. The complete standalone OpenSCAD code.
3. A parameter table with units and illustrative defaults.
4. A component list and individual STL export instructions.
5. A bill of materials for printed and purchased parts.
6. Assembly and tendon-threading instructions.
7. A per-part printing table covering orientation, material, supports and proposed slicer settings.
8. Instructions for using the calibration coupon.
9. A concise bench-testing plan covering joint movement, tendon friction, return action, wear and repeated operation.
10. The strategy for future motorisation and the remaining engineering limitations.

Deliver actual implemented geometry. Do not leave essential modules as placeholders or substitute a conceptual description for executable code.

Prioritise a complete, printable and assemblable reference prototype, then refine its organic appearance.

Treat the result as an experimental prototype requiring physical testing and appropriate professional assessment before use on a person.
