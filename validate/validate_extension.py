"""Separate validator for the sealed extension run (results/extension).

Recomputes the primary endpoint (per-formula Spearman rho between f and log10(capped conflicts + 1),
one-sided permutation p, resolved and verdict), the mechanism check and the reported counts from
runs.jsonl and the gzip receipts, using only the standard library and PROTOCOL.md. It does not import
anything from src/ or scripts/. Writes results/extension-validation.json.
"""
import copy
import glob
import gzip
import hashlib
import json
import math
import os
import random

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EXT = os.path.join(PKG, "results", "extension")
BENCH = "../../cache/repos/study-027-LiteralSorting/benchmarks"
BUDGET = 50000
FRACTIONS = [0.05, 0.2, 0.5, 1.0]
SEEDS = [11, 12, 13]
N_PERM = 10000
P_TOL = 0.02  # our permutation stream differs from the producer's; rho and the verdict must match exactly
COHORT_SHA = {  # FEASIBILITY.md
    "aes-key-recovery-AES2-70-62-sat.knf": "73d2602e241e2b79c81db00844b8f14f2cdbde4134a97bc8b0e6adc95f84d5fc",
    "aes-key-recovery-AES2-70-62-unsat.knf": "c7eede644d28e04f430aeb59ffe9ce811b75c78dd5e70e2adc52b4e953ec73b7",
    "drmx-cryptogen-wolfram72_1-sat.knf": "b7e48ceb9303a33f820d795bca94b58216017d878749868cbf198e30eec9a5ca",
    "drmx-cryptogen-wolfram72_1-unsat.knf": "c0964756694c722115480880f5f366c716b950b4f142b5999f7dade0312c32f2",
}


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def plan():
    jobs = []
    for knf in COHORT_SHA:
        jobs.append((knf, "proximity", 0, 0.0))
        jobs += [(knf, "proximity_scrambled", s, f) for f in FRACTIONS for s in SEEDS]
        jobs += [(knf, "natural", 0, 0.0), (knf, "proximity_reversed", 0, 0.0)]
    return jobs


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    if sa == 0 or sb == 0:
        return None
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)


def spearman(x, y):
    return pearson(ranks(x), ranks(y))


def perm_p(x, y, rho):
    rng = random.Random(0)
    ys = list(y)
    hits = 0
    for _ in range(N_PERM):
        rng.shuffle(ys)
        r = spearman(x, ys)
        if r is not None and r >= rho - 1e-12:
            hits += 1
    return (hits + 1) / (N_PERM + 1)


def load():
    with open(os.path.join(EXT, "runs.jsonl")) as fh:
        rows = [json.loads(line) for line in fh if line.strip()]
    receipts = {}
    for p in sorted(glob.glob(os.path.join(EXT, "receipts", "*.json.gz"))):
        with gzip.open(p, "rt") as fh:
            receipts[os.path.basename(p)[:-8]] = json.load(fh)
    with open(os.path.join(EXT, "progress.jsonl")) as fh:
        progress = [json.loads(line)["done"] for line in fh if line.strip()]
    with open(os.path.join(EXT, "analysis.json")) as fh:
        analysis = json.load(fh)
    with open(os.path.join(EXT, "mechanism-check.json")) as fh:
        mech = json.load(fh)
    with open(os.path.join(PKG, "results", "extension-run.json")) as fh:
        run = json.load(fh)
    return rows, receipts, progress, analysis, mech, run


def tag(r):
    return f"{r['knf'][:-4]}.{r['arm']}.{r['fraction']}.{r['seed']}"


def recompute(rows):
    out = {}
    for knf in COHORT_SHA:
        dose = [r for r in rows if r["knf"] == knf and r["arm"] in ("proximity", "proximity_scrambled")]
        fs = [r["fraction"] for r in dose]
        ys = [math.log10(min(r["conflicts"], BUDGET) + 1) for r in dose]
        resolved = any(r["status"] in ("SAT", "UNSAT") and r["conflicts"] <= BUDGET for r in dose)
        rho = spearman(fs, ys)
        p = perm_p(fs, ys, rho) if rho is not None else None
        supports = bool(resolved and rho is not None and rho > 0 and p < 0.05)
        loc = spearman(fs, [r["locality"] for r in dose])
        arms = {a: next(r for r in rows if r["knf"] == knf and r["arm"] == a)
                for a in ("proximity", "natural", "proximity_reversed")}
        out[knf] = {"n": len(dose), "rho": rho, "p_one_sided": p, "resolved": resolved, "supports": supports,
                    "mechanism_rho": loc, "mechanism_passes": loc is not None and loc > 0,
                    "status_by_arm": {a: r["status"] for a, r in arms.items()},
                    "conflicts_by_arm": {a: r["conflicts"] for a, r in arms.items()}}
    counted = {k: v for k, v in out.items() if v["mechanism_passes"]}
    n_res = sum(v["resolved"] for v in counted.values())
    n_sup = sum(v["supports"] for v in counted.values() if v["resolved"])
    if n_res < 2:
        verdict = "inconclusive"
    elif n_sup == n_res:
        verdict = "supported"
    elif n_sup == 0:
        verdict = "not supported"
    else:
        verdict = "mixed"
    return out, n_res, n_sup, verdict


def run_checks(rows, receipts, progress, analysis, mech, run, hash_files=True):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    expected = [f"{k[:-4]}.{a}.{f}.{s}" for k, a, s, f in plan()]
    got = [tag(r) for r in rows]
    add("row count is 60 (4 formulas x 15 runs)", len(rows) == 60, f"{len(rows)} rows")
    add("row membership equals the protocol plan", sorted(got) == sorted(expected))
    add("row order equals the plan and progress.jsonl", got == expected and progress == expected)
    add("no duplicate runs", len(set(got)) == len(got))
    add("every row has budget 50,000 and no error",
        all(r.get("budget") == BUDGET and "error" not in r for r in rows))
    add("status values are SAT, UNSAT or UNKNOWN", all(r.get("status") in ("SAT", "UNSAT", "UNKNOWN") for r in rows))
    add("a finished run stays within budget; an UNKNOWN run reaches it",
        all((r["conflicts"] <= BUDGET) if r["status"] != "UNKNOWN" else (r["conflicts"] >= BUDGET) for r in rows))
    add("one receipt per row", sorted(receipts) == sorted(got), f"{len(receipts)} receipts")
    mism = []
    for r in rows:
        rc = receipts.get(tag(r))
        if rc is None:
            mism.append(tag(r))
            continue
        body = {k: v for k, v in r.items() if k != "wall_s"}
        argv = rc["cmd"]
        args = {argv[i]: argv[i + 1] for i in range(len(argv) - 1) if argv[i].startswith("--")}
        ok = (rc["returncode"] == 0 and not rc["timed_out"] and json.loads(rc["stdout"]) == body
              and r["wall_s"] == rc["seconds"] and os.path.basename(args.get("--knf", "")) == r["knf"]
              and args.get("--arm") == r["arm"] and int(args.get("--seed", -1)) == r["seed"]
              and float(args.get("--fraction", -1)) == r["fraction"] and int(args.get("--budget", -1)) == BUDGET
              and list(rc["input_sha256"].values()) == [COHORT_SHA[r["knf"]]])
        if not ok:
            mism.append(tag(r))
    add("every row equals its receipt stdout, command line and input hash", not mism, f"mismatched: {mism[:5]}")
    if hash_files:
        bad = [k for k, h in COHORT_SHA.items() if sha256(os.path.join(BENCH, k)) != h]
        add("cohort KNF files match FEASIBILITY.md hashes", not bad, f"bad: {bad}")
    add("aes and drmx pairs have the expected n_vars per formula across arms",
        all(len({r["n_vars"] for r in rows if r["knf"] == k}) == 1 for k in COHORT_SHA))

    per, n_res, n_sup, verdict = recompute(rows)
    for knf, v in per.items():
        a = analysis["per_formula"].get(knf, {})
        rho_ok = (v["rho"] is None and a.get("rho") is None) or (
            v["rho"] is not None and a.get("rho") is not None and abs(v["rho"] - a["rho"]) < 1e-12)
        p_ok = (v["p_one_sided"] is None and a.get("p_one_sided") is None) or (
            v["p_one_sided"] is not None and a.get("p_one_sided") is not None
            and abs(v["p_one_sided"] - a["p_one_sided"]) < P_TOL)
        add(f"{knf}: rho matches analysis.json to 1e-12", rho_ok, f"ours {v['rho']} vs {a.get('rho')}")
        add(f"{knf}: one-sided p within {P_TOL}", p_ok, f"ours {v['p_one_sided']} vs {a.get('p_one_sided')}")
        add(f"{knf}: n, resolved, supports match", (v["n"], v["resolved"], v["supports"]) ==
            (a.get("n"), a.get("resolved"), a.get("supports")))
        add(f"{knf}: secondary arms status and conflicts match",
            v["status_by_arm"] == a.get("status_by_arm") and v["conflicts_by_arm"] == a.get("conflicts_by_arm"))
        m = mech["per_formula"].get(knf, {})
        add(f"{knf}: mechanism rho matches to 1e-12 and passes",
            v["mechanism_rho"] is not None and abs(v["mechanism_rho"] - m.get("rho_f_locality", 9)) < 1e-12
            and v["mechanism_passes"] == m.get("passes") is True)
    add("resolved, supporting and verdict match analysis.json",
        (n_res, n_sup, verdict) == (analysis.get("resolved"), analysis.get("supporting"), analysis.get("verdict")),
        f"{n_res} resolved, {n_sup} supporting, {verdict}")
    pr = run["primary_result"]
    capped = sum(r["status"] == "UNKNOWN" for r in rows)
    finished = [r for r in rows if r["status"] != "UNKNOWN"]
    add("extension-run.json counts match: verdict, resolved of 4, supporting, 60 receipts",
        (pr["verdict"], pr["resolved_formulas"], pr["of"], pr["supporting"], run["receipts"]) ==
        (verdict, n_res, len(COHORT_SHA), n_sup, len(receipts)))
    add("reported 59 of 60 runs hit the budget; the one finish is aes UNSAT f 0.5 seed 12 at 41,519",
        capped == 59 and len(finished) == 1 and tag(finished[0]) ==
        "aes-key-recovery-AES2-70-62-unsat.proximity_scrambled.0.5.12" and finished[0]["conflicts"] == 41519
        and finished[0]["status"] == "UNSAT", f"{capped} capped")
    v = per["aes-key-recovery-AES2-70-62-unsat.knf"]
    add("reported rho -0.158 and p 0.768 on aes UNSAT (3 decimals)",
        v["rho"] is not None and round(v["rho"], 3) == -0.158 and abs(v["p_one_sided"] - 0.768) < P_TOL)
    return checks, per, n_res, n_sup, verdict


def corruptions(data):
    rows = data[0]
    i_fin = next(i for i, r in enumerate(rows) if r["status"] != "UNKNOWN")

    def reorder(d):
        d[0][0], d[0][1] = d[0][1], d[0][0]

    def score(d):
        d[0][i_fin]["conflicts"] = 30000

    def membership(d):
        d[0][5] = dict(d[0][5], knf="maxsquare-7-33-unsat.knf")

    def flip(d):
        d[0][i_fin]["status"] = "SAT"

    def drop(d):
        del d[0][-1]

    out = []
    for name, fn in [("reorder two rows", reorder), ("change the finished run's conflicts", score),
                     ("swap one row to a development-slice formula", membership),
                     ("flip the finished run's UNSAT label to SAT", flip), ("drop one row", drop)]:
        d = copy.deepcopy(data)
        fn(d)
        try:
            checks = run_checks(*d, hash_files=False)[0]
            rejected = not all(c["ok"] for c in checks)
        except (KeyError, StopIteration, TypeError, ValueError):
            rejected = True
        out.append({"name": name, "rejected": rejected})
    return out


def main():
    data = load()
    checks, per, n_res, n_sup, verdict = run_checks(*data)
    inputs = {os.path.relpath(p, PKG): sha256(p) for p in
              [os.path.join(EXT, f) for f in ("runs.jsonl", "progress.jsonl", "analysis.json", "mechanism-check.json")]
              + [os.path.join(PKG, "results", "extension-run.json")]
              + sorted(glob.glob(os.path.join(EXT, "receipts", "*.json.gz")))}
    rec = {"validator": "validate/validate_extension.py", "label": "separately implemented local validation",
           "inputs": inputs, "passed": all(c["ok"] for c in checks), "checks": checks,
           "corruption_tests": corruptions(data),
           "recomputed": {"primary_endpoint": {k: {"rho": v["rho"], "p_one_sided": v["p_one_sided"],
                                                   "resolved": v["resolved"], "supports": v["supports"]}
                                               for k, v in per.items()},
                          "resolved": n_res, "supporting": n_sup, "verdict": verdict,
                          "mechanism_rho": {k: v["mechanism_rho"] for k, v in per.items()}},
           "not_covered": ["CaDiCaL behaviour itself (receipts are trusted as the raw output)",
                           "permutation p is matched to 0.02, not exactly, because the random stream differs"]}
    with open(os.path.join(PKG, "results", "extension-validation.json"), "x") as fh:
        json.dump(rec, fh, indent=1)
    print(json.dumps({"passed": rec["passed"], "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruption_tests": rec["corruption_tests"], "verdict": verdict}, indent=1))


if __name__ == "__main__":
    main()
