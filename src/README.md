# src

`compass_repro.py` reimplements the COMPASS size pipeline from github.com/Rinnoco/compass_com at commit 1c42fe9: BASELINE, SIBACO, per-column, and COMPASS-D and COMPASS-E over a k sweep from 2 to the column count. Zip sizes are measured in memory. It is sealed by results/freeze.json; editing it breaks the seal and `scripts/run_cohort.py` then refuses to run.
