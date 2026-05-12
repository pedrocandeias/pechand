# PEC HAND

PEC HAND is an open-source project for a parametric upper-limb prosthesis designed in OpenSCAD for 3D printing.

The goal is to make the prosthesis adaptable to different measurements, printable with accessible fabrication tools, and easy to inspect, modify, and document.

## Project Status

This repository is at the initial documentation stage. CAD source files, print profiles, assembly instructions, and validation notes will be added as the design evolves.

Do not use any generated model from this repository as a medical device without review by qualified clinical and engineering professionals.

## Goals

- Build the prosthesis as a parametric OpenSCAD model.
- Keep dimensions and fit-related values explicit and documented.
- Support common FDM 3D printing workflows.
- Provide clear assembly, adjustment, and maintenance documentation.
- Track design decisions so changes remain reviewable.

## Planned Repository Structure

```text
openscad/        OpenSCAD source files and reusable modules
exports/         Generated STL/3MF files, when intentionally committed
docs/            Design notes, assembly guides, and measurement references
assets/          Images, diagrams, and reference media
tests/           Geometry checks or validation scripts, if added
```

Generated files should be reproducible from source whenever possible. Prefer committing OpenSCAD source over binary exports.

Third-party CAD sources and license notes are tracked in `docs/third-party.md`.

## Attribution

PEC HAND keeps `openscad/dangercreations_finger_v3_5_5.scad` as reference material only. Project assemblies must use PEC HAND's own OpenSCAD files, not import or call this reference source directly.

The reference file is based on Knick's finger v3.5.5 by Nicholas Brookins and Danger Creations, LLC.

Original source references:

- http://dangercreations.com/prosthetics
- http://www.thingiverse.com/thing:1340624

That source is released under Creative Commons Attribution-NonCommercial-ShareAlike 4.0. Any PEC HAND geometry derived from its ideas or structure must preserve attribution and license compatibility.

## Getting Started

PEC HAND uses a pinned OpenSCAD snapshot for reproducible renders. Use the repository wrapper:

```bash
tools/bin/openscad --version
```

The expected workflow is:

```bash
tools/bin/openscad openscad/main.scad
tools/bin/openscad -o exports/pec-hand.stl openscad/main.scad
```

Project-specific parameters should be edited in clearly named configuration files rather than directly inside reusable modules.

## Design and Safety Notes

Upper-limb prostheses affect comfort, skin pressure, load transfer, and user safety. Treat all dimensions and mechanisms as design inputs that require review, testing, and fitting.

Document assumptions for:

- user measurements and tolerances;
- material choice and print orientation;
- fasteners, cords, elastic elements, and wear parts;
- known limitations and failure modes.

## Contributing

All repository documentation should be written in English.

For code and CAD contributions:

- keep changes small and reviewable;
- explain which parameters or parts changed;
- include screenshots or rendered images for visual changes;
- include generated exports only when they are needed for review or release;
- avoid undocumented medical, ergonomic, or strength claims.

Use clear commit messages such as:

```text
Add parametric palm width control
Document measurement workflow
```

## License

No overall project license has been selected yet. Until a license is added, reuse and redistribution of original PEC HAND work are not granted by default.

Third-party files keep their original licenses. See `docs/third-party.md`.
