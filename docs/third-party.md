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

PEC HAND connector pins may use this source as visual/mechanical reference, but should remain parametric project-owned OpenSCAD geometry.

## Anthropometric Cyborg Beast

`openscad/anthropometric_cyborgbeast.scad` is a reparametrized Cyborg Beast reference file based on Cyborg Beast 07 by Jorge Zuniga / e-NABLE, as noted in the file header.

This file is kept as reference material for adaptation. PEC HAND assemblies should not import or call its modules directly.

License: not stated in the local file header. Verify upstream licensing before copying any source geometry verbatim.

PEC HAND finger geometry in `openscad/parts/finger.scad` copies its mid-phalanx, fingertip dome, and hinge cutout modules, with local edits to remove fingertip grip texture. Local wrappers scale and place those modules into the project part API.
