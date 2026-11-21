"""Overlay the generated values on Figure 4 (page 10) of the article PDF.

Left, the figure as published; right, the same figure with
  - a red ring around every study dot that replay.py reproduces (both coordinates within TOL),
  - a black + at the generated position (1 - Specificity and Sensitivity of replay.py, converted to PDF
    coordinates with the axis calibration of axes.csv),
  - a grey ring around every extracted dot that is not reproduced (none),
  - each reproduced series labelled with its stream positions and constants.

Writes overlays/figure_4_overlay.png and a close-up, overlays/figure_4_zoom_dots.png.
Needs PyMuPDF, NumPy and matplotlib. Run replay.py first: it writes compare.csv.
"""
import csv
import glob
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np
from matplotlib.lines import Line2D

import replay

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3389--fmed.2026.1835564.pdf"
OUT = HERE / "overlays"
ZOOM = 6  # render scale (pixels per pt)
TOL = replay.TOL
LABELS = {
    "LVEF": "LVEF (blue), 14 dots\ndraws 0-27:\n1-Spec = 1 - (0.68 + 0.08 z)\nSens = 0.78 + 0.07 z",
    "LVOT-VTI": "LVOT-VTI (red), 11 dots\ndraws 28-49:\n1-Spec = 1 - (0.74 + 0.07 z)\nSens = 0.82 + 0.06 z",
}
LABEL_AT = {"LVEF": (352, 215), "LVOT-VTI": (352, 262)}   # empty part of the plot, below the diagonal
LABEL_COLOUR = {"LVEF": "#005aa8", "LVOT-VTI": "#c0392b"}


def render(page, clip):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def main():
    OUT.mkdir(exist_ok=True)
    ax = list(csv.DictReader(open(HERE / "axes.csv")))
    tx = [float(r["tick_pt"]) for r in ax if r["axis"] == "x"]
    ty = [float(r["tick_pt"]) for r in ax if r["axis"] == "y"]
    # value -> pt:  pt = a + b * value   (same ticks as the extraction)
    bx, ax0 = np.polyfit([float(r["tick_label"]) for r in ax if r["axis"] == "x"], tx, 1)
    by, ay0 = np.polyfit([float(r["tick_label"]) for r in ax if r["axis"] == "y"], ty, 1)

    gen = {(r["series"], int(r["dot"])): r for r in csv.DictReader(open(HERE / "compare.csv"))}
    pts = []
    for r in csv.DictReader(open(replay.DATA)):
        if r["kind"] != "dot":
            continue
        g = gen[(r["series"], int(r["dot"]))]
        ok = abs(float(g["1 - Specificity_diff"])) <= TOL and abs(float(g["Sensitivity_diff"])) <= TOL
        pts.append({"series": r["series"], "x": float(r["x_pt"]), "y": float(r["y_pt"]), "ok": ok,
                    "gx": ax0 + bx * float(g["1 - Specificity_generated"]),
                    "gy": ay0 + by * float(g["Sensitivity_generated"]),
                    "diff": max(abs(float(g["1 - Specificity_diff"])), abs(float(g["Sensitivity_diff"])))})
    good = [p for p in pts if p["ok"]]
    other = [p for p in pts if not p["ok"]]
    page = fitz.open(PDF)[9]

    def two_panel(clip, title, name, s_ring, s_plus, labels, figsize, bottom=0.1):
        img = render(page, clip)
        fig, axes = plt.subplots(1, 2, figsize=figsize, dpi=110)
        for a in axes:
            a.imshow(img, extent=[clip.x0, clip.x1, clip.y1, clip.y0], interpolation="lanczos")
            a.set_xlim(clip.x0, clip.x1)
            a.set_ylim(clip.y1, clip.y0)
            a.axis("off")
        axes[0].set_title("Figure 4 as published", fontsize=11)
        axes[1].set_title(title, fontsize=10)
        a = axes[1]
        if other:
            a.scatter([p["x"] for p in other], [p["y"] for p in other], s=s_ring, facecolors="none",
                      edgecolors="0.55", linewidths=0.9)
        a.scatter([p["x"] for p in good], [p["y"] for p in good], s=s_ring, facecolors="none",
                  edgecolors="#d62728", linewidths=0.9)
        a.scatter([p["gx"] for p in good], [p["gy"] for p in good], s=s_plus, marker="+", color="black", linewidths=0.8)
        if labels:
            for s, text in LABELS.items():
                sel = [p for p in good if p["series"] == s]
                a.text(*LABEL_AT[s], text, ha="left", va="center", fontsize=7, color=LABEL_COLOUR[s],
                       bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=LABEL_COLOUR[s], lw=0.6))
        handles = [
            Line2D([], [], ls="", marker="o", mfc="none", mec="#d62728", label="published dot, reproduced"),
            Line2D([], [], ls="", marker="+", color="black", label="generated value"),
            Line2D([], [], ls="", marker="o", mfc="none", mec="0.55", label="published dot, not reproduced"),
        ]
        fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8, frameon=False, bbox_to_anchor=(0.5, 0.0))
        worst_axis = max(p["diff"] for p in good)
        fig.text(0.5, bottom * 0.52, f"largest |published - generated| in this figure: {worst_axis:.1e} axis units "
                 f"(= {worst_axis * 308.6:.4f} pt)", ha="center", fontsize=7.5, color="0.3")
        fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=bottom, wspace=0.03)
        fig.savefig(OUT / name)
        plt.close(fig)

    n_ok = len(good)
    clip = fitz.Rect(100, 68, 485, 388)       # the plot with its title, axis labels and legend
    two_panel(clip, f"Figure 4: {n_ok} of {len(pts)} dots reproduced by MATLAB rng(123); randn()",
              "figure_4_overlay.png", 110, 45, True, (14, 6.9), 0.13)
    zc = fitz.Rect(196, 98, 312, 172)         # the dot cloud
    two_panel(zc, f"close-up: {n_ok} of {len(pts)} dots", "figure_4_zoom_dots.png", 440, 150, False, (11, 5.2), 0.2)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
