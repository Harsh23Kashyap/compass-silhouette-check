"""Development-slice baseline: first 20,000 records of the oil detectors table."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from compass_repro import evaluate_table, read_block  # noqa: E402
from prt.integrity import open_new  # noqa: E402

DATA = os.path.join(PKG, "..", "..", "cache", "datasets", "envmon-zenodo-14751777")

if __name__ == "__main__":
    out = os.path.join(PKG, "results", "dev", "baseline-oil_detectors-block0.json")
    started = time.time()
    df = read_block(os.path.join(DATA, "measurements_oil_detectors.csv"), 0, 20000)
    rec = evaluate_table(df)
    rec["table"] = "measurements_oil_detectors.csv"
    rec["block"] = 0
    rec["seconds"] = round(time.time() - started, 2)
    with open_new(out) as f:
        json.dump(rec, f, indent=1)
    summary = {k: v for k, v in rec.items() if k != "sweeps"}
    print(json.dumps(summary, indent=1))
