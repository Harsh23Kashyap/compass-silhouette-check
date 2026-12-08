# Environment

Fresh machine setup (macOS or Linux, CPU only, no Docker):

1. Install uv (https://docs.astral.sh/uv/).
2. From this folder run `uv sync`. It reads pyproject.toml and the pinned uv.lock and builds `.venv/`.
3. Download the 4 Envmon files listed in FEASIBILITY.md from Zenodo record 14751777 into `cache/datasets/envmon-zenodo-14751777/` (two levels above the package, under the research root) and check their sha256.
4. Check: `.venv/bin/python -m pytest -q ../tests`.

The evaluation runner is `scripts/run_cohort.py`; it refuses to start unless `results/freeze.json` matches the sealed files.
