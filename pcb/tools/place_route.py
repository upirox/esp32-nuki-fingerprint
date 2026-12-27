#!/usr/bin/env python3
"""
Placement, board outline, Freerouting and copper pours for the carrier board.

  python3 pcb/tools/place_route.py place    # placement + outline + HV routes, writes the DSN
  xvfb-run -a java -jar freerouting-1.9.0.jar -de pcb/kicad/nuki_carrier.dsn -do pcb/kicad/nuki_carrier.ses -mp 60
  (Freerouting 1.9.0: 2.x needs Java 25 or ignores -mp; headless it needs xvfb-run)
  python3 pcb/tools/place_route.py import   # SES -> tracks and vias, GND pours

Board coordinates in this file: mm, origin at the top-left corner of the board,
y down (KiCad convention); OX/OY move the board onto the page.
KiCad rotation: positive = counter-clockwise on screen;
a local point (x, y) of a footprint at (X, Y, r) lands at
(X + x cos r + y sin r, Y - x sin r + y cos r).
"""
import math, os, re, sys, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
KIC = os.path.normpath(os.path.join(HERE, "..", "kicad"))
PCB = os.path.join(KIC, "nuki_carrier.kicad_pcb")
SRC = os.path.join(HERE, "imported_footprints.kicad_pcb")   # the board as KiCad made it (F8), never edited
DSN = os.path.join(KIC, "nuki_carrier.dsn")
SES = os.path.join(KIC, "nuki_carrier.ses")
OX, OY = 50.0, 40.0
W, H = 122.0, 84.0
NS = uuid.UUID("0c7a2b1e-55aa-4d3e-8f00-1234abcd9876")
_n = [0]


def uid():
    _n[0] += 1
    return str(uuid.uuid5(NS, str(_n[0])))


# --------------------------------------------------------------------------
# Placement (board coordinates, rotation in degrees). See pcb/README.md.
# --------------------------------------------------------------------------
PB_X0, PB_Y0 = 84.0, 30.0          # PowerBoost corner (Adafruit's origin, USB end, header edge)
PLACE = {
    # 230 V zone, top-left
    "J1": (10.6, 12.0, 270),        # entry to the left edge
    "F1": (19.0, 6.0, 270),
    "F2": (30.0, 6.0, 270),
    "PS1": (40.0, 12.0, 0),         # AC pins on the left, DC pins on the right
    "RV1": (38.0, 31.0, 0),
    # PSU output, mains sense, power LED (just below the PowerBoost header edge)
    "C1": (76.0, 33.0, 0),
    "C2": (85.0, 33.0, 90),
    "R1": (89.0, 34.0, 90),
    "R2": (92.0, 34.0, 90),
    "C3": (95.0, 34.0, 90),
    "D2": (100.0, 34.0, 0),
    "R5": (105.0, 34.0, 90),
    # PowerBoost: female header under its pad row, M2.5 under its two holes
    "J8": (PB_X0 + 12.827, PB_Y0 - 1.27, 90),
    "H5": (PB_X0 + 2.54, PB_Y0 - 2.54, 0),
    "H6": (PB_X0 + 2.54, PB_Y0 - 20.32, 0),
    "R3": (100.0, 16.0, 90),        # battery divider, low parts under the PowerBoost
    "R4": (103.0, 16.0, 90),
    "C4": (106.0, 16.0, 90),
    "J2": (111.5, 42.0, 90),        # battery, entry to the right edge
    # ESP32 module, U.FL end to the right
    "U1": (60.0, 54.0, 270),
    "C10": (72.0, 46.0, 90),
    "C11": (75.0, 46.0, 90),
    "R15": (72.0, 51.0, 90),
    "C12": (75.0, 51.0, 90),
    "SW1": (78.0, 44.0, 0),
    "SW2": (78.0, 53.0, 0),
    "U3": (93.0, 47.0, 0),
    "C5": (90.0, 54.0, 0),
    "C6": (97.0, 54.0, 0),
    "J9": (118.0, 50.0, 0),
    "R16": (88.0, 66.0, 0),
    # USB-C on the left edge, CP2102N, auto-program
    "J3": (3.1, 55.0, 270),
    "D1": (12.0, 46.0, 0),
    "R6": (11.0, 50.0, 0),
    "U4": (14.0, 55.0, 180),        # D- pins up, D+ pins down, as the fan-out below
    "R7": (11.0, 60.0, 0),
    "U2": (27.0, 55.0, 0),
    "C7": (20.0, 48.0, 0),
    "C8": (26.0, 48.0, 0),
    "C9": (32.0, 48.0, 0),
    "R10": (24.0, 62.0, 0),
    "R8": (30.0, 62.0, 0),
    "R9": (34.8, 62.0, 0),
    "R11": (36.0, 52.0, 0),
    "R12": (36.0, 56.0, 0),
    "R13": (39.5, 46.0, 0),
    "Q1": (44.0, 46.0, 0),
    "R14": (39.5, 60.0, 0),
    "Q2": (44.0, 60.0, 0),
    # bottom edge: plate cables, strip, buzzer (entries outwards)
    "J4": (10.5, 75.5, 0),
    "J5": (50.5, 75.5, 0),
    "J6": (91.0, 80.0, 0),
    "J7": (103.0, 80.0, 0),
    # board mounting
    "H1": (3.5, 3.5, 0),
    "H2": (118.5, 3.5, 0),
    "H3": (3.5, 80.5, 0),
    "H4": (118.5, 80.5, 0),
}

# 230 V tracks drawn by hand (layer, width, net, points), 1 mm wide
HV_W = 1.0
HV_ROUTES = [
    ("F.Cu", "AC_L_IN", [(10.6, 12.0), (16.6, 6.0), (19.0, 6.0)]),
    ("B.Cu", "AC_N_IN", [(10.6, 17.08), (26.5, 17.08), (30.0, 13.58), (30.0, 6.0)]),
    ("B.Cu", "AC_L", [(19.0, 28.6), (19.0, 34.0), (36.5, 34.0), (38.0, 32.5), (38.0, 31.0)]),
    ("B.Cu", "AC_L", [(38.0, 31.0), (38.0, 24.75), (40.0, 22.75)]),
    ("F.Cu", "AC_N", [(30.0, 28.6), (33.0, 25.6), (33.0, 15.0), (36.0, 12.0), (40.0, 12.0)]),
    ("F.Cu", "AC_N", [(30.0, 28.6), (30.0, 31.0), (35.0, 36.0), (43.0, 36.0), (45.5, 33.5), (45.5, 31.0)]),
]
# Hand fan-out of the USB-C pads (A6/B6 = D+, A7/B7 = D- interleaved at 0.5 mm),
# VBUS, and the CP2102N exposed-pad vias. (layer, net, width, points)
PRE_ROUTES = [
    ("F.Cu", "USB_DP", 0.2, [(6.78, 54.75), (5.3, 54.75)]),
    ("F.Cu", "USB_DP", 0.2, [(6.78, 55.75), (5.3, 55.75)]),
    ("B.Cu", "USB_DP", 0.2, [(5.3, 54.75), (5.3, 55.75), (5.85, 56.3), (11.9, 56.3)]),
    ("F.Cu", "USB_DP", 0.2, [(11.9, 56.3), (12.86, 55.95)]),
    ("F.Cu", "USB_DN", 0.2, [(6.78, 54.25), (7.9, 54.25)]),
    ("F.Cu", "USB_DN", 0.2, [(6.78, 55.25), (7.9, 55.25)]),
    ("B.Cu", "USB_DN", 0.2, [(7.9, 55.25), (7.9, 54.25), (8.5, 53.65), (11.5, 53.65)]),
    ("F.Cu", "USB_DN", 0.2, [(11.5, 53.65), (12.86, 54.05)]),
    ("F.Cu", "VBUS", 0.5, [(6.78, 52.6), (9.0, 52.6), (9.0, 57.4), (6.78, 57.4)]),
    ("F.Cu", "VBUS", 0.5, [(9.0, 55.0), (12.86, 55.0)]),
    ("F.Cu", "GND", 0.25, [(24.55, 54.5), (25.6, 54.5)]),      # U2 pin 3 into the exposed pad
]
PRE_VIAS = [("USB_DP", 5.3, 54.75), ("USB_DP", 5.3, 55.75), ("USB_DP", 11.9, 56.3),
            ("USB_DN", 7.9, 54.25), ("USB_DN", 7.9, 55.25), ("USB_DN", 11.5, 53.65)] + \
           [("GND", 27.0 + dx, 55.0 + dy) for dx in (-0.8, 0.8) for dy in (-0.8, 0.8)]   # U2 exposed pad
HV_KEEPOUT = (0.0, 0.0, 52.0, 39.0)          # no autorouted copper in the 230 V zone
LV_POUR = [(54, 0), (W, 0), (W, H), (0, H), (0, 43), (54, 43)]   # GND pours, >= 6 mm from 230 V

POWER_NETS = {"GND", "+5V", "5V_PSU", "BAT", "+3V3", "VBUS"}
W_SIG, W_PWR, CLR = 0.2, 0.5, 0.15


# --------------------------------------------------------------------------
def sexp_block(s, i):
    d, k = 0, i
    while True:
        c = s[k]
        if c == '"':
            k += 1
            while s[k] != '"':
                k += 2 if s[k] == "\\" else 1
        elif c == "(":
            d += 1
        elif c == ")":
            d -= 1
            if d == 0:
                return s[i:k + 1]
        k += 1


def footprints(t):
    out, i = [], 0
    while True:
        i = t.find("\n\t(footprint ", i)
        if i < 0:
            return out
        b = sexp_block(t, i + 2)
        out.append((i + 2, b))
        i += 2 + len(b)


def ref_of(b):
    return re.search(r'\(property "Reference" "([^"]+)"', b).group(1)


def xform(X, Y, r, x, y):
    c, s = math.cos(math.radians(r)), math.sin(math.radians(r))
    return X + x * c + y * s, Y - x * s + y * c


def place_footprint(b, X, Y, r):
    """Move/rotate a footprint block. Pad and text angles in KiCad files are absolute."""
    b = re.sub(r'^(\(footprint "[^"]+"\s*\(layer "[^"]+"\)\s*\(uuid "[^"]+"\)\s*)\(at [^)]*\)',
               lambda m: m.group(1) + f"(at {X + OX:.4f} {Y + OY:.4f}{' ' + str(r) if r else ''})", b, count=1)

    def rot_at(m):
        x, y, a = m.group(2), m.group(3), float(m.group(4) or 0)
        a = (a + r) % 360
        return f"{m.group(1)}(at {x} {y}{' ' + format(a, 'g') if a else ''})"
    # pads, properties and fp_text carry absolute angles
    b = re.sub(r'(\((?:pad "[^"]*" \w+ \w+|property "[^"]+" "[^"]*"|fp_text \w+ "[^"]*")\s*)\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',
               rot_at, b)
    return b


PAD_RE = re.compile(r'\(pad "([^"]*)" (\w+) (\w+)\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)\s*\(size ([\d.]+) ([\d.]+)\)'
                    r'([\s\S]*?)\(uuid')


def pads_of(b, X, Y, r):
    """Absolute pads: number, kind, shape, x, y, w, h (axis aligned), layers, net, drill."""
    out = []
    for m in PAD_RE.finditer(b):
        num, kind, shape = m.group(1), m.group(2), m.group(3)
        px, py, pa = float(m.group(4)), float(m.group(5)), float(m.group(6) or 0)
        w, h = float(m.group(7)), float(m.group(8))
        rest = m.group(9)
        # pad angle in the file is absolute (already includes the footprint rotation)
        if round(pa) % 180 == 90:
            w, h = h, w
        ax, ay = xform(X, Y, r, px, py)
        layers = re.search(r'\(layers ([^)]*)\)', rest).group(1)
        net = re.search(r'\(net "([^"]*)"\)', rest)
        drill = re.search(r'\(drill (?:oval )?([\d.]+)', rest)
        out.append(dict(num=num, kind=kind, shape=shape, x=ax, y=ay, w=w, h=h, layers=layers,
                        net=net.group(1) if net else None, drill=float(drill.group(1)) if drill else 0))
    return out


def nname(n):
    return n[1:] if n and n.startswith("/") else n


# --------------------------------------------------------------------------
def cmd_place():
    t = open(SRC).read()
    fps = footprints(t)
    missing = set(PLACE) - {ref_of(b) for _, b in fps}
    if missing:
        raise SystemExit(f"not on the board: {missing}")
    new = t
    for _, b in fps:
        ref = ref_of(b)
        X, Y, r = PLACE[ref]
        new = new.replace(b, place_footprint(b, X, Y, r), 1)
    t = new
    # outline, rounded 1 mm corners would be nicer; plain rectangle for now
    items = [f'\t(gr_rect (start {OX} {OY}) (end {OX + W} {OY + H}) (stroke (width 0.1) (type default)) '
             f'(fill no) (layer "Edge.Cuts") (uuid "{uid()}"))']
    x1, y1, x2, y2 = HV_KEEPOUT
    items.append(f'\t(gr_rect (start {OX + x1} {OY + y1}) (end {OX + x2} {OY + y2}) (stroke (width 0.15) (type dash)) '
                 f'(fill no) (layer "Cmts.User") (uuid "{uid()}"))')
    items.append(f'\t(gr_text "230 V - DANGER" (at {OX + 26} {OY + 38.2} 0) (layer "F.SilkS") (uuid "{uid()}") '
                 f'(effects (font (size 1.5 1.5) (thickness 0.25) bold)))')
    items.append(f'\t(gr_text "230 V - DANGER" (at {OX + 26} {OY + 38.2} 0) (layer "B.SilkS") (uuid "{uid()}") '
                 f'(effects (font (size 1.5 1.5) (thickness 0.25) bold) (justify mirror)))')
    t = t.rstrip()
    assert t.endswith(")")
    t = t[:-1].rstrip() + "\n" + "\n".join(items) + "\n)\n"
    open(PCB, "w").write(t)
    write_dsn(t)
    print("placed", len(fps), "footprints; DSN written")


def write_dsn(t):
    U = 1000.0     # mm -> um

    def P(x, y):                          # board mm -> DSN um (y up)
        return f"{x * U:.1f} {-y * U:.1f}"
    stacks, images, places, nets = {}, [], [], {}
    for _, b in footprints(t):
        ref = ref_of(b)
        X, Y, r = PLACE[ref]
        pins, keep, seen = [], [], {}
        for p in pads_of(b, X, Y, r):
            if p["kind"] == "np_thru_hole" or (p["kind"] == "thru_hole" and not p["net"] and "Cu" not in p["layers"]):
                keep.append(f'(keepout "" (circle signal {max(p["w"], p["drill"]) * U + 400:.0f} {P(p["x"] - X, p["y"] - Y)}))')
                continue
            if "Cu" not in p["layers"]:
                continue                  # paste-only apertures
            both = p["kind"] == "thru_hole" or '*.Cu' in p["layers"]
            lays = ["F.Cu", "B.Cu"] if both else (["B.Cu"] if '"B.Cu"' in p["layers"] else ["F.Cu"])
            w, h = p["w"] * U, p["h"] * U
            if p["shape"] == "circle":
                name = f'Round[{"A" if both else "T"}]Pad_{w:.0f}_um'
                shp = " ".join(f"(shape (circle {L} {w:.0f}))" for L in lays)
            elif p["shape"] == "oval":
                name = f'Oval[{"A" if both else "T"}]Pad_{w:.0f}x{h:.0f}_um'
                if w >= h:
                    shp = " ".join(f"(shape (path {L} {h:.0f} {-(w - h) / 2:.0f} 0 {(w - h) / 2:.0f} 0))" for L in lays)
                else:
                    shp = " ".join(f"(shape (path {L} {w:.0f} 0 {-(h - w) / 2:.0f} 0 {(h - w) / 2:.0f}))" for L in lays)
            else:
                name = f'Rect[{"A" if both else "T"}]Pad_{w:.0f}x{h:.0f}_um'
                shp = " ".join(f"(shape (rect {L} {-w / 2:.0f} {-h / 2:.0f} {w / 2:.0f} {h / 2:.0f}))" for L in lays)
            stacks[name] = f'(padstack "{name}" {shp} (attach off))'
            num = p["num"] or "x"
            k = seen.get(num, 0)
            seen[num] = k + 1
            pid = num if k == 0 else f"{num}@{k}"
            pins.append(f'(pin "{name}" "{pid}" {P(p["x"] - X, p["y"] - Y)})')
            if p["net"]:
                nets.setdefault(nname(p["net"]), []).append(f'"{ref}"-"{pid}"')
        img = f"IMG_{ref}"
        images.append(f'(image "{img}" ' + " ".join(pins + keep) + ")")
        places.append(f'(component "{img}" (place "{ref}" {P(X, Y)} front 0))')
    via = "Via[0-1]_600:300_um"
    stacks[via] = f'(padstack "{via}" (shape (circle F.Cu 600)) (shape (circle B.Cu 600)) (attach off))'
    x1, y1, x2, y2 = HV_KEEPOUT
    bnd = " ".join(P(x, y) for x, y in [(0, 0), (W, 0), (W, H), (0, H), (0, 0)])
    hv_nets = {n for _, n, _ in HV_ROUTES}
    netlines = [f'(net "{n}" (pins {" ".join(v)}))' for n, v in sorted(nets.items())]
    sig = [n for n in nets if n not in POWER_NETS and n not in hv_nets]
    pwr = [n for n in nets if n in POWER_NETS]
    classes = (f'(class "kicad_default" {" ".join(chr(34) + n + chr(34) for n in sig)} '
               f'(circuit (use_via "{via}")) (rule (width {W_SIG * U:.0f}) (clearance {CLR * U:.0f}))) '
               f'(class "POWER" {" ".join(chr(34) + n + chr(34) for n in pwr)} '
               f'(circuit (use_via "{via}")) (rule (width {W_PWR * U:.0f}) (clearance {CLR * U:.0f})))')
    wiring = []
    for layer, net, pts in HV_ROUTES:
        wiring.append(f'(wire (path {layer} {HV_W * U:.0f} ' + " ".join(P(x, y) for x, y in pts) +
                      f') (net "{net}") (type protect))')
    for layer, net, w, pts in PRE_ROUTES:
        wiring.append(f'(wire (path {layer} {w * U:.0f} ' + " ".join(P(x, y) for x, y in pts) +
                      f') (net "{net}") (type protect))')
    for net, x, y in PRE_VIAS:
        wiring.append(f'(via "{via}" {P(x, y)} (net "{net}") (type protect))')
    dsn = (f'(pcb "nuki_carrier.dsn" (parser (string_quote ") (space_in_quoted_tokens on) '
           f'(host_cad "KiCad\'s Pcbnew") (host_version "10.0")) (resolution um 10) (unit um) '
           f'(structure (layer F.Cu (type signal) (property (index 0))) (layer B.Cu (type signal) (property (index 1))) '
           f'(boundary (path pcb 0 {bnd})) '
           f'(keepout "" (rect signal {P(x1, y2)} {P(x2, y1)})) '
           f'(via "{via}") (rule (width {W_SIG * U:.0f}) (clearance {CLR * U:.0f}) '
           f'(clearance {CLR * U:.0f} (type default_smd)) (clearance 100 (type smd_smd)))) '
           f'(placement {" ".join(places)}) '
           f'(library {" ".join(images)} {" ".join(stacks.values())}) '
           f'(network {" ".join(netlines)} {classes}) '
           f'(wiring {" ".join(wiring)}))')
    open(DSN, "w").write(dsn)


# --------------------------------------------------------------------------
def tokens(s):
    return re.findall(r'"[^"]*"|\(|\)|[^\s()]+', s)


def parse(tok, i=0):
    out = []
    while i < len(tok):
        x = tok[i]
        if x == "(":
            sub, i = parse(tok, i + 1)
            out.append(sub)
        elif x == ")":
            return out, i + 1
        else:
            out.append(x.strip('"'))
            i += 1
    return out, i


def cmd_import():
    ses, _ = parse(tokens(open(SES).read()))
    ses = ses[0]

    def find(node, key):
        return [n for n in node if isinstance(n, list) and n and n[0] == key]
    routes = find(ses, "routes")[0]
    res = find(routes, "resolution")[0]
    scale = {"um": 1000.0, "mm": 1.0, "mil": 39.37}[res[1]] * float(res[2])
    t = open(PCB).read()
    keep = []
    for line in t.split("\n"):        # drop a previous import (single-line items written by this script)
        if line.startswith(("\t(via ", "\t(zone ", "\t(segment ")):
            continue
        keep.append(line)
    t = "\n".join(keep)
    items = []
    for net in find(find(routes, "network_out")[0], "net"):
        name = net[1]
        kn = f"/{name}"
        for w in find(net, "wire"):
            path = find(w, "path")[0]
            layer, width = path[1], float(path[2]) / scale
            c = [float(v) / scale for v in path[3:]]
            pts = [(c[k] - 0 + OX, -c[k + 1] + OY) for k in range(0, len(c), 2)]
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                items.append(f'\t(segment (start {ax:.4f} {ay:.4f}) (end {bx:.4f} {by:.4f}) (width {width:.3f}) '
                             f'(layer "{layer}") (net "{kn}") (uuid "{uid()}"))')
        for v in find(net, "via"):
            x, y = float(v[2]) / scale + OX, -float(v[3]) / scale + OY
            items.append(f'\t(via (at {x:.4f} {y:.4f}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") '
                         f'(net "{kn}") (uuid "{uid()}"))')
    for layer in ("F.Cu", "B.Cu"):
        pts = " ".join(f"(xy {OX + x} {OY + y})" for x, y in LV_POUR)
        items.append(f'\t(zone (net "/GND") (layer "{layer}") (uuid "{uid()}") (name "GND {layer}") '
                     f'(hatch edge 0.5) (connect_pads (clearance 0.3)) (min_thickness 0.25) '
                     f'(fill (thermal_gap 0.5) (thermal_bridge_width 0.5) (island_removal_mode 1) (island_area_min 10)) '
                     f'(polygon (pts {pts})))')
    t = t.rstrip()
    t = t[:-1].rstrip() + "\n" + "\n".join(items) + "\n)\n"
    open(PCB, "w").write(t)
    print(len(items), "items imported")


if __name__ == "__main__":
    {"place": cmd_place, "import": cmd_import}[sys.argv[1]]()
