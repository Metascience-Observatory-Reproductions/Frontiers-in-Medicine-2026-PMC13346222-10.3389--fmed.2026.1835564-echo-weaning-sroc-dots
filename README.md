# Reproducing data in "Meta-analysis of the predictive value of critical care echocardiography for weaning outcomes in patients with VA-ECMO-assisted cardiogenic shock" with a random number generator

**Summary**

- The 25 study-level dots of **Figure 4** (SROC plot, page 10), 14 blue "LVEF" dots and 11 red "LVOT-VTI" dots, give 50 plotted values (x = "1 - Specificity", y = "Sensitivity"). All 50 equal the output of MATLAB's `rng(123); randn()`, drawn once in order (draws 0-49, no gaps), to within 1.6e-06 axis units.
- The recipe uses round constants: specificity 0.68 + 0.08 z and sensitivity 0.78 + 0.07 z (LVEF), specificity 0.74 + 0.07 z and sensitivity 0.82 + 0.06 z (LVOT-VTI). These means are the paper's pooled estimates in Table 2 and the Results text.
- The paper presents the figure as "SROC curves for LVEF and LVOT-VTI in predicting VA-ECMO weaning" and does not say that any plotted values were generated; MATLAB is not named in its Methods.
- The two squares drawn in the plot equal the means of the generated dots, and the two curves are exact logistic curves whose areas (0.726, 0.800) differ from the AUCs in the legend (0.79, 0.85); see Supporting observations.

## Paper

Miao Niu and Yongshun Feng, "Meta-analysis of the predictive value of critical care echocardiography for weaning outcomes in patients with VA-ECMO-assisted cardiogenic shock", *Frontiers in Medicine* 13 (2026), article 1835564.
DOI: [10.3389/fmed.2026.1835564](https://doi.org/10.3389/fmed.2026.1835564); Europe PMC: [PMC13346222](https://europepmc.org/article/PMC/PMC13346222). Licence: CC BY 4.0.

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Figure

Figure 4 shows two summary ROC curves (blue LVEF, red LVOT-VTI), two larger squares, and 25 small dots. The dots are not named in the caption or the legend. Their numbers equal the legend's "n = 14" and "n = 11" and the "Studies (n)" of Table 2 (14 and 11).

- Caption: "SROC curves for LVEF and LVOT-VTI in predicting VA-ECMO weaning." (Figure 4)
- Methods, Statistical analysis: "To compute for the outcomes of diagnostic accuracy, a bivariate random-effects model was applied to estimate the pooled sensitivity and specificity, and SROC curves were generated using the method of Reitsma (16)." and "All of these analyses were conducted using Review Manager 5.4, Stata 17.0, and R 4.3.0."
- Results: "Among the 37 studies that have been used in this systematic review, 18 have provided enough data regarding their diagnostic accuracy, such as sensitivity and specificity, to enable a random effects analysis."
- Data availability: "The original contributions presented in the study are included in the article/Supplementary material, further inquiries can be directed to the corresponding author."
- No sentence of the article mentions simulated, synthetic, illustrative or hypothetical values for this figure.

The dot positions are read from the vector graphics of the article PDF (`extract_figure_points.py`): each dot is a filled circle, the axes are calibrated from their six tick marks (the labels 0 to 1 are glyph outlines, so they are entered by hand as printed), and the result is in `Frontiers-in-Medicine-2026-PMC13346222-10.3389--fmed.2026.1835564-echo-weaning-sroc-dots.csv`. The PDF stores positions as 32-bit floats, so there are no printed digits; `replay.py` uses a tolerance of 1e-05 axis units (0.003 pt, under 0.05% of a dot's diameter). The screen's own kit counts "0 reproduced" because its tolerance is about 1e-8 pt; at 1e-05 axis units all 50 values reproduce.

## Finding

The generating program (MATLAB; `replay.m` runs the same recipe in Octave):

```matlab
rng(123);                                   % MATLAB's default generator type, seed 123
spec_lvef = 0.68 + 0.08*randn(14,1);        % draws 0-13
sens_lvef = 0.78 + 0.07*randn(14,1);        % draws 14-27
spec_vti  = 0.74 + 0.07*randn(11,1);        % draws 28-38
sens_vti  = 0.82 + 0.06*randn(11,1);        % draws 39-49
x_lvef = 1 - spec_lvef;  y_lvef = sens_lvef;   % blue dots: 1 - Specificity, Sensitivity
x_vti  = 1 - spec_vti;   y_vti  = sens_vti;    % red dots
disp([x_lvef y_lvef]); disp([x_vti y_vti]);
```

- Four blocks of normal draws, consecutive from the start of the stream: x of the 14 blue dots (draws 0-13), y of the blue dots (14-27), x of the 11 red dots (28-38), y of the red dots (39-49). The dots are taken in the order the PDF draws them (blue first), which is the stream order.
- Constants fitted by least squares to the dots come out as 0.32000 - 0.08000 z, 0.78000 + 0.07000 z, 0.26000 - 0.07000 z and 0.82000 + 0.06000 z, with residuals of 1e-06 or less (`checks.py`, 2). The x constants are 1 minus the specificity constants.
- The paper does not say the plotted values were simulated.
- Control: the same recipe with each of the 199 other seeds 0-199 misses by at least 0.146, and seed 123 shifted by 1-29 draws by at least 0.155 (`checks.py`, 3).

Run `python replay.py`; it prints, as its last line:

`50 of 50 plotted Figure 4 values within 1e-05 axis units of MATLAB rng(123) randn() draws`

(`octave --no-gui --quiet replay.m` prints the same line.)

## Published vs generated values

Published = position of the dot in the PDF, converted to axis units; generated = the recipe above. All 25 rows are in `compare.csv`.

<table>
<tr><th rowspan="2">series</th><th rowspan="2">dot</th><th rowspan="2">draws (x, y)</th><th colspan="3">1 - Specificity (x axis)</th><th colspan="3">Sensitivity (y axis)</th></tr>
<tr><th>published</th><th>generated</th><th>diff</th><th>published</th><th>generated</th><th>diff</th></tr>
<tr><td>LVEF</td><td>1</td><td>0, 14</td><td>0.2589</td><td>0.2589</td><td>1.24e-06</td><td>0.7556</td><td>0.7556</td><td>-4.80e-07</td></tr>
<tr><td>LVEF</td><td>2</td><td>1, 15</td><td>0.3684</td><td>0.3684</td><td>-3.78e-07</td><td>0.8392</td><td>0.8392</td><td>-4.04e-07</td></tr>
<tr><td>LVEF</td><td>3</td><td>2, 16</td><td>0.4028</td><td>0.4028</td><td>6.55e-07</td><td>0.7162</td><td>0.7162</td><td>-3.19e-07</td></tr>
<tr><td colspan="9" align="center">(dots 4 to 12: see compare.csv)</td></tr>
<tr><td>LVEF</td><td>13</td><td>12, 26</td><td>0.3307</td><td>0.3307</td><td>1.60e-06</td><td>0.7544</td><td>0.7544</td><td>-9.00e-08</td></tr>
<tr><td>LVEF</td><td>14</td><td>13, 27</td><td>0.4541</td><td>0.4541</td><td>7.87e-07</td><td>0.7392</td><td>0.7392</td><td>-1.46e-07</td></tr>
<tr><td>LVOT-VTI</td><td>1</td><td>28, 39</td><td>0.3559</td><td>0.3559</td><td>1.33e-06</td><td>0.8203</td><td>0.8203</td><td>-3.39e-07</td></tr>
<tr><td>LVOT-VTI</td><td>2</td><td>29, 40</td><td>0.2220</td><td>0.2220</td><td>-2.67e-07</td><td>0.8447</td><td>0.8447</td><td>-3.16e-07</td></tr>
<tr><td>LVOT-VTI</td><td>3</td><td>30, 41</td><td>0.3795</td><td>0.3795</td><td>6.22e-07</td><td>0.7648</td><td>0.7648</td><td>-2.05e-07</td></tr>
<tr><td colspan="9" align="center">(dots 4 to 9: see compare.csv)</td></tr>
<tr><td>LVOT-VTI</td><td>10</td><td>37, 48</td><td>0.1552</td><td>0.1552</td><td>8.53e-08</td><td>0.8233</td><td>0.8233</td><td>-2.57e-07</td></tr>
<tr><td>LVOT-VTI</td><td>11</td><td>38, 49</td><td>0.1628</td><td>0.1628</td><td>5.97e-07</td><td>0.8476</td><td>0.8476</td><td>-1.37e-07</td></tr>
</table>

## Figure overlays

Red ring: published point the generator reproduces; black `+`: the generated value; grey ring: published point not reproduced (none).

![Figure 4: 25 of 25 points reproduced](overlays/figure_4_overlay.png)

Figure 4 of Niu and Feng 2026 (CC BY 4.0), with markers added.

![Figure 4 close-up of the dots: 25 of 25 points reproduced](overlays/figure_4_zoom_dots.png)

Close-up of Figure 4 of Niu and Feng 2026 (CC BY 4.0), with markers added.

## Supporting observations

`python checks.py` prints these.

1. **The recipe's centres are the paper's pooled estimates.** The generator means (specificity 0.68, 0.74; sensitivity 0.78, 0.82) equal the pooled specificity and sensitivity of LVEF and LVOT-VTI in Table 2 and the Results text. The paper states them as pooled results of the bivariate model.
2. **The two squares are the means of the dots.** The LVEF square sits at (0.32287, 0.78467) and the mean of the 14 dots is (0.32287, 0.78467); LVOT-VTI: square (0.26752, 0.82884), mean of the 11 dots (0.26752, 0.82884). Differences are at most 2.2e-06. The Table 2 pooled points are (0.32, 0.78) and (0.26, 0.82), so the squares mark the sample means of the generated dots.
3. **The curves are exact logistic curves.** Read from the PDF, logit(sensitivity) = 1.45 + logit(1 - specificity) (blue) and 2.05 + logit(1 - specificity) (red), both with slope 1.0000, within 1e-05. The area under the plotted curves is 0.726 (blue) and 0.800 (red); the legend states AUC = 0.79 and 0.85. The curves' odds ratios, exp(1.45) = 4.26 and exp(2.05) = 7.77, differ from Table 2's DOR of 7.56 and 12.88. At the pooled 1 - specificity the blue curve is at 0.667 (pooled sensitivity 0.78) and the red at 0.732 (0.82), so the curves do not pass through the pooled points.
4. **Table 2 arithmetic is consistent with the rounded pooled values.** LR+ = 2.44 and 3.15, LR- = 0.32 and 0.24 are reproduced; DOR from the rounded values is 7.53 and 12.97 (table: 7.56, 12.88).
5. **Counts.** 25 dots (14 + 11) are plotted, while the Results text says 18 of 37 studies provided diagnostic data; Table 2's "Studies (n)" sum to 55 over seven parameters.
6. **Dependence.** The Results text reports "Spearman’s rho coefficient was 0.42, and p = 0.08" between sensitivity and false positive rate; for the plotted dots rho is -0.22 (LVEF, n = 14), -0.46 (LVOT-VTI, n = 11) and -0.36 (all 25).

## Not explained

- How a seeded MATLAB stream came to supply the dot positions of Figure 4, and whether the dots stand for actual study results. The paper names no MATLAB code, data table or per-study values; Table 3 lists the included studies without sensitivity or specificity.
- Whether the plotted curves, the legend's AUCs and the Table 2 values come from a different analysis than the dots (observation 3).
- Why 25 dots are plotted when 18 studies had diagnostic data (observation 5); a study could contribute to both parameters, which the paper does not state.
- Nothing after draw 49: the screen of the PDF (128 vector sequences) reported no other finding.

## Open checks

- Figure 7 (funnel plots, page 13) is a JPEG image in the PDF, so its 28 and 14 points were not tested.
- Supplementary File 1 is cited in the text, but this paper's folder holds no supplementary files; it was not examined.
- The markers of Figures 3, 5 and 6 were not searched separately for further stream blocks beyond the screen's own pass.
- No earlier version (preprint, thesis) by the authors was searched for or compared.
- The figure's fonts and colours were not traced to a plotting program.

## Status

- Found with `rngdetect` version 0.1.0 (PDF vector screen, 2026-11-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- `rng(123)` seeds MATLAB's Mersenne Twister (MT19937) with `init_genrand(123)`, the same state as NumPy's `RandomState(123)`. `randn` is a 256-layer ziggurat: each attempt takes two 32-bit words, and rare rejections take extra words; `replay.py` implements it and matches the MATLAB-exported draws of the screen's kit to 4e-15 over the 50 draws (`checks.py`, 10, once the kit is present).
- Octave's own `randn` is a different algorithm; `replay.m` loads the Mersenne Twister state of seed 123 (`mt19937_seed123_state.txt`) into `zig_randn_from_state.m`.
- The "values reproduced" column of the generated kit section below reads 0 because the kit compares PDF coordinates in points at a tolerance of about 1e-8 pt (float32 rounding), far below what a vector PDF position carries; `replay.py` above compares in axis units at 1e-05 and reproduces all 50.
- Running `rngdetect screen` on the axis-unit CSV finds the same four blocks, seed 123, draws 0, 14, 28 and 39 (`screen/`).

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13346222.1/PMC13346222.1.pdf [page 10], x 'p10-fam2' | `matlab:normal`, seed 123, value = `257.8543395240303 + -24.686533528750083 * draw` | — | 0–13 | 0 of 13 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13346222.1/PMC13346222.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 123, value = `145.59977288930025 + -17.508745772157702 * draw` | — | 14–27 | 0 of 14 |
| F1B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13346222.1/PMC13346222.1.pdf [page 10], x 'p10-fam2' | `matlab:normal`, seed 123, value = `239.33924720177527 + -21.60090963563864 * draw` | — | 28–38 | 0 of 9 |
| F1B4 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13346222.1/PMC13346222.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 123, value = `135.5947528621069 + -15.007497397869232 * draw` | — | 39–49 | 0 of 10 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `Frontiers-in-Medicine-2026-PMC13346222-10.3389--fmed.2026.1835564-echo-weaning-sroc-dots.csv` | the 25 dots and 2 squares of Figure 4: PDF coordinates and axis units |
| `axes.csv` | tick marks used to calibrate the axes |
| `extract_figure_points.py` | reads dots and ticks from `sources/10.3389--fmed.2026.1835564.pdf` (not committed) |
| `replay.py`, `compare.csv` | regenerates the 50 values with NumPy; published, generated, diff per value |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed123_state.txt` | the same recipe for MATLAB / GNU Octave |
| `checks.py` | the supporting observations |
| `make_overlays.py`, `overlays/` | the overlay figures |
| `screen/` | `rngdetect screen` output on the axis-unit CSV |
| `requirements.txt` | `numpy`, `pymupdf`, `matplotlib` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python make_overlays.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "The author(s) declared that financial support was not received for this work and/or its publication."
