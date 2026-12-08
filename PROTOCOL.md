# Protocol: does COMPASS's gain come from clustering or from columnar layout?

## Status at registration

UNRUN; locally frozen on 2026-12-05 by `prt seal`. Nothing in the evaluation cohort has been computed. Development slice: measurements_oil_detectors.csv records 0 to 59,999 (results/exposure-ledger.md).

## Question

On the Envmon tables, is COMPASS-D at the k chosen by the paper's lowest-silhouette rule any smaller than compressing each column on its own with its best scheme?

## Hypothesis

The lowest-silhouette rule picks k equal to the column count, because the released code sets the silhouette to 0 there and other k values score above 0, and that partition is (up to columns K-Means merges) the per-column layout. So per-column best-scheme compression ties COMPASS-D's lowest-silhouette size within 2 percent on every evaluated table.

## Data

Envmon, Zenodo record 14751777 (CC BY 4.0), the 4 files under 41 MB, sha256 in FEASIBILITY.md, read from `cache/datasets/envmon-zenodo-14751777/`. Rows are read with pandas defaults and cut into blocks of 20,000 consecutive records.

## Evaluation cohort

Fixed now: 12 blocks, 3 per table.

- measurements_oil_detectors.csv blocks 3, 4, 5 (records 60,000 to 119,999; blocks 0 to 2 were the development slice)
- measurements_cut_ws.csv blocks 0, 1, 2
- measurements_dust.csv blocks 0, 1, 2
- measurements_airquality.csv blocks 0, 1, 2

Size rule: the discriminating-power check below shows 3 blocks per table give a per-table 95 percent half-width far under the 1-point precision floor; 3 is kept rather than 2 so that a within-table spread can be estimated at all. The 4 larger files are not in the cohort (see Unrun).

## Methods

`src/compass_repro.py`, a reimplementation of the released pipeline (github.com/Rinnoco/compass_com@1c42fe9): per block, BASELINE (best of DEFLATE, BZIP2, LZMA on the whole block CSV), SIBACO (entropy under 3 versus the rest), per-column, and for COMPASS-D and COMPASS-E a sweep of k from 2 to the column count with K-Means (random_state 42), best scheme per group, recording the best-k size, the lowest-silhouette k (ties to the smaller k) and its size. Zip sizes are measured in memory with a fixed member name. Run with `scripts/run_cohort.py run1` through `prt heavy`; one gzip receipt per block; progress in `results/run1/progress.jsonl`. Analysis: `scripts/analyze.py results/run1`.

Mechanism check: the count of blocks per table where the lowest-silhouette k equals the column count, for COMPASS-D and COMPASS-E. The hypothesis predicts it in most blocks; if it is under half of the 12 blocks for COMPASS-D, the mechanism is not supported even if the endpoint ties.

## Control

Per-column best-scheme compression, which uses the same 3 schemes, the same exhaustive choice per group and no clustering. It is the strongest equally informed control: it needs only the column list, which COMPASS also has.

## Primary endpoint

Per table, R_d = mean over its 3 blocks of (per_column / compass_d_lowsil minus 1). Target: |R_d| under 0.02 on 4 of 4 tables.

## Analysis plan

- Independent unit: the table (4 tables); blocks are nested in tables and are averaged within a table, never pooled as independent.
- Equivalence margin for a tie: 0.02 on R_d. Precision floor: the per-table 95 percent half-width (t with 2 degrees of freedom, 4.303 times the block SD over the square root of 3) must be under 0.01.
- Minimum detectable effect: with the development block SD of 0.000065 (R_d of 0.00394, 0.00389, 0.00402 on 3 blocks), the half-width is about 0.00016, so a per-table difference of about 0.0002 is resolvable; the 0.02 margin is about 124 times the half-width.
- Discordant-pair floor: not applicable (sizes are continuous and deterministic, not paired binary outcomes).
- Decision: supported if |R_d| under 0.02 on all 4 tables; refuted if R_d at least 0.02 on any table; "per-column smaller" if R_d at most minus 0.02 on some table and none at or above 0.02. Any table whose half-width exceeds 0.01 is reported as imprecise and counts as inconclusive for that table; if fewer than 4 tables are conclusive, the overall result is inconclusive.
- Seeds: K-Means random_state 42 as in the released code; no other randomness.

Discriminating-power check (done on the development slice before the seal): the design shows the paper's ordering (COMPASS-D 34.8 percent below BASELINE on block 0, ordering held on 3 of 3 blocks) and resolves the endpoint (half-width about 0.00016 against a 0.02 margin). No design change was needed. Caveat: the SD comes from one 8-column table; a wider spread on the 48-column table is handled by the imprecision rule above.

## Secondary measures

- Per table: BASELINE, SIBACO, COMPASS-D best k, COMPASS-E best k and per-column as percent of raw block CSV; whether COMPASS beats BASELINE and SIBACO on every block (the paper's ordering).
- R_e = per_column / compass_e_lowsil minus 1, and COMPASS-E best versus COMPASS-D best (the development slice already disagreed with the paper here, BASELINE_FIDELITY.md check 3).
- Lowest-silhouette size against best-k size for each method, compared with the paper's 1 percent (D) and 0.1 percent (E) means.

## Costs

Estimated under 30 minutes of single-core CPU for the 12 blocks, dominated by the 48-column table; working data under 200 MB (the 4 CSVs are in the shared cache). Not measured yet.

## Rerun tolerance

The pipeline is deterministic for fixed library versions. A clean rerun (`scripts/run_cohort.py run2`) must reproduce every byte count exactly; any difference is a failure to investigate before reporting.

## Failure handling

A block that fails or times out (1,800 s) keeps its receipt and log; it is not retried in place. A fix goes in AMENDMENT-1.md and a new run directory. A table with a failed block is reported with the blocks that finished and is inconclusive if fewer than 2 finished.

## Validation scope

A separate validator, written without importing src/ or scripts/, recomputes BASELINE and per-column sizes for at least 1 block per table from the raw CSV and checks them against the run's numbers within 0.1 percent (archive headers may differ by tens of bytes).

## Unrun

- The evaluation run: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_cohort.py run1`
- The 4 files over 100 MB (basic, cut_processed, meteorology, battery); full-table rather than block runs.
- Random-grouping control, Zstandard and LZ4 (IDEAS.md candidates 3 and 4).
- Novelty search for later work.
