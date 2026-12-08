"""Compare a clean rerun's block records with the sealed run under PROTOCOL.md's rule:
every byte count, k and silhouette must match exactly; only wall-clock seconds are excluded.

Usage: python validate/compare_rerun.py run1 run2 "<rerun command>"
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from validate_run import PKG, endpoint  # noqa: E402  (validator code, not producer code)

EXCLUDED = {"seconds"}


def flatten(x, prefix=""):
    if isinstance(x, dict):
        out = {}
        for k, v in x.items():
            if k not in EXCLUDED:
                out.update(flatten(v, f"{prefix}.{k}" if prefix else k))
        return out
    if isinstance(x, list):
        out = {}
        for i, v in enumerate(x):
            out.update(flatten(v, f"{prefix}[{i}]"))
        return out
    return {prefix: x}


def load(run):
    d = os.path.join(PKG, "results", run, "blocks")
    return {f: json.load(open(os.path.join(d, f))) for f in sorted(os.listdir(d))}


def main(a, b, command):
    ra, rb = load(a), load(b)
    diffs, compared = [], []
    if sorted(ra) != sorted(rb):
        diffs.append({"field": "block file set", a: sorted(ra), b: sorted(rb)})
    n_fields = 0
    for f in sorted(set(ra) & set(rb)):
        fa, fb = flatten(ra[f]), flatten(rb[f])
        n_fields += len(fa)
        for k in sorted(set(fa) | set(fb)):
            if fa.get(k) != fb.get(k):
                diffs.append({"field": f"{f}:{k}", a: fa.get(k), b: fb.get(k)})
    compared = ["blocks/*.json: every field (n_rows, n_columns, raw_csv_bytes, baseline, sibaco, per_column, "
                "compass_d/e best, best_k, lowsil, lowsil_k, sweeps[*].k/silhouette/n_groups/size)",
                "recomputed primary endpoint R_d per table, R_e, half-widths, verdict"]
    ea, ca, va = endpoint(list(ra.values()))
    eb, cb, vb = endpoint(list(rb.values()))
    for t in ea:
        for key in ("R_d", "R_e", "half_width_95"):
            if ea[t][key] != eb[t][key]:
                diffs.append({"field": f"endpoint {t} {key}", a: ea[t][key], b: eb[t][key]})
    if (ca, va) != (cb, vb):
        diffs.append({"field": "verdict", a: [ca, va], b: [cb, vb]})
    prog = [json.loads(line) for line in open(os.path.join(PKG, "results", b, "progress.jsonl")) if line.strip()]
    rec = {
        "label": "clean rerun",
        "environment": "same locked environment (environment/.venv from environment/uv.lock, no rebuild); "
                       "PYTHONDONTWRITEBYTECODE=1, python -B, PYTHONPYCACHEPREFIX pointed at an empty path so existing "
                       "__pycache__ was not read, PYTHONNOUSERSITE=1; new run directory results/" + b,
        "commands": [command],
        "compared": compared,
        "n_fields_compared": n_fields,
        "n_blocks": len(rb),
        "rerun_blocks_rc0": sum(p["returncode"] == 0 for p in prog),
        "excluded_fields": sorted(EXCLUDED) + ["receipts (contain timings)", "progress.jsonl seconds"],
        "tolerances": {"all compared fields": "exact (PROTOCOL.md Rerun tolerance)"},
        "recomputed_primary_endpoint": {t: eb[t]["R_d"] for t in eb},
        "verdict": vb,
        "matched": not diffs,
        "differences": diffs[:50],
        "n_differences": len(diffs),
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "n_fields": n_fields, "n_differences": len(diffs), "verdict": vb}))


if __name__ == "__main__":
    main(*sys.argv[1:4])
