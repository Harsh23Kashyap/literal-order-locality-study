"""Clean rerun of a subset of the sealed extension runs, into a new directory.

Runs scripts/run_one.py as a subprocess (nothing from src/ or scripts/ is imported here) with the
locked environment, bytecode writing off and a fresh empty pycache prefix so no existing .pyc is read.
The full 60-run rerun did not fit the 12-minute stage box; the subset and the full command are
recorded in results/rerun.json.
"""
import gzip
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BENCH = "../../cache/repos/study-027-LiteralSorting/benchmarks"
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
BUDGET = 50000
SUBSET = [
    ("aes-key-recovery-AES2-70-62-unsat.knf", "proximity_scrambled", 12, 0.5),
    ("aes-key-recovery-AES2-70-62-unsat.knf", "proximity", 0, 0.0),
    ("aes-key-recovery-AES2-70-62-unsat.knf", "natural", 0, 0.0),
    ("aes-key-recovery-AES2-70-62-unsat.knf", "proximity_reversed", 0, 0.0),
    ("aes-key-recovery-AES2-70-62-unsat.knf", "proximity_scrambled", 11, 1.0),
]


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def main(out_name):
    out_dir = os.path.join(PKG, "results", out_name)
    os.makedirs(os.path.join(out_dir, "receipts"))  # fails if the directory exists
    pycache = tempfile.mkdtemp(prefix="study027-pycache-")
    env = {"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": pycache,
           "PYTHONNOUSERSITE": "1"}
    with open(os.path.join(out_dir, "runs.jsonl"), "x") as res:
        for knf, arm, seed, frac in SUBSET:
            path = os.path.join(BENCH, knf)
            cmd = [PY, "-B", os.path.join(PKG, "scripts", "run_one.py"), "--knf", path, "--arm", arm,
                   "--seed", str(seed), "--fraction", str(frac), "--budget", str(BUDGET)]
            t0 = time.time()
            p = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=900)
            secs = round(time.time() - t0, 3)
            tag = f"{knf[:-4]}.{arm}.{frac}.{seed}"
            with gzip.open(os.path.join(out_dir, "receipts", tag + ".json.gz"), "xt") as fh:
                json.dump({"cmd": cmd, "env": env, "returncode": p.returncode, "seconds": secs,
                           "stdout": p.stdout, "stderr": p.stderr, "input_sha256": {path: sha256(path)}}, fh)
            row = json.loads(p.stdout) if p.returncode == 0 else {
                "knf": knf, "arm": arm, "seed": seed, "fraction": frac, "error": p.stderr[-500:]}
            row["wall_s"] = secs
            res.write(json.dumps(row) + "\n")
            res.flush()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "rerun-subset")
