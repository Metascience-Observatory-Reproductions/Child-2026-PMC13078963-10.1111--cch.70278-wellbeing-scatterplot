"""Regenerate the 60 plotted markers of Figure 6 with NumPy only and compare them with the figure.

    np.random.seed(42)
    x = np.random.normal(4.3, 0.4, 60)                 # Emotional well-being, stream positions 0-59
    y = 0.5 + 0.9 * x + np.random.normal(0, 0.15, 60)  # Academic well-being, stream positions 60-119
    y = max(y, 3.5)                                    # one marker sits on the axis floor (see README)

The published values are marker positions read off the axes of the article PDF, not printed digits,
so "reproduced" means within TOL axis units (about 0.17 pt horizontally and 0.08 pt vertically;
a marker is 4.7 pt wide; the gridlines themselves fit the axis to 0.0002). Writes compare.csv and
exits non-zero unless every claimed value is within TOL.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
POINTS = HERE / "Child-2026-PMC13078963-10.1111--cch.70278-wellbeing-scatterplot.csv"
TOL = 0.001     # axis units
FLOOR = 3.5  # lower bound of the y axis

rows = list(csv.DictReader(open(POINTS, encoding="utf-8")))
np.random.seed(42)
x_gen = np.random.normal(4.3, 0.4, 60)
y_gen = 0.5 + 0.9 * x_gen + np.random.normal(0, 0.15, 60)

out, ok_x, ok_y, held, bad = [], 0, 0, 0, []
for i, r in enumerate(rows):
    px, py = float(r["Emotional well-being"]), float(r["Academic well-being"])
    dx, dy = px - x_gen[i], py - y_gen[i]
    hold = bool(y_gen[i] < FLOOR and abs(py - FLOOR) <= TOL)     # generated below the axis floor, drawn on it
    ok_x += abs(dx) <= TOL
    ok_y += abs(dy) <= TOL
    held += hold
    if abs(dx) > TOL:
        bad.append(f"marker {i + 1} x: {dx:.4f}")
    if abs(dy) > TOL and not hold:
        bad.append(f"marker {i + 1} y: {dy:.4f}")
    fmt = lambda d: "0" if d == 0 else f"{d:.2e}"
    out.append({"marker": i + 1, "draw_order": r["draw_order"],
                "Emotional well-being_published": repr(px), "Emotional well-being_generated": repr(float(x_gen[i])),
                "Emotional well-being_diff": fmt(dx),
                "Academic well-being_published": repr(py), "Academic well-being_generated": repr(float(y_gen[i])),
                "Academic well-being_diff": fmt(dy), "Academic well-being_held_at_floor": int(hold)})
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

n = len(rows)
print(f"x (Emotional well-being): {ok_x} of {n} markers within {TOL} axis units of 4.3 + 0.4 z[0:60]")
print(f"y (Academic well-being): {ok_y} of {n} markers within {TOL} axis units of 0.5 + 0.9 x + 0.15 z[60:120]; "
      f"{held} more drawn on the axis floor {FLOOR} (generated {', '.join(f'{y_gen[i]:.4f}' for i in range(n) if out[i]['Academic well-being_held_at_floor'])})")
print(f"largest |published - generated|: x {max(abs(float(o['Emotional well-being_diff'])) for o in out):.2e}, "
      f"y {max(abs(float(o['Academic well-being_diff'])) for o in out if not o['Academic well-being_held_at_floor']):.2e}")
claimed, done = 2 * n - held, ok_x + ok_y
print(f"\n{done} of {claimed} claimed marker coordinates reproduced (x: {ok_x} of {n}, y: {ok_y} of {n - held}); "
      f"{held} y coordinate drawn on the axis floor is listed separately and not counted.")
for b in bad:
    print("NOT reproduced:", b)
sys.exit(0 if done == claimed and bad == [] else 1)
