# Feasibility

Checked 2026-12-05 on an Apple silicon laptop, CPU only.

## Tools

- uv 0.11.31 (Homebrew). Environment Python: CPython 3.13.14 chosen by uv.
- Pinned packages (environment/pyproject.toml, locked in environment/uv.lock, sha256 95aca9c6b67ac80c844e3a4ebf99b91478bbbcadc646f0eca8da006ee2978267): numpy 2.2.6, pandas 2.2.3, scipy 1.15.3, scikit-learn 1.6.1, pytest 8.3.5.
- Upstream pins differ (pandas about 1.5.2, scipy about 1.10.0, scikit-learn about 1.4.2). Recorded as a setting difference in BASELINE_FIDELITY.md.

## Install commands used

```
cd environment
uv lock
uv sync
```

## Inputs

Envmon dataset, Zenodo record 14751777 (CC BY 4.0), downloaded from `https://zenodo.org/api/records/14751777/files/<name>/content` into the shared cache `cache/datasets/envmon-zenodo-14751777/`. md5 matched the Zenodo listing for all 4 files.

| File | Bytes | Records | Columns | sha256 |
|---|---|---|---|---|
| measurements_oil_detectors.csv | 27,353,992 | 423,744 | 8 | 2770ae03e7b7e9efa812f5698ed78ea5a10e92c2d2353c83715cdb0c9fa98598 |
| measurements_cut_ws.csv | 27,540,748 | 99,525 | 48 | c6fef9668340617cbb3a3f87f482c08a18a4c0e91b74961aa14e73b5707541f2 |
| measurements_dust.csv | 40,228,785 | 368,471 | 12 | fa1575299d83d029bec6eef1fb5df8f7815dabd7cbec30d80ded232f2d16c6bb |
| measurements_airquality.csv | 33,643,592 | 297,787 | 15 | 86285ae1dd0d7d16d6e0593386e70123b9e01f780eb0eee0739c51d934b9e141 |

Not downloaded: measurements_basic.csv (191,281,067 bytes), measurements_cut_processed.csv (159,692,520), measurements_meteorology.csv (116,698,186), battery.csv (116,616,817).

Code reference: github.com/Rinnoco/compass_com at commit 1c42fe9cb632d1ba13c3a0f32b3af1709a62854a, kept in private/; the package reimplements the size pipeline in src/compass_repro.py.

## Preflight

- `environment/.venv/bin/python -m pytest -q tests`: 7 passed in 1.15 s.
- Development baseline on one 20,000-record block of an 8-column table: 2.06 s inside the script, 12.99 s wall time including interpreter start and the full-file read.
- Cost estimate for the evaluation cohort (12 blocks): the 48-column table sweeps k from 2 to 48 for 2 methods, so about 94 partitions of a block of about 5 MB, each compressed with 3 schemes. Estimated under 10 minutes per block for that table and under 30 minutes in total. This is an estimate, not a measurement.
