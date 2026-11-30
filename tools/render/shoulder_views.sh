#!/usr/bin/env sh
# pechand-version: 0.50.0 (2026-11-30)
# Export the shoulder variant for tools/render/shoulder_views.py: the scene of export_scene.sh plus
# params.json with the hinge dimensions the views need (elbow and shoulder axes, lock holes).
# Usage: tools/render/shoulder_views.sh <scene_dir> [extra openscad args]
# OPENSCAD selects the binary (default: tools/bin/openscad).
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
OPENSCAD=${OPENSCAD:-"$ROOT/tools/bin/openscad"}
OUT=${1:?output directory}
shift
export OPENSCAD
"$ROOT/tools/render/export_scene.sh" "$OUT" -D 'arm_style="shoulder"' "$@"
SCAD="$OUT/_params.scad"
cat "$ROOT/openscad/pechand.scad" >"$SCAD"
cat >>"$SCAD" <<'EOF'
echo(PARAMS = [elbow_dist, su_zb, su_zt, sf_lock_p, lock_r, sf_lock_a, lock_step, lock_n, g_d1 + sh_off, sh_zc, z_cut, sf_d0, sf_d1, lock_hole_d, g_d0, nut_h, su_zb * cos(carry_angle) - (lock_r + lock_tab_r) * sin(carry_angle) - sf_ct - nut_h, carry_angle, sf_ct]);
EOF
"$OPENSCAD" -o "$OUT/params.echo" -D 'view="none"' -D 'arm_style="shoulder"' "$@" "$SCAD" >/dev/null 2>&1
python3 - "$OUT" <<'PY'
import json, sys
out = sys.argv[1]
line = next(l for l in open(out + "/params.echo") if l.startswith("ECHO: PARAMS = "))
v = json.loads(line[len("ECHO: PARAMS = "):])
keys = ["elbow_dist", "su_zb", "su_zt", "lock_p", "lock_r", "lock_a", "lock_step", "lock_n", "shoulder_x", "sh_zc",
        "z_cut", "sf_d0", "sf_d1", "lock_hole_d", "g_d0", "nut_h", "lock_z0", "carry_angle", "carry_offset"]
json.dump(dict(zip(keys, v)), open(out + "/params.json", "w"), indent=1)
print("params", out + "/params.json")
PY
rm -f "$SCAD" "$OUT/params.echo"
