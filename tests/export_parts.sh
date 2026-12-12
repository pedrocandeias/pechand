#!/usr/bin/env sh
# pechand-version: 0.66.0 (2026-12-11)
# Export every printable part of openscad/pechand.scad as STL (export quality,
# print orientation), then run the mesh checks and the pose interference check.
# Usage: tests/export_parts.sh [output_dir] [extra openscad args, e.g. -D 'side="left"']
# OPENSCAD selects the binary (default: tools/bin/openscad).
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
OPENSCAD=${OPENSCAD:-"$ROOT/tools/bin/openscad"}
OUT=${1:-"$ROOT/exports"}
[ $# -gt 0 ] && shift
SCAD=${PECHAND_SCAD:-"$ROOT/openscad/pechand.scad"}   # PECHAND_SCAD selects another model file (e.g. openscad/pechandv2.scad)
# the tensioner parts are replaced by the tendon carriage and cable hanger in the transhumeral variant,
# and by the forearm housing with its tray, servo drum and elbow pin, and the upper arm's lid, in the shoulder variant;
# the servo pod adds its button cap where the model has one (not openscad/pechandv2.scad)
ACT="act_slider act_cover"
case "$*" in *humeral*) ACT="tendon_carriage cable_hanger forearm" ;; *shoulder*) ACT="forearm forearm_cover upper_cover servo_drum elbow_pin shoulder_cap" ;; *elbow*) ACT="$ACT forearm" ;; *servo*) ACT="servo_tray servo_cover servo_drum$(grep -q 'module button_cap_make' "$SCAD" && echo ' button_cap')$(grep -q 'module tendon_comb_make' "$SCAD" && echo ' tendon_comb' || true)" ;; esac
PARTS="palm palm_cover palm_plate gauntlet $ACT coupon coupon_lid"
for d in index middle ring little thumb; do PARTS="$PARTS ${d}_prox ${d}_dist ${d}_pad ${d}_pin"; done
PARTS="$PARTS thumb_swivel thumb_swivel_pin thumb_base_pin knuckle_pin_r knuckle_pin_u wrist_pin"
# 2.0 (openscad/pechandv2.scad): printed caps over the elastic knot pockets
grep -q 'module elastic_cap_make' "$SCAD" && PARTS="$PARTS elastic_cap"
mkdir -p "$OUT"
# which model the parts come from: its version, the git commit, and the -D overrides used
{ grep -o 'pechand_version = "[^"]*"' "$SCAD" | head -1
  echo "commit $(git -C "$ROOT" rev-parse --short HEAD 2>/dev/null || echo unknown)$(git -C "$ROOT" diff --quiet -- openscad/pechand.scad 2>/dev/null || echo ' (with uncommitted changes)')"
  echo "options: $*"; } >"$OUT/VERSION.txt"
for p in $PARTS; do
    "$OPENSCAD" --backend Manifold -o "$OUT/$p.stl" -D 'view="part"' -D "part=\"$p\"" \
        -D 'quality="export"' "$@" "$SCAD" >"$OUT/$p.log" 2>&1 &
done
wait
for p in $PARTS; do
    [ -s "$OUT/$p.stl" ] || { echo "export failed: $p"; cat "$OUT/$p.log"; exit 1; }
    if grep -E "^(ERROR|WARNING)" "$OUT/$p.log"; then echo "messages in $p.log"; exit 1; fi
done
set -- "$@" # keep extra args for the interference runs
python3 "$ROOT/tests/check_mesh.py" $(for p in $PARTS; do echo "$OUT/$p.stl"; done)
# Interference: the view is empty when no listed pair of parts overlaps.
# The thumb and index meet by design near the pinch pose (echoed by the model), so
# that pair is only checked up to pose 0.5; all other pairs are checked to pose 1.
for c in 0 0.25 0.5 0.75 1; do
    : >"$OUT/_interference_$c.stl"
    PAIR=true; case $c in 0.75|1) PAIR=false ;; esac
    "$OPENSCAD" --backend Manifold -o "$OUT/_interference_$c.stl" -D 'view="interference"' \
        -D "pose=$c" -D "interference_pinch_pair=$PAIR" "$@" "$SCAD" >"$OUT/_interference_$c.log" 2>&1 || true
done
python3 "$ROOT/tests/check_interference.py" "$OUT"/_interference_*.stl
rm -f "$OUT"/_interference_*.stl "$OUT"/_interference_*.log "$OUT"/*.log
# every source file must carry a version stamp (tools/version.py)
(cd "$ROOT" && python3 tools/version.py check)
# the documents must still match the model, the firmware and the boards (tests/check_docs.py)
(cd "$ROOT" && python3 tests/check_docs.py)
