import os
import subprocess
import sys

import numpy as np
import pandas as pd
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import compass_repro as cr  # noqa: E402
from analyze import analyze, rel  # noqa: E402


def toy():
    rng = np.random.default_rng(0)
    n = 500
    return pd.DataFrame({"id": np.arange(n), "const": 1, "a": rng.normal(size=n).round(3),
                         "b": rng.integers(0, 3, n), "s": rng.choice(["x", "y"], n)})


def test_zip_size_is_deterministic_and_smaller_for_repetitive_data():
    data = b"abc," * 5000
    assert cr.zip_size(data, "lzma") == cr.zip_size(data, "lzma")
    assert cr.zip_size(data, "deflate") < len(data)


def test_silhouette_is_zero_when_k_equals_column_count():
    feats = np.arange(5, dtype=float).reshape(-1, 1)
    _, sil = cr.cluster(feats, 5, 5)
    assert sil == 0.0


def test_evaluate_table_fields_and_bounds():
    r = cr.evaluate_table(toy())
    for key in ("baseline", "sibaco", "per_column", "compass_d_best", "compass_e_best",
                "compass_d_lowsil", "compass_e_lowsil"):
        assert 0 < r[key] < r["raw_csv_bytes"]
    assert r["compass_d_best"] <= r["compass_d_lowsil"]
    assert r["compass_e_best"] <= r["compass_e_lowsil"]
    assert [x["k"] for x in r["sweeps"]["compass_e"]] == list(range(2, 6))


def test_groups_cover_every_column_once():
    cols = ["a", "b", "c", "d"]
    groups = cr.groups_from_labels(cols, [1, 0, 1, 2])
    assert sorted(sum(groups, [])) == cols


def test_rel():
    assert rel(102, 100) == pytest.approx(0.02)


def test_runner_refuses_existing_run_dir(tmp_path):
    os.makedirs(os.path.join(PKG, "results"), exist_ok=True)
    proc = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run_cohort.py"), "dev"],
                          capture_output=True, text=True)
    assert proc.returncode != 0


def test_analyze_inconclusive_below_four_tables(tmp_path):
    import json
    os.makedirs(tmp_path / "blocks")
    r = cr.evaluate_table(toy())
    r.update(table="t.csv", block=0)
    (tmp_path / "blocks" / "t.json").write_text(json.dumps(r))
    assert analyze(str(tmp_path))["verdict"] == "inconclusive"
