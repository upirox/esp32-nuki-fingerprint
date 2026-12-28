#!/usr/bin/env python3
"""Build the purchase lists for N carrier boards from pcb/bom.csv.

Writes pcb/orders/digikey.csv (everything, for the DigiKey BOM manager),
pcb/orders/farnell.csv (for the Farnell BOM tool: the first column is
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
    "61300811821": "at home",
    "61304011121": "at home",
    "S7B-XH-A(LF)(SN)": "at home",
    "B3B-XH-A(LF)(SN)": "at home",
    "XHP-7": "at home",
    "XHP-3": "at home",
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
# Farnell order code and quantity for 3 boards, as set in the Farnell BOM tool
# (minimum and multiple order quantities included): MPN -> (order code, qty).
# A part listed here is ordered in that quantity; an empty code lets the BOM
# tool match the MPN.
FARNELL = {
    "CP2102N-A02-GQFN28R": ("3387003", 4),
    "AZ1117CH-3.3TRG1": ("3483073", 5),
    "USBLC6-2SC6": ("1269406", 5),
    "MMBT3904LT1G": ("1459100", 10),       # cut tape, not the 3000 reel
    "1N5819HW-7-F": ("1773475", 5),        # Diodes Inc., not Multicomp Pro
    "KA-3528CGCKT": ("1686099", 5),
    "MOV-10D471K": ("3774547", 3),
    "CL31B104KBCNNNC": ("3013521", 30),
    "CL31B226KPHNNNE": ("3013530", 10),
    "CL31B106KAHNNNE": ("3013526", 10),
    "CL31B105KAHNNNE": ("3013523", 5),
    "RC1206FR-0712KL": ("9236880", 10),
    "RC1206FR-0720KL": ("3496176", 10),
    "RC1206FR-07100KL": ("9241060", 10),
    "RC1206FR-071KL": ("9240942", 10),
    "RC1206FR-075K1L": ("3496270", 10),
    "CRCW120622K1FKEA": ("", 10),
    "RC1206FR-0747K5L": ("3496246", 10),
    "RC1206JR-070RL": ("9240276", 10),
    "RC1206FR-0710KL": ("9241000", 20),
    "RC1206FR-07330RL": ("9240918", 10),
    "B3F-1000": ("176432", 10),
    "USB4105-GF-A": ("3588205", 4),
    "61300811821": ("3583755", 10),
    "61304011121": ("2356175", 1),
}
# DigiKey: part numbers where known (the BOM manager matches the MPN for the
# others) and parts DigiKey does not stock: MPN -> (DigiKey PN, (MPN, maker)).
DIGIKEY = {
    "ESP32-WROOM-32UE-N8": ("1965-ESP32-WROOM-32UE-N8CT-ND", None),
    # The reel version (R) was on backorder: same chip in a tube.
    "CP2102N-A02-GQFN28R": ("336-5889-ND", ("CP2102N-A02-GQFN28", "Silicon Labs")),
    "AZ1117CH-3.3TRG1": ("AZ1117CH-3.3TRG1DICT-ND", None),
    "USBLC6-2SC6": ("497-5235-1-ND", None),
    "MMBT3904LT1G": ("MMBT3904LT1GOSCT-ND", None),
    "1N5819HW-7-F": ("1N5819HW-FDICT-ND", None),
    # KA-3528CGCKT and AA3528CGCK are not sold in small quantities at DigiKey:
    # AA3528CGSK is the same Kingbright green 570 nm PLCC-2 3528, cut tape.
    # Fallback: Broadcom HSME-A100-L01J1 (516-2490-1-ND).
    "KA-3528CGCKT": ("", ("AA3528CGSK", "Kingbright")),
    "CL31B104KBCNNNC": ("1276-1017-1-ND", None),
    "CL31B226KPHNNNE": ("1276-2769-1-ND", None),
    "CL31B105KAHNNNE": ("1276-1097-1-ND", None),
    "CRCW120622K1FKEA": ("541-22.1KFCT-ND", None),
    "RC1206FR-07100KL": ("311-100KFRCT-ND", None),
    "RC1206FR-0710KL": ("311-10.0KFRCT-ND", None),
    "RC1206FR-071KL": ("311-1.00KFRCT-ND", None),
    "RC1206FR-075K1L": ("311-5.10KFRCT-ND", None),
    "RC1206FR-07330RL": ("311-330FRCT-ND", None),
    "USB4105-GF-A": ("2073-USB4105-GF-ACT-ND", None),
    "61300811821": ("732-61300811821-ND", None),
}
# Not in the DigiKey order: VH contacts come only on reels of 4500 or more
# there, so housings and contacts are bought as a JST VH kit elsewhere.
DK_SKIP = {"SVH-21T-P1.1": "VH kit (housings + contacts)",
           "VHR-2N": "VH kit (housings + contacts)",
           "S2P-VH(LF)(SN)": "VH kit: straight B2P-VH headers fit (same holes, "
                             "no courtyard clash); not B2PS-VH (past the board edge)"}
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
    dk = []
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
        if where == "farnell" and mpn in FARNELL:
            code, qty = FARNELL[mpn]
        else:
            code = ""
        note = "; ".join(x for x in (note, why) if x)
        lists[where].append([mpn, man, qty, code,
                             r["Refs"], desc, note])
        # DigiKey takes everything, in the quantity the boards need: no
        # spares, minimum quantities are handled in the BOM manager.
        dqty = need
        if mpn in DK_SKIP:
            left.append(f"{desc} x {need} (DigiKey): {DK_SKIP[mpn]}")
            continue
        dpn, alt = DIGIKEY.get(mpn, ("", None))
        dmpn, dman = alt or (mpn, man)
        dk.append([dqty, dpn, dmpn, dman, f"{r['Refs']} {desc}"])
    for name, rows in lists.items():
        with open(os.path.join(OUT, f"{name}.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(head)
            w.writerows(rows)
        print(f"{name}: {len(rows)} lines")
    # J11 sits next to the PowerBoost (stacked 11 mm up): a straight VH header
    # from the kit would put the mated housing against the PowerBoost edge, so
    # J11 takes a side-entry B2PS-VH (same holes; it sticks out about 1 mm past
    # the board edge, where the enclosure has 46 mm of free space).
    dk.append([boards, "", "B2PS-VH(LF)(SN)", "JST",
               "J11 JST VH 2 pins side entry (straight header hits the PowerBoost)"])
    with open(os.path.join(OUT, "digikey.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Quantity", "DigiKey Part Number", "Manufacturer Part Number",
                    "Manufacturer", "Customer Reference"])
        w.writerows(dk)
    print(f"digikey: {len(dk)} lines")
    print("left out:\n  " + "\n  ".join(left))


if __name__ == "__main__":
    main()
