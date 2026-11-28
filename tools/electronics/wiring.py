#!/usr/bin/env python3
"""Draw the wiring diagrams of docs/pechand-electronics.md as SVG files.

Usage: python3 tools/electronics/wiring.py assets/electronics
One file per input variant: wiring-button.svg, wiring-wrist.svg, wiring-emg.svg.
The diagrams show connections only; they are not to scale and are not a PCB layout.
"""
import sys

RED, BLACK, SIG, SENS = "#c62828", "#212121", "#ef6c00", "#2e7d32"


def box(x0, y0, x1, y1, title, sub="", fill="#eef3f8", tx=None, ty=None):
    t = f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="6" fill="{fill}" stroke="#37474f" stroke-width="1.5"/>'
    cx = (x0 + x1) / 2 if tx is None else tx
    cy = ((y0 + y1) / 2 if ty is None else ty) + (0 if not sub else -6)
    t += f'<text x="{cx}" y="{cy + 5}" text-anchor="middle" font-weight="bold">{title}</text>'
    if sub:
        t += f'<text x="{cx}" y="{cy + 21}" text-anchor="middle" font-size="11">{sub}</text>'
    return t


def wire(pts, colour, dots=()):
    t = f'<polyline points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="none" stroke="{colour}" stroke-width="2.5" stroke-linejoin="round"/>'
    for x, y in dots:
        t += f'<circle cx="{x}" cy="{y}" r="4" fill="{colour}"/>'
    return t


def pin(x, y, name, side):
    dx, anchor = (8, "start") if side == "l" else (-8, "end")
    return f'<text x="{x + dx}" y="{y + 4}" text-anchor="{anchor}" font-size="12">{name}</text>'


def note(x, y, text, size=11):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="#455a64">{text}</text>'


def diagram(variant):
    title = {"button": "Button input", "wrist": "Wrist-angle sensor input", "emg": "Muscle (EMG) sensor input"}[variant]
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 540" font-family="Helvetica, Arial, sans-serif" font-size="13">',
         '<rect width="900" height="540" fill="#ffffff"/>',
         f'<text x="30" y="36" font-size="19" font-weight="bold">PEC HAND, servo drive: {title}</text>',
         note(30, 58, "Connections only, not to scale. Two servos shown (default pod). Checks recorded: see docs/pechand-electronics.md.", 12)]
    # controller
    s.append(box(380, 105, 520, 320, "XIAO ESP32", "S3 or C3", "#e3f2e6", ty=132))
    for y, n in [(170, "3V3"), (200, "A0"), (230, "GND"), (260, "D1")]:
        s.append(pin(380, y, n, "l"))
    for y, n in [(170, "D2"), (200, "D3")]:
        s.append(pin(520, y, n, "r"))
    s.append(f'<text x="420" y="312" text-anchor="middle" font-size="12">BAT+</text><text x="480" y="312" text-anchor="middle" font-size="12">BAT-</text>')
    # servos
    s.append(box(700, 105, 870, 185, "Servo 1", "thumb + index", tx=805))
    s.append(box(700, 205, 870, 285, "Servo 2", "middle + ring + little", tx=805))
    for y0 in (105, 205):
        for dy, n in [(20, "signal"), (40, "V+"), (60, "GND")]:
            s.append(pin(700, y0 + dy, n, "l").replace('font-size="12"', 'font-size="10"'))
    s.append(wire([(520, 170), (600, 170), (600, 125), (700, 125)], SIG))
    s.append(wire([(520, 200), (620, 200), (620, 225), (700, 225)], SIG))
    # servo supply rails
    s.append(wire([(700, 145), (660, 145), (660, 420)], RED, [(660, 245)]))
    s.append(wire([(700, 245), (660, 245)], RED))
    s.append(wire([(700, 165), (680, 165), (680, 480)], BLACK, [(680, 265), (680, 480)]))
    s.append(wire([(700, 265), (680, 265)], BLACK))
    s.append(f'<rect x="652" y="330" width="36" height="22" rx="3" fill="#fff8e1" stroke="#37474f"/><text x="670" y="345" text-anchor="middle" font-size="10">470 µF</text>')
    s.append(note(700, 345, "capacitor across the servo"))
    s.append(note(700, 359, "supply, close to the servos"))
    # battery, switch, fuse, optional boost converter
    s.append(box(30, 395, 110, 495, "18650", "Li-ion cell", "#fdecea"))
    s.append(box(130, 395, 216, 495, "Charger", "USB-C, 1 A", "#e3f2fd"))
    s.append(box(232, 402, 296, 438, "Main sw.", fill="#f5f5f5"))
    s.append(box(306, 402, 356, 438, "Fuse", fill="#f5f5f5"))
    s.append(wire([(110, 420), (130, 420)], RED))
    s.append(wire([(110, 480), (130, 480)], BLACK))
    s.append(wire([(216, 420), (232, 420)], RED))
    s.append(wire([(296, 420), (306, 420)], RED))
    s.append(wire([(356, 420), (495, 420)], RED, [(420, 420)]))
    s.append(box(495, 402, 568, 438, "Servo sw.", fill="#f5f5f5"))
    s.append(wire([(568, 420), (580, 420)], RED))
    s.append(wire([(420, 320), (420, 420)], RED))
    s.append(box(580, 398, 650, 442, "5 V boost", "if needed", "#f5f5f5"))
    s.append(wire([(650, 420), (660, 420)], RED))
    s.append(wire([(216, 480), (680, 480)], BLACK, [(480, 480)]))
    s.append(wire([(480, 320), (480, 480)], BLACK))
    s.append(note(430, 506, "Boost converter only for servos rated 4.8-6 V; otherwise wire the battery line straight through."))
    s.append(note(50, 524, "Never power the servos from the XIAO 3V3 or 5V pins. All grounds are joined. Charge at the charger module's USB-C socket, servo switch off."))
    # button (all variants)
    blabel = "operate + select grip" if variant == "button" else "select grip, calibrate"
    s.append(box(150, 245, 230, 275, "Button", fill="#f5f5f5"))
    s.append(note(60, 296, f"Button to GND: {blabel}"))
    s.append(wire([(230, 260), (380, 260)], SIG))
    s.append(wire([(380, 230), (130, 230), (130, 260), (150, 260)], BLACK, [(300, 230)] if variant != "button" else []))
    # sensor
    if variant != "button":
        name, sub = (("Hall sensor", "linear, 3.3 V") if variant == "wrist" else ("EMG module", "envelope out, 3.3 V"))
        s.append(box(90, 122, 280, 198, name, sub, "#e8f5e9", tx=165))
        for y, n in [(140, "VCC"), (160, "OUT"), (180, "GND")]:
            s.append(pin(280, y, n, "r").replace('font-size="12"', 'font-size="10"'))
        s.append(wire([(280, 140), (340, 140), (340, 170), (380, 170)], RED))
        s.append(wire([(280, 160), (320, 160), (320, 200), (380, 200)], SENS))
        s.append(wire([(280, 180), (300, 180), (300, 230)], BLACK))
        s.append(note(50, 112, "Magnet in the palm lug, sensor on the gauntlet arm" if variant == "wrist"
                      else "Electrodes on the skin over the chosen muscle"))
    else:
        s.append(note(250, 196, "3V3 and A0 unused"))
    # legend
    for i, (c, n) in enumerate([(RED, "power"), (BLACK, "ground"), (SIG, "logic signal"), (SENS, "analog signal")]):
        s.append(f'<line x1="{500 + 98 * i}" y1="80" x2="{520 + 98 * i}" y2="80" stroke="{c}" stroke-width="3"/>'
                 f'<text x="{525 + 98 * i}" y="84" font-size="10">{n}</text>')
    s.append("</svg>")
    return "\n".join(s)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    for v in ("button", "wrist", "emg"):
        open(f"{out}/wiring-{v}.svg", "w").write(diagram(v))
