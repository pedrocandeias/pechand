<!-- pechand-version: 0.51.0 (2026-11-30) -->
# Changelog

Format: one section per version; under it the date, the area changed, and one bullet per
change starting with `new:`, `update:`, `fix:` or `note:`. Commit messages use the same text.

## [0.66.3] - 2026-12-12

### 2026-12-12
#### PEC HAND 2.0 – Rounded thumb link
- new: `thumb_link_round` (3 mm, range 0.5..4, assert that the fork's cheeks keep a flat round the swivel tongue) rounds the rims of the thumb swivel link and of its support on the palm
- update: the swivel link body is a slab round at both ends with rounded rims (`thumb_link_body()`, `pill_disc()` hulled from the swivel pin to 3 mm short of the thumb's base joint axis) instead of the extruded `ear2d()` profile with square edges; centred on the axis, the turned thumb's sweep cut a loose 0.07 mm³ sliver from its rim
- update: the tongue of the thumb's base joint is trimmed to the link body and its knuckle round, so with `thumb_roll` its root does not stand out of the link in points
- update: the support of the swivel on the palm (`thumb_stub()`) starts from a disc with rounded rims instead of a square-rimmed cylinder

#### PEC HAND 2.0 – Documents
- update: `docs/pechand-v2.md` and `v2.html` describe the rounded link; the page images are new renders, `assets/site/v2/v2-open-0663.jpg` and `v2-closed-0663.jpg` (the 0662 files are removed)
- note: export, mesh and interference (five poses) of `openscad/pechandv2.scad` passed for right, left, small `auto_fit`, elbow, humeral, shoulder and servo drive (every part watertight as one body, 0 mm³); the large `auto_fit` hand still fails at pose 0 (141.4 mm³, the turned thumb beside the index) and by 2.2–2.5 mm³ at poses 0.25–1 (12.4 mm³ at pose 1 before)

## [0.66.2] - 2026-12-12

### 2026-12-12
#### PEC HAND 2.0 – Thumb orientation
- new: `thumb_roll` (−45°, range −60..0) turns the thumb about its own long axis at the base joint (`M_thumb()` and the base joint frame of `thumb_swivel_make()`): the nail faces outwards and the pulp towards the fingers, as in a human thumb; the base joint axis turns with it, so the thumb flexes towards the fingers; assert on the range
- update: with `thumb_roll` below 0 the cut in the swivel link for the thumb's ears sweeps 14 mm further along the proximal phalanx (`shoulder_cut()` with `xlen`), since the phalanx now flexes out of the link's plane (with −30° and the short cut the phalanx met the link by 48 mm³ at pose 1)
- update: thumb pad to index pad 57.5 mm open, 82.9 mm at pose 0.5, closest 19.2 mm (were 61.5, 85.8, 30.0); thumb pad to little-finger pad 78.9 mm open, closest 67.0 mm

#### PEC HAND 2.0 – Documents
- update: `docs/pechand-v2.md` and `v2.html` describe the thumb orientation; the page images are new renders under versioned names (`assets/site/v2/v2-open-0662.jpg`, `v2-closed-0662.jpg`) so that browsers do not show a cached copy; `v2-open.jpg` and `v2-closed.jpg` are removed
- note: export, mesh and interference (five poses) of `openscad/pechandv2.scad` passed for right, left, small `auto_fit`, elbow, humeral, shoulder and servo drive (every part watertight as one body, 0 mm³); the large `auto_fit` hand still fails, now 141.4 mm³ at pose 0 (the turned thumb on the radial side of the palm beside the index), 2.2–2.5 mm³ at poses 0.25–0.75 and 12.4 mm³ at pose 1 (was 21.8, 0, 0, 0.7 and 198.7 mm³)

## [0.66.1] - 2026-12-12

### 2026-12-12
#### PEC HAND 2.0 – Thumb of 0.66.0
- update: `openscad/pechandv2.scad` takes the thumb place and lengths of `pechand.scad` 0.66.0 (the two-motion thumb of 0.61.1): `thumb_pos_x` 38 (was 72), `thumb_prox_len` 32 and `thumb_dist_len` 28 (were 36 and 32); 0.66.0 had built 2.0 on `pechand.scad` 0.65.2, whose thumb sat at the 0.61.0 place
- fix: the two coincident-face fixes of `pechand.scad` 0.66.0: the thumb stub cylinder is 0.3 mm proud of the swivel tongue's flank (was 0.05), and the wrist lock disc lies 0.05 mm inside the lug plane
- update: thumb pad to index pad 61.5 mm open, 85.8 mm at pose 0.5, closest 30.0 mm (were 31.6, 78.4, 27.9); thumb pad to little-finger pad 86.4 mm open, closest 65.2 mm; fingers and tendon travel unchanged

#### PEC HAND 2.0 – Documents
- update: `docs/pechand-v2.md`, `docs/pechand-v2-assembly.md`, `v2.html`, `TODO.md` and the header of `pechandv2.scad` name `pechand.scad` 0.66.0 as the source of the mechanics; the comparison table and metrics are against `pechand.scad` 0.66.0; new renders `assets/site/v2/v2-open.jpg` and `v2-closed.jpg`
- note: export, mesh and interference (five poses) of `openscad/pechandv2.scad` passed for right, left, small `auto_fit`, elbow, humeral, shoulder and servo drive (every part watertight as one body, 0 mm³); the large `auto_fit` hand still fails (21.8, 0.7 and 198.7 mm³ at poses 0, 0.75 and 1), as `pechand.scad` 0.66.0 does (147 mm³ in its interference view at pose 1)

## [0.66.0] - 2026-12-11

### 2026-12-11
#### PEC HAND 2.0 and 2.1 – Split
- new: the redesigned hand of this release (below, "PEC HAND 2.1") becomes PEC HAND 2.1 in `openscad/pechandv21.scad`
- new: PEC HAND 2.0 in `openscad/pechandv2.scad` is now `openscad/pechand.scad` of 0.65.2 (commit 7423def) with a more human skin: the mechanics stay (printed pins, ears and tongues, elastic cord return, the two-motion swivel thumb, the dorsal tendon runs, the tensioner); the skin of the 2.0 work of 0.51.1 (palm shape `palm_warp`, `wrist_head_seat`, rest cascade `mcp_rest_ulnar_extra` and `pip_rest_extra`) and 0.52.0 (`dring()` finger section, segment swell and crease, `finger_tip_curl`, pulp pads in a pocket, `elastic_cap`) was merged in with `git merge-file`, without the flexure joints and the flex coupons

#### PEC HAND 2.0 – Palm without openings
- update: the tendon access windows open on the palmar side, inside the lightening pocket under `palm_plate`, not on the back of the hand; the palm elastic channel is bridged over
- new: `cover_vent` (false) switches the 20 ventilation holes of `palm_cover` on; by default the cover has none
- update: the palmar side of the palm is one flat plane from the wrist rim to the knuckles (`deep()` constant, `palm_arch_angle` 0), so that the palm can be thermoformed open later to fit a residual hand; `palm_bed_drop` 0.7 (was 0.5) and a clear wedge under the gauntlet's arm envelope keep the palm one body on the bed
- fix: the thumb stub cylinder is 0.05 mm larger than the swivel tongue's flank, which it met on a coincident face

#### PEC HAND 2.0 – Fingers and nails
- new: a nail outline on the back of each fingertip, a groove `nail_w` (0.66 of the finger width) wide and `nail_depth` (0.4 mm) deep (`nail_outline2d()`, `nail_cut()`), with asserts on both and on the wall over the pulp pocket
- new: `little_mcp_flex_cut` (6°, range 0..10) closes the little finger less at its base joint; with the flat palm and the fuller fingertip it touched the palm at pose 1

#### PEC HAND 2.0 – Covered joints
- new: `joint_hood_t` (1.0 mm; 0 restores the open joints): the tongue's knuckle round shrinks to `hood_r()` and the next part closes over it with a hood that stays within the ear radius, at the middle joints, the knuckles and the thumb base (`tongue2d()`, `slot_cut()`, `tongue()` take the round's radius); behind the axis the slot stays open up to the round's top, so the part still slides onto the tongue from behind
- update: with hoods the elastic cord runs in closed tunnels at `hood_zt()` from the palm to each fingertip and along the swivel link, round each knuckle in a groove under the hood (`hood_cord_groove()`, wrap angle `elastic_wrap_lo`); asserts on the pin, tunnel and hood walls per digit
- update: the four palm knot pockets are tilted flush with the knuckle slope (`pocket_slope()`, `M_ppocket()`)
- new: the knot pocket on top of the thumb's elastic post is closed by a cap (`elastic_cap_post()`); `sw_post_r` follows the cap (4.05 mm, was 3.85), `sw_knot_h` 2.5 mm; ten caps in all (four palm, five fingertips, post)

#### PEC HAND 2.0 – Tests and documents
- update: `tests/export_parts.sh` exports `elastic_cap` when the model has it
- update: `docs/pechand-v2.md`, `docs/pechand-v2-assembly.md` and `v2.html` are rewritten for the new 2.0, with new renders in `assets/site/v2/`; README, `index.html`, `thumb.html`, `docs/pechand-thumb-studies.md` and `docs/third-party.md` link to both 2.0 and 2.1
- note: export, mesh and interference (five poses) of `openscad/pechandv2.scad` passed for right, left, small `auto_fit`, elbow, humeral, shoulder and servo drive; the large `auto_fit` hand (100 × 112 mm) fails at poses 0, 0.75 and 1 (thumb against the index and the swivel fork), as `pechand.scad` 0.65.2 does, and is recorded as an inherited limit
- note: kept visible on purpose: the palmar slit of each joint (the tendon's lever), the tendon exits at the wrist rim, the tendon groove round the swivel boss and the pin heads on the sides

#### PEC HAND 2.1 – Back to 0.61.0 with one palmar plane
- update: the 2.0 model of 0.65.2 starts again from 2.0 as it was at 0.61.0 (no opposition rail, no `thumb_shoe`); `pechand.scad`, the other variants, their documents and images keep their newest state (0.61.1 thumb), which 0.65.2 had wrongly taken back to 0.61.0
- update: the underside of the palm and of the open fingers is one flat plane again (as in 0.63.0): derived `mcp_z_e` puts the knuckle axis where the deepest finger's palmar flat meets the palm's underside (`z_pb`); no knuckle rest flexion (`mcp_rest_flex` 0, `pip_rest_flex` 0, `mcp_rest_ulnar_extra` 0, `palm_arch_angle` 0); one palmar plane from the wrist rim to the knuckles (no palmar heel slope, `heel_ang` removed); `mcp_flex_max` 95 and `pip_flex_max` 100 with an assert on both ranges; the cut under the knuckle chins lies 0.05 mm under the chamfer line

#### PEC HAND 2.1 – Back of the hand
- update: the back of the hand falls in one nearly straight line from the wrist to the knuckles instead of rising over the lowered fingers: `palm_back_z` 1 (was 13, range now −5..30) and `knuckle_ramp_len` 28 (was 24); with the fingers on the palm's plane the facet is about 25° and the ramp about 31°
- note: the room over the residual palm is lower towards the knuckles (about 30 mm at x = 45 mm, about 39 mm before); this assumes a residual palm that tapers towards the knuckles

#### PEC HAND 2.1 – Thumb after the user's reference hand
- update: the thumb follows photographs of the user's reference hand: it lies in front of the index at rest and closes towards the ring finger under the curling fingers. `thumb_pos_x` 33 (was 58, range now 10..90), `thumb_pos_z` −24 (was −8, range now −30..12: the base sits at the palmar corner of the palm), `thumb_abduction` 10 (was 25, range now 0..70), `thumb_pitch` 10 (was 27, range now −10..45), `thumb_opposition` 60 (was 33), `thumb_ip_rest_flex` 15 (was 20), with one assert on the four placement ranges
- update: longer, nearly cylindrical thumb with a flat end: `thumb_prox_len` 42 and `thumb_dist_len` 36 (were 36 and 32); new `thumb_taper` 0.92, `thumb_tip_thick` 0.85 and `thumb_tip_curl` 0 (the fingers keep `finger_taper`, `finger_tip_thick`, `finger_tip_curl`); new `thumb_tip_flat` 35° and `thumb_tip_at` 0.9 cut the tip with a face tilted towards the palm (`tip_flat_cut()`), and the thumb pad ends `pad_tip` short of it (`pad_x1()`); asserts on the ranges and on at least 6 mm of thumb pad
- update: the thumb's stand-off grows with the thumb (`thumb_standoff_e`, at least half the thumb width plus 0.5 mm) and `thumb_standoff` is 11 (was 10), so the thumb's base joint cut stays out of the limb cavity on the small and the large `auto_fit` hand
- update: the thumb tendon cannot cross the limb cavity: from the thumb's base it climbs the radial wall outside the cavity inside a rib on the palm (`thumb_route_pts()`, `thumb_rib()`, `thumb_rib_off`, `thumb_rib_r`), rises to the height of its bend on the back before it turns in, and has no palmar access window; `fl_slot` puts the thumb outermost on the radial side, so its dorsal run crosses no other
- fix: `bed_skin` (1 mm) keeps a palm wall on the bed between the thumb's and the index's joint cuts (the large `auto_fit` palm had a 0.002 mm³ loose sliver)
- fix: `thenar_len` is at least 10 mm, so the thenar mound still reaches over the wrist lug with the thumb near the wrist

#### PEC HAND 2.1 – Contact between thumb and fingers
- new: digits stop where they touch: the closure is followed along its path in `thumb_contact_steps` (12) fixed steps; in each step every finger moves on towards the pose and stops where it first touches the thumb, then the thumb moves on and stops where it first touches the fingers (`hand_c()`, `hand_step()`, `c_step()`; each phalanx is taken as a rounded box of five capsules, `digit_caps()`). `thumb_contact` (true) switches it off, `thumb_contact_gap` 1.0 mm is the gap that counts as touching, `thumb_lag` (0) lets the thumb start later; asserts on all three
- update: at pose 1 the index, middle and ring fingers stop on the thumb at 0.85, 0.81 and 0.85 of their travel, the thumb at 0.83, the little finger closes fully; thumb pad to index pad 69.2 mm open, 38.5 mm at pose 0.5, closest 23.6 mm
- update: the interference view checks the thumb against the middle finger at every pose, the thumb against the gauntlet, and the thumb's tendon passage and base joint cut against the limb cavity

#### PEC HAND 2.1 – Finger rest cascade
- update: the fingers keep a graded rest flexion at the middle joints only, growing towards the little finger as in the reference hand: `pip_rest_extra` [0, 4, 8, 12]; the knuckles stay straight, so the palmar plane holds

#### PEC HAND 2.1 – Documents
- update: `docs/pechand-v21.md`, `docs/pechand-v21-assembly.md` and `v21.html` (from the 2.0 documents) describe this state; their images move to `assets/site/v21/` and `assets/assembly/pechand-v21-wrist-*.png`, with new assembly and person renders of this thumb; `tools/render/export_scene.sh --v2-wrist`, `scene_v2_wrist.scad`, `person_wrist.py` and `marketing.py` now use `openscad/pechandv21.scad`
- note: a TPU membrane over the joints, seen on the reference hand, was studied only (not in the model): the dorsal skin stretches about 200 % and the palmar skin buckles over the finger joints, while bands at axis height on the sides barely change length
- note: export, mesh and interference (five poses) of the 2.0 parts passed for the default (covered joints), `joint_type = "pin"`, left, elbow, humeral, shoulder, servo drive and the small (70 × 78 mm) and large (100 × 112 mm) `auto_fit` hands; the thumb/index pair was also checked at all five poses for the default

## [0.65.2] - 2026-12-09

### 2026-12-09
#### Whole repository – Back to 0.61.0
- update: every tracked file is restored to its 0.61.0 state (commit `306eb12`): `openscad/pechand.scad`, `openscad/pechandv2.scad`, the tests, the render tools, the documents, the pages and the images, so the pages show the 0.61.0 images again
- note: the changes of 0.61.1, 0.62.0, 0.62.1, 0.63.0, 0.64.0, 0.65.0 and 0.65.1 are withdrawn; they stay in the git history (their entries are no longer in this file)
- update: the files table of `index.html` (`tools/site/files_table.py`) gives the restored files' version and date


## [0.65.1] - 2026-12-09

### 2026-12-09
#### PEC HAND 2.0 – Thumb back on the 0.64.0 rail
- update: the change of 0.65.0 (thumb base 49 mm from the wrist axis, flatter rail down the radial side of the palm) is withdrawn: `openscad/pechandv2.scad`, the documents, the pages and the images are back to their 0.64.0 state (`thumb_pos_x` 64, `thumb_opp_turn` 78°, `thumb_opp_centre` [−10.8, −21.7, −8.9] mm and the other thumb and rail values of 0.64.0)
- note: with it go the seat-against-cavity term of the interference view, the 4 mm `thumb_x_e` rule (back to 12 mm) and the chord-based fragment count of the rail sweeps (`opp_fn`)

## [0.65.0] - 2026-12-09

### 2026-12-09
#### PEC HAND 2.0 – Thumb closer to the wrist
- update: the thumb base is 49 mm from the wrist axis (`thumb_pos_x` 49, was 64). Over the residual palm the 0.64.0 rail would have cut into the limb cavity from about 60 mm on, so a new search placed the rail axis further from the thumb: `thumb_opp_centre` [−29.4, −45.8, −14.4] mm (was [−10.8, −21.7, −8.9]), `thumb_opp_az` 151.6° (was 157.7°), `thumb_opp_el` −18.6° (was 11.1°). The rail is a flatter arc (radius 55.7 mm at the thumb base, was 25.8 mm) that runs diagonally down the radial side of the palm; `thumb_opp_turn` 52° (was 78°), `thumb_opp_end` 0.80 (was 0.79)
- update: rest pose and thumb travel: `thumb_pos_z` 9 (was 2.5), `thumb_standoff` 11 (was 7), `thumb_abduction` 52° (was 46°), `thumb_pitch` 23° (was 15°), `thumb_opposition` 82° (was 90°), `thumb_mcp_flex_max` 20° (was 14°), `thumb_ip_flex_max` 5° (was 10°); slot floor radius `opp_rg` 8.3 mm, thumb tendon travel 9.4 mm. Thumb pad to index pad: 87.1 mm open, 35.0 mm at pose 0.5, 1.67 mm at pose 0.72 (1.35 mm at pose 0.78 before)
- update: with `auto_fit` the pads come within 5.8 mm on the small hand and 6.2 mm on the large hand (2.8 and 1.4 mm in 0.64.0); a refinement over the three sizes with the model's own echo found no better compromise for one set of values
- update: with `auto_fit` the thumb base is kept at least 4 mm beyond the limb cavity (`thumb_x_e`, was 12 mm, the rule of the thumb fixed on the knuckle block), with the assert changed to match; the interference view now also reports any part of the rail's seat (`opp_seat_cut()`) inside the limb cavity (`palm_cavity()`), so the export check catches it in every configuration
- fix: on the larger rail radius the faceting of the rail sweeps left chords up to about 0.35 mm deep, more than `slide_clear`, and the ridges met the shoe's groove (2–6 mm³ at four poses). The sweeps now take their fragment count from a chord depth of at most 0.05 mm at the ridges (`opp_fn`, 67 at the defaults)
- update: `docs/pechand-v2.md` (comparison table, phases, a paragraph on the thumb closer to the wrist, limits, checks), `v2.html` (table, phase 09, limits), `docs/pechand-thumb-studies.md` and `thumb.html` (the rail's description), model comments
- note: checked with the copy of `tests/export_parts.sh` for the 2.0 parts (with `thumb_shoe`) for the default, `joint_type = "pin"`, left, elbow, humeral, shoulder, servo drive and the `auto_fit` small and large hands: every part watertight as one body, 0 mm³ interference at all five poses, the seat-against-cavity term included. Palm 69.9 cm³, `thumb_shoe` 3.45 cm³

#### Images – 2.0 hand
- update: rendered again from the 0.65.0 model: the 2.0 page images and animations (`assets/site/v2/`: hero, compare-dorsal, compare-radial, c8-hand-compare-half, compare-close-three, finger, palmar, `v2-hand.mp4`, `v2-hand-palmar.mp4`), the two images on a person (`person-wrist-front.jpg`, `person-wrist-close.jpg`) and the nine 2.0 assembly images (`assets/assembly/pechand-v2-wrist-*.png`)


## [0.64.0] - 2026-12-09

### 2026-12-09
#### PEC HAND 2.0 – Opposition rail: thumb and index close into a ring
- new: part `thumb_shoe`, the thumb's base: it carries the thumb's base joint (stub, strip slots, flexure cuts; with `joint_type = "pin"` the tongue and the `thumb_base_pin` hole) and runs on a curved rail round the palm's radial-palmar corner, turning about a virtual axis inside the palm block and outside the limb cavity. It prints on its proximal face. The thumb keeps its length (`thumb_prox_len` 36, `thumb_dist_len` 32)
- new: parameters `thumb_opp_turn` 78° (turn of the shoe), `thumb_opp_az` 157.7° and `thumb_opp_el` 11.1° (direction of the rail axis), `thumb_opp_centre` [−10.8, −21.7, −8.9] mm (a point of the axis from the thumb base, not scaled by `auto_fit`: the knuckle, ridges and slot round the axis do not scale) and `thumb_opp_end` 0.79 (pose at which the shoe reaches its stop), with asserts on their ranges, on the slot floor and seat radii and on the rail's span. The seat radius is derived from the closest approach of the thumb's base knuckle to the rail axis (`opp_kn`), less the ridge height and 1 mm, so the ridges stay clear of the wider thumb of the large `auto_fit` hand
- new: one thumb tendon, two stages: it wraps round the floor of the slot between the rail's two ridges (radius `opp_rg`, 5.07 mm, derived so that the wrap takes the turn's share of the travel) and first turns the shoe to its stop, then flexes the thumb; the shoe's return elastic wraps the other way and leaves through the palm wall behind the shoe. The order rests on the assumption that this elastic is weaker than the return of the thumb's joints. Thumb travel 8.7 mm
- new: `index_pip_flex_max` 60°: the index's middle joint flexes less than the other fingers' (`pip_flex_max` 100°), so the index closes into a ring instead of a fist
- update: thumb rest pose `thumb_pos_x` 64 (was 58), `thumb_pos_z` 2.5 (was −8), `thumb_standoff` 7 (was 10), `thumb_abduction` 46° (was 15°), `thumb_pitch` 15° (was 20°), `thumb_opposition` 90° (was 25°); `thumb_mcp_flex_max` 14° (was 45°, range now 5–90) and `thumb_ip_flex_max` 10° (was 50°, range 5–90). Thumb pad to index pad: 67.8 mm open, 39.4 mm at pose 0.5, 1.35 mm at pose 0.78 (0.68 mm at pose 0.94 before); `auto_fit` small hand 2.8 mm, large hand 1.4 mm (4.2 and 8.0 mm before). At pose 1 the index tip is 29.9 mm from the plates
- update: the palm loses the thumb's stub, its knuckle-block channel and its elastic pocket, and gains the seat, the ridges, the slot, the end stop and the tendon and elastic bores; round the seat the palm is solid out to the skin (`opp_core()`), so the lightening pocket stays closed, and it keeps out of the plates' mouth. `palm_plate` and `palm_cover` are trimmed along the shoe's path with 0.5 mm margin. The thenar mound of 0.63.0 (`thenar_len` and the `thumb_stub` module) is removed
- update: the visual aids draw the thumb tendon round the rail (`opp_tendon_route()`) and the shoe's return elastic; the interference view checks the shoe against the palm, the plates, the gauntlet and every phalanx
- update: `docs/pechand-v2.md` (new section "Opposition rail", comparison table, phases, limits, checks), `docs/pechand-v2-assembly.md` (parts table, thumb shoe in step 2, thumb tendon in step 4), `v2.html` (table, phase 09, limits), `docs/pechand-thumb-studies.md` and `thumb.html` (a pointer to the opposition rail)
- note: checked with the copy of `tests/export_parts.sh` for the 2.0 parts (with `thumb_shoe`) for the default, `joint_type = "pin"`, left, elbow, humeral, shoulder, servo drive and the `auto_fit` small and large hands: every part watertight as one body, 0 mm³ interference at all five poses; neither shoe nor thumb in the limb cavity at poses 0, 0.5, 0.79 and 1, at least 2 mm of palm between seat and cavity at the defaults. Palm 66.9 cm³ (70.9 before), `thumb_shoe` 2.59 cm³
- note: nothing holds the shoe against being pulled off its seat (tendon and elastic pull it on); a keeper is still to be designed. The grasp of an upright glass was not checked with this thumb

#### Render tools – thumb shoe
- update: `tools/render/export_scene.sh --v2-wrist` exports `thumb_shoe` and a `shoe` frame per pose (`tools/render/scene_v2_wrist.scad`, whose tendon path now follows the rail); `tools/render/render.py`, `person_wrist.py` and `marketing.py` move the shoe with that frame, and the `build` mode sets the thumb on its shoe in the digits step

#### Images – 2.0 hand
- update: rendered again from the 0.64.0 model: the 2.0 page images and animations (`assets/site/v2/`: hero, compare-dorsal, compare-radial, c8-hand-compare-half, compare-close-three, finger, palmar, `v2-hand.mp4`, `v2-hand-palmar.mp4`), the index finger open and closed (`c7-finger-open.jpg`, `c7-finger-closed.jpg`), the two images on a person (`person-wrist-front.jpg`, `person-wrist-close.jpg`; the gauntlet's inner faces now measure 3.0–12.8 mm from the generated skin, median 8.2 mm) and the nine 2.0 assembly images (`assets/assembly/pechand-v2-wrist-*.png`; step 2 shows the thumb on its shoe)
- note: the marketing images on `v2.html` (`assets/site/marketing/`) still show an earlier 2.0 hand

## [0.63.0] - 2026-12-08

### 2026-12-08
#### PEC HAND 2.0 – Thumb of 0.59.0 restored
- update: `openscad/pechandv2.scad` is back to the thumb of 0.59.0: the two-motion thumb taken in 0.62.0 is withdrawn, with the parts `thumb_swivel` and `thumb_swivel_pin`, the swivel frames, the knot post, the hidden cord on the thumb's base joint and its `elastic_cap`, and the 0.62.1 large-hand thumb fixes (`thumb_so_e`, `sw_stub_k`). `thumb_abduction` and `thumb_opposition` return with the 0.59.0 values. The file is the 0.59.0 file from git with one change kept from 0.62.1: the cut under the knuckle chins (`chin_under2d()`) lies 0.05 mm under the chamfer line
- update: `tools/render/export_scene.sh`, `tools/render/scene_v2_wrist.scad`, `tools/render/person_wrist.py` and `tools/render/marketing.py` are back to their 0.59.0 state (no swivel)
- update: `docs/pechand-v2.md` (phase 8 records the withdrawal; the "Two-motion thumb" section is removed; checks), `docs/pechand-v2-assembly.md` (0.59.0 text), `docs/pechand-v2-thumb-grasp.md`, `docs/pechand-thumb-studies.md` and `thumb.html` (section 5 and the section cuts marked withdrawn), `v2.html`
- note: checked with the copy of `tests/export_parts.sh` for the 2.0 parts for the default, `joint_type = "pin"`, left, elbow, humeral, shoulder, servo drive and the `auto_fit` small and large hands: every part watertight as one body, 0 mm³ interference at all five poses
- note: `openscad/pechand.scad` keeps the two-motion thumb

#### PEC HAND 2.0 – One palmar plane
- update: the underside of the palm and of the open fingers is one horizontal plane; where the palm must be deeper than the fingers it grows upwards. New derived `mcp_z_e`: the knuckle axis lies where the palmar flat of the deepest finger meets the palm's underside (`z_pb`), 11.8 mm lower than `mcp_axis_z` at the defaults; `mcp_axis_z` and `palm_thick` still set `z_cut` and `z_pb`, so the limb cavity and the wrist hinge do not move. The knuckle top (`zfB`) follows the fingers down; the assert on the finger flats now requires them on `z_pb`
- update: straight fingers at rest: `mcp_rest_flex` 0 (was 15), `pip_rest_flex` 0 (was 25), `mcp_rest_ulnar_extra` 0 (was 5), `pip_rest_extra` [0, 0, 0, 0] (was [0, 3, 6, 9]), `palm_arch_angle` 0 (was 4)
- update: no palmar heel slope: the palm is `palm_deep` deeper than `z_cut` from the proximal rim (`deep_x1 = palm_x0`, `deep()` constant) and `palm_bed_cut()` is one plane at `z_pb`; `heel_ang` is removed
- update: `mcp_flex_max` 95 (was 80, range now 40–100) and `pip_flex_max` 100 (was 85, range 40–115), with a new assert on both ranges; tendon travel up to 18.5 mm of 19.4 mm, wrist flexion needed 45.5° of 48° (was 38.3°)
- update: thumb angles `thumb_abduction` 15 (was 25), `thumb_pitch` 20 (was 27), `thumb_opposition` 25 (was 33), chosen from a search of 83 combinations against the echoed pad distance: thumb pad to index pad 63.2 mm open, 35.1 mm at pose 0.5, closest 0.68 mm at pose 0.94 (was 7.1 mm with the straight fingers and the old angles; rotating the thumb further out, abduction 40–55°, gave 9.7–14.1 mm). With `auto_fit` the small hand's pads come within 4.2 mm, the large hand's within 8.0 mm
- note: with the knuckle on the palm's plane the closed fingers curl below the palm: at pose 1 the fingertips are 15.6–21.9 mm from the plates (1–3 mm before); accepted. The palm is 70.9 cm³ (89.7 before)
- update: `docs/pechand-v2.md` (new section "One palmar plane", comparison table, phases, checks, limits), `v2.html` (table, phase 08, limits)

#### Images – 2.0 hand
- update: rendered again from the 0.63.0 model: the 2.0 page images and animations (`assets/site/v2/`: hero, compare-dorsal, compare-radial, c8-hand-compare-half, compare-close-three, finger, palmar, `v2-hand.mp4`, `v2-hand-palmar.mp4`), the index finger open and closed (`c7-finger-open.jpg`, `c7-finger-closed.jpg`), the two images on a person (`person-wrist-front.jpg`, `person-wrist-close.jpg`) and the nine 2.0 assembly images (`assets/assembly/pechand-v2-wrist-*.png`)
- note: the marketing images on `v2.html` (`assets/site/marketing/`) still show an earlier 2.0 hand

## [0.62.1] - 2026-12-07

### 2026-12-07
#### PEC HAND 2.0 – Large hand: palm and thumb
- fix: the knuckle chins of the 2.0 palm met the cut under them (`chin_under2d()`) on one coincident face; the large `auto_fit` palm (palm 100 × 112 mm, wrist 72 × 50 mm) exported with two loose degenerate triangles and failed the mesh check. The cut now lies 0.05 mm under the chamfer line, so the chin overlaps the palm
- fix: with the mesh passing, the large hand's interference check showed the 0.62.0 thumb against the palm: 21.7 mm³ of the open thumb in the radial palm wall and 2.4 mm³ of the closed thumb in the support behind the swivel pin (`thumb_stub()`). With `auto_fit` the thumb and the swivel fork grow with the thumb width while the palm keeps its depth. New derived `thumb_so_e`: the swivel pin's stand-off from the palm wall grows by half the thumb's extra width (10 → 13.97 mm on the large hand); new derived `sw_stub_k`: the support's lower edge rises by the thumb's extra width, never above the bottom of the swivel tongue (7.81 mm on the large hand), with an assert. Both are 0 extra at the default and smaller sizes, so those hands are unchanged
- update: `docs/pechand-v2.md` (two-motion thumb, checks: the open item is closed), `docs/pechand-thumb-studies.md`
- note: checked with the copy of `tests/export_parts.sh` with the 2.0 thumb parts, for the default, `joint_type = "pin"`, left, elbow, humeral, shoulder, servo drive and the `auto_fit` small (palm 70 × 78 mm) and large (palm 100 × 112 mm, wrist 72 × 50 mm) hands: every part watertight as one body, 0 mm³ interference at all five poses; `tests/check_docs.py` 0 problems

#### Thumb studies – document and page
- new: `docs/pechand-thumb-studies.md`, the thumb studies from 0.59 to 0.62 (the abducted thumb, the saddle study for 2.1, the Phoenix-principle thumb, the two-motion thumb and its 2.0 version): what each was for, the problems found and what was done, with section cuts through the 2.0 mechanism
- new: `thumb.html`, a page that summarises it; linked from `index.html` (navigation and documents), `v2.html` (navigation and the superseded saddle section) and the `README.md` file list and "Keeping the documents in step" table
- new: images in `assets/studies/thumb/`: the five versions from the same camera at pose 0, 0.5 and 1 (`v0590.jpg`, `v0600.jpg`, `v0610.jpg`, `v0611.jpg`, `v20.jpg`, OpenSCAD renders of each version's model from git), two strips of section cuts of the 2.0 thumb (`section-flexion.jpg`, in the thumb's flexion plane, and `section-swivel.jpg`, across the swivel pin, at pose 0, 0.58 and 1), a 0.61 search candidate (`search-two-motion.jpg`) and a 0.60 search candidate against the glass model (`glass-phoenix.jpg`)

#### PEC HAND 2.0 page
- update: `v2.html` opens with the existing animation `assets/site/v2/v2-hand.mp4` (opening and closing, back of the hand) instead of the still `hero.jpg`; the palm-side animation follows it on its own row

## [0.62.0] - 2026-12-07

### 2026-12-07
#### PEC HAND 2.0 – Two-motion thumb
- new: `openscad/pechandv2.scad` takes the two-motion thumb of `pechand.scad` 0.61.1: the parts `thumb_swivel` and `thumb_swivel_pin`, the parameters `thumb_link_len`, `thumb_swing_max`, `thumb_seq` and the 0.61.1 values (`thumb_pos_x` 38, `thumb_pos_z` −13.5, `thumb_standoff` 10, `thumb_pitch` 38, `thumb_prox_len` 32, `thumb_dist_len` 28, `thumb_mcp_flex_max` 84, `thumb_ip_flex_max` 10), the swivel frames (`M_tsw`, `M_swj`, `M_sw(c)`, `M_thumb(c)`), the tendon route over the swivel and the rib (`thumb_route()`, `sw_path()`), the knot post and the sequencing asserts; `thumb_abduction` and `thumb_opposition` are removed. The saddle thumb studied for 2.1 is dropped
- new: with `joint_type = "flex"` (default) the thumb's base joint is a covered joint whose stub is on the swivel; with `joint_type = "pin"` it is the pin joint of `pechand.scad`. The swivel pin's heads are sunk in counterbores of the fork (`pin_seat_cut`), as the wrist pins are
- new: the thumb's base joint always has the hidden elastic cord of `flex_elastic` (`fx_elj()`), from a knot pocket in the thumb's proximal phalanx, closed by an `elastic_cap` (`fx_cap_prox()`), through a tunnel in the swivel to the knot post; the strips alone give 0.13 N·mm at the extension stop, too little to hold the thumb while the swivel turns. With the default joints one `elastic_cap` is exported (`elastic_cap_n`)
- update: the swivel's knot post (`sw_ep`) is 9 mm more distal than in `pechand.scad`, so that with the smaller cord radius of the covered joint the swivel still turns first: `sw_seq_ratio` is about 0.74 (the assert requires < 1). For the ratio the base joint's arms come from the covered joint (`fj_re(9)`, `fj_Rk(9)`)
- update: with `drive = "servo"` the thumb's longer stroke sets the servo seat, the drum room and the comb roof through `drum_rmax`, as in `pechand.scad` 0.61.0
- update: the interference view checks the swivel against the palm, the plates and the thumb, and the thumb base strips against the swivel; the print layout and the part list include `thumb_swivel` and `thumb_swivel_pin`; echo of the thumb-pad to little-finger-pad distance
- update: grip echoes at the defaults: thumb pad to little-finger pad 84.1 mm open, closest 63.3 mm at pose 1; thumb pad to index pad 61.5 mm open, 85.8 mm at pose 0.5, closest 30.0 mm at pose 1 (was: pads within 0.40 mm at pose 0.70); thumb tendon travel 18.6 mm, wrist flexion for full closure 45.9° of 48°
- update: `docs/pechand-v2.md` (new section "Two-motion thumb", what changes, phases, checks, limits; the thumb and grasp study is marked superseded), `docs/pechand-v2-thumb-grasp.md` (superseded), `docs/pechand-v2-assembly.md` (swivel, cord and cap in step 2, parts table), `v2.html`
- update: `tools/render/export_scene.sh --v2-wrist`, `tools/render/scene_v2_wrist.scad`, `person_wrist.py` and `marketing.py` export the swivel and its pin and move them with the swivel frame
- note: checked with a copy of `tests/export_parts.sh` that adds the 2.0 thumb parts, for the default, `joint_type = "pin"`, left, elbow, humeral, shoulder, servo drive and the `auto_fit` small hand: every part watertight as one body, 0 mm³ interference at all five poses; the thumb does not overlap any finger from pose 0.6 to 1 (14.5 mm from the index at pose 1). The `auto_fit` large hand fails the mesh check: its palm export carries two loose degenerate triangles (zero area) at the distal underside near the finger stubs, already present in 0.61.1 and not caused by the thumb
- note: whether the swivel turns before the thumb folds depends on elastic forces and friction, which are assumed

#### Images – 2.0 thumb
- update: the 2.0 page images and animations (`assets/site/v2/`: hero, dorsal, radial, half, close-up, finger, palmar, `v2-hand.mp4`, `v2-hand-palmar.mp4`), the two images on a person (`person-wrist-front.jpg`, `person-wrist-close.jpg`, at pose 0.25, with the swivel turned about 40°) and the nine 2.0 assembly images (`assets/assembly/pechand-v2-wrist-*.png`) show the two-motion thumb
- note: the marketing images (`assets/site/marketing/`) still show the earlier 2.0 thumb

## [0.61.1] - 2026-12-06

### 2026-12-06
#### Thumb – base towards the wrist, shorter phalanges
- update: `thumb_pos_x` 38 (was 72), `thumb_prox_len` 32 (was 36), `thumb_dist_len` 28 (was 32). The thumb's base joint moves from the finger knuckles (92 mm from the wrist axis) to 58 mm, about two thirds of the way to the index knuckle; at rest the thumb tip reaches 100 mm (was 142 mm), along the index's proximal phalanx instead of past its middle joint
- update: grip echoes: thumb pad to little-finger pad 92.8 mm open, closest 63.2 mm at pose 1 (was 81.5 and 55.8); thumb pad to index pad 67.3 mm open, 90.1 mm at pose 0.5, closest 26.7 mm at pose 1 (was 37.7, 79.6 and 24.1). The thumb tendon travel is unchanged (18.7 mm), so the servo drums and pod do not change
- fix: the stub that carries the palm's swivel tongue (`thumb_stub()`) was tangent to the tongue's outer flat; at some `thumb_pos_x` values the palm exported with a zero-thickness sheet. Its rear cylinder is now 0.3 mm larger
- fix: the elbow-variant bosses for the forearm lock pins lay in the plane of the wrist lug faces; with the new thumb tendon rib the palm exported with a degenerate sliver. The bosses now stand 0.05 mm inside that plane
- note: the new values leave the 0.61.0 search result; the search (and its ball test) was not re-run. With every digit at the same pose the thumb is clear of all four fingers at pose 0 to 1 (0.61.0: it met the side of the closed index at pose 1)

#### Images – 0.61.1 thumb
- update: the Blender stills, animations, build steps, shoulder views, person renders and fit maps (`assets/renders/`, `assets/assembly/`), the servo pod images (`assets/electronics/`), the OpenSCAD previews (`assets/previews/pechand-{open,half,closed,side-level,exploded,print-layout,thumb-base,thumb}.png`, `assets/electronics/servo-drive-hand.png`) and the web copies in `assets/site/` show the thumb in its new place
- update: `docs/pechand-variants.md` section 8 and `docs/pechand-reference.md`: the person fit re-run on the 1700 mm figure and B4 gives hand clearances of 80.9 / 71.5 mm and 78.7 / 73.4 mm (open / closed), upper-arm shell 45.8 and 44.4 mm, forearm 93.3 and 91.5 mm; the trunk is placed from the open hand, so these follow the thumb. The cap distances are unchanged

## [0.61.0] - 2026-12-06

### 2026-12-06
#### Thumb – two motions, one tendon
- new: the thumb closes in two motions in sequence. At rest it lies straight beside the index, pointing distally. A new part, `thumb_swivel`, turns about a pin normal to the palm until the thumb points radially (`thumb_swing_max` 94°). The thumb then folds over the palm about its base joint at the end of the swivel link (`thumb_link_len` 20 mm), 84° at the base joint and 10° at the tip joint
- new: parts `thumb_swivel` (fork round the palm's swivel tongue, link, tongue of the thumb's base joint) and `thumb_swivel_pin`; `thumb_base_pin` now joins the thumb to the swivel
- new: parameters `thumb_link_len`, `thumb_swing_max` and `thumb_seq` (the share of the model's closing stroke given to the swivel), each with asserts. Further asserts: the tendon's and the elastic's lever arms about the swivel pin at rest and at the stop (`sw_arm`, `sw_el_arm`), the ratio that makes the swivel move first (`sw_seq_ratio` < 1), the swivel tongue above the bed plane, and the room in the fork
- new: the thumb tendon runs along an open groove on the swivel link and round the swivel boss, then to a guide on the palm and up the rib (`thumb_route()`) to the dorsal run; the swivel adds 10.4 mm to the thumb's travel (18.7 mm in all; the wrist gives 19.5 mm at 48°)
- new: one return elastic for both motions, from a knot post on the radial palm wall (`sw_post()`) along the link's dorsal face to the thumb tip
- new: echo of the thumb-pad to little-finger-pad distance over the stroke (81.5 mm open, 55.8 mm closest at pose 1)
- update: `thumb_pos_x` 72, `thumb_pos_z` −13.5, `thumb_standoff` 10, `thumb_pitch` 38, `thumb_ip_rest_flex` 10, `thumb_mcp_flex_max` 84 (range up to 150), `thumb_ip_flex_max` 10. The values come from a geometric search for an open ring between the thumb and the little finger (`tmp/thumb-05/search09.py`, local), with no collision over the stroke and within the wrist travel
- update: `thumb_abduction` and `thumb_opposition` are removed; `M_thumb` is now a function of the pose (`M_thumb(c)`), with `M_sw(c)` and `M_swj` for the swivel
- fix: with `drive = "servo"` the thumb now needs a longer stroke than the fingers, so the thumb step of the drum (`drum_rt` 8.9 mm) is larger than the finger step (7.9 mm). The pod was still sized from the finger step, and the thumb flange met the cover (0.5 mm³ in the interference view). The new derived `drum_rmax` (the larger step) now sets the servo seat, the drum room, the comb roof and the shoulder variant's drum check. The pod rises 28.7 mm above the crown (was 26.5) and is 81.9 mm wide (was 84.9)
- update: `tests/export_parts.sh` exports `thumb_swivel` and `thumb_swivel_pin`; the interference view checks the swivel against the palm, the palm plates and the thumb
- update: `tools/render/export_scene.sh`, `scene_export.scad`, `render.py`, `person.py` and `shoulder_views.py` export the swivel and its pins and move them with the swivel frame
- update: `docs/pechand-reference.md` (thumb, travel table, swivel, parameter table, parts, BOM, pins, threading, limitations, checks), `docs/pechand-assembly.md`, `docs/pechand-variants.md`, `docs/pechand-electronics.md` (pinch note, drum, pod size), `docs/third-party.md`, `README.md`, `TODO.md`
- note: the order of the two motions relies on lever arms only (one tendon, one elastic, no latch); friction, elastic preload and the thumb's weight are not in the estimate. The ring is open: the pads come no closer than about 51 mm. The upright-glass test of 0.60.0 no longer passes, and there is no pinch. At full closure the thumb tip meets the side of the closed index (23.4 mm³ of modelled overlap at pose 1, none up to 0.95); the interference view still checks that pair only up to pose 0.5.

#### Images – 0.61 thumb
- update: the Blender stills and animations of the wrist, elbow, transhumeral and shoulder variants (`assets/renders/pechand-{wrist,elbow,humeral,shoulder}-{open,closed}.png` and `.gif`), the build steps that show the hand (`assets/assembly/pechand-{wrist,elbow,humeral,shoulder}-*.png`, except the single finger of step 1), the shoulder mannequin, detail, exploded, housing and hinge views, and the person renders and both fit maps show the two-motion thumb
- update: the servo pod images of `docs/pechand-electronics.md` (`assets/electronics/assembly-*.png`, `pod-{wrist,emg}-closed-*.png`, `input-{button,wrist,emg}.png`, `servo-drive-hand.png`) show the taller pod
- update: the OpenSCAD previews `assets/previews/pechand-{open,half,closed,side-level,exploded,print-layout,thumb-base}.png` are re-rendered; `pechand-thumb.png` now shows the thumb from the palmar side open, after the swivel (pose 0.58) and closed
- update: `tools/render/render.py` build step "digits": the thumb comes in pinned to its swivel, and the swivel slides radially onto the palm's tongue with an arrow; the swivel pin is drawn with the knuckle pins
- update: the web copies in `assets/site/` and `assets/site/shoulder/` (`tools/site/shoulder_images.sh`) are made from the new renders
- update: `docs/pechand-variants.md` section 8 gives the arm clearances re-measured on the two bodies (`tools/render/person.py`): hand 84.1 / 74.0 mm open / closed on the 1700 mm figure, 84.4 / 75.9 mm on B4; the cap's distances are unchanged
- update: `docs/pechand-assembly.md` and `docs/pechand-reference.md`: the swivel pin goes in from either side (snap seats at both ends)

## [0.60.1] - 2026-12-04

### 2026-12-04
#### Images – 0.60 thumb
- update: the Blender stills and animations of the wrist, elbow, transhumeral and shoulder variants (`assets/renders/pechand-{wrist,elbow,humeral,shoulder}-{open,closed}.png` and `.gif`), all build steps that show the hand (`assets/assembly/pechand-{wrist,elbow,humeral,shoulder}-*.png`, except the single finger of step 1), the shoulder mannequin, detail and exploded views, and the input and servo-drive views of `docs/pechand-electronics.md` (`assets/electronics/input-{button,wrist,emg}.png`, `servo-drive-hand.png`) show the 0.60 thumb and the 147 mm shoulder cap
- update: the person renders and both fit maps of the shoulder variant are re-made with `tools/render/person.py`; the first fit map now shows the 1700 mm male figure of the illustrations instead of B1
- update: the OpenSCAD previews `assets/previews/pechand-{open,half,closed,side-level,exploded,print-layout,thumb-base}.png` are re-rendered from the current model
- update: the web copies in `assets/site/` (variant cards, build steps, person images) and `assets/site/shoulder/` (`tools/site/shoulder_images.sh`) are made from the new renders
- update: `docs/pechand-variants.md` section 8, `docs/pechand-reference.md` and `shoulder.html` give the fit numbers of the 147 mm cap on the two re-run bodies; the five-body table stays the 130 mm record
- update: `docs/pechand-assembly.md` step 4 and the limitations in `docs/pechand-reference.md` describe the thumb tendon route down the rib outside the radial wall
- note: with the 147 mm cap the cap stays outside the male figure and B4 (wings at least 10.0 and 6.5 mm, top band 3.0 mm minimum, lateral part median 67–68 mm, at most 120 mm); the hand clears the body by 70.2 / 71.4 mm (open / closed) on the figure and 72.6 / 72.2 mm on B4; B1, B2, B3 and B5 were not re-run
- note: older study previews in `assets/previews/` (for example `pechand-pinch.png`, `pechand-palm-arch.png`, `pechand-wrist-hinge.png`) still show the thumb of their time; they record earlier versions and are not re-rendered

## [0.60.0] - 2026-12-04

### 2026-12-04
#### Reference prototype – Thumb (Phoenix principle)
- update: the thumb of `openscad/pechand.scad` follows the principle of the e-NABLE Phoenix Hand thumb with PEC HAND's own values: one fixed base pin whose axis lies in the palm plane (`thumb_opposition` 0, was 26), low on the radial side near the wrist (`thumb_pos_x` 39, was 60; `thumb_pos_z` −10.5, was −4; `thumb_standoff` 13, was 9), turned by `thumb_abduction` −160° (was 30) and tilted below the palm by `thumb_pitch` 37.5° (was 30); the open thumb hangs below the palm with its tip joint at 50° (`thumb_ip_rest_flex`, was 15) and closes 15° and 17° (`thumb_mcp_flex_max`, `thumb_ip_flex_max`, were 45 and 50)
- update: the Customizer ranges of the thumb parameters are wider; the two asserts that kept the thumb base on the knuckle block are replaced by asserts that keep it between the wrist lug and the index knuckle, keep its base lug outside the palm wall (`thumb_standoff` ≥ thumb knuckle radius + 2) and bound its height, angles and joint travel; with `auto_fit` `thumb_pos_x` is only scaled with the palm length
- new: the thumb tendon leaves the base joint through the lug and climbs the outside of the radial palm wall in a rib (`thumb_rib()`, `thumb_route()`, `thumb_rib_wall` 1.6 mm) to the dorsal run, so it does not cross the limb room; the visual aids draw the same route
- update: with `drive = "servo"` the thumb step of the drum keeps its 3 mm minimum (`drum_rt_min`): the thumb now needs 2.8 mm of tendon (was 8.3), and the extra pull is taken up as slack at the knot
- update: the grip echo says "pads closest" when the thumb and index pads do not meet
- update: in the shoulder variant `shoulder_cap_depth` is 147 mm (was 130): the hanging thumb is the most medial point of the arm and lies 16.7 mm further towards the trunk, so the arm hangs about 51 mm off the chest (was 34) and the cap is deeper to stay flush with the upper-arm shell; the cap is 113 × 180 × 147 mm and 160 cm³
- update: `docs/pechand-reference.md` (thumb, travel table, parameter table, limitations, checks), `docs/pechand-variants.md` (shoulder cap), `docs/pechand-electronics.md` (pinch grips), `docs/third-party.md` (Phoenix thumb principle, no numbers copied), `TODO.md`; new preview `assets/previews/pechand-thumb.png`
- note: the values come from a search against a geometric grasp model (upright glasses of 55, 65 and 75 mm, forearm level to 30° down): the thumb meets all three glasses with the forearm level and 10° down and none at 20° or 30°; 60–82 % of thumbs varied by ±1 mm and ±2° keep each of those cases; the 0.59 thumb met none of the twelve cases
- note: pinch is given up: thumb and index pads come closest at pose 0.94, 40 mm apart (they met at pose 0.8 before); the servo firmware's `pinch` and `pinch-t` grips no longer bring the two together with the default thumb; no thumb base near the wrist found in the search meets the glasses and also reaches the index
- note: the fit of the 147 mm shoulder cap against the five generated bodies was not redone, and the mass estimates are those of the 130 mm cap; the site and assembly images still show the 0.59 thumb, and `assets/previews/pechand-pinch.png` shows the old pinch
- note: digital checks: `tests/export_parts.sh` passes for right, left, `drive = "servo"`, elbow, humeral and shoulder (all parts watertight as one body, interference 0 mm³ at all five poses); the thumb is clear of the palm, palm plates, gauntlet, fingers and the limb room above the bed plane at all five poses

## [0.59.3] - 2026-12-03

### 2026-12-03
#### PEC HAND 2.1 – Thumb and grasp study
- new: two animations of the study copy, `assets/studies/thumb-grasp/22-thumb-section.mp4` (sections across the saddle axis through the palm tab and the fork pin, then in the thumb's flexion plane with the tendon) and `23-assembly-motion.mp4` (the parts put together one by one, then the hand closing and opening with wrist flexion), linked from `docs/pechand-v2-thumb-grasp.md`
- new: `v2.html` ends with a section "In progress for 2.1" (`#thumb`, in the navigation) that summarises the thumb study from its document and shows the two animations
- fix: in `openscad/studies/pechandv2-thumb-cmc.scad` the visual aids draw the thumb base pin turning with the saddle and draw the fork pin; the parts are unchanged
- update: `tmp/` is git-ignored: local working files of the studies (scripts, meshes, images) live there

## [0.59.2] - 2026-12-03

### 2026-12-03
#### PEC HAND 2.1 – Thumb and grasp study
- new: in `openscad/studies/pechandv2-thumb-cmc.scad`, a route for the thumb tendon: a bore in `thumb_saddle` rising from the palmar side of the thumb's base joint to the top of the saddle (`tt_exit_z`), an open span of about 21 mm to a guide on the radial wall of the palm, a rib up the wall (`tt_path`, `tt_rib_wall`) and a run along the back (`tt_dors_x`, `tt_dors_v`) to the outer fairlead slot; the thumb tendon no longer crosses the palm cavity; the span shortens 2.6 mm over the saddle turn, so the one tendon also turns the saddle; asserts for each new parameter
- new: a print orientation for `thumb_saddle`: upside down, its top on the bed (`saddle_bed_n`), with a 0.8 mm cut for the bed face (`saddle_bed_cut`, about 182 mm²); about 180 mm² still overhang more than 45°
- new: part `thumb_fork_pin`, a 10.4 mm snap pin through both saddle cheeks and the palm tab, its head and barbs in counterbores in the cheek faces; asserts for the cheek left under the counterbores and for the bearing round them
- update: the saddle bearing is Ø10 mm (`cmc_hub_d`, was 12) so the tendon bore stays clear of the tab slot; the tab slot is one extruded 2D sweep (`cmc_tab_slot()`), which leaves no zero-thickness sheets
- update: in the study copy the graded rest cascade is off (`mcp_rest_ulnar_extra` 0, `pip_rest_extra` all 0): with it the open little finger lay inside the 75 mm glass with the forearm 30° down; now all five digits touch the glass in all 12 cases; the index rest, and so the pinch pair, is unchanged
- update: `docs/pechand-v2-thumb-grasp.md`: the tendon route, the bed face, the fork pin, the new contact table, the MuJoCo results with the current thumb and the open items; image `assets/studies/thumb-grasp/21-thumb-tendon-route.png`
- note: a MuJoCo rerun with the current thumb (2.6 mm saddle arm instead of the assumed 4 mm) and friction PLA 0.3 / TPU 0.6 holds the 55 mm glass from 61 N on the cord level, 95 N at 10° and 192 N at 20°, the 65 mm glass from 145 N level and 92 N at 10°, and the 75 mm glass from 266 N at 20°; the other cases are not held up to 400 N
- note: digital checks of the study copy: `PECHAND_SCAD=openscad/studies/pechandv2-thumb-cmc.scad tests/export_parts.sh -D 'joint_type="pin"'` passes (32 parts watertight as one body each, interference 0 mm³ at all five poses, documents 0 problems); `thumb_saddle`, `thumb_fork_pin` and the three bars, exported separately, are watertight as one body each with their bed face at Z = 0; the 15 part pairs, the thumb tendon span against palm, saddle, thumb and gauntlet, and the rib against the gauntlet are clear at 11 poses from 0 to 1; the saddle is 0 mm³ in the palm cavity, the palm 163 mm³ (unchanged skins), the thumb only at pose 0.8–1 (at most 13 mm³)

## [0.59.1] - 2026-12-03

### 2026-12-03
#### PEC HAND 2.1 – Thumb and grasp study
- new: `docs/pechand-v2-thumb-grasp.md`, a design study for the thumb of 2.1 (2.0 keeps its current thumb), built from a user task (an upright glass of 55, 65 or 75 mm on a table, thumb-up approach, forearm level to 30° down; grasp ranks above pinch), with the study images `assets/studies/thumb-grasp/00`–`20`
- new: `openscad/studies/pechandv2-thumb-cmc.scad`, a copy of `pechandv2.scad` for the study: the thumb (still 36 + 32 mm) on a part `thumb_saddle` that turns 17.3° about an oblique axis (`cmc_*`, with asserts); the saddle is a fork whose two cheeks (`cmc_cheek_t`) turn round a 4 mm palm tab outside the shell (`cmc_tab_t`, `cmc_tab_ang`, `cmc_tab_len`), as the e-NABLE thumbs are held, the tab trimmed at the palm bed plane and the cavity cut from it, the saddle cut by the cavity as it sees it along its turn; the palm has the swept room for the saddle and the thumb; `pechandv2.scad` itself is unchanged
- new: in the study copy, a whiffletree replaces the five tensioner sliders (`act_tree`, parts `act_bar_s`, `act_bar_c`, `act_bar_r`): plates with the cords knotted in holes, thumb 1/2 and each finger 1/8 of the cord force, the thumb in the outer tendon slot (`fl_slot`); the tensioner block is 55 mm long (`act_len`, was 42); the study copy defaults to pin joints, as the saddle is built for them only
- update: the thumb motion was searched again with the bearing outside the room of the residual hand: the first saddle and its boss lay up to 12 mm inside the palm cavity (about 1900 mm³ of it near the thumb base), which the part-to-part interference view does not show; the search adds limits on the bearing (out of the cavity, clear of the wrist arm, within 9 mm of the palm shell, 14.5–24 mm from the thumb base) and on the thumb's clearance to the cavity; the thumb base is now 12.0 mm from the wrist axis at −26.9 mm, axis 114.4° / 23.5°, base and tip joints 37.2° / 32.3°
- note: digital checks of the study copy: palm, gauntlet, `act_cover`, the three bars and the saddle each watertight as one body; the model's interference view 0 mm³ at poses 0, 0.5 and 1 (first saddle); 15 saddle, thumb, finger, palm, gauntlet and plate pairs 0 mm³ at 11 poses from 0 to 1; the saddle 0 mm³ in the cavity at the same poses, the palm's overlap with the cavity near the thumb the same as the unchanged palm (163 mm³ of skins), the thumb in the cavity only at pose 0.8–1 (at most 13 mm³); with the real meshes and one rigid drive the little finger touches the glass first in every case, and with adaptive closing all five digits touch the glass in 11 of 12 cases, for the first and the current thumb
- note: a MuJoCo grip simulation (capsule digits, assumed friction, no elastics; first thumb solution) finds the cord force needed to hold the glass: about 75 N for the 55 mm glass, and 100–150 N for 65 and 75 mm after about 2 cm of slip; the tendon moment arms (about 5 mm) limit the grip force; the next step is a counter-cord across the wrist below its axis, which at 5 mm below the axis gives a gain of about 1.25 at the start of wrist flexion and 1.5 at 25°, with the empty hand closing at 47° of the 48°; the thumb tendon path to the saddle, a bed face for the saddle (it reaches 12 mm below the palm bed plane) and the 75 mm glass at 30° are open

## [0.59.0] - 2026-12-02

### 2026-12-02
#### PEC HAND 2.0 – Tensioner block, palm height, palmar heel and nails
- new: a nail on the back of every fingertip and of the thumb tip: the outline of a nail plate drawn as a groove 0.6 mm wide (`nail_line`) and 0.4 mm deep (`nail_depth`, 0 = no nail), from 60 % of the distal length (`nail_s0`) to the fingertip, `nail_w` (0.66) of the fingertip width, rounded at the cuticle, its sides following the tip round, the tip itself the free edge (no groove across the nail); it lies on the top of the part as printed, so it needs no support; asserts for its range and for two walls left over the pulp pocket under it
- update: the tensioner block on the gauntlet (`pechandv2.scad`) is no longer a box with flat sloped sides on the shell but one rounded body (`act_block_body()`, a loft of sections): its top is arched across with the radius of the palm's dorsal arch (`act_arch_r`, from `palm_crown`), and from a rounded shoulder at the edge of the lid guides each side comes down to the shell in a smooth S-curve (level at the top, tangent to the shell at the foot, `act_b()`) that ends 1 mm inside the shell's widest line (`act_side_gap`); the rear comes down the same way over 18 mm (`act_rear`), and the front ramp over its whole length to the distal rim (`act_front`), with the five tendon slots cut through it from the block face; the block reads as a fuller forearm instead of a box on it; channels, sliders, lid guides, adjuster holes and the tendon exits are unchanged; the parameters of the old block shape (`act_flare`, `act_foot`, `act_tail`, `ramp_w`, `rib_round`, the ramp ribs) are gone; the gauntlet grows from 80.8 to 90.4 cm³ (about +12 g in PETG), 53.9 mm high on the bed
- update: `act_cover` follows the arch on top and, having no flat face left on top, prints standing on its proximal end (2.3 × 44.2 × 38.8 mm)
- update: lower, nearly flat palm: `palm_crown` 5 → 1 mm and `palm_dorsal_t` 4.6 → 4.4 mm (the least the dorsal tendon runs allow), about 3.5 mm less at the centre line of the back; the limb cavity keeps its width and its height (its top follows the facet, not the crown), so the residual hand goes in as before; the block arch, which takes the palm's radius, rises 0.4 mm; the palm stands 51.2 mm on the bed (was 54.7) and, with the sloped underside under the knuckles, is 89.7 cm³ (was 102.1)
- update: the palmar heel: the extra depth under the plates (`palm_deep`, 10.4 mm) now rises in a straight slope to `z_cut` at the proximal rim (`palm_x0`), so the underside has no step at the rim (`heel_ang`, 43.4° at the defaults); `palm_cover_start` 12 → 18 mm, and its least value is `palm_x0 + palm_deep` (slope at most 45°); the removable `palm_cover` is 23.6 mm long instead of 29.6 mm, with 11 ventilation holes instead of 18
- fix: under the knuckles the palm's underside no longer ends in a vertical wall at the knuckle trim with the chins' 45° chamfer above it: what lies under the chamfer line is now cut from the palm too (`chin_under2d()`), so the underside rises in one 45° slope from the bed plane to the knuckle stop faces, as the chins' comment already intended ("no ledge"); the stop faces and the plates are unchanged
- new: asserts for the block arch (crown 0–3 mm), for room for the side curves on the shell and the rear curve within the adjuster access, and for the lid thickness under the arch
- update: the grip image (`pechand-grip.jpg`) is off the `v2.html` gallery: from the camera the can stood beside the closed fingers instead of inside the hand; it is to be redone
- note: checked with the final model: `PECHAND_SCAD=openscad/pechandv2.scad tests/export_parts.sh -D 'joint_type="pin"'` for right, left, elbow and servo drive: every part watertight as one body, 0 mm³ interference at all five poses, `check_docs` 0 problems; with the default `joint_type = "flex"`: palm, plates, gauntlet, lid and the five distal parts watertight as one body each, interference 0 mm³ at poses 0 and 0.5, and at pose 1 only the thumb and index pads (1160.8 mm³, the same as before this change: that pair meets by design and is checked up to pose 0.5); with `flex` the script itself stops at `index_pin`, which the covered joints do not have
- update: 2.0 images rendered again from the final model: the nine assembly images (`assets/assembly/pechand-v2-wrist-*.png`), the page images and both animations in `assets/site/v2/` (hero, dorsal, radial, half, close-up, finger, palmar, `v2-hand.mp4`, `v2-hand-palmar.mp4`), the two images on a person (`person-wrist-front.jpg`, `person-wrist-close.jpg`) and the marketing hero (`assets/site/marketing/pechand-hero.jpg`)
- update: `tools/render/marketing.py`: the grip planner also weighs the gap between the can and the palm plates, so that the can lies in the palm, and logs it; the grip camera looks from the thumb side and a little above (`GRIP_RADIAL`)
- note: the marketing table, close-up and grip images are being rendered again and are not in this version: `pechand-table.jpg` and `pechand-macro.jpg` still show the 0.58.0 hand, and the grip image stays off the page; `pechand.scad` is unchanged

## [0.58.0] - 2026-12-02

### 2026-12-02
#### Wrist variant – Servo pod tendon comb
- new: part `tendon_comb` (`drive = "servo"`), a printed comb in the distal nose of the pod with one slot per tendon, 1.2 mm wide and open at the top, at the height where the tendon leaves the top of its drum step (the thumb's slot lower), in the order the tendons have at the palm so they do not cross over the wrist; the distal edge of each slot floor is rounded (2 mm); 10 × 41.1 × 10.9 mm, prints on its plate without support
- update: `servo_tray` has a 1.7 mm recess in its distal nose for the comb's plate, under the split plane; the distal cover screw passes through the plate; the slots of `servo_cover` close over the comb with 0.2 mm clearance and widen for five tendons with one servo (`cw_i()`); with two servos the cover's geometry is unchanged
- update: the comb's slots follow the drums, so the comb differs between a right and a left hand (the pod does not); derived sizes `cb_*` with an assert (slot floors above the split plane, slots above the tendon, plate past the screw, cover slots clear of the screw head, recess clear of the board groove)
- update: assembly step 3 in `docs/pechand-electronics.md`: the comb goes into its recess and each tendon is laid into its slot before it is knotted to the drum; the tendon aids, the assembled, interference and print-layout views and `tests/export_parts.sh` include the comb; study image `assets/previews/pechand-tendon-comb.png`
- fix: `tests/export_parts.sh` no longer stops under `set -e` when the model has no `tendon_comb`
- note: export, mesh and interference pass for the default hand and the servo pod (right, left, one servo), 0 mm³ at all five poses; straight tendon lines from the palm over the comb to the drums meet neither the pod nor the servos, board and cell at pose 0, 0.5 and 1; default exports byte-identical
- note: the Blender images of the pod do not show the comb yet; the 2.0 model (`pechandv2.scad`) still has the earlier pod without the comb and the button cap

#### PEC HAND 2.0 – Gallery
- update: the four marketing images in `assets/site/marketing/` are rendered again from the 0.57.0 wrist scene: hero lying on its side, the hand resting at the counter, close-up, and a new grip image holding a plain 250 ml can at pose 0.60 (pads 1.2–4.6 mm off its surface in the meshes, no part meeting it); `v2.html` and `docs/pechand-v2.md` show the grip image again
- update: `tools/render/marketing.py` has a grasp search over poses and two can sizes, a can model, strap ends folded back, new hero and table poses and fainter layer lines on domed tips

## [0.57.0] - 2026-12-02

### 2026-12-02
#### Firmware – Button
- new: `BUTTON_MODE` in `config.h` selects `BUTTON_MODE_PROPORTIONAL` (default), `BUTTON_MODE_TOGGLE` or `BUTTON_MODE_HOLD`; it replaces `BUTTON_TOGGLE`
- new: in the proportional mode a hold of `HOLD_START_MS` (450 ms) or more closes the current grip at `HOLD_CLOSE_RATE` (0.67 of its travel per second) while held, and the hand stays where the button is released; a short press opens the hand
- update: in the proportional mode a short press with the hand fully open and the servos still selects the next grip, in place of the long press; taps (lock, battery readout), the lock and the LED feedback are unchanged
- note: ATtiny3224 build 8,962 B flash / 235 B RAM (button, proportional), 9,277 / 227 (wrist), 9,349 / 232 (EMG); XIAO ESP32-S3 and C3 build without warnings; a PC simulation passed 19 proportional and 3 toggle cases
- note: the hold mode cannot select a grip (the hand is already closing when the long press is reached), as before

#### Wrist variant – Servo pod button cap
- new: part `button_cap`, a printed cap in the bore of the guard ring of `servo_cover`, top 0.5 mm above the roof and following it, held in by a 14 mm flange under the roof, with a pocket over the switch's actuator; prints flange-down without support
- new: parameters `button_travel`, `button_cap_gap` (radial, per side), `button_cap_proud`, `button_cap_lip`, `button_cap_travel`, with asserts
- update: `servo_cover` holds the switch under a 0.8 mm ledge that stops the cap after 0.5 mm; the guard bore runs through the roof; the button moved to x = 2.9 mm, y = −1.25 mm, clear of the main switch and the wire channel (the board is unchanged: the button is wired to header J5)
- update: `tests/export_parts.sh`, the print layout, the interference view and the render scene include `button_cap`; design study in `assets/previews/pechand-button-cap.png`; `docs/pechand-electronics.md` has a gestures table
- note: the Blender images of the pod still show the button without the cap; the shoulder variant's button has no cap

#### PEC HAND 2.0 – Wrist and gauntlet (`openscad/pechandv2.scad`)
- update: sunk wrist hinge: the palm lugs lie at the palm wall line (`y_lug0` = `wrist_width`/2 + `pad_t`) inside the gauntlet arms, so the palm needs no flare and is 72 mm wide at the wrist instead of 84 mm; the same swap applies between the palm and the forearm part in the elbow, transhumeral and shoulder variants
- update: the wrist pin goes in from inside the palm: its head is sunk in the lug's inner face and its barbs sit in a counterbore in the arm's outer face; lug, arm, pin sizes and bearing lengths are unchanged; the palm's arm pockets become bands outside the lugs (`arm_bands()`)
- update: slimmer gauntlet: `brim_flare` 0 (was 2), tensioner foot `act_flare` 3 mm (was 8) and tail `act_tail` 8 mm (was 14); new `gauntlet_strap_w` × `gauntlet_strap_t` (16 × 3 mm, for 16 mm hook-and-loop webbing) for the gauntlet's strap slots, with an assert; the palmar strap, the forearm part, the shoulder cap and the cable hanger keep `strap_w` × `strap_t` (20 × 3.5 mm)
- note: the printed wrist pin and the 84 mm hinge over the arms stay (per side: liner 3 mm, lug 3.9 mm, gap 0.5 mm, arm 5.4 mm); a metal dowel pin (about 77 mm) was considered and not chosen; the moving arm is now 7.5 mm from the residual hand (was 3.0 mm); tendon travel, wrist flexion needed (38.0° of 48°) and the 64 mm donning gap are unchanged
- note: export, mesh and interference pass for the 12 configurations; against 0.56 only palm, palm_cover, gauntlet, palm_plate (small hands), forearm (elbow, humeral, shoulder), servo_tray and shoulder_cap differ
- new: `docs/pechand-v2-tests.md`, a bench ergonomic test protocol for the wrist and gauntlet (no results), linked from `docs/pechand-v2.md`; the 2.0 assembly guide's step 3 and its images follow the new hinge; `tools/render/scene_v2_wrist.scad` draws the wrist pins from inside the palm

#### PEC HAND 2.0 – Gallery
- new: `tools/render/marketing.py`, photographic-style renders with CC0 HDRI lighting, fabric and wood textures and MakeHuman skin and clothes (listed in `docs/third-party.md`); `v2.html` shows three of them in a gallery (`assets/site/marketing/`): the device at a kitchen counter, a studio shot and a close-up of the fingers
- note: these renders predate the new wrist; they are rendered again

## [0.56.1] - 2026-12-02

### 2026-12-02
#### Release – STL files
- new: release v0.56.0 with one STL zip per configuration (wrist 32 parts, wrist with servo pod 33, elbow 33, transhumeral 33, shoulder 36) of the released model 0.55.0 with the deeper palm and the two TPU plates; every configuration passed `tests/export_parts.sh` before packing
- update: the "Files" table of `index.html` (`tools/site/files_table.py`), `shoulder.html` and `docs/pechand-electronics.md` link the v0.56.0 STL zips; the board files stay in release v0.52.0

## [0.56.0] - 2026-12-02

### 2026-12-02
#### PEC HAND 2.0 – Palm plates (`openscad/pechandv2.scad`)
- update: the palm is `palm_deep` (10.4 mm) deeper than `z_cut` from `deep_x1` (12 mm), fading out at 45° towards the wrist; `palm_ring_o` and `palm_ring_c` stretch their lower half by `deep(x)` with the 2.0 knuckle-line warp, wrist flare and `palm_bed_drop` clamp kept; `palm_bed_cut()` replaces the flat bed cuts and `chin_drop` reaches `z_pb`
- update: the one-piece TPU cover of 0.54.0 is replaced by the two flat TPU plates of 0.55: a removable, ventilated `palm_cover` over the residual palm (seat, 0.8 mm lip, crossbars; 18 Ø3 holes) and a glued `palm_plate` over the pocket (new part, 3 × 1.6 mm glue land); both keep 3.00 mm from the assumed residual palm, and the 2.0 tendon windows stay under `palm_plate`
- update: the closed fingertips are checked against the plates (`cover_tip_gap()`, assert ≥ 0.5 mm): 1.20 / 3.30 / 2.37 / 0.86 mm at pose 1 with `little_mcp_flex_cut` 4°
- note: export, mesh and interference pass for right, left, elbow, humeral, servo, shoulder, small and large hands, `joint_type = "pin"` and `flex_elastic`; parts other than `palm`, `palm_cover` and `palm_plate` are byte-identical to 0.54.0

#### PEC HAND 2.0 – Assembly guide
- new: `docs/pechand-v2-assembly.md`, the 2.0 assembly guide: strip fit test, strips into the joints, base joints on the palm stubs, tendons through the drums, the two palm plates, pulp pads, the optional hidden elastic, elastic caps for pin joints, parts and printing differences; steps shared with 1.x link to `docs/pechand-assembly.md`
- new: step images `assets/assembly/pechand-v2-wrist-01-finger.png` … `-09-done.png`
- update: `tools/render/scene_v2_wrist.scad` places `palm_cover` at `z_pb` and adds `palm_plate`, which `tools/render/export_scene.sh --v2-wrist` exports; `tools/render/render.py` reads the carriage frame only for carriage parts, so its `build` mode works on 2.0 scenes

#### PEC HAND 2.0 – Page
- update: `v2.html` and `docs/pechand-v2.md`: images and videos rendered again with the palm plates, the palm phase marked done, a link to the assembly guide; `README.md` names the guide in the document map

## [0.55.1] - 2026-12-02

### 2026-12-02
#### Renders – Deeper palm
- update: the assembly images of the wrist, elbow, transhumeral and shoulder variants, the open and closed stills and GIFs of the four variants and their site copies are rendered again with the deeper palm, the removable `palm_cover` and the glued `palm_plate`
- note: all eight configurations of `tests/export_parts.sh` pass on 0.55.0 (interference 0 mm³); parts other than `palm`, `palm_cover` and `palm_plate` are byte-identical to the 0.53 build; the shoulder detail views still show the earlier palm

#### PEC HAND 2.0 – Page
- update: `v2.html` and `docs/pechand-v2.md` show new renders of the current 2.0 hand (hero, back and thumb-side comparisons, finger close-up, half-closed comparison), a new palm-side view (`palmar.jpg`) and two looping videos of the hand opening and closing (`v2-hand.mp4`, `v2-hand-palmar.mp4`); the captions no longer call them design study renders
- update: the palm phase of 2.0 names the next step, the 0.55 deeper palm with two flat TPU plates

#### Repository
- update: `.gitignore` ignores `exports/` (scratch exports and renders; a release file is added with `git add -f`)

## [0.55.0] - 2026-12-01T14:35+00:00

- update: Deepen the reference palm by 10.4 mm and close it with a removable ventilated TPU cover and a bonded distal plate.
- update: Export both plates and show their assembly on the project and shoulder pages. Refresh the shoulder exploded view and the three shoulder illustrations on a generated male figure.
- fix: Wrap page navigation and keep model details within the mobile viewport.
- fix: Identify the v0.52.0 STL downloads and link the faceted FreeCAD and STEP files to v0.43.1. Distinguish the reference source from the 2.0 design study.
- update: Add the forearm gauntlet and extend the palm geometry and checks in the experimental FreeCAD port of the 0.52 wrist design.
- new: Export the 2.0 wrist scene from tracked sources and add the Blender studio render script.

## [0.54.1] - 2026-12-01

### 2026-12-01
#### Renders – People
- update: `tools/render/person.py` and `tools/render/person_wrist.py` build a male body by default (MPFB macro gender = 1, the other macros at their defaults, 1700 mm); `MACRO` overrides apply on top
- fix: the garments get a Weld modifier before the subdivision and Solidify without even offset, and `person_wrist.py` keeps small islands of removed faces, so the shirt shows no spikes, slits or holes on the male mesh
- update: `pechand-wrist-person-front.png` and `pechand-wrist-person-close.png` and their web copies show PEC HAND 2.0 on the male body; the gauntlet's inner faces stay 3.0–13.3 mm from its skin (median 8.0 mm, none inside it), the side walls about 9 mm
- note: the shoulder person images are still those of the earlier body; they are rendered again in a later change

#### PEC HAND 2.0 – Page
- update: `v2.html` no longer captions the person images as renders; `docs/pechand-v2.md` states the gauntlet-to-skin numbers on the male body

## [0.54.0] - 2026-12-01

### 2026-12-01
#### Wrist variant – Palm cover shape and colour
- update: the outer face of `palm_cover` carries the palm skin on below the bed plane until it turns flatter than `cover_draft` (slope 1.1, 47.7°) and then runs straight down that tangent to the flat bottom, instead of a section stretched to meet a 68 mm wide bottom at 63°; the default flat bottom is 62 mm wide and the cover 15.9 cm³ (was 22.3 cm³)
- new: over the last 7.8 mm before its distal end the bottom of `palm_cover` rises at 45° along the palm (`cover_depth`, `cover_x_end`, `cover_ramp_x`), so the cover tapers into the knuckle block; an assert keeps the rise clear of the limb cavity
- update: `palm_cover` is drawn in a skin tone (`palm_cover_col`, `tpu_skin` in `tools/render/render.py` and `tools/render/person.py`) instead of dark grey
- fix: the reference no longer states a level overhang at the top of the skirt groove (the rib-and-groove retention has 45° flanks there)
- update: assembly images, stills, GIFs, the shoulder exploded view, the previews and the site copies are rendered again
- note: the cover still stands 10.4 mm below the palm; a deeper palm with a flat, flush TPU plate is the next change; the person and mannequin renders and the shoulder detail views still show the earlier palm

#### PEC HAND 2.0 – Rounder finger underside (`openscad/pechandv2.scad`)
- update: the palmar half of the digit sections (`dring()`, `dring_hw()`, new arguments `zf` and `fw`) ends just under the print flat with a straight bottom and elliptical corners (`finger_flat_exp` 2.0) that run tangentially into it, so the flat blends into the sides instead of meeting them at an edge; it applies to both phalanges (pin and flex), the pin knuckle crown, the flex distal envelope and palm stub, the flex strip-room rule and the pulp pocket
- new: `finger_flat_w` (0.25) sets the straight bottom on the proximal phalanges and the joints; `finger_flat_w_pad` (0.45) widens it on the distal phalanx towards the tendon tie bar (`dist_fw()`), which keeps the pad bond area and the tie-bar pocket walls; `finger_flat_min` (4 mm) is asserted along the proximal phalanx and under the pad
- note: the proximal flats narrow from 9.7–12.3 to 5.9–7.2 mm and the distal ones from 7.1–9.0 to 4.9–6.0 mm; pad bond areas are 70.6–114.9 mm² (little finger of the small hand 68.3 mm², limit 60); the flex strip room (1.59 mm, 1.41 mm small, for a 1.4 mm strip) limits further rounding

#### PEC HAND 2.0 – TPU palm cover (`openscad/pechandv2.scad`, in progress)
- update: `palm_cover` is the solid TPU part of 1.x, its sections, rib and skirt following the arch drop of `palm_warp`; its distal edge follows the swept knuckle line and runs under the knuckle block to `cover_end_gap` (7 mm behind the knuckle shoulders), rising at 45° to a `cover_edge_t` (0.8 mm) edge; the heel is bevelled to the same edge; 24 Ø3 ventilation holes over the residual palm; clearance to the residual palm 3.00 mm
- update: `palm_pad` is removed with `pad_t_tpu`, `pad_margin` and `pad_corner`; the interference view checks the cover against the digits, the gauntlet and the forearm part
- update: the little finger closes slightly less so that its fingertip clears the cover at pose 1 (0.86 mm); tendon travel of the little finger 12.5 mm
- note: the cover shape follows the 1.x change to a deeper palm with a flat plate

#### PEC HAND 2.0 – Page and document
- update: `docs/pechand-v2.md` and `v2.html` describe the rounder finger underside and the palm cover phase, and show two renders of PEC HAND 2.0 on a generated person (`tools/render/person_wrist.py`, new: wrist variant on an MPFB figure with the right hand absent at the wrist, device placed by the model's frames, gauntlet-to-skin distances reported)

#### Pages – Contact
- new: `index.html`, `shoulder.html`, `v2.html` and `README.md` have a contact section: GitHub issues for public questions and hello@handfab.pedrocandeias.net for private ones

## [0.53.0] - 2026-11-30

### 2026-11-30
#### Wrist variant – Palm cover in TPU
- update: `palm_cover` is one solid TPU 95A part instead of the PETG honeycomb plate: it lies below the palm's bed plane, its inner face is the limb cavity and lightening pocket carried on below it (it keeps `pad_t` from the assumed residual palm), and its outer face is the palm skin carried on to a flat bottom `palm_cover_t` (2.4 mm) below the cavity, 10.4 mm below the bed plane
- new: the cover's skirt (`cover_skirt_h` 4 mm) snaps over a 45°-flanked rib (`cover_rib_d` 1 mm, `cover_rib_z`) added to the outside of both palm side walls; the rim bears on the palm's bed face
- new: 26 Ø3 mm ventilation holes over the residual palm only (`cover_hole_d`, `cover_hole_pitch`, `cover_hole_margin`), with asserts for diameter, web and margin
- update: the cover prints outer face down without support and moves to the flexible plate of the print layout; the cover and the rib are cut by the hull of the thumb's closing sweep
- update: the palm loses the cover seat, lip and crossbar (nothing reaches into the limb cavity), gains the rib, and is trimmed to the skirt's skin surface along the cover; the palmar strap slots are omitted where the cover lies under them (`palm_strap_x`)
- fix: the default cover no longer lies inside the assumed residual palm (the old plate overlapped it by 1.35 cm³, up to 7 mm deep); the clearance is now 3.00 mm for the default, small and large hands
- update: `palm_pad` is removed (part list, print layout, colours, interference, `tests/export_parts.sh`, render scene, exploded legend); the wrist variant has 31 parts, elbow and transhumeral 32, shoulder 35; the interference view checks the cover against the digits, the gauntlet and the forearm part
- update: `docs/pechand-reference.md`, `docs/pechand-assembly.md` (donning with the cover off), `docs/pechand-variants.md`, `README.md`, `TODO.md`, `index.html`, `shoulder.html`; assembly images, stills, GIFs, the shoulder exploded view, previews and site copies are rendered again
- note: whether the rib holds the wrist-flexion reaction of the residual palm (the palmar strap used to carry it), the snap force, the proximal edge against the skin and the mass are bench-test items; `palm_cover_start = 0` keeps the strap and covers the pocket only
- note: the STL zips of the release `v0.52.0` and the parametric FreeCAD port's palm, palm cover and palm pad predate this change; the port is redone at the end of PEC HAND 2.0

#### PEC HAND 2.0 – Covered joints (`openscad/pechandv2.scad`, in development)
- new: `joint_type` (`"flex"`, the default, or `"pin"`): covered flexure joints at the finger middle and base joints and the thumb joints; each has a drum on the proximal part and a socket on the distal part whose hood carries the skin over the joint, and two TPU strips (`flex_strip`, 20 per hand) beside the drum; the pins, knuckle rods, ears, tongues and dorsal cords go, and the finger base joints become stubs on the palm
- new: parameters `flex_*` (Customizer section 13), with asserts for strip room, walls, drum sector, slots, tendon and cord tunnel; the strip width, drum radii and proximal clamp are derived with stated rules and minimums so the little finger and small hands fit
- new: `flex_elastic` (default off): an elastic cord in closed tunnels under the hoods
- update: `flex_coupon_prox` and `flex_coupon_dist` are a crop of the hand's real index middle joint; the other `fxc_*` parameters are removed
- update: the GUI preview wraps the flex parts in `render()` (`pv()`, preview only), so every view previews again (it aborted past 100,000 CSG elements)
- note: `joint_type = "pin"` exports parts byte-identical to 0.52.0; with `"flex"` export, mesh and interference pass (strips included) for right, left, elbow, humeral, servo drive, shoulder, small and large hands and with `flex_elastic`; the strips clear both parts at nine poses, the insertion paths and both stops were checked
- note: tendon travel falls from 17.1 to 15.8 mm at the index; the estimated return moment of the strips (0.13–0.39 N·mm at the extension stop, TPU modulus assumed) is likely below a phalanx's own weight, so reopening the hand is the first bench question
- note: the TPU palm cover of 1.x is not in `pechandv2.scad` yet

#### PEC HAND 2.0 – Page
- update: `docs/pechand-v2.md` and `v2.html` describe the covered joints and the test coupon, with images of the coupon (open, flexed, assembly, section, strip card, bed) and of the hand and finger with covered joints

## [0.52.3] - 2026-11-30

### 2026-11-30
#### Wrist variant – Servo pod USB-C port for one-handed use
- update: the pod's USB-C port moves from the proximal nose to the top of `servo_cover`: a vertical-mount USB-C breakout (`usb_vert_size`, SparkFun BOB-23055 listed size assumed) lies on two rails of `servo_tray` and is held by the rims of a tower under the roof, its receptacle facing up into a port sized for the plug's overmold (`usb_plug_size` + 0.4 mm per side) with a 45° lead-in (`usb_lead`), so that the plug can be found by feel and pushed in against the table or the forearm with one hand
- new: parameters `usb_vert_size`, `usb_plug_size` and `usb_lead`, with an assert for the breakout, the lead-in and the tower's place between the muscle-sensor exit, the cell and the proximal servo; `pod_zt` rises only if the receptacle and lead-in would not fit under the roof (unchanged at the defaults)
- update: the electronics board and J7 are unchanged; the breakout is joined by four leads of about 80 mm; `pcb_parts_aid` takes a `usb` flag (the shoulder variant keeps the breakout on the board) and `tools/render/scene_export.scad` draws the four USB leads
- update: `docs/pechand-reference.md` and `TODO.md` follow; the pod images in `assets/electronics/` and `assets/site/pod-*.jpg` are rendered again
- fix: `docs/pechand-electronics.md` (published in 0.52.2 ahead of the model) now matches the committed model
- note: the old end opening, `usb_cut` (now `led_cut`) and the breakout terms in `pod_yp` are removed; base 74.6 cm³, cover 46.2 cm³; export, mesh and interference pass for right and left, each input and one servo; body-powered exports are byte-identical
- note: the zip `pechand-0.52.0-stl-wrist-servo.zip` of the release `v0.52.0` is replaced by one exported from this version

## [0.52.2] - 2026-11-30

### 2026-11-30
#### PEC HAND 2.0 – Page and document
- new: `docs/pechand-v2.md` describes PEC HAND 2.0, in development in `openscad/pechandv2.scad`: what changes from 0.52, the phases (palm and posture, fingers, rounded segments and elastic caps done; covered joints in progress), the checks recorded and the known limits
- new: `v2.html` summarises it with the comparison renders (`assets/site/v2/`) and says that 2.0 is in development; `index.html` links to it from the opening section and the navigation; the README document map lists both

#### Documents – Electronics
- new: `docs/pechand-electronics.md` starts with "Files to download": the pod's STL zip, the board's PCB-maker and milling zips (attached to the release `v0.52.0`), the model, the KiCad project and the firmware

## [0.52.1] - 2026-11-30

### 2026-11-30
#### Downloads
- new: the release `v0.52.0` carries one zip of STL files per configuration (wrist, wrist with servo pod, elbow, humeral, shoulder with the closed upper arm: 36 parts), each with its `VERSION.txt`, and `openscad/pechand.scad`; each configuration passed `tests/export_parts.sh` before packing
- update: the "Files" table of `index.html` (`tools/site/files_table.py`) and `shoulder.html` point to that release

#### Transhumeral variant
- note: export, mesh and interference also pass at elbow angles 0°, 30°, 60° and 90° (33 parts each, interference 0 mm³ at all five poses); `docs/pechand-variants.md` section 7 records it, so it agrees with the reference

## [0.52.0] - 2026-11-30

### 2026-11-30
#### PEC HAND 2.0 – Fingers (`openscad/pechandv2.scad`, in development)
- update: the digit section is asymmetric (`dring()`): fuller on the palmar side (`finger_palmar_exp`), with a narrower and flatter back (`finger_dorsal_narrow`, `finger_exp` 3.0) and its widest line below the joint axis (`finger_widest_drop`)
- update: each phalanx is a rounded segment that swells between its joints (`finger_swell_h`, `finger_swell_w`), and the distal phalanx reads as two segments with a crease where its curl starts (`finger_crease`)
- new: the back of each distal phalanx curls towards the palm near the tip (`finger_tip_curl`); the palmar flat stays straight
- update: the fingertip pads are domed pulps with a rounded outline, recessed flush in a pocket of the distal phalanx (`pad_pocket`, `pad_dome`, `pad_bond_min`); the tie bar is raised by `pad_pocket`
- update: the hinge heel is trimmed to the proximal crown at rest and rounded (`heel_round`); the knuckle slot clearance is `joint_gap`; the middle-joint tongue follows the crown; an assert keeps the extension-stop face at least 2.5 mm high
- update: `finger_taper` is 0.68
- new: the ten elastic knot pockets (fingertips and palm) are closed by printed caps (part `elastic_cap`, `elastic_cap_t`, `elastic_cap_ledge`, `elastic_cap_fit`)
- new: a covered flexure-joint test coupon (parts `flex_coupon_prox`, `flex_coupon_dist`, `flex_strip_card`, parameters `fxc_*`): the index middle joint with TPU strips in slots, and a card of strips in four thicknesses to tune the fit on the bench
- note: the elastic cord over each joint stays visible: with the ear and tongue hinge a cover would stand about 1.55 mm above the skin or leave less than the minimum wall to the pin hole; hiding it needs a covered flexure joint
- note: the pinch, bore reach and tendon travel are those of the first 2.0 phase; the pads stand 0.6 mm proud at their centre; the flex coupon does not fit the index of an auto-fitted 70 × 78 mm palm
- note: checked with a copy of `tests/export_parts.sh` that adds the coupon and cap parts, for right, left, elbow, humeral, servo drive, shoulder and two `auto_fit` sizes: every part watertight and one body, interference 0 at all poses
- note: ideas from the Kwawu study (a fuller palmar side with a flatter back, a curled fingertip, a pad that reads as a pulp); no Kwawu geometry, code or dimensions

#### Electronics – Symbol libraries
- fix: the version stamp of the KiCad symbol libraries moves to an unused `pechand_version` symbol, so stamping no longer makes the symbols in the schematics differ from the library (`lib_symbol_mismatch`); both boards' ERC report 0 messages and both DRC sets with parity stay clean (`tools/electronics/board.py`, `board_xiao.py`)

## [0.51.1] - 2026-11-30

### 2026-11-30
#### Shoulder variant – Images and figures
- update: the mannequin images, the stills and animation, the person images and both fit maps show the closed shells; the lid renders in its own colour (`render.py`, `person.py`)
- update: the five-body figures in `docs/pechand-variants.md` and `shoulder.html`: with the arm hanging, the closed hand clears the body by 22–67 mm and by 118–129 mm at 90° of elbow flexion; the prosthetic fingertips end 10–160 mm above the natural ones (was 33–204 mm), because the upper arm is 45 mm longer
- update: `docs/pechand-electronics.md` section 8 describes the electronics in the shoulder variant's closed upper arm

#### PEC HAND 2.0 – Development file
- new: `openscad/pechandv2.scad`, PEC HAND 2.0 in development (the released model stays `openscad/pechand.scad`); first phase of a more natural-looking hand: defaults `palm_exp` 2.8, `palm_facet_depth` 5, `palm_crown` 5, `edge_round` 3, `palm_arch_angle` 4, `knuckle_sweep_angle` 5, `mcp_rest_flex` 15, `pip_rest_flex` 25, `thumb_ip_rest_flex` 20 and a re-tuned thumb (pads meet within 0.40 mm at pose 0.70); a graded rest cascade (`mcp_rest_ulnar_extra`, `pip_rest_extra`); a palm narrowest at the wrist whose distal edge follows the knuckle line (`palm_warp`); tendon windows under the palm cover and closed elastic grooves on the back; wrist pin heads sunk in counterbores (`wrist_head_seat`)
- note: checked with `PECHAND_SCAD=openscad/pechandv2.scad tests/export_parts.sh` for right, left, elbow, humeral, servo drive, shoulder (without the 0.51.0 closed upper arm, which v2 does not have yet) and two `auto_fit` sizes; the wrist pin bears on 2.6 mm of the palm lug instead of 4 mm; the FreeCAD port is redone at the end of 2.0
- new: `docs/third-party.md` records the Kwawu arm (Jacquin Buchanan) as the source of these ideas; no Kwawu geometry, code or dimensions were copied

#### Servo pod
- fix: the assert that the leads have room under the roof compares two values that are equal by construction; it now allows a rounding tolerance of 1e-6 mm, so a change elsewhere (for example a longer tendon travel) cannot trip it

## [0.51.0] - 2026-11-30

### 2026-11-30
#### Shoulder variant – Closed shells with the electronics in the upper arm
- new: the upper arm is a closed shell with a flat medial lid, `upper_cover` (new part; 36 parts), that carries the ATtiny electronics board, the 18650 cell, the USB-C breakout (one opening in the posterior half of the proximal end wall), the button with its guard ring and the main switch on the anterior wall, and an LED light hole; the board uses the wrist pod's layout and connector places
- new: `upper_arm_ext` (default 45 mm, 0–60) lengthens the upper-arm shell to hold the 121.5 mm board (143 mm inside, about 219 mm on the bed); `shoulder_shell_t` (default 2.4 mm) sets the wall of the closed shoulder shells; both with asserts
- update: the forearm keeps the tray, servos and drums; the earlier 74 × 19 mm board envelope (`sf_pcb_size`, `sf_pcb_aid`), the cell, the button and switch seats and the USB opening leave it; the servos are centred and the elbow tongue is hollow (about 3 mm walls)
- new: the servo leads cross the elbow in a sleeve on the posterior side between two stubs (`sleeve_aid`)
- update: the bed assert counts the elbow fork's reach (`sf_fork_x`): with `upper_arm_ext` 45 the carrying angle can go up to 13°
- note: estimated mass about 523 g with its centre about 226 mm below the shoulder axis (about 1.16 N·m with the arm horizontal); model volumes × PETG density × an assumed print fill, purchased parts at catalogue masses; not weighed
- note: export, mesh and interference pass for the shoulder variant right and left, elbow 0–90°, shoulder 0/50°, carrying angle 0–13°; the purchased parts clear the printed parts; the wrist (body and servo, right and left), elbow and humeral variants export byte-identical parts
- note: the mannequin images, the stills and animation, the person images and fit maps still show the earlier shells, and the fingertip-height and hand-clearance figures for the five bodies are those of 0.50.0, until they are redone; the build steps and the detail views show the closed shells

#### Documents – Electronics
- update: `docs/pechand-electronics.md` presents one electronics design, the ATtiny3224 board: section 4 becomes "Connections" (what plugs into J1–J7, the ATtiny3224 pin table, the board's power notes), section 5 lists the board's BOM and the purchased parts, section 7 gives the megaTinyCore build only
- new: `docs/pechand-electronics-xiao.md`, an appendix for the Seeed XIAO ESP32 alternative (hand-wired builds with their diagrams and schematics, the XIAO board, firmware settings, limits)
- fix: the hand-wired XIAO pin table gives the servo pins of `config.h` (`D3`, `D4`) and says the hand-wired schematics have no battery divider
- new: `assets/electronics/board-connections.svg` (`tools/electronics/board_diagram.py`) and `assets/electronics/board-schematic.svg` (exported from KiCad)
- update: the board schematic is laid out in rows with wider symbols, so no text overlaps (`tools/electronics/board.py`); ERC and both DRC sets stay clean
- update: the board renders show the current revision; the notes in the hand-wired schematics point to the appendix

#### Project pages and tools
- update: "render of the CAD model" is removed from the image captions and the notices of `index.html`, `shoulder.html` and `README.md`
- update: the shoulder documents and page describe the closed shells: `docs/pechand-variants.md` section 8, `docs/pechand-reference.md`, `docs/pechand-assembly.md` section 4 (11 steps), `README.md`, `TODO.md`, `shoulder.html`, the `index.html` card
- new: `tests/export_parts.sh` and `tools/render/export_scene.sh` take `PECHAND_SCAD` to work on another model file, such as `openscad/pechandv2.scad` (version 2 in development, not part of this release)

## [0.50.0] - 2026-11-30

### 2026-11-30
#### Electronics – XIAO board
- new: a single-sided board for the Seeed XIAO ESP32 (118.5 × 21 mm, one copper layer, no vias, one 0 Ω link) in `electronics/kicad/pechand-board-xiao`, made by `tools/electronics/board_xiao.py`, with milling and PCB-maker rule sets, fabrication and milling outputs and renders
- update: the XIAO firmware pins follow that board (servos `D3`/`D4`); battery sensing stays off on it (`BATTERY_SENSE` 0)

#### Electronics – ATtiny board
- new: the electronics board `electronics/kicad/pechand-board` (121.5 × 21 × 1.6 mm, single-sided, no crossing links) carries an ATtiny3224 (SOIC-14), a CH340N USB serial chip, a USB-C breakout on leads, the TP4056-type charger module on leads, the fuse, the MT3608 5 V boost (JP1/JP2) and the connectors; made by `tools/electronics/board.py`, checked and exported by `tools/electronics/board_outputs.sh` (ERC and both DRC sets clean, schematic parity)
- new: one USB-C port charges the cell and carries uploads and the serial monitor; uploads use Optiboot entered by a software reset; the bootloader and recovery go over UPDI at TP1
- note: the cell voltage is read as VDD through the ADC's internal VDD/10 channel; the sensor runs from VDD (3.0–4.2 V) and must accept that range with an output proportional to its supply
- update: `tools/version.py` stamps KiCad boards and schematics in their title block, and footprints, symbol libraries and rule files in a description or comment; `*.kicad_prl` is ignored

#### Firmware
- new: the sketch builds for the ATtiny3224 (megaTinyCore 2.6.11: TCA0 servo pulses, EEPROM calibration) as well as the XIAO ESP32-S3/C3
- new: three taps blink the battery charge in tens of percent from an assumed Li-ion table in `config.h`; below `BATTERY_WARN_MV` (3.5 V) the LED double-blinks, below `BATTERY_CUT_MV` (3.3 V) the hand goes to rest and stays there
- update: taps are acted on only after the tap window: two lock or unlock the button, three read the battery
- new: `HAND_LEFT` swaps the two servos' digits for a left hand
- note: built with arduino-cli for the ATtiny3224 (all three inputs: 8,854–9,527 B flash, 226–231 B RAM) and both XIAO boards; a PC simulation with stub headers passed 23 cases

#### Servo pod
- update: the pod holds the 121.5 × 21 mm board (`pcb_size`, `pcb_side_h` [6, 5], new `usb_breakout_size`) with its features at the places of the KiCad layout; the cavity is as long as the board (`tr_len`), the pod is 149.5 × 84.9 × 26.5 mm and no higher than before
- new: one proximal opening for the breakout's USB-C (the charger's own USB-C stays behind the end wall in a closed pocket), a light hole over the status LED, a floor groove for the board and a recess for the charger module
- update: the +Y width follows the plugs, the receptacle and 3 mm of lead room over the upright plugs (`pod_yp_for`); `servo_tray_offset` default 46 (36 suffices with two servos) to keep the overhang on the gauntlet at most 6 mm
- new: with `drive = "servo"` the gauntlet grows to carry the pod (one more limb station at 187.5 mm); body-powered exports are unchanged
- new: one pod for both hands: on a left hand the pod, drums and board are not mirrored (`M_pod`) and thumb and index change to the proximal drum (`drum_s`)
- note: the shoulder variant keeps the 74 × 19 mm envelope of the earlier design (`sf_pcb_size`) until its forearm is redesigned; the laid-out board does not fit its housing
- note: export, mesh and interference checks pass for right and left with each input and with one servo; body-powered exports for wrist, left, elbow, humeral and shoulder are byte-identical to 0.49.0
- note: the USB-C opening comes out partly on the side of the tapered proximal nose

#### Shoulder variant – Carrying angle
- new: `carry_angle` (default 12°, 0–15°, with an assert): with the elbow straight the forearm of the shoulder variant angles outwards, so the hanging hand clears the hip; the elbow axis is tilted in the upper-arm shell (`M_gauntlet`, `sf_n`), so the angle vanishes towards 90° of flexion and the hand stays in front of the trunk
- update: the elbow fork of the upper-arm shell (`upper_sh_make`) is perpendicular to the tilted axis: the medial plate is a wedge flat on the bed (4 mm at its root, about 16 mm at the lock sector), the lateral plate is tilted; pivot, barb counterbore and lock holes follow the axis; the forearm sits `sf_ct` (9.0 mm) further along the axis
- update: `elbow_pin_len` is 64.4 mm (was 56.6) and the lock screw at least 74.6 mm (`sf_lock_len`, M3 × 80)
- note: hand–body clearance with the arm hanging, `tools/render/person.py` on the five generated bodies, hand open/closed: 74.0/55.0, 52.2/29.6, 90.7/74.5, 86.3/73.1, 50.6/25.9 mm (before −5.5/−8.0, −27.5/−32.4, 14.7/10.0, 13.9/9.6, −29.2/−36.7); at 90° the hand clears by 108–113 mm; the cap fit is unchanged
- note: export, mesh and interference pass for the shoulder variant right and left, elbow 0/30/60/90°, shoulder 0/50°, `carry_angle` 0, 12 and 15; the other variants export byte-identical parts

#### Documents
- new: `README.md` "Keeping the documents in step": where each fact lives and what else states it, and the review before a commit; `tests/check_docs.py` (run by `tests/export_parts.sh`) checks links, part IDs, parameter defaults, pins and KiCad projects
- new: `docs/pechand-variants.md` section 2 defines the status words of the variants ("Planned", "Modelled": every part exports and passes the mesh and interference checks for the configurations named, plus the extra digital checks listed); `README.md`, `index.html`, `shoulder.html` and `TODO.md` use them instead of "built", "built as geometry" and "geometry complete"
- update: `README.md` and `index.html` present the ATtiny3224 board with its USB-C programmer as the main electronics and the XIAO board and hand-wired diagrams as the alternative; the "Files" table lists both boards
- update: `docs/pechand-electronics.md` (introduction, pin tables, BOM, firmware, section 8, assembly, charging) describes the boards, the pod and the battery readout
- update: `docs/pechand-reference.md` gets the `servo_tray_offset` and `carry_angle` rows, the servo pod description, the corrected pod wrist limit (assertions pass from 53 mm), all four `arm_style` values, Customizer sections 1–12, the servo pod as the motorised provision, and the FreeCAD port with all 32 parts in the document and its full comparison still running
- update: `TODO.md` progress: elbow-powered variant ticked, electronics and motorised module items rewritten, a FreeCAD port item, a document-checks item, and the physical steps in an unboxed "Physical work" list whose status is the author's to record
- new: `docs/third-party.md` records the sources of the boards and the firmware: megaTinyCore documentation and variant files, the WCH CH340 datasheet, Seeed's OPL_Kicad_Library XIAO pad positions (CC BY-SA 4.0) and the KiCad library footprints
- fix: statements about physical status ("not printed", "not load-tested", "untested", "no run on hardware is recorded", "has not been assessed on a person") are replaced by descriptions of the digital checks or by "a bench-test item"
- fix: `docs/pechand-assembly.md` says the images draw the printed snap pins (since 0.41.0), not plain rods

#### Renders
- update: the pod assembly, wiring, input and closed-pod images and `assets/site/pod-*.jpg` show the ATtiny board; the shoulder person images, fit maps, body renders, stills, animation, build steps 05/08/10 and the arm, hinge, exploded and elbow views show the carrying angle; `assets/site/person-*.jpg`, `assets/site/shoulder-open.jpg` and `assets/site/shoulder/` are remade

## [0.49.0] - 2026-11-30

### 2026-11-30
#### Shoulder variant – Default cap
- update: the default shoulder cap is wider, lower and rounder: `shoulder_cap_ap` 180 mm (from 120; range up to 200), `shoulder_cap_reach` 25 mm (from 45), `shoulder_wing_drop` 25 mm (from 40), `shoulder_cap_len` 65 mm (from 90), `shoulder_slope` 25° (from 15) and `shoulder_cap_depth` 130 mm (from 175)
- new: `shoulder_cap_exp` sets the superellipse exponent of the cap's sections and of its lateral end (default 2, elliptic; it was a fixed 2.5), with an assert for its range; the servo pod keeps its own exponent
- update: `shoulder_cap_make()` applies `shoulder_slope` only over the trunk; lateral of the side of the trunk the cap is a dome over the hinge instead of a roof that keeps falling
- note: the values come from fit measurements on five generated MPFB bodies (1600–1800 mm, both genders, two weights); the old defaults put the wings 16–27 mm inside every body, the new ones clear all five by at least `pad_t` (smallest wing clearance 6.5 mm, on the heavier 1800 mm body)
- note: the cap's top is 93 mm above the shoulder axis at the side of the trunk (was 118), and the lateral part stands a median 60–62 mm and at most about 105 mm off the closed shoulder; a lower cap lifts the arm, which now ends 54–204 mm above the natural fingertips on the five bodies
- note: with the arm hanging, the hand is inside the hip of three of the five bodies (up to 37 mm with the hand closed); the arm hangs straight down with no carrying angle; this is open
- note: `tests/export_parts.sh` passes for the shoulder variant on both sides, with the elbow at 0° and 90° and the shoulder at 0° and 50°; the cap still meets the upper-arm shell between 52° and 54°; the wrist (default and `drive="servo"`), elbow and humeral variants export byte-identical parts

#### Project page
- update: the main heading of `index.html` scales with 3.4vw instead of 4vw (`h1` in `assets/site/site.css`), so that "sized from" no longer breaks onto its own line at common desktop widths

#### Project page – Shoulder variant
- new: `shoulder.html`, a page for the shoulder variant: what it assumes, the generated person, the cap fit on five bodies with the fit maps and table, how it is built, the servo drive in the forearm, the assembly steps that differ, files and open points; linked from the shoulder card on `index.html`
- new: `tools/site/shoulder_images.sh` makes the web-sized images of the page (`assets/site/shoulder/`) from the renders and skips the ones that do not exist yet
- note: the cap is being changed again (shorter, rounder) and the page will take its new images and numbers; more detail renders (forearm open, elbow and shoulder hinge, exploded view, every build step) are being made

#### Renders – Shoulder variant
- update: the person images, both fit maps, the stills, the animation, the mannequin images and the shoulder page's images show the new default cap, without a `-D` for the cap
- new: `pechand-shoulder-person-fit-body2.png`, the fit map on the limiting body, replaces `pechand-shoulder-person-fit-adjusted.png`
- new: `tools/render/person.py` takes `STATURE` (mm) besides `MACRO`, and reports the clearance of the hand (open and closed), the upper-arm shell and the forearm to the body
- new: `tools/render/shoulder_views.sh` and `shoulder_views.py` render the forearm housing open and closed, the elbow at each lock angle, the arm at each elbow angle, the shoulder hinge and a numbered exploded view; all ten shoulder build steps are rendered
- update: `assets/site/person-*.jpg`, `assets/site/shoulder-open.jpg` and `assets/site/shoulder/` are made from the new renders; `docs/pechand-variants.md`, `docs/pechand-reference.md` and `index.html` describe the new defaults
- note: the shoulder STL zip of the release `v0.48.0` still has the old cap

## [0.48.0] - 2026-11-29

### 2026-11-29
#### Version control of the files
- new: every source file carries a version stamp near its top, "pechand-version: X.Y.Z (date)", in a comment of its own language (OpenSCAD, Python, shell, firmware, CSS, HTML, Markdown): the newest changelog version that changed that file
- new: `tools/version.py` writes the stamps (`init` from git once, then `stamp` for the changed files before each commit, using the newest heading of `CHANGELOG.md`), checks them (`check`) and lists them (`list`)
- new: the model has `pechand_version` and prints it in its first echo; the firmware has `PECHAND_VERSION` in `config.h` and prints it over USB at start-up
- new: the KiCad schematics carry the version as the revision and date of their title block; `tools/electronics/kicad.py` keeps the revision of a schematic whose content did not change
- new: `tests/export_parts.sh` writes `VERSION.txt` beside the exported parts (model version, git commit, options) and fails if a file has no version stamp; `tools/freecad/stl_to_fcstd.py` puts that text in the FreeCAD document's comment
- update: `tools/site/files_table.py` reads the version and date of each file from its stamp

#### Tools – Parametric FreeCAD port
- new: the palm, palm cover and palm pad are in the parametric document (31 of the 32 parts of the wrist variant), built from the same law as the OpenSCAD palm, with the cover, its seat and the pad driven by one outline; the document carries `pechand_version` in `Params` and in its comment
- note: at the default values the palm is within the limits (volume −0.68 %, symmetric difference 1.19 %), the pin holes and the cover fit are as in the scad, and the phalanges do not overlap it; 11 of 25 palm cases and 9 of 36 sweep steps fail (booleans drop members near coincident faces, offsets fail), the thumb mound and lug gussets deviate up to 4.4 mm, and a full build takes about 15 minutes; the gauntlet is not ported

#### Renders – Shoulder variant on a generated person
- new: `tools/render/person.py` builds a generated person (MakeHuman/MPFB extension for Blender, default macros, 1700 mm, right arm removed at the shoulder joint, clothes and an illustrative strap) around the shoulder device as the model exports it, and renders three photorealistic images and fit maps (`assets/renders/pechand-shoulder-person-*.png`)
- note: with the default cap both wings reach 20.3 mm inside this body; the photorealistic images use `-D shoulder_cap_ap=160 -D shoulder_cap_reach=25`, with which `tests/export_parts.sh` passes and the wing clearance is at least 3.2 mm; the prosthetic fingertips end 105 mm above the natural ones
- note: `docs/pechand-variants.md` section 8 shows the images with the caption that they are renders and not a fitting, and lists the fit numbers
- update: `index.html` shows the three images under the variants, with the same caption (`.person-figure` in `assets/site/site.css`)

#### Downloads – STL files
- new: one zip of STL files per configuration (wrist, wrist with servo pod, elbow, humeral, shoulder), default sizes, right hand, each with its `VERSION.txt`, attached to the release `v0.48.0`; the "Files" table on `index.html` lists them
- note: each configuration passed `tests/export_parts.sh` (export, mesh, interference) before packing

## [0.47.1] - 2026-11-29

### 2026-11-29
#### Project page – Files
- new: `index.html` has a "Files" section (and navigation link) with a table of the files to download: the model, the export script, the FreeCAD and STEP files of the release, the FreeCAD scripts, the KiCad schematics and the firmware, each with its version, the date of its last change and a download link, plus links to the changelog, the repository and the releases
- new: `tools/site/files_table.py` writes that table from git: the version comes from the subject of the last commit that changed each file (the commit subjects are changelog headings) and the date from that commit; run it after committing and commit `index.html` again
- update: `.files-table` styles in `assets/site/site.css`

## [0.47.0] - 2026-11-29

### 2026-11-29
#### Shoulder variant – Orientation
- update: in the shoulder variant the elbow and shoulder axes are the palm frame's Z axis instead of its Y axis (`M_gauntlet`, `M_cap`), so with the arm hanging the palm faces the body, the thumb points forward and the elbow still flexes forward; the palm, the digits and the wrist connection are unchanged
- update: the upper-arm shell (`gauntlet`, `upper_sh_make`) is a C-shell through `upper_sections` open towards the body, its bed (`g_zcut`) 4.5 mm medial of the forearm's; the elbow is a fork of two plates parallel to its bed (one on the bed, one at the crown) with the pivot and the four lock holes, and the shoulder lugs are plates at the bed and at the crown
- update: `shoulder_cap` keeps its shape and is turned with the hinge (`sh_zc`, `ys_lug0`, `ys_arm0`); its assumed side of the trunk (`sh_yw`) is 3 mm medial of the fingertips of the open hand (`sh_med`), so the hanging hand clears the hip and the arm hangs about 34 mm off the chest
- update: the default `shoulder_cap_depth` is 175 mm (was 190, range now 120–240) so that the cap still ends about 26 mm lateral of the arm
- fix: `shoulder_flex` now swings the arm forward; before it swung it backward; the cap meets the shell between 52° and 54° (the assert message says so)

#### Shoulder variant – Motorised hand in the forearm
- new: the `forearm` part of the shoulder variant (`forearm_sh_make`) is a closed housing through `forearm_sections` from 12 mm to `sf_d1` (119 mm, `elbow_dist` minus the upper arm's widest half, so the upper arm clears it at 90°), cut on the palm bed plane and open there towards the body, with the wrist arms of the elbow variant, a solid elbow tongue that tapers to the pivot and one lock hole behind the line `sf_ty`, five tendon bores through the distal end wall (`sf_bore_z`), seats for the main switch and the button (with a guard ring) on the front wall, a USB opening in the proximal end wall in front of the tongue and two screw bosses
- new: part `forearm_cover` (`forearm_cover_make`), a 2.4 mm tray (`sf_tray_t`) that closes the medial side and carries two servos standing on posts under their tabs, the drums on the horns just under the crown, the electronics board in a groove and a slot post, the 18650 cell in two saddles, and posts under the button and the switch; four countersunk M3 screws, two of them into the tongue
- new: part `elbow_pin`, a printed Ø6 mm snap pin (56.6 mm shank) through the fork and the tongue; the elbow lock is an M3 × 70 screw or a 3 mm rod through the holes at 0°, 30°, 60° and 90°
- update: the servo drive's sizes and the drum (`servo_drum`) are reused; the layout (`sf_y0`, `sf_sy`, `sf_sx`, `sf_tan`) puts the proximal servo 4 mm further back so its tendons pass the distal drum; new asserts check the drums under the crown, the board and cell inside the walls, room for the plugs, the USB plugs clear of the tongue, the elbow fork and the housing length; `servo_input` must be `button` in this variant
- update: `tendon_carriage` and `cable_hanger` are built in the transhumeral variant only (flag `carriage`); the shoulder variant has 35 parts
- update: `servo_parts_aid` draws the board and the cell through the new `pcb_parts_aid` and `cell_aid`, which `sf_parts_aid` reuses in the forearm; the wrist variant's pod exports are unchanged

#### Checks, renders and documents
- note: `tests/export_parts.sh` lists the shoulder parts; export, mesh and interference pass for the shoulder variant right and left, at elbow 0°, 30°, 60° and 90° with the shoulder at 0°, 20°, 30° and 50° and with one servo; the purchased parts drawn at their assumed sizes do not intersect the printed parts
- note: the wrist (body and servo drive, right and left), elbow and transhumeral variants export byte-identical parts
- update: `tools/render/export_scene.sh`, `scene_export.scad` and `render.py` export and place the shoulder parts (the mannequin scene is turned about the arm, the trunk side comes from the model); new body renders `assets/renders/pechand-shoulder-body-*.png`, stills and animation, and shoulder build images in `assets/assembly/`
- update: `docs/pechand-variants.md` (section 8), `docs/pechand-assembly.md` (section 4), `docs/pechand-reference.md` (parameters, parts, assembly, printing, limitations), `docs/pechand-electronics.md`, `README.md` and `TODO.md` describe the turned, motorised shoulder variant
- note: the housing length follows `elbow_dist` minus the upper arm's widest half: with `auto_fit` and an upper arm 106 mm wide the housing is 5 mm too short and the assert stops the build (the board meets the button seat); a longer `elbow_dist` then exceeds a 220 mm bed
- note: not designed: the harness, wire routing in the housing, a motorised elbow; USB charging needs the elbow at 0° or 30°; the plates at the crown of the upper-arm shell need support in print

## [0.46.0] - 2026-11-29

### 2026-11-29
#### Servo pod – Electronics board
- new: one single-sided electronics board (`pcb_size` 74 × 19 × 1.6 mm, `pcb_side_h`) stands on edge along the thumb side of the pod, outside the distal drum, its ends in grooves in the end walls of `servo_tray` and `servo_cover` (`pcb_groove_cut`); the XIAO sits on its outer (copper) face and the TP4056-type charger module on its inner face, both USB-C sockets in the proximal opening
- update: the separate fences for the controller and the charger module and the power board (`power_size`) are removed; the boost converter, fuse, capacitor and connectors move onto the board
- new: the servos keep their own 2.54 mm plugs: one row of right-angle 2.54 mm headers on the board's outer face (servo 1, servo 2, cell, main switch, button, sensor; `conn_n`, `conn_x`) takes the plugs lying flat and pointing up (`plug_size`, assumed); the assert checks that the row fits and that the leads have room under the roof
- update: the pod is 0.4 mm wider on the thumb side so that the parts on the board's outer face clear the curved wall; a new assert checks the board's ends, its clearance from the distal drum and the proximal servo, and its fit under the roof and inside the wall
- note: the board is not laid out; it is meant to be millable on FR-1/FR-2 (one copper layer, no vias) as well as orderable; it has connectors for two servos, as the pod holds
- note: the default hand exports are unchanged; the pod passes the export, mesh and interference checks with two servos, with the wrist input on the left side and with the EMG input and one servo

#### Firmware and electronics – Pins and servo count
- fix: the battery reading moves from `A2` (the same pad as `D2`, the first servo) to `A1`, and the button from `D1` to `D7`; `config.h`, the wiring diagrams, the KiCad schematics (now with the battery divider) and the pin table follow
- update: two servos (`{0, 0, 1, 1, 1}`) are the firmware default, matching the printed pod and the diagrams; with one or two servos every servo uses the finger stroke, since the drum's small step gives the thumb its shorter stroke
- update: `docs/pechand-electronics.md` now states two servos as the default throughout (it said three while the pod and the diagrams had two)
- note: firmware rechecked on a PC against stub headers and with the simulated button sequences; no build with the ESP32 board package and no run on hardware

#### Renders and documents
- update: the pod assembly, wiring, input and closed-pod images are rendered again with the electronics board and the guard ring; `render.py` and `scene_export.scad` draw the board, its modules and connectors, and route every lead to it
- update: `README.md`, `index.html`, `TODO.md` and section 8 of `docs/pechand-electronics.md` (parts, the electronics board, what holds each part, wire routes and leads, assembly step 4) describe the board

## [0.45.0] - 2026-11-29

### 2026-11-29
#### Servo pod – Accidental button presses
- new: the `servo_cover` has a guard ring round the button whose rim stands `button_recess` above the actuator, so that a flat surface cannot press it (`button_height`, `button_recess`, `button_guard_d`, with an assert that the actuator reaches the roof and the ring sits on it)
- note: `button_height` (7 mm) is an assumed switch height; the default hand exports are unchanged, and the servo pod passes the export, mesh and interference checks with two servos, with the wrist input on the left side and with the EMG input and one servo

#### Firmware – Button handling
- new: a press only operates the hand once it has lasted `PRESS_MIN_MS` (250 ms); a shorter tap does nothing on its own
- new: two taps within `DOUBLE_TAP_MS` (400 ms) lock or unlock the button; while locked, presses and long presses do nothing and the LED blinks three times
- update: `PIN_LED` defaults to `D10`; the LED shows the grip number, one blink for an accepted press, and stays on while the button is locked
- note: checked by compiling against stub headers and a simulated run of 17 button sequences on a PC; no build with the ESP32 board package and no run on hardware

#### Electronics – KiCad schematics
- update: `tools/electronics/kicad.py` adds the status LED and its resistor on `D10` to the three schematics

## [0.44.0] - 2026-11-29

### 2026-11-29
#### Tools – Parametric FreeCAD port
- new: `tools/freecad/build_parametric.py` builds a FreeCAD document whose measurements are spreadsheet variables named as in `pechand.scad`, using built-in features only; it holds the proximal and distal phalanges, the fingertip pads, the nine printed snap pins, the tensioner slider and lid and the calibration coupon with its lid (28 of the 32 parts of the wrist variant), laid out in rows; palm, palm cover, palm pad and gauntlet are not ported yet
- new: `tools/freecad/check_parametric.py` changes cells in the saved document, exports the same values from OpenSCAD and compares the solids (bounding box, volume, symmetric difference)
- update: `README.md`, `index.html` and the reference describe the port as in progress
- note: 34 cases, 350 part comparisons, all within 0.05 mm, 1 % and 2 %; worst volume difference 0.51 %, worst bounding-box difference 0.048 mm, worst symmetric difference 0.59 %; 16 further cases for the slider, lid and coupon parts (26 comparisons, worst volume difference 0.07 %); 17 single-parameter sweeps without errors
- note: a changed cell recomputes only the parts that read it (0.06 s for a tensioner value, 1.7 s for one digit, 7.6 s for `finger_exp`); the first recompute after opening takes about 9.4 s
- note: right hand, snap pins and `auto_fit = false` only; no equivalent of the asserts; not opened in the graphical interface or in the stable FreeCAD release
- note: with `pip_rest_flex` 10 or 35 the OpenSCAD export of a proximal phalanx has four edges shared by four faces, where the joint cut meets the widest line of the body; the default export is not affected

## [0.43.3] - 2026-11-29

### 2026-11-29
#### Project page
- update: the project facts on `index.html` no longer list status, HandFab and the single-file model; a "Versions" line says the model exists in OpenSCAD (parametric source) and as STEP and FreeCAD solids of the default hand, with links

## [0.43.2] - 2026-11-29

### 2026-11-29
#### Project page
- update: `index.html` says under the introduction, in the project facts and in the footer that PEC HAND is an experimental project created by Pedro Candeias (link to pedrocandeias.net) and that it is the hand model used in HandFab (link to handfab.pedrocandeias.net); `.byline` in `assets/site/site.css`

## [0.43.1] - 2026-11-29

### 2026-11-29
#### Release files
- new: the FreeCAD document, a zip with one STEP file per part and `pechand.scad` of the default hand are attached to the GitHub release `v0.43.1`; `README.md` and `index.html` link to the latest release
- note: all 32 STEP files were read back in FreeCAD 27.1 (one valid solid each, volume equal to the document's); the document was reopened in the same build; neither was opened in the stable FreeCAD release
- update: `__pycache__/` is ignored by git

## [0.43.0] - 2026-11-29

### 2026-11-29
#### Tools – FreeCAD
- new: `tools/freecad/stl_to_fcstd.py` converts the exported parts to solids in one FreeCAD document, and to STEP files with `PECHAND_STEP=1`; it checks each solid for validity and against the mesh volume
- update: `README.md` ("FreeCAD and STEP") and `index.html` (document list) describe the conversion and link to it
- note: the solids are faceted and carry no parameters; `openscad/pechand.scad` stays the parametric source
- note: run for the default hand with the FreeCAD 27.1 development build: 32 of 32 parts valid; opening the document in the stable release was not checked

## [0.42.0] - 2026-11-29

### 2026-11-29
#### Electronics – KiCad schematics
- new: `tools/electronics/kicad.py` writes one KiCad schematic and project per input variant to `electronics/kicad/` (`pechand-button`, `pechand-wrist`, `pechand-emg`), with embedded symbols and labelled nets, for two servos
- update: `README.md` and `index.html` (electronics section and document list) link to the KiCad schematics
- note: the files were checked by re-reading them with a separate parser (nets rebuilt from pins, wire stubs and labels; symbol and label overlap); opening them in KiCad and its electrical rules check were not run in this session
- note: `PIN_BATTERY A2` and the first servo pin `D2` are the same pad on the XIAO boards; the optional battery divider is therefore left out of the schematics until one of them moves

## [0.41.0] - 2026-11-29

### 2026-11-29
#### Model – Automatic fit
- new: `auto_fit` makes `finger_width` and `thumb_width` fill `palm_width`, scales `palm_thick` with the thickest digit and `thumb_pos_x` with `palm_len`, moves `forearm_sections`, `upper_sections`, `act_deck_offset` and `servo_tray_offset` proximally when the wrist lugs grow, and scales `shoulder_cap_ap` and `shoulder_cap_depth` with the upper arm
- update: the phalanx length check is per digit instead of using the largest hinge radius of the hand, and its message states the minimum lengths
- update: the knuckle block assert states the largest `stump_len` for the palm length; the knuckle row assert states the row width
- note: with `auto_fit = false` (default) the exports are byte-identical to those of 0.40.0
- note: palm 68 × 78 mm with `auto_fit` passes the assertions but its `palm` export fails the mesh check (three bodies); 70 × 78, 72 × 82 and 68 × 90 pass; the cause is open
- note: limits that remain (palm width from 68 mm, phalanges from about 25 mm, thin wrists, servo pod width, one-piece forearm against the bed length) are listed in `docs/pechand-reference.md`

#### Model – Views
- new: `view = "none"` draws nothing and still runs the assertions and echoes
- new: `layout_plate` shows one plate of the print layout alone at the origin
- update: the parts in the print layout carry the colours of the assembled view

#### Renders and documents
- fix: the assembly images show the printed snap pins instead of plain rods (`scene_pin`, `scene_wrist_pin` in `tools/render/scene_export.scad`)
- fix: in the tensioner lid step the lid slides in its own plane instead of passing through the block (`tools/render/render.py`)
- new: `body` mode in `tools/render/render.py` and three images of the shoulder variant on a schematic mannequin (`assets/renders/pechand-shoulder-body-*.png`)
- update: "not a photograph" removed from the captions in `index.html` and `README.md`

## [0.40.1] - 2026-11-29

### 2026-11-29
#### Project page
- update: the text of the "Assembly guide" button on `index.html` is white (`.button.handfab-button` in `assets/site/site.css`)

## [0.40.0] - 2026-11-29

### 2026-11-29
#### Project page
- new: `index.html` is a project page for GitHub Pages (project, variants, assembly, electronics, documents), with its stylesheet in `assets/site/site.css` and web-sized copies of the renders in `assets/site/`; the layout follows the author's project site and the HandFab theme, with the DM Sans and DM Mono fonts loaded from Google Fonts
- new: `.nojekyll`, so that the page is served as it is
- note: the page is checked by a headless browser screenshot at 1400 px width only; GitHub Pages has to be enabled in the repository settings (branch `main`, folder `/`)

## [0.39.0] - 2026-11-29

### 2026-11-29
#### Servo drive – System integration
- new: `servo_tray` has a fence for a power board (`power_size`, 30 x 15 x 8 mm: stripboard with the boost converter, the capacitor, the fuse and a 3-pin header per servo) that stands on edge outside the distal drum
- new: `servo_cover` has a seat and a lever slot for a slide switch under its roof (`switch_size`, at `sw_x`), and a 4 x 3.5 mm notch in each servo rib that forms a wire channel over the servos (`spine_y`, `spine_w`, `spine_h`)
- update: the pod width follows the power board lane as well (104 x 81 mm; `servo_tray` 57.2 cm3, `servo_cover` 32.2 cm3), the pod may overhang the gauntlet by up to 6 mm per side, and the model checks that the power board and the switch fit
- update: the wiring diagrams have one switch, behind the charger module; the separate servo switch is removed
- new: `docs/pechand-electronics.md` has a section on system integration with the wire routes, the harness table and two images (`assembly-wiring-a.png`, `-b.png`); the scene export draws the power board, the switch and the wires (positive violet, ground black, signals yellow; red stays for the tendons)
- update: all pod images are rendered again; step 1 of the pod assembly says that the `gauntlet` must be exported with `drive="servo"` to have the screw holes
- note: clips for the switch and the button, a connector between cover and base and a strain relief for the sensor cable are not designed; checks run: export, mesh and interference for `drive="servo"` with one and two servos, the three inputs and the left side, and the default hand, whose exports are unchanged

## [0.38.0] - 2026-11-29

### 2026-11-29
#### Documentation – Visual assembly guide
- new: `docs/pechand-assembly.md` shows the assembly of the wrist-powered hand in eight illustrated steps and the steps that differ for the elbow, transhumeral and shoulder variants, with the images in `assets/assembly/`
- new: `tools/render/render.py` has a `build` mode that renders the device step by step, the parts added in each step held off their places with an arrow each; `export_scene.sh` and `scene_export.scad` export the knuckle, wrist and elbow pins as separate parts (`pins_knuckle`, `pins_wrist`, `pins_elbow`) instead of `pins_palm`
- note: elastics, straps, M3 adjusters, the control cable and the harness are not drawn; the images show order and direction only

## [0.37.1] - 2026-11-28

### 2026-11-28
#### Renders – Servo pod images
- fix: `assembly-step6a.png` and `assembly-step6b.png` are taken from lower down with the cover and its screws held further off, so that the screws and their arrows are in view
- fix: `input-wrist.png` is a close side view of the wrist, and the sensor block of the scene export stands clear of the gauntlet surface instead of being half buried in it
- fix: `input-button.png` frames the whole hand
- new: the `assembly` mode of `tools/render/render.py` takes `only-step <n>` to render one step

## [0.37.0] - 2026-11-28

### 2026-11-28
#### Servo drive – 18650 cell and charger module
- update: `battery_size` is now the length and diameter of one 18650 lithium-ion cell (70 x 18.6 mm by default); the cell lies along the pod in two saddles of `servo_tray`, with its axis on the split plane, and two ribs of `servo_cover` hold it down
- new: `charger_size` (28 x 17.5 x 4.8 mm) is a single-cell charger module with USB-C that stands on edge beside the board; the USB opening at the proximal end serves both sockets
- update: the pod is wider (104 x 80 x 27 mm; `servo_tray` 56.7 cm3, `servo_cover` 31.8 cm3) and centred on the gauntlet, with the servo line 5.7 mm off the centre line (`pod_yc`); the cover screws are on the pod's centre line
- update: the model checks that the cell and the charger module fit under the cover, and the pod may overhang the gauntlet by up to 5 mm per side
- update: the wiring diagrams show the 18650 cell and the charger module in front of the main switch
#### Servo drive – Input variants
- new: `servo_input` (`button`, `wrist`, `emg`) names the input variant of the pod; `servo_cover` has a seat for a 6 x 6 mm tactile switch under its roof in all variants, and the `wrist` and `emg` variants have a 4 mm cable exit at the distal or proximal end
- new: `servo_cover` has a rib over each servo that keeps it on its seat
#### Servo drive – Tendons on the drum
- fix: finger tendons that share the large step of a drum are drawn, and routed, side by side instead of meeting in one point; the groove is `drum_nb` lines wide (`drum_gb`) and `servo_drum` has one knot hole per tendon
#### Renders and documentation
- new: the `assembly` mode of `tools/render/render.py` renders the pod alone from two sides, each step with its parts held off their places and an arrow per part (`assembly-step1a.png` to `assembly-step6b.png`, `assembly-closed-a.png`, `-b.png`); it replaces `assembly-step0.png` to `assembly-step4.png` and `assembly-exploded.png`
- new: an `input` mode renders one view per input variant (`input-button.png`, `input-wrist.png`, `input-emg.png`), and `pod-wrist-closed-*.png` and `pod-emg-closed-*.png` show the cable exits; the scene export draws the board with its socket and pads, the charger module, the cell, the fasteners, the button and the sensor blocks
- update: `docs/pechand-electronics.md` has sections on the battery, the input variants and what holds each part, and the assembly steps and the charging notes are rewritten for the 18650 cell
- note: the sensor, magnet and electrode mounts are not designed; the cell, charger and servo sizes are assumptions to be measured; checks run: export, mesh and interference for `drive="servo"` with one and two servos, the three inputs and the left side, and the default hand, whose exports are unchanged

## [0.36.2] - 2026-11-28

### 2026-11-28
#### Renders – Servo pod assembly
- update: `assets/electronics/assembly-step0.png` to `assembly-step4.png` and `assembly-exploded.png` are Blender renders instead of OpenSCAD previews
- new: `tools/render/render.py` has an `assembly` mode that renders the servo pod step by step and exploded; `export_scene.sh` and `scene_export.scad` export the pod, the drums and the servo, board and battery blocks when `drive="servo"` is passed
- update: `servo_parts_aid()` can draw one kind of component at a time, for the scene export

## [0.36.1] - 2026-11-28

### 2026-11-28
#### Documentation
- fix: the electronics document, the firmware headers, `README.md`, `TODO.md`, `docs/pechand-reference.md` and the changelog no longer state that nothing has been printed, sliced, wired or run; they state which checks are recorded in the repository

## [0.36.0] - 2026-11-28

### 2026-11-28
#### Electronics – Covered pod, assembly images
- update: the servo mount is a rounded pod that runs out into the gauntlet at both ends, split on a flat plane into `servo_tray` (base, floor following the gauntlet) and the new part `servo_cover`; it replaces the open block of 0.35.0
- update: the two servos sit in tandem on the centre line with their drums on opposite sides; the battery and the board stand on edge beside them; the pod screws are under the servo seats and the cover has two screws, tendon slots and a USB opening
- new: the assembled and exploded views draw the servos, the board and the battery as blocks of the assumed sizes (visual aids, never exported), and `servo_step` selects the assembly step shown
- new: `assets/electronics/assembly-step0.png` to `assembly-step4.png`, `assembly-exploded.png` and `servo-drive-hand.png`; `docs/pechand-electronics.md` has the illustrated assembly steps and a section on charging through the board's USB socket
- update: `battery_size` defaults to 35 x 20 x 6 mm and `board_size` has a thickness; the model checks that the drums, the battery and the board fit under the cover
- update: the wiring diagrams have a main switch and a separate servo switch in front of the boost converter, so that the battery can be charged through the board with the servo supply off
- note: the pod is not sealed, the cover screws cut their thread in printed holes, and no print or wiring test is recorded

## [0.35.0] - 2026-11-28

### 2026-11-28
#### Electronics – Servo tray, wiring diagrams, assembly
- new: `drive = "servo"` (wrist variant) replaces the tensioner block by the part `servo_tray`, which follows the crown of the gauntlet and seats one or two servos, the board and the battery, and by one `servo_drum` per servo
- new: `servo_drum` is a stepped drum whose radii come from the tendon strokes and `servo_sweep`, so that one servo can pull the thumb and a finger
- new: Customizer section 12 with `servo_count`, `servo_body`, `servo_tab`, `servo_shaft_x`, `servo_tab_holes`, `servo_sweep`, `board_size`, `battery_size`, `servo_tray_offset` and `servo_fit`, with asserts for the fit on the gauntlet
- new: `tools/electronics/wiring.py` draws the wiring diagrams in `assets/electronics/` for the button, wrist-sensor and muscle-sensor inputs
- update: `docs/pechand-electronics.md` has the diagrams, the printed mounts and the assembly steps; `tests/export_parts.sh` exports the servo parts when `drive="servo"` is passed
- note: component sizes are assumed, the tray is an open block without a cover, and the wrist still pulls the tendons; no print or wiring test is recorded

## [0.34.0] - 2026-11-28

### 2026-11-28
#### Shoulder variant – Saddle-shaped cap
- update: `shoulder_cap` is a saddle over an assumed shoulder instead of a bowl: a closed lateral part with the floor and the hinge arms, and a top band and anterior and posterior wings over the trunk, on a flat C-shaped medial rim
- new: `shoulder_cap_reach`, `shoulder_slope` and `shoulder_wing_drop` set the reach over the trunk, the rise towards the neck and the length of the wings; `shoulder_cap_ap` and `shoulder_cap_depth` default to 120 and 190 mm
- fix: the body side of the cap is 3 mm medial of the upper-arm shell's medial lug, which reached past the medial rim before
- note: the body shape is assumed and symmetric front to back; the part is 183 cm³ at the defaults and needs supports under the medial hinge arm

## [0.33.0] - 2026-11-28

### 2026-11-28
#### Electronics – Wrist variant, three inputs
- new: `docs/pechand-electronics.md` describes a motorised control for the wrist variant: one, two, three or five servos, a Seeed XIAO ESP32-S3 or C3, wiring, power, bill of materials, servo sizing, limitations and bench test order
- new: `firmware/pechand_wrist/` holds an Arduino sketch with three input variants selected by `INPUT_MODE`: button (toggle or hold), wrist-angle sensor (proportional, calibrated) and muscle sensor (threshold with hysteresis, optional latch)
- new: the digits can move separately: three servos by default (thumb, index, middle+ring+little), one, two (thumb+index, middle+ring+little) or five as options, with a table of programmed grips (`power`, `pinch`, `pinch-t`, `point`, `hook`, `tripod`) selected by a long press of the button
- note: the sketch passes a syntax check against stub headers and a simulated run on a PC only; no build with the ESP32 board package or run on hardware is recorded
- note: the servo mount, the differential bar, the tendon path past the wrist and the enclosure are not designed; the tendon force has not been measured, so no servo is chosen

## [0.32.0] - 2026-11-28

### 2026-11-28
#### Transhumeral variant – Cable-driven hand, pinned elbow
- new: `arm_style = "humeral"` builds the transhumeral variant on the parts of the elbow variant: the upper-arm shell is the socket and the forearm part is empty
- new: part `tendon_carriage`, a dovetail slider on the crown of the forearm part that holds the five tendon knots and is pulled by a Bowden control cable; the housing stops on the forearm part, so the hand is independent of the elbow
- new: elbow positions at 0, 30, 60 and 90 deg, held by an M3 screw or 3 mm pin through a sector on each forearm lug and a tab on each shell arm (`elbow_angle`)
- new: part `cable_hanger` joins the control cable to the harness strap; the upper-arm shell has a guide for the cable housing and no tensioner
- note: the harness is described in the reference document as an arrangement, not designed; there are no per-tendon adjusters in this variant
#### Shoulder variant – Shoulder cap
- new: `arm_style = "shoulder"` adds the part `shoulder_cap`, a bowl with a flat open medial rim on a free flexion hinge at the proximal end of the upper-arm shell; 34 parts
- new: `shoulder_cap_len`, `shoulder_cap_ap` and `shoulder_cap_depth` size the cap from measurements; `shoulder_flex` sets the hinge angle used by the assembly and the interference check
- note: the cap stays a generic superellipse bowl, not fitted to a body; the hinge is checked to 55 deg and limited to 50 deg
#### Documentation
- update: README no longer states that nothing has been printed, names the author and drops the pointer to the untracked conventions file; the variants table, renders and part counts cover the four variants
- update: `docs/pechand-variants.md`, `docs/pechand-reference.md` and `TODO.md` record the two new variants, the decisions taken and their limitations

## [0.31.4] - 2026-11-28

### 2026-11-28
#### Renders – Tendons and colours
- new: the renders and animations show the five tendons, exported per pose from the same points as the model's visual aids and drawn 1.5 times thicker than `tendon_d`
- update: the hand is no longer rendered white, which was hard to read against the light backdrop; the sliders are yellow
#### Repository – Old sources
- update: the earlier multi-file sources and third-party reference files, moved to `openscad/old/`, are git-ignored and removed from the repository; `docs/third-party.md` still records their origins and licences


### 2026-11-28
#### Documentation – Changelog and commit format
- update: `CHANGELOG.md` uses the version / date / area / `new:` `update:` `fix:` `note:` format for every entry; older entries were converted mechanically, with a generic area heading and the prefix taken from their first word
- update: CLAUDE.md asks for commit messages in the same format, taken from the changelog entry
- note: entries that shared a version number are now grouped under one version heading, by date

## [0.31.2] - 2026-11-28

### 2026-11-28
#### Documentation and renders – README, Blender export
- update: rewrite README.md: purpose, variants, how it works, configuration, producing parts, checks, renders
- new: `tools/render/`: scene export (parts in their moving frames plus pose matrices) and a Blender script for stills and a closing animation
- new: Blender renders and GIF animations of the wrist and elbow variants in `assets/renders/`
- update: list `tools/render/` and `assets/renders/` in CLAUDE.md

## [0.31.1] - 2026-11-28

### 2026-11-28
#### Elbow variant – Forearm tendon duct
- update: replace the forearm tendon guide by a covered five-bore duct along the crown (`fa_duct_*`), with an assert on cover, floor and width
- note: record the UnLimbited Arm v2.1 as the reference for the enclosed forearm guide idea
- update: refresh the elbow previews; elbow closure angle is now 24.2 deg at the defaults

## [0.31.0] - 2026-11-28

### 2026-11-28
#### Elbow variant – Forearm part and upper-arm cuff
- new: `arm_style` switch; `"elbow"` builds the elbow-powered variant, `"wrist"` stays the default and its exports are unchanged
- new: part `forearm`: forearm shell fixed to the palm by two pins per side, elbow lugs and tendon guide
- update: reuse the gauntlet module as the upper-arm cuff on `upper_sections`, hinged at `elbow_dist`
- new: `elbow_dist`, `elbow_width`, `elbow_flex_max`, `upper_sections` with asserts; travel check follows the driving joint
- new: palm lock-pin bosses and forearm-arm pockets in the elbow variant; drop the palm strap slots there
- update: check palm/forearm and forearm/cuff in the interference view; export `forearm` when the arguments select the elbow variant
- new: previews `pechand-elbow.png` and `pechand-elbow-flexed.png`; document the variant and its limitations

## [0.30.1] - 2026-11-28

### 2026-11-28
#### Documentation – Limb-level variants
- new: `docs/pechand-variants.md`: limb-level variants W, WL, E, H, S with assumed anatomy, actuation, shared parts, open decisions and build order
- update: reference the variants document from CLAUDE.md

## [0.30.0] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: arch the back of the palm like the gauntlet section: new `palm_crown` (default 4 mm, 0 = flat facet), fading out over the knuckle ramp
- update: assert `palm_crown` between 0 and `palm_facet_depth`; add preview `pechand-palm-arch.png`
- note: re-run checks: default, left, large, small and thick hand, and default with `palm_cover_start=0`

## [0.29.1] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: remove the proud elastic hoops from the palm (`elastic_hoop()`); palm knot pockets are open again
- update: cover the elastic channel along the body of each proximal phalanx (tunnel with ramps at both ends); assert minimum covered length
- note: re-run checks: default, left, large, small and thick hand, and default with `palm_cover_start=0`

## [0.29.0] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: make the elastic anchors captive: closed tunnel next to each knot pocket (`elastic_anchor_cut()` in the distal phalanges, `elastic_hoop()` on the palm)
- new: `elastic_bridge_t`, `elastic_bridge_len`, `elastic_tunnel_h`, `elastic_zs()`; asserts for bridge thickness, span and knot size
- new: preview `pechand-elastic-anchors.png`
- note: re-run checks: default, left, large, small and thick hand, and default with `palm_cover_start=0`

## [0.28.2] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: flare the gauntlet's outer skin sideways at the distal end out to the hinge arms (`g_wide()`, `wide` argument of `g_loft()`)
- update: first-section assert now compares the limb section with the arm outer faces
- note: re-run checks: default, left, large, small and thick hand, and default with `palm_cover_start=0`

## [0.28.1] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- new: the gauntlet shell 12 mm from the wrist axis instead of 20 (default `forearm_sections`)
- update: relax the first-section assert: the palm lugs now swing outside the shell where it is narrower than the gap between them
- note: re-run checks: default, left, large, small and thick hand (first section at 12 and 13 mm), and default with `palm_cover_start=0`

## [0.28.0] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: flare the palm width at the wrist end out to the outer faces of the lugs (`hyp0()`, `hyp()`, `wrist_flare_len`)
- note: re-run checks: default, left, large, small (rod pins, `anchor_d=4.8`), thick hand, and default with `palm_cover_start=0`

## [0.27.1] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- update: reduce the palm wrist lug thickness `lug_t_ref` from 6 to 4 mm (range now 3.5-10)
- note: re-run checks: default, left, large, small (rod pins, `anchor_d=4.8`), thick hand, and default with `palm_cover_start=0`

## [0.27.0] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- update: reverse the wrist hinge: gauntlet arms run inside the palm lugs (`y_arm0`, `y_lug0` swapped)
- update: cut arm pockets in the palm over the arm's swept envelope (`arm_swing_r`); lugs blend from the palm wall outwards
- update: move the wrist pin barb counterbores to the inner faces of the gauntlet arms; `arm_t` 4.5 -> 5.5 mm, assert 3 mm behind the counterbore
- new: previews `pechand-wrist-hinge.png`, `pechand-wrist-hinge-top.png`
- note: re-run checks: default, left, large, small (rod pins, `anchor_d=4.8`), thick hand, and default with `palm_cover_start=0`

## [0.26.0] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- update: gauntlet rim now lies in the palm's bed plane (`g_zcut = z_cut`); remove the `gauntlet_wrap` parameter
- update: assert that the palm bed plane lies between the wrist axis and the palmar side of the first forearm section
- new: preview `pechand-side-level.png`
- note: re-run checks: default, left, large, small (rod pins, `anchor_d=4.8`), thick hand, and default with `palm_cover_start=0`

## [0.25.0] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- new: `act_cover` again as a flush lid: slides in from the rear between two 45 degree guides on top of the tensioner block
- update: tensioner block is 1.6 mm taller (`lid_t`, `act_top`) with a dovetail pocket (`act_lid_cut()`); lid detent and nail groove
- update: asserts for pocket span, outer wall, lid thickness, detent height and clearance; lid added to the interference view
- update: export list back to 32 parts
- note: re-run checks: default, left, large, small (rod pins, `anchor_d=4.8`), thick hand, and default with `palm_cover_start=0`

## [0.24.0] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- update: tensioner block sides and rear slope down to a wider foot on the shell (`act_flare` 8 mm, `act_tail` 14 mm); new `act_block_hull()`
- update: round the top edges of the front ramp ribs (`rib_round` 1.5 mm, `ramp_rib()`)
- update: adjuster grooves open upwards through the rear slope; asserts for fin and rib widths
- update: remove the block's side snap rails (`hood_*`) and the unused `grow` argument of `gauntlet_solid()`
- note: re-run checks: default, left, large, small (rod pins, `anchor_d=4.8`), thick hand, and default with `palm_cover_start=0`

## [0.23.1] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- update: remove `act_cover` and its parameters; the tensioner block is open again (side rails kept for a future fairing)
- update: export list is 31 parts; preview `pechand-tensioner.png` replaces `pechand-tensioner-cover.png`
- note: re-run checks: default, left, large, small (rod pins, `anchor_d=4.8`), thick hand, and default with `palm_cover_start=0`

## [0.23.0] - 2026-11-29

### 2026-11-29
#### Reference prototype (`pechand.scad`)
- update: remove the dorsal `fairing` and its parameters (`fairing_h`, `fairing_bay`, `fairing_wall`, `fairing_exp`)
- new: `act_cover`: flat clip-on lid over the tensioner, snapping onto the block's side rails, with end stops
- update: tensioner block front comes down on a diagonal ramp to the distal gauntlet rim, with open tendon slots
- update: adjuster access groove length is now the fixed `adj_access` (20 mm)
- update: update CLAUDE.md part list and enclosure rule; export list stays at 32 parts
- note: re-run checks: default, left, large, small (rod pins, `anchor_d=4.8`), thick hand, and default with `palm_cover_start=0`

## [0.22.0] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: replace the `tendon_anchor` plug with a tie bar printed in one piece with each distal phalanx (`anchor_cut()`)
- new: `anchor_bar_w`, `anchor_bar_h`; `anchor_d` is now the pocket width; asserts for flat width, elastic pocket, back of finger and tip
- update: tendon bore now ends at the anchor pocket; grip pads start behind the longer pocket
- update: remove the `tendon_anchor` part ID; export list back to 32 parts
- note: re-run checks: default, left, large, small (rod pins, `anchor_d=4.8`), thick hand, and default with `palm_cover_start=0`

## [0.21.0] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- new: `tendon_anchor`: printed slotted plug that holds the tendon knot in the fingertip pocket (5 per hand)
- new: `anchor_d` (5 mm) for the fingertip pocket, with asserts for the palmar flat wall and the knot chamber
- fix: `section` view in preview: finger pads were not cut by the section plane
- update: show the anchor plugs in the assembly, print layout and interference view; export list now 33 parts
- note: re-run checks: default, left, large, small (rod pins), thick hand, and default with `palm_cover_start=0`
- update: correct the 0.20.1 pad volume (2.2 cm3)

## [0.20.1] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: `palm_pad`: same honeycomb openings as the cover (`cover_holes2d()` shared); default pad 4.5 -> 2.2 cm3
- note: re-run checks: default, left, large, small (rod pins), thick hand, and default with `palm_cover_start=0`

## [0.20.0] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: default `palm_cover_start` 0 -> 12: the palm cover closes the whole palm by default (assumes no limb under it)
- update: document the conflict with the assumed residual-palm anatomy; `palm_cover_start = 0` restores the short cover
- note: re-run checks: default, left, large, small (rod pins), thick hand, and default with `palm_cover_start=0`

## [0.19.0] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: palm: crossbar on the wrist side of the cover opening (`cover_bar()`), carrying a seat and lip; the cover is now seated on all four edges
- new: `palm_pad`: TPU grip pad bonded to the rigid palm cover (new part, 32 parts); checked against the digits in the interference view
- note: re-run checks: default, left, large, small (rod pins), thick hand, and default / large / small with `palm_cover_start=12`

## [0.18.1] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: document the case of a user without a residual hand: whole-palm cover is available, wrist-powered actuation has no input

## [0.18.0] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- new: `palm_cover_start`: 0 keeps the cover at the end of the residual hand, a distance extends it towards the wrist (12 = whole palm)
- update: cover outline follows the limb cavity when it reaches back over it; assert the range, echo what the cover overlaps
- update: drop specks thinner than 0.1 mm from the seat outline (stray body on the large palm with a full cover)
- note: re-run checks: default, left, large, thick hand, and default / large / small (rod pins) with `palm_cover_start=12`

## [0.17.0] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- new: `palm_cover`: perforated honeycomb plate closing the palm lightening pocket (new part, 31 parts)
- update: palm: 45 deg seat and retaining lip added inside the pocket mouth (`palm_cover_seat()`); mouth trimmed to the cover outline
- update: cover in the assembled, exploded, print-layout and interference views; assert lip and seat ranges
- note: re-run checks: default, left, large, small (rod pins), thick hand with a larger wrist

## [0.16.0] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: hollow the palm block between the limb cavity and the knuckle block (`palm_lighten()`, `lighten_wall`); open to the palmar side
- note: keep the knuckle block, the thumb base and a rib around each rising tendon passage solid
- update: default palm volume 97.0 -> 65.4 cm3
- note: re-run checks: default, left, large, small (rod pins), thick hand with a larger wrist

## [0.15.3] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: tendon slot under the knuckles: half-tube (arched) roof instead of a flat one; lips and mouth unchanged
- note: re-run checks: default, left, large, small (rod pins), thick hand with a larger wrist

## [0.15.2] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: remove the round access holes under the knuckles; the narrowed tendon slot and lips stay
- note: re-run checks: default, left, large, small (rod pins), thick hand with a larger wrist

## [0.15.1] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- fix: the empty preview (F5): pre-render the tendon slot cutter so the preview CSG tree stays small (was aborting past 100000 elements)
- note: checked the preview in all five assembly views; default export and checks re-run

## [0.15.0] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: guard the tendon under the knuckles: slot mouth narrowed to `tendon_mouth_w` by `tendon_lip` lips, one access hole per joint
- update: run the closed tendon bore further into each knuckle (`bore_end_x()`); travel estimate and tendon aid follow it
- update: tendon travel estimate drops to 16.5 mm (39.6 deg of wrist flexion, was 45.7)
- update: assert the lips clear the tendon line and the mouth is narrower than the slot; echo the bore reach
- note: re-run checks: default, left, large, small (rod pins), thick hand with a larger wrist

## [0.14.0] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: enlarge the fingertip grip pads: outline follows the palmar flat of the distal phalanx to the tip (`pad_hw()`, `pad_margin`, `pad_corner`)
- note: checked that each pad lies inside the flat of its phalanx
- note: re-run checks: default, left, large, small (rod pins), thick hand with a larger wrist

## [0.13.0] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: wrist lugs and wrist pin follow the wrist size within limits (`wrist_fit`, `wrist_fit_min` 0.85, `wrist_fit_max` 1.2)
- update: rename the inputs to `lug_t_ref`, `lug_r_ref`, `wrist_pin_d_ref`, `wrist_pin_lip_ref`; `lug_t`, `lug_r`, `wrist_pin_d`, `wrist_pin_lip` are now derived
- fix: zero-thickness slivers in `thumb_prox` at `thumb_thick` 17.5: close slits between steps of the swept joint cuts
- fix: slivers in the palm lug band and degenerate faces in the gauntlet arm blend at scaled lug sizes
- update: state the required distance in the first-forearm-section assert
- update: default exports unchanged except `gauntlet` (-7 mm3); re-run checks: default, left, large, small (rod pins), thick hand with a larger wrist

## [0.12.0] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: printed finger pins and their snap features follow the digit size within limits (`pin_fit`, `pin_fit_min` 0.97, `pin_fit_max` 1.15)
- update: rename the inputs to `pin_d_ref`, `snap_lip_ref`, `snap_head_ref`, `snap_barb_ref`; `pin_d`, `snap_lip`, `snap_head_h`, `snap_barb_len` are now derived
- update: tendon line follows the pin radius (`rt`) so the wall between pin and tendon passage is kept
- update: echo the digit size factor and the resulting pin size; assert the limit range
- update: default exports unchanged; re-run checks: default, left, large, small (rod pins), thick-fingered hand (factor 1.10)

## [0.11.0] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: replace the M4 wrist screws and nuts with a printed snap pin: new part `wrist_pin` (`wrist_pin_d` 6, `wrist_pin_lip` 0.6)
- update: factor the pin geometry into `snap_pin()`; finger pin exports unchanged (checked by volume and bounds)
- update: palm lugs: barb counterbores instead of nut pockets; running-fit holes in lugs and arms
- update: assert the lug has room for the wrist pin
- note: re-run checks: default, left, large, small (rod pins, `palm_facet_depth=5`, `wrist_flex_max=54`)

## [0.10.0] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: fairing fixed by a snap fit: rails on both sides of the tensioner block, beads inside the hood walls (`hood_rail`, `hood_engage`, `hood_play`)
- update: remove the fairing mount pad, its two heat-set inserts and screws, the screw wells and bosses (`insert_d`, `insert_depth`, `aux_*`, `fair_well_d`)
- update: fairing shortened to the tensioner plus the adjuster bay (97 to 75 mm), rounded tail (`fair_nose` 5), roof follows the deck line (`fair_drop`)
- update: `fair_side` 3.8 to 4.3 to keep the hood wall whole beside the rails
- update: asserts: adjuster screw heads fit under the hood, rail fits between block and hood wall
- note: re-run checks: default, left, large, small (rod pins, `palm_facet_depth=5`, `wrist_flex_max=54`)

## [0.9.4] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: tighten the fairing around the tensioner block: `fair_side` 4.5 to 3.8, `fair_gap` 0.8 to 0.4, `fairing_h` 11.5 to 11, `fairing_exp` 2.4 to 3.2
- note: re-run checks: default, left, large, small (rod pins, `palm_facet_depth=5`, `wrist_flex_max=54`)

## [0.9.3] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: fit the fairing width to the tensioner block (`fair_side` 4.5) instead of the shell width: 71 to 57.5 mm
- update: assert the minimum `fair_side`
- note: re-run checks: default, left, large, small (rod pins, `palm_facet_depth=5`, `fairing_exp=3`, `wrist_flex_max=54`)

## [0.9.2] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: shrink the tensioner block: `act_len` 46 to 42 (end walls 7 to 5), `act_width` 50 to 48.5
- update: narrow the block's foot on the shell from 4 to 1.5 mm (`act_foot`) and roll over its top edge (`act_edge` 1.2)
- update: assert the material left over the outer channel lips; fix the actuator echo text
- note: re-run checks: default, left, large, small (rod pins, `palm_facet_depth=5`, `fairing_exp=3`, `wrist_flex_max=54`)

## [0.9.1] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: remove the `act_cover` part and its four screws; sliders are held by 45 degree lips in the channels (`act_lip`, `act_land`)
- update: lip-free loading window at the proximal end of each channel (`act_window`); chamfer the slider top edges (`slider_cham`)
- update: tendon entry through a closed hole in the distal wall instead of an open slot
- update: `fairing_h` 13 to 11.5
- new: the sliders in their channels to the interference view
- update: asserts: lip range, travel under the lips
- note: re-run checks: default, left, large, small (rod pins, `palm_facet_depth=5`, `fairing_exp=3`, `wrist_flex_max=54`)

## [0.9.0] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: integrate the tensioner body into the gauntlet: remove the `act_body` part and the raised deck (`act_body_cut()`, `deck_sink` 1.5)
- update: tensioner top about 5 mm lower; fairing follows
- update: cover fixed with four self-tapping screws in printed pilots; four heat-set inserts removed
- update: adjuster screw head channels behind the tensioner block (`adj_head_d`)
- update: `wrist_flex_max` 45 to 48: full closure now needs 45.5 degrees of wrist flexion
- update: asserts: channel floor above the cavity, adjuster head depth, pilot depth
- note: re-run checks: default, left, large, small (rod pins, `palm_facet_depth=5`, `fairing_exp=3`, `wrist_flex_max=54`)

## [0.8.1] - 2026-11-28

### 2026-11-28
#### Reference prototype (`pechand.scad`)
- update: tilt the actuation deck to follow the forearm taper (`deck_ang`, `deck_z()`); the deck front drops about 5 mm
- update: fairing roof, module clearance assert and wrist travel (`G_act`) follow the tilted deck
- update: wrist flexion needed for full closure rises from 42.2 to 43.4 degrees
- note: re-run checks: default, left, large, small (rod pins, `palm_facet_depth=5`, `fairing_exp=3`, `wrist_flex_max=50`)

## [0.8.0] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- update: fairing: lower the roof (`fairing_h` 16 to 13) by thinning the tensioner floor (1.2), cover (1.4) and roof gap (`fair_gap` 0.8)
- update: fairing: new section, an arch standing on the shell (`fair_zc`, `fair_over`) clamped at the roof; `fairing_exp` 3 to 2.4
- update: fairing: roof and width descend in one S-curve to the tail; tail rounded in plan (`fair_plan`) and in section (`fair_nose`), mouth rim rounded (`fair_lip`)
- update: fairing: screw wells and internal teardrop bosses at the mount pad; remove `fair_swoop` and its assert
- update: replace the module corner assert with `fair_inner_z()` (includes the roof rounding); assert the tail covers the mount pad
- note: re-run checks: default, left, large, small (rod pins, `palm_facet_depth=5`, `fairing_exp=3`)

## [0.7.1] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- update: gauntlet: roll over both end rims of the shell (`g_rim()`, `rim_round`) instead of a cut edge
- update: gauntlet: fade the hinge arms into the shell wall over `arm_blend_len` (48 mm) with rounded edges
- update: fairing: `fairing_h` 16.5 to 16, roof edge rounding decoupled from `edge_round` (`fair_round` 3)
- new: an assert that the gauntlet is long enough for the arm blend
- note: re-run checks: default, left, large, small (rod pins, `palm_facet_depth=5`)

## [0.7.0] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- update: remove the `palm_cover` part, its pocket, screw pilots and `lid_shape()`
- update: replace the open dorsal grooves with closed straight tendon runs and an access window (`access_d`) at each bend
- update: drop the palm cover from the part list, print layout, interference view, export script, BOM and assembly steps (31 parts)
- update: lower the palm: `palm_back_z` 17 to 13, `palm_dorsal_t` 5.5 to 4.6, dorsal runs get their own depth (`run_roof` 1.2)
- note: re-run checks: default, left, large, small (rod pins, `palm_facet_depth=5`)

## [0.6.1] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- update: narrow the palm to the finger row (`palm_width` 82 to 72), removing the flat cheeks beside the outer fingers
- update: retune the thumb for the narrower palm: `thumb_standoff` 6.5 to 9, `thumb_opposition` 30 to 26
- update: narrow the palm cover to fit the flat facet: tendon exits drawn towards the centre line (`cover_pinch` 0.66),
  thumb exit placed just radial of the index exit, `palm_facet_depth` 2.5 to 4, `edge_round` 2.5 to 1.5
- new: `facet_half()` and an assert that the cover is not wider than the flat dorsal facet
- note: re-run checks: default, left, large, small (rod pins, `palm_facet_depth=5`)

## [0.6.0] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- update: bring the palm top down to finger-top height before the knuckle face and round that edge
  (`knuckle_round` 2.5 mm; `zf()` now has facet, ramp, level run and round-over)
- update: slope the root of every hinge knuckle (`tongue2d()`), so no square block stands above the palm edge
- new: asserts for the remaining extension stop face and the ramp length
- note: re-run checks: default, left, large, small with rod pins; add `assets/previews/pechand-knuckles.png`

## [0.5.4] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- update: fill the groove between the palm's lower lip and the wrist lug foot: the lug hull now includes
  the lip's bed strip, so both form one bed face (`palm_lug()`, `palm_back_solid()`)
- note: keep the inner rims of the lug discs square (`pill_disc(..., ysides)`), since that face is merged with the shell
- note: re-run checks: default, left, large, small with rod pins; add `assets/previews/pechand-wrist-lug-underside.png`

## [0.5.3] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- update: carry the palm's wrist-end shell section back to the pivot inside the lug outline (`palm_lug_band()`),
  so the curved lower lip of the shell runs on into the ears
- update: extend the limb cavity cut back through the lugs so their inner faces follow the cavity surface
- note: re-run checks: default, left, large, small with rod pins; refresh `assets/previews/pechand-wrist-lug-inside.png`

## [0.5.2] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- update: rebuild the palm wrist lugs as extensions of the side wall: hull of the pivot disc with a patch
  of the real wall surface (`palm_lug()`), replacing the plate-plus-blend of 0.5.1
- update: round the rims of the lug pivot discs and gauntlet hinge arms (`pill_disc()`, `edge_r` 1.2 mm)
- update: round the lug bed foot; it relies on the final bed cut for its flat face
- note: re-run checks: default, left, large, small with rod pins; add `assets/previews/pechand-wrist-lug-inside.png`

## [0.5.1] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- update: blend the palm wrist lugs into the side walls over `lug_blend_len` (26 mm) instead of a plate standing off the shell
- update: shorten the lug's bed foot behind the pivot so its rear edge is no longer square
- note: re-run checks: default, left, large, small with rod pins; add `assets/previews/pechand-wrist-lug.png`

## [0.5.0] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- update: lower the knuckles so the open fingers lie flush with the palm underside: `mcp_axis_z` 3 to -5,
  `palm_thick` 24 to 16 (bed plane unchanged), `thumb_pos_z` 0 to -4
- new: a dorsal knuckle ramp (`knuckle_ramp_len`, `palm_back_z`); the cover facet keeps its height over the limb
- update: cut the finished palm on the bed plane so pitched hinge knuckles cannot dip below it
- new: asserts for the ramp/cover relationship and for finger flats below the bed plane
- note: re-run checks: default, left, large, small with rod pins; add `assets/previews/pechand-side.png`

## [0.4.1] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- update: replace the stepped chin blocks under the knuckles with one chin that follows the palm section
  and meets the bed plane through a 45 degree chamfer (`chin2d()`, `chin_edge`, `chin_drop`)
- update: extend the palm knuckle sweep cut to the bed plane so no ledge is left under the fingers
- note: re-run checks: default, left, large, small with rod pins
- new: `assets/previews/pechand-palm-underside.png`

## [0.4.0] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- new: printed hinge pins: `<digit>_pin`, `thumb_base_pin`, `knuckle_pin_r`, `knuckle_pin_u` (`pin_make()`)
- new: `pin_style` (`snap` default, `rod`), `snap_lip`, `snap_head_h`, `snap_barb_len`, `pin_flat_ratio`
- update: cut snap pin counterbores in the ear faces; all pin holes become running fits in snap style
- update: change defaults: `pin_d` 3 to 3.5, `tendon_axis_offset` 3.6 to 3.8, little finger thickness 12.5 to 13
- new: the pins to the print layout and to `tests/export_parts.sh` (32 parts)
- note: record the Phoenix snap pin idea in `docs/third-party.md`
- note: re-run checks: default, left, large, default with rod pins, small with rod pins

## [0.3.2] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- new: `edge_round` (soft `zmax` clamp in `ring()`) for the palm facet and fairing roof edges
- new: `rim_round`: roll over the palm's proximal rim
- update: round the top of the wrist lugs; make the thumb mound fuller
- update: change `palm_exp` default from 3.6 to 3.0 for a rounder palm section
- note: re-run export, mesh and interference checks (default, left, small, large)

## [0.3.1] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- update: blend the thumb base into the radial palm wall with a tapered mound (`thumb_stub()`)
- new: derived `thenar_r0`, `thenar_z0`, `thenar_len` and an assert; the mound passes above the strap slot
- note: re-run export, mesh and interference checks (default, left, small, large)
- new: `assets/previews/pechand-thumb-base.png`

## [0.3.0] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- new: a cupped rest posture: `mcp_rest_flex`, `pip_rest_flex`, `thumb_ip_rest_flex`.
- update: lower the knuckle axis (`mcp_axis_z` 8 → 3) and thin the knuckle block (`palm_thick` 28 → 24)
  so the fingers close to within 6–13 mm of the palm.
- update: re-angle the thumb (abduction/pitch/opposition 30/30/30, travel 45/50) so its pad meets the
  index pad near pose 0.74; echo grip aperture, pinch pose and fingertip-to-palm gap.
- update: round the fingertips down to the pad.
- update: replace the box-shaped motor envelope and auxiliary pad with a `fairing` part: a
  forearm-wide hood over the module, sized by `fairing_h` and `fairing_bay`.
- update: check the thumb/index pair only up to pose 0.5 in `tests/export_parts.sh`
  (`interference_pinch_pair`); add fairing pairs to the interference view.
- update: update `docs/pechand-reference.md`, `TODO.md`, `CLAUDE.md` and previews.

## [0.2.0] - 2026-11-27

### 2026-11-27
#### Reference prototype (`pechand.scad`)
- new: `TODO.md` with the reference-prototype design brief and a progress checklist.
- new: `openscad/pechand.scad`: standalone, fully parametric wrist-powered hand (palm, four
  two-segment fingers, thumb, gauntlet, tensioner module, covers, pads, calibration coupon)
  with assembled, exploded, section, print-layout, part and interference views.
- new: `tests/export_parts.sh`, `tests/check_mesh.py` and `tests/check_interference.py`.
- new: `docs/pechand-reference.md` (architecture, parameters, BOM, assembly, printing,
  coupon, bench-test plan, motorisation strategy, limitations, checks performed).
- update: adapt `CLAUDE.md` to the standalone reference prototype and its conventions.
- new: reference-prototype note to `docs/third-party.md`; add previews under `assets/previews/`.

## [0.1.0] - 2026-05-16

### 2026-05-16
#### Legacy multi-file model
- update: rebuild `openscad/unlimbitedphoenix_parts/3tensionpins.scad` as clean parametric
  OpenSCAD: three rounded-bar pins (stadium prism, 3.80 × 30.00 × 4.30 mm) spaced
  9.15 mm apart, replacing the corrupted polyhedron mesh from the original export.
  Module name `Tensionpins3()` preserved for assembly compatibility.

### 2026-05-15
#### Legacy multi-file model
- update: rewrite `parts/finger.scad` from scratch: replace all Flexy-Beast geometry with
  clean parametric modules inspired by Phoenix Hand joint style.
- update: two-phalanx design: `phalanx_proximal` (body + tongue at distal end) and
  `phalanx_distal` (C-shaped socket carved into body, walls connected to body).
- update: coordinate convention (+X distal, +Y dorsal, +Z pin axis) matches `modules/hinges.scad`.
- update: pin holes in Z direction: MCP (mcp_hole_d, at X = MCP_FD/2) and PIP (joint_hole_d,
  at X = length − PIP_FD/2 through tongue).
- update: tendon channel on palmar face (Y ≈ 0) and elastic return channel on dorsal face in
  both phalanges.
- update: `finger_make()` normalises pp_ratio + dp_ratio to two phalanges; mp_ratio unused.
- new: Phoenix Hand attribution to `docs/third-party.md`.

### 2026-05-14
#### Legacy multi-file model
- update: replace Flexy-Beast `minkowski(fingerbasesolid)` distal phalanx with a `hull()` that tapers from a `rounded_box` full cross-section to a small ellipsoid at the tip.
- new: `TIP_WIDTH_RATIO = 0.28` and `TIP_HEIGHT_RATIO = 0.35` named constants at the top of `fingertip()` module for easy ratio tuning.
- new: `use <../modules/rounded-box.scad>` to `parts/finger.scad`.
- update: remove now-unused `fingertip_edge_r` and `fingertip_cap_scale` parameters from `parameters.scad`.
- update: tendon channel subtraction verified: channel still intersects the hull body through `fingertip_curved_solid`.

#### Legacy multi-file model
- update: remove large cylinder intersection from `fingertip` module that clipped the minkowski-rounded distal face into a flat rim.
- update: expose the natural `fingerbasesolid` distal dome; all fingertip edges are now smoothly rounded by the minkowski ellipsoid.
- update: parametric `fingertip_edge_r` and `fingertip_cap_scale` in `parameters.scad` continue to control rounding intensity.

#### Legacy multi-file model
- update: replace finger phalanx cross-section with a direct copy of Flexy-Beast `fingerbasesolid` geometry.
- update: scale copied module to actual phalanx dimensions via `phalanx_body(len, w, h)` wrapper.
- update: retain tendon channels, elastic channels, and pin bores from previous implementation.
- new: temporary `comparison.scad` for side-by-side visual evaluation against Flexy-Beast reference.
- update: update `docs/third-party.md` with Flexy-Beast attribution and correct Cyborg Beast entry.

### 2026-05-12
#### Legacy multi-file model
- new: a middle-phalanx-specific pin-hole relief scale parameter.
- update: increase pin-hole edge relief on the middle phalanx while keeping other segments lighter.
- update: regenerate previews for middle-phalanx pin-hole inspection.

#### Legacy multi-file model
- update: replace connector lower-corner reliefs with pin-hole edge reliefs.
- new: short conical reliefs at both side openings of each finger phalanx pin hole.
- update: regenerate the hand preview after pin-hole edge smoothing.

#### Legacy multi-file model
- new: a small connector-zone relief radius parameter for finger phalanges.
- new: rounded lower-corner reliefs near finger connector zones to reduce sharp 90-degree edges.
- update: regenerate the hand preview after connector-zone smoothing.

#### Legacy multi-file model
- update: match the middle phalanx lower-body thickness to the proximal phalanx.
- update: remove the unused middle phalanx height ratio parameter.
- update: regenerate the hand preview with the fuller middle phalanx.

#### Legacy multi-file model
- new: a middle phalanx height ratio parameter.
- update: reduce middle phalanx height while preserving its length and width.
- update: regenerate the hand preview with the lower middle phalanx.

#### Legacy multi-file model
- update: remove raised fingertip texture from the copied Cyborg Beast fingertip geometry.
- update: regenerate the hand preview with smooth fingertip ends.

#### Legacy multi-file model
- update: replace edited finger geometry with copied Anthropometric Cyborg Beast finger modules.
- update: restore original fingertip grip texture and internal copied geometry.
- note: keep PEC wrappers limited to scale, placement, connector visibility, and Customizer-compatible module names.

#### Legacy multi-file model
- update: remove raised grip texture from the bottom of the Cyborg Beast-derived fingertips.
- update: regenerate the finger preview with smooth fingertip bottoms.

#### Legacy multi-file model
- update: replace PEC finger body geometry with copied and adapted Anthropometric Cyborg Beast phalanx and fingertip forms.
- update: preserve existing finger, thumb, connector pin, and Customizer module interfaces.
- update: regenerate the finger preview with the Cyborg Beast-derived finger shape.

#### Legacy multi-file model
- update: refine finger phalanx proportions using anthropometric Cyborg Beast reference measurements.
- new: narrowed joint shoulders, side scallops, fingertip dome shaping, and pulp grip texture.
- update: document Anthropometric Cyborg Beast as reference-only third-party material.

#### Legacy multi-file model
- update: align finger connector pins to actual transformed phalanx hinge centers.
- update: align thumb connector pin to the transformed base phalanx hinge center.
- fix: connector space mismatch between proximal, middle, and distal phalanges.

#### Legacy multi-file model
- update: replace square connector pull tab with a rounded paddle tab.
- new: shallow side grip relief to the connector pull tab.

#### Legacy multi-file model
- update: refine Phoenix-style connector pin endings.
- new: rounded pull tabs, rounded stop ends, and tapered insertion tips.
- new: connector ending parameters for tab rounding, stop size, and tip taper.

#### Legacy multi-file model
- update: replace subtractive connector grooves with raised retention ribs.
- update: connect Phoenix-style pull tabs to pin shafts using hull geometry.
- fix: connector pins rendering as disconnected parts.

#### Legacy multi-file model
- new: Customizer toggles for proximal, middle, and distal finger phalanges.
- new: Customizer toggles for thumb base and distal phalanges.
- update: thread part visibility flags through `finger()` and `thumb()` modules.

#### Legacy multi-file model
- update: move preview visibility toggles into `main.scad` so OpenSCAD Customizer shows checkboxes.
- note: keep dimensional parameters in `parameters.scad`.

#### Legacy multi-file model
- new: Phoenix-style parametric connector pin option based on UnLimbited Phoenix reference.
- new: connector style and tab/groove parameters to the Customizer.
- update: document Team UnLimbited Phoenix Hand third-party attribution.

#### Legacy multi-file model
- new: OpenSCAD Customizer toggles for socket, wrist connector, palm, fingers, thumb, and connector pins.
- update: wire connector visibility through `finger()` and `thumb()` from `main.scad`.
- update: group central parameters into Customizer sections.

#### Legacy multi-file model
- new: PEC-owned finger connector pin and cap modules.
- new: visible hinge connector pins between finger segments.
- new: matching thumb connector pin.
- new: printable `finger-connector-pin.scad` part entry file.
- new: connector dimensions to central parameters.

#### Legacy multi-file model
- update: make finger tendon and elastic channel offsets proportional to segment thickness.
- fix: inconsistent channel placement across varied finger sizes and the thumb.

#### Legacy multi-file model
- new: more human-like finger shaping with oval phalanges and natural taper.
- new: dorsal joint pads, palm creases, fingertip pulp, and fingernail detail.
- new: slight resting curvature across the finger segments.
- new: parameter overrides to `finger()` and vary finger lengths in the main hand assembly.
- update: rebuild thumb from PEC-owned human-shaped finger segment modules for visual consistency.
- new: rendered preview image for the human-shaped fingers and thumb.
- new: parameters for nail, pulp, crease, joint pad, and curvature tuning.

#### Legacy multi-file model
- update: refine PEC finger hinges into alternating fork and center leaf geometry.
- new: hinge fork, leaf, and gap parameters.
- new: dorsal and palm-side flats to finger phalanges.
- new: progressive phalange tapering for a more finger-like form.

#### Legacy multi-file model
- new: porting reference finger concepts into PEC-owned geometry.
- update: replace rectangular finger segments with rounded cylindrical phalanges.
- new: PEC finger hinge barrels, washer lips, pin holes, tendon tunnels, elastic tunnels, and a hinged tip base.
- new: finger hinge and tunnel parameters to the central parameter file.

#### Legacy multi-file model
- update: remove direct adapter modules for the Danger Creations reference file.
- update: clarify that PEC HAND assemblies must use project-owned OpenSCAD modules.
- update: mark the third-party finger file as reference material only.

#### Legacy multi-file model
- new: visible README attribution for Knick's finger v3.5.5.
- update: clarify third-party license handling in the README license section.

#### Legacy multi-file model
- new: PEC adapter modules for the Danger Creations finger source.
- update: document third-party attribution and license constraints.
- note: verify upstream Danger Creations finger renders with OpenSCAD `2026.04.26`.

#### Legacy multi-file model
- update: refine fingers into proximal, middle, and tip segments.
- update: refine thumb into base and tip segments.
- new: hinge knuckle and tendon channel helpers.
- new: segment ratio and tendon channel parameters.

#### Legacy multi-file model
- update: switch pinned OpenSCAD runtime to snapshot `2026.04.26`.
- update: update README and AGENTS commands to use `tools/bin/openscad`.
- note: verify extracted OpenSCAD snapshot reports version `2026.04.26`.

#### Legacy multi-file model
- update: install repo-local OpenSCAD 2021.01 AppImage runtime.
- new: OpenSCAD wrapper script under `tools/bin/openscad`.
- update: ignore downloaded OpenSCAD runtime artifacts.

#### Legacy multi-file model
- new: initial GitHub README for PEC HAND.
- new: repository-specific contributor and agent guidelines.
- update: scaffold parametric OpenSCAD project structure.
- new: starter preview assembly and reusable geometry modules.
- new: project version marker to `openscad/main.scad`.
