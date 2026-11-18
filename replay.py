"""Regenerate the plotted y positions of the Cluster A points of Fig. 5j in Ibanez Alcala et al.,
"RECORD, a high-throughput, customizable system that unveils behavioral strategies leveraged by
rodents during foraging-like decision-making", Communications Biology 7 (2024),
https://doi.org/10.1038/s42003-024-06489-8, from MATLAB's default random stream.

The 'published values' are the vertical positions of the points drawn on page 6 of the article PDF
(see extract_markers.py), in PDF points from the bottom of the page, stored on a 0.001 grid.
Marker k (k = 0 .. 101, in drawing order) is compared with draw 740 + k of z = randn(842, 1) after
rng('default') (the Mersenne Twister seeded with 5489, MATLAB's ziggurat transform):

    y_pdf = A + B * z        A = 477.0991, B = 2.44158, rounded to 0.001

MATLAB's randn has no public specification, so it is re-implemented below on the raw 32-bit outputs
of the Mersenne Twister (NumPy's legacy RandomState supplies those); it agrees with MATLAB's randn
to about 1e-14.  replay.m uses MATLAB's own randn (and, in GNU Octave, the same re-implementation).

Run:  python replay.py   (needs only numpy; exits non-zero unless every claimed cell reproduces and
every cell listed as not claimed indeed does not).  Writes compare.csv (claimed cells) and
not_reproduced.csv (the other cells of the window).
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "Communications-Biology-2024-PMC11227549-10.1038--s42003-024-06489-8-fig5j-cluster-scatter.csv"

OFFSET = 740            # stream position (0-based) of marker 0
N_WINDOW = 102          # markers 0 .. 101 lie in the run
A, B = 477.0991, 2.44158
# cells of the window that are not claimed: five more than 0.01 pt away from the map (18, 34, 63, 69,
# 83) and seven 0.0005-0.0006 pt away, i.e. one grid step off (8, 11, 14, 30, 46, 53, 59)
NOT_CLAIMED = [8, 11, 14, 18, 30, 34, 46, 53, 59, 63, 69, 83]

# ---------------------------------------------------------------- MATLAB randn (ziggurat on MT19937)
R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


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


def matlab_randn(n, seed=5489):
    """n draws of MATLAB's randn after rng('default') (seed 5489).  Per draw: two 32-bit words a, b;
    layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52 (53 bits,
    signed); accepted when below the layer's bound, else a wedge test with one 53-bit uniform
    (two words) or, in the base layer, the tail algorithm (two uniforms per try)."""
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


def thousandths(v):
    """A value on the PDF's 0.001 grid as an integer number of thousandths."""
    return int(round(float(v) * 1000))


def main():
    rows = list(csv.DictReader(open(DATA)))
    z = matlab_randn(OFFSET + N_WINDOW)[OFFSET:]
    gen = A + B * z
    ok, bad = [], []
    for k in range(N_WINDOW):
        pub = float(rows[k]["y_pdf_pt"])
        (ok if thousandths(gen[k]) == thousandths(pub) else bad).append(k)
    failures = []
    if bad != NOT_CLAIMED:
        failures.append(f"cells not reproduced {bad} differ from the listed {NOT_CLAIMED}")

    def write(path, ks):
        with open(path, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["marker", "stream_position", "x_pdf_pt", "published", "generated", "diff"])
            for k in ks:
                pub = float(rows[k]["y_pdf_pt"])
                d = pub - gen[k]
                w.writerow([k, OFFSET + k, rows[k]["x_pdf_pt"], rows[k]["y_pdf_pt"], repr(float(gen[k])),
                            0 if d == 0 else f"{d:.2e}"])

    write(HERE / "compare.csv", ok)
    write(HERE / "not_reproduced.csv", bad)
    print(f"window: markers 0-{N_WINDOW - 1} = draws {OFFSET}-{OFFSET + N_WINDOW - 1} of randn after rng('default')")
    print(f"not reproduced at 0.001 pt, written to not_reproduced.csv: {len(bad)} (markers {bad})")
    print(f"{len(ok)} of {len(ok)} claimed cells reproduced exactly at their printed precision (0.001 pt)")
    if failures:
        print("FAIL:", "; ".join(failures))
        sys.exit(1)


if __name__ == "__main__":
    main()
