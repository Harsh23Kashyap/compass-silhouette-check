"""Independent validator for a cohort run directory (default results/run1).

Built from PROTOCOL.md and the released COMPASS size definition (a zip archive of a
pandas CSV written with index=False, header=True). Imports nothing from src/ or scripts/.

Usage: python validate/validate_run.py [run_name] [out_name]
"""
import copy
import hashlib
import io
import json
import math
import os
import sys
import zipfile

import pandas as pd

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.normpath(os.path.join(PKG, "..", "..", "cache", "datasets", "envmon-zenodo-14751777"))
BLOCK_ROWS = 20000
MARGIN = 0.02
T_2DF = 4.303
COHORT = {
    "measurements_oil_detectors.csv": (3, 4, 5),
    "measurements_cut_ws.csv": (0, 1, 2),
    "measurements_dust.csv": (0, 1, 2),
    "measurements_airquality.csv": (0, 1, 2),
}
NCOL = {"measurements_oil_detectors.csv": 8, "measurements_cut_ws.csv": 48,
        "measurements_dust.csv": 12, "measurements_airquality.csv": 15}
SHA256 = {
    "measurements_oil_detectors.csv": "2770ae03e7b7e9efa812f5698ed78ea5a10e92c2d2353c83715cdb0c9fa98598",
    "measurements_cut_ws.csv": "c6fef9668340617cbb3a3f87f482c08a18a4c0e91b74961aa14e73b5707541f2",
    "measurements_dust.csv": "fa1575299d83d029bec6eef1fb5df8f7815dabd7cbec30d80ded232f2d16c6bb",
    "measurements_airquality.csv": "86285ae1dd0d7d16d6e0593386e70123b9e01f780eb0eee0739c51d934b9e141",
}
RECOMPUTE_BLOCK = {t: b[0] for t, b in COHORT.items()}  # 1 block per table, as PROTOCOL.md requires
REL_TOL = 0.001


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def zip_size(text, method):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=method) as z:
        z.writestr("data.csv", text)
    return len(buf.getvalue())


def best_size(df):
    text = df.to_csv(index=False, header=True)
    return min(zip_size(text, m) for m in (zipfile.ZIP_DEFLATED, zipfile.ZIP_BZIP2, zipfile.ZIP_LZMA))


def endpoint(blocks):
    """R_d, R_e, half-widths and verdict recomputed from block records only."""
    out = {}
    for t in COHORT:
        rows = [b for b in blocks if b["table"] == t]
        rd = [b["per_column"] / b["compass_d_lowsil"] - 1 for b in rows]
        re_ = [b["per_column"] / b["compass_e_lowsil"] - 1 for b in rows]
        m = sum(rd) / len(rd)
        sd = math.sqrt(sum((x - m) ** 2 for x in rd) / (len(rd) - 1)) if len(rd) > 1 else float("nan")
        out[t] = {"R_d": m, "R_e": sum(re_) / len(re_), "R_d_blocks": rd, "sd": sd,
                  "half_width_95": T_2DF * sd / math.sqrt(len(rd)),
                  "lowsil_k_eq_ncol_d": sum(b["compass_d_lowsil_k"] == b["n_columns"] for b in rows),
                  "lowsil_k_eq_ncol_e": sum(b["compass_e_lowsil_k"] == b["n_columns"] for b in rows)}
    conclusive = [t for t in out if out[t]["half_width_95"] < 0.01]
    if len(conclusive) < 4:
        verdict = "inconclusive"
    elif all(abs(out[t]["R_d"]) < MARGIN for t in out):
        verdict = "supported"
    elif any(out[t]["R_d"] >= MARGIN for t in out):
        verdict = "refuted"
    else:
        verdict = "per-column smaller"
    return out, len(conclusive), verdict


def check_all(blocks, analysis):
    """Return a list of check dicts. Pure function of the loaded records."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    # split and membership
    got = sorted((b["table"], b["block"]) for b in blocks)
    want = sorted((t, k) for t, ks in COHORT.items() for k in ks)
    add("cohort membership equals PROTOCOL.md (12 blocks, oil_detectors 3 to 5)", got == want, f"{len(got)} blocks")
    add("no development-slice block (oil_detectors 0 to 2) in cohort",
        not any(b["table"] == "measurements_oil_detectors.csv" and b["block"] < 3 for b in blocks))
    add("every block has 20,000 rows", all(b["n_rows"] == BLOCK_ROWS for b in blocks))
    add("column counts match the tables", all(b["n_columns"] == NCOL[b["table"]] for b in blocks))

    # per-block identities
    bad = []
    for b in blocks:
        tag = f"{b['table']}#{b['block']}"
        n = b["n_columns"]
        for meth in ("compass_d", "compass_e"):
            sw = b["sweeps"][meth]
            ks = [s["k"] for s in sw]
            if ks != list(range(2, n + 1)):
                bad.append(f"{tag} {meth} sweep k not 2..{n} in order")
                continue
            sizes = [s["size"] for s in sw]
            if b[f"{meth}_best"] != min(sizes):
                bad.append(f"{tag} {meth}_best != min sweep size")
            if b[f"{meth}_best_k"] != ks[sizes.index(min(sizes))]:
                bad.append(f"{tag} {meth}_best_k wrong")
            sil = [s["silhouette"] for s in sw]
            lk = ks[sil.index(min(sil))]  # ties go to the smaller k
            if b[f"{meth}_lowsil_k"] != lk:
                bad.append(f"{tag} {meth}_lowsil_k {b[meth + '_lowsil_k']} != recomputed {lk}")
            if b[f"{meth}_lowsil"] != sizes[ks.index(lk)]:
                bad.append(f"{tag} {meth}_lowsil size != sweep size at lowsil k")
            if b[f"{meth}_best"] > b[f"{meth}_lowsil"]:
                bad.append(f"{tag} {meth} best above lowsil")
            if any(s["n_groups"] > s["k"] or s["n_groups"] < 1 for s in sw):
                bad.append(f"{tag} {meth} n_groups outside 1..k")
        if not all(0 < b[f] < b["raw_csv_bytes"] for f in ("baseline", "sibaco", "per_column", "compass_d_best", "compass_e_best")):
            bad.append(f"{tag} a size is not between 0 and the raw CSV size")
    add("per-block identities (best = min sweep, lowsil k = argmin silhouette with smaller-k ties, lowsil size, k range)",
        not bad, "; ".join(bad[:5]) or f"{len(blocks)} blocks x 2 methods")

    # primary endpoint and every reported count against analysis.json
    rec, n_conc, verdict = endpoint(blocks)
    diffs = []
    if analysis.get("n_blocks") != len(blocks):
        diffs.append("n_blocks")
    if analysis.get("n_tables") != len(rec):
        diffs.append("n_tables")
    if analysis.get("n_conclusive_tables") != n_conc:
        diffs.append("n_conclusive_tables")
    for t, r in rec.items():
        a, p = analysis["tables"][t], analysis["precision"][t]
        for key, val in (("R_d", r["R_d"]), ("R_e", r["R_e"])):
            if not math.isclose(a[key], val, rel_tol=1e-9, abs_tol=1e-12):
                diffs.append(f"{t} {key}")
        if a["tie_d"] != (abs(r["R_d"]) < MARGIN):
            diffs.append(f"{t} tie_d")
        if a["lowsil_k_is_ncol_d"] != r["lowsil_k_eq_ncol_d"] or a["lowsil_k_is_ncol_e"] != r["lowsil_k_eq_ncol_e"]:
            diffs.append(f"{t} lowsil_k_is_ncol counts")
        if any(not math.isclose(x, y, rel_tol=1e-9, abs_tol=1e-12) for x, y in zip(p["R_d_blocks"], r["R_d_blocks"])) \
                or len(p["R_d_blocks"]) != len(r["R_d_blocks"]):
            diffs.append(f"{t} R_d_blocks (values or order)")
        if not math.isclose(p["half_width_95"], r["half_width_95"], rel_tol=1e-6):
            diffs.append(f"{t} half_width_95")
        if p["precise"] != (r["half_width_95"] < 0.01):
            diffs.append(f"{t} precise")
        rows = sorted((b for b in blocks if b["table"] == t), key=lambda b: b["block"])
        if p["lowsil_k_d"] != [b["compass_d_lowsil_k"] for b in rows] or p["best_k_d"] != [b["compass_d_best_k"] for b in rows]:
            diffs.append(f"{t} k lists")
        pct = {"baseline_pct": "baseline", "sibaco_pct": "sibaco", "per_column_pct": "per_column",
               "compass_d_best_pct": "compass_d_best", "compass_e_best_pct": "compass_e_best"}
        for k, f in pct.items():
            v = sum(100 * b[f] / b["raw_csv_bytes"] for b in rows) / len(rows)
            if not math.isclose(a[k], v, rel_tol=1e-9):
                diffs.append(f"{t} {k}")
        order = all(min(b["compass_d_best"], b["compass_e_best"]) < min(b["baseline"], b["sibaco"]) for b in rows)
        if a["ordering_holds"] != order:
            diffs.append(f"{t} ordering_holds")
    md = sum(r["lowsil_k_eq_ncol_d"] for r in rec.values())
    me = sum(r["lowsil_k_eq_ncol_e"] for r in rec.values())
    if analysis.get("mechanism_d_blocks_lowsil_k_eq_ncol") != md or analysis.get("mechanism_e_blocks_lowsil_k_eq_ncol") != me:
        diffs.append("mechanism counts")
    if not str(analysis.get("verdict", "")).startswith(verdict):
        diffs.append(f"verdict (recomputed {verdict})")
    add("analysis.json matches recomputed primary endpoint, counts and verdict", not diffs, "; ".join(diffs[:6]) or
        f"verdict {verdict}; conclusive {n_conc} of 4; mechanism D {md} of 12, E {me} of 12")
    return checks, rec, n_conc, verdict, md, me


def raw_recompute(blocks):
    """Recompute BASELINE, per-column and raw CSV bytes from the raw CSV for 1 block per table."""
    checks = []
    for t, k in RECOMPUTE_BLOCK.items():
        path = os.path.join(DATA, t)
        h = sha256(path)
        checks.append({"name": f"sha256 {t} matches FEASIBILITY.md", "ok": h == SHA256[t], "detail": h[:16]})
        df = pd.read_csv(path).iloc[k * BLOCK_ROWS:(k + 1) * BLOCK_ROWS].reset_index(drop=True)
        b = next(x for x in blocks if x["table"] == t and x["block"] == k)
        raw = len(df.to_csv(index=False, header=True).encode())
        base = best_size(df)
        perc = sum(best_size(df[[c]]) for c in df.columns)
        rb, rp = abs(base / b["baseline"] - 1), abs(perc / b["per_column"] - 1)
        checks.append({"name": f"{t} block {k}: raw CSV bytes, BASELINE and per-column from raw data",
                       "ok": raw == b["raw_csv_bytes"] and rb <= REL_TOL and rp <= REL_TOL,
                       "detail": f"raw {raw} vs {b['raw_csv_bytes']}; baseline {base} vs {b['baseline']} ({rb:.5%}); "
                                 f"per_column {perc} vs {b['per_column']} ({rp:.5%})"})
    return checks


def corruption_tests(blocks, analysis):
    def rejected(bl, an):
        return not all(c["ok"] for c in check_all(bl, an)[0])

    tests = []
    b = copy.deepcopy(blocks)
    sw = b[0]["sweeps"]["compass_d"]
    sw[0], sw[1] = sw[1], sw[0]
    tests.append({"name": "reorder: swap two sweep rows in one block", "rejected": rejected(b, analysis)})
    a = copy.deepcopy(analysis)
    t = "measurements_dust.csv"
    a["precision"][t]["R_d_blocks"] = a["precision"][t]["R_d_blocks"][::-1]
    tests.append({"name": "reorder: reverse per-block R_d list for one table", "rejected": rejected(blocks, a)})
    b = copy.deepcopy(blocks)
    i = next(j for j, x in enumerate(b) if x["table"] == "measurements_cut_ws.csv")
    b[i]["per_column"] = int(b[i]["per_column"] * 0.95)
    tests.append({"name": "score change: per_column of one cut_ws block down 5 percent", "rejected": rejected(b, analysis)})
    b = copy.deepcopy(blocks)
    b[0]["sweeps"]["compass_d"][-1]["silhouette"] = 0.5
    tests.append({"name": "score change: silhouette at k = column count set to 0.5", "rejected": rejected(b, analysis)})
    b = copy.deepcopy(blocks)
    j = next(j for j, x in enumerate(b) if x["table"] == "measurements_oil_detectors.csv")
    b[j]["block"] = 0
    tests.append({"name": "membership change: an oil_detectors block relabelled as development block 0", "rejected": rejected(b, analysis)})
    tests.append({"name": "membership change: one block dropped", "rejected": rejected(blocks[1:], analysis)})
    a = copy.deepcopy(analysis)
    a["tables"]["measurements_cut_ws.csv"]["tie_d"] = True
    tests.append({"name": "label flip: cut_ws tie_d set to true", "rejected": rejected(blocks, a)})
    a = copy.deepcopy(analysis)
    a["verdict"] = "supported: per-column ties COMPASS-D on all tables"
    tests.append({"name": "label flip: verdict changed to supported", "rejected": rejected(blocks, a)})
    b = copy.deepcopy(blocks)
    x = [k for k, v in enumerate(b) if v["table"] == "measurements_dust.csv"][0]
    y = [k for k, v in enumerate(b) if v["table"] == "measurements_airquality.csv"][0]
    b[x]["table"], b[y]["table"] = b[y]["table"], b[x]["table"]
    tests.append({"name": "label flip: table labels of two blocks swapped", "rejected": rejected(b, analysis)})
    return tests


def main(run="run1", out_name=None):
    run_dir = os.path.join(PKG, "results", run)
    files = sorted(os.listdir(os.path.join(run_dir, "blocks")))
    blocks = [json.load(open(os.path.join(run_dir, "blocks", f))) for f in files]
    analysis_path = os.path.join(run_dir, "analysis.json")
    analysis = json.load(open(analysis_path))
    inputs = {os.path.relpath(os.path.join(run_dir, "blocks", f), PKG): sha256(os.path.join(run_dir, "blocks", f)) for f in files}
    inputs[os.path.relpath(analysis_path, PKG)] = sha256(analysis_path)
    checks, rec, n_conc, verdict, md, me = check_all(blocks, analysis)
    receipts = sorted(os.listdir(os.path.join(run_dir, "receipts")))
    checks.append({"name": "one receipt per block", "ok": len(receipts) == len(blocks) == 12, "detail": f"{len(receipts)} receipts"})
    prog = [json.loads(line) for line in open(os.path.join(run_dir, "progress.jsonl")) if line.strip()]
    checks.append({"name": "progress.jsonl: 12 entries, all rc 0, none timed out",
                   "ok": len(prog) == 12 and all(p["returncode"] == 0 and not p["timed_out"] for p in prog), "detail": f"{len(prog)} entries"})
    checks += raw_recompute(blocks)
    tests = corruption_tests(blocks, analysis)
    rec_out = {
        "validator": "validate/validate_run.py",
        "inputs": inputs,
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {"primary_endpoint": {t: r["R_d"] for t, r in rec.items()},
                       "half_width_95": {t: r["half_width_95"] for t, r in rec.items()},
                       "R_e": {t: r["R_e"] for t, r in rec.items()},
                       "n_conclusive_tables": n_conc, "verdict": verdict,
                       "mechanism_d_blocks_lowsil_k_eq_ncol": md, "mechanism_e_blocks_lowsil_k_eq_ncol": me},
    }
    if out_name == "dry":
        print(json.dumps(rec_out["checks"], indent=1))
        return
    out = os.path.join(PKG, "results", out_name or f"{run}-validation.json")
    with open(out, "x") as f:
        json.dump(rec_out, f, indent=1)
    print(json.dumps({"passed": rec_out["passed"], "failed_checks": [c for c in checks if not c["ok"]],
                      "not_rejected": [t["name"] for t in tests if not t["rejected"]], "verdict": verdict}, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3])
