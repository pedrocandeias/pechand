#!/bin/sh
# pechand-version: 0.50.0 (2026-11-30)
# Checks and outputs of the electronics boards (electronics/kicad/pechand-board: ATtiny3224, both hands;
# pechand-board-xiao: the earlier XIAO ESP32 board), with KiCad 10:
#   tools/electronics/board_outputs.sh [name ...]  (from the repository root; default: both)
# KICAD_CLI defaults to the Flatpak; set it to another kicad-cli (10.0 or newer) if needed.
# Writes, under each project folder:
#   checks/erc.rpt, checks/drc-milling.rpt, checks/drc-pcb-maker.rpt
#   fab/   Gerbers, Excellon drill, BOM (CSV), position file (CSV) for a PCB maker
#   mill/  copper, outline, engraving and drill for CNC milling (Gerber + Excellon + SVG)
# and the renders assets/electronics/board-front.png, board-back.png (board-xiao-*.png for the XIAO board).
# Exits non-zero if ERC or either DRC finds a violation.
set -eu
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
CLI=${KICAD_CLI:-"flatpak run --command=kicad-cli org.kicad.KiCad"}
fail=0
NAMES=${*:-pechand-board pechand-board-xiao}
for N in $NAMES; do
P="$ROOT/electronics/kicad/$N"
[ -f "$P/$N.kicad_pcb" ] || continue
R=$(echo "$N" | sed 's/^pechand-board/board/')
mkdir -p "$P/checks" "$P/fab" "$P/mill" "$ROOT/assets/electronics"

$CLI sch erc --exit-code-violations -o "$P/checks/erc.rpt" "$P/$N.kicad_sch" || fail=1

# DRC with each rule set: the board is checked in a scratch copy of the project that carries that rule file
for set in milling pcb-maker; do
  T=$(mktemp -d "$ROOT/exports/_drc.XXXXXX")
  cp "$P/$N.kicad_pcb" "$P/$N.kicad_pro" "$P/$N.kicad_sch" "$P/fp-lib-table" "$P/sym-lib-table" "$P/pechand.kicad_sym" "$T/"
  cp -r "$P/pechand.pretty" "$T/"
  cp "$P/rules-$set.kicad_dru" "$T/$N.kicad_dru"
  $CLI pcb drc --schematic-parity --severity-error --severity-warning --exit-code-violations \
      -o "$P/checks/drc-$set.rpt" "$T/$N.kicad_pcb" || fail=1
  rm -rf "$T"
done

# PCB maker: Gerbers (copper side = F.Cu), drill, BOM, positions of the SMD parts
rm -f "$P"/fab/*
$CLI pcb export gerbers --use-drill-file-origin -l F.Cu,F.Mask,F.Paste,F.SilkS,B.SilkS,Edge.Cuts --no-protel-ext -o "$P/fab/" "$P/$N.kicad_pcb" >/dev/null
$CLI pcb export drill --format excellon --drill-origin plot --excellon-separate-th --generate-map --map-format gerberx2 -o "$P/fab/" "$P/$N.kicad_pcb" >/dev/null
$CLI sch export bom --fields 'Reference,Value,Footprint,${QUANTITY},${DNP}' --labels 'Refs,Value,Footprint,Qty,DNP' \
    --group-by Value,Footprint -o "$P/fab/$N-bom.csv" "$P/$N.kicad_sch" >/dev/null
$CLI pcb export pos --side front --format csv --units mm --smd-only --use-drill-file-origin -o "$P/fab/$N-pos.csv" "$P/$N.kicad_pcb" >/dev/null

# Milling: copper (seen from the copper side), outline, V-bit engraving of the logo (on the
# non-copper face, so mirrored as seen from that face), and the drills, as Gerber/Excellon and SVG
rm -f "$P"/mill/*
$CLI pcb export gerbers --use-drill-file-origin -l F.Cu,Edge.Cuts,User.1 --no-protel-ext -o "$P/mill/" "$P/$N.kicad_pcb" >/dev/null
$CLI pcb export drill --format excellon --drill-origin plot -o "$P/mill/" "$P/$N.kicad_pcb" >/dev/null
for l in F.Cu Edge.Cuts; do
  $CLI pcb export svg --mode-single --exclude-drawing-sheet --page-size-mode 2 --black-and-white -l "$l,Edge.Cuts" \
      --drill-shape-opt 2 -o "$P/mill/$N-$(echo $l | tr . _).svg" "$P/$N.kicad_pcb" >/dev/null
done
$CLI pcb export svg --mode-single --exclude-drawing-sheet --page-size-mode 2 --black-and-white --mirror -l User.1,Edge.Cuts \
    -o "$P/mill/$N-engrave-mirrored.svg" "$P/$N.kicad_pcb" >/dev/null

# renders of both faces
$CLI pcb render --side top --quality high -w 2400 -h 800 --zoom 2.4 -o "$ROOT/assets/electronics/$R-front.png" "$P/$N.kicad_pcb" >/dev/null
$CLI pcb render --side bottom --quality high -w 2400 -h 800 --zoom 2.4 -o "$ROOT/assets/electronics/$R-back.png" "$P/$N.kicad_pcb" >/dev/null

grep -h -E "^\*\* Found|violations|unconnected" "$P"/checks/*.rpt || true
done
exit $fail
