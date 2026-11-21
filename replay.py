"""Regenerate the 50 plotted study-level values of Figure 4 (SROC plot) from MATLAB's rng(123); randn().

Paper: "Meta-analysis of the predictive value of critical care echocardiography for weaning outcomes
in patients with VA-ECMO-assisted cardiogenic shock", Niu and Feng, Frontiers in Medicine 13, 2026.
https://doi.org/10.3389/fmed.2026.1835564

The values are the positions of the 25 study dots of Figure 4 (14 blue dots labelled LVEF, 11 red dots
labelled LVOT-VTI), read from the vector graphics of the article PDF by extract_figure_points.py and
written to the CSV next to this script, in axis units (x = "1 - Specificity", y = "Sensitivity").
This script regenerates them with NumPy only:

    rng(123)                                    % MATLAB's Mersenne Twister, seed 123
    LVEF     : 1 - Specificity = 1 - (0.68 + 0.08 * randn(14,1))   draws  0-13
               Sensitivity     =      0.78 + 0.07 * randn(14,1)    draws 14-27
    LVOT-VTI : 1 - Specificity = 1 - (0.74 + 0.07 * randn(11,1))   draws 28-38
               Sensitivity     =      0.82 + 0.06 * randn(11,1)    draws 39-49

A dot position in a PDF has no printed digits: coordinates are stored as 32-bit floats and the axis
ticks themselves are placed to about 1e-4 pt. The comparison therefore uses a tolerance of
TOL = 1e-5 axis units (0.003 pt, under 0.05% of the 6.73 pt dot diameter) instead of a printed rounding
step. The means and SDs are not fitted here: they are the 2-decimal values to which a least-squares
fit of the dots comes within 2e-6.

MATLAB's randn is implemented here from its algorithm (Marsaglia-Tsang ziggurat on the Mersenne Twister
words, two 32-bit words per attempt); `octave replay.m` gives the same numbers in Octave.

Run:  python replay.py      (needs only numpy; writes compare.csv; exits non-zero on any mismatch)
"""

import csv
import glob
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = Path(glob.glob(str(HERE / "Frontiers-in-Medicine-2026-*-echo-weaning-sroc-dots.csv"))[0])
TOL = 1e-5            # axis units; see the docstring
SEED = 123
R_TAIL = 3.6541528853610088        # start of the ziggurat tail (Marsaglia & Tsang, 256 layers)


# ---------------------------------------------------------------- MATLAB randn, in NumPy ----
def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, seed):
    """n draws of MATLAB's randn after rng(seed).  Per draw: two 32-bit words a, b; layer = (b >> 24) + 1
    mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52 (53 bits, signed); accepted when below
    the layer's bound, else a wedge test with one 53-bit uniform (two words) or, in the base layer, the
    tail algorithm (two uniforms per try)."""
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out


# ---------------------------------------------------------------- the recipe -----------------
# series -> (n dots, (mean, sd) of specificity, (mean, sd) of sensitivity); draws are consecutive:
# specificity of LVEF, sensitivity of LVEF, specificity of LVOT-VTI, sensitivity of LVOT-VTI
RECIPE = {
    "LVEF": (14, (0.68, 0.08), (0.78, 0.07)),
    "LVOT-VTI": (11, (0.74, 0.07), (0.82, 0.06)),
}


def generate():
    """{series: (stream position of the first draw, 1-Specificity, Sensitivity)} for the whole recipe."""
    total = sum(2 * n for n, _, _ in RECIPE.values())
    z = matlab_randn(total, SEED)
    out, pos = {}, 0
    for series, (n, (m_sp, s_sp), (m_se, s_se)) in RECIPE.items():
        spec = m_sp + s_sp * z[pos:pos + n]
        sens = m_se + s_se * z[pos + n:pos + 2 * n]
        out[series] = (pos, 1.0 - spec, sens)
        pos += 2 * n
    return out


def main():
    gen = generate()
    rows = [r for r in csv.DictReader(open(DATA, encoding="utf-8")) if r["kind"] == "dot"]
    out, ok_x, ok_y, worst = [], 0, 0, 0.0
    for r in rows:
        series, i = r["series"], int(r["dot"]) - 1
        pos, gx, gy = gen[series]
        n = RECIPE[series][0]
        px, py = float(r["1 - Specificity"]), float(r["Sensitivity"])
        dx, dy = px - gx[i], py - gy[i]
        ok_x += abs(dx) <= TOL
        ok_y += abs(dy) <= TOL
        worst = max(worst, abs(dx), abs(dy))
        out.append({"series": series, "dot": i + 1, "draw_order": r["draw_order"],
                    "x_pt": r["x_pt"], "y_pt": r["y_pt"],
                    "x_stream_position": pos + i, "y_stream_position": pos + n + i,
                    "1 - Specificity_published": r["1 - Specificity"],
                    "1 - Specificity_generated": repr(float(gx[i])),
                    "1 - Specificity_diff": f"{dx:.2e}",
                    "Sensitivity_published": r["Sensitivity"],
                    "Sensitivity_generated": repr(float(gy[i])),
                    "Sensitivity_diff": f"{dy:.2e}"})
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    for series, (n, _, _) in RECIPE.items():
        sel = [o for o in out if o["series"] == series]
        a = sum(abs(float(o["1 - Specificity_diff"])) <= TOL for o in sel)
        b = sum(abs(float(o["Sensitivity_diff"])) <= TOL for o in sel)
        print(f"{series}: {a} of {n} 1 - Specificity and {b} of {n} Sensitivity values within {TOL} of the generated draws")
    n_all = 2 * len(rows)
    print(f"largest |published - generated| = {worst:.2e} axis units")
    print(f"\n{ok_x + ok_y} of {n_all} plotted Figure 4 values within {TOL} axis units of MATLAB rng({SEED}) randn() draws")
    sys.exit(0 if ok_x + ok_y == n_all else 1)


if __name__ == "__main__":
    main()
