#!/usr/bin/env python3
# pechand-version: 0.52.0 (2026-11-30)
"""KiCad project of the PEC HAND electronics board (servo drive, ATtiny3224 with on-board USB
serial), first version.

THIS SCRIPT GENERATED THE FIRST VERSION ONLY. From then on the KiCad files in
electronics/kicad/pechand-board/ are the source: edit them in KiCad, not here. Running the
script again overwrites them (it refuses unless --force is given). The earlier board with a
Seeed XIAO ESP32 is electronics/kicad/pechand-board-xiao/ (tools/electronics/board_xiao.py).

Run it with KiCad's own Python (Flatpak, KiCad 10):
  flatpak run --command=python3 org.kicad.KiCad tools/electronics/board.py [--force]
from the repository root. One board serves both hands (the left-hand pod is not mirrored where the
board sits). It writes electronics/kicad/pechand-board/ with:
  <name>.kicad_{pro,sch,pcb,dru}      the .kicad_dru is the milling rule set
  rules-milling.kicad_dru, rules-pcb-maker.kicad_dru   the two rule sets (see docs)
  pechand.pretty/, pechand.kicad_sym  project footprints and symbols
  fp-lib-table, sym-lib-table
The checks and outputs (ERC, both DRC sets, fabrication and milling files, renders) are made
by tools/electronics/board_outputs.sh.

Sources of the custom footprints:
  USB-C_Breakout_Leads  own drawing of a common USB-C receptacle breakout (outline ASSUMED - measure
                        your module) and the four lands of this board that take its leads
  TP4056_USB-C_Module_Leads  own drawing of a common 1 A charger module (outline, its own hole
                        positions assumed - measure your module) and the holes of this board
                        that take its leads
  SOT-23-6_Milling      own drawing: SOT-23-6 with narrowed lands (5 V boost)
  PinHeader_1x0n_P2.54mm_Horizontal_SMD_Generic   own drawing; tail length assumed - measure your part
  Harwin_M20-89002xx    the KiCad library's Harwin_M20-89003xx reduced to two pins
  HandFab_Logo_*        from the HandFab logo (ai-parametric-prosthetic-hand-generator, assets/images/logo_svg.svg)
The ATtiny3224 (SOIC-14) and the CH340N (SOP-8) use the KiCad library's SOIC footprints.
"""
import json
import math
import os
import re
import sys
import uuid

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "electronics", "kicad", "pechand-board")
NAME = "pechand-board"
KLIB = "/app/extensions/Library"
LOGO_SVG = os.path.expanduser("~/dev/ai-parametric-prosthetic-hand-generator/assets/images/logo_svg.svg")
NS = uuid.UUID("7e0c5f0e-0000-4000-8000-626f61726431")


def uid(*key):
    return str(uuid.uuid5(NS, "/".join(str(k) for k in key)))


def version():
    m = re.search(r"^## \[(\d+\.\d+\.\d+)\] - (\d{4}-\d{2}-\d{2})", open(os.path.join(ROOT, "CHANGELOG.md")).read(), re.M)
    return m.group(1), m.group(2)


VER, DATE = version()
STAMP = f"pechand-version: {VER} ({DATE})"

# ---------------------------------------------------------------- s-expressions
def sx_parse(text):
    tok = re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', text)
    stack, cur = [], []
    for t in tok:
        if t == "(":
            stack.append(cur)
            cur = []
        elif t == ")":
            done = cur
            cur = stack.pop()
            cur.append(done)
        else:
            cur.append(t)
    return cur[0]


def sx_dump(e, ind=0):
    if not isinstance(e, list):
        return e
    if all(not isinstance(x, list) for x in e):
        return "(" + " ".join(e) + ")"
    out = "(" + " ".join(x for x in e if not isinstance(x, list))
    for x in e:
        if isinstance(x, list):
            out += "\n" + "\t" * (ind + 1) + sx_dump(x, ind + 1)
    return out + "\n" + "\t" * ind + ")"


def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def uq(s):
    return s[1:-1] if s.startswith('"') else s


def find(e, key):
    return [x for x in e if isinstance(x, list) and x and x[0] == key]


# ================================================================ FOOTPRINTS
# Footprint text helpers (KiCad footprint format; KiCad rewrites it in its own layout on save)
def fp_line(x1, y1, x2, y2, layer, w=0.12):
    return f'(fp_line (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (stroke (width {w}) (type solid)) (layer "{layer}"))'


def fp_rect(x1, y1, x2, y2, layer, w=0.12):
    return f'(fp_rect (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (stroke (width {w}) (type solid)) (fill no) (layer "{layer}"))'


def fp_text(kind, text, x, y, layer, size=1.0, hide=False, mirror=False):
    h = " (hide yes)" if hide else ""
    j = " (justify mirror)" if mirror else ""
    return (f'(property "{kind}" {q(text)} (at {x:.3f} {y:.3f} 0) (layer "{layer}"){h}'
            f' (effects (font (size {size} {size}) (thickness {size * 0.15:.3f})){j}))')


def footprint(name, descr, items, attr="smd", layer="F.Cu", ref_layer="F.SilkS", fab="F.Fab", extra_props=()):
    body = "\n  ".join(items)
    props = "\n  ".join(extra_props)
    return f'''(footprint {q(name)}
  (version 20241229)
  (generator "pechand_board_py")
  (layer "{layer}")
  (descr {q(descr + " | " + STAMP)})
  {fp_text("Reference", "REF**", 0, 0, ref_layer)}
  {fp_text("Value", name, 0, 1.5, fab, hide=True)}
  {props}
  (attr {attr})
  {body}
)
'''


def smd_pad(num, x, y, w, h, shape="roundrect", rot=0):
    rr = " (roundrect_rratio 0.25)" if shape == "roundrect" else ""
    return (f'(pad {q(num)} smd {shape} (at {x:.3f} {y:.3f} {rot}) (size {w:.3f} {h:.3f})'
            f' (layers "F.Cu" "F.Mask" "F.Paste"){rr})')


def th_pad(num, x, y, d, drill, shape="circle"):
    # through-hole pad of a single-sided board: copper on the one copper layer only
    return f'(pad {q(num)} thru_hole {shape} (at {x:.3f} {y:.3f}) (size {d:.3f} {d:.3f}) (drill {drill}) (layers "*.Cu" "*.Mask"))'


# ---- USB-C receptacle breakout, lying flat on the copper face at the proximal end (foam tape),
# joined by short insulated leads to four lands of this board, so its own pad order does not matter.
# Top view of the module, origin at its centre, receptacle at -X. MEASURE YOUR MODULE.
BREAKOUT = {"board": (10.0, 12.0), "usb_over": 0.5, "usb": (7.4, 9.0)}   # module, receptacle overhang, receptacle L x W


def breakout_fp(lands, at, land=(0.8, 1.2)):
    """lands: name -> (u, v) of the land on this board; at: (u, v) of the module centre. Placed on the
    front without rotation: local x = at.u - u (the page x runs against u), local y = at.v - v."""
    L, W = BREAKOUT["board"]
    items = []
    for num, n in (("1", "VBUS"), ("2", "D-"), ("3", "D+"), ("4", "GND")):
        u, v = lands[n]
        lx, ly = at[0] - u, at[1] - v
        w, h = (1.4, 1.4) if n in ("VBUS", "GND") else land
        items.append(smd_pad(num, lx, ly, w, h, "rect"))
        items.append(f'(fp_text user {q(n)} (at {lx:.3f} {ly - 1.2:.3f} 0) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.09))))')
    ul, uw = BREAKOUT["usb"]
    items += [fp_rect(-L / 2, -W / 2, L / 2, W / 2, "F.Fab", 0.1),
              fp_rect(L / 2 - ul, -uw / 2, L / 2 + BREAKOUT["usb_over"], uw / 2, "F.Fab", 0.1),
              fp_rect(-L / 2 - 0.25, -W / 2 - 0.25, L / 2 + BREAKOUT["usb_over"] + 0.25, W / 2 + 0.25, "F.CrtYd", 0.05)]
    return footprint("USB-C_Breakout_Leads", "USB-C receptacle breakout with VBUS, GND, D+, D- pads (about 10 x 12 mm, "
                     "receptacle at the board end; ASSUMED - measure your module), lying on the copper face with "
                     "insulating foam tape under it, no copper of this board under it. Four short insulated leads "
                     "join its pads to the four lands of this footprint", items)


# ---- TP4056-type charger module with USB-C, mounted on the non-copper face through its pad holes.
# Top view of the module (component side up), origin at the centre of its board, USB at -X.
# MEASURE YOUR MODULE: positions of the holes used, from the module's ends and centre line.
CHARGER = {
    "board": (26.0, 17.5),        # module board without the USB overhang
    "usb_over": 1.5,              # USB-C receptacle beyond the board end
    "hole_from_end": 1.6,         # holes: centre distance from the module end
    "holes": {"OUT+": 6.5, "B+": 2.5, "B-": -2.5, "OUT-": -6.5},   # far end: Y of each hole from the centre line
    "in_holes": {"IN+": 6.5, "IN-": -6.5},                         # USB end: Y of each hole from the centre line
    "drill": 1.0,
}


def charger_fp(pad_d, leads, at):
    """Module outline (top view, USB at -X, origin at the module board's centre) and the holes in OUR
    board that take its leads. leads: name -> (u, v) on the board; at: (u, v) of the module
    centre. The footprint is placed on the back (mirrored left-right), hence the local coordinates.
    OUT- has two leads (bottom and top hole) and IN- one; all three holes are pad 4 (joined through
    the module, where IN- and OUT- are one ground)."""
    L, W = CHARGER["board"]
    items = []
    for num, n in (("1", "OUT+"), ("2", "B+"), ("3", "B-"), ("4", "OUT-"), ("4", "OUT-2"), ("4", "IN-"), ("5", "IN+")):
        u, v = leads[n]
        lx, ly = u - at[0], at[1] - v
        items.append(th_pad(num, lx, ly, pad_d, CHARGER["drill"]))
        items.append(f'(fp_text user {q(n)} (at {lx:.3f} {ly - 1.6:.3f} 0) (layer "F.Fab") (effects (font (size 0.7 0.7) (thickness 0.1))))')
    hx = L / 2 - CHARGER["hole_from_end"]
    for n, y in list(CHARGER["holes"].items()) + [(k, y) for k, y in CHARGER["in_holes"].items()]:
        x = -hx if n.startswith("IN") else hx
        items.append(f'(fp_circle (center {x:.3f} {-y:.3f}) (end {x + 0.5:.3f} {-y:.3f}) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))')
    items += [fp_rect(-L / 2, -W / 2, L / 2, W / 2, "F.Fab", 0.1),
              fp_rect(-L / 2 - CHARGER["usb_over"], -4.6, -L / 2 + 7, 4.6, "F.Fab", 0.1),
              fp_rect(-L / 2 - CHARGER["usb_over"] - 0.25, -W / 2 - 0.25, L / 2 + 0.25, W / 2 + 0.25, "F.CrtYd", 0.05)]
    return footprint("TP4056_USB-C_Module_Leads", "TP4056-type single-cell charger module with protection and USB-C "
                     "(about 26 x 17.5 mm board + 1.5 mm USB-C), lying on the non-copper face, fixed with thin foam tape; "
                     "its own USB-C stays unused behind the pod's end wall. Its IN+/IN-/OUT+/OUT-/B+/B- holes (circles on "
                     "the fab layer, positions ASSUMED - measure your module) are joined by short insulated leads to the "
                     "holes of this footprint (IN- and both OUT- holes are pad 4: one ground inside the module)",
                     items, attr="through_hole", extra_props=("(duplicate_pad_numbers_are_jumpers yes)",))


# ---- right-angle 2.54 mm SMD pin headers on the copper side, pins pointing along +X.
# Generic: housing 2.54 mm from X = 0 (back) to 2.54, pins 6 mm beyond it, SMD tails 2 mm behind the
# housing (ASSUMED - measure your part). Harwin M20-890: the KiCad library footprint's geometry.
def header_generic(n, tail=2.0):
    p = 2.54
    ys = [(i - (n - 1) / 2) * p for i in range(n)]
    items = [smd_pad(str(i + 1), -tail / 2 - 0.25, y, tail + 0.5, 1.0) for i, y in enumerate(ys)]
    w = n * p / 2
    items += [fp_rect(0, -w, p, w, "F.Fab", 0.1)]
    items += [fp_line(p, y, p + 6, y, "F.Fab", 0.64) for y in ys]
    items += [fp_rect(-tail - 0.5, -w - 0.25, p + 6.25, w + 0.25, "F.CrtYd", 0.05)]
    items += [fp_line(0, -w - 0.15, p, -w - 0.15, "F.SilkS"), fp_line(0, w + 0.15, p, w + 0.15, "F.SilkS")]
    return footprint(f"PinHeader_1x{n:02d}_P2.54mm_Horizontal_SMD_Generic",
                     f"Right-angle 2.54 mm SMD pin header, 1x{n}, generic: tails {tail} mm behind the housing ASSUMED - "
                     "measure your part. Pins along +X", items)


def sot23_6_milling():
    """SOT-23-6 for 0.4 mm milling clearance: lands 0.55 mm wide (0.40 mm apart), the middle lands
    (2, 5) 0.7 mm longer outwards so that a 0.6 mm track can leave them between the corner lands."""
    items = []
    for i, (x, y) in enumerate([(-1.35, -0.95), (-1.35, 0), (-1.35, 0.95), (1.35, 0.95), (1.35, 0), (1.35, -0.95)]):
        ext = 0.7 if y == 0 else 0.0
        cx = x + (ext / 2 if x > 0 else -ext / 2)
        items.append(smd_pad(str(i + 1), cx, y, 1.56 + ext, 0.55, "rect"))
    items += [fp_rect(-0.8, -1.45, 0.8, 1.45, "F.Fab", 0.1), fp_rect(-2.85, -1.75, 2.85, 1.75, "F.CrtYd", 0.05),
              fp_line(-0.8, -1.6, 0.8, -1.6, "F.SilkS"), fp_line(-0.8, 1.6, 0.8, 1.6, "F.SilkS"),
              '(fp_circle (center -2.3 -1.6) (end -2.15 -1.6) (stroke (width 0.3) (type solid)) (fill no) (layer "F.SilkS"))']
    return footprint("SOT-23-6_Milling", "SOT-23-6 (0.95 mm pitch) with narrowed lands for a 0.4 mm milling clearance; "
                     "lands 2 and 5 lengthened outwards", items)


def harwin_1x02():
    src = open(f"{KLIB}/footprints/Connector_Harwin.pretty/Harwin_M20-89003xx_1x03_P2.54mm_Horizontal.kicad_mod").read()
    e = sx_parse(src)
    keep = []
    for x in e:
        if isinstance(x, list) and x[0] == "pad":
            if uq(x[1]) == "3":
                continue
            at = find(x, "at")[0]
            at[2] = f"{float(at[2]) + 1.27:.3f}"
        if isinstance(x, list) and x[0] in ("fp_line", "fp_rect", "fp_poly", "fp_arc", "fp_circle"):
            pts = find(x, "start") + find(x, "end")
            ys = [float(p[2]) for p in pts]
            if any(y > 2.2 for y in ys) and not any(y > 4 for y in ys):
                continue                      # third pin's drawing
            for p in pts:
                y = float(p[2])
                p[2] = f"{(y + 1.27 if y < -4 else y - 1.27 if y > 4 else y + 1.27):.3f}"
        if isinstance(x, list) and x[0] == "model":
            continue
        keep.append(x)
    keep[1] = '"Harwin_M20-89002xx_1x02_P2.54mm_Horizontal"'
    for x in keep:
        if isinstance(x, list) and x[0] == "descr":
            x[1] = q("Harwin M20-890 right-angle SMD header, 2 pins: the KiCad library's 1x03 footprint with the third pin "
                     "removed (M20-890 parts start at 3 ways in the KiCad library; cut a 3-way part or check Harwin's range) | " + STAMP)
        if isinstance(x, list) and x[0] == "property" and uq(x[1]) == "Value":
            x[2] = '"Harwin_M20-89002xx_1x02_P2.54mm_Horizontal"'
    return sx_dump(keep) + "\n"


# ---- HandFab logo: silkscreen (fine) and engraving outline (simplified, V-bit)
def logo_shapes():
    """Logo in SVG units (0..100, Y down): filled shapes and white detail shapes, as polygons."""
    svg = open(LOGO_SVG).read()

    def rrect(x, y, w, h, r, n=8):
        pts = []
        for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
            for k in range(n + 1):
                a = math.radians(a0 + 90 * k / n)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        return pts

    def path(d):
        pts, cur = [], (0, 0)
        toks = re.findall(r"[MLCZ]|-?[\d.]+", d)
        i = 0
        while i < len(toks):
            t = toks[i]
            if t in "ML":
                cur = (float(toks[i + 1]), float(toks[i + 2]))
                pts.append(cur)
                i += 3
            elif t == "C":
                p1 = (float(toks[i + 1]), float(toks[i + 2]))
                p2 = (float(toks[i + 3]), float(toks[i + 4]))
                p3 = (float(toks[i + 5]), float(toks[i + 6]))
                for k in range(1, 7):
                    s = k / 6
                    pts.append(tuple((1 - s) ** 3 * a + 3 * (1 - s) ** 2 * s * b + 3 * (1 - s) * s * s * c + s ** 3 * dd
                                     for a, b, c, dd in zip(cur, p1, p2, p3)))
                cur = p3
                i += 7
            else:
                i += 1
        return pts

    fill, white = [], []
    for m in re.finditer(r'<path d="([^"]+)"', svg):
        fill.append(path(m.group(1)))
    for m in re.finditer(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" rx="([\d.]+)"', svg):
        fill.append(rrect(*map(float, m.groups())))
    for m in re.finditer(r'<line x1="([\d.]+)" y1="([\d.]+)" x2="([\d.]+)" y2="([\d.]+)" stroke="white" stroke-width="([\d.]+)"', svg):
        x1, y1, x2, y2, w = map(float, m.groups())
        white.append([(x1, y1 - w / 2), (x2, y1 - w / 2), (x2, y2 + w / 2), (x1, y2 + w / 2)])
    for m in re.finditer(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)" fill="white"', svg):
        cx, cy, r = map(float, m.groups())
        white.append([(cx + r * math.cos(2 * math.pi * k / 16), cy + r * math.sin(2 * math.pi * k / 16)) for k in range(16)])
    return fill, white


def logo_fps(height):
    """Two footprints: B.SilkS logo with the white details cut out, and the engraving outline on User.1."""
    import pcbnew
    fill, white = logo_shapes()
    ys = [p[1] for s in fill for p in s]
    xs = [p[0] for s in fill for p in s]
    k = height / (max(ys) - min(ys))
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2

    def to_set(shapes, grow=0.0):
        ps = pcbnew.SHAPE_POLY_SET()
        for s in shapes:
            ln = pcbnew.SHAPE_LINE_CHAIN()
            for x, y in s:
                ln.Append(pcbnew.FromMM((x - cx) * k), pcbnew.FromMM((y - cy) * k))
            ln.SetClosed(True)
            ps.AddOutline(ln)
        ps.Simplify()
        if grow:
            ps.Inflate(pcbnew.FromMM(grow), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, pcbnew.FromMM(0.01))
        return ps

    def polys(ps, layer, w=0.0, fillit=True):
        out = []
        for i in range(ps.OutlineCount()):
            ln = ps.Outline(i)
            pts = " ".join(f"(xy {pcbnew.ToMM(ln.CPoint(j).x):.3f} {pcbnew.ToMM(ln.CPoint(j).y):.3f})" for j in range(ln.PointCount()))
            out.append(f'(fp_poly (pts {pts}) (stroke (width {w}) (type solid)) (fill {"yes" if fillit else "no"}) (layer "{layer}"))')
        return out

    silk = to_set(fill)
    silk.BooleanSubtract(to_set(white))
    silk.Fracture()
    silk_fp = footprint("HandFab_Logo_Silk", f"HandFab logo, {height} mm high, silkscreen; placed on the non-copper face "
                        "(white details cut out; lines {:.2f} mm)".format(1.5 * k),
                        polys(silk, "F.SilkS"), attr="exclude_from_pos_files exclude_from_bom")
    # engraving: union of the shapes, slightly grown so that the gaps between the fingers stay >= 0.5 mm,
    # drawn as outline only (one V-bit pass along it); the white details are left out
    eng = to_set(fill)
    eng.Simplify()
    eng_fp = footprint("HandFab_Logo_Engrave", f"HandFab logo, {height} mm high, simplified outline for V-bit engraving "
                       "on layer User.1 (no detail lines or dots: below about 0.4 mm they do not survive)",
                       polys(eng, "User.1", 0.3, False), attr="exclude_from_pos_files exclude_from_bom")
    return silk_fp, eng_fp, k


def write_footprints(pad_d, extra=None):
    d = os.path.join(OUT, "pechand.pretty")
    os.makedirs(d, exist_ok=True)
    fps = {"PinHeader_1x02_P2.54mm_Horizontal_SMD_Generic": header_generic(2),
           "PinHeader_1x03_P2.54mm_Horizontal_SMD_Generic": header_generic(3),
           "Harwin_M20-89002xx_1x02_P2.54mm_Horizontal": harwin_1x02(), "SOT-23-6_Milling": sot23_6_milling()}
    silk, eng, k = logo_fps(LOGO_H)
    fps["HandFab_Logo_Silk"], fps["HandFab_Logo_Engrave"] = silk, eng
    fps.update(extra or {})
    for n, t in fps.items():
        open(os.path.join(d, n + ".kicad_mod"), "w").write(t)
    return k


# ================================================================ SYMBOLS AND SCHEMATIC
def lib_symbol(lib, name):
    src = open(f"{KLIB}/symbols/{lib}.kicad_sym").read()
    i = src.find(f'\n\t(symbol "{name}"\n')
    assert i >= 0, (lib, name)
    depth, j = 0, i + 2
    while True:
        c = src[j]
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                break
        elif c == '"':
            j = src.index('"', j + 1)
            while src[j - 1] == "\\":
                j = src.index('"', j + 1)
        j += 1
    e = sx_parse(src[i + 2:j + 1])
    e[1] = q(f"{lib}:{name}")
    return e


def own_symbol(name, ref, pins_l, pins_r, hw=7.62, descr=""):
    """Block symbol; pins (number, name, type)."""
    rows = max(len(pins_l), len(pins_r))
    h = (rows + 1) * 2.54
    pins = []
    for side, pl in ((-1, pins_l), (1, pins_r)):
        for i, (num, pname, typ) in enumerate(pl):
            y = h / 2 - 2.54 * (i + 1)
            pins.append(f'(pin {typ} line (at {side * (hw + 2.54):.2f} {y:.2f} {0 if side < 0 else 180}) (length 2.54)'
                        f' (name {q(pname)} (effects (font (size 1.27 1.27)))) (number {q(num)} (effects (font (size 1.27 1.27)))))')
    text = f'''(symbol {q("pechand:" + name)} (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)
  (property "Reference" {q(ref)} (at 0 {h / 2 + 1.27:.2f} 0) (effects (font (size 1.27 1.27))))
  (property "Value" {q(name)} (at 0 {-h / 2 - 1.27:.2f} 0) (effects (font (size 1.27 1.27))))
  (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (property "Description" {q(descr)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (symbol {q(name + "_0_1")} (rectangle (start {-hw:.2f} {h / 2:.2f}) (end {hw:.2f} {-h / 2:.2f}) (stroke (width 0.254) (type default)) (fill (type background))))
  (symbol {q(name + "_1_1")} {" ".join(pins)}))'''
    return sx_parse(text)


OWN_SYMBOLS = {
    "ATtiny3224-SSU": ("U", [("1", "VDD", "power_in"), ("2", "PA4", "bidirectional"), ("3", "PA5", "bidirectional"),
                             ("4", "PA6", "bidirectional"), ("5", "PA7", "bidirectional"), ("6", "PB3/RXD", "bidirectional"),
                             ("7", "PB2/TXD", "bidirectional")],
                       [("14", "GND", "power_in"), ("13", "PA3", "bidirectional"), ("12", "PA2", "bidirectional"),
                        ("11", "PA1", "bidirectional"), ("10", "PA0/UPDI", "bidirectional"), ("9", "PB0/WO0", "bidirectional"),
                        ("8", "PB1/WO1", "bidirectional")],
                       "Microchip ATtiny3224 (tinyAVR 2-series, 32 KB flash, 3 KB SRAM), SOIC-14; runs from the cell (1.8-5.5 V, 10 MHz at 2.7 V or more)"),
    "CH340N": ("U", [("1", "UD+", "bidirectional"), ("2", "UD-", "bidirectional"), ("3", "GND", "power_in"), ("4", "RTS#", "output")],
               [("5", "VCC", "power_in"), ("6", "TXD", "output"), ("7", "RXD", "input"), ("8", "V3", "passive")],
               "WCH CH340N USB to serial, SOP-8, internal clock; 5 V supply mode (VCC 4.0-5.3 V, V3 to 100 nF)"),
    "USB-C_Breakout": ("J", [("1", "VBUS", "passive"), ("4", "GND", "passive")], [("3", "D+", "passive"), ("2", "D-", "passive")],
                       "USB-C receptacle breakout module (VBUS, GND, D+, D-; 5.1 k CC resistors on the module), joined by leads"),
    "Charger_TP4056_USB-C": ("U", [("5", "IN+", "passive"), ("2", "B+", "passive"), ("3", "B-", "passive")],
                             [("1", "OUT+", "passive"), ("4", "OUT-/IN-", "passive")],
                             "TP4056-type 1 A charger module with protection (DW01 + 8205) and USB-C; IN- and OUT- are one ground on the module"),
}


SYM_HW = {"ATtiny3224-SSU": 12.7, "Charger_TP4056_USB-C": 10.16}   # body half-widths: room for the pin names


UNCONNECTED = {}


def find_all(e, key):
    out = []
    for x in e:
        if isinstance(x, list):
            if x and x[0] == key:
                out.append(x)
            else:
                out += find_all(x, key)
    return out


def pin_points(sym):
    """number -> (x, y, angle) of each pin's connection point, symbol frame (Y up)."""
    out = {}

    def walk(e):
        for x in e:
            if isinstance(x, list):
                if x[0] == "pin":
                    at = find(x, "at")[0]
                    num = uq(find(x, "number")[0][1])
                    out[num] = (float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0, x[1])
                else:
                    walk(x)
    walk(sym)
    return out


# reference, library symbol, value, footprint, schematic position (mm), fitted, extra fields
FP_HDR3 = FP_HDR2 = None          # set by the header option


def parts():
    h3 = FP_HDR3
    h2 = FP_HDR2
    R12, R08 = "Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder", "Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder"
    C12, C08 = "Capacitor_SMD:C_1206_3216Metric_Pad1.33x1.80mm_HandSolder", "Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder"
    p = [
        ("U1", "pechand:ATtiny3224-SSU", "ATtiny3224-SSU", "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm", (195, 110)),
        ("U2", "pechand:Charger_TP4056_USB-C", "TP4056 USB-C module", "pechand:TP4056_USB-C_Module_Leads", (85, 45)),
        ("U4", "pechand:CH340N", "CH340N", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", (35, 110)),
        ("J7", "pechand:USB-C_Breakout", "USB-C breakout", "pechand:USB-C_Breakout_Leads", (25, 45)),
        ("J1", "Connector_Generic:Conn_01x03", "Servo 1", h3, (30, 165)),
        ("J2", "Connector_Generic:Conn_01x03", "Servo 2", h3, (80, 165)),
        ("J3", "Connector_Generic:Conn_01x02", "Cell", h2, (140, 45)),
        ("J4", "Connector_Generic:Conn_01x02", "Main switch", h2, (230, 45)),
        ("J5", "Connector_Generic:Conn_01x02", "Button", h2, (130, 165)),
        ("J6", "Connector_Generic:Conn_01x03", "Sensor", h3, (180, 165)),
        ("F1", "Device:Polyfuse", "PTC fuse 1206, hold ~2 A, >=6 V", "Fuse:Fuse_1206_3216Metric_Pad1.42x1.75mm_HandSolder", (175, 45)),
        ("C1", "Device:C_Polarized", "470uF 6.3V polymer", "Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D_HandSolder", (340, 45)),
        ("R2", "Device:R", "1R", R12, (265, 45)),
        ("C4", "Device:C", "100nF", C08, (285, 45)),
        ("C5", "Device:C", "10uF 10V X5R", C12, (305, 45)),
        ("R3", "Device:R", "4.7k", R12, (120, 110)),
        ("R5", "Device:R", "4.7k", R12, (140, 110)),
        ("C6", "Device:C", "100nF", C08, (80, 110)),
        ("C7", "Device:C", "100nF", C08, (100, 110)),
        ("R4", "Device:R", "1k", R12, (325, 110)),
        ("D1", "Device:LED", "LED", "LED_SMD:LED_1206_3216Metric_Pad1.42x1.75mm_HandSolder", (295, 110)),
        ("R1", "Device:R", "1k", R08, (265, 110)),
        ("TP1", "Connector:TestPoint", "UPDI", "TestPoint:TestPoint_Pad_D1.5mm", (245, 100)),
    ]
    if BOOST:
        p += [
            ("U3", "Regulator_Switching:MT3608", "MT3608", "pechand:SOT-23-6_Milling", (250, 170)),
            ("L1", "Device:L", "4.7uH 6x6mm shielded, Isat>=3A", "Inductor_SMD:L_Bourns_SRN6045TA", (300, 165)),
            ("D2", "Device:D_Schottky", "SS34 (3A 40V Schottky)", "Diode_SMD:D_SMA", (365, 165)),
            ("C2", "Device:C", "22uF 16V X5R", C12, (30, 210)),
            ("C3", "Device:C", "22uF 16V X5R", C12, (60, 210)),
            ("R6", "Device:R", "73.2k 1%", R08, (90, 210)),
            ("R7", "Device:R", "10k 1%", R08, (120, 210)),
            ("JP1", "Device:R", "0R: servos from the cell", R12, (150, 210)),
            ("JP2", "Device:R", "0R: servos from 5 V boost", R12, (200, 210)),
        ]
    return p


def nets():
    """Pin numbers: pin 1 of a header is its distal pin (vertical headers) or its lowest pin (the servo
    headers, which lie along the board). Proximal to distal or bottom to top: servo [GND, +, SIG];
    cell [-, +]; button [BUTTON, GND]; sensor [GND, OUT, VDD]; switch [from fuse, to the board]."""
    n = {
        "CELL+": ["U2.2", "J3.1"], "CELL-": ["U2.3", "J3.2"],
        "CHG_OUT": ["U2.1", "F1.1"], "SW_IN": ["F1.2", "J4.2"],
        "VBAT": ["J4.1", "R2.1"],
        "VSERVO": ["C1.1", "J1.2", "J2.2"],
        "GND": ["U2.4", "U1.14", "U4.3", "J7.4", "C1.2", "J1.1", "J2.1", "J5.1", "J6.3", "C4.2", "C5.2", "C6.2", "C7.2"],
        "VDD": ["U1.1", "R2.2", "C4.1", "C5.1", "J6.1"],
        "VBUS": ["J7.1", "U2.5", "U4.5", "C6.1"],
        "USB_D+": ["J7.3", "U4.1"], "USB_D-": ["J7.2", "U4.2"], "V3": ["U4.8", "C7.1"],
        "CH_RX": ["U4.7", "R3.2"], "UTX": ["R3.1", "U1.7"],
        "CH_TX": ["U4.6", "R5.2"], "URX": ["R5.1", "U1.6"],
        "SENSOR": ["J6.2", "R4.1"], "SEN": ["R4.2", "U1.2"],
        "BUTTON": ["U1.3", "J5.2"],
        "LED_A": ["U1.4", "R1.1"], "LED_R": ["R1.2", "D1.2"], "LED_K": ["D1.1", "U1.5"],
        "SERVO1": ["U1.9", "J1.3"], "SERVO2": ["U1.8", "J2.3"],
        "UPDI": ["U1.10", "TP1.1"],
    }
    if BOOST:
        n["VBAT"] += ["L1.1", "U3.5", "U3.4", "C2.1", "JP1.1"]
        n["VSERVO"] += ["JP1.2", "JP2.2"]
        n["SW"] = ["L1.2", "U3.1", "D2.2"]
        n["VBOOST"] = ["D2.1", "C3.1", "R6.1", "JP2.1"]
        n["FB"] = ["R6.2", "R7.1", "U3.3"]
        n["GND"] += ["U3.2", "C2.2", "C3.2", "R7.2"]
    else:
        n["VBAT"] += n.pop("VSERVO")
    return n


NOTES = [
    "PEC HAND electronics board: one single-sided board for the servo drive (docs/pechand-electronics.md, section 8).",
    "Cell -> charger B+/B-; OUT+ -> F1 -> main switch (off board, J4) -> VBAT: servo supply, and R2 + C5 -> VDD of the ATtiny3224.",
    "USB-C breakout J7: VBUS -> charger IN+ and CH340N (5 V mode). The charger module's own USB-C is not used.",
    "Serial: ATtiny TXD (PB2) -> R3 -> CH340N RXD; CH340N TXD -> R5 -> ATtiny RXD (PB3). R3/R5 limit the current between the 5 V CH340N and the cell-powered ATtiny.",
    "Upload: Optiboot on the default USART pins; the sketch resets into the bootloader when avrdude starts (no RTS reset). Bootloader and recovery: UPDI at TP1 (VDD, GND at J6).",
    "Battery voltage: read as VDD through the ADC's internal VDDDIV10 channel (R2 is 1 ohm). Sensor (J6) runs from VDD, 3.0-4.2 V: it must accept that and give a ratiometric output.",
    "Servo supply: fit JP1 (servos from the cell) OR JP2 (servos from the 5 V boost U3), never both.",
    "U3, L1, D2, C2, C3, R6, R7, JP2 only for servos rated 4.8-6 V (fit JP1 instead for servos that run from the cell).",
    "CELL- is the cell's negative before the module's protection switch: it is NOT ground. GND is the module's OUT- / IN-.",
    "Status LED D1 is driven by two pins (PA6 high, PA7 low).",
    "Experimental bench prototype; values are starting points, not checked by measurement.",
]


def schematic():
    ps, ns = parts(), nets()
    net_of = {pin: net for net, pins in ns.items() for pin in pins}
    assert sum(len(v) for v in ns.values()) == len(net_of), "pin in two nets"
    libs = {}
    for _, lid, *_ in ps:
        if lid not in libs:
            lib, name = lid.split(":")
            libs[lid] = own_symbol(name, OWN_SYMBOLS[name][0], *OWN_SYMBOLS[name][1:3], hw=SYM_HW.get(name, 7.62),
                                   descr=OWN_SYMBOLS[name][3]) \
                if lib == "pechand" else lib_symbol(lib, name)
    libs["power:PWR_FLAG"] = lib_symbol("power", "PWR_FLAG")
    root = uid("root")
    body = []
    known = set()

    def place(ref, lid, value, fp, pos, flag=False):
        x, y = pos
        geo = pin_points(libs[lid])
        known.update(f"{ref}.{n}" for n in geo)
        pins = " ".join(f'(pin {q(n)} (uuid {uid(ref, n)}))' for n in geo)
        dnp = "no"
        # reference and value: beside a two-pin part drawn upright, above any other symbol
        vert = all(round(a) % 180 == 90 for (_, _, a, _) in geo.values())
        ext = max([abs(g[1]) for g in geo.values()] + [2.54])
        if vert:
            rp, vp, jt = (x + 2.54, y - 1.27), (x + 2.54, y + 1.27), " (justify left)"
        else:
            rp, vp, jt = (x, y - ext - 6.35), (x, y - ext - 3.81), ""
        body.append(f'''(symbol (lib_id {q(lid)}) (at {x:.2f} {y:.2f} 0) (unit 1) (exclude_from_sim no) (in_bom {"no" if flag or ref.startswith("TP") else "yes"}) (on_board {"no" if flag else "yes"}) (dnp {dnp})
  (uuid {uid(ref)})
  (property "Reference" {q(ref)} (at {rp[0]:.2f} {rp[1]:.2f} 0) (effects (font (size 1.27 1.27)){jt}))
  (property "Value" {q(value)} (at {vp[0]:.2f} {vp[1]:.2f} 0) (effects (font (size 1.27 1.27)){jt}))
  (property "Footprint" {q(fp)} (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (property "Datasheet" "" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))
  {pins}
  (instances (project {q(NAME)} (path {q("/" + root)} (reference {q(ref)}) (unit 1)))))''')
        for n, (px, py, ang, typ) in geo.items():
            ex, ey = x + px, y - py
            net = net_of.get(f"{ref}.{n}")
            if flag:
                continue
            if net is None:
                body.append(f'(no_connect (at {ex:.2f} {ey:.2f}) (uuid {uid(ref, n, "nc")}))')
                continue
            a = math.radians(ang + 180)                     # outward, symbol frame
            dx, dy = round(math.cos(a)) * 2.54, -round(math.sin(a)) * 2.54
            sx, sy = ex + dx, ey + dy
            body.append(f'(wire (pts (xy {ex:.2f} {ey:.2f}) (xy {sx:.2f} {sy:.2f})) (stroke (width 0) (type default)) (uuid {uid(ref, n, "w")}))')
            la = {(1, 0): 0, (-1, 0): 180, (0, -1): 90, (0, 1): 270}[(int(math.copysign(1, dx)) if dx else 0, int(math.copysign(1, dy)) if dy else 0)]
            just = "left" if la in (0, 90) else "right"
            body.append(f'(global_label {q(net)} (shape passive) (at {sx:.2f} {sy:.2f} {la}) (effects (font (size 1.27 1.27)) (justify {just})) (uuid {uid(ref, n, "l")})'
                        f' (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {sx:.2f} {sy:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes))))')

    for ref, lid, value, fp, pos in ps:
        place(ref, lid, value, fp, (round(pos[0] / 2.54) * 2.54, round(pos[1] / 2.54) * 2.54))
        for x in find_all(libs[lid], "pin"):
            num = uq(find(x, "number")[0][1])
            if f"{ref}.{num}" not in net_of:
                pname = uq(find(x, 'name')[0][1]).replace("/", "{slash}")
                UNCONNECTED[f"{ref}.{num}"] = f"unconnected-({ref}-{pname}-Pad{num})"
    # power flags on the nets that a module drives (the modules' pins are passive or power_in)
    for i, net in enumerate(["GND", "VBAT", "VBUS", "VDD"]):
        x, y = (138 + 7 * i) * 2.54, 10 * 2.54
        ref = f"#FLG0{i + 1}"
        geo = pin_points(libs["power:PWR_FLAG"])
        place(ref, "power:PWR_FLAG", "PWR_FLAG", "", (x, y), flag=True)
        (px, py, _, _), = geo.values()
        body.append(f'(wire (pts (xy {x + px:.2f} {y - py:.2f}) (xy {x + px:.2f} {y - py + 2.54:.2f})) (stroke (width 0) (type default)) (uuid {uid(ref, "w")}))')
        body.append(f'(global_label {q(net)} (shape passive) (at {x + px:.2f} {y - py + 2.54:.2f} 270) (effects (font (size 1.27 1.27)) (justify right)) (uuid {uid(ref, "l")})'
                    f' (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {x + px:.2f} {y - py + 2.54:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes))))')
    assert set(net_of) <= known, set(net_of) - known
    for i, line in enumerate(NOTES):
        body.append(f'(text {q(line)} (exclude_from_sim no) (at 20 {238 + 4 * i:.2f} 0) (effects (font (size 1.6 1.6)) (justify left bottom)) (uuid {uid("note", i)}))')
    lib_text = "\n".join(sx_dump(libs[k], 2) for k in sorted(libs))
    return f'''(kicad_sch
  (version 20250114)
  (generator "pechand_board_py")
  (generator_version "10.0")
  (uuid {root})
  (paper "A3")
  (title_block
    (title "PEC HAND electronics board (servo drive)")
    (date "{DATE}")
    (rev "{VER}")
    (company "PEC HAND")
    (comment 1 "First version generated by tools/electronics/board.py; this file is now the source")
    (comment 2 "Experimental bench prototype")
  )
  (lib_symbols
{lib_text}
  )
{chr(10).join(body)}
  (sheet_instances (path "/" (page "1")))
  (embedded_fonts no)
)
''', ns


# the library's version stamp (tools/version.py) lives in a symbol of its own that no schematic
# uses, so the symbols placed in the schematic carry no stamp and their embedded copies stay equal
def stamp_symbol():
    return (f'(symbol "pechand_version" (exclude_from_sim yes) (in_bom no) (on_board no)\n'
            f'\t\t(property "Reference" "#VER" (at 0 2.54 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'\t\t(property "Value" "pechand_version" (at 0 0 0) (effects (font (size 1.27 1.27))))\n'
            f'\t\t(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'\t\t(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'\t\t(property "Description" {q("Version stamp of this library, not a part | " + STAMP)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'\t\t(symbol "pechand_version_0_1" (rectangle (start -1.27 1.27) (end 1.27 -1.27) (stroke (width 0) (type default)) (fill (type none)))))')


def lib_tables():
    """Project library tables: the project library and the KiCad libraries used (KiCad 10 path variables)."""
    syms = sorted({lid.split(":")[0] for _, lid, *_ in parts()} | {"power"})
    fps = sorted({fp.split(":")[0] for *_, fp, _ in parts()})
    open(os.path.join(OUT, "sym-lib-table"), "w").write("(sym_lib_table\n  (version 7)\n" + "".join(
        f'  (lib (name "{n}") (type "KiCad") (uri "' + ("${KIPRJMOD}/pechand.kicad_sym" if n == "pechand" else "${KICAD10_SYMBOL_DIR}/" + n + ".kicad_sym") + '") (options "") (descr ""))\n'
        for n in syms) + ")\n")
    open(os.path.join(OUT, "fp-lib-table"), "w").write("(fp_lib_table\n  (version 7)\n" + "".join(
        f'  (lib (name "{n}") (type "KiCad") (uri "' + ("${KIPRJMOD}/pechand.pretty" if n == "pechand" else "${KICAD10_FOOTPRINT_DIR}/" + n + ".pretty") + '") (options "") (descr ""))\n'
        for n in fps) + ")\n")
    # project symbol library: the two block symbols
    lib = "\n".join(sx_dump(own_symbol(k, v[0], v[1], v[2], hw=SYM_HW.get(k, 7.62), descr=v[3]), 1).replace('"pechand:' + k + '"', q(k), 1) for k, v in OWN_SYMBOLS.items())
    open(os.path.join(OUT, "pechand.kicad_sym"), "w").write(
        f'(kicad_symbol_lib\n\t(version 20251024)\n\t(generator "pechand_board_py")\n\t(generator_version "10.0")\n\t{stamp_symbol()}\n\t{lib}\n)\n')


# ================================================================ DESIGN RULES
POWER_NETS = ("CELL+", "CELL-", "CHG_OUT", "SW_IN", "VBAT", "VSERVO", "VBOOST")


def rules_dru(kind):
    """The two rule sets. 'milling': CNC isolation milling of FR-1/FR-2 with a V-bit or 0.4 mm end mill.
    'pcb-maker': a common 2-layer house's capability, used single-sided (bottom copper empty)."""
    pw = " || ".join(f"A.NetName == '{n}'" for n in POWER_NETS)
    if kind == "milling":
        body = f'''# Milling rule set (CNC isolation milling, FR-1/FR-2, one copper layer, no vias, no plating)
(rule "milling: clearance"
  (constraint clearance (min 0.4mm)))
(rule "milling: signal track"
  (condition "A.Type == 'Track'")
  (constraint track_width (min 0.6mm)))
# cell and servo supply >= 1.5 mm, except the converter's own connections (IN/EN feed, switch node,
# FB) inside the rule area "boost" around the MT3608, whose pins are 0.95 mm apart: >= 0.6 mm there
(rule "milling: cell and servo supply"
  (condition "A.Type == 'Track' && ({pw}) && !A.intersectsArea('boost')")
  (constraint track_width (min 1.5mm)))
(rule "milling: copper to the long edges"
  (constraint edge_clearance (min 0.5mm)))
(rule "milling: drills 0.8 / 1.0 / 1.2"
  (constraint hole_size (min 0.8mm) (max 1.2mm)))
(rule "milling: annular ring"
  (constraint annular_width (min 0.4mm)))
(rule "milling: hole to hole"
  (constraint hole_to_hole (min 1.0mm)))
(rule "milling: no vias"
  (condition "A.Type == 'Via'")
  (constraint disallow via))
# copper is kept 1.5 mm away from both short ends by the two rule areas on the board ("end groove")
'''
    else:
        body = '''# PCB-maker rule set (a common 2-layer house, e.g. 1 oz copper, used single-sided: B.Cu stays empty)
(rule "maker: clearance"
  (constraint clearance (min 0.15mm)))
(rule "maker: track"
  (condition "A.Type == 'Track'")
  (constraint track_width (min 0.15mm)))
(rule "maker: copper to edge"
  (constraint edge_clearance (min 0.3mm)))
(rule "maker: drills"
  (constraint hole_size (min 0.3mm) (max 6.3mm)))
(rule "maker: annular ring"
  (constraint annular_width (min 0.13mm)))
(rule "maker: hole to hole"
  (constraint hole_to_hole (min 0.5mm)))
(rule "maker: silkscreen line"
  (condition "A.Layer == 'F.SilkS' || A.Layer == 'B.SilkS'")
  (constraint text_height (min 0.8mm))
  (constraint text_thickness (min 0.15mm)))
(rule "maker: no vias"
  (condition "A.Type == 'Via'")
  (constraint disallow via))
'''
    return f"(version 1)\n# {STAMP}\n{body}"


# ================================================================ BOARD
# Board frame used below: u along the board from its proximal end (USB end) towards the hand,
# v up from the lower edge, both in mm, looking at the outer (copper) face. On the KiCad page the
# outer face is the front (F.Cu), the proximal end is on the right and the upper edge at the top.
X0, Y0 = 50.0, 50.0
BL, BH = 118.5, 21.0           # board length and height: set per layout (layout_*()["size"])
RULES = {"edge_end": 1.5}       # no copper within this distance of the short ends (end grooves)


def kxy(u, v):
    """Board frame (u from the proximal end, v up from the lower edge, outer face seen from outside) to
    KiCad page coordinates: the proximal end is on the right of the page."""
    return X0 + BL - u, Y0 + BH - v


def uv(x, y):
    return X0 + BL - x, Y0 + BH - y


class Board:
    """The PCB being built: footprints, nets and tracks."""

    def __init__(self):
        import pcbnew
        self.pc = pcbnew
        self.b = pcbnew.BOARD()
        self.b.SetCopperLayerCount(1)
        self.nets = {}
        self.fps = {}

    def mm(self, x):
        return self.pc.FromMM(x)

    def net(self, name):
        if name not in self.nets:
            n = self.pc.NETINFO_ITEM(self.b, name)
            self.b.Add(n)
            self.nets[name] = n
        return self.nets[name]

    def place(self, ref, fpid, value, u, v, rot=0, back=False, sym=None):
        lib, name = fpid.split(":")
        path = os.path.join(OUT, "pechand.pretty") if lib == "pechand" else f"{KLIB}/footprints/{lib}.pretty"
        fp = self.pc.FootprintLoad(path, name)
        assert fp is not None, fpid
        fp.SetFPIDAsString(fpid)
        fp.SetReference(ref)
        fp.SetValue(value)
        x, y = kxy(u, v)
        self.b.Add(fp)
        fp.SetPosition(self.pc.VECTOR2I(self.mm(x), self.mm(y)))
        if back:
            fp.Flip(fp.GetPosition(), self.pc.FLIP_DIRECTION_LEFT_RIGHT)
        if rot:
            fp.SetOrientationDegrees(rot)
        if sym:
            fp.SetPath(self.pc.KIID_PATH(f"/{uid(sym)}"))
            fp.SetSheetname("Root")
            fp.SetSheetfile(NAME + ".kicad_sch")
        self.fps[ref] = fp
        return fp

    def pad(self, ref, num):
        """(u, v) of a pad centre."""
        for p in self.fps[ref].Pads():
            if p.GetNumber() == str(num):
                return uv(self.pc.ToMM(p.GetPosition().x), self.pc.ToMM(p.GetPosition().y))
        raise KeyError((ref, num))

    def padn(self, ref, net):
        """(u, v) of the pad of ref on net."""
        for p in self.fps[ref].Pads():
            if p.GetNetname() == net:
                return uv(self.pc.ToMM(p.GetPosition().x), self.pc.ToMM(p.GetPosition().y))
        raise KeyError((ref, net))

    def assign(self, ns):
        net_of = {pin: net for net, pins in ns.items() for pin in pins}
        for ref, fp in self.fps.items():
            for p in fp.Pads():
                key = f"{ref}.{p.GetNumber()}"
                if key in net_of:
                    p.SetNet(self.net(net_of[key]))

    def track(self, net, w, pts):
        for (u1, v1), (u2, v2) in zip(pts, pts[1:]):
            t = self.pc.PCB_TRACK(self.b)
            x1, y1 = kxy(u1, v1)
            x2, y2 = kxy(u2, v2)
            t.SetStart(self.pc.VECTOR2I(self.mm(x1), self.mm(y1)))
            t.SetEnd(self.pc.VECTOR2I(self.mm(x2), self.mm(y2)))
            t.SetWidth(self.mm(w))
            t.SetLayer(self.pc.F_Cu)
            t.SetNet(self.net(net))
            self.b.Add(t)

    def outline(self):
        """Board outline and the two copper keep-outs in the end grooves."""
        pc = self.pc
        pts = [(0, 0), (BL, 0), (BL, BH), (0, BH), (0, 0)]
        for (u1, v1), (u2, v2) in zip(pts, pts[1:]):
            s = pc.PCB_SHAPE(self.b)
            s.SetShape(pc.SHAPE_T_SEGMENT)
            x1, y1 = kxy(u1, v1)
            x2, y2 = kxy(u2, v2)
            s.SetStart(pc.VECTOR2I(self.mm(x1), self.mm(y1)))
            s.SetEnd(pc.VECTOR2I(self.mm(x2), self.mm(y2)))
            s.SetLayer(pc.Edge_Cuts)
            s.SetWidth(self.mm(0.1))
            self.b.Add(s)
        e = RULES["edge_end"]
        for name, (a, c) in (("end groove, proximal", (0, e)), ("end groove, distal", (BL - e, BL))):
            z = pc.ZONE(self.b)
            z.SetIsRuleArea(True)
            z.SetZoneName(name)
            z.SetLayer(pc.F_Cu)
            z.SetDoNotAllowTracks(True)
            z.SetDoNotAllowVias(True)
            z.SetDoNotAllowPads(True)
            z.SetDoNotAllowZoneFills(True)
            z.SetDoNotAllowFootprints(False)
            ol = z.Outline()
            ol.NewOutline()
            for u, v in ((a, 0), (c, 0), (c, BH), (a, BH)):
                x, y = kxy(u, v)
                ol.Append(self.mm(x), self.mm(y))
            self.b.Add(z)


# ================================================================ LAYOUT (first version; the KiCad files are the source after it)
BOOST = True                  # MT3608 5 V boost on the board (JP2 fitted) or servos from the cell (JP1 fitted)
LOGO_H = 8.0
HEADER = "generic"            # "generic" (tails 2 mm, measure) or "harwin" (Harwin M20-890)
S_W, P_W = 0.6, 1.5           # signal and supply track widths
HOLE_PAD, HOLE_DRILL = 1.6, 0.8


D_SHIFT = 3.0                 # everything distal of the controller sits this much further than on the XIAO board


def layout():
    """The board seen in the u/v frame (u from the proximal end, v up from the lower edge; on the KiCad
    page u runs to the left). Proximal end: USB-C breakout (front, high), status LED (front, low),
    CH340N, ATtiny3224; then the servo plugs (upper band), the cell/sensor/button/switch headers
    (lower band) and the 5 V boost at the distal end."""
    D = D_SHIFT
    VR = {"J3": 72.18 + D, "J5": 78.74 + D, "J6": 86.57 + D, "J4": 94.4 + D}   # headers pointing down: centres (u)
    # track heights (v) in the lane band (Z) and at the upright headers (V)
    Z = dict(CELLm=1.25, CELLp=3.25, BTN=4.75, GNDB=5.75, SEN=6.75, VDD=7.95, SWI=10.0, VBAT=12.25, GND=14.0, VSRV=16.37)
    V = dict(CELLm=4.25, CELLp=6.15, BTN=7.6, GNDB=8.6, SEN=9.6, VDD=10.6, SWI=12.05, VBAT=13.95, GND=15.85, VSRV=17.75)
    UC, VC = 27.5, 8.6            # ATtiny3224 centre (rotated: pins 8-14 along the top row, 1-7 along the bottom)
    CU, CV = UC - 13.035, 11.0    # CH340N centre (pins 1-4 along the top row, 5-8 along the bottom)
    L = dict(size=(118.5 + D, 21.0), chg_at=(14.5, 9.5),
             leads={"IN-": (15.6, 19.0), "IN+": (18.0, 19.0), "OUT-": (33.5, 2.3), "OUT-2": (32.0, 15.2),
                    "OUT+": (38.0, 9.8), "B-": (44.5 + D, 1.35), "B+": (46.0 + D, Z["CELLp"])},
             usb_at=(5.5, 14.5),
             lands={"D+": (12.3, 15.25), "D-": (13.9, 15.25), "GND": (14.0, 19.35), "VBUS": (18.0, 17.2)},
             boost_area=[(99.9 + D, 6.0), (115.6 + D, 6.0), (115.6 + D, 15.2), (99.9 + D, 15.2)], logo=(106.0 + D, 10.5))
    P = {"U1": (UC, VC, 90, False), "U4": (CU, CV, 270, False), "U2": (14.5, 9.5, 0, True), "J7": (5.5, 14.5, 0, False),
         "J1": (33.0 + D, 16.46, 180, False), "J2": (52.44 + D, 16.46, 180, False)}
    for r, u in VR.items():
        P[r] = (u, 3.1, 90, False)
    P.update({
        # serial: R3 (TXD -> CH340N RXD) straddles the RXD-going riser; R5 (CH340N TXD -> RXD)
        "R3": (CU + 0.635, 6.125, 0, False), "R5": (20.5, 4.4, 0, False),
        "C7": (13.5, 17.2, 180, False), "C6": (19.2, 11.4, 90, False),
        "D1": (6.0, 3.2, 0, False), "R1": (2.3, 2.125, 90, False),
        "TP1": (27.0, 14.5, 0, False),
        "C4": (33.2, 7.16, 90, False), "R2": (35.4, 9.75, 270, False), "C5": (36.0, 4.57, 270, False),
        "R4": (40.0, 4.4, 0, False), "F1": (41.5, 9.8, 180, False),
        "C1": (101.4 + D, 16.0, 270, False), "C2": (101.5 + D, 5.0, 180, False), "L1": (108.4 + D, 5.3, 90, False),
        "U3": (108.0 + D, 11.0, 180, False), "D2": (113.5 + D, 11.5, 270, False), "C3": (107.4 + D, 16.0, 0, False),
        "R6": (109.7 + D, 13.75, 0, False), "R7": (105.8 + D, 13.75, 0, False), "JP2": (111.4 + D, 18.3, 90, False),
        "JP1": (114.4 + D, 18.3, 90, False)})
    L["place"] = P
    L["UC"], L["VC"] = UC, VC
    # step of each lane up to its height at the upright headers, after servo 2's pads; top lane first
    STEP = {"VSRV": 53.6, "GND": 55.5, "VBAT": 57.4, "SWI": 59.3, "VDD": 60.8, "SEN": 61.8, "GNDB": 62.8,
            "BTN": 63.8, "CELLp": 65.3, "CELLm": 67.2}
    STEP = {k: x + D for k, x in STEP.items()}

    def route(bd):
        pad, T, LE = bd.pad, bd.track, L["leads"]
        S, PW = S_W, P_W
        J = lambda r, k: VR[r] + k * 1.27              # header pin u, k in half pitches from the centre

        def lane(net, key, w, before, after):
            T(net, w, before + [(STEP[key], Z[key]), (STEP[key], V[key])] + after)
        u1 = lambda n: pad("U1", n)
        # ---- servo signals over the top: servo 2 above everything, servo 1 into J1.3
        x8, x9 = u1(8)[0], u1(9)[0]
        T("SERVO2", S, [u1(8), (x8, 20.2), (48.6 + D, 20.2), (48.6 + D, 19.0), pad("J2", 3)])
        T("SERVO1", S, [u1(9), (x9, 19.0), pad("J1", 3)])
        # ---- UPDI test pad
        T("UPDI", S, [u1(10), (u1(10)[0], 13.0), (27.0, 13.6), pad("TP1", 1)])
        # ---- ground of the ATtiny: pin 14 -> C4 and up to J1.1; the top hole of the charger's OUT- on it
        g14 = u1(14)
        T("GND", S, [g14, (32.0, g14[1]), (32.0, 14.0), pad("J1", 1)])
        T("GND", S, [(32.0, g14[1]), (32.0, 9.0), bd.padn("C4", "GND")])
        T("GND", 1.0, [(32.0, 14.0), LE["OUT-2"]])
        # ---- VDD: pin 1 -> C4 -> C5 -> lane; R2 (1 ohm) from VBAT feeds it
        v1 = u1(1)
        PN = bd.padn
        c4v, c5v, c5g = PN("C4", "VDD"), PN("C5", "VDD"), PN("C5", "GND")
        r2v, r2b = PN("R2", "VDD"), PN("R2", "VBAT")
        T("VDD", S, [v1, (c4v[0], v1[1]), c4v])
        T("VDD", S, [(c4v[0], v1[1]), (c5v[0], v1[1]), c5v])
        T("VDD", S, [(r2v[0], v1[1]), r2v])
        T("GND", S, [c5g, (c5g[0], 2.3)])
        lane("VDD", "VDD", S, [(c5v[0], v1[1]), (42.0, v1[1]), (42.0, Z["VDD"])],
             [(J("J6", 2), V["VDD"]), (J("J6", 2), 1.85)])
        lane("VBAT", "VBAT", PW, [r2b, (r2b[0], Z["VBAT"])],
             [(98.4 + D, V["VBAT"]), (98.4 + D, 1.6), (116.15 + D, 1.6), (116.15 + D, 16.75), pad("JP1", 1)])
        T("VBAT", PW, [pad("J4", 1), (98.4 + D, 1.85)])
        # ---- sensor: pin 2 down, R4, lane
        s2 = u1(2)
        r4m, r4s = PN("R4", "SEN"), PN("R4", "SENSOR")
        T("SEN", S, [s2, (s2[0], 4.25), (32.4, 4.25), (32.8, 4.4), r4m])
        lane("SENSOR", "SEN", S, [r4s, (43.0, 4.4), (43.0, Z["SEN"])], [(J("J6", 0), V["SEN"]), (J("J6", 0), 1.85)])
        # ---- ground for the button and sensor plugs: from the charger's bottom OUT- hole
        lane("GND", "GNDB", S, [LE["OUT-"], (44.0, 2.3), (44.0, Z["GNDB"])],
             [(J("J5", 1), V["GNDB"]), (J("J5", 1), 1.85), (J("J6", -2), 1.85)])
        # ---- button: pin 3 down to the lowest track
        b3 = u1(3)
        lane("BUTTON", "BTN", S, [b3, (b3[0], 0.8), (45.0, 0.8), (45.0, Z["BTN"])],
             [(J("J5", -1), V["BTN"]), (J("J5", -1), 1.85)])
        # ---- status LED: two pins (PA6 anode side through R1, PA7 cathode)
        a4, k5 = u1(4), u1(5)
        r1a, r1l = PN("R1", "LED_A"), PN("R1", "LED_R")
        T("LED_A", S, [a4, (a4[0], 0.8), (r1a[0], 0.8), r1a])
        T("LED_K", S, [k5, (k5[0], 1.9), (pad("D1", 1)[0], 1.9), pad("D1", 1)])
        T("LED_R", S, [r1l, pad("D1", 2)])
        # ---- serial
        tx, rx = u1(7), u1(6)
        r3u, r3c, r5u, r5c = PN("R3", "UTX"), PN("R3", "CH_RX"), PN("R5", "URX"), PN("R5", "CH_TX")
        T("UTX", S, [tx, r3u])
        T("URX", S, [rx, (rx[0], 4.4), r5u])
        T("CH_TX", S, [r5c, (pad("U4", 6)[0], 4.4), pad("U4", 6)])
        T("CH_RX", S, [r3c, (pad("U4", 7)[0], r3c[1] + 0.3), pad("U4", 7)])
        # ---- CH340N: V3 cap, VCC/VBUS, ground, USB data lands
        v3 = pad("U4", 8)
        c7v, c7g = PN("C7", "V3"), PN("C7", "GND")
        T("V3", S, [v3, (11.1, v3[1]), (11.1, c7v[1]), c7v])
        gp = pad("U4", 3)
        T("GND", S, [gp, (gp[0], 19.0), LE["IN-"]])
        T("GND", S, [c7g, (gp[0], c7g[1])])
        c6v, c6g = PN("C6", "VBUS"), PN("C6", "GND")
        T("GND", S, [c6g, (17.0, 11.7), (gp[0], 11.7), gp])
        T("GND", S, [pad("J7", 4), (gp[0], 19.35)])
        vc = pad("U4", 5)
        T("VBUS", S, [vc, (20.8, vc[1]), (20.8, 17.2), pad("J7", 1)])
        T("VBUS", S, [(c6v[0], vc[1]), c6v])
        T("VBUS", P_W, [pad("J7", 1), LE["IN+"]])
        T("USB_D+", S, [pad("U4", 1), pad("J7", 3)])
        T("USB_D-", S, [pad("U4", 2), pad("J7", 2)])
        # ---- charger output, fuse, switch, cell
        T("CHG_OUT", PW, [LE["OUT+"], pad("F1", 1)])
        lane("SW_IN", "SWI", PW, [pad("F1", 2), (pad("F1", 2)[0] + 1.0, Z["SWI"])], [(J("J4", -1), V["SWI"]), (J("J4", -1), 1.85)])
        lane("CELL-", "CELLm", PW, [LE["B-"], (45.0 + D, Z["CELLm"])], [(J("J3", -1), V["CELLm"]), (J("J3", -1), 1.85)])
        lane("CELL+", "CELLp", PW, [LE["B+"]], [(J("J3", 1), V["CELLp"]), (J("J3", 1), 1.85)])
        # ---- servo band: ground and servo supply run under the plugs from pad to pad
        lane("GND", "GND", 1.2, [(34.75, Z["GND"])], [(105.0 + D, V["GND"])])
        lane("VSERVO", "VSRV", PW, [pad("J1", 2), (31.75 + D, Z["VSRV"])], [(100.6 + D, V["VSRV"])])
        # ---- boost block (rule area "boost": converter connections >= 0.6 mm)
        d = lambda pts: [(x + D, y) for x, y in pts]
        T("GND", PW, d([(104.6, V["GND"]), (104.6, 3.6)]))
        T("GND", PW, [pad("C1", 2)] + d([(104.6, 12.79)]))
        T("VSERVO", PW, [pad("C1", 1)] + d([(101.4, 19.7), (114.4, 19.7)]))
        T("VBAT", PW, [pad("C2", 1)] + d([(98.4, 5.0)]))
        T("GND", PW, [pad("C2", 2)] + d([(104.6, 5.0)]))
        T("SW", S, d([(106.17, 9.95), (106.17, 8.0), (107.2, 8.0)]))
        T("SW", PW, d([(110.6, 8.0), (112.0, 8.0), (113.5, 9.5)]))
        T("VBAT", S, d([(116.15, 11.5), (110.8, 11.5), (110.8, 11.0)]))
        T("VBAT", S, d([(110.8, 11.5), (110.8, 11.95), (110.0, 11.95)]))
        T("VBOOST", PW, d([(112.9, 14.0), (111.4, 14.0)]) + [pad("JP2", 1)])
        T("VBOOST", 1.0, d([(111.4, 15.5), (109.3, 15.5)]))
        T("GND", PW, [pad("C3", 2)] + d([(104.6, 16.0)]))
        T("FB", S, d([(106.17, 12.05), (106.8, 12.68)]) + [pad("R7", 1), pad("R6", 2)])
        T("GND", S, [pad("R7", 2)] + d([(104.6, 13.75)]))
    L["route"] = route
    return L


def silk(bd, L):
    """Non-copper face: logo, version text; engraving outline of the logo on User.1."""
    pc = bd.pc

    def text(s, u, v, size):
        t = pc.PCB_TEXT(bd.b)
        t.SetText(s)
        x, y = kxy(u, v)
        t.SetPosition(pc.VECTOR2I(bd.mm(x), bd.mm(y)))
        t.SetLayer(pc.B_SilkS)
        t.SetTextSize(pc.VECTOR2I(bd.mm(size), bd.mm(size)))
        t.SetTextThickness(bd.mm(0.15))
        t.SetMirrored(True)
        bd.b.Add(t)
    lu, lv = L["logo"]
    bd.place("LOGO1", "pechand:HandFab_Logo_Silk", "HandFab logo", lu, lv, 0, True)
    bd.place("LOGO2", "pechand:HandFab_Logo_Engrave", "HandFab logo, engraving", lu, lv, 0, True)
    for r in ("LOGO1", "LOGO2"):
        bd.fps[r].Reference().SetVisible(False)
        bd.fps[r].SetBoardOnly(True)
    tu = lu - 9.0
    text("PECHAND V${REVISION}", tu, lv + 1.0, 1.0)
    text("experimental prototype", tu, lv - 1.0, 0.8)


def rule_area(bd, name, pts, keepout=False):
    pc = bd.pc
    z = pc.ZONE(bd.b)
    z.SetIsRuleArea(True)
    z.SetZoneName(name)
    z.SetLayer(pc.F_Cu)
    z.SetDoNotAllowTracks(keepout)
    z.SetDoNotAllowVias(keepout)
    z.SetDoNotAllowPads(keepout)
    z.SetDoNotAllowZoneFills(keepout)
    z.SetDoNotAllowFootprints(False)
    ol = z.Outline()
    ol.NewOutline()
    for u, v in pts:
        x, y = kxy(u, v)
        ol.Append(bd.mm(x), bd.mm(y))
    bd.b.Add(z)


def build_board(ns, L):
    import pcbnew
    bd = Board()
    t = bd.b.GetTitleBlock()
    t.SetTitle("PEC HAND electronics board (servo drive)")
    t.SetRevision(VER)
    t.SetDate(DATE)
    t.SetCompany("PEC HAND")
    t.SetComment(0, "First version generated by tools/electronics/board.py; this file is now the source")
    t.SetComment(1, "Single-sided: F.Cu only (outer face of the board in the pod); milling and PCB-maker rule sets")
    bd.outline()
    rule_area(bd, "boost", L["boost_area"])
    # no copper of this board under the USB-C breakout (its underside is not insulated)
    bu, bv = L["usb_at"]
    bl, bw = BREAKOUT["board"]
    rule_area(bd, "under the USB-C breakout", [(bu - bl / 2, bv - bw / 2), (bu + bl / 2, bv - bw / 2),
                                               (bu + bl / 2, bv + bw / 2), (bu - bl / 2, bv + bw / 2)], keepout=True)
    info = {r: (val, fp) for r, lid, val, fp, _ in parts()}
    for r, (u, v, rot, back) in L["place"].items():
        val, fp = info[r]
        f = bd.place(r, fp, val, u, v, rot, back, sym=r)
        f.Reference().SetVisible(False)               # references on the fab layers only: no room on the silkscreen
    bd.assign(ns)
    for ref, fp in bd.fps.items():
        for p in fp.Pads():
            key = f"{ref}.{p.GetNumber()}"
            if not p.GetNetname() and key in UNCONNECTED:
                p.SetNet(bd.net(UNCONNECTED[key]))
    L["route"](bd)
    silk(bd, L)
    ds = bd.b.GetDesignSettings()
    ds.m_MinClearance = bd.mm(0.15)
    ds.m_TrackMinWidth = bd.mm(0.15)
    ds.m_CopperEdgeClearance = bd.mm(0.3)
    ds.m_MinThroughDrill = bd.mm(0.3)
    ds.m_HoleToHoleMin = bd.mm(0.5)
    x, y = X0, Y0 + BH                                    # origin of the fabrication files: lower left corner
    ds.SetAuxOrigin(bd.pc.VECTOR2I(bd.mm(x), bd.mm(y)))
    ds.SetGridOrigin(bd.pc.VECTOR2I(bd.mm(x), bd.mm(y)))
    pcbnew.SaveBoard(os.path.join(OUT, NAME + ".kicad_pcb"), bd.b)
    return bd


def main():
    global FP_HDR3, FP_HDR2, BL, BH
    if os.path.exists(os.path.join(OUT, NAME + ".kicad_pcb")) and "--force" not in sys.argv:
        sys.exit(f"{OUT} exists: the KiCad files are the source now. Use --force to overwrite them.")
    if HEADER == "harwin":
        FP_HDR3 = "Connector_Harwin:Harwin_M20-89003xx_1x03_P2.54mm_Horizontal"
        FP_HDR2 = "pechand:Harwin_M20-89002xx_1x02_P2.54mm_Horizontal"
    else:
        FP_HDR3 = "pechand:PinHeader_1x03_P2.54mm_Horizontal_SMD_Generic"
        FP_HDR2 = "pechand:PinHeader_1x02_P2.54mm_Horizontal_SMD_Generic"
    L = layout()
    BL, BH = L["size"]
    os.makedirs(OUT, exist_ok=True)
    CHARGER["drill"] = HOLE_DRILL
    write_footprints(2.0, {"TP4056_USB-C_Module_Leads": charger_fp(HOLE_PAD, L["leads"], L["chg_at"]),
                           "USB-C_Breakout_Leads": breakout_fp(L["lands"], L["usb_at"])})
    sch, ns = schematic()
    open(os.path.join(OUT, NAME + ".kicad_sch"), "w").write(sch)
    lib_tables()
    for kind in ("milling", "pcb-maker"):
        open(os.path.join(OUT, f"rules-{kind}.kicad_dru"), "w").write(rules_dru(kind))
    open(os.path.join(OUT, NAME + ".kicad_dru"), "w").write(rules_dru("milling"))
    pro = os.path.join(OUT, NAME + ".kicad_pro")
    json.dump({"meta": {"filename": NAME + ".kicad_pro", "version": 3}, "text_variables": {}}, open(pro, "w"), indent=2)
    build_board(ns, L)
    print(f"{NAME}: {len(parts())} parts, {len(ns)} nets, board {BL} x {BH} mm")


if __name__ == "__main__":
    main()
