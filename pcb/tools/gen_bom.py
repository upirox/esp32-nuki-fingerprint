#!/usr/bin/env python3
"""Build pcb/bom.csv from the parts list in gen_schematic.py.

Board parts are grouped by (value, footprint). Each group gets a manufacturer
part number from ORDER, plus a source: "order" (buy it), "stock" (from the
parts left over from esp32-carrier-lab, do not order) or "kit" (comes with a
module already in use). Mating housings, crimp contacts and mounting hardware
are added at the end, since they are not in the schematic.

Usage: python3 tools/gen_bom.py
"""
import csv
import os
import re
import sys
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_schematic as G  # noqa: E402

OUT = os.path.join(HERE, "..", "bom.csv")

# (value, footprint suffix) -> (description, manufacturer, MPN, source, note)
ORDER = {
    ("ESP32-WROOM-32UE-N8", "ESP32-WROOM-32UE"):
        ("ESP32 module, 8 MB flash, U.FL antenna", "Espressif", "ESP32-WROOM-32UE-N8", "order", ""),
    ("CP2102N-A02-GQFN28", "QFN-28-1EP_5x5mm_P0.5mm_EP3.35x3.35mm"):
        ("USB-UART bridge", "Silicon Labs", "CP2102N-A02-GQFN28R", "order", "QFN, hot plate"),
    ("AMS1117-3.3", "SOT-223-3_TabPin2"):
        ("3.3 V LDO 1 A", "Diodes Inc.", "AZ1117CH-3.3TRG1", "order", "AMS1117-3.3 is the same pinout"),
    ("USBLC6-2SC6", "SOT-23-6"):
        ("USB ESD protection", "STMicroelectronics", "USBLC6-2SC6", "order", ""),
    ("SS8050", "SOT-23"):
        ("NPN transistor, auto-program", "onsemi", "MMBT3904LT1G", "order", "B-E-C like SS8050; MMSS8050-H-TP not at Farnell"),
    ("BAT760", "D_SOD-123"):
        ("Schottky diode USB -> 5V_SYS", "Diodes Inc.", "1N5819HW-7-F", "order", "SOD-123"),
    ("green", "LED_PLCC_2835_Handsoldering"):
        ("Green LED, ESP power", "Kingbright", "KA-3528CGCKT", "order", "as RainIQ"),
    ("IRM-10-5", "MeanWell_IRM-10"):
        ("AC-DC module 230 V -> 5 V 2 A", "Mean Well", "IRM-10-5", "order", ""),
    ("T1A", "Fuseholder_TR5_Littelfuse_No560_No460"):
        ("Fuse TR5 T1A + socket", "Littelfuse", "37211000411 + 56000001009", "stock", "spares of esp32-carrier-lab"),
    ("10D471K", "Varistor_Disc_P7.5"):
        ("Varistor 470 V, 10 mm", "Bourns", "MOV-10D471K", "order", ""),
    ("470u 10V", "CP_Radial_D8.0mm_P3.50mm"):
        ("Electrolytic capacitor 470 uF 10 V", "Panasonic", "EEU-FR1A471", "stock", "spares of esp32-carrier-lab"),
    ("230V L N", "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"):
        ("Screw terminal 2 pins 5.08 mm", "Phoenix Contact", "MKDS 1,5/2-5,08 (1715721)", "stock", "spares of esp32-carrier-lab"),
    ("USB-C", "USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal"):
        ("USB-C receptacle", "GCT", "USB4105-GF-A", "order", ""),
    ("EN", "SW_PUSH_6mm"):
        ("Tactile switch 6 x 6 mm THT", "Omron", "B3F-1000", "order", "EN and BOOT"),
    ("BAT 18650x3", "JST_VH_S2P-VH_1x02_P3.96mm_Horizontal"):
        ("JST VH 2 pins, side entry", "JST", "S2P-VH(LF)(SN)", "order", "battery, P1 power, P2 power"),
    ("P1 plate cable 1", "JST_XH_S7B-XH-A_1x07_P2.50mm_Horizontal"):
        ("JST XH 7 pins, side entry", "JST", "S7B-XH-A(LF)(SN)", "order", "plate cables 1 and 2"),
    ("LED strip", "JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical"):
        ("JST XH 3 pins, top entry", "JST", "B3B-XH-A(LF)(SN)", "order", "LED strip, indoor buzzer"),
    ("PowerBoost 1000C", "PinSocket_1x08_P2.54mm_Vertical"):
        ("Female header 1 x 8, 2.54 mm, 8.5 mm", "Wurth Elektronik", "61300811821", "order", "PowerBoost (WR-PHD)"),
    ("spare", "PinHeader_1x08_P2.54mm_Vertical"):
        ("Male header 1 x 8, 2.54 mm", "Wurth Elektronik", "61304011121", "order", "40-pin strip, cut to 8 (WR-PHD)"),
}
# Groups whose value differs but share the part above.
ALIAS = {"BOOT": "EN", "P1 power": "BAT 18650x3", "P2 power": "BAT 18650x3",
         "P2 plate cable 2": "P1 plate cable 1", "indoor buzzer": "LED strip"}

CAPS = {  # 1206 capacitors
    "100n": ("Samsung", "CL31B104KBCNNNC", "100 nF 50 V X7R"),
    "1u": ("Samsung", "CL31B105KAHNNNE", "1 uF 25 V X7R"),
    "10u": ("Samsung", "CL31B106KAHNNNE", "10 uF 25 V X7R"),  # GRM31CR71E106KA12L out of stock at Farnell
    "22u": ("Samsung", "CL31B226KPHNNNE", "22 uF 10 V X7R"),
}
R_CODE = {"0": "0R", "330": "330R", "1k": "1K", "5k1": "5K1", "10k": "10K",
          "12k": "12K", "20k": "20K", "22k1": "22K1", "47k5": "47K5", "100k": "100K"}

# Resistors not taken from the Yageo RC1206 range.
R_OTHER = {
    "22k1": ("Vishay", "CRCW120622K1FKEA", "Resistor 22.1 k 1206",
             "RC1206FR-0722K1L out of stock at Farnell"),
}

# Not in the schematic: mating parts and hardware.
EXTRA = [
    ("JST VH housing 2 pins", 3, "JST", "VHR-2N", "order", "", "J2, J10, J11"),
    ("JST VH crimp contact 0.33-0.83 mm2", 6, "JST", "SVH-21T-P1.1", "order", "buy about 12: spares for bad crimps", "J2, J10, J11"),
    ("JST XH housing 7 pins", 2, "JST", "XHP-7", "order", "", "J4, J5"),
    ("JST XH housing 3 pins", 2, "JST", "XHP-3", "order", "", "J6, J7"),
    ("JST XH crimp contact 0.08-0.33 mm2", 20, "JST", "SXH-001T-P0.6", "order", "buy about 30: spares for bad crimps", "J4-J7"),
    ("Nylon standoff M2.5 x 11 female-female", 2, "", "", "order", "PowerBoost, screwed from under the carrier", "H5, H6"),
    ("Nylon screw M2.5 x 6", 4, "", "", "order", "", "H5, H6"),
]


def ref_key(r):
    m = re.match(r"([A-Z]+)(\d+)", r)
    return (m.group(1), int(m.group(2)))


def main():
    groups = OrderedDict()
    for p in G.PARTS:
        ref = p["ref"]
        if ref.startswith("#") or ref.startswith("H"):
            continue  # holes are board features
        fp = p["fp"].split(":")[-1]
        val = ALIAS.get(p["value"], p["value"])
        groups.setdefault((val, fp), []).append(ref)

    rows = []
    for (val, fp), refs in groups.items():
        refs.sort(key=ref_key)
        if fp == "R_1206_3216Metric" and val in R_OTHER:
            man, mpn, d, note = R_OTHER[val]
            rows.append((", ".join(refs), len(refs), d, man, mpn, "1206", "order", note))
        elif fp == "R_1206_3216Metric":
            code = R_CODE[val]
            jr = "JR" if val == "0" else "FR"
            desc = f"Resistor {val.replace('k', ' k').replace(' k1', '.1 k').replace(' k5', '.5 k')} 1206" if val != "0" else "Resistor 0 R 1206 (jumper)"
            rows.append((", ".join(refs), len(refs), desc, "Yageo", f"RC1206{jr}-07{code}L", "1206", "order", ""))
        elif fp == "C_1206_3216Metric":
            man, mpn, d = CAPS[val]
            rows.append((", ".join(refs), len(refs), f"Capacitor {d} 1206", man, mpn, "1206", "order", ""))
        else:
            d, man, mpn, src, note = ORDER[(val, fp)]
            rows.append((", ".join(refs), len(refs), d, man, mpn, fp, src, note))
    kind = ["U", "Q", "D", "PS", "F", "RV", "C", "R", "SW", "J"]
    rows.sort(key=lambda r: (kind.index(ref_key(r[0].split(",")[0])[0]),
                             ref_key(r[0].split(",")[0])[1]))
    for d, q, man, mpn, src, note, refs in EXTRA:
        rows.append((refs, q, d, man, mpn, "", src, note))

    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Refs", "Qty", "Description", "Manufacturer", "MPN", "Footprint", "Source", "Note"])
        w.writerows(rows)
    print(f"{len(rows)} lines -> {os.path.relpath(OUT)}")


if __name__ == "__main__":
    main()
