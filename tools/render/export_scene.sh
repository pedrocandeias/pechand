#!/usr/bin/env sh
# pechand-version: 0.66.0 (2026-12-11)
# Export the parts of openscad/pechand.scad for rendering: one STL per part in the frame it
# moves with, plus frames.json with the joint matrices of a pose sweep (0 = open, 1 = closed).
# Usage: tools/render/export_scene.sh <output_dir> [extra openscad args, e.g. -D 'arm_style="elbow"']
# Append --v2-wrist after the output directory for the PEC HAND 2.1 wrist illustrations (openscad/pechandv21.scad, the 2.0 model until 0.66.0).
# OPENSCAD selects the binary (default: tools/bin/openscad).
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
OPENSCAD=${OPENSCAD:-"$ROOT/tools/bin/openscad"}
OUT=${1:?output directory}
shift
mkdir -p "$OUT"
SCAD="$OUT/_scene.scad"
if [ "${1:-}" = "--v2-wrist" ]; then
    # The person and studio illustrations use the right, body-powered wrist with flexure joints.
    shift
    cat "$ROOT/openscad/pechandv21.scad" "$ROOT/tools/render/scene_v2_wrist.scad" >"$SCAD"
    PARTS="palm palm_cover palm_plate gauntlet act_sliders act_cover pins_wrist"
    for d in index middle ring little thumb; do PARTS="$PARTS ${d}_prox ${d}_dist ${d}_pad"; done
else
    cat "${PECHAND_SCAD:-$ROOT/openscad/pechand.scad}" "$ROOT/tools/render/scene_export.scad" >"$SCAD"
    ACT="act_sliders act_cover"
    SERVO="servo_tray servo_cover button_cap servo_drum0 aid_servo aid_shaft aid_pcb aid_board aid_metal aid_pads aid_charger aid_connectors aid_battery aid_tape aid_leadp aid_leadn aid_nut aid_podscrew aid_sscrew0 aid_coverscrew aid_button aid_switch aid_wirep aid_wiren aid_wires aid_wirel"
    SHOULDER="forearm forearm_cover upper_cover aid_sleeve shoulder_cap pins_elbow pins_shoulder servo_drum0 aid_servo aid_shaft aid_pcb aid_board aid_metal aid_pads aid_charger aid_connectors aid_battery aid_tape aid_leadp aid_leadn aid_button aid_switch"
    case "$*" in *servo_count=1*) ;; *) SHOULDER="$SHOULDER servo_drum1" ;; esac
    case "$*" in *humeral*) ACT="tendon_carriage forearm pins_elbow" ;; *shoulder*) ACT="$SHOULDER" ;; *elbow*) ACT="$ACT forearm pins_elbow" ;; *servo_count=1*) ACT="$SERVO" ;; *servo*) ACT="$SERVO servo_drum1 aid_sscrew1" ;; esac
    PARTS="palm palm_cover palm_plate gauntlet $ACT pins_knuckle pins_wrist thumb_swivel pins_thumb"
    case "$*" in *'servo_input="wrist"'*) PARTS="$PARTS aid_sensor aid_magnet aid_cable" ;; *'servo_input="emg"'*) PARTS="$PARTS aid_sensor aid_electrode aid_cable" ;; esac
    for d in index middle ring little thumb; do PARTS="$PARTS ${d}_prox ${d}_dist ${d}_pad ${d}_pinviz"; done
fi
for p in $PARTS; do
    "$OPENSCAD" --backend Manifold -o "$OUT/$p.stl" -D 'view="part"' -D 'part="none"' \
        -D "scene_part=\"$p\"" -D 'quality="export"' "$@" "$SCAD" >"$OUT/$p.log" 2>&1 &
done
"$OPENSCAD" -o "$OUT/frames.echo" -D 'view="part"' -D 'part="none"' -D 'scene_part="frames"' "$@" "$SCAD" >"$OUT/frames.log" 2>&1
wait
for p in $PARTS; do [ -s "$OUT/$p.stl" ] || { echo "export failed: $p"; cat "$OUT/$p.log"; exit 1; }; done
python3 - "$OUT" <<'PY'
import json, sys
out = sys.argv[1]
with open(out + "/frames.echo") as stream:
    values = {}
    for line in stream:
        for name in ("SCENE", "GFACTS"):
            prefix = "ECHO: " + name + " = "
            if line.startswith(prefix):
                values[name] = json.loads(line[len(prefix):])
frames = values["SCENE"]
keys = ["pose", "gauntlet", "prox", "dist", "tendons", "tendon_d"]
if "GFACTS" in values:
    keys.append("wrist_deg")
    facts = ["sections", "pad_t", "shell_t", "g_zcut", "g_d0", "g_d1", "strap_w", "strap_t", "strap_x", "stump_len", "z_cut"]
    with open(out + "/gauntlet.json", "w") as stream:
        json.dump(dict(zip(facts, values["GFACTS"], strict=True)), stream)
else:
    keys.extend(["carriage", "pod", "trunk", "swivel"])
with open(out + "/frames.json", "w") as stream:
    json.dump([dict(zip(keys, frame, strict=True)) for frame in frames], stream)
print(len(frames), "frames")
PY
rm -f "$OUT"/*.log "$OUT/frames.echo" "$SCAD"
