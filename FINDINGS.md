# Findings

Paper: Costa et al., COMPASS, Open Research Europe version 2 (doi 10.12688/openreseurope.19247.2). Code: github.com/Rinnoco/compass_com at commit 1c42fe9. Data: Envmon, Zenodo record 14751777 (CC BY 4.0).

Question: does COMPASS-D, at the k picked by the paper's lowest-silhouette rule, compress any better than compressing each column on its own with its best scheme?

## Primary result

The hypothesis was that per-column compression ties COMPASS-D within 2 percent on every table. It was refuted on 1 of 4 tables and held on the other 3. All 4 tables passed the precision floor (95 percent half-width under 0.01), so the verdict is conclusive under the sealed protocol.

R_d is the mean over 3 blocks of (per-column size / COMPASS-D lowest-silhouette size, minus 1). A positive value means per-column output is larger.

| Table | Columns | R_d | 95 percent half-width | Within 0.02? |
|---|---|---|---|---|
| measurements_airquality.csv | 15 | 0.0012 | 0.0024 | yes |
| measurements_dust.csv | 12 | 0.0015 | 0.0064 | yes |
| measurements_oil_detectors.csv | 8 | 0.0032 | 0.0026 | yes |
| measurements_cut_ws.csv | 48 | 0.0466 | 0.0033 | no |

On the 48-column table, per-column output is 4.7 percent larger than COMPASS-D at the lowest-silhouette k. So clustering does save space there.

## Control

The control is per-column best-scheme compression: the same 3 schemes (DEFLATE, BZIP2, LZMA), the same exhaustive choice per group, no clustering. As percent of the raw block CSV (mean of 3 blocks), per-column against COMPASS-D best k:

- airquality: 20.36 against 20.33
- dust: 7.32 against 7.31
- oil_detectors: 9.17 against 9.13
- cut_ws: 8.24 against 7.65

## Mechanism

The lowest-silhouette rule picked k equal to the column count on 11 of 12 blocks for COMPASS-D (oil_detectors had one block at 7 of 8) and on 12 of 12 for COMPASS-E. This matches the reason given in the hypothesis: the released code sets the silhouette to 0 at k equal to the column count. On cut_ws the rule still picks k = 48 and COMPASS-D still beats per-column there. One possible reason is that K-Means merges columns with identical features at k = 48, which would make the partition coarser than one group per column. This was not checked.

## Secondary results

- The paper's ordering held: COMPASS best k was below BASELINE and SIBACO on 4 of 4 tables.
- Lowest-silhouette size against best-k size, mean over 12 blocks: 0.8 percent for COMPASS-D (maximum 4.2 percent) and 1.6 percent for COMPASS-E (maximum 11.8 percent). The paper reports about 1 percent mean and about 8 percent maximum for COMPASS-D, and about 0.1 percent mean and under about 1 percent maximum for COMPASS-E.
- COMPASS-E best k was larger than COMPASS-D best k on 10 of 12 blocks, by 1.3 to 16.0 percent. The paper's Figure 2, read by eye, shows the two within 0.1 points on every table.

These last two points differ from the paper. The setup also differs: we ran 20,000-record blocks, not full tables, with newer library versions. In one development block the entropy feature took only 4 distinct values over 8 columns, so K-Means on entropy could not form more than 4 groups. Full tables may behave differently.

## Validation and rerun

- An independent validator (it imports nothing from src/ or scripts/) recomputed R_d, the half-widths, the verdict and the mechanism counts, and matched the analysis. It recomputed BASELINE and per-column sizes from the raw CSV for 1 block per table (4 of 4), 0 bytes off. It rejected 9 of 9 corruption tests.
- A clean rerun into results/run2 compared 2,088 fields across 12 blocks and found 0 differences.

## What failed

- The hypothesis, on cut_ws (R_d 0.0466 against a 0.02 margin).
- Baseline fidelity check 3 on the development slice: COMPASS-E was 16.8 percent larger than COMPASS-D, against a 5 percent tolerance.

## Limits

- 4 of the 8 Envmon files (the ones under 41 MB), 3 blocks of 20,000 records per table, 12 blocks in all. These are not full tables.
- The paper does not map its tables T1 to T8 to files, so no per-table number is compared with the paper; only orderings and gaps are.
- The paper's Figure 2 values were read by eye, to about 0.3 points.
- This is a reimplementation of the released pipeline with pandas 2.2.3, scikit-learn 1.6.1 and scipy 1.15.3, not the upstream pins.
- One table out of 4 drives the verdict, and it is the only table with many columns.

## Unrun

- The 4 files over 100 MB, and full-table runs.
- A random-grouping control, and Zstandard and LZ4 as schemes.
- The check of which cut_ws columns K-Means merges at k = 48.
- Validating the other 2 blocks per table from the raw CSV.
- analysis.json for run2: `environment/.venv/bin/python scripts/analyze.py results/run2`
- A novelty search.
