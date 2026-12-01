"""Compare results/rerun-subset against results/extension by the PROTOCOL.md rerun tolerance; write results/rerun.json."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EXACT = ["status", "conflicts", "n_vars", "n_clauses", "budget"]
LOC_TOL = 1e-12
FULL_CMD = ("cd ../../toolkit && python3 -m prt heavy -- "
            "/usr/bin/env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/tmp/study027-rerun-pycache "
            "./environment/.venv/bin/python -B "
            "./scripts/extension.py rerun-full")


def key(r):
    return (r["knf"], r["arm"], r["seed"], r["fraction"])


def load(path):
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def main(name, out="rerun.json"):
    orig = {key(r): r for r in load(os.path.join(PKG, "results", "extension", "runs.jsonl"))}
    new = load(os.path.join(PKG, "results", name, "runs.jsonl"))
    diffs = []
    for r in new:
        o = orig.get(key(r))
        if o is None or "error" in r:
            diffs.append({"run": list(key(r)), "field": "presence or error", "rerun": r.get("error")})
            continue
        for f in EXACT:
            if r.get(f) != o.get(f):
                diffs.append({"run": list(key(r)), "field": f, "original": o.get(f), "rerun": r.get(f)})
        if abs(r["locality"] - o["locality"]) > LOC_TOL:
            diffs.append({"run": list(key(r)), "field": "locality", "original": o["locality"], "rerun": r["locality"]})
    rec = {"label": "clean rerun",
           "environment": ("the locked environment/.venv (no rebuild), python -B with PYTHONDONTWRITEBYTECODE=1 and an "
                           "empty PYTHONPYCACHEPREFIX, PATH=/usr/bin:/bin, PYTHONNOUSERSITE=1"),
           "commands": ["cd ../../toolkit && python3 -m prt heavy -- "
                        "/usr/bin/python3 ./"
                        f"validate/rerun_subset.py {name}",
                        f"python3 validate/compare_rerun.py {name}"],
           "scope": {"runs_rerun": len(new), "of": len(orig),
                     "runs": [list(key(r)) for r in new],
                     "why_partial": ("the sealed run took 73 minutes for 60 runs; the stage box was 12 minutes, so "
                                     "this rerun covers the one finished run plus every control arm on that formula "
                                     "(Proximity, Natural, reversed Proximity) and one f = 1.0 run")},
           "compared": [f"runs.jsonl[*].{f}" for f in EXACT] + ["runs.jsonl[*].locality"],
           "excluded_fields": ["order_cpu_s", "solve_cpu_s", "wall_s"],
           "tolerances": {"locality": LOC_TOL, **{f: "exact" for f in EXACT}},
           "matched": not diffs and len(new) > 0, "differences": diffs,
           "unrun": {"what": f"the other {len(orig) - len(new)} of {len(orig)} runs, all 4 formulas", "command": FULL_CMD,
                     "caveat": ("scripts/extension.py passes only PATH to each run_one.py child, so the bytecode "
                                "settings in this command do not reach the children; delete src/__pycache__ and "
                                "scripts/__pycache__ first or extend rerun_subset.py SUBSET to all 60 runs")}}
    with open(os.path.join(PKG, "results", out), "x") as fh:
        json.dump(rec, fh, indent=1)
    print(json.dumps({"matched": rec["matched"], "runs": len(new), "differences": diffs}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "rerun-subset", sys.argv[2] if len(sys.argv) > 2 else "rerun.json")
