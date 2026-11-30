#!/usr/bin/env python3
# pechand-version: 0.51.0 (2026-11-30)
"""Draw the connection diagram of the electronics board of docs/pechand-electronics.md as SVG.

Usage: python3 tools/electronics/board_diagram.py assets/electronics
Writes board-connections.svg: the board (electronics/kicad/pechand-board) seen on its copper face,
proximal end on the left, with its six connectors, the USB-C breakout and the status LED, and what
plugs into each. Connector places along the board follow the KiCad layout; the pin order of each
lower-edge connector is proximal to distal; on the servo headers the signal pin is nearest the upper edge. Connections only: heights, leads and parts are not to scale.
Same drawing style as tools/electronics/wiring.py.
"""
import sys

from wiring import BLACK, RED, SENS, SIG, box, note, wire

X0, X1 = 60, 840                 # board ends in the drawing (proximal, distal)
L = 121.5                        # board length, mm (pcb_size)
Y0, Y1 = 220, 330                # board upper and lower edge in the drawing
PITCH = 18                       # pin spacing in the drawing


def ux(u):
    return X0 + (X1 - X0) * u / L


COLOUR = {"GND": BLACK, "CELL-": BLACK, "VSERVO": RED, "CELL+": RED, "VBAT": RED, "SW_IN": RED, "VDD": RED,
          "SIGNAL": SIG, "BUTTON": SIG, "SEN": SENS}


def header(ref, u, pins, edge):
    """A pin header at u mm from the proximal end, on the upper ("u") or lower ("l") edge.
    Returns the SVG and the x of each pin."""
    xs = [ux(u) + (i - (len(pins) - 1) / 2) * PITCH for i in range(len(pins))]
    y = Y0 if edge == "u" else Y1 - 14
    s = [f'<rect x="{xs[0] - 8}" y="{y}" width="{xs[-1] - xs[0] + 16}" height="14" fill="#263238" rx="2"/>']
    if edge == "u":
        s.append(f'<text x="{xs[-1] + 12}" y="{y + 11}" font-size="12" font-weight="bold">{ref}</text>')
    else:
        s.append(f'<text x="{ux(u)}" y="{y - 46}" text-anchor="middle" font-size="12" font-weight="bold">{ref}</text>')
    for x, p in zip(xs, pins):
        py = y + 18 if edge == "u" else y - 4
        s.append(f'<text x="{x + 3}" y="{py}" font-size="9" transform="rotate(-90 {x + 3} {py})"'
                 f' text-anchor="{"end" if edge == "u" else "start"}">{p}</text>')
    return "".join(s), xs


def diagram():
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 600" font-family="Helvetica, Arial, sans-serif" font-size="13">',
         '<rect width="900" height="600" fill="#ffffff"/>',
         '<text x="30" y="36" font-size="19" font-weight="bold">PEC HAND, electronics board: what plugs in where</text>',
         note(30, 58, "Copper face, proximal end (towards the elbow) on the left; connector places along the board as in the KiCad layout.", 12),
         note(30, 74, "Lower headers: pins proximal to distal. Servo headers: signal nearest the upper edge. Not to scale; checks: docs/pechand-electronics.md.", 12)]
    # board
    s.append(f'<rect x="{X0}" y="{Y0}" width="{X1 - X0}" height="{Y1 - Y0}" rx="4" fill="#e3f2e6" stroke="#37474f" stroke-width="1.5"/>')
    s.append(note(X1, Y0 - 8, "electronics board, 121.5 × 21 mm, single-sided", 11).replace("<text ", '<text text-anchor="end" '))
    # parts on the board
    s.append(box(ux(0.5), Y0 + 10, ux(12), Y0 + 62, "J7", "USB-C", "#e3f2fd"))
    s.append(box(ux(12.3), Y0 + 22, ux(20.3), Y0 + 62, "U4", "CH340N", "#f5f5f5"))
    s.append(box(ux(21), Y0 + 22, ux(32.5), Y0 + 62, "U1", "ATtiny3224", "#f5f5f5"))
    s.append(box(ux(103), Y0 + 22, ux(120), Y0 + 72, "U3", "5 V boost", "#f5f5f5"))
    s.append(f'<circle cx="{ux(6)}" cy="{Y1 - 12}" r="6" fill="#ffd54f" stroke="#37474f"/>'
             f'<text x="{ux(6) + 10}" y="{Y1 - 8}" font-size="11">D1 status LED</text>')
    s.append(f'<rect x="{ux(1)}" y="{Y0 + 68}" width="{ux(28) - ux(1)}" height="22" rx="3" fill="none" stroke="#37474f" stroke-dasharray="4 3"/>'
             f'<text x="{(ux(1) + ux(28)) / 2}" y="{Y0 + 83}" text-anchor="middle" font-size="10">U2 charger module (inner face)</text>')
    s.append(note(ux(30), Y0 + 72, "TP1: UPDI pad (bootloader)", 10))
    s.append(note(ux(64), Y0 + 14, "JP1 or JP2: servo supply from the cell or the boost", 10))
    # USB-C plug, LED light hole
    s.append(wire([(20, Y0 + 36), (ux(0.5), Y0 + 36)], BLACK))
    s.append(note(20, Y0 - 52, "USB-C plug (one port):", 11))
    s.append(note(20, Y0 - 38, "charging, uploads,", 11))
    s.append(note(20, Y0 - 24, "serial monitor", 11))
    s.append(note(20, Y1 + 32, "LED shows through the light hole", 11))
    s.append(note(20, Y1 + 46, "in the pod wall", 11))
    # servos (upper edge)
    for ref, u, name, sub, bx in [("J1", 36.0, "Servo 1", "distal, own plug", 215), ("J2", 55.4, "Servo 2", "proximal, own plug", 480)]:
        pins = ["SIGNAL", "VSERVO", "GND"]
        t, xs = header(ref, u, pins, "u")
        s.append(t)
        s.append(box(bx - 66, 104, bx + 66, 160, name, sub))
        for i, (x, p) in enumerate(zip(xs, pins)):
            tx = bx + (i - 1) * PITCH
            ym = 205 - 8 * i if tx < x else 181 + 8 * i
            s.append(wire([(tx, 160), (tx, ym), (x, ym), (x, Y0)], COLOUR[p]))
    # lower edge: cell, button, sensor, main switch, fanned out to their boxes
    lower = [("J3", 75.2, ["CELL-", "CELL+"], "18650 cell", "protected, with leads", 330),
             ("J5", 81.7, ["BUTTON", "GND"], "Button", "6 × 6 mm, in the cover", 470),
             ("J6", 89.6, ["GND", "SEN", "VDD"], "Sensor", "wrist or EMG variant", 610),
             ("J4", 97.4, ["SW_IN", "VBAT"], "Main switch", "slide switch, in the cover", 760)]
    for ref, u, pins, name, sub, bx in lower:
        t, xs = header(ref, u, pins, "l")
        s.append(t)
        s.append(box(bx - 66, 470, bx + 66, 526, name, sub, "#fdecea" if ref == "J3" else "#f5f5f5"))
        for i, (x, p) in enumerate(zip(xs, pins)):
            tx = bx + (i - (len(pins) - 1) / 2) * PITCH
            base = 352 + 26 * ["J3", "J5", "J6", "J4"].index(ref)
            ym = base + 8 * i if tx < x else base + 8 * (len(pins) - 1 - i)
            s.append(wire([(x, Y1), (x, ym), (tx, ym), (tx, 470)], COLOUR[p]))
    s.append(note(30, 556, "Sensor: runs from VDD (the cell voltage, 3.0–4.2 V) and gives an output proportional to it. CELL− is the cell's negative"))
    s.append(note(30, 572, "before the module's protection switch, not ground. The main switch is behind the charger module: charge with it off."))
    # legend
    for i, (c, n) in enumerate([(RED, "power"), (BLACK, "ground"), (SIG, "logic signal"), (SENS, "analog signal")]):
        s.append(f'<line x1="{500 + 98 * i}" y1="94" x2="{520 + 98 * i}" y2="94" stroke="{c}" stroke-width="3"/>'
                 f'<text x="{525 + 98 * i}" y="98" font-size="10">{n}</text>')
    s.append("</svg>")
    return "\n".join(s)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    open(f"{out}/board-connections.svg", "w").write(diagram())
