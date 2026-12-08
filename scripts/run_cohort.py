"""Sealed runner for the evaluation cohort. Refuses to start if the seal is broken or results exist."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt.integrity import append_progress, check_seal, run_with_receipt  # noqa: E402

DATA = os.path.normpath(os.path.join(PKG, "..", "..", "cache", "datasets", "envmon-zenodo-14751777"))
COHORT = [
    ("measurements_oil_detectors.csv", (3, 4, 5)),
    ("measurements_cut_ws.csv", (0, 1, 2)),
    ("measurements_dust.csv", (0, 1, 2)),
    ("measurements_airquality.csv", (0, 1, 2)),
]


def main(run_name="run1"):
    broken = check_seal(PKG)
    if broken:
        sys.exit(f"seal check failed: {broken}")
    run_dir = os.path.join(PKG, "results", run_name)
    if os.path.exists(run_dir):
        sys.exit(f"{run_dir} exists; results are never overwritten, use a new run name")
    os.makedirs(os.path.join(run_dir, "blocks"))
    os.makedirs(os.path.join(run_dir, "receipts"))
    py = os.path.join(PKG, "environment", ".venv", "bin", "python")
    progress = os.path.join(run_dir, "progress.jsonl")
    for table, blocks in COHORT:
        src = os.path.join(DATA, table)
        for b in blocks:
            stem = f"{table.replace('.csv', '')}-block{b}"
            out = os.path.join(run_dir, "blocks", stem + ".json")
            rec = run_with_receipt([py, os.path.join(HERE, "run_block.py"), src, str(b), out],
                                   os.path.join(run_dir, "receipts", stem + ".json.gz"), timeout=1800, inputs=(src,))
            append_progress(progress, {"table": table, "block": b, "returncode": rec["returncode"],
                                       "seconds": rec["seconds"], "timed_out": rec["timed_out"]})
            print(json.dumps({"table": table, "block": b, "rc": rec["returncode"], "s": rec["seconds"]}), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:2])
