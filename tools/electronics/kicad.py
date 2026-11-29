#!/usr/bin/env python3
# pechand-version: 0.48.0 (2026-11-29)
"""KiCad schematics of the PEC HAND servo drive, one per input variant.

Usage: python3 tools/electronics/kicad.py [output_dir]   (default: electronics/kicad)

Writes pechand-button, pechand-wrist and pechand-emg, each as a .kicad_sch (schematic file
format 20230121, KiCad 7 or newer) with a minimal .kicad_pro. The symbols are embedded in the
schematic (library nickname "pechand"), so no external library is needed. Nets are joined by
labels: every pin has a short wire stub and a net label; unused pins carry a no-connect flag.

The connections are those of docs/pechand-electronics.md, section 4, for two servos. They are
connections only: no footprints, wire gauges or connectors are specified.
"""
import json
import os
import re
import sys
import textwrap
import uuid

G = 2.54                      # grid
NS = uuid.UUID("7e0c5f0e-0000-4000-8000-70656368616e")
FONT = "(effects (font (size 1.27 1.27)))"
HIDE = "(effects (font (size 1.27 1.27)) hide)"

# symbol: (reference prefix, body half-width in grid units, left pins, right pins); pin = (number, name)
SYMBOLS = {
    "XIAO_ESP32": ("U", 4, [("1", "D0/A0"), ("2", "D1/A1"), ("3", "D2/A2"), ("4", "D3/A3"), ("5", "D4"), ("6", "D5"),
                            ("7", "D6"), ("BAT+", "BAT+")],
                   [("14", "5V"), ("13", "GND"), ("12", "3V3"), ("11", "D10"), ("10", "D9"), ("9", "D8"), ("8", "D7"),
                    ("BAT-", "BAT-")]),
    "Cell_18650": ("BT", 3, [], [("1", "+"), ("2", "-")]),
    "Charger_Module": ("U", 4, [("1", "B+"), ("2", "B-")], [("3", "OUT+"), ("4", "OUT-")]),
    "Slide_Switch_SPDT": ("SW", 3, [("2", "COM")], [("1", "A"), ("3", "B")]),
    "Fuse": ("F", 2, [("1", "1")], [("2", "2")]),
    "Boost_5V": ("U", 4, [("1", "IN+"), ("2", "IN-")], [("3", "OUT+"), ("4", "OUT-")]),
    "Capacitor_Polarised": ("C", 2, [("1", "+")], [("2", "-")]),
    "Servo_Header": ("J", 3, [("1", "SIG"), ("2", "V+"), ("3", "GND")], []),
    "Push_Button": ("SW", 2, [("1", "1")], [("2", "2")]),
    "Sensor_3pin": ("U", 4, [], [("1", "VCC"), ("2", "OUT"), ("3", "GND")]),
    "Resistor": ("R", 2, [("1", "1")], [("2", "2")]),
    "LED": ("D", 2, [("1", "A")], [("2", "K")]),
}


def parts(variant):
    """(reference, symbol, value, x, y) in grid units."""
    p = [("BT1", "Cell_18650", "18650 Li-ion", 12, 52),
         ("U2", "Charger_Module", "Li-ion charger USB-C", 33, 52),
         ("SW1", "Slide_Switch_SPDT", "Main switch", 54, 52),
         ("F1", "Fuse", "Fuse", 73, 52),
         ("U3", "Boost_5V", "5 V boost (optional)", 95, 44),
         ("C1", "Capacitor_Polarised", "470 uF", 95, 54),
         ("U1", "XIAO_ESP32", "XIAO ESP32-S3/C3", 54, 24),
         ("J1", "Servo_Header", "Servo 1", 86, 18),
         ("J2", "Servo_Header", "Servo 2", 86, 30),
         ("SW2", "Push_Button", "Button", 26, 32),
         ("R1", "Resistor", "LED resistor", 26, 40),
         ("D1", "LED", "Status LED", 26, 46),
         ("R2", "Resistor", "100k", 44, 40),
         ("R3", "Resistor", "100k", 44, 46)]
    if variant == "wrist":
        p.append(("U4", "Sensor_3pin", "Hall sensor", 22, 18))
    if variant == "emg":
        p.append(("U4", "Sensor_3pin", "EMG module", 22, 18))
    return p


def nets(variant):
    n = {"CELL+": ["BT1.1", "U2.1"], "CELL-": ["BT1.2", "U2.2"],
         "CHG_OUT": ["U2.3", "SW1.2"], "SW_OUT": ["SW1.1", "F1.1"],
         "VBAT": ["F1.2", "U1.BAT+", "U3.1", "R2.1"],
         "VSERVO": ["U3.3", "C1.1", "J1.2", "J2.2"],
         "GND": ["U2.4", "U1.BAT-", "U1.13", "U3.2", "U3.4", "C1.2", "J1.3", "J2.3", "SW2.2", "D1.2", "R3.2"],
         "SERVO1": ["U1.3", "J1.1"], "SERVO2": ["U1.4", "J2.1"],
         "BUTTON": ["U1.8", "SW2.1"], "BAT_SENSE": ["U1.2", "R2.2", "R3.1"],
         "LED": ["U1.11", "R1.1"], "LED_A": ["R1.2", "D1.1"]}
    if variant != "button":
        n["SENSOR"] = ["U1.1", "U4.2"]
        n["3V3"] = ["U1.12", "U4.1"]
        n["GND"].append("U4.3")
    return n


NOTES = {
    "button": "Input: the push button operates the hand and selects the grip. D0/A0 and 3V3 are unused.",
    "wrist": "Input: linear Hall sensor on a gauntlet arm, magnet in the palm lug. The button selects the grip and starts calibration.",
    "emg": "Input: surface EMG module, electrodes on the skin over the chosen muscle. The button selects the grip and starts calibration.",
}
COMMON_NOTES = [
    "U2: single-cell charger module with protection, about 1 A. SW1: SS12D00 type. F1: fuse or resettable fuse sized for the servos.",
    "J1: thumb + index. J2: middle + ring + little. U3: 2 A or more. U4 (sensor variants): 3.3 V supply.",
    "R2/R3: 1:2 battery divider on A1 (optional, BATTERY_SENSE). Button on D7.",
    "D1 on D10: status LED (grip number, accepted press, steady while the button is locked); R1 sets its current.",
    "Connections only: no footprints, wire gauges or connectors are specified. Two servos shown (default pod).",
    "Never power the servos from the XIAO 3V3 or 5V pins. All grounds are joined.",
    "U3 only for servos rated 4.8-6 V; otherwise join VBAT and VSERVO and leave U3 out.",
    "C1 close to the servos. Charge at the USB-C socket of U2 with SW1 off.",
    "Sensors must run from 3.3 V and keep their output within 0-3.3 V.",
    "Experimental bench prototype: see docs/pechand-electronics.md, sections 4, 8 and 9.",
]


def uid(*key):
    return str(uuid.uuid5(NS, "/".join(str(k) for k in key)))


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def pin_rows(name):
    """Pin geometry in the symbol's own frame (Y up): number -> (x, y, angle, side)."""
    _, hw, left, right = SYMBOLS[name]
    out = {}
    for side, pins in (("l", left), ("r", right)):
        for i, (num, _) in enumerate(pins):
            out[num] = ((-(hw + 1) if side == "l" else hw + 1) * G, -i * G, 0 if side == "l" else 180, side)
    return out


def lib_symbol(name):
    ref, hw, left, right = SYMBOLS[name]
    rows = max(len(left), len(right))
    geo = pin_rows(name)
    pins = "".join(
        f'\n        (pin passive line (at {geo[num][0]:.2f} {geo[num][1]:.2f} {geo[num][2]}) (length {G})'
        f' (name {q(pname)} {FONT}) (number {q(num)} {FONT}))'
        for num, pname in left + right)
    return f'''    (symbol {q("pechand:" + name)} (in_bom yes) (on_board yes)
      (property "Reference" {q(ref)} (at 0 {2 * G:.2f} 0) {FONT})
      (property "Value" {q(name)} (at 0 {-(rows + 1) * G:.2f} 0) {FONT})
      (property "Footprint" "" (at 0 0 0) {HIDE})
      (property "Datasheet" "" (at 0 0 0) {HIDE})
      (symbol {q(name + "_0_1")}
        (rectangle (start {-hw * G:.2f} {G:.2f}) (end {hw * G:.2f} {-rows * G:.2f})
          (stroke (width 0.254) (type default)) (fill (type background))))
      (symbol {q(name + "_1_1")}{pins}))'''


def schematic(variant):
    stem = f"pechand-{variant}"
    root = uid(variant, "root")
    ps, ns = parts(variant), nets(variant)
    net_of = {pin: net for net, pins in ns.items() for pin in pins}
    # self-check: every net joins at least two pins, every named pin exists, no pin is in two nets
    assert all(len(v) >= 2 for v in ns.values()) and sum(len(v) for v in ns.values()) == len(net_of)
    known = {f"{ref}.{num}" for ref, sym, _, _, _ in ps for num in pin_rows(sym)}
    assert set(net_of) <= known, set(net_of) - known

    body = []
    for ref, sym, value, gx, gy in ps:
        x, y = gx * G, gy * G
        rows = max(len(SYMBOLS[sym][2]), len(SYMBOLS[sym][3]))
        geo = pin_rows(sym)
        pin_ids = " ".join(f'(pin {q(num)} (uuid {uid(variant, ref, num)}))' for num in geo)
        body.append(f'''  (symbol (lib_id {q("pechand:" + sym)}) (at {x:.2f} {y:.2f} 0) (unit 1)
    (in_bom yes) (on_board yes) (dnp no)
    (uuid {uid(variant, ref)})
    (property "Reference" {q(ref)} (at {x:.2f} {y - 2 * G:.2f} 0) {FONT})
    (property "Value" {q(value)} (at {x:.2f} {y + (rows + 1) * G:.2f} 0) {FONT})
    (property "Footprint" "" (at {x:.2f} {y:.2f} 0) {HIDE})
    (property "Datasheet" "" (at {x:.2f} {y:.2f} 0) {HIDE})
    {pin_ids}
    (instances (project {q(stem)} (path {q("/" + root)} (reference {q(ref)}) (unit 1)))))''')
        for num, (px, py, _, side) in geo.items():
            ex, ey = x + px, y - py                      # schematic Y points down
            net = net_of.get(f"{ref}.{num}")
            if net is None:
                body.append(f'  (no_connect (at {ex:.2f} {ey:.2f}) (uuid {uid(variant, ref, num, "nc")}))')
                continue
            sx = ex + (-2 * G if side == "l" else 2 * G)
            body.append(f'  (wire (pts (xy {ex:.2f} {ey:.2f}) (xy {sx:.2f} {ey:.2f})) (stroke (width 0) (type default))'
                        f' (uuid {uid(variant, ref, num, "w")}))')
            ang, just = (180, "right") if side == "l" else (0, "left")
            body.append(f'  (label {q(net)} (at {sx:.2f} {ey:.2f} {ang}) (effects (font (size 1.27 1.27)) (justify {just} bottom))'
                        f' (uuid {uid(variant, ref, num, "l")}))')
    # notes: wrapped at 100 characters so they stay left of the title block
    lines = [w for line in [NOTES[variant]] + COMMON_NOTES for w in textwrap.wrap(line, 100, subsequent_indent="    ")]
    for i, line in enumerate(lines):
        body.append(f'  (text {q(line)} (at {10 * G:.2f} {(60 + 1.5 * i) * G:.2f} 0)'
                    f' (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid {uid(variant, "note", i)}))')

    used = sorted({sym for _, sym, _, _, _ in ps})
    title = {"button": "button input", "wrist": "wrist-angle sensor input", "emg": "muscle (EMG) sensor input"}[variant]
    text = f'''(kicad_sch (version 20230121) (generator pechand_kicad_py)
  (uuid {root})
  (paper "A4")
  (title_block
    (rev "{{REV}}") (date "{{DATE}}")
    (title {q("PEC HAND servo drive: " + title)})
    (company "PEC HAND")
    (comment 1 "Generated by tools/electronics/kicad.py - edit the script, not this file")
    (comment 2 "Experimental bench prototype; connections only"))
  (lib_symbols
{chr(10).join(lib_symbol(s) for s in used)})
{chr(10).join(body)}
  (sheet_instances (path "/" (page "1"))))
'''
    assert text.count("(") == text.count(")")
    return stem, text, ns


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "electronics/kicad"
    os.makedirs(out, exist_ok=True)
    for v in ("button", "wrist", "emg"):
        stem, text, ns = schematic(v)
        # revision: kept if nothing else changed, otherwise the newest changelog version (tools/version.py)
        path = f"{out}/{stem}.kicad_sch"
        old = open(path).read() if os.path.exists(path) else ""
        rev = re.search(r'\(rev "([^"]*)"\) \(date "([^"]*)"\)', old)
        if rev and re.sub(r'\(rev "[^"]*"\) \(date "[^"]*"\)', '(rev "{REV}") (date "{DATE}")', old) == text:
            text = old
        else:
            ver = re.search(r"^## \[(\d+\.\d+\.\d+)\] - (\S+)", open("CHANGELOG.md").read(), re.M)
            text = text.replace("{REV}", ver.group(1)).replace("{DATE}", ver.group(2))
        open(path, "w").write(text)
        json.dump({"meta": {"filename": f"{stem}.kicad_pro", "version": 1}}, open(f"{out}/{stem}.kicad_pro", "w"), indent=2)
        print(f"{stem}: {len(parts(v))} parts, {len(ns)} nets")
        for net, pins in ns.items():
            print(f"  {net:8s} {' '.join(pins)}")
