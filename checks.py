"""Consistency checks on the Fig. 5j point positions, numbered as in the README.  numpy only."""
import csv
from pathlib import Path

import numpy as np

from replay import A, B, DATA, N_WINDOW, NOT_CLAIMED, OFFSET, matlab_randn

rows = list(csv.DictReader(open(DATA)))
x = np.array([float(r["x_pdf_pt"]) for r in rows])
y = np.array([float(r["y_pdf_pt"]) for r in rows])
n = N_WINDOW
z = matlab_randn(1300)

# 1. the PDF stores its coordinates on a 0.001 grid
print("1. grid: %d of %d y values and %d of %d x values are written to 0.001 pt (the screen's replay kit assumed"
      " the float32 digits, ~3e-8, were printed, so it counted 0 cells as reproduced)"
      % (sum(abs(v * 1000 - round(v * 1000)) < 1e-6 for v in y), len(y),
         sum(abs(v * 1000 - round(v * 1000)) < 1e-6 for v in x), len(x)))

# 2. residuals of the map, in thousandths of a point
res = y[:n] - (A + B * z[OFFSET:OFFSET + n])
ok = np.array([k not in NOT_CLAIMED for k in range(n)])
near = [k for k in NOT_CLAIMED if abs(res[k]) < 0.002]
far = [k for k in NOT_CLAIMED if abs(res[k]) >= 0.002]
print("2. y = %.4f + %.5f*z over markers 0-%d: %d cells equal to the grid value; largest residual among them %.6f pt;"
      " %d one grid step off (markers %s, |residual| %.6f-%.6f); %d off by more than 0.01 pt (markers %s, residuals %s)"
      % (A, B, n - 1, ok.sum(), np.abs(res[ok]).max(), len(near), near,
         min(abs(res[k]) for k in near), max(abs(res[k]) for k in near),
         len(far), far, [round(float(res[k]), 3) for k in far]))

# 3. least-squares line through the 97 markers that are within 0.002 pt, against the same draws
m = np.abs(res) < 0.002
c = np.polyfit(z[OFFSET:OFFSET + n][m], y[:n][m], 1)
r = np.corrcoef(z[OFFSET:OFFSET + n][m], y[:n][m])[0, 1]
print("3. least squares over those %d markers: y = %.5f + %.5f*z, correlation %.8f, standard deviation of y %.4f pt"
      % (m.sum(), c[1], c[0], r, y[:n][m].std(ddof=1)))

# 4. the same markers against every other window of 102 consecutive draws of the same stream
cors = [(abs(np.corrcoef(z[o:o + n][m], y[:n][m])[0, 1]), o) for o in range(0, len(z) - n) if o != OFFSET]
top = max(cors)
print("4. other windows: largest |correlation| of the %d markers with %d other windows of draws is %.3f (offset %d);"
      " at offset %d it is %.8f" % (m.sum(), len(cors), top[0], top[1], OFFSET, abs(r)))

# 5. markers beyond the run
beyond = y[n:] - (A + B * z[OFFSET + n:OFFSET + len(y)])
print("5. markers %d-%d against the next draws: residuals %s pt" % (n, len(y) - 1, np.round(beyond, 3).tolist()))

# 6. the x positions of the same markers
runs = int(sum(x[i] == x[i - 1] for i in range(1, n)))
print("6. x positions of markers 0-%d: %d distinct values; %d markers repeat the previous marker's x (the y values"
      " of those markers still differ); x range %.3f-%.3f pt; markers off the map in y have x = %s"
      % (n - 1, len(set(x[:n])), runs, x[:n].min(), x[:n].max(), x[NOT_CLAIMED].round(1).tolist()))
cx = np.corrcoef(x[:n][m], z[OFFSET:OFFSET + n][m])[0, 1]
print("   correlation of x with the same draws: %.3f" % cx)

# 7. size of the generated spread relative to the plotted range
print("7. y of markers 0-%d spans %.3f pt (%.3f-%.3f); the generated map has standard deviation %.5f pt per draw"
      % (n - 1, np.ptp(y[:n]), y[:n].min(), y[:n].max(), B))
