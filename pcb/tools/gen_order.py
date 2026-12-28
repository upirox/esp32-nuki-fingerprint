#!/usr/bin/env python3
"""Build the purchase lists for N carrier boards from pcb/bom.csv.

Writes pcb/orders/farnell.csv (for the Farnell BOM tool: the first column is
the manufacturer part number) and pcb/orders/tme.csv (what Farnell does not
sell as a bare part). Parts already at home are left out (HOME), and so are
the spares of esp32-carrier-lab (Source = stock in bom.csv): see
pcb/orders/README.md.

Usage: python3 tools/gen_order.py [boards]      (default 3)
"""
import csv
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BOM = os.path.join(HERE, "..", "bom.csv")
OUT = os.path.join(HERE, "..", "orders")

# Already at home: MPN -> reason.
HOME = {
    "IRM-10-5": "at home",
    "SXH-001T-P0.6": "strip of 100 at home (irrigation-controller)",
    "970110155": "at home",
}
# Not sold by Farnell as a bare part: MPN -> (supplier, note).
ELSEWHERE = {
    "ESP32-WROOM-32UE-N8": ("tme", "Farnell sells it only on dev boards"),
    "VHR-2N": ("tme", "with the S2P-VH headers"),
    "SVH-21T-P1.1": ("tme", "with the S2P-VH headers"),
    "S2P-VH(LF)(SN)": ("tme", "not at Farnell; B2PS-VH has the same holes but a "
                       "body 1.5 mm longer, past the board edge"),
}
# Farnell has no M2.5 x 11 nylon F-F standoff by this name for sure: give the
# Wurth one, with the brass Harwin as the fallback the BOM tool can offer.
REPLACE = {
    "Nylon standoff M2.5 x 11 female-female":
        ("970110155", "Wurth Elektronik",
         "if not found: Harwin R25-1001102 (brass, Farnell 3754478)"),
}
# Farnell order codes picked by hand where the BOM tool finds more than one
# article for the MPN: MPN -> (order code, sales multiple).
FARNELL = {
    "1N5819HW-7-F": ("1773475", 5),        # Diodes Inc., cut tape, min 5 / mult 5
    "CP2102N-A02-GQFN28R": ("3387003", 1),
    "S7B-XH-A(LF)(SN)": ("1516295", 1),
    "61304011121": ("2356175", 1),
    "CL31B106KAHNNNE": ("3013526", 5),
    "MMBT3904LT1G": ("1459100", 1),          # Sullins headers are not at Farnell
}
SKIP_DESC = {"Nylon screw M2.5 x 6": "hardware store"}


def spares(mpn, desc, qty):
    """Extra parts for hand soldering, on top of boards x qty."""
    if mpn.startswith(("RC1206", "CL31", "GRM31")):
        return max(2, math.ceil(qty * 0.2))       # 1206 passives
    if mpn.startswith(("SVH-", "SXH-")):
        return qty * 2 // 3                         # crimps: bad crimps
    if desc.startswith(("JST", "Female header", "Male header", "Screw",
                        "USB-C", "Tactile", "Varistor", "Nylon")):
        return 1 if desc.startswith("USB-C") else 0
    return 1                                        # ICs, diodes, LED


def main():
    boards = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    os.makedirs(OUT, exist_ok=True)
    head = ["Manufacturer Part Number", "Manufacturer", "Quantity",
            "Farnell Order Code", "Reference Designator", "Description", "Note"]
    lists = {"farnell": [], "tme": []}
    left = []
    for r in csv.DictReader(open(BOM)):
        mpn, desc, man = r["MPN"], r["Description"], r["Manufacturer"]
        if r["Source"] == "stock":
            left.append(f"{desc} x {boards * int(r['Qty'])}: spares of esp32-carrier-lab")
            continue
        if desc in REPLACE and REPLACE[desc][0] in HOME:
            left.append(f"{desc}: {HOME[REPLACE[desc][0]]}")
            continue
        if mpn in HOME or desc in SKIP_DESC:
            left.append(f"{desc}: {HOME.get(mpn) or SKIP_DESC[desc]}")
            continue
        note = "" if r["Note"].startswith("buy about") else r["Note"]
        if desc in REPLACE:
            mpn, man, note = REPLACE[desc]
        need = boards * int(r["Qty"])
        if mpn == "61304011121":
            need = math.ceil(boards * 8 / 40)      # 8 pins a board, 40 a strip
        qty = need + spares(mpn, desc, need)
        where, why = ELSEWHERE.get(mpn, ("farnell", ""))
        code, mult = FARNELL.get(mpn, ("", 1))
        qty = math.ceil(qty / mult) * mult
        note = "; ".join(x for x in (note, why) if x)
        lists[where].append([mpn, man, qty, code if where == "farnell" else "",
                             r["Refs"], desc, note])
    for name, rows in lists.items():
        with open(os.path.join(OUT, f"{name}.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(head)
            w.writerows(rows)
        print(f"{name}: {len(rows)} lines")
    print("left out:\n  " + "\n  ".join(left))


if __name__ == "__main__":
    main()
