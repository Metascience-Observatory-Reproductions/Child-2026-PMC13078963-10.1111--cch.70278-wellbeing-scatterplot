"""Read the 60 plotted markers of Figure 6 (page 12) out of the article PDF, in axis units.

Needs PyMuPDF and the article PDF saved as sources/10.1111--cch.70278.pdf (open access, not
redistributed with this repository). Writes:

  axes.csv     the grid lines used to calibrate the axes (PDF coordinate and tick label)
  <name>.csv   one row per marker, in the order the PDF draws them: PDF x, y (pt) and the
               values read off the x axis (Emotional well-being) and y axis (Academic well-being)

How it works: each marker is a filled cross (a polygon of 8 line segments, 4.7 pt wide); its
centre is the centre of its bounding box. The gridlines are thin filled rectangles: vertical
ones at x = 3.7, 3.9, ..., 5.1 and horizontal ones at y = 5.1, 4.9, ..., 3.7 (the tick labels
are printed as outlines, so the label values are typed below from the picture). Each axis is
calibrated by a least-squares line through its gridline centres.

Run:  python extract_figure_points.py
"""
import csv
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1111--cch.70278.pdf"
OUT = HERE / "Child-2026-PMC13078963-10.1111--cch.70278-wellbeing-scatterplot.csv"
AXES = HERE / "axes.csv"
PAGE = 12
X_LABELS = [3.7, 3.9, 4.1, 4.3, 4.5, 4.7, 4.9, 5.1]   # vertical gridlines, left to right (3.5 is the axis line)
Y_LABELS = [5.1, 4.9, 4.7, 4.5, 4.3, 4.1, 3.9, 3.7]   # horizontal gridlines, top to bottom (3.5 is the axis line)


def main():
    page = fitz.open(str(PDF))[PAGE - 1]
    dots, vlines, hlines, order = [], [], [], 0
    for d in page.get_drawings(extended=True):
        if d.get("type") in ("clip", "group"):
            continue
        order += 1
        r, ops = d["rect"], "".join(i[0] for i in d["items"])
        if d["type"] == "f" and ops == "llllllll" and abs(r.width - 4.7) < 0.15 and abs(r.height - 4.7) < 0.15:
            dots.append((order, (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
        elif d["type"] == "f" and ops.startswith("rerere") and len(d["items"]) == 8:   # the 8 gridlines of one axis
            rects = [it[1] for it in d["items"]]
            if rects[0].width > rects[0].height:     # horizontal lines (wide, thin)
                hlines = sorted((a.y0 + a.y1) / 2 for a in rects)
            else:
                vlines = sorted((a.x0 + a.x1) / 2 for a in rects)
    assert len(dots) == 60 and len(vlines) == 8 and len(hlines) == 8, (len(dots), len(vlines), len(hlines))
    bx, ax = np.polyfit(vlines, X_LABELS, 1)              # value = ax + bx * x_pt
    by, ay = np.polyfit(hlines, Y_LABELS, 1)
    print(f"x axis: value = {ax:.5f} + {bx:.6f} * x_pt, largest gridline residual "
          f"{np.abs(ax + bx * np.array(vlines) - X_LABELS).max():.5f}")
    print(f"y axis: value = {ay:.5f} + {by:.6f} * y_pt, largest gridline residual "
          f"{np.abs(ay + by * np.array(hlines) - Y_LABELS).max():.5f}")
    with open(AXES, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["axis", "gridline_pt", "tick_label"])
        w.writerows([["x", f"{p:.3f}", f"{v:g}"] for p, v in zip(vlines, X_LABELS)])
        w.writerows([["y", f"{p:.3f}", f"{v:g}"] for p, v in zip(hlines, Y_LABELS)])
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["figure", "page", "marker", "draw_order", "x_pt", "y_pt",
                    "Emotional well-being", "Academic well-being"])
        for i, (o, x, y) in enumerate(dots, 1):
            w.writerow(["Figure 6", PAGE, i, o, f"{x:.3f}", f"{y:.3f}", f"{ax + bx * x:.5f}", f"{ay + by * y:.5f}"])
    print(f"wrote {OUT.name}: {len(dots)} markers; wrote {AXES.name}")


if __name__ == "__main__":
    main()
