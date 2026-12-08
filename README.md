# COMPASS lowest-silhouette k against per-column compression

This project checks one claim in COMPASS, a table compression method by Costa et al. (Open Research Europe version 2, doi 10.12688/openreseurope.19247.2). COMPASS groups a table's columns with K-Means and compresses each group with whichever of DEFLATE, BZIP2 and LZMA is smallest. The paper picks the number of groups k by the lowest average silhouette.

## Question

At the k the lowest-silhouette rule picks, does COMPASS-D compress better than compressing each column on its own with its best scheme?

## Finding

The hypothesis was a tie within 2 percent on every table. It was refuted on 1 of 4 tables.

| Table | Columns | R_d (per-column size / COMPASS-D size, minus 1) |
|---|---|---|
| measurements_airquality.csv | 15 | 0.0012 |
| measurements_dust.csv | 12 | 0.0015 |
| measurements_oil_detectors.csv | 8 | 0.0032 |
| measurements_cut_ws.csv | 48 | 0.0466 |

The control is per-column best-scheme compression (same 3 schemes, no clustering). All 4 tables had a 95 percent half-width under 0.01. The rule picked k equal to the column count on 11 of 12 blocks for COMPASS-D, because the released code sets the silhouette to 0 at that k. On the 48-column table, clustering still saves 4.7 percent. Full results: FINDINGS.md and CLAIMS.md.

## What was reproduced, extended and measured

- Reproduced (reimplementation of github.com/Rinnoco/compass_com at commit 1c42fe9, `actual local execution`): BASELINE, SIBACO, COMPASS-D and COMPASS-E with a k sweep from 2 to the column count. The paper's ordering held on 4 of 4 tables: COMPASS best k was below BASELINE and SIBACO.
- Extended: per-column best-scheme compression as a control, and the R_d endpoint, under a protocol sealed before the run (`locally frozen`, PROTOCOL.md).
- Checked: an independent validator (`separately implemented local validation`) and a clean rerun with 0 differences over 2,088 fields (`clean rerun`).
- The site (`locally QA checked`) lets a reader switch tables, step through k for a block, compare two blocks and export a block's numbers as JSON.

## Install and run

Requires Python 3.13, uv and Node.js. Commands run from this folder.

```
cd environment && uv sync && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python scripts/run_cohort.py run3
environment/.venv/bin/python scripts/analyze.py results/run3
environment/.venv/bin/python validate/validate_run.py run1 dry
cd website && npm ci && npm run build && npm run check && npm run preview
```

The data (4 Envmon CSV files, 27 to 41 MB each) comes from Zenodo record 14751777; environment/README.md says where to put it and FEASIBILITY.md lists the sha256 of each file. `run_cohort.py` refuses to start if the sealed files changed or the run folder exists. `validate/compare_rerun.py run1 <run>` compares a new run with run1, but it writes results/rerun.json and refuses if that file exists, so run it on a copy of results/ and validate/. The 12 blocks of run1 took 175 s in total.

## Evidence labels

`actual local execution` (run1), `locally frozen` (PROTOCOL.md), `separately implemented local validation` (results/run1-validation.json), `clean rerun` (results/rerun.json), `locally QA checked` (the site), `awaiting deployment` (hosting).

## Limits

- 3 blocks of 20,000 records from 4 of the 8 Envmon files, not full tables.
- The paper does not map its tables T1 to T8 to files, so only orderings and gaps are compared with it.
- Newer library versions than the upstream code used (pandas 2.2.3, scikit-learn 1.6.1, scipy 1.15.3).
- COMPASS-E best k was above COMPASS-D best k on 10 of 12 blocks, unlike the paper's near-equal bars; this may come from the block setup.
- 1 table of 4, the only one with many columns, decides the verdict. Why COMPASS-D wins there was not checked.

## Licenses and credits

Our code: MIT (LICENSE). COMPASS code: Apache 2.0 per its README; no upstream file is copied here. Envmon data: CC BY 4.0. Details: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

This work was done with AI assistance and checked by the author. It is an independent study, not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
