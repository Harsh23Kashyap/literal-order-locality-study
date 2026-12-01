"""Development-slice baseline: Natural, Occur, Random (seed 1) and Proximity on the Figure 7 formula pair."""
import json
import os
import sys

TOOLKIT = "../../toolkit"
sys.path.insert(0, TOOLKIT)
from prt import integrity  # noqa: E402

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BENCH = "../../cache/repos/study-027-LiteralSorting/benchmarks"
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
DEV = ["extension-enforcement-extension-enforcement_strict_com_100_0.05_4_20_3-unsat.knf",
       "extension-enforcement-extension-enforcement_strict_com_100_0.05_4_20_3-sat.knf"]
ARMS = [("natural", 0), ("occur", 0), ("random", 1), ("proximity", 0)]
BUDGET = 200000


def main():
    out_dir = os.path.join(PKG, "results", "baseline")
    os.makedirs(os.path.join(out_dir, "receipts"), exist_ok=True)
    results_path = os.path.join(out_dir, "baseline.jsonl")
    with integrity.open_new(results_path) as res:
        for knf in DEV:
            for arm, seed in ARMS:
                tag = f"{knf[:-4]}.{arm}.{seed}"
                path = os.path.join(BENCH, knf)
                cmd = [PY, os.path.join(PKG, "scripts", "run_one.py"), "--knf", path, "--arm", arm,
                       "--seed", str(seed), "--budget", str(BUDGET)]
                rec = integrity.run_with_receipt(cmd, os.path.join(out_dir, "receipts", tag + ".json.gz"),
                                                 timeout=900, env={"PATH": "/usr/bin:/bin"}, inputs=[path])
                row = json.loads(rec["stdout"]) if rec["returncode"] == 0 else {"knf": knf, "arm": arm, "error": rec["stderr"][-500:]}
                row["wall_s"] = rec["seconds"]
                res.write(json.dumps(row) + "\n")
                res.flush()
                integrity.append_progress(os.path.join(out_dir, "progress.jsonl"), {"done": tag})
                print(json.dumps(row), flush=True)


if __name__ == "__main__":
    main()
