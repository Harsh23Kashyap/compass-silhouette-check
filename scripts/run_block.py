"""Evaluate one row block of one table and write its JSON. Called by run_cohort.py."""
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

BLOCK_ROWS = 20000

if __name__ == "__main__":
    path, block, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    started = time.time()
    df = read_block(path, block, BLOCK_ROWS)
    if len(df) != BLOCK_ROWS:
        sys.exit(f"block {block} of {path} has {len(df)} rows, expected {BLOCK_ROWS}")
    rec = evaluate_table(df)
    rec.update(table=os.path.basename(path), block=block, seconds=round(time.time() - started, 2))
    with open_new(out) as f:
        json.dump(rec, f, indent=1)
