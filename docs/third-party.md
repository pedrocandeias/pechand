<!-- pechand-version: 0.66.0 (2026-12-11) -->
# Third-Party Sources

The legacy sources and third-party reference files named below were moved to `openscad/old/`,
which is git-ignored: they are kept locally as reference only and are no longer distributed with
this repository. Paths below without `old/` are the locations they had while they were tracked.

## Knick's Finger v3.5.5

`openscad/dangercreations_finger_v3_5_5.scad` is based on Knick's finger v3.5.5 by Nicholas Brookins and Danger Creations, LLC.

This file is kept as reference material for adaptation. PEC HAND assemblies should use project-owned modules under `openscad/parts/` and `openscad/modules/`; do not import or call the reference file directly from `openscad/main.scad`.

Source references listed in the file:

- http://dangercreations.com/prosthetics
- http://www.thingiverse.com/thing:1340624

License: Creative Commons Attribution-NonCommercial-ShareAlike 4.0.

Any PEC HAND finger geometry derived from this source's ideas or structure must preserve attribution and license compatibility.

## Team UnLimbited Phoenix Hand V1.0

`openscad/UnLimbitedPhoenix.scad` is based on Team UnLimbited Phoenix Hand V1.0 by Stephen Robert Davies, Drew Murray, and Team UnLimbited. The file also credits the original Phoenix Hand by Jason Bryant.

This file is kept as reference material for adaptation. PEC HAND assemblies should not import or call its generated mesh modules directly.

Source references listed in the file:

- www.teamunlimbited.org
- www.facebook.com/teamunlimbited

License: Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International.

PEC HAND finger geometry in `parts/finger.scad` is derived from the Phoenix Hand's
joint approach: a tongue on the proximal phalanx mates with a C-shaped socket carved
into the distal phalanx body. The overall body proportions (thickness ≈ 0.80 × width)
are also taken from visual study of Phoenix at 100% scale. All OpenSCAD code is
original PEC-owned parametric geometry; no mesh data was copied.

## Anthropometric Cyborg Beast

`openscad/anthropometric_cyborgbeast.scad` is a reparametrized Cyborg Beast reference file based on Cyborg Beast 07 by Jorge Zuniga / e-NABLE, as noted in the file header.

This file is kept as reference material for adaptation. PEC HAND assemblies should not import or call its modules directly.

License: not stated in the local file header. Verify upstream licensing before copying any source geometry verbatim.

This file was previously used as a reference for finger phalanx and fingertip geometry in `openscad/parts/finger.scad`. That geometry has since been replaced by a direct copy of the Flexy-Beast `fingerbasesolid` cross-section (see below).

## Flexy-Beast

`openscad/Flexy-Beast-master/` is the Flexy-Beast prosthetic hand by Dale Price (daprice). The Flexy-Beast is itself a mashup of the Parametric Cyborg Beast by MakerBlock and the Flexy Hand by Steve Wood / Gyrobot.

The `fingerbasesolid()` module from `src/parts/util/finger_base.scad` has been copied verbatim into `openscad/parts/finger.scad` as `_fb_solid()`, with global variable references replaced by local parameters. No other Flexy-Beast modules are imported or called.

Source: `openscad/Flexy-Beast-master/README.md` — thingiverse.com/thing:380665 (Flexy Hand upstream).

License: not stated in the local files. Verify upstream licensing before distributing derived geometry. The Flexy Hand upstream (Steve Wood / Gyrobot) is listed on Thingiverse under CC BY-NC-SA.

## PEC HAND reference prototype (`openscad/pechand.scad`)

`openscad/pechand.scad` was written from scratch. It uses the general mechanical principle
of e-NABLE wrist-powered devices such as the Phoenix Hand (palm shell, forearm gauntlet,
dorsal tensioner block, flexor tendons, elastic return), but no geometry, dimensions or code
were copied or adapted from the reference files in this repository.

The printed snap pins (`pin_make()`, `pin_style = "snap"`) follow the idea of the Phoenix
Hand snap pins (CC BY-NC-SA 4.0, Team UnLimbited): a flat-printed pin with a head at one end
and a split, barbed tip at the other. The reference meshes in
`openscad/old/test/isolated-parts/snap-pins*` were measured for overall proportions only
(about 4 mm shaft, 3.2 mm across the flats, slot about half the length). The geometry is
generated from PEC HAND parameters; no mesh or code was copied.

The covered tendon duct on the `forearm` part of the elbow-powered variant follows the idea of
the enclosed tendon guide that runs along the forearm of the UnLimbited Arm v2.1 (CC BY-NC-SA
4.0, Stephen Robert Davies and Drew Murray / Team UnLimbited). The upstream OpenSCAD source
was read to understand the arrangement (single guide along the forearm, tensioner on the
upper-arm cuff). The PEC HAND duct is generated from PEC HAND parameters, with five separate
bores on the shell crown; no geometry, dimensions or code were copied.

## Kwawu Arm 2.0 / 3.0 (Jacquin Buchanan) — ideas only, no geometry (`openscad/pechandv2.scad`, `openscad/pechandv21.scad`)

PEC HAND 2.0 and 2.1, in development in `openscad/pechandv2.scad` and `openscad/pechandv21.scad`
(2.0 carries the skin of the 2.0 work up to 0.59.0 over the mechanics of `pechand.scad` 0.65.2;
2.1 is the 2.0 model of 0.66.0), take design direction from the Kwawu arm. Sources read: "Using OpenSCAD to Render Kwawu 2.0 Prosthetic Hand" (J. Buchanan, 2018,
CC BY 4.0); "Kwawu Arm 3.0 Wrap Version Instruction Guide" (J. Buchanan, 2022, CC BY 4.0,
https://3d.nih.gov/entries/3DPX-021888, https://www.thingiverse.com/thing:5334320); "Kwawu 3.0 –
Socket.scad" (J. Buchanan; its header states Creative Commons Attribution-ShareAlike, NIH 3D lists
the Socket Version as CC BY 4.0, https://3d.nih.gov/entries/3DPX-022012); the Kwawu 2.0 pages at
https://www.onemonkclapping.com (Thingiverse thing:2841281, 2841296, 2774477; NIH 3D 3DPX-020283,
CC BY 4.0).

Ideas adopted, implemented as PEC-owned geometry written from scratch: a rest posture whose
flexion increases towards the little finger; a palm narrowing towards the wrist with its distal
edge following an arched, swept knuckle line; no visible service openings or open elastic
grooves on the back of the hand; hinge pins that do not stand proud; a fuller palmar side of the fingers with a flatter back, a curled fingertip, and a fingertip pad that reads as a pulp. Covered flexure joints are
studied for a bench coupon, not adopted. No Kwawu mesh, code or dimensions were copied (the Kwawu
hand parts are imported STLs and were not used). PEC HAND is parametric and wrist-powered, unlike
the elbow-powered Kwawu, and is not endorsed by or affiliated with the Kwawu project.

## Cyborg Beast v7.2 and UnLimbited Phoenix v3 — comparison only (thumb and grasp study)

The 2.0 thumb and grasp study (`docs/pechand-v2-thumb-grasp.md`) compares the PEC HAND with two
e-NABLE hands. The models were assembled locally for the comparison images (00 and 06 in
`assets/studies/thumb-grasp/`):

- **Parametric Cyborg Beast v7.2** by MakerBlock (www.thingiverse.com/thing:261462). The local
  document states Creative Commons Attribution-NonCommercial 4.0 International.
- **UnLimbited Phoenix Hand v3**, the assembled hand from the HandFab project, which uses the Team
  UnLimbited Phoenix parts (Creative Commons Attribution-NonCommercial-ShareAlike 4.0, see above).

Ideas taken, implemented as PEC-owned geometry written from scratch:

- the thumb base close to the wrist, with the open thumb hanging below the palm and forming a "C"
  with the fingers;
- a thumb that closes across the palm about an oblique axis;
- for the 0.5x thumb of `openscad/pechand.scad` in 0.60.0, the Phoenix thumb principle: one fixed
  base pin whose axis lies in the palm plane, low on the radial side near the wrist, on a lug
  outside the limb room, with two phalanges. Position and angles came from PEC HAND's own grasp
  search, not from the Phoenix parts. Since 0.61.0 the 0.5x thumb is a two-motion design of this
  project (a swivel normal to the palm, then a fold at the end of the swivel link), specified by
  the project's author; it takes no idea from the Phoenix beyond the photographs used to check
  that the grasp test is realistic (a bottle and a ball held by e-NABLE hands).

No Cyborg Beast or Phoenix geometry, code or dimensions were copied into the PEC HAND models.

## Render assets

The person illustrations use the MakeHuman body and rig through the MPFB Blender extension.
The studio render script can also load the MakeHuman CC0 system asset pack for clothing and skin
and Poly Haven textures and HDRIs for materials and lighting. These optional assets are loaded
from the local render cache. The printable parts come from the PEC HAND OpenSCAD model.

- [MakeHuman and MPFB](https://www.makehumancommunity.org/)
- [Poly Haven](https://polyhaven.com/)

Assets used by `tools/render/marketing.py`, kept in `~/.cache/pechand-render-assets/` (not in the
repository):

| Asset | Used for | Source | Licence |
|---|---|---|---|
| MakeHuman system assets (`makehuman_system_assets_cc0.zip`): `clothes/male_casualsuit06` (mesh, normal map, jeans texture) and `skins/young_caucasian_male` (diffuse texture) | T-shirt and jeans, skin colour | https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip | CC0 |
| Studio Small 09 HDRI (4k), Sergej Majboroda | studio lighting and reflections | https://polyhaven.com/a/studio_small_09 | CC0 |
| Lebombo HDRI (4k), Greg Zaal | interior lighting and background | https://polyhaven.com/a/lebombo | CC0 |
| Cotton Jersey texture (2k: diffuse, normal, roughness) | T-shirt fabric | https://polyhaven.com/a/cotton_jersey | CC0 |
| Denim Fabric texture (2k) | jeans weave | https://polyhaven.com/a/denim_fabric | CC0 |
| Wood Table 001 texture (2k) | counter top | https://polyhaven.com/a/wood_table_001 | CC0 |

The MakeHuman T-shirt texture (it carries the MakeHuman logo) is not used; the shirt colour and
weave come from the Cotton Jersey scan.

## Electronics: boards and firmware

The electronics boards (`electronics/kicad/pechand-board/`, `electronics/kicad/pechand-board-xiao/`)
and the firmware (`firmware/pechand_wrist/`) were written for PEC HAND. Sources used:

- **megaTinyCore** (Spence Konde, github.com/SpenceKonde/megaTinyCore): the ATtiny3224 pin,
  reset and bootloader (Optiboot) facts in `config.h` and on the ATtiny board come from its
  documentation and variant files. No code was copied; the sketch is built with the core.
- **WCH CH340 datasheet:** the CH340N pinout and its connection on the ATtiny board. No
  material was copied.
- **Seeed Studio OPL_Kicad_Library** (CC BY-SA 4.0): the pad positions of the XIAO footprint on
  the XIAO board (`XIAO_ESP32_SMD`) were taken from its XIAO-ESP32-C3-SMD and XIAO-ESP32-S3-SMD
  footprints; only the edge pads and BAT+ are kept. The derived footprint keeps that licence and
  attribution.
- **KiCad libraries:** the other footprints of both boards are KiCad library footprints, some
  reduced (for example a two-pin version of a Harwin M20 header), or the project's own drawings
  (USB-C breakout, charger module, SOT-23-6 with narrowed lands, SMD right-angle header).
