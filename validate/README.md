# validate

Neither script imports from `src/` or `scripts/`.

- `validate_run.py <run_name> [out_name|dry]`: recomputes the endpoint, half-widths, verdict and mechanism counts from the block JSONs, recomputes BASELINE and per-column sizes from the raw CSV for 1 block per table, and runs 9 corruption tests. `dry` prints the checks and writes nothing. It never overwrites an existing output file.
- `compare_rerun.py <run_a> <run_b> "<command>"`: compares every block field except `seconds` between two runs and writes results/rerun.json (refuses if it exists).
