# scripts

- `run_cohort.py <run_name>`: the sealed evaluation runner (12 blocks, 4 tables). Refuses to start if the seal is broken or `results/<run_name>` exists.
- `run_block.py`: evaluates one block; called by `run_cohort.py`.
- `analyze.py results/<run_name>`: prints the primary and secondary endpoints as JSON.
- `dev_baseline.py`: the development-slice baseline (first 20,000 records of the oil detectors table), run before the seal.
