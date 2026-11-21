"""Consistency checks on the Figure 4 values that need no random-number generator (apart from checks 3 and 4,
which re-run the recipe of replay.py as controls).

    python checks.py        (needs numpy; check 7 also needs pymupdf and sources/10.3389--fmed.2026.1835564.pdf)

Numbers quoted from the paper (Results, "Diagnostic accuracy of critical care echocardiographic parameters for
predicting successful weaning", and Table 2) are typed in below.
"""

import csv
import glob
import math
from pathlib import Path

import numpy as np

import replay

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(replay.DATA, encoding="utf-8")))
dots = [r for r in rows if r["kind"] == "dot"]
sq = {r["series"]: r for r in rows if r["kind"] == "summary"}


def col(series, key):
    return np.array([float(r[key]) for r in dots if r["series"] == series])


X = {s: col(s, "1 - Specificity") for s in ("LVEF", "LVOT-VTI")}
Y = {s: col(s, "Sensitivity") for s in ("LVEF", "LVOT-VTI")}
print("1. Axis calibration (axes.csv): the six ticks of each axis are evenly spaced")
ax = list(csv.DictReader(open(HERE / "axes.csv")))
for a in "xy":
    t = np.array([float(r["tick_pt"]) for r in ax if r["axis"] == a])
    print(f"   {a} axis: tick spacing {np.diff(t).min():.4f} to {np.diff(t).max():.4f} pt, "
          f"scale {1 / abs(np.polyfit(t, [0, .2, .4, .6, .8, 1] if a == 'x' else [1, .8, .6, .4, .2, 0], 1)[0]):.3f} pt per axis unit")

print("\n2. Least-squares fit of each block of dots to the stream (a + b*z)")
z = replay.matlab_randn(50, 123)
pos = 0
for s, (n, (msp, ssp), (mse, sse)) in replay.RECIPE.items():
    for name, v, sl in (("1 - Specificity", X[s], slice(pos, pos + n)), ("Sensitivity", Y[s], slice(pos + n, pos + 2 * n))):
        b, a = np.polyfit(z[sl], v, 1)
        print(f"   {s:9s} {name:16s} draws {sl.start:2d}-{sl.stop - 1:2d}: fitted {a:.5f} {b:+.5f} * z; "
              f"largest residual {np.abs(a + b * z[sl] - v).max():.1e}")
    pos += 2 * n

print("\n3. Control: the same recipe with other seeds (MATLAB randn) and other stream offsets, largest |published - generated|")
x_pub = np.concatenate([X["LVEF"], Y["LVEF"], X["LVOT-VTI"], Y["LVOT-VTI"]])
def worst(zz):
    g = np.concatenate([1 - (0.68 + 0.08 * zz[0:14]), 0.78 + 0.07 * zz[14:28], 1 - (0.74 + 0.07 * zz[28:39]),
                        0.82 + 0.06 * zz[39:50]])
    return np.abs(g - x_pub).max()
res = {s: worst(replay.matlab_randn(50, s)) for s in range(0, 200)}
others = {s: v for s, v in res.items() if s != 123}
print(f"   seed 123: {res[123]:.1e}; the other 199 seeds 0-199: smallest {min(others.values()):.3f}")
zz = replay.matlab_randn(80, 123)
off = {o: worst(zz[o:o + 50]) for o in range(0, 30) if o != 0}
print(f"   seed 123 shifted by 1-29 draws: smallest {min(off.values()):.3f}")

print("\n4. Generator centres versus the paper's pooled estimates (Table 2 and Results text)")
table2 = {"LVEF": (0.78, 0.68, 2.44, 0.32, 7.56), "LVOT-VTI": (0.82, 0.74, 3.15, 0.24, 12.88)}
for s, (n, (msp, ssp), (mse, sse)) in replay.RECIPE.items():
    se, sp = table2[s][:2]
    print(f"   {s}: generator mean sensitivity {mse} / specificity {msp}; Table 2 pooled sensitivity {se} / specificity {sp}"
          f" -> {'equal' if (mse, msp) == (se, sp) else 'different'}")

print("\n5. Table 2 arithmetic from the rounded pooled values (LR+ = se/(1-sp), LR- = (1-se)/sp, DOR = LR+/LR-)")
for s, (se, sp, lrp, lrn, dor) in table2.items():
    print(f"   {s}: LR+ {se / (1 - sp):.2f} (table {lrp}), LR- {(1 - se) / sp:.2f} (table {lrn}), "
          f"DOR {(se / (1 - sp)) / ((1 - se) / sp):.2f} (table {dor})")

print("\n6. The two larger squares of the plot (series summaries) versus the means of the dots")
for s in X:
    sx, sy = float(sq[s]["1 - Specificity"]), float(sq[s]["Sensitivity"])
    print(f"   {s}: square at ({sx:.5f}, {sy:.5f}); mean of the published dots ({X[s].mean():.5f}, {Y[s].mean():.5f}); "
          f"difference ({sx - X[s].mean():+.1e}, {sy - Y[s].mean():+.1e})")
    print(f"      Table 2 pooled point (1 - specificity, sensitivity): ({1 - table2[s][1]:.2f}, {table2[s][0]:.2f})")

print("\n7. The two plotted curves (Reitsma SROC curves according to Methods) read from the PDF")
pdf = HERE / "sources" / "10.3389--fmed.2026.1835564.pdf"
if pdf.exists():
    import fitz
    page = fitz.open(str(pdf))[9]
    tx = [float(r["tick_pt"]) for r in ax if r["axis"] == "x"]
    ty = [float(r["tick_pt"]) for r in ax if r["axis"] == "y"]
    bx, ax0 = np.polyfit(tx, [0, .2, .4, .6, .8, 1], 1)
    by, ay0 = np.polyfit(ty, [1, .8, .6, .4, .2, 0], 1)
    names = {(0.0, 0.367): "LVEF (blue)", (0.858, 0.242): "LVOT-VTI (red)"}
    legend_auc = {"LVEF (blue)": 0.79, "LVOT-VTI (red)": 0.85}
    for d in page.get_drawings(extended=True):
        if "rect" in d and d["type"] == "s" and len(d["items"]) > 150 and d.get("color") and \
                tuple(round(c, 3) for c in d["color"][:2]) in names:
            nm = names[tuple(round(c, 3) for c in d["color"][:2])]
            pts = np.array([(it[1].x, it[1].y) for it in d["items"]] + [(d["items"][-1][2].x, d["items"][-1][2].y)])
            cx, cy = ax0 + bx * pts[:, 0], ay0 + by * pts[:, 1]
            m = (cx > 0.005) & (cx < 0.995) & (cy > 0.001) & (cy < 0.999)
            lx, ly = np.log(cx[m] / (1 - cx[m])), np.log(cy[m] / (1 - cy[m]))
            sl, ic = np.polyfit(lx, ly, 1)
            c = round(ic, 2)
            fcur = lambda t: np.exp(c) * t / (1 - t + np.exp(c) * t)
            xs = np.linspace(0, 1, 100001)
            yy = fcur(xs)
            auc = float((0.5 * (yy[1:] + yy[:-1]) * np.diff(xs)).sum())
            print(f"   {nm}: logit(sensitivity) = {ic:.4f} + {sl:.4f} * logit(1 - specificity) over {m.sum()} points; "
                  f"with intercept {c} the largest deviation is {np.abs(fcur(cx[m]) - cy[m]).max():.1e}")
            print(f"      area under that curve {auc:.3f} (legend: AUC = {legend_auc[nm]}); odds ratio of the curve exp({c}) = "
                  f"{math.exp(c):.2f} (Table 2 DOR {table2[nm.split()[0]][4]}); curve height at the Table 2 pooled "
                  f"1 - specificity {1 - table2[nm.split()[0]][1]:.2f}: {fcur(1 - table2[nm.split()[0]][1]):.3f} (pooled sensitivity {table2[nm.split()[0]][0]})")
else:
    print("   skipped: sources/10.3389--fmed.2026.1835564.pdf not found")

print("\n8. Counts")
n_dots = len(dots)
print(f"   dots plotted: {len(X['LVEF'])} LVEF + {len(X['LVOT-VTI'])} LVOT-VTI = {n_dots}; "
      "Results text: 18 of the 37 included studies provided diagnostic accuracy data")
print(f"   Table 2 'Studies (n)' summed over its 7 parameters: {14 + 11 + 8 + 7 + 6 + 5 + 4}")

print("\n9. Dependence between sensitivity and 1 - specificity across the dots (Spearman rho, no ties)")
def rank(v):
    r = np.empty(len(v)); r[np.argsort(v)] = np.arange(len(v)); return r
for s in X:
    print(f"   {s}: rho = {np.corrcoef(rank(X[s]), rank(Y[s]))[0, 1]:+.2f} (n = {len(X[s])})")
xa, ya = np.concatenate(list(X.values())), np.concatenate(list(Y.values()))
print(f"   all {len(xa)} dots: rho = {np.corrcoef(rank(xa), rank(ya))[0, 1]:+.2f}; Results text: rho = 0.42, and p = 0.08 (n not stated)")

kit = sorted(glob.glob(str(HERE / "rngdetect_replay_kit" / "matlab_matlab_normal_seed123_*.txt")))
if kit:
    k = np.concatenate([np.loadtxt(f) for f in sorted(kit, key=lambda p: int(Path(p).stem.split("_")[-1].split("-")[0]))])
    print(f"\n10. replay.py's randn(50) against {len(kit)} draw files exported from MATLAB (rngdetect_replay_kit/): "
          f"largest difference {np.abs(z - k).max():.1e}")
