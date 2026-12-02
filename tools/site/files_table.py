#!/usr/bin/env python3
# pechand-version: 0.56.1 (2026-12-02)
"""Write the table of the "Files" section of index.html from git.

Usage: python3 tools/site/files_table.py   (from the repository root, after committing)

For each file the version and date are read from its version stamp (tools/version.py): the
newest changelog version that changed the file. For files attached to a GitHub release the
version is the release tag and the date that of the tagged commit. The table replaces everything between the "files:start" and "files:end" markers.
"""
import html
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from version import stamp_of  # noqa: E402  (tools/version.py)

REPO = "https://github.com/pedrocandeias/pechand"
GROUPS = [
    ("Model", [
        ("openscad/pechand.scad", "The parametric model: every part, view and variant in one OpenSCAD file"),
        ("tests/export_parts.sh", "Exports every part as STL and runs the mesh and interference checks"),
    ]),
    ("Printable parts, STL (default sizes, right hand; every zip has a VERSION.txt)", [
        ("release:v0.56.0:pechand-0.56.0-stl-wrist.zip", "Wrist-powered variant, body-powered tensioner: 32 parts"),
        ("release:v0.56.0:pechand-0.56.0-stl-wrist-servo.zip", "Wrist variant with the servo pod: 33 parts (electronics not included)"),
        ("release:v0.56.0:pechand-0.56.0-stl-elbow.zip", "Elbow-powered variant: 33 parts"),
        ("release:v0.56.0:pechand-0.56.0-stl-humeral.zip", "Transhumeral variant: 33 parts"),
        ("release:v0.56.0:pechand-0.56.0-stl-shoulder.zip", "Shoulder variant: closed upper arm with the electronics, servos in the forearm: 36 parts"),
    ]),
    ("Other CAD formats (default hand, right, wrist variant)", [
        ("release:v0.43.1:pechand-0.43.1.FCStd", "FreeCAD document with every part as a solid (faceted, without parameters)"),
        ("release:v0.43.1:pechand-0.43.1-step.zip", "One STEP file per part"),
        ("tools/freecad/stl_to_fcstd.py", "Converts the exported STL files into a FreeCAD document and STEP files"),
        ("tools/freecad/build_parametric.py", "Builds the parametric FreeCAD document, measurements as variables (in progress)"),
    ]),
    ("Electronics (servo drive)", [
        ("electronics/kicad/pechand-board/pechand-board.kicad_pcb", "Electronics board: ATtiny3224 with a USB-C programmer, single-sided, KiCad board (fabrication and milling files in its fab/ and mill/ folders)"),
        ("electronics/kicad/pechand-board/pechand-board.kicad_sch", "Electronics board: KiCad schematic"),
        ("electronics/kicad/pechand-board-xiao/pechand-board-xiao.kicad_pcb", "XIAO ESP32 alternative (appendix): its board, KiCad board"),
        ("firmware/pechand_wrist/pechand_wrist.ino", "Firmware (Arduino) for the ATtiny3224 board (also builds for the XIAO alternative)"),
        ("firmware/pechand_wrist/config.h", "Firmware settings: controller, hand side, input, servos, grips, pins, button times, battery"),
        ("electronics/kicad/pechand-button.kicad_sch", "XIAO alternative (appendix), hand-wired: KiCad schematic, button input"),
        ("electronics/kicad/pechand-wrist.kicad_sch", "XIAO alternative (appendix), hand-wired: KiCad schematic, wrist-angle sensor input"),
        ("electronics/kicad/pechand-emg.kicad_sch", "XIAO alternative (appendix), hand-wired: KiCad schematic, muscle sensor input"),
    ]),
]


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()


def row(entry, text):
    if entry.startswith("release:"):
        _, tag, name = entry.split(":", 2)
        version = tag.lstrip("v")
        try:
            date = git("log", "-1", "--format=%cs", tag)
        except subprocess.CalledProcessError:       # release not tagged yet: the date of its changelog entry
            date = re.search(rf"^## \[{re.escape(version)}\] - (\S+)", open("CHANGELOG.md").read(), re.M).group(1)
        url, label = f"{REPO}/releases/download/{tag}/{name}", name
    else:
        m = stamp_of(entry)
        version, date = (m.group(1), m.group(2)) if m else ("–", "–")
        url, label = f"{REPO}/raw/main/{entry}", entry
    return (f'          <tr><td><code>{html.escape(label)}</code></td><td>{html.escape(text)}</td>'
            f'<td>{version}</td><td>{date}</td><td><a href="{url}">Download <span aria-hidden="true">↓</span></a></td></tr>')


def table():
    out = ['      <table class="files-table">',
           '        <thead><tr><th>File</th><th>What it is</th><th>Version</th><th>Last change</th><th></th></tr></thead>']
    for title, entries in GROUPS:
        out.append(f'        <tbody><tr class="files-group"><th colspan="5">{html.escape(title)}</th></tr>')
        out += [row(e, t) for e, t in entries]
        out.append('        </tbody>')
    out.append('      </table>')
    return "\n".join(out)


if __name__ == "__main__":
    page = open("index.html").read()
    new, n = re.subn(r"(<!-- files:start -->).*?(\n[ ]*<!-- files:end -->)", lambda m: m.group(1) + "\n" + table() + m.group(2), page, flags=re.S)
    assert n == 1, "markers not found in index.html"
    open("index.html", "w").write(new)
    print("files table written")
