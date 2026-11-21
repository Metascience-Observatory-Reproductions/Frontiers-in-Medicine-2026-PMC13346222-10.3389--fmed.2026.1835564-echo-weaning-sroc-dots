"""Read the plotted study dots of Figure 4 (page 10, SROC plot) out of the article PDF and convert
them to axis units.

Needs PyMuPDF (`pip install pymupdf`) and the article PDF saved as
sources/10.3389--fmed.2026.1835564.pdf (open access, not redistributed with this repository).
Writes the two CSV files that the other scripts read:

  axes.csv     the tick marks of both axes (PDF coordinate in pt, tick label)
  <name>.csv   one row per plotted dot (and the two summary squares): series, dot number, drawing order,
               PDF x and y (pt) and the value read off the axes (x = "1 - Specificity", y = "Sensitivity")

How it works: every study dot of the figure is a filled circle (four Bezier curves, 6.73 pt wide,
the colour of its series) drawn together with a black outline ring; its centre is the centre of its
bounding box. The axes are calibrated from the tick marks (short lines at the axis frame; the labels 0 ... 1 are
glyph outlines and are entered by hand): value = a + b * pt, fitted by least squares over the six ticks
of an axis (the largest tick residual is printed). Dots stay in the order in which the PDF draws
them. The two larger squares (series means, coloured like the dots) are exported as 'summary'.

Run:  python extract_figure_points.py
"""

import csv
import sys
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3389--fmed.2026.1835564.pdf"
OUT = HERE / "Frontiers-in-Medicine-2026-PMC13346222-10.3389--fmed.2026.1835564-echo-weaning-sroc-dots.csv"
AXES = HERE / "axes.csv"
PAGE = 10
SERIES = {(0.0, 0.367, 0.666): "LVEF", (0.858, 0.242, 0.21): "LVOT-VTI"}   # legend: blue / red lines


def key(rgb):
    return tuple(round(float(v), 3) for v in rgb)


def main():
    if not PDF.exists():
        sys.exit(f"missing {PDF}: save the open-access article PDF there first")
    page = fitz.open(str(PDF))[PAGE - 1]
    draws = [d for d in page.get_drawings(extended=True) if "rect" in d]

    # tick marks: two-point black strokes on the axis frame, 3.08 pt long
    xt, yt = [], []
    for d in draws:
        if d["type"] == "s" and d.get("color") == (0.0, 0.0, 0.0):
            for it in d["items"]:
                if it[0] != "l":
                    continue
                p, q = it[1], it[2]
                if abs(p.y - q.y) < 1e-6 and abs(abs(p.x - q.x) - 3.083) < 0.01 and abs(p.x - 159.1074) < 0.01:
                    yt.append(p.y)                      # tick on the left axis
                if abs(p.x - q.x) < 1e-6 and abs(abs(p.y - q.y) - 3.083) < 0.01 and abs(p.y - 340.6972) < 0.01:
                    xt.append(p.x)                      # tick on the bottom axis
    xt, yt = sorted(set(round(v, 4) for v in xt)), sorted(set(round(v, 4) for v in yt))
    assert len(xt) == 6 and len(yt) == 6, (xt, yt)
    # the tick labels are drawn as glyph outlines, not text, so they cannot be read from the PDF:
    # both axes run 0, 0.2, 0.4, 0.6, 0.8, 1 from the origin corner (as printed in the figure)
    xv = yv_up = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
    yv = yv_up[::-1]   # the y ticks are listed from the top of the page (y_pt ascending) down
    bx, ax = np.polyfit(xt, xv, 1)
    by, ay = np.polyfit(yt, yv, 1)
    print(f"x axis: value = {ax:.6f} + {bx:.8f} * x_pt, largest tick residual {np.abs(ax + bx * np.array(xt) - xv).max():.2e}")
    print(f"y axis: value = {ay:.6f} + {by:.8f} * y_pt, largest tick residual {np.abs(ay + by * np.array(yt) - yv).max():.2e}")

    rows, n = [], {}
    for order, d in enumerate(draws):
        r, ops = d["rect"], "".join(it[0] for it in d["items"])
        cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        if d["type"] == "f" and ops == "cccc" and abs(r.width - 6.733) < 0.01 and key(d["fill"]) in SERIES:
            s = SERIES[key(d["fill"])]
            n[s] = n.get(s, 0) + 1
            rows.append(("dot", s, n[s], order, cx, cy))
        elif d["type"] == "f" and ops == "re" and abs(r.width - 7.82) < 0.02 and key(d["fill"]) in SERIES:
            rows.append(("summary", SERIES[key(d["fill"])], 0, order, cx, cy))
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["figure", "kind", "series", "dot", "draw_order", "x_pt", "y_pt",
                    "1 - Specificity", "Sensitivity"])
        for kind, s, k, order, cx, cy in rows:
            w.writerow(["Figure 4", kind, s, k, order, repr(cx), repr(cy), repr(float(ax + bx * cx)), repr(float(ay + by * cy))])
    with open(AXES, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["axis", "tick_pt", "tick_label"])
        for p, v in zip(xt, xv):
            w.writerow(["x", p, f"{v:g}"])
        for p, v in zip(yt, yv):
            w.writerow(["y", p, f"{v:g}"])
    print(f"wrote {OUT.name}: dots per series {n}, {sum(r[0] == 'summary' for r in rows)} summary squares; wrote {AXES.name}")


if __name__ == "__main__":
    main()
