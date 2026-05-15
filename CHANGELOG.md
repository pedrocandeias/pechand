# Changelog

## 0.1.0 - 2026-05-15T00:00:00+01:00

- Rewrite `parts/finger.scad` from scratch: replace all Flexy-Beast geometry with
  clean parametric modules inspired by Phoenix Hand joint style.
- Two-phalanx design: `phalanx_proximal` (body + tongue at distal end) and
  `phalanx_distal` (C-shaped socket carved into body, walls connected to body).
- Coordinate convention (+X distal, +Y dorsal, +Z pin axis) matches `modules/hinges.scad`.
- Pin holes in Z direction: MCP (mcp_hole_d, at X = MCP_FD/2) and PIP (joint_hole_d,
  at X = length − PIP_FD/2 through tongue).
- Tendon channel on palmar face (Y ≈ 0) and elastic return channel on dorsal face in
  both phalanges.
- `finger_make()` normalises pp_ratio + dp_ratio to two phalanges; mp_ratio unused.
- Add Phoenix Hand attribution to `docs/third-party.md`.

## 0.1.0 - 2026-05-14T16:35:24+01:00

- Replace Flexy-Beast `minkowski(fingerbasesolid)` distal phalanx with a `hull()` that tapers from a `rounded_box` full cross-section to a small ellipsoid at the tip.
- Add `TIP_WIDTH_RATIO = 0.28` and `TIP_HEIGHT_RATIO = 0.35` named constants at the top of `fingertip()` module for easy ratio tuning.
- Add `use <../modules/rounded-box.scad>` to `parts/finger.scad`.
- Remove now-unused `fingertip_edge_r` and `fingertip_cap_scale` parameters from `parameters.scad`.
- Tendon channel subtraction verified: channel still intersects the hull body through `fingertip_curved_solid`.

## 0.1.0 - 2026-05-14T16:11:18+01:00

- Remove large cylinder intersection from `fingertip` module that clipped the minkowski-rounded distal face into a flat rim.
- Expose the natural `fingerbasesolid` distal dome; all fingertip edges are now smoothly rounded by the minkowski ellipsoid.
- Parametric `fingertip_edge_r` and `fingertip_cap_scale` in `parameters.scad` continue to control rounding intensity.

## 0.1.0 - 2026-05-14T00:00:00+01:00

- Replace finger phalanx cross-section with a direct copy of Flexy-Beast `fingerbasesolid` geometry.
- Scale copied module to actual phalanx dimensions via `phalanx_body(len, w, h)` wrapper.
- Retain tendon channels, elastic channels, and pin bores from previous implementation.
- Add temporary `comparison.scad` for side-by-side visual evaluation against Flexy-Beast reference.
- Update `docs/third-party.md` with Flexy-Beast attribution and correct Cyborg Beast entry.

## 0.1.0 - 2026-05-12T17:14:31+01:00

- Add a middle-phalanx-specific pin-hole relief scale parameter.
- Increase pin-hole edge relief on the middle phalanx while keeping other segments lighter.
- Regenerate previews for middle-phalanx pin-hole inspection.

## 0.1.0 - 2026-05-12T17:12:43+01:00

- Replace connector lower-corner reliefs with pin-hole edge reliefs.
- Add short conical reliefs at both side openings of each finger phalanx pin hole.
- Regenerate the hand preview after pin-hole edge smoothing.

## 0.1.0 - 2026-05-12T16:30:02+01:00

- Add a small connector-zone relief radius parameter for finger phalanges.
- Add rounded lower-corner reliefs near finger connector zones to reduce sharp 90-degree edges.
- Regenerate the hand preview after connector-zone smoothing.

## 0.1.0 - 2026-05-12T16:26:17+01:00

- Match the middle phalanx lower-body thickness to the proximal phalanx.
- Remove the unused middle phalanx height ratio parameter.
- Regenerate the hand preview with the fuller middle phalanx.

## 0.1.0 - 2026-05-12T15:58:06+01:00

- Add a middle phalanx height ratio parameter.
- Reduce middle phalanx height while preserving its length and width.
- Regenerate the hand preview with the lower middle phalanx.

## 0.1.0 - 2026-05-12T15:55:40+01:00

- Remove raised fingertip texture from the copied Cyborg Beast fingertip geometry.
- Regenerate the hand preview with smooth fingertip ends.

## 0.1.0 - 2026-05-12T15:28:42+01:00

- Replace edited finger geometry with copied Anthropometric Cyborg Beast finger modules.
- Restore original fingertip grip texture and internal copied geometry.
- Keep PEC wrappers limited to scale, placement, connector visibility, and Customizer-compatible module names.

## 0.1.0 - 2026-05-12T15:22:03+01:00

- Remove raised grip texture from the bottom of the Cyborg Beast-derived fingertips.
- Regenerate the finger preview with smooth fingertip bottoms.

## 0.1.0 - 2026-05-12T14:50:25+01:00

- Replace PEC finger body geometry with copied and adapted Anthropometric Cyborg Beast phalanx and fingertip forms.
- Preserve existing finger, thumb, connector pin, and Customizer module interfaces.
- Regenerate the finger preview with the Cyborg Beast-derived finger shape.

## 0.1.0 - 2026-05-12T14:38:52+01:00

- Refine finger phalanx proportions using anthropometric Cyborg Beast reference measurements.
- Add narrowed joint shoulders, side scallops, fingertip dome shaping, and pulp grip texture.
- Document Anthropometric Cyborg Beast as reference-only third-party material.

## 0.1.0 - 2026-05-12T13:18:27+01:00

- Align finger connector pins to actual transformed phalanx hinge centers.
- Align thumb connector pin to the transformed base phalanx hinge center.
- Fix connector space mismatch between proximal, middle, and distal phalanges.

## 0.1.0 - 2026-05-12T13:12:01+01:00

- Replace square connector pull tab with a rounded paddle tab.
- Add shallow side grip relief to the connector pull tab.

## 0.1.0 - 2026-05-12T13:00:49+01:00

- Refine Phoenix-style connector pin endings.
- Add rounded pull tabs, rounded stop ends, and tapered insertion tips.
- Add connector ending parameters for tab rounding, stop size, and tip taper.

## 0.1.0 - 2026-05-12T12:49:39+01:00

- Replace subtractive connector grooves with raised retention ribs.
- Connect Phoenix-style pull tabs to pin shafts using hull geometry.
- Fix connector pins rendering as disconnected parts.

## 0.1.0 - 2026-05-12T12:10:13+01:00

- Add Customizer toggles for proximal, middle, and distal finger phalanges.
- Add Customizer toggles for thumb base and distal phalanges.
- Thread part visibility flags through `finger()` and `thumb()` modules.

## 0.1.0 - 2026-05-12T12:07:15+01:00

- Move preview visibility toggles into `main.scad` so OpenSCAD Customizer shows checkboxes.
- Keep dimensional parameters in `parameters.scad`.

## 0.1.0 - 2026-05-12T12:05:02+01:00

- Add Phoenix-style parametric connector pin option based on UnLimbited Phoenix reference.
- Add connector style and tab/groove parameters to the Customizer.
- Document Team UnLimbited Phoenix Hand third-party attribution.

## 0.1.0 - 2026-05-12T12:00:36+01:00

- Add OpenSCAD Customizer toggles for socket, wrist connector, palm, fingers, thumb, and connector pins.
- Wire connector visibility through `finger()` and `thumb()` from `main.scad`.
- Group central parameters into Customizer sections.

## 0.1.0 - 2026-05-12T11:49:33+01:00

- Add PEC-owned finger connector pin and cap modules.
- Add visible hinge connector pins between finger segments.
- Add matching thumb connector pin.
- Add printable `finger-connector-pin.scad` part entry file.
- Add connector dimensions to central parameters.

## 0.1.0 - 2026-05-12T11:47:06+01:00

- Make finger tendon and elastic channel offsets proportional to segment thickness.
- Fix inconsistent channel placement across varied finger sizes and the thumb.

## 0.1.0 - 2026-05-12T11:31:14+01:00

- Add more human-like finger shaping with oval phalanges and natural taper.
- Add dorsal joint pads, palm creases, fingertip pulp, and fingernail detail.
- Add slight resting curvature across the finger segments.
- Add parameter overrides to `finger()` and vary finger lengths in the main hand assembly.
- Rebuild thumb from PEC-owned human-shaped finger segment modules for visual consistency.
- Add rendered preview image for the human-shaped fingers and thumb.
- Add parameters for nail, pulp, crease, joint pad, and curvature tuning.

## 0.1.0 - 2026-05-12T10:42:15+01:00

- Refine PEC finger hinges into alternating fork and center leaf geometry.
- Add hinge fork, leaf, and gap parameters.
- Add dorsal and palm-side flats to finger phalanges.
- Add progressive phalange tapering for a more finger-like form.

## 0.1.0 - 2026-05-12T10:11:31+01:00

- Start porting reference finger concepts into PEC-owned geometry.
- Replace rectangular finger segments with rounded cylindrical phalanges.
- Add PEC finger hinge barrels, washer lips, pin holes, tendon tunnels, elastic tunnels, and a hinged tip base.
- Add finger hinge and tunnel parameters to the central parameter file.

## 0.1.0 - 2026-05-12T10:05:11+01:00

- Remove direct adapter modules for the Danger Creations reference file.
- Clarify that PEC HAND assemblies must use project-owned OpenSCAD modules.
- Mark the third-party finger file as reference material only.

## 0.1.0 - 2026-05-12T10:03:55+01:00

- Add visible README attribution for Knick's finger v3.5.5.
- Clarify third-party license handling in the README license section.

## 0.1.0 - 2026-05-12T09:58:39+01:00

- Add PEC adapter modules for the Danger Creations finger source.
- Document third-party attribution and license constraints.
- Verify upstream Danger Creations finger renders with OpenSCAD `2026.04.26`.

## 0.1.0 - 2026-05-12T09:49:31+01:00

- Refine fingers into proximal, middle, and tip segments.
- Refine thumb into base and tip segments.
- Add hinge knuckle and tendon channel helpers.
- Add segment ratio and tendon channel parameters.

## 0.1.0 - 2026-05-12T09:29:32+01:00

- Switch pinned OpenSCAD runtime to snapshot `2026.04.26`.
- Update README and AGENTS commands to use `tools/bin/openscad`.
- Verify extracted OpenSCAD snapshot reports version `2026.04.26`.

## 0.1.0 - 2026-05-12T09:15:00+01:00

- Install repo-local OpenSCAD 2021.01 AppImage runtime.
- Add OpenSCAD wrapper script under `tools/bin/openscad`.
- Ignore downloaded OpenSCAD runtime artifacts.

## 0.1.0 - 2026-05-12T09:13:15+01:00

- Add initial GitHub README for PEC HAND.
- Add repository-specific contributor and agent guidelines.
- Scaffold parametric OpenSCAD project structure.
- Add starter preview assembly and reusable geometry modules.
- Add project version marker to `openscad/main.scad`.
