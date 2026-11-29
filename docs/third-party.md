<!-- pechand-version: 0.31.1 (2026-11-28) -->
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
