"""Check a block export from the bench against the site's data.json. Exit 0 only if every exported value matches."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]
FIELDS = ("raw_csv_bytes", "baseline", "sibaco", "per_column", "compass_d_lowsil", "compass_d_lowsil_k", "compass_d_best", "compass_d_best_k")


def check_block(entry, blocks, label):
    problems = []
    src = blocks.get((entry.get("table"), entry.get("block")))
    if src is None:
        return [f"{label}: no block {entry.get('table')} {entry.get('block')} in data.json"]
    for f in FIELDS:
        if entry.get(f) != src[f]:
            problems.append(f"{label}: {f} is {entry.get(f)}, data.json has {src[f]}")
    ratio = src["per_column"] / src["compass_d_lowsil"] - 1
    if abs(entry.get("per_column_vs_compass_d", 1e9) - ratio) > 1e-12:
        problems.append(f"{label}: per_column_vs_compass_d does not match the recomputed ratio")
    return problems


def main(path):
    exp = json.load(open(path))
    data_path = next(p for p in DATA_CANDIDATES if os.path.exists(p))
    data = json.load(open(data_path))
    problems = []
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version does not match data.json")
    ids = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= ids:
        problems.append("claim_ids missing or not in data.json")
    blocks = {(b["table"], b["block"]): b for b in data["blocks"]}
    problems += check_block(exp.get("selected") or {}, blocks, "selected")
    if exp.get("compare"):
        problems += check_block(exp["compare"], blocks, "compare")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", os.path.basename(path))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
