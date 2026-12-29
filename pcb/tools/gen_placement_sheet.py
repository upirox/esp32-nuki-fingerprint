#!/usr/bin/env python3
"""Placement sheet for the SMD parts (A4 PDF), from the routed board.

Page 1: the board at 1:1 (print at 100 % / "actual size") with the pads of
every SMD part, its body outline, pin 1 / cathode marks and the reference
with the value. Put the parts on the paper first, then move them one by one
onto the pasted board. THT parts are drawn light grey, for orientation.
Page 2: the same at 2:1, to read the labels.
Page 3: the parts grouped by value, with a box to tick.

Usage: python3 tools/gen_placement_sheet.py   ->  placement-sheet.pdf
"""
import math
import os
import re
from collections import OrderedDict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                       # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.patches import Polygon, Rectangle, Circle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "..", "kicad", "nuki_carrier.kicad_pcb")
OUT = os.path.join(HERE, "..", "placement-sheet.pdf")
A4 = (210.0, 297.0)
MM = 1 / 25.4

# Values as bought (the schematic still has the first choices)
VALUE = {"SS8050": "MMBT3904", "BAT760": "1N5819HW", "green": "LED verde",
         "AMS1117-3.3": "AZ1117-3.3", "ESP32-WROOM-32UE-N8": "ESP32-WROOM-32UE",
         "CP2102N-A02-GQFN28": "CP2102N", "USB-C": "USB4105"}
UNIT = {"R": "Ω", "C": "F"}


def nice_value(ref, val):
    val = VALUE.get(val, val)
    k = re.match(r"[A-Z]+", ref).group(0)
    if k == "R":
        return "0 Ω" if val == "0" else re.sub(r"^(\d+)([kM])(\d*)$",
                                               lambda m: m[1] + ("," + m[3] if m[3] else "") + " " + m[2] + "Ω",
                                               val) if re.match(r"^\d+[kM]\d*$", val) else val + " Ω"
    if k == "C":
        return re.sub(r"^(\d+)([unp])$", lambda m: m[1] + " " + {"u": "µ", "n": "n", "p": "p"}[m[2]] + "F", val)
    return val


# ---- s-expression reader ----
def parse(s):
    tok = re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', s)
    st = [[]]
    for t in tok:
        if t == "(":
            st.append([])
        elif t == ")":
            x = st.pop()
            st[-1].append(x)
        else:
            st[-1].append(t[1:-1] if t.startswith('"') else t)
    return st[0][0]


def find(n, key):
    return [c for c in n if isinstance(c, list) and c and c[0] == key]


def one(n, key):
    r = find(n, key)
    return r[0] if r else None


def fl(v):
    return [float(x) for x in v[1:]]


def tf(x, y, r, px, py):
    a = math.radians(r)
    return (x + px * math.cos(a) + py * math.sin(a), y - px * math.sin(a) + py * math.cos(a))


def load():
    b = parse(open(PCB).read())
    edges = [(fl(one(g, "start")), fl(one(g, "end"))) for g in find(b, "gr_rect")
             if one(g, "layer")[1] == "Edge.Cuts"]
    parts = []
    for fp in find(b, "footprint"):
        attr = one(fp, "attr")
        if attr and "board_only" in attr:
            continue
        props = {p[1]: p for p in find(fp, "property")}
        ref, val = props["Reference"][2], props["Value"][2]
        at = fl(one(fp, "at"))
        x, y, r = at[0], at[1], (at[2] if len(at) > 2 else 0.0)
        smd = bool(attr and "smd" in attr)
        pads = []
        for p in find(fp, "pad"):
            pa = fl(one(p, "at"))
            sz = fl(one(p, "size"))
            cx, cy = tf(x, y, r, pa[0], pa[1])
            pads.append(dict(num=p[1], kind=p[2], shape=p[3], c=(cx, cy), size=sz,
                             ang=pa[2] if len(pa) > 2 else r,
                             drill=float(one(p, "drill")[1]) if one(p, "drill") and
                             re.match(r"[\d.]+$", str(one(p, "drill")[1])) else 0))
        fab = []
        for kind in ("fp_line", "fp_rect", "fp_poly", "fp_circle"):
            for g in find(fp, kind):
                if one(g, "layer")[1] != "F.Fab":
                    continue
                if kind == "fp_line":
                    fab.append(("l", [tf(x, y, r, *fl(one(g, "start"))), tf(x, y, r, *fl(one(g, "end")))]))
                elif kind == "fp_rect":
                    (x0, y0), (x1, y1) = fl(one(g, "start")), fl(one(g, "end"))
                    fab.append(("p", [tf(x, y, r, a, c) for a, c in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]))
                elif kind == "fp_poly":
                    fab.append(("p", [tf(x, y, r, *fl(q)) for q in find(one(g, "pts"), "xy")]))
                else:
                    c = fl(one(g, "center"))
                    e = fl(one(g, "end"))
                    fab.append(("c", tf(x, y, r, *c), math.dist(c, e)))
        ra = fl(one(props["Reference"], "at"))
        parts.append(dict(ref=ref, val=val, smd=smd, at=(x, y, r), pads=pads, fab=fab,
                          label=tf(x, y, r, ra[0], ra[1]),
                          vert=len(ra) > 2 and round(ra[2]) % 180 == 90))
    return edges, parts


def pad_poly(p):
    w, h = p["size"]
    a = math.radians(p["ang"])
    cx, cy = p["c"]
    pts = []
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        lx, ly = sx * w / 2, sy * h / 2
        pts.append((cx + lx * math.cos(a) + ly * math.sin(a), cy - lx * math.sin(a) + ly * math.cos(a)))
    return pts


def draw_board(ax, edges, parts, ox, oy, k, fs):
    T = lambda pt: (ox + k * pt[0], oy + k * pt[1])
    big = max(edges, key=lambda e: abs(e[1][0] - e[0][0]) * abs(e[1][1] - e[0][1]))
    for e in edges:
        (x0, y0), (x1, y1) = e
        ax.add_patch(Rectangle(T((min(x0, x1), min(y0, y1))), k * abs(x1 - x0), k * abs(y1 - y0),
                               fill=False, lw=0.8, ec="k"))
        if e is not big:
            ax.text(*T(((x0 + x1) / 2, (y0 + y1) / 2)), "fessura 230 V", fontsize=fs * 0.8, color="#999",
                    ha="center", va="center")
    for p in parts:
        if p["smd"]:
            continue
        for d in p["pads"]:
            if d["kind"] in ("thru_hole", "np_thru_hole"):
                r = max(d["size"]) / 2 if d["kind"] == "thru_hole" else d["size"][0] / 2
                ax.add_patch(Circle(T(d["c"]), k * r, fill=False, lw=0.3, ec="#bbb"))
        for f in p["fab"]:
            if f[0] == "l":
                ax.plot(*zip(*[T(q) for q in f[1]]), lw=0.3, color="#ccc")
            elif f[0] == "p":
                ax.add_patch(Polygon([T(q) for q in f[1]], closed=True, fill=False, lw=0.3, ec="#ccc"))
        lx, ly = T(p["label"])
        ax.text(lx, ly, p["ref"], fontsize=fs * 0.8, color="#bbb", ha="center", va="center")
    for p in parts:
        if not p["smd"]:
            continue
        for d in p["pads"]:
            if d["kind"] == "smd":
                ax.add_patch(Polygon([T(q) for q in pad_poly(d)], closed=True, fc="#d9d9d9", ec="#777", lw=0.2))
            elif d["kind"] == "np_thru_hole":
                ax.add_patch(Circle(T(d["c"]), k * d["size"][0] / 2, fc="w", ec="#777", lw=0.2))
        for f in p["fab"]:
            if f[0] == "l":
                ax.plot(*zip(*[T(q) for q in f[1]]), lw=0.45, color="k")
            elif f[0] == "p":
                ax.add_patch(Polygon([T(q) for q in f[1]], closed=True, fill=False, lw=0.45, ec="k"))
            else:
                ax.add_patch(Circle(T(f[1]), k * f[2], fill=False, lw=0.45, ec="k"))
        # pin 1 (ICs) / cathode (diodes, LED: pad 1)
        kind = re.match(r"[A-Z]+", p["ref"]).group(0)
        if kind in ("U", "D", "Q"):
            p1 = [d for d in p["pads"] if d["num"] == "1"]
            if p1:
                cx, cy = T(p1[0]["c"])
                ax.add_patch(Circle((cx, cy), k * 0.35, fc="red", ec="none"))
    place_labels(ax, parts, T, k, fs)


def part_box(p, T):
    pts = []
    for d in p["pads"]:
        if d["kind"] == "smd":
            pts += [T(q) for q in pad_poly(d)]
    for f in p["fab"]:
        if f[0] in ("l", "p"):
            pts += [T(q) for q in f[1]]
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def overlap(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


def place_labels(ax, parts, T, k, fs):
    """Reference + value next to each SMD part, where it covers no other part
    and no other label: the silkscreen position first, then above, below,
    left and right of the part."""
    smd = [p for p in parts if p["smd"]]
    boxes = {p["ref"]: part_box(p, T) for p in smd}
    lh = fs * 0.3528 * 1.05                    # line height on paper, mm
    placed = []
    for p in sorted(smd, key=lambda p: -(boxes[p["ref"]][2] - boxes[p["ref"]][0]) *
                    (boxes[p["ref"]][3] - boxes[p["ref"]][1])):
        lines = [p["ref"], nice_value(p["ref"], p["val"])]
        w, h = max(len(t) for t in lines) * fs * 0.3528 * 0.62 + 0.4, 2 * lh + 0.3
        x0, y0, x1, y1 = boxes[p["ref"]]
        g = 0.4
        sx, sy = T(p["label"])
        cands = []
        if p["vert"]:
            cands.append((sx, sy, True))
        else:
            cands.append((sx, sy, False))
        cands += [((x0 + x1) / 2, y0 - h / 2 - g, False), ((x0 + x1) / 2, y1 + h / 2 + g, False),
                  (x0 - w / 2 - g, (y0 + y1) / 2, False), (x1 + w / 2 + g, (y0 + y1) / 2, False),
                  (x0 - h / 2 - g, (y0 + y1) / 2, True), (x1 + h / 2 + g, (y0 + y1) / 2, True)]
        best = None
        for cx, cy, vert in cands:
            bw, bh = (h, w) if vert else (w, h)
            bb = (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)
            cost = sum(overlap(bb, v) for r, v in boxes.items()) + sum(overlap(bb, q) for q in placed)
            if best is None or cost < best[0] - 1e-9:
                best = (cost, cx, cy, vert, bb)
            if cost == 0:
                break
        _, cx, cy, vert, bb = best
        placed.append(bb)
        ax.text(cx, cy, "\n".join(lines), fontsize=fs, ha="center", va="center",
                rotation=90 if vert else 0, fontweight="bold", linespacing=0.95)


def page(pdf, edges, parts, k, title, note):
    fig = plt.figure(figsize=(A4[0] * MM, A4[1] * MM))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, A4[0])
    ax.set_ylim(A4[1], 0)
    ax.axis("off")
    (bx0, by0), (bx1, by1) = edges[0]
    for e in edges:
        if abs(e[1][0] - e[0][0]) * abs(e[1][1] - e[0][1]) > abs(bx1 - bx0) * abs(by1 - by0):
            (bx0, by0), (bx1, by1) = e
    bw, bh = abs(bx1 - bx0) * k, abs(by1 - by0) * k
    ox = (A4[0] - bw) / 2 - k * min(bx0, bx1)
    oy = 22 - k * min(by0, by1)
    ax.text(A4[0] / 2, 10, title, ha="center", va="center", fontsize=11, fontweight="bold")
    ax.text(A4[0] / 2, 16, note, ha="center", va="center", fontsize=7)
    draw_board(ax, edges, parts, ox, oy, k, fs=3.6 if k == 1 else 5.2)
    # scale check
    y = 22 + bh + 8
    if y < A4[1] - 15:
        ax.plot([20, 70], [y, y], color="k", lw=0.8)
        for xx in (20, 70):
            ax.plot([xx, xx], [y - 1.5, y + 1.5], color="k", lw=0.8)
        ax.text(45, y + 4, "50 mm: misurala col righello" if k == 1 else
                "50 mm sulla carta = 25 mm sulla scheda", ha="center", fontsize=7)
        ax.text(150, y + 1, "● rosso = pin 1 / catodo", ha="center", fontsize=7, color="red")
    pdf.savefig(fig)
    plt.close(fig)
    return 22 + bh


def num(v):
    m = re.match(r"^(\d+)([kMunp]?)(\d*)$", v)
    if not m:
        return 0.0
    f = float(m[1] + ("." + m[3] if m[3] else ""))
    return f * {"": 1, "k": 1e3, "M": 1e6, "u": 1e-6, "n": 1e-9, "p": 1e-12}[m[2]]


def checklist(pdf, parts):
    groups = OrderedDict()
    order = {"U": 0, "J": 1, "Q": 2, "D": 3, "C": 4, "R": 5}
    smd = sorted([p for p in parts if p["smd"]],
                 key=lambda p: (order.get(re.match(r"[A-Z]+", p["ref"]).group(0), 9),
                                num(p["val"]), nice_value(p["ref"], p["val"]), int(re.sub(r"\D", "", p["ref"]))))
    for p in smd:
        groups.setdefault((re.match(r"[A-Z]+", p["ref"]).group(0), nice_value(p["ref"], p["val"])), []).append(p["ref"])
    fig = plt.figure(figsize=(A4[0] * MM, A4[1] * MM))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, A4[0])
    ax.set_ylim(A4[1], 0)
    ax.axis("off")
    ax.text(20, 18, "Componenti SMD per scheda, raggruppati per valore", fontsize=12, fontweight="bold")
    y = 30
    for (kind, val), refs in groups.items():
        ax.add_patch(Rectangle((20, y - 2.6), 4, 4, fill=False, lw=0.6))
        ax.text(28, y, val, fontsize=10, fontweight="bold", va="center")
        ax.text(75, y, f"× {len(refs)}", fontsize=10, va="center")
        ax.text(90, y, ", ".join(refs), fontsize=9, va="center")
        y += 8
    ax.text(20, y + 6, f"Totale: {len(smd)} componenti. Ordine consigliato: prima U2 (CP2102N, passo 0,5 mm) "
            "e gli altri integrati piccoli,", fontsize=8)
    ax.text(20, y + 11, "poi resistenze e condensatori per valore, per ultimi i più grandi (U1 ESP32, J3 USB-C), "
            "che altrimenti ingombrano la pinzetta.", fontsize=8)
    pdf.savefig(fig)
    plt.close(fig)


def main():
    edges, parts = load()
    with PdfPages(OUT) as pdf:
        page(pdf, edges, parts, 1, "nuki_carrier v0.7 - posizionamento SMD, scala 1:1",
             "Stampa al 100 % (\"dimensione effettiva\", non \"adatta alla pagina\") e controlla la barra da 50 mm.")
        page(pdf, edges, parts, 2, "nuki_carrier v0.7 - posizionamento SMD, scala 2:1 (solo lettura)",
             "Stessa vista ingrandita due volte, per leggere le etichette.")
        checklist(pdf, parts)
    print("->", os.path.relpath(OUT))


if __name__ == "__main__":
    main()
