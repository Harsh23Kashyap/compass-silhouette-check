"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


BLOCK_FIELDS = ("table", "block", "n_rows", "n_columns", "raw_csv_bytes", "baseline", "sibaco", "per_column",
                "compass_d_best", "compass_d_best_k", "compass_d_lowsil", "compass_d_lowsil_k",
                "compass_e_best", "compass_e_best_k", "compass_e_lowsil", "compass_e_lowsil_k")
SWEEP_FIELDS = ("k", "silhouette", "n_groups", "size")
TABLE_FIELDS = ("R_d", "tie_d", "baseline_pct", "sibaco_pct", "compass_d_best_pct", "compass_e_best_pct", "per_column_pct", "ordering_holds")


def block_files():
    d = os.path.join(PKG, "results", "run1", "blocks")
    return [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith(".json")]


def project_blocks():
    out = []
    for path in block_files():
        b = json.load(open(path))
        row = {k: b[k] for k in BLOCK_FIELDS}
        row["sweep_d"] = [{k: s[k] for k in SWEEP_FIELDS} for s in b["sweeps"]["compass_d"]]
        out.append(row)
    return out


def project_tables():
    a = json.load(open(os.path.join(PKG, "results", "run1", "analysis.json")))
    out = []
    for name in sorted(a["tables"]):
        row = {"table": name, **{k: a["tables"][name][k] for k in TABLE_FIELDS}}
        row["half_width_95"] = a["precision"][name]["half_width_95"]
        row["n_columns"] = a["precision"][name]["n_columns"]
        out.append(row)
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["blocks"] = project_blocks()
    data["tables"] = project_tables()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
