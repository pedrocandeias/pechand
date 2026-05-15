# 0.1.22 - 2026-05-15T15:42:05+01:00

- Revert the tensioner block readability refactor after it changed the generated geometry
- Restore the previous tensioner block baseline and confirm the reverted OpenSCAD model still compiles as a clean manifold

# 0.1.21 - 2026-05-15T15:38:40+01:00

- Refactor the test tensioner block rebuild into grouped, readable feature parameters and clearer helper modules
- Keep the first-pass tensioner block geometry compiling as a clean manifold while making the file easier to tune against the STEP reference

# 0.1.20 - 2026-05-15T15:32:52+01:00

- Start a project-owned first-pass parametric rebuild of the isolated tensioner block under `test/`
- Add a manifold OpenSCAD baseline with an obround shell, three stepped openings, and perimeter relief cuts, and tune its overall envelope to match the isolated reference closely

# 0.1.19 - 2026-05-15T15:28:14+01:00

- Remove the duplicate isolated-part folders so `test/isolated-parts` now contains one folder per unique CAD shape
- Rebuild the isolated-part manifests after cleanup and confirm the remaining set contains 22 unique parts with 0 duplicate instances

# 0.1.18 - 2026-05-15T15:24:40+01:00

- Replace STL-based isolated-part deduplication with a FreeCAD STEP/BREP signature so repeated parts are grouped by exact CAD shape rather than tessellation
- Regenerate isolated-part reports and confirm the Phoenix assembly reduces to 22 unique shapes, including one five-instance tensioner-pin family

# 0.1.17 - 2026-05-15T15:24:40+01:00

- Add a geometry-based deduplication script for isolated STEP part exports that ignores assembly placement
- Generate `test/isolated-parts/unique-manifest.csv` and `test/isolated-parts/duplicate-groups.csv`, reducing the assembly to 30 unique shapes and identifying `COMPOUND*` as redundant aliases of `tensioner-pins001` and `tensioner-pins002`

# 0.1.16 - 2026-05-15T15:21:03+01:00

- Add a FreeCAD-based test extractor that splits the Phoenix Hand STEP assembly into 32 separate leaf-part STEP and STL exports under `test/isolated-parts`
- Generate one face-preserving OpenSCAD file per isolated part with `openscad-step-reader --stl-faces` and record the split in `test/isolated-parts/manifest.csv`

# 0.1.15 - 2026-05-15T15:17:19+01:00

- Render a preview PNG from the face-preserving STEP conversion and save it under `assets/` for inspection
- Confirm that the conversion preserves visible part separation and per-face coloring in OpenSCAD preview mode

# 0.1.14 - 2026-05-15T15:13:06+01:00

- Build `test/openscad-step-reader` against the installed OCCT 7.8 libraries by updating its local Makefile link flags
- Convert `test/e-NABLE Phoenix Hand v3.step` into a face-preserving OpenSCAD export at `test/e-NABLE Phoenix Hand v3-faces.scad` using `--stl-faces`

# 0.1.13 - 2026-05-15T15:08:00+01:00

- Add a FreeCAD CLI face-grouped SCAD fallback to approximate openscad-step-reader `--stl-faces` output
- Keep STEP-face grouping visible in OpenSCAD preview while OCCT-based openscad-step-reader remains unbuilt

# 0.1.12 - 2026-05-15T15:04:00+01:00

- Add a FreeCAD CLI fallback script to convert STEP files into OpenSCAD polyhedron code and STL output under `test/`
- Prepare conversion of `e-NABLE Phoenix Hand v3.step` without waiting on openscad-step-reader build dependencies

# 0.1.11 - 2026-05-15T14:58:00+01:00

- Remove abandoned experimental test files to switch away from the manual rebuild path
- Clone `openscad-step-reader` into `test/openscad-step-reader` and confirm its STEP-to-SCAD workflow from the upstream README

# 0.1.10 - 2026-05-15T14:25:00+01:00

- Document the shift to a feature-aware anthropometric palm rebuild with preserved hardware-fit geometry
- Start a separate test prototype that splits anatomical envelope controls from hardware-fit controls

# 0.1.9 - 2026-05-15T14:18:00+01:00

- Replace raw scale controls in the reference polyhedron wrapper with anthropometric palm settings derived from `parameters.scad`
- Add handedness, direct palm-dimension overrides, and placement controls for human-editable use

# 0.1.8 - 2026-05-15T14:10:00+01:00

- Generate a pure OpenSCAD polyhedron transcription of the reference palm STL under `test/`
- Export an STL from the OpenSCAD polyhedron and verify matching mesh metrics against the reference STL

# 0.1.7 - 2026-05-15T14:02:00+01:00

- Refine the test palm prototype against the measured reference envelope and make handedness explicit in the test entry point
- Reduce footprint error and eliminate several detached sliver components while keeping the prototype fully parametric

# 0.1.6 - 2026-05-15T13:39:00+01:00

- Add an exact-match OpenSCAD wrapper that imports the reference palm STL verbatim
- Add an orthographic comparison scene for aligned visual checks between the reference and prototype STLs

# 0.1.5 - 2026-05-15T13:31:00+01:00

- Add a side-by-side STL comparison scene for the reference palm and the test palm prototype
- Prepare reusable comparison rendering under `test/`

# 0.1.4 - 2026-05-15T13:24:00+01:00

- Add a detailed description and comparison note for the generated test palm STL
- Record dimensional and geometric differences between the OpenSCAD prototype export and the original reference STL

# 0.1.3 - 2026-05-15T13:15:00+01:00

- Revert `parts/palm.scad` to its placeholder implementation
- Move the experimental parametric palm model into `test/` with a dedicated test entry point

# 0.1.2 - 2026-05-15T13:10:00+01:00

- Replace the palm placeholder with a parametric OpenSCAD palm shell based on the documented STL features
- Add a domed palm body, hollow inner cavity, four finger lugs, thumb-side mount, rear fork tabs, and passage holes

# 0.1.1 - 2026-05-15T13:02:00+01:00

- Expand `palm_left_v2_nobox.stl` documentation with a more detailed feature-level geometry description
- Add finer observations for shell shape, local interfaces, and likely sensitive print regions

# 0.1.0 - 2026-05-15T12:56:00+01:00

- Add STL analysis document for `palm_left_v2_nobox.stl`
- Create `docs/` folder for repository documentation
