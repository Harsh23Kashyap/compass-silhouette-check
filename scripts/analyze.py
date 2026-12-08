"""Primary and secondary endpoints from a run directory, as fixed in PROTOCOL.md."""
import glob
import json
import os
import sys

MARGIN = 0.02


def rel(a, b):
    return (a - b) / b


def analyze(run_dir):
    blocks = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(run_dir, "blocks", "*.json")))]
    tables = {}
    for r in blocks:
        tables.setdefault(r["table"], []).append(r)
    out = {"n_blocks": len(blocks), "n_tables": len(tables), "margin": MARGIN, "tables": {}}
    for t, rs in sorted(tables.items()):
        n = len(rs)
        r_d = sum(rel(r["per_column"], r["compass_d_lowsil"]) for r in rs) / n
        r_e = sum(rel(r["per_column"], r["compass_e_lowsil"]) for r in rs) / n
        out["tables"][t] = {
            "n_blocks": n,
            "R_d": r_d,
            "R_e": r_e,
            "tie_d": abs(r_d) < MARGIN,
            "lowsil_k_is_ncol_d": sum(r["compass_d_lowsil_k"] == r["n_columns"] for r in rs),
            "lowsil_k_is_ncol_e": sum(r["compass_e_lowsil_k"] == r["n_columns"] for r in rs),
            "baseline_pct": sum(r["baseline"] / r["raw_csv_bytes"] for r in rs) / n * 100,
            "sibaco_pct": sum(r["sibaco"] / r["raw_csv_bytes"] for r in rs) / n * 100,
            "compass_d_best_pct": sum(r["compass_d_best"] / r["raw_csv_bytes"] for r in rs) / n * 100,
            "compass_e_best_pct": sum(r["compass_e_best"] / r["raw_csv_bytes"] for r in rs) / n * 100,
            "per_column_pct": sum(r["per_column"] / r["raw_csv_bytes"] for r in rs) / n * 100,
            "ordering_holds": all(min(r["compass_d_best"], r["compass_e_best"]) < min(r["baseline"], r["sibaco"]) for r in rs),
        }
    ties = sum(v["tie_d"] for v in out["tables"].values())
    clustering_wins = sum(v["R_d"] >= MARGIN for v in out["tables"].values())
    if out["n_tables"] < 4:
        verdict = "inconclusive"
    elif ties == out["n_tables"]:
        verdict = "supported: per-column ties COMPASS-D lowest-silhouette on every table"
    elif clustering_wins >= 1:
        verdict = "refuted: clustering beats per-column by at least the margin on at least one table"
    else:
        verdict = "per-column smaller than COMPASS-D by more than the margin on some table"
    out["verdict"] = verdict
    return out


if __name__ == "__main__":
    print(json.dumps(analyze(sys.argv[1]), indent=1))
