"""Order, encode and solve one KNF formula; print one JSON record on stdout."""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import litsort as L  # noqa: E402


def build_order(arm, mv, cl, ca, seed, fraction):
    if arm == "natural":
        return L.order_natural(mv, cl, ca)
    if arm == "occur":
        return L.order_occur(mv, cl, ca)
    if arm == "random":
        return L.order_random(mv, cl, ca, seed)
    prox = L.order_proximity(mv, cl, ca)
    if arm == "proximity":
        return prox
    if arm == "proximity_reversed":
        return prox[::-1]
    if arm == "proximity_scrambled":
        return L.scramble(prox, fraction, seed)
    raise SystemExit(f"unknown arm {arm}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knf", required=True)
    ap.add_argument("--arm", required=True)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--fraction", type=float, default=0.0)
    ap.add_argument("--budget", type=int, required=True)
    a = ap.parse_args()
    t0 = time.process_time()
    mv, cl, ca = L.parse_knf(a.knf)
    order = build_order(a.arm, mv, cl, ca, a.seed, a.fraction)
    t1 = time.process_time()
    cnf, top = L.encode(mv, cl, ca, order)
    status, conflicts = L.solve(cnf, a.budget)
    t2 = time.process_time()
    print(json.dumps({
        "knf": os.path.basename(a.knf), "arm": a.arm, "seed": a.seed, "fraction": a.fraction,
        "budget": a.budget, "status": status, "conflicts": conflicts,
        "locality": L.locality(order, cl), "n_vars": top, "n_clauses": len(cnf),
        "order_cpu_s": round(t1 - t0, 3), "solve_cpu_s": round(t2 - t1, 3),
    }))


if __name__ == "__main__":
    main()
