# Reproducing data in "Youth Participation, Agency and Well‐Being in Hospital‐Linked Contexts: Evidence From the KIDS Programme" with a random number generator

**Summary**

- The 60 markers of Figure 6 (emotional well-being on the x axis, academic well-being on the y axis) are reproduced by NumPy's seeded normal generator: x equals `4.3 + 0.4 z` for the 60 standard normals `z` after `np.random.seed(42)`, and y equals `0.5 + 0.9 x + 0.15 z` for the next 60 normals. `python replay.py` reproduces 119 of 119 claimed coordinates (60 x, 59 y) to within 0.001 axis units; the largest difference is 0.0005.
- 60 markers are plotted against a stated sample of 50 adolescents, and the one y coordinate that does not follow the recipe is drawn exactly on the axis floor (3.5) where the recipe gives 3.356.
- The paper presents the points as questionnaire scores of real adolescents ("Data were collected from 50 adolescents"), and nowhere says they were simulated.
- The R² printed in the figure (0.8578) equals the R² of the generated values with that one y held at 3.5 (0.8578); the text twice reports r = 0.62 for the same two variables, whereas the plotted markers have r = 0.926.

## Paper

García Expósito L. "Youth Participation, Agency and Well‐Being in Hospital‐Linked Contexts: Evidence From the KIDS Programme". *Child* (NLM abbreviation: Child Care Health Dev) 2026; 52: e70278.
DOI: [10.1111/cch.70278](https://doi.org/10.1111/cch.70278) · Europe PMC: [PMC13078963](https://europepmc.org/article/PMC/PMC13078963)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Figure 6 (page 12) is an Excel-style scatterplot with a regression line and the label "R² = 0.8578". Its caption: "FIGURE 6 Scatterplot showing relationship between emotional and academic well‐being. Source: Author's own work." The paper says about the data:

- Abstract, Materials and Methods: "Data were collected from 50 adolescents across multiple countries who completed an adapted version of the Tiffany–Eckenrode Program Participation Scale (TEPPS) and open‐ended questions."
- 2.3 Instrument: "Well‐being indicators in this study therefore reflect programme‐related perceptions of emotional and academic benefit rather than independent clinical or psychosocial well‐being measures. The instrument consisted of 28 Likert‐type items rated on a 5‐point response scale."
- 3.4: "A strong positive correlation between emotional and academic well‐being was observed ( r = 0.62), indicating a substantial association between these two dimensions (Figure 6 )."
- Data Availability Statement: "The data that support the findings of this study are available from the corresponding author upon reasonable request. Due to ethical restrictions related to participant confidentiality, anonymised individual responses are not publicly available."

No sentence mentions simulated, synthetic, random or illustrative values for these points. The 60 markers are vector shapes in the article PDF; `extract_figure_points.py` reads their centres and converts them to axis units with the figure's gridlines (`Child-2026-PMC13078963-10.1111--cch.70278-wellbeing-scatterplot.csv`, `axes.csv`). There is no table or supplementary file with the individual scores.

## Finding

```python
import numpy as np

np.random.seed(42)
x = np.random.normal(4.3, 0.4, 60)                  # Emotional well-being, stream positions 0-59
y = 0.5 + 0.9 * x + np.random.normal(0, 0.15, 60)   # Academic well-being, stream positions 60-119
y = np.maximum(y, 3.5)                               # one value falls below the y axis floor
print(np.round(x[:3], 3), np.round(y[:3], 3), int((y == 3.5).sum()))
```

- x is 60 consecutive normal draws; y is the next 60 draws, scaled by 0.15 and added to `0.5 + 0.9 x`. The constants were not tuned: an unconstrained fit gives `4.29985 + 0.39999 z` and `0.5005 + 0.8999 x + 0.1501 z` (`checks.py`, item 3). Both use **unrounded** values: rounding x to two decimals breaks the match (difference 0.005, item 4).
- Draws 0-119 are all used, in order, one marker per draw, in the order the PDF draws the markers. Nothing after draw 119 is claimed.
- Marker 15 is the only marker whose y is not on the recipe: it is drawn at 3.4997, on the axis floor, and the recipe gives 3.3561. Taking the floor as a lower bound (`np.maximum(y, 3.5)`) reproduces it, but that is one marker, so it is listed separately and not counted as reproduced. With it, the R² of the generated values is 0.8578, the figure's label (item 7); without it, 0.8512.
- The paper does not state that these values were simulated.

**Tolerance.** The published values are marker positions, not printed digits. `replay.py` accepts 0.001 axis units (about 0.17 pt horizontally and 0.08 pt vertically; a marker is 4.7 pt wide); the gridlines fit the axis to 0.0002 (item 1), and the largest difference is 0.0005. The screen's own replay kit counts "0 of 59" because it compares at the 1e-8 precision of the stored PDF coordinate, which no rendered marker can meet (hence "0 of 59" in the Generator details table below; its map is in PDF points, `303.74 + 66.66 z`, the same series as `4.3 + 0.4 z`); the same x series fits at 0.0003. Among 2000 seeds and 241 start positions, only seed 42 at position 0 fits the x column (item 5).

`python replay.py` ends with:

```
119 of 119 claimed marker coordinates reproduced (x: 60 of 60, y: 59 of 59); 1 y coordinate drawn on the axis floor is listed separately and not counted.
```

## Published vs generated values

Published = read off the axes of the figure; generated = `4.3 + 0.4 z` and `0.5 + 0.9 x + 0.15 z`, unrounded in `compare.csv` (shown to three decimals). The diff column is in axis units; all 60 rows are in `compare.csv`.

<table>
<tr><th rowspan="2">marker</th><th colspan="2">Emotional well-being (x)</th><th colspan="3">Academic well-being (y)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>diff</th></tr>
<tr><td>1</td><td>4.498</td><td>4.499</td><td>4.477</td><td>4.477</td><td>-4.11e-04</td></tr>
<tr><td>2</td><td>4.245</td><td>4.245</td><td>4.292</td><td>4.292</td><td>-2.66e-04</td></tr>
<tr><td>3</td><td>4.559</td><td>4.559</td><td>4.437</td><td>4.437</td><td>-2.76e-05</td></tr>
<tr><td>15</td><td>3.610</td><td>3.610</td><td>3.500</td><td>3.356</td><td>held at 3.5</td></tr>
<tr><td>59</td><td>4.432</td><td>4.433</td><td>4.660</td><td>4.661</td><td>-3.48e-04</td></tr>
<tr><td>60</td><td>4.690</td><td>4.690</td><td>4.834</td><td>4.834</td><td>-3.06e-04</td></tr>
</table>

## Figure overlays

Red ring: published marker the generator reproduces; black `+`: the generated value; grey ring: not reproduced.

![Figure 6: 59 of 60 markers reproduced](overlays/figure_6_overlay.png)

Figure 6 of García Expósito 2026 (CC BY-NC 4.0), with markers added.

![Figure 6 close-up of the centre of the cloud](overlays/figure_6_zoom_cluster.png)

Close-up of Figure 6 of García Expósito 2026 (CC BY-NC 4.0), with markers added.

## Supporting observations

`python checks.py` prints all of these.

1. Axis calibration: 8 gridlines per axis, largest residual 0.00012 (x) and 0.00022 (y) axis units.
2. 60 distinct markers are plotted; the Methods, Table 1 ("Total 50") and Table 3 ("Valid N" 50) give n = 50.
3. Unconstrained fits: `4.29985 + 0.39999 z[0:60]` (largest residual 0.00015) and `0.5005 + 0.8999 x + 0.1501 z[60:120]` (59 markers, largest residual 0.00055).
4. Rounding x to 3 decimals still fits (largest difference 0.00064); 2 decimals does not (0.00502).
5. Seeds 0-1999 at start positions 0-240: one fit, seed 42 at 0.
6. Marker 15: drawn at (3.6100, 3.4997); recipe y 3.3561; the other 59 differ by at most 0.0005. No other generated y is below 3.5.
7. Correlation: plotted markers r = 0.9261 (r² = 0.8577, the 0.0001 gap is within the calibration); figure label R² = 0.8578; text r = 0.62 (r² = 0.3844), stated in 3.3 (with Figure 4) and 3.4 (with Figure 6). Generated values with y held at 3.5: r² = 0.8578.
8. Range: x 3.516-5.041, y 3.500-5.182; one marker has x above 5 and one has y above 5, on a scale the Methods call a "5‐point response scale". Plotted mean and SD: x 4.238 and 0.363, y 4.316 and 0.360 (Table 3, global scale: mean 4.28, SD 0.35, n = 50).
9. Two pairs of markers lie within 2.35 pt of each other on the page (markers 9 and 11, 0.42 pt apart; 2 and 43, 1.96 pt).

## Not explained

- Why 60 markers are plotted for 50 adolescents, and how a score above 5 arose from a 5-point scale.
- Whether the lower bound of 3.5 is a clip applied to the data or a choice made when plotting; only one marker is affected.
- Why the text reports r = 0.62 while the plotted markers (and the figure's R²) give r ≈ 0.93.
- Figures 1-5 were not read: the only vector marker runs found in the PDF are Figure 6's (60 markers) and 6 markers on page 11; pages 9 and 10 hold embedded images, which have no extractable dots. None of these was examined further.

## Open checks

- Compare with the authors' individual-level data, which the paper says is available on request.
- Check Figure 5's coefficients against Table 6 and the other figures' underlying values.
- Whether Figures 1 and 4 (box plots) were drawn from the same 60 rows.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF screen, 2026-11-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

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

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13078963.1/PMC13078963.1.pdf [page 12], x 'p12-fam0' | `np.random.seed(42)`, then `np.random.normal(303.74250379926474, 66.65848078742975, 60)` | — | 0–59 | 0 of 59 |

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
| `Child-2026-PMC13078963-10.1111--cch.70278-wellbeing-scatterplot.csv` | the 60 markers read from the PDF: PDF coordinates and values on both axes |
| `axes.csv` | gridlines used to calibrate the axes |
| `extract_figure_points.py` | reads the markers and gridlines from `sources/10.1111--cch.70278.pdf` (not committed) |
| `replay.py` | regenerates the values with NumPy and compares them; writes `compare.csv` |
| `compare.csv` | published, generated and diff for each marker |
| `checks.py` | the supporting observations |
| `make_overlays.py`, `overlays/` | the overlay figures |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the screen's automatically generated replay of the x block, at its own 1e-8 tolerance |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "The author has nothing to report."
