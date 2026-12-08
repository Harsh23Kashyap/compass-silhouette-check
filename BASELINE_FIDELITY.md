# Baseline fidelity

Written 2026-12-05 before the baseline ran. Verdict appended after the run.

## Reported

- Source: Figure 2 and section 4 text of Costa et al., Open Research Europe, version 2 (doi 10.12688/openreseurope.19247.2).
- Metric: compressed size as a percentage of raw size, per table, for BASELINE (best of DEFLATE, BZIP2 and LZMA on the whole table), SIBACO (entropy below 3 versus the rest, best scheme per group), COMPASS-D and COMPASS-E (best k, best scheme per cluster).
- Reported ordering: COMPASS-D and COMPASS-E are below BASELINE and SIBACO on all 8 of 8 tables. Text: COMPASS 2 to 18.2 percent of raw, BASELINE 4.6 to 23.4 percent, COMPASS gain over BASELINE and SIBACO more than 22 percent in the worst case and 56 percent in the best case. Read from Figure 2 by eye (about 0.3 points): COMPASS-D and COMPASS-E differ by at most 0.1 points on every table.
- Selection rule: k with the lowest average silhouette is within about 8 percent (maximum) and about 1 percent (mean) of the best k for COMPASS-D, and under about 1 percent (maximum) and about 0.1 percent (mean) for COMPASS-E.
- The authors release code but no size outputs, logs or result CSVs, so there is nothing to replay. This is a run of the smallest baseline that can show the ordering.

## Ours

- Data: the first 20,000 records of measurements_oil_detectors.csv (Zenodo 14751777, md5 fac2a4af268842bbdc2da45387f3d766), 8 columns. This is the development slice. The paper's mapping of T1 to T8 to files is not given, so no per-table number can be matched; only the ordering and the size of the gain are checked.
- Code: a reimplementation (src/compass_repro.py) of the released pipeline. Differences from upstream: zip sizes measured in memory with a fixed archive member name (upstream uses the temporary path, which changes the zip header by a few tens of bytes); pandas 2.2.3, scikit-learn 1.6.1 and scipy 1.15.3 instead of the upstream pins pandas 1.5, scikit-learn 1.4 and scipy 1.10; Python 3.13.14.
- Raw size: the pandas-rewritten CSV of the slice, which is also what upstream compresses for BASELINE (the `_full.csv` file). The paper does not say whether its 100 percent is the original file or the rewrite.
- k sweep from 2 to the column count, as in run_compass_for_all.sh.

## Tolerance

Stated before running. The baseline reproduces if all of these hold on the development slice:

1. COMPASS-D best-k size and COMPASS-E best-k size are each below BASELINE and below SIBACO.
2. The relative reduction of the better COMPASS variant against BASELINE is between 10 and 70 percent. This is wider than the reported 22 to 56 percent because the slice is 20,000 records and the table mapping is unknown.
3. COMPASS-D and COMPASS-E best-k sizes are within 5 percent of each other.

Failing check 1 is a discrepancy that blocks the protocol. Failing 2 or 3 alone is recorded and the protocol goes ahead with the deviation named.

## Verdict

Run 2026-12-05 (actual local execution): `scripts/dev_baseline.py`, output `results/dev/baseline-oil_detectors-block0.json`, receipt `results/dev/receipt-baseline.json.gz`, log `results/dev/baseline.log`. Raw CSV of the block: 1,241,509 bytes.

| Method | Bytes | Percent of raw | k |
|---|---|---|---|
| BASELINE | 189,211 | 15.24 | 1 |
| SIBACO | 184,546 | 14.86 | 2 |
| COMPASS-D, best k | 123,366 | 9.94 | 5 |
| COMPASS-E, best k | 144,101 | 11.61 | 4 |
| Per-column (not in the paper) | 123,852 | 9.98 | 8 |

1. Ordering: holds. Both COMPASS variants are below BASELINE and SIBACO.
2. Gain: COMPASS-D is 34.8 percent below BASELINE, inside the 10 to 70 percent band and inside the paper's 22 to 56 percent.
3. COMPASS-D versus COMPASS-E: fails. COMPASS-E is 16.8 percent larger than COMPASS-D on this block. The entropy features of the 8 columns take only 4 distinct values, so K-Means on entropy never forms more than 4 groups (k = 4 to 8 all give 4 groups), while the paper's Figure 2 shows near-equal D and E bars.

Verdict: within tolerance on checks 1 and 2, outside on check 3. The discrepancy is recorded and not tuned away; the protocol goes ahead with COMPASS-D as the primary comparison and COMPASS-E as a secondary measure. Two further development blocks (records 20,000 to 59,999, `results/dev/dev-oil_detectors-blocks1-2.json`) gave the same pattern: ordering held on 2 of 2, COMPASS-E above COMPASS-D on 2 of 2.
