"""Sealed extension run: scrambled-Proximity dose response on the held-out evaluation cohort."""
import json
import os
import sys

TOOLKIT = "../../toolkit"
sys.path.insert(0, TOOLKIT)
from prt import integrity  # noqa: E402

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BENCH = "../../cache/repos/study-027-LiteralSorting/benchmarks"
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
COHORT = ["aes-key-recovery-AES2-70-62-sat.knf", "aes-key-recovery-AES2-70-62-unsat.knf",
          "drmx-cryptogen-wolfram72_1-sat.knf", "drmx-cryptogen-wolfram72_1-unsat.knf"]
FRACTIONS = [0.05, 0.2, 0.5, 1.0]
SEEDS = [11, 12, 13]
BUDGET = 50000


def plan():
    jobs = []
    for knf in COHORT:
        jobs.append((knf, "proximity", 0, 0.0))
        for frac in FRACTIONS:
            for seed in SEEDS:
                jobs.append((knf, "proximity_scrambled", seed, frac))
        jobs.append((knf, "natural", 0, 0.0))
        jobs.append((knf, "proximity_reversed", 0, 0.0))
    return jobs


def main(out_name="extension"):
    changed = integrity.check_seal(PKG)
    if changed:
        raise SystemExit(f"seal check failed: {changed}")
    out_dir = os.path.join(PKG, "results", out_name)
    if os.path.exists(out_dir):
        raise SystemExit(f"{out_dir} exists; results are never overwritten, use a new run directory")
    os.makedirs(os.path.join(out_dir, "receipts"))
    with integrity.open_new(os.path.join(out_dir, "runs.jsonl")) as res:
        for knf, arm, seed, frac in plan():
            tag = f"{knf[:-4]}.{arm}.{frac}.{seed}"
            path = os.path.join(BENCH, knf)
            cmd = [PY, os.path.join(PKG, "scripts", "run_one.py"), "--knf", path, "--arm", arm, "--seed", str(seed),
                   "--fraction", str(frac), "--budget", str(BUDGET)]
            rec = integrity.run_with_receipt(cmd, os.path.join(out_dir, "receipts", tag + ".json.gz"),
                                             timeout=900, env={"PATH": "/usr/bin:/bin"}, inputs=[path])
            row = json.loads(rec["stdout"]) if rec["returncode"] == 0 else {
                "knf": knf, "arm": arm, "seed": seed, "fraction": frac, "error": rec["stderr"][-500:]}
            row["wall_s"] = rec["seconds"]
            res.write(json.dumps(row) + "\n")
            res.flush()
            integrity.append_progress(os.path.join(out_dir, "progress.jsonl"), {"done": tag})


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "extension")
