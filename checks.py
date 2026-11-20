"""Consistency checks on the Figure 6 markers that need no knowledge of the generator's code beyond
NumPy's seeded normal stream. Run after extract_figure_points.py (or with the committed CSV)."""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "Child-2026-PMC13078963-10.1111--cch.70278-wellbeing-scatterplot.csv")))
X = np.array([float(r["Emotional well-being"]) for r in rows])
Y = np.array([float(r["Academic well-being"]) for r in rows])
x_pt = np.array([float(r["x_pt"]) for r in rows])
y_pt = np.array([float(r["y_pt"]) for r in rows])
z = np.random.RandomState(42).standard_normal(400)

print("1. Axis calibration (axes.csv)")
ax = list(csv.DictReader(open(HERE / "axes.csv")))
for a in "xy":
    p = np.array([float(r["gridline_pt"]) for r in ax if r["axis"] == a])
    v = np.array([float(r["tick_label"]) for r in ax if r["axis"] == a])
    b1, b0 = np.polyfit(p, v, 1)
    print(f"   {a} axis: {len(p)} gridlines, one grid step = {abs(0.2 / b1):.2f} pt, largest residual "
          f"{np.abs(b0 + b1 * p - v).max():.5f} axis units")

print("2. Number of plotted markers")
print(f"   {len(X)} markers in Figure 6; {len(set(zip(np.round(X, 3), np.round(Y, 3))))} distinct positions; "
      f"the Methods and Tables 1-3 give n = 50")

print("3. Unconstrained fit of the markers to the seed-42 stream")
b, a = np.polyfit(z[:60], X, 1)
print(f"   x = {a:.5f} + {b:.5f} z[0:60]  (largest residual {np.abs(a + b * z[:60] - X).max():.5f})")
A = np.c_[np.ones(60), X, z[60:120]]
keep = np.abs(Y - (0.5 + 0.9 * X + 0.15 * z[60:120])) < 0.01          # all but the floor marker
c = np.linalg.lstsq(A[keep], Y[keep], rcond=None)[0]
print(f"   y = {c[0]:.4f} + {c[1]:.4f} x + {c[2]:.4f} z[60:120]  (59 markers, largest residual "
      f"{np.abs(A[keep] @ c - Y[keep]).max():.5f})")

print("4. Rounding: the generated values are not rounded")
xg = 4.3 + 0.4 * z[:60]
yg = 0.5 + 0.9 * xg + 0.15 * z[60:120]
for d in (3, 2):
    print(f"   x rounded to {d} decimals: largest difference to the marker {np.abs(np.round(xg, d) - X).max():.5f}"
          f"{' (> tolerance 0.001)' if np.abs(np.round(xg, d) - X).max() > 0.001 else ''}")

print("5. Search for other start positions and seeds (x column, affine fit within 0.001)")
hits = 0
for s in range(0, 2000):
    zz = np.random.RandomState(s).standard_normal(300)
    for k in range(0, 241):
        if s == 42 and k > 240:
            continue
        w = zz[k:k + 60]
        b, a = np.polyfit(w, X, 1)
        if np.abs(a + b * w - X).max() < 0.001:
            hits += 1
            print(f"   seed {s}, start {k}: {a:.4f} + {b:.4f} z")
print(f"   {hits} fit(s) among 2000 seeds x 241 start positions")

print("6. Marker that is not on the y recipe")
i = int(np.argmax(np.abs(Y - yg)))
print(f"   marker {i + 1}: drawn at ({X[i]:.4f}, {Y[i]:.4f}); the recipe gives y = {yg[i]:.4f}, i.e. "
      f"{3.5 - yg[i]:.4f} below the y axis floor of 3.5; the other 59 differ by at most "
      f"{np.abs(np.delete(Y - yg, i)).max():.5f}")
print(f"   no generated y is below 3.5 except that one: {int((yg < 3.5).sum())} below, "
      f"{int((yg > 5).sum())} above 5 (largest {yg.max():.4f})")

print("7. Correlation: the figure against the text")
r_plot = np.corrcoef(X, Y)[0, 1]
yc = np.maximum(yg, 3.5)
print(f"   plotted markers: r = {r_plot:.4f}, r^2 = {r_plot ** 2:.4f}; label in the figure: R^2 = 0.8578; "
      f"text (Results 3.3 and 3.4): r = 0.62 (r^2 = {0.62 ** 2:.4f})")
print(f"   generated values with y held at 3.5: r^2 = {np.corrcoef(xg, yc)[0, 1] ** 2:.4f}; unheld: "
      f"{np.corrcoef(xg, yg)[0, 1] ** 2:.4f}")

print("8. Range and summaries of the plotted markers (Table 3: global scale mean 4.28, SD 0.35, n = 50)")
print(f"   x: min {X.min():.3f}, max {X.max():.3f}, mean {X.mean():.3f}, SD {X.std(ddof=1):.3f}; "
      f"y: min {Y.min():.3f}, max {Y.max():.3f}, mean {Y.mean():.3f}, SD {Y.std(ddof=1):.3f}")
print(f"   markers with y above 5 (the 5-point scale maximum): {int((Y > 5).sum())}; x above 5: {int((X > 5).sum())}")

print("9. Markers that coincide on the page")
d = np.hypot(x_pt[:, None] - x_pt[None], y_pt[:, None] - y_pt[None]) + np.eye(60) * 99
pairs = [(i + 1, j + 1, d[i, j]) for i in range(60) for j in range(i + 1, 60) if d[i, j] < 2.35]
print(f"   {len(pairs)} pair(s) closer than half a marker width (2.35 pt): "
      + ", ".join(f"{i} & {j} ({v:.2f} pt)" for i, j, v in pairs))
