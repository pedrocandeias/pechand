#!/usr/bin/env python3
# pechand-version: 0.50.0 (2026-11-30)
"""Mechanical checks that the documents still match the model, the firmware and the boards.

Usage: python3 tests/check_docs.py   (from the repository root; exit 1 if anything is stale)

What it checks (the rules behind it are in README.md, "Keeping the documents in step"):
  1. Links and images in the Markdown documents and the HTML pages point to files that exist.
  2. Every part ID of openscad/pechand.scad (the `part` list) is named in docs/pechand-reference.md.
  3. Every single-value row of the reference's parameter table states the same default as the model.
  4. The pins in firmware/pechand_wrist/config.h that the electronics document names are the ones
     it names (only for the pin macros the document mentions).
  5. Every KiCad project folder under electronics/kicad/ is named in docs/pechand-electronics.md.
It cannot judge prose: a sentence can still be out of date. The review list in the README covers that.
"""
import glob
import os
import re
import sys

problems = []


def read(p):
    return open(p, encoding="utf-8").read()


# 1. links and images
for doc in glob.glob("*.md") + glob.glob("docs/*.md") + glob.glob("*.html"):
    text = read(doc)
    targets = re.findall(r"\]\(([^)\s]+)\)", text) + re.findall(r'(?:src|href)="([^"]+)"', text)
    for t in targets:
        if re.match(r"^(https?:|mailto:|#|data:)", t):
            continue
        path = os.path.normpath(os.path.join(os.path.dirname(doc), t.split("#")[0]))
        if t.split("#")[0] and not os.path.exists(path):
            problems.append(f"{doc}: link to a missing file: {t}")

scad = read("openscad/pechand.scad")
ref = read("docs/pechand-reference.md")

# 2. part IDs
m = re.search(r'^part = "[^"]*"; // \[([^\]]*)\]', scad, re.M)
for pid in [p.strip() for p in m.group(1).split(",")]:
    pattern = pid.replace("<digit>", "")
    if not (f"`{pid}`" in ref or (pid.endswith(("_prox", "_dist", "_pad", "_pin")) and f"`<digit>{pid[pid.index('_'):]}`" in ref)):
        problems.append(f"docs/pechand-reference.md: part `{pid}` is in the model but not in the reference")

# 3. parameter defaults (rows "| `name` | default | ...", one name and one plain value)
checked = 0
for row in re.finditer(r"^\| ((?:`[a-z_0-9]+`(?:, )?)+) \| ([^|]+?) \|", ref, re.M):
    names = re.findall(r"`([a-z_0-9]+)`", row.group(1))
    vals = [v.strip() for v in row.group(2).replace("\u2212", "-").split(",")]
    if len(names) != len(vals):
        continue
    for name, doc_val in zip(names, vals):
        mm = re.search(rf"^{re.escape(name)} = ([^;]+);", scad, re.M)
        if not mm:
            continue
        model_val = mm.group(1).strip().strip('"').replace(" ", "")
        doc_norm = doc_val.strip('`"').replace(" ", "")
        if not re.fullmatch(r"-?[\d.]+|true|false|[a-z]+", doc_norm):
            continue
        checked += 1
        same = doc_norm == model_val
        if not same:
            try:
                same = float(doc_norm) == float(model_val)
            except ValueError:
                pass
        if not same:
            problems.append(f"docs/pechand-reference.md: `{name}` default {doc_val} in the table, {model_val} in the model")

# 4. pins named in the electronics document
cfg = read("firmware/pechand_wrist/config.h")
elec = read("docs/pechand-electronics.md")
for macro in sorted(set(re.findall(r"`(PIN_[A-Z]+)`", elec))):
    if macro not in cfg:
        problems.append(f"docs/pechand-electronics.md: `{macro}` is named but not defined in config.h")

# 5. KiCad projects
for proj in sorted(glob.glob("electronics/kicad/*/")):
    name = os.path.basename(os.path.normpath(proj))
    if name not in elec:
        problems.append(f"docs/pechand-electronics.md: the KiCad project {name} is not described")

for p in problems:
    print(p)
print(f"{len(problems)} document problems ({checked} parameter defaults compared)")
sys.exit(1 if problems else 0)
