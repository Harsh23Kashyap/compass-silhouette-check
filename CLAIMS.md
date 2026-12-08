# Claims

Every sentence and number for the site and the email. Evidence pointers are relative to the package root.

## C1

Per-column compression tied COMPASS-D within 2 percent on 3 of 4 Envmon tables but not on the 48-column table, so the tie hypothesis was refuted.

- Label: actual local execution
- Evidence: results/run1/analysis.json#/verdict, results/run1/analysis.json#/tables
- Display values: 2, 3, 4, 48

## C2

On the 48-column table, per-column output was 4.7 percent larger than COMPASS-D at the lowest-silhouette k (R_d 0.0466, 95 percent half-width 0.0033).

- Label: actual local execution
- Evidence: results/run1/analysis.json#/tables/measurements_cut_ws.csv/R_d, results/run1/analysis.json#/precision/measurements_cut_ws.csv/half_width_95
- Display values: 48, 4.7, 0.0466, 95, 0.0033

## C3

On the 8, 12 and 15 column tables, R_d was 0.0032, 0.0015 and 0.0012.

- Label: actual local execution
- Evidence: results/run1/analysis.json#/tables
- Display values: 8, 12, 15, 0.0032, 0.0015, 0.0012

## C4

All 4 of 4 tables passed the precision floor, with 95 percent half-widths of 0.0024 to 0.0064 against a floor of 0.01.

- Label: actual local execution
- Evidence: results/run1/analysis.json#/n_conclusive_tables, results/run1/analysis.json#/precision
- Display values: 4, 95, 0.0024, 0.0064, 0.01

## C5

The lowest-silhouette rule picked k equal to the column count on 11 of 12 blocks for COMPASS-D and 12 of 12 for COMPASS-E.

- Label: actual local execution
- Evidence: results/run1/analysis.json#/mechanism_d_blocks_lowsil_k_eq_ncol, results/run1/analysis.json#/mechanism_e_blocks_lowsil_k_eq_ncol
- Display values: 11, 12

## C6

The paper's ordering held: COMPASS best k was below BASELINE and SIBACO on 4 of 4 tables.

- Label: actual local execution
- Evidence: results/run1/analysis.json#/tables
- Display values: 4

## C7

COMPASS-E best k was larger than COMPASS-D best k on 10 of 12 blocks, by 1.3 to 16.0 percent, while the paper's Figure 2 shows them within 0.1 points; we ran 20,000-record blocks, not full tables.

- Label: actual local execution
- Evidence: results/run1/analysis.json#/precision, BASELINE_FIDELITY.md
- Display values: 10, 12, 1.3, 16.0, 0.1, 20,000

## C8

The lowest-silhouette size was on average 0.8 percent above the best-k size for COMPASS-D (maximum 4.2 percent) and 1.6 percent for COMPASS-E (maximum 11.8 percent).

- Label: actual local execution
- Evidence: results/run1/analysis.json#/precision
- Display values: 0.8, 4.2, 1.6, 11.8

## C9

An independent validator matched the analysis, recomputed BASELINE and per-column sizes from the raw CSV on 4 of 4 tables with 0 bytes off, and rejected 9 of 9 corruption tests.

- Label: separately implemented local validation
- Evidence: results/run1-validation.json
- Display values: 4, 0, 9

## C10

A clean rerun compared 2,088 fields across 12 blocks and found 0 differences.

- Label: clean rerun
- Evidence: results/rerun.json#/n_fields_compared, results/rerun.json#/n_differences
- Display values: 2,088, 12, 0

## C11

The study used 4 of the 8 Envmon files, 3 blocks of 20,000 records per table, 12 blocks in all.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json
- Display values: 4, 8, 3, 20,000, 12
