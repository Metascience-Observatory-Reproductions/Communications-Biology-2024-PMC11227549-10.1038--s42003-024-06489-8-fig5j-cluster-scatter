# Reproducing data in "RECORD, a high-throughput, customizable system that unveils behavioral strategies leveraged by rodents during foraging-like decision-making" with a random number generator

**Summary**

- **What.** In the cluster scatter of Fig. 5j, the vertical position of 90 of the first 102 plotted points equals, at the 0.001 pt precision the PDF stores, `477.0991 + 2.44158·z`, where `z` is a run of consecutive draws (740–841, counting from 0) of MATLAB's `randn` after `rng('default')`.
- **How closely.** 90 cells reproduce exactly; seven more are one 0.001 pt step off and five are off by 0.01–0.32 pt. The map has two fitted constants.
- **What the paper says.** Fig. 5j is described as "Plot depicting cluster shifts between ad libitum fed and food deprived groups. Each data point represents two parameters for an individual session." The paper does not say the point positions were generated, jittered or simulated.
- **Supporting observation.** The correlation with the draws is 0.99999999; no other window of draws in the first 1,300 correlates above 0.31.
- **Limit.** These are figure coordinates, not a published table; innocent explanations such as plotting jitter are not excluded (see "Not explained").

## Paper

Raquel J. Ibáñez Alcalá, Dirk W. Beck, … Ki A. Goosens, Alexander Friedman (41 authors). "RECORD, a high-throughput, customizable system that unveils behavioral strategies leveraged by rodents during foraging-like decision-making". *Communications Biology* 7, article 822 (2024). DOI: [10.1038/s42003-024-06489-8](https://doi.org/10.1038/s42003-024-06489-8). Europe PMC: [PMC11227549](https://europepmc.org/article/PMC/PMC11227549).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Page 6 of the article PDF (open-access copy from PubMed Central) draws Fig. 5j, a scatter of "Distance traveled log (max)" (x) against "Distance traveled log (shift)" (y) for Clusters A, B and C. Each point is a small circle of the vector graphic; there are 925 such circles on the page. `extract_markers.py` lists them in drawing order and writes the first 105 to the CSV (`marker`, `x_pdf_pt`, `y_pdf_pt`: the circle's start point in PDF points from the page's bottom-left corner; page height 790.866 pt). The first marker lies in Cluster A.

What the paper says about the points:

- Fig. 5 caption, panel j: "Plot depicting cluster shifts between ad libitum fed and food deprived groups. Each data point represents two parameters for an individual session. We observed a significant difference in the count of sessions that belong to cluster A after food deprivation (chi-squared, ***p = 0.0005). Ellipses represent one standard deviation around cluster centroid."
- Fig. 4 caption: "Plotting these components against each other, we found discrete clusters (also see Supplementary Fig. 4a) by using the modified partition coefficient alongside a fuzzy c-means clustering algorithm."
- Data availability: "All data used to produce the figures presented, including raw Excel Ethovision output, PostgreSQL database backups, and CSV data, are provided on the Harvard Dataverse69: 10.7910/DVN/QADUKS."
- Methods: "Accepted cells and their activity traces were registered and exported to MATLAB (MathWorks, MA) for further analysis."
- The only randomness the paper mentions is in the task design: "The illuminated bowl is randomly determined for each trial." (Introduction). None of its sentences on simulation, jitter or random numbers concerns the plotted points.

## Finding

```matlab
rng('default');                      % Mersenne Twister, seed 5489 (rng(0) is the same)
z = randn(842, 1);                   % MATLAB's randn; marker k uses draw 740 + k (0-based)
A = 477.0991;  B = 2.44158;          % fitted constants, PDF points from the bottom of page 6
y_pdf = A + B * z(741:842);          % y of markers 0 to 101 (index 741 is draw 740)
y_pdf = round(1000 * y_pdf) / 1000;  % the PDF stores 0.001 pt
disp(y_pdf(1:3)')                    % 475.703 476.489 473.267, the first three published values
```

- **Which cells.** Markers 0–101 are one run: marker `k` against draw `740 + k`, with no gaps. 90 of the 102 equal the generated value on the 0.001 pt grid; these are the claimed cells. The other 12 are not claimed.
- **Map.** `y = A + B·z` with `A = 477.0991`, `B = 2.44158` (PDF points; the data axis is not calibrated here). `A` and `B` were fitted to the markers, not known in advance, and are not round numbers. Other nearby pairs reproduce fewer cells.
- **Direction.** Larger draws are higher on the page, as in the plot.
- **x positions.** Not generated by this recipe: 37 of the 102 markers repeat the previous marker's x, and x correlates 0.15 with the same draws (observation 6). No other column or marker was found to match (observation 8).
- **Disclosure.** The paper does not say the point positions were generated or simulated.
- **Stream position.** The first 740 draws are not matched to anything (see Technical notes).

Run `python replay.py` (NumPy only), or `octave --no-gui --quiet replay.m`. Both end with:

```
90 of 90 claimed cells reproduced exactly at their printed precision (0.001 pt)
```

## Published vs generated values

<p><b>Reproduced cells (90 in all; first and last four)</b></p>
<table>
<tr><th>marker</th><th>draw</th><th>x (PDF pt)</th><th>published y (PDF pt)</th><th>generated y, rounded</th><th>published &minus; generated</th></tr>
<tr><td>0</td><td>740</td><td>103.923</td><td>475.703</td><td>475.703</td><td>-0.00007</td></tr>
<tr><td>1</td><td>741</td><td>103.923</td><td>476.489</td><td>476.489</td><td>+0.00037</td></tr>
<tr><td>2</td><td>742</td><td>103.923</td><td>473.267</td><td>473.267</td><td>-0.00049</td></tr>
<tr><td>3</td><td>743</td><td>103.923</td><td>475.934</td><td>475.934</td><td>+0.00047</td></tr>
<tr><td colspan="6" align="center">&middot;&middot;&middot; see compare.csv &middot;&middot;&middot;</td></tr>
<tr><td>98</td><td>838</td><td>102.012</td><td>474.683</td><td>474.683</td><td>-0.00000</td></tr>
<tr><td>99</td><td>839</td><td>101.474</td><td>472.634</td><td>472.634</td><td>+0.00015</td></tr>
<tr><td>100</td><td>840</td><td>104.685</td><td>480.479</td><td>480.479</td><td>-0.00046</td></tr>
<tr><td>101</td><td>841</td><td>102.587</td><td>476.946</td><td>476.946</td><td>+0.00005</td></tr>
</table>

<p><b>Cells of the window that are not reproduced (12)</b></p>
<table>
<tr><th>marker</th><th>draw</th><th>x (PDF pt)</th><th>published y (PDF pt)</th><th>generated y, rounded</th><th>published &minus; generated</th></tr>
<tr><td>8</td><td>748</td><td>87.633</td><td>475.389</td><td>475.388</td><td>+0.00052</td></tr>
<tr><td>11</td><td>751</td><td>103.897</td><td>482.105</td><td>482.104</td><td>+0.00056</td></tr>
<tr><td>14</td><td>754</td><td>102.693</td><td>480.023</td><td>480.024</td><td>-0.00056</td></tr>
<tr><td>18</td><td>758</td><td>96.397</td><td>473.863</td><td>473.717</td><td>+0.14600</td></tr>
<tr><td>30</td><td>770</td><td>104.641</td><td>474.185</td><td>474.186</td><td>-0.00055</td></tr>
<tr><td>34</td><td>774</td><td>120.224</td><td>474.844</td><td>475.163</td><td>-0.31900</td></tr>
<tr><td>46</td><td>786</td><td>102.691</td><td>478.875</td><td>478.876</td><td>-0.00052</td></tr>
<tr><td>53</td><td>793</td><td>104.696</td><td>477.870</td><td>477.871</td><td>-0.00060</td></tr>
<tr><td>59</td><td>799</td><td>90.661</td><td>482.321</td><td>482.320</td><td>+0.00058</td></tr>
<tr><td>63</td><td>803</td><td>102.450</td><td>476.202</td><td>475.878</td><td>+0.32400</td></tr>
<tr><td>69</td><td>809</td><td>117.084</td><td>475.648</td><td>475.660</td><td>-0.01160</td></tr>
<tr><td>83</td><td>823</td><td>120.441</td><td>472.570</td><td>472.592</td><td>-0.02160</td></tr>
</table>

"Published" is the y of the circle in the article PDF; "generated" is `A + B·z` rounded to 0.001. The full lists are in `compare.csv` and `not_reproduced.csv`.

## Figure overlays

Red ring: a published point the generator reproduces. Black `+`: the generated value, at the point's own x position. Grey ring: an extracted point that is not reproduced (`python make_overlays.py`).

![Figure 5: 90 of 105 points reproduced](overlays/figure_5_overlay.png)

Figure 5 of Ibáñez Alcalá et al. 2024 (CC BY 4.0), with markers added.

![Figure 5, Cluster A close-up: 90 of 105 points reproduced](overlays/figure_5_zoom_cluster_a.png)

Figure 5 of Ibáñez Alcalá et al. 2024 (CC BY 4.0), with markers added (close-up of the run).

## Supporting observations (`python checks.py`)

1. **Grid.** All 105 y and 105 x values lie on a 0.001 pt grid. The screen's own replay kit (the "Generator details" section below) assumed the float32 digits of these numbers, about 3e-8, were printed, so it counted 0 cells as reproduced and reported misses of thousands of rounding steps. At the real 0.001 pt grid the same stream gives the 90 exact cells above.
2. **Residuals.** The 90 claimed cells have residuals of at most 0.000491 pt (half a step is 0.0005). Seven cells (markers 8, 11, 14, 30, 46, 53, 59) are 0.00052–0.00061 pt away, one step on the grid. Five (markers 18, 34, 63, 69, 83) are off by +0.146, −0.319, +0.324, −0.012 and −0.022 pt.
3. **Least squares.** Through the 97 markers within 0.002 pt: `y = 477.09907 + 2.44161·z`, correlation 0.99999999.
4. **Other windows.** The same 97 markers correlate at most 0.309 (offset 251) with the 1,197 other windows of 102 draws in the first 1,300 draws.
5. **Beyond the run.** Markers 102–104 against draws 842–844 are off by −3.156, −1.173 and +3.278 pt, so the run ends at marker 101.
6. **x positions.** The 102 markers have 65 distinct x values in 86.870–120.441 pt, and 37 markers repeat the previous marker's x while their y differs. Correlation of x with the same draws: 0.152.
7. **Spread.** y of markers 0–101 spans 11.587 pt (472.322–483.909). The map's scale is 2.44158 pt per draw.
8. **Detector on the CSV.** `rngdetect screen --deep` on the CSV's two value columns (saved in `screen/`; CPU, version 0.1.0) reports hits only in `y_pdf_pt`: five overlapping blocks of `matlab:normal`, seed 0, within draws 740–841. It reports none in `x_pdf_pt`.

## Not explained

- **12 cells.** Seven are one grid step off, which a different constant pair or an upstream rounding step might explain; five are far off. The five far-off markers have x = 96.4, 120.2, 102.5, 117.1 and 120.4 pt, so some of them lie outside the main x band. Whether they are different points (for example plotted from measured values) was not examined.
- **Why a seeded stream sets these positions.** The map is `A + B·z` with no per-point term, so every marker in the run shares one underlying y. A common explanation would be display jitter added to a shared value, or a simulated or illustrative cluster. The Fig. 5 caption states neither, and the figure is described as per-session data. Which is the case is not established here.
- **Other points.** Markers 102–924 of the same circle family (the other clusters and the rest of Cluster A) do not continue the run. The first 740 draws, the x positions and the other panels of the figure are not reproduced.
- **Data units.** The axis tick labels could not be extracted from the PDF text, so the map is in PDF points, not in "Distance traveled log (shift)" units.
- **Paper statistics.** The text's summaries for panel j (session proportions, chi-squared p = 0.0005) depend on all sessions, not the plotted cluster A positions, and could not be recomputed from them.

## Open checks

- Compare the points with the session-level data in the Harvard Dataverse deposit named in the data availability statement (10.7910/DVN/QADUKS). Not done here.
- Check whether the authors' plotting code (their GitHub repositories) adds jitter or noise to cluster points. Not done here.
- Look for an earlier version (preprint) whose Fig. 5j shows the same points. Not searched here.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, PDF figure pass, 2026-11-18).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Technical notes

- **Stream.** `z` is `randn(842, 1)` after `rng('default')`. MATLAB's `randn` is a 256-layer ziggurat on the Mersenne Twister's 32-bit words; `replay.py` rebuilds it from NumPy's `RandomState(5489)` words, and `replay.m` uses MATLAB's own `randn` (in Octave, `zig_randn_from_state.m` with `mt19937_seed5489_state.txt`).
- **Offset.** The window starts at draw 740 (0-based). A program that read the draws in order must have consumed 740 earlier `randn` draws; what used them is unknown.
- **Precision.** The content stream writes these circles' translations as float32 values of three-decimal numbers (for example `103.922996521 475.703002929`), so 0.001 pt is the published precision.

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
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC11227549.1/PMC11227549.1.pdf [page 6], y 'p6-fam21' | `matlab:normal`, seed 0, value = `313.7669772637049 + -2.44161559704192 * draw` | — | 775–802 | 0 of 27 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC11227549.1/PMC11227549.1.pdf [page 6], y 'p6-fam21' | `matlab:normal`, seed 0, value = `313.76685498518646 + -2.4414535353307123 * draw` | — | 740–757 | 0 of 17 |
| F1B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC11227549.1/PMC11227549.1.pdf [page 6], y 'p6-fam21' | `matlab:normal`, seed 0, value = `313.7668689835474 + -2.441636669991309 * draw` | — | 824–841 | 0 of 16 |
| F1B4 | https://pmc-oa-opendata.s3.amazonaws.com/PMC11227549.1/PMC11227549.1.pdf [page 6], y 'p6-fam21' | `matlab:normal`, seed 0, value = `313.76699066072496 + -2.4418659398585776 * draw` | — | 759–773 | 0 of 13 |
| F1B5 | https://pmc-oa-opendata.s3.amazonaws.com/PMC11227549.1/PMC11227549.1.pdf [page 6], y 'p6-fam21' | `matlab:normal`, seed 0, value = `313.7670652189373 + -2.441680151866369 * draw` | — | 810–822 | 0 of 12 |
| F1B6 | https://pmc-oa-opendata.s3.amazonaws.com/PMC11227549.1/PMC11227549.1.pdf [page 6], y 'p6-fam21' | `matlab:normal`, seed 0, value = `313.76686898354734 + -2.441636669991352 * draw` | — | 824–836 | 0 of 13 |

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
| `Communications-Biology-2024-PMC11227549-10.1038--s42003-024-06489-8-fig5j-cluster-scatter.csv` | the first 105 marker positions |
| `extract_markers.py` | optional: rebuilds the CSV from the PDF in `sources/` (needs PyMuPDF) |
| `replay.py` | NumPy replay; writes `compare.csv` and `not_reproduced.csv` |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | the same in MATLAB / GNU Octave |
| `checks.py`, `readme_tables.py` | the numbered observations; the README tables |
| `make_overlays.py`, `overlays/` | draws the red rings and black crosses on Fig. 5j (needs PyMuPDF and matplotlib); the PNGs shown under "Figure overlays" |
| `compare.csv`, `not_reproduced.csv` | published, generated, diff: 90 claimed cells, 12 others |
| `screen/` | saved `rngdetect screen` output for the CSV |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "This project was supported by the NSF-CAREER (2235858), NIH-NIDA (R01DA058653), and NIH (DA045764)."
