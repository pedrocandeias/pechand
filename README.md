<!-- pechand-version: 0.48.0 (2026-11-29) -->
# PEC HAND

PEC HAND is an open-source, parametric upper-limb prosthesis prototype written in OpenSCAD
for FDM 3D printing. It is body-powered and tendon-driven: bending a joint of the user's own
limb pulls five cords that close the fingers, and elastic cords open them again.

![Wrist-powered variant closing](assets/renders/pechand-wrist.gif)

> **Experimental bench prototype.** Nothing in this repository has been fitted, load-tested
> or clinically assessed. It is not a medical device. Do not use a model
> generated from it on a person without physical testing and assessment by qualified clinical
> and engineering professionals. The images are renders of the CAD model.

## Purpose

- Make a prosthetic hand that is sized from a person's measurements instead of by scaling a
  fixed mesh, so that hardware sizes, clearances and wall thicknesses stay printable at every
  hand size.
- Keep the whole design in one readable, standalone OpenSCAD file, with every dimension
  explicit and every assumption written down.
- Stay printable on a common FDM printer (220 × 220 × 250 mm assumed) with few purchased parts.
- Check what can be checked automatically (dimensional relationships, closed meshes, part
  overlap over the range of motion) and state plainly what has not been checked.

## Variants

The level of the residual limb decides how the device is suspended and what drives it.
`arm_style` selects the variant; see [`docs/pechand-variants.md`](docs/pechand-variants.md).

| `arm_style` | Assumed residual limb | Driven by | Status |
|---|---|---|---|
| `"wrist"` (default) | Wrist with active flexion, partial palm | Wrist flexion | Geometry complete, checks pass |
| `"elbow"` | Forearm and elbow with active flexion, no wrist | Elbow flexion | Geometry complete, checks pass |
| `"humeral"` | Residual upper arm, no elbow | A harness control cable pulls a tendon carriage on the forearm; the printed elbow is set by hand and pinned | Geometry complete, checks pass; harness described, not designed |
| `"shoulder"` | No residual arm | Servos in the forearm part, operated by a button; the elbow is set by hand and pinned, the shoulder cap sits on a free hinge; with the arm hanging the palm faces the body | Geometry complete, checks pass; the cap follows an assumed shoulder, not a real one; harness not designed |

| Wrist-powered | Elbow-powered |
|---|---|
| ![Wrist-powered, open](assets/renders/pechand-wrist-open.png) | ![Elbow-powered, open](assets/renders/pechand-elbow-open.png) |
| ![Wrist-powered, closed](assets/renders/pechand-wrist-closed.png) | ![Elbow-powered, closed](assets/renders/pechand-elbow-closed.png) |

![Elbow-powered variant closing](assets/renders/pechand-elbow.gif)

| Transhumeral | Shoulder |
|---|---|
| ![Transhumeral, closed](assets/renders/pechand-humeral-closed.png) | ![Shoulder, open](assets/renders/pechand-shoulder-open.png) |
| ![Transhumeral variant closing](assets/renders/pechand-humeral.gif) | ![Shoulder variant closing](assets/renders/pechand-shoulder.gif) |

The renders show the printed parts, the pins and the five tendons (red, drawn thicker than
they are). Elastics, straps and liner are not shown. Colours are for presentation only.

## How it works

- **Hand:** a palm shell and five two-segment digits on printed snap pins (or metal rods).
- **Tendons:** one cord per digit, tied in the fingertip, running through closed bores on the
  palmar side of the joints and across the back of the palm.
- **Tensioner:** five sliders with M3 adjusting screws under a flush sliding lid. It sits on
  the forearm gauntlet (wrist variant) or on the upper-arm cuff (elbow variant). The shoulder
  variant has no tensioner: two servos in its forearm part wind the tendons on drums
  (`docs/pechand-variants.md`, section 8), and the wrist variant can carry the same servos in a
  pod (`drive = "servo"`).
- **Actuation:** flexing the driving joint lengthens the tendon path and closes the digits.
  The model computes the travel needed and the travel available and refuses to build if the
  second is smaller.
- **Return:** an elastic cord along the back of each digit.

Known limits of this principle, as built: the hand closes whenever the driving joint flexes,
and in the elbow variant the digits are fully closed at about 24° of elbow flexion with no
compliant element to take up further movement. The full list is in section 10 of
[`docs/pechand-reference.md`](docs/pechand-reference.md).

## Repository layout

```text
index.html                Project page (GitHub Pages), styles and web-sized images in assets/site/
openscad/pechand.scad     The model: all parameters, parts and views in one file
docs/pechand-reference.md Design notes, parameter table, BOM, assembly, printing, test plan, limitations
docs/pechand-variants.md  Limb-level variants and their assumptions
docs/pechand-assembly.md  Visual step-by-step assembly of the four variants
docs/pechand-electronics.md Motorised control (wrist variant pod, also used in the shoulder variant's forearm): servo, XIAO ESP32, three inputs
docs/third-party.md       Attribution and licences of reference material
firmware/pechand_wrist/   Arduino sketch for the motorised wrist variant (checked on a PC only)
tests/                    Part export, mesh check and interference check
tools/render/             Export to Blender, stills and animation
tools/electronics/        Generators for the wiring diagrams and the KiCad schematics
tools/freecad/            Conversion of the exported parts to solids in a FreeCAD document
electronics/kicad/        KiCad schematics of the servo drive, one per input variant
assets/assembly/          Step-by-step assembly images
assets/electronics/       Wiring diagrams and assembly images
assets/previews/          OpenSCAD previews of details
assets/renders/           Blender renders and animations
exports/                  Generated STL files
TODO.md                   Design brief and progress checklist
CHANGELOG.md              Change history
```

## Requirements

- OpenSCAD 2026.04 snapshot or newer with the Manifold backend. `tools/bin/openscad` wraps a
  pinned AppImage that is not in git; otherwise set `OPENSCAD=/path/to/openscad`.
- Python 3 with `trimesh` for the checks.
- Optional, for renders: Blender (5.3 was used) and `ffmpeg`.

## Configuration

Open `openscad/pechand.scad` in OpenSCAD and use the Customizer, or pass values with `-D`.
All lengths are millimetres, angles degrees. The main groups:

| Customizer section | What it sets | Main variables |
|---|---|---|
| 1. View and export | What is shown or exported | `view`, `part`, `pose` (0 open … 1 closed), `quality`, `arm_style` |
| 2. Hand | Palm size and shape, left or right | `side`, `palm_len`, `palm_width`, `palm_thick`, `stump_len` |
| 3. Fingers | Per-finger lengths and sections (index, middle, ring, little) | `finger_prox_len`, `finger_dist_len`, `finger_width`, `finger_thick` |
| 4. Thumb | Thumb size, position and angles | `thumb_prox_len`, `thumb_dist_len`, `thumb_pos_x`, `thumb_abduction`, `thumb_opposition` |
| 5. Rest posture and joint travel | Joint limits and the flexion available for actuation | `mcp_rest_flex`, `*_flex_max`, `wrist_flex_max` |
| 6. Wrist and forearm | Limb measurements behind the hand | `wrist_width`, `wrist_thick`, `forearm_sections`, `pad_t`; elbow variant: `elbow_dist`, `elbow_width`, `elbow_flex_max`, `upper_sections`; artificial elbow and shoulder: `elbow_angle`, `shoulder_cap_len`, `shoulder_cap_ap`, `shoulder_cap_depth`, `shoulder_cap_reach`, `shoulder_slope`, `shoulder_wing_drop` |
| 7. Shell and structure | Wall thicknesses and shell shape, independent of hand size | `shell_t`, `palm_crown`, `lug_t_ref`, `arm_t` |
| 8. Hardware | Pins, tendon, elastic, screws | `pin_style` (`snap` or `rod`), `pin_d_ref`, `tendon_d`, `elastic_d` |
| 9. Manufacturing clearances | Fits, independent of hand size | `hole_comp`, `pin_run_clear`, `joint_gap`, `side_gap`, `slide_clear`, `cover_fit` |
| 10. Actuation module interface | Tensioner geometry | `act_pitch` and related |
| 11. Printer | Build volume and resolution | `build_volume`, `fn_preview`, `fn_export` |
| 12. Servo drive | Experimental motorised pod for the wrist variant; the same servos, board and cell in the shoulder variant's forearm | `drive`, `servo_count`, `servo_body`, `servo_tab`, `battery_size`, `servo_input` |

Limb sections are lists of `[distance, width, thickness, superellipse exponent]`. The default
values are assumptions, not anthropometric recommendations; replace them with measurements.
The complete table with ranges and units is section 3 of
[`docs/pechand-reference.md`](docs/pechand-reference.md). Out-of-range or inconsistent values
stop the build with an `assert()` message that names what to change.

## Producing the parts

Ready-made STL files for the default sizes (right hand), one zip per configuration, are
attached to the [releases](https://github.com/pedrocandeias/pechand/releases) and listed on the
[project page](https://pedrocandeias.github.io/pechand/#files); each zip has a `VERSION.txt`
with the model version it was exported from. For other sizes, export them yourself:

Every source file carries a version stamp (`pechand-version: X.Y.Z (date)`) near its top, the
version of its last change; `python3 tools/version.py list` shows them and
`python3 tools/version.py stamp` updates the changed files before a commit.

```bash
# look at the model
openscad openscad/pechand.scad

# export one part in print orientation
openscad --backend Manifold -o exports/palm.stl \
  -D 'view="part"' -D 'part="palm"' -D 'quality="export"' openscad/pechand.scad

# export every part, then run the mesh and interference checks
OPENSCAD=/path/to/openscad tests/export_parts.sh exports

# the same for another configuration
OPENSCAD=/path/to/openscad tests/export_parts.sh exports-left -D 'side="left"'
OPENSCAD=/path/to/openscad tests/export_parts.sh exports-elbow -D 'arm_style="elbow"'
OPENSCAD=/path/to/openscad tests/export_parts.sh exports-shoulder -D 'arm_style="shoulder"'
```

Views: `assembled`, `exploded`, `section`, `print_layout`, `part`, `interference`, `none`.

The wrist variant has 32 printed parts, the elbow and transhumeral variants 33, the shoulder
variant 35. Every part has one flat bed
face and is exported lying on it. Purchased items at the defaults: five M3 × 30 screws and
nuts, about 0.8 mm braided line, 2 mm elastic cord, 20 mm hook-and-loop strap and 3 mm foam
liner; metal rods only with `pin_style = "rod"`.

The reference document proposes PETG for rigid parts and TPU for the optional pads, 0.4 mm
nozzle and 0.2 mm layers. These are design assumptions, not validated settings.
Print the `coupon` part first to check the fits on your printer. Orientation, supports,
assembly order and tendon threading are in sections 6 to 8 of the reference document.

### FreeCAD and STEP

The exported parts can be turned into solids for FreeCAD and other CAD programs:

```bash
tests/export_parts.sh exports
# one FreeCAD document with every part as a solid (exports/freecad/pechand.FCStd)
PECHAND_IN=exports PECHAND_OUT=exports/freecad freecadcmd tools/freecad/stl_to_fcstd.py
# the same, plus one STEP file per part
PECHAND_STEP=1 PECHAND_IN=exports PECHAND_OUT=exports/freecad freecadcmd tools/freecad/stl_to_fcstd.py
```

These solids come from the meshes: they are faceted and carry no parameters, so sizes are
still changed in `openscad/pechand.scad`. The generated files are not kept in the repository;
those of the default hand (right, wrist variant) are attached to the
[latest release](https://github.com/pedrocandeias/pechand/releases/latest): the FreeCAD document, a zip with one STEP file per part,
and `pechand.scad` itself.
A parametric FreeCAD version of the model, with its measurements as variables in a spreadsheet,
is in progress (`tools/freecad/build_parametric.py`): 31 of the 32 parts so far (the palm only at its default
values and some variations; the gauntlet is still to do), each compared
with the OpenSCAD export. Details: [FreeCAD](docs/pechand-reference.md#freecad) in the reference.

## What the checks do and do not show

`tests/export_parts.sh` verifies that every part exports, is watertight, is a single body,
fits the build volume, and that neighbouring parts do not overlap at five poses from open to
closed. That is all it verifies. It says nothing about strength, fit, comfort, grip function
or durability. Slicing, browser (WASM) builds and physical tests are not part of these checks.

## Renders and animations

```bash
# 1. export the parts in their moving frames, with the joint matrices of a pose sweep
OPENSCAD=/path/to/openscad tools/render/export_scene.sh /tmp/scene-wrist
OPENSCAD=/path/to/openscad tools/render/export_scene.sh /tmp/scene-elbow -D 'arm_style="elbow"'

# 2. render two stills and the animation frames with Blender (Cycles, CPU)
blender -b -P tools/render/render.py -- /tmp/scene-wrist /tmp/render pechand-wrist all

# 3. make the GIF
ffmpeg -framerate 24 -i /tmp/render/pechand-wrist-frames/%03d.png \
  -vf "scale=640:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" \
  assets/renders/pechand-wrist.gif
```

The export works for the right hand only. The animation moves the rigid parts with the same
joint matrices the model uses; it is a kinematic illustration, not a simulation.

## Electronics (early work)

A first motorised control for the wrist variant is described in
[`docs/pechand-electronics.md`](docs/pechand-electronics.md): a Seeed XIAO ESP32 driving two
servos (thumb+index and middle+ring+little; one, three or five are firmware options), a table of programmed
grips (power, pinch, point, hook and others), and three alternative inputs (button,
wrist-angle sensor, muscle sensor), all set at build time in
`firmware/pechand_wrist/config.h`. The document has the wiring diagrams and the assembly
steps; the same connections are available as KiCad schematics, one per input variant, in
[`electronics/kicad/`](electronics/kicad/) (generated by `tools/electronics/kicad.py`). `drive = "servo"` in the model replaces the tensioner by a covered, rounded pod for one or two
servos, an 18650 cell and one electronics board, with a stepped drum per servo. The board
carries the XIAO and a TP4056-type charger module, and every lead (servos, cell, button,
switch, sensor) plugs into it. It is single-sided, so that it can be milled on FR-1/FR-2 in a
makerspace or ordered from a PCB maker; the model fixes its outline (74 × 19 mm) and place,
and its layout is not done yet. The cell charges through the charger module's USB socket.
The button sits in a guard ring, and the firmware ignores short knocks and has a double-tap
lock against accidental presses. `servo_input` selects the button, wrist-sensor
or muscle-sensor build of the pod. No build for the board or run on
hardware is recorded for the firmware, the pod is a first geometry for assumed
component sizes, and the differential between fingers is not designed.

| Open, before the cover | Closed |
|---|---|
| ![Servo pod, open](assets/electronics/assembly-step5a.png) | ![Servo pod, closed](assets/electronics/assembly-closed-a.png) |

## Contributing

- Write documentation in English.
- Keep changes small; say which parameters or parts changed and which checks were run.
- Add an `assert()` for every new parameter range or dimensional relationship.
- Include a preview or render for visual changes.
- Do not add medical, ergonomic or strength claims without qualified review.

## Author

PEC HAND is designed and maintained by Pedro Candeias.

## Attribution and licence

`openscad/pechand.scad` was written from scratch. It follows the general principle of
e-NABLE body-powered devices (Phoenix Hand, UnLimbited Arm) and copies no geometry from them.
Reference material kept in the repository and the ideas taken from it are recorded, with
their licences, in [`docs/third-party.md`](docs/third-party.md).

No overall project licence has been selected yet. Until one is added, reuse and
redistribution of original PEC HAND work are not granted by default. Third-party files keep
their original licences.
