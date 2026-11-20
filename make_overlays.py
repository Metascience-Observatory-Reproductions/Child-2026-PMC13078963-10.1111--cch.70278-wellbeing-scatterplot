"""Overlay the generated values on Figure 6 of the article PDF.

Left: the figure as published. Right: the same crop with
  - a red ring around every marker that replay.py reproduces (x and y),
  - a black + at each generated (x, y) position (the same axis calibration as the extraction),
  - a grey ring around a marker that is not fully reproduced (here: the one drawn on the axis floor),
  - labels with the stream positions and constants.

Writes overlays/figure_6_overlay.png and overlays/figure_6_zoom_cluster.png.
Needs PyMuPDF, NumPy and matplotlib; run replay.py first (it writes compare.csv).
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1111--cch.70278.pdf"
POINTS = HERE / "Child-2026-PMC13078963-10.1111--cch.70278-wellbeing-scatterplot.csv"
OUT = HERE / "overlays"
ZOOM = 6          # pixels per pt
TOL = 0.001       # same tolerance as replay.py
PAGE = 12

pts = list(csv.DictReader(open(POINTS)))
cmp_ = list(csv.DictReader(open(HERE / "compare.csv")))
ax_rows = list(csv.DictReader(open(HERE / "axes.csv")))


def calib(axis):
    p = np.array([float(r["gridline_pt"]) for r in ax_rows if r["axis"] == axis])
    v = np.array([float(r["tick_label"]) for r in ax_rows if r["axis"] == axis])
    b, a = np.polyfit(v, p, 1)       # pt = a + b * value
    return a, b


(ax0, bx), (ay0, by) = calib("x"), calib("y")
x_pt = np.array([float(r["x_pt"]) for r in pts])
y_pt = np.array([float(r["y_pt"]) for r in pts])
xg_pt = ax0 + bx * np.array([float(r["Emotional well-being_generated"]) for r in cmp_])
yg_pt = ay0 + by * np.array([float(r["Academic well-being_generated"]) for r in cmp_])
ok = np.array([abs(float(r["Emotional well-being_diff"])) <= TOL and
               (abs(float(r["Academic well-being_diff"])) <= TOL) for r in cmp_])
max_diff = max(max(abs(float(r["Emotional well-being_diff"])) for r in cmp_),
               max(abs(float(r["Academic well-being_diff"])) for r in cmp_ if r["Academic well-being_held_at_floor"] == "0"))


def render(page, clip):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def draw(ax, clip, img, rings=True, s_ring=60, s_plus=30):
    ax.imshow(img, extent=[clip.x0, clip.x1, clip.y1, clip.y0], interpolation="lanczos")
    ax.set_xlim(clip.x0, clip.x1)
    ax.set_ylim(clip.y1, clip.y0)
    ax.axis("off")


def main():
    OUT.mkdir(exist_ok=True)
    page = fitz.open(PDF)[PAGE - 1]
    clip = fitz.Rect(122, 30, 472, 224)          # plot area with axes, titles, tick labels
    img = render(page, clip)
    fig, axes = plt.subplots(1, 2, figsize=(14, 14 * clip.height / clip.width / 2 + 1.0), dpi=150)
    for a in axes:
        draw(a, clip, img)
    axes[0].set_title("Figure 6 as published", fontsize=11)
    axes[1].set_title(f"Figure 6: {int(ok.sum())} of {len(ok)} markers reproduced by NumPy seed 42 normals", fontsize=11)
    a = axes[1]
    a.scatter(x_pt[~ok], y_pt[~ok], s=70, facecolors="none", edgecolors="0.45", linewidths=1.0)
    a.scatter(x_pt[ok], y_pt[ok], s=70, facecolors="none", edgecolors="#d62728", linewidths=1.0)
    a.scatter(xg_pt, yg_pt, s=26, marker="+", color="black", linewidths=0.8, zorder=5)
    for i in np.where(~ok)[0]:
        a.annotate("marker %d: generated y %.3f\n(below the axis floor 3.5; drawn at 3.5)" %
                   (i + 1, float(cmp_[i]["Academic well-being_generated"])),
                   (x_pt[i], y_pt[i]), xytext=(x_pt[i] + 28, y_pt[i] + 14), fontsize=5.5, color="0.25",
                   arrowprops=dict(arrowstyle="-", color="0.45", lw=0.5),
                   bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="0.5", lw=0.4, alpha=0.9))
    a.text(436, 178, "x: draws 0-59, 4.3 + 0.4 z\ny: draws 60-119, 0.5 + 0.9 x + 0.15 z",
           fontsize=6, color="#d62728", va="bottom", ha="right",
           bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#d62728", lw=0.4, alpha=0.9))
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec="#d62728", label="published marker, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.45", label="published marker, not reproduced"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8, frameon=False)
    fig.text(0.5, 0.075, f"largest |published - generated| in this figure: {max_diff:.4f} axis units "
             "(excluding the marker drawn at the axis floor)", ha="center", fontsize=7.5, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.13, wspace=0.03)
    fig.savefig(OUT / "figure_6_overlay.png")
    plt.close(fig)

    # close-up of the densest part of the cloud
    cx, cy = 303.0, 112.0
    zc = fitz.Rect(cx - 30, cy - 22, cx + 30, cy + 22)
    zimg = render(page, zc)
    fz, az = plt.subplots(figsize=(6, 6 * zc.height / zc.width + 0.6), dpi=200)
    draw(az, zc, zimg)
    inside = (x_pt > zc.x0) & (x_pt < zc.x1) & (y_pt > zc.y0) & (y_pt < zc.y1)
    az.scatter(x_pt[inside & ok], y_pt[inside & ok], s=170, facecolors="none", edgecolors="#d62728", linewidths=0.8)
    az.scatter(xg_pt[inside], yg_pt[inside], s=70, marker="+", color="black", linewidths=0.8, zorder=5)
    az.set_title("Figure 6, close-up: red ring = published marker, black + = generated value", fontsize=7)
    fz.tight_layout()
    fz.savefig(OUT / "figure_6_zoom_cluster.png")
    plt.close(fz)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
