"""Overlay the generated values on Fig. 5j of the article PDF.

Left: the figure as published. Right: the same crop with
  - every published point that replay.py reproduces circled in red,
  - the generated value (477.0991 + 2.44158 z, MATLAB rng('default'); randn) drawn as a black
    cross at the point's own x position and the y position of the generated value,
  - the other extracted points of the figure (not reproduced) circled in grey,
  - the reproduced run labelled with its stream positions and constants.
Also writes a close-up of Cluster A, where the points are too dense to see the crosses.

Marker k of the CSV is the k-th small circle of page 6 (see extract_markers.py).  The circle's
start point is the middle of its right edge, so its centre is 0.1975 pt to the left of the CSV x.
The generated value is a y in PDF points from the bottom of the page (replay.py: A + B z), so on
the page (y down) it sits at page_height - generated.

Writes overlays/figure_5_overlay.png and overlays/figure_5_zoom_cluster_a.png.
Needs PyMuPDF, NumPy and matplotlib.  Run replay.py first (it writes compare.csv and not_reproduced.csv).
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
PDF = HERE / "sources" / "10.1038--s42003-024-06489-8.pdf"
POINTS = HERE / "Communications-Biology-2024-PMC11227549-10.1038--s42003-024-06489-8-fig5j-cluster-scatter.csv"
OUT = HERE / "overlays"
PAGE = 5                         # page 6 (0-based index)
PAGE_HEIGHT = 790.866            # as in extract_markers.py
HALF_WIDTH = 0.1975              # half the width of a point's circle (0.395 pt)
ZOOM = 6                         # render scale (pixels per pt)
RED = "#d62728"
LABEL = "draws 740-841 of MATLAB randn\n477.0991 + 2.44158 z"
TITLE = "Figure 5j: {n} of {m} extracted points reproduced by MATLAB rng('default'); randn()"


def render(page, clip, zoom):
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def main():
    OUT.mkdir(exist_ok=True)
    pts = {int(r["marker"]): (float(r["x_pdf_pt"]), float(r["y_pdf_pt"]))
           for r in csv.DictReader(open(POINTS))}
    repro = {int(r["marker"]): r for r in csv.DictReader(open(HERE / "compare.csv"))}
    page = fitz.open(PDF)[PAGE]

    # check the CSV against the circles drawn on the page
    circles = [d for d in page.get_drawings()
               if d["type"] == "fs" and abs(d["rect"].width - 0.395) < 0.01 and abs(d["rect"].height - 0.486) < 0.01]
    for k, (x, y) in pts.items():
        p = circles[k]["items"][0][1]
        assert abs(p.x - x) < 0.002 and abs(PAGE_HEIGHT - p.y - y) < 0.002, f"marker {k} differs from the PDF"

    # page positions (pt, y down) of the published points and of the generated values
    pub = {k: (x - HALF_WIDTH, PAGE_HEIGHT - y) for k, (x, y) in pts.items()}
    gen = {k: (pub[k][0], PAGE_HEIGHT - float(r["generated"])) for k, r in repro.items()}
    ok = sorted(repro)
    other = sorted(set(pts) - set(repro))
    max_diff = max(abs(float(r["published"]) - float(r["generated"])) for r in repro.values())

    xy = lambda d, ks: ([d[k][0] for k in ks], [d[k][1] for k in ks])
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec=RED, label="published point, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.5", label="extracted point, not reproduced"),
    ]

    # ---- whole panel j (crop: axes, tick labels, cluster labels, legend and the bar chart)
    clip = fitz.Rect(56, 265, 200, 382)
    img = render(page, clip, ZOOM)
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]
    w_in = 5.6
    h_in = w_in * clip.height / clip.width + 0.95
    fig, axes = plt.subplots(1, 2, figsize=(2 * w_in, h_in), dpi=150)
    for ax in axes:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axes[0].set_title("Figure 5j as published", fontsize=11)
    axes[1].set_title(TITLE.format(n=len(ok), m=len(pts)), fontsize=9)
    ax = axes[1]
    ax.scatter(*xy(pub, other), s=34, facecolors="none", edgecolors="0.45", linewidths=0.7)
    ax.scatter(*xy(pub, ok), s=34, facecolors="none", edgecolors=RED, linewidths=0.7)
    ax.scatter(*xy(gen, ok), s=14, marker="+", color="black", linewidths=0.6)
    cx, cy = xy(pub, ok)
    ax.annotate(LABEL, (np.mean(cx), max(cy) + 3), xytext=(np.mean(cx) - 2, max(cy) + 26),
                ha="center", va="top", fontsize=6, color=RED,
                arrowprops=dict(arrowstyle="-", color=RED, lw=0.5),
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=RED, lw=0.4, alpha=0.92))
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8, frameon=False)
    fig.text(0.5, 0.075, f"max |published - generated| in this figure: {max_diff:.5f} pt (PDF points)",
             ha="center", fontsize=7.5, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.13, wspace=0.03)
    fig.savefig(OUT / "figure_5_overlay.png")
    plt.close(fig)

    # ---- close-up of Cluster A, where the crosses are hard to see in the whole panel
    cx, cy = xy(pub, ok)
    zc = fitz.Rect(min(cx) - 4, min(cy) - 1.5, max(cx) + 4, max(cy) + 3)
    zimg = render(page, zc, 40)
    fz, axz = plt.subplots(figsize=(9, 9 * zc.height / zc.width + 1.0), dpi=130)
    axz.imshow(zimg, extent=[zc.x0, zc.x1, zc.y1, zc.y0], interpolation="lanczos")
    axz.scatter(*xy(pub, other), s=70, facecolors="none", edgecolors="0.45", linewidths=0.7)
    axz.scatter(*xy(pub, ok), s=70, facecolors="none", edgecolors=RED, linewidths=0.7)
    axz.scatter(*xy(gen, ok), s=50, marker="+", color="black", linewidths=0.7)
    axz.set_xlim(zc.x0, zc.x1)
    axz.set_ylim(zc.y1, zc.y0)
    axz.axis("off")
    axz.set_title(f"Figure 5j, close-up of the run (markers 0-101): {len(ok)} reproduced ({LABEL.replace(chr(10), ', ')})",
                  fontsize=8)
    fz.legend(handles=handles, loc="lower center", ncol=3, fontsize=8, frameon=False)
    fz.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.08)
    fz.savefig(OUT / "figure_5_zoom_cluster_a.png")
    plt.close(fz)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
