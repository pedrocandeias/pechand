# Third-Party Sources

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
