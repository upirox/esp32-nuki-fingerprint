#!/usr/bin/env python3
"""
Generate the KiCad schematic of the custom carrier board (pcb/kicad/).

Single A2 sheet. Every connected pin gets a short wire stub and a net label,
so the connectivity is defined only by the net names in PARTS below (the
netlist is the source of truth; positions only make it readable).
Unused pins get a no-connect flag, so ERC is meaningful.

Symbols:
  - KiCad standard symbols (Device:R, Device:C, USB-C, USBLC6, AMS1117...)
    are embedded from a copy in pcb/tools/std_symbols.kicad_sym;
  - ESP32-WROOM-32UE comes from Espressif's KiCad library (CC-BY-SA 4.0 with
    the design exception), file pcb/tools/Espressif.kicad_sym;
  - the rest (CP2102N, IRM-10-5, fuse, varistor, NPN, mounting hole,
    connectors) is generated here and also written to the project library
    nuki_carrier.kicad_sym.

Run:  python3 pcb/tools/gen_schematic.py
"""
import os, re, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "kicad"))
PROJ = "nuki_carrier"
NS = uuid.UUID("5d1c1a6e-0b55-4f1e-9a3c-6e1f1a2b3c4d")   # stable UUIDs between runs
_uid_n = [0]


def uid(tag=""):
    _uid_n[0] += 1
    return str(uuid.uuid5(NS, f"{tag}#{_uid_n[0]}"))


def fixed_uid(*parts):
    return str(uuid.uuid5(NS, "/".join(parts)))


# --------------------------------------------------------------------------
# S-expression helpers
# --------------------------------------------------------------------------
def sexp_block(s, i):
    """Text of the balanced (...) starting at s[i] == '('."""
    d, k, n = 0, i, len(s)
    while k < n:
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
    raise ValueError("unbalanced")


def find_symbol(text, name):
    i = text.find(f'(symbol "{name}"')
    if i < 0:
        raise KeyError(name)
    return sexp_block(text, i)


PIN_RE = re.compile(
    r'\(pin (\w+) \w+\s*\(at ([-\d.]+) ([-\d.]+) (\d+)\)\s*\(length ([-\d.]+)\)'
    r'(?:\s*\(hide yes\))?\s*\(name "([^"]*)"[\s\S]*?\(number "([^"]*)"')


def symbol_pins(sym):
    pins = []
    for m in PIN_RE.finditer(sym):
        t, x, y, a, l, name, num = m.groups()
        pins.append(dict(type=t, x=float(x), y=float(y), a=int(a), name=name, num=num))
    return pins


def body_box(sym):
    """Approximate graphic extent (rectangles, polylines, circles), symbol coords."""
    xs, ys = [], []
    for m in re.finditer(r'\((?:start|end|xy|center) ([-\d.]+) ([-\d.]+)\)', sym):
        xs.append(float(m.group(1))); ys.append(float(m.group(2)))
    if not xs:
        return (-1.27, -1.27, 1.27, 1.27)
    return (min(xs), min(ys), max(xs), max(ys))


# --------------------------------------------------------------------------
# Generated symbols (project library)
# --------------------------------------------------------------------------
def fnt(size=1.27):
    return f"(effects (font (size {size} {size})))"


def gen_symbol(name, ref, footprint, pins, box, description="", graphics="",
               in_bom=True, pin_names_hidden=False, pin_numbers_hidden=False):
    """pins: list of (type, x, y, angle, length, name, number[, hidden])."""
    x1, y1, x2, y2 = box
    out = [f'(symbol "{name}"']
    if pin_numbers_hidden:
        out.append("(pin_numbers (hide yes))")
    out.append("(pin_names (offset 1.016)" + (" (hide yes)" if pin_names_hidden else "") + ")")
    out.append(f'(exclude_from_sim no) (in_bom {"yes" if in_bom else "no"}) (on_board yes)')
    out.append(f'(property "Reference" "{ref}" (at {x1} {y2 + 1.27} 0) (effects (font (size 1.27 1.27)) (justify left)))')
    out.append(f'(property "Value" "{name}" (at {x1} {y1 - 1.27} 0) (effects (font (size 1.27 1.27)) (justify left)))')
    out.append(f'(property "Footprint" "{footprint}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    out.append(f'(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    out.append(f'(property "Description" "{description}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    g = graphics or (f"(rectangle (start {x1} {y1}) (end {x2} {y2}) "
                     f"(stroke (width 0.254) (type default)) (fill (type background)))")
    out.append(f'(symbol "{name}_0_1" {g})')
    ps = []
    for p in pins:
        t, x, y, a, l, pn, num = p[:7]
        hide = " (hide yes)" if len(p) > 7 and p[7] else ""
        ps.append(f'(pin {t} line (at {x} {y} {a}) (length {l}){hide} '
                  f'(name "{pn}" {fnt()}) (number "{num}" {fnt()}))')
    out.append(f'(symbol "{name}_1_1" ' + " ".join(ps) + ")")
    out.append("(embedded_fonts no))")
    return " ".join(out)


def ic_symbol(name, ref, footprint, left, right, top=(), bottom=(), width=20.32, description=""):
    """left/right: lists of (type, name, number) from top to bottom (None = gap)."""
    rows = max(len(left), len(right))
    h = (rows + 1) * 2.54
    hw = width / 2
    y0 = round(h / 2 / 2.54) * 2.54
    pins = []
    for i, p in enumerate(left):
        if p: pins.append((p[0], -hw - 2.54, y0 - 2.54 * (i + 1), 0, 2.54, p[1], p[2]))
    for i, p in enumerate(right):
        if p: pins.append((p[0], hw + 2.54, y0 - 2.54 * (i + 1), 180, 2.54, p[1], p[2]))
    ybot = y0 - 2.54 * (rows + 1)
    for i, p in enumerate(top):
        if p: pins.append((p[0], -hw + 2.54 * (i + 1), y0 + 2.54, 270, 2.54, p[1], p[2]))
    for i, p in enumerate(bottom):
        if p: pins.append((p[0], -hw + 2.54 * (i + 1), ybot - 2.54, 90, 2.54, p[1], p[2]))
    return gen_symbol(name, ref, footprint, pins, (-hw, ybot, hw, y0), description)


def two_pin(name, ref, footprint, graphic, description=""):
    pins = [("passive", 0, 3.81, 270, 1.27, "~", "1"), ("passive", 0, -3.81, 90, 1.27, "~", "2")]
    return gen_symbol(name, ref, footprint, pins, (-1.016, -2.54, 1.016, 2.54), description,
                      graphics=graphic, pin_names_hidden=True)


def conn_symbol(n):
    """Generic 1×n connector, pins on the left, like Connector_Generic:Conn_01xNN."""
    pins = []
    y0 = round((n - 1) / 2) * 2.54
    for i in range(n):
        pins.append(("passive", -5.08, y0 - 2.54 * i, 0, 3.81, f"Pin_{i + 1}", str(i + 1)))
    ybot = y0 - 2.54 * (n - 1) - 1.27
    g = (f"(rectangle (start -1.27 {y0 + 1.27}) (end 1.27 {ybot}) "
         f"(stroke (width 0.254) (type default)) (fill (type background)))")
    return gen_symbol(f"Conn_01x{n:02d}", "J", "", pins, (-1.27, ybot, 1.27, y0 + 1.27),
                      f"Generic connector, single row, 01x{n:02d}", graphics=g, pin_names_hidden=True)


def project_symbols():
    syms = {}
    syms["CP2102N-A02-GQFN28"] = ic_symbol(
        "CP2102N-A02-GQFN28", "U", "Package_DFN_QFN:QFN-28-1EP_5x5mm_P0.5mm_EP3.35x3.35mm",
        left=[("power_in", "VDD", "6"), ("power_in", "VREGIN", "7"), ("input", "VBUS", "8"),
              ("input", "~{RSTb}", "9"), None, ("bidirectional", "D+", "4"), ("bidirectional", "D-", "5"),
              None, ("input", "CHREN", "13"), ("output", "CHR0", "15"), ("output", "CHR1", "14"),
              ("output", "SUSPEND", "12"), ("output", "~{SUSPEND}", "11"), ("no_connect", "NC", "10")],
        right=[("output", "TXD", "26"), ("input", "RXD", "25"), ("output", "~{RTS}", "24"),
               ("input", "~{CTS}", "23"), ("output", "~{DTR}", "28"), ("input", "~{DSR}", "27"),
               ("input", "~{DCD}", "1"), ("input", "~{RI}/CLK", "2"), None,
               ("bidirectional", "GPIO.0/TXT", "19"), ("bidirectional", "GPIO.1/RXT", "18"),
               ("bidirectional", "GPIO.2/RS485", "17"), ("bidirectional", "GPIO.3/WAKEUP", "16"),
               ("bidirectional", "GPIO.4", "22"), ("bidirectional", "GPIO.5", "21"),
               ("bidirectional", "GPIO.6", "20")],
        bottom=[("power_in", "GND", "3"), ("passive", "EP", "29")],
        width=25.4, description="USB to UART bridge, as on the ESP32-DevKitC V4")
    syms["IRM-10-5"] = ic_symbol(
        "IRM-10-5", "PS", "nuki_carrier:MeanWell_IRM-10",
        left=[("passive", "AC/L", "2"), None, ("passive", "AC/N", "1")],
        right=[("power_out", "+Vo", "4"), None, ("passive", "-Vo", "3")],
        width=15.24, description="Mean Well IRM-10-5, 230 VAC -> 5 V 2 A")
    syms["Fuse"] = two_pin(
        "Fuse", "F", "Fuse:Fuseholder_TR5_Littelfuse_No560_No460",
        "(rectangle (start -0.762 -2.54) (end 0.762 2.54) (stroke (width 0.254) (type default)) (fill (type none))) "
        "(polyline (pts (xy 0 2.54) (xy 0 -2.54)) (stroke (width 0) (type default)) (fill (type none)))",
        "Fuse T1A TR5 in a socket")
    syms["Varistor"] = two_pin(
        "Varistor", "RV", "nuki_carrier:Varistor_Disc_P7.5",
        "(rectangle (start -1.016 -2.54) (end 1.016 2.54) (stroke (width 0.254) (type default)) (fill (type none))) "
        "(polyline (pts (xy -1.905 -1.905) (xy -1.905 -1.27) (xy 1.905 1.905)) (stroke (width 0) (type default)) (fill (type none)))",
        "Varistor 10D471K")
    syms["Q_NPN_BEC"] = gen_symbol(
        "Q_NPN_BEC", "Q", "Package_TO_SOT_SMD:SOT-23",
        [("input", -5.08, 0, 0, 3.81, "B", "1"), ("passive", 2.54, -5.08, 90, 2.54, "E", "2"),
         ("passive", 2.54, 5.08, 270, 2.54, "C", "3")],
        (-1.27, -2.54, 2.54, 2.54), "NPN transistor, SOT-23 B-E-C (SS8050 / MMBT8050)",
        graphics=("(polyline (pts (xy -1.27 0) (xy 0.635 0)) (stroke (width 0) (type default)) (fill (type none))) "
                  "(polyline (pts (xy 0.635 1.905) (xy 0.635 -1.905)) (stroke (width 0.508) (type default)) (fill (type none))) "
                  "(polyline (pts (xy 0.635 0.635) (xy 2.54 2.54)) (stroke (width 0) (type default)) (fill (type none))) "
                  "(polyline (pts (xy 0.635 -0.635) (xy 2.54 -2.54)) (stroke (width 0) (type default)) (fill (type none))) "
                  "(circle (center 1.27 0) (radius 2.8194) (stroke (width 0.254) (type default)) (fill (type none)))"),
        pin_names_hidden=True)
    syms["MountingHole"] = gen_symbol(
        "MountingHole", "H", "MountingHole:MountingHole_3.2mm_M3", [], (-1.27, -1.27, 1.27, 1.27),
        "Mounting hole, no connection", in_bom=False,
        graphics="(circle (center 0 0) (radius 1.27) (stroke (width 1.27) (type default)) (fill (type none)))")
    for n in (2, 3, 7, 8):
        syms[f"Conn_01x{n:02d}"] = conn_symbol(n)
    return syms


# --------------------------------------------------------------------------
# Library symbols in use
# --------------------------------------------------------------------------
STD = open(os.path.join(HERE, "std_symbols.kicad_sym")).read()
ESP = open(os.path.join(HERE, "Espressif.kicad_sym")).read()
PROJ_SYMS = project_symbols()


def lib_symbol(lib_id):
    lib, name = lib_id.split(":")
    if lib == PROJ:
        if name == "ESP32-WROOM-32UE":
            s = find_symbol(ESP, "ESP32-WROOM-E")
            s = s.replace('"ESP32-WROOM-E', '"ESP32-WROOM-32UE')
            s = s.replace('"PCM_Espressif:ESP32-WROOM-32E"', '"nuki_carrier:ESP32-WROOM-32UE"')
        else:
            s = PROJ_SYMS[name]
        return s, s.replace(f'(symbol "{name}"', f'(symbol "{lib_id}"', 1)
    s = find_symbol(STD, lib_id)
    return s, s


# --------------------------------------------------------------------------
# The board: parts, values, footprints and nets
#   conns: {pin number: net}; net None = no-connect flag
# --------------------------------------------------------------------------
R1206 = "Resistor_SMD:R_1206_3216Metric"
C1206 = "Capacitor_SMD:C_1206_3216Metric"
P = PROJ

PARTS = []


def part(ref, lib_id, value, fp, at, conns, mpn="", dnp=False, note=""):
    PARTS.append(dict(ref=ref, lib_id=lib_id, value=value, fp=fp, at=at, conns=conns,
                      mpn=mpn, dnp=dnp, note=note))


def R(ref, value, at, a, b, mpn=""):
    part(ref, "Device:R", value, R1206, at, {"1": a, "2": b}, mpn)


def C(ref, value, at, a, b, mpn=""):
    part(ref, "Device:C", value, C1206, at, {"1": a, "2": b}, mpn)


# ---- block 1: 230 V input and PSU (as the current PSU PCB, + fuse on N) ----
X, Y = 30, 50
part("J1", f"{P}:Conn_01x02", "230V L N", "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
     (X, Y), {"1": "AC_L_IN", "2": "AC_N_IN"}, "Phoenix MKDS 1,5/2-5,08 type, 5.08 mm screw terminal (from stock, as J1 of esp32-carrier-lab: not to order)")
part("F1", f"{P}:Fuse", "T1A", "Fuse:Fuseholder_TR5_Littelfuse_No560_No460", (X + 30, Y), {"1": "AC_L_IN", "2": "AC_L"},
     "Littelfuse 37211000411 (TR5 T1A) + socket 56000001009 (spares of esp32-carrier-lab)")
part("F2", f"{P}:Fuse", "T1A", "Fuse:Fuseholder_TR5_Littelfuse_No560_No460", (X + 50, Y), {"1": "AC_N_IN", "2": "AC_N"},
     "Littelfuse 37211000411 (TR5 T1A) + socket 56000001009 (spares of esp32-carrier-lab)")
part("RV1", f"{P}:Varistor", "10D471K", "nuki_carrier:Varistor_Disc_P7.5", (X + 70, Y), {"1": "AC_L", "2": "AC_N"})
part("PS1", f"{P}:IRM-10-5", "IRM-10-5", "nuki_carrier:MeanWell_IRM-10", (X + 105, Y),
     {"2": "AC_L", "1": "AC_N", "4": "5V_PSU", "3": "GND"}, "Mean Well IRM-10-5")
part("C1", "Device:C_Polarized", "470u 10V", "Capacitor_THT:CP_Radial_D8.0mm_P3.50mm", (X + 140, Y),
     {"1": "5V_PSU", "2": "GND"}, "Panasonic EEU-FR1A471 (spares of esp32-carrier-lab)")
C("C2", "100n", (X + 155, Y), "5V_PSU", "GND")
R("R1", "12k", (X + 175, Y), "5V_PSU", "MAINS_SENSE")
R("R2", "20k", (X + 190, Y), "MAINS_SENSE", "GND")
C("C3", "100n", (X + 205, Y), "MAINS_SENSE", "GND")

# ---- block 2: battery, PowerBoost header, battery divider ----
X, Y = 30, 115
part("J2", f"{P}:Conn_01x02", "BAT 18650x3", "Connector_JST:JST_VH_S2P-VH_1x02_P3.96mm_Horizontal",
     (X, Y), {"1": "BAT", "2": "GND"}, "JST S2P-VH + housing VHR-2N + 2 x SVH-21T-P1.1")
part("J8", f"{P}:Conn_01x08", "PowerBoost 1000C", "Connector_PinSocket_2.54mm:PinSocket_1x08_P2.54mm_Vertical",
     (X + 45, Y), {"1": "5V_PSU", "2": "BAT", "3": None, "4": None, "5": "GND", "6": "LBO", "7": "GND", "8": "+5V"},
     "female header 1x08, 8.5 mm (pads: USB Bat Vs EN GND LBO GND 5V)")
R("R3", "100k", (X + 80, Y), "BAT", "VBAT_SENSE")
R("R4", "100k", (X + 95, Y), "VBAT_SENSE", "GND")
C("C4", "100n", (X + 110, Y), "VBAT_SENSE", "GND")
# power flags (nets driven only by connectors)
for i, net in enumerate(["GND", "+5V", "BAT", "VBUS", "AC_L", "AC_N"]):
    part(f"#FLG{i + 1:02d}", "power:PWR_FLAG", "PWR_FLAG", "", (X + 12.7 * i, Y + 30), {"1": net})

# ---- block 3: 3.3 V regulator and power LED (DevKitC: AMS1117 + 22 uF in/out) ----
X, Y = 30, 180
part("U3", "Regulator_Linear:AMS1117-3.3", "AMS1117-3.3", "Package_TO_SOT_SMD:SOT-223-3_TabPin2", (X + 20, Y),
     {"3": "+5V", "2": "+3V3", "1": "GND"}, "AMS1117-3.3 (or Diodes AZ1117CH-3.3)")
C("C5", "22u", (X, Y), "+5V", "GND", "Samsung CL31B226KPHNNNE")
C("C6", "22u", (X + 45, Y), "+3V3", "GND", "Samsung CL31B226KPHNNNE")
R("R5", "1k", (X + 70, Y), "+3V3", "LED_PWR")
part("D2", "Device:LED", "green", "LED_SMD:LED_PLCC_2835_Handsoldering", (X + 85, Y + 12.7),
     {"2": "LED_PWR", "1": "GND"}, "Kingbright KA-3528CGCKT")

# ---- block 4: USB-C, ESD, USB diode, CP2102N, auto-program (DevKitC V4) ----
X, Y = 30, 260
part("J3", "Connector:USB_C_Receptacle_USB2.0_16P", "USB-C", "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal",
     (X, Y), {"A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS", "A5": "CC1", "B5": "CC2",
              "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DN", "B7": "USB_DN", "A8": None, "B8": None,
              "A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "SH": "GND"}, "GCT USB4105-GF-A")
R("R6", "5k1", (X + 35, Y + 20), "CC1", "GND")
R("R7", "5k1", (X + 45, Y + 20), "CC2", "GND")
part("U4", "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6", (X + 60, Y - 10),
     {"1": "USB_DP", "6": "USB_DP", "3": "USB_DN", "4": "USB_DN", "5": "VBUS", "2": "GND"}, "ST USBLC6-2SC6")
part("D1", "Device:D_Schottky", "BAT760", "Diode_SMD:D_SOD-123", (X + 60, Y - 35), {"2": "VBUS", "1": "+5V"},
     "Diodes 1N5819HW (DevKitC: BAT760)")
part("U2", f"{P}:CP2102N-A02-GQFN28", "CP2102N-A02-GQFN28", "Package_DFN_QFN:QFN-28-1EP_5x5mm_P0.5mm_EP3.35x3.35mm",
     (X + 120, Y + 5),
     {"6": "+3V3", "7": "+3V3", "8": "CP_VBUS", "9": "CP_RST", "4": "USB_DP", "5": "USB_DN",
      "13": None, "15": None, "14": None, "12": None, "11": None, "10": None,
      "26": "CP_TXD", "25": "CP_RXD", "24": "RTS", "23": None, "28": "DTR", "27": None, "1": None, "2": None,
      "19": None, "18": None, "17": None, "16": None, "22": None, "21": None, "20": None,
      "3": "GND", "29": "GND"}, "Silicon Labs CP2102N-A02-GQFN28R")
R("R8", "22k1", (X + 85, Y + 30), "VBUS", "CP_VBUS")
R("R9", "47k5", (X + 95, Y + 30), "CP_VBUS", "GND")
R("R10", "1k", (X + 85, Y - 30), "+3V3", "CP_RST")
C("C7", "10u", (X + 95, Y - 30), "+3V3", "GND", "Murata GRM31CR71E106KA12L")
C("C8", "100n", (X + 105, Y - 30), "+3V3", "GND")
C("C9", "100n", (X + 115, Y - 30), "+3V3", "GND")
R("R11", "0", (X + 160, Y - 30), "CP_TXD", "U0RXD")
R("R12", "0", (X + 170, Y - 30), "CP_RXD", "U0TXD")
# auto-program: DTR/RTS -> EN/IO0 (DevKitC V4: 2 x SS8050, 10k bases)
R("R13", "10k", (X + 165, Y + 25), "DTR", "Q1_B")
part("Q1", f"{P}:Q_NPN_BEC", "SS8050", "Package_TO_SOT_SMD:SOT-23", (X + 185, Y + 30),
     {"1": "Q1_B", "2": "RTS", "3": "EN"}, "SS8050 / MMBT8050 SOT-23")
R("R14", "10k", (X + 165, Y + 55), "RTS", "Q2_B")
part("Q2", f"{P}:Q_NPN_BEC", "SS8050", "Package_TO_SOT_SMD:SOT-23", (X + 185, Y + 60),
     {"1": "Q2_B", "2": "DTR", "3": "IO0"}, "SS8050 / MMBT8050 SOT-23")

# ---- block 5: ESP32 module, EN / BOOT, decoupling ----
X, Y = 300, 120
part("U1", f"{P}:ESP32-WROOM-32UE", "ESP32-WROOM-32UE-N8", "nuki_carrier:ESP32-WROOM-32UE", (X, Y),
     {"1": "GND", "15": "GND", "38": "GND", "39": "GND", "2": "+3V3", "3": "EN",
      "4": "MAINS_SENSE", "5": "VBAT_SENSE", "6": "PIR", "7": "IO35", "8": "RING_LED", "9": "BUTTON",
      "10": "BUZZ_OUT", "11": "OLED_RES", "12": "OLED_DC", "13": "IO14", "14": None, "16": "STRIP_IO13",
      "23": None, "24": "IO2", "25": "IO0", "26": "FP_WAKE", "27": "FP_TX", "28": "FP_RX", "29": "OLED_CS",
      "30": "OLED_SCK", "31": "TAMPER", "33": "BUZZ_IN", "34": "U0RXD", "35": "U0TXD", "36": "IO22",
      "37": "OLED_MOSI"}, "Espressif ESP32-WROOM-32UE-N8")
C("C10", "10u", (X - 60, Y - 40), "+3V3", "GND", "Murata GRM31CR71E106KA12L")
C("C11", "100n", (X - 50, Y - 40), "+3V3", "GND")
R("R15", "10k", (X - 75, Y - 5), "+3V3", "EN")
C("C12", "1u", (X - 75, Y + 25), "EN", "GND", "Samsung CL31B105KAHNNNE")
part("SW1", "Switch:SW_Push", "EN", "Button_Switch_THT:SW_PUSH_6mm", (X - 60, Y + 55), {"1": "EN", "2": "GND"})
part("SW2", "Switch:SW_Push", "BOOT", "Button_Switch_THT:SW_PUSH_6mm", (X - 30, Y + 55), {"1": "IO0", "2": "GND"})

# ---- block 6: outside world ----
X, Y = 470, 50
XH7 = "Connector_JST:JST_XH_S7B-XH-A_1x07_P2.50mm_Horizontal"
VH2 = "Connector_JST:JST_VH_S2P-VH_1x02_P3.96mm_Horizontal"
# plate cable 1: the 0.50 mm2 pair (3V3, GND) on a VH, the six 0.22 mm2 wires and the shield on an XH
part("J10", f"{P}:Conn_01x02", "P1 power", VH2, (X, Y - 15), {"1": "+3V3", "2": "GND"},
     "JST S2P-VH + housing VHR-2N + 2 x SVH-21T-P1.1 (0.50 mm2 pair of cable 1)")
part("J4", f"{P}:Conn_01x07", "P1 plate cable 1", XH7,
     (X, Y + 5), {"1": "OLED_SCK", "2": "OLED_MOSI", "3": "OLED_CS", "4": "OLED_DC", "5": "OLED_RES",
                  "6": "BUZZ_OUT", "7": "GND"},
     "JST S7B-XH-A + housing XHP-7 + 7 x SXH-001T-P0.6 (7 = shield)")
# plate cable 2: the 0.50 mm2 pair (GND, ring LED) on a VH
part("J11", f"{P}:Conn_01x02", "P2 power", VH2, (X, Y + 30), {"1": "GND", "2": "RING_LED"},
     "JST S2P-VH + housing VHR-2N + 2 x SVH-21T-P1.1 (0.50 mm2 pair of cable 2)")
part("J5", f"{P}:Conn_01x07", "P2 plate cable 2", XH7,
     (X, Y + 50), {"1": "FP_TX", "2": "FP_RX", "3": "FP_WAKE", "4": "BUTTON", "5": "PIR", "6": "TAMPER",
                   "7": "GND"},
     "JST S7B-XH-A + housing XHP-7 + 7 x SXH-001T-P0.6 (7 = shield)")
R("R16", "330", (X - 25, Y + 95), "STRIP_IO13", "STRIP_DIN")
part("J6", f"{P}:Conn_01x03", "LED strip", "Connector_JST:JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical",
     (X, Y + 95), {"1": "+5V", "2": "STRIP_DIN", "3": "GND"}, "JST B3B-XH-A")
part("J7", f"{P}:Conn_01x03", "indoor buzzer", "Connector_JST:JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical",
     (X, Y + 115), {"1": "+3V3", "2": "GND", "3": "BUZZ_IN"}, "JST B3B-XH-A")
part("J9", f"{P}:Conn_01x08", "spare", "Connector_PinHeader_2.54mm:PinHeader_1x08_P2.54mm_Vertical",
     (X, Y + 140), {"1": "IO14", "2": "IO22", "3": "IO2", "4": "IO35", "5": "LBO", "6": "+3V3", "7": "GND", "8": "GND"})

# ---- mechanics ----
X, Y = 300, 330
for i in range(4):
    part(f"H{i + 1}", f"{P}:MountingHole", "M3", "MountingHole:MountingHole_3.2mm_M3", (X + 12.7 * i, Y), {})
for i in range(2):
    part(f"H{i + 5}", f"{P}:MountingHole", "M2.5 PowerBoost", "MountingHole:MountingHole_2.7mm_M2.5",
         (X + 60 + 12.7 * i, Y), {})

NOTES = [
    ((30, 30), "230 V INPUT AND PSU - the current PSU PCB, T1A TR5 fuses on L and N (L/N not guaranteed in Italy)"),
    ((30, 98), "BATTERY, POWERBOOST 1000C (stacked on J8), BATTERY DIVIDER - as today"),
    ((30, 165), "3.3 V - AMS1117 as on the ESP32-DevKitC V4; green LED = ESP powered"),
    ((30, 215), "USB-C, CP2102N, AUTO-PROGRAM - copy of the ESP32-DevKitC V4 (USB-C instead of micro-USB)"),
    ((240, 70), "ESP32-WROOM-32UE (U.FL antenna) - GPIOs as nuki_fingerprint.yaml"),
    ((440, 30), "OUTSIDE WORLD - plate cables P1 / P2: XH = 0.22 mm2 wires + shield (pole 7, GND on this side only), VH = 0.50 mm2 pair, strip, buzzer, spare"),
    ((300, 320), "MOUNTING: 4 x M3 board, 2 x M2.5 under the PowerBoost holes"),
]


# --------------------------------------------------------------------------
# Writer
# --------------------------------------------------------------------------
def g(v):
    """Snap to the 1.27 mm grid."""
    return round(round(v / 1.27) * 1.27, 4)


def main():
    root = uid("root")
    used = {}
    for p in PARTS:
        if p["lib_id"] not in used:
            used[p["lib_id"]] = lib_symbol(p["lib_id"])
    items = []
    labels = []
    ncs = []
    wires = []
    nets_seen = {}

    for p in PARTS:
        plain, embedded = used[p["lib_id"]]
        pins = symbol_pins(plain)
        X, Y = g(p["at"][0]), g(p["at"][1])
        bx1, by1, bx2, by2 = body_box(plain)
        sides = {pp["a"] for pp in pins}
        if sides and sides <= {90, 270}:            # vertical 2-pin parts: text on the right
            rpos, vpos, just = (X + 2.54, Y - 1.27), (X + 2.54, Y + 1.27), "(justify left)"
        else:                                         # text above the body
            rpos, vpos, just = (X + bx1, Y - by2 - 3.81), (X + bx1, Y - by2 - 1.27), "(justify left)"
        is_power = p["lib_id"].startswith("power:")
        ref = p["ref"]
        props = []
        hide_ref = " (hide yes)" if is_power else ""
        props.append(f'(property "Reference" "{ref}" (at {rpos[0]:.2f} {rpos[1]:.2f} 0) '
                     f'(effects (font (size 1.27 1.27)) {just}{hide_ref}))')
        props.append(f'(property "Value" "{p["value"]}" (at {vpos[0]:.2f} {vpos[1]:.2f} 0) '
                     f'(effects (font (size 1.27 1.27)) {just}{" (hide yes)" if is_power else ""}))')
        props.append(f'(property "Footprint" "{p["fp"]}" (at {X} {Y} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
        props.append(f'(property "Datasheet" "" (at {X} {Y} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
        props.append(f'(property "Description" "" (at {X} {Y} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
        if p["mpn"]:
            props.append(f'(property "MPN" "{p["mpn"]}" (at {X} {Y} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
        # symbol and pin UUIDs depend only on the reference: adding a part does not
        # change the others, so "Update PCB from Schematic" keeps the footprint links
        pin_uuids = " ".join(f'(pin "{pp["num"]}" (uuid "{fixed_uid("pin", ref, pp["num"])}"))' for pp in pins)
        in_bom = "no" if (is_power or p["lib_id"].endswith("MountingHole")) else "yes"
        on_board = "no" if is_power else "yes"
        items.append(
            f'(symbol (lib_id "{p["lib_id"]}") (at {X} {Y} 0) (unit 1) (exclude_from_sim no) '
            f'(in_bom {in_bom}) (on_board {on_board}) (dnp {"yes" if p["dnp"] else "no"}) (uuid "{fixed_uid("symbol", ref)}") '
            + " ".join(props) + " " + pin_uuids +
            f' (instances (project "{PROJ}" (path "/{root}" (reference "{ref}") (unit 1)))))')

        # stubs, labels, no-connects
        done = set()
        for pp in pins:
            num = pp["num"]
            if num not in p["conns"]:
                if pp["type"] == "no_connect":
                    continue
                if p["conns"]:
                    raise SystemExit(f"{ref}: pin {num} ({pp['name']}) not assigned")
                continue
            net = p["conns"][num]
            ex, ey = round(X + pp["x"], 4), round(Y - pp["y"], 4)
            key = (ex, ey)
            if key in done:
                continue
            done.add(key)
            if net is None:
                ncs.append(f'(no_connect (at {ex} {ey}) (uuid "{uid("nc")}"))')
                continue
            nets_seen.setdefault(net, []).append(f"{ref}.{num}")
            import math
            th = math.radians(pp["a"])
            dx, dy = -math.cos(th), math.sin(th)
            sx, sy = round(ex + 2.54 * dx, 4), round(ey + 2.54 * dy, 4)
            wires.append(f'(wire (pts (xy {ex} {ey}) (xy {sx} {sy})) (stroke (width 0) (type default)) (uuid "{uid("w")}"))')
            if abs(dx) > 0.5:
                ang, just = (0, "left bottom") if dx > 0 else (180, "right bottom")
            else:
                ang, just = (90, "left bottom") if dy < 0 else (270, "right bottom")
            labels.append(f'(label "{net}" (at {sx} {sy} {ang}) (fields_autoplaced yes) '
                          f'(effects (font (size 1.27 1.27)) (justify {just})) (uuid "{uid("l")}"))')

    lonely = {n: v for n, v in nets_seen.items() if len(v) < 2}
    if lonely:
        raise SystemExit(f"nets with a single pin: {lonely}")

    texts = [f'(text "{t}" (exclude_from_sim no) (at {x} {y} 0) (effects (font (size 2 2) (bold yes)) (justify left bottom)) (uuid "{uid("t")}"))'
             for (x, y), t in NOTES]
    sch = ("(kicad_sch (version 20250114) (generator \"eeschema\") (generator_version \"9.0\") "
           f'(uuid "{root}") (paper "A2") '
           '(title_block (title "Nuki fingerprint - carrier board") (date "2026-12-27") (rev "0.1") '
           '(company "esp32-nuki-fingerprint") (comment 1 "ESP32 section: copy of the ESP32-DevKitC V4; the rest: the circuit in production") '
           '(comment 2 "Generated by pcb/tools/gen_schematic.py - edit the script, not this file, until the layout starts")) '
           "(lib_symbols " + " ".join(e for _, e in used.values()) + ") "
           + " ".join(texts + wires + labels + ncs + items) +
           ' (sheet_instances (path "/" (page "1"))) (embedded_fonts no))')
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, f"{PROJ}.kicad_sch"), "w").write(pretty(sch))

    lib = ('(kicad_symbol_lib (version 20241209) (generator "gen_schematic") (generator_version "9.0") '
           + " ".join([lib_symbol(f"{P}:ESP32-WROOM-32UE")[0]] + list(PROJ_SYMS.values())) + ")")
    open(os.path.join(OUT, f"{PROJ}.kicad_sym"), "w").write(pretty(lib))

    # netlist summary for review
    with open(os.path.join(OUT, "nets.md"), "w") as f:
        f.write("# Nets (generated)\n\n| Net | Pins |\n|---|---|\n")
        for n in sorted(nets_seen):
            f.write(f"| {n} | {', '.join(sorted(nets_seen[n]))} |\n")
    print(f"{len(PARTS)} parts, {len(nets_seen)} nets, {len(ncs)} no-connects")


def pretty(s):
    """Indent the S-expression one node per line (KiCad accepts any layout)."""
    out, depth, i, n = [], 0, 0, len(s)
    buf = []
    while i < n:
        c = s[i]
        if c == '"':
            j = i + 1
            while s[j] != '"':
                j += 2 if s[j] == "\\" else 1
            buf.append(s[i:j + 1]); i = j + 1; continue
        if c == "(":
            if buf and "".join(buf).strip():
                out.append("".join(buf).rstrip())
            buf = ["\n" + "\t" * depth + "("]
            depth += 1
        elif c == ")":
            depth -= 1
            buf.append(")")
        elif c in " \t\n":
            if buf and not buf[-1].endswith((" ", "(")):
                buf.append(" ")
        else:
            buf.append(c)
        i += 1
    out.append("".join(buf))
    return "".join(out).lstrip("\n") + "\n"


if __name__ == "__main__":
    main()
