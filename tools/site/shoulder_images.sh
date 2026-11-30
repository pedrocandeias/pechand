#!/usr/bin/env sh
# pechand-version: 0.49.0 (2026-11-30)
# Web-sized copies of the shoulder-variant renders for shoulder.html (assets/site/shoulder/).
# Run from the repository root after the renders in assets/renders/ and assets/assembly/ change.
# Images that do not exist yet are skipped, so the page can be filled step by step.
set -eu
OUT=assets/site/shoulder
mkdir -p "$OUT"
jpg() {  # source, name, geometry
    [ -f "$1" ] || { echo "skip (missing): $1"; return 0; }
    convert "$1" -resize "$3" -quality 85 "$OUT/$2.jpg" && echo "$OUT/$2.jpg"
}
jpg assets/renders/pechand-shoulder-open.png        open        1600x1000
jpg assets/renders/pechand-shoulder-closed.png      closed      1600x1000
jpg assets/renders/pechand-shoulder-person-front.png person-front 800x1000
jpg assets/renders/pechand-shoulder-person-back.png  person-back  800x1000
jpg assets/renders/pechand-shoulder-person-elbow.png person-elbow 800x1000
jpg assets/renders/pechand-shoulder-person-fit.png   fit          1600x1000
jpg assets/renders/pechand-shoulder-person-fit-body2.png fit-body2 1600x1000
jpg assets/renders/pechand-shoulder-body-front.png  body-front  800x1000
jpg assets/renders/pechand-shoulder-body-side.png   body-side   800x1000
for f in assets/assembly/pechand-shoulder-*.png assets/renders/pechand-shoulder-detail-*.png assets/renders/pechand-shoulder-exploded*.png \
         assets/renders/pechand-shoulder-housing-*.png assets/renders/pechand-shoulder-elbow-*.png assets/renders/pechand-shoulder-arm-*.png \
         assets/renders/pechand-shoulder-hinge*.png; do
    [ -f "$f" ] || continue
    n=$(basename "$f" .png | sed 's/^pechand-shoulder-//')
    jpg "$f" "$n" 1400x900
done
