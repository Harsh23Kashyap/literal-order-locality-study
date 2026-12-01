"""Primary endpoint: per-formula Spearman rho between scramble fraction and log10 conflicts (capped at the budget)."""
import json
import math
import random
import sys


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


def spearman(x, y):
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sxx = sum((a - mx) ** 2 for a in rx)
    syy = sum((b - my) ** 2 for b in ry)
    if sxx == 0 or syy == 0:
        return None
    return sxy / math.sqrt(sxx * syy)


def perm_p(x, y, n_perm=10000, seed=0):
    """One-sided permutation p-value for rho > 0."""
    obs = spearman(x, y)
    if obs is None:
        return None, None
    rng = random.Random(seed)
    yy = list(y)
    hits = 0
    for _ in range(n_perm):
        rng.shuffle(yy)
        r = spearman(x, yy)
        if r is not None and r >= obs - 1e-12:
            hits += 1
    return obs, (hits + 1) / (n_perm + 1)


def analyze(rows, budget):
    out = {}
    for knf in sorted({r["knf"] for r in rows}):
        dose = [r for r in rows if r["knf"] == knf and r["arm"] in ("proximity", "proximity_scrambled") and "error" not in r]
        x = [r["fraction"] for r in dose]
        y = [math.log10(min(r["conflicts"], budget) + 1) for r in dose]
        all_censored = all(r["status"] == "UNKNOWN" for r in dose)
        rho, p = (None, None) if all_censored else perm_p(x, y)
        ref = {r["arm"]: r for r in rows if r["knf"] == knf and r["arm"] in ("proximity", "natural", "proximity_reversed")}
        out[knf] = {"n": len(dose), "rho": rho, "p_one_sided": p, "resolved": not all_censored and rho is not None,
                    "supports": rho is not None and p is not None and p < 0.05 and rho > 0,
                    "status_by_arm": {a: ref[a]["status"] for a in ref}, "conflicts_by_arm": {a: ref[a]["conflicts"] for a in ref}}
    resolved = [k for k, v in out.items() if v["resolved"]]
    support = [k for k in resolved if out[k]["supports"]]
    if len(resolved) < 2:
        verdict = "inconclusive"
    elif len(support) == len(resolved):
        verdict = "supported"
    elif not support:
        verdict = "not supported"
    else:
        verdict = "mixed"
    return {"per_formula": out, "resolved": len(resolved), "supporting": len(support), "verdict": verdict}


if __name__ == "__main__":
    rows = [json.loads(l) for l in open(sys.argv[1])]
    print(json.dumps(analyze(rows, int(sys.argv[2]) if len(sys.argv) > 2 else 50000), indent=1))
