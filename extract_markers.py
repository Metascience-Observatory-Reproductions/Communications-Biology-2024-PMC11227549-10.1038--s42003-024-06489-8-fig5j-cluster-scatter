"""Optional: re-extract the plotted marker positions of Fig. 5j from the article PDF.

Needs PyMuPDF (`pip install pymupdf`) and the PDF at sources/10.1038--s42003-024-06489-8.pdf
(open-access PDF of the article, kept locally and not committed).  Page 6 of that PDF draws every
point of the cluster scatter as one small circle (fill and stroke, a 0.395 x 0.486 pt box).  This
script lists those 925 circles in drawing order and writes the first 105 to the CSV the other
scripts read: marker number (0 = first drawn) and the x and y of each circle's starting point, which
is the `1 0 0 1 x y cm` translation in the page's content stream, in PDF points measured from the
bottom-left corner of the page (the page height, 790.866 pt, minus the distance from the top edge,
rounded to 0.001, the grid the PDF stores its coordinates on).
"""
import csv
import sys
from pathlib import Path

import fitz  # PyMuPDF

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1038--s42003-024-06489-8.pdf"
OUT = HERE / "Communications-Biology-2024-PMC11227549-10.1038--s42003-024-06489-8-fig5j-cluster-scatter.csv"
PAGE_HEIGHT = 790.866
N_ROWS = 105

page = fitz.open(PDF)[5]
marks = [d for d in page.get_drawings()
         if d["type"] == "fs" and abs(d["rect"].width - 0.395) < 0.01 and abs(d["rect"].height - 0.486) < 0.01]
print(len(marks), "circles of this size on page 6")
if len(marks) != 925:
    sys.exit("expected 925 circles")
with open(OUT, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["marker", "x_pdf_pt", "y_pdf_pt"])
    for k, d in enumerate(marks[:N_ROWS]):
        p = d["items"][0][1]                      # start point of the first curve
        w.writerow([k, f"{p.x:.3f}", f"{PAGE_HEIGHT - p.y:.3f}"])
print("wrote", OUT.name)
