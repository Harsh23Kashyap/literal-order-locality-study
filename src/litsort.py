"""Literal orderings for cardinality constraints, kmtotalizer encoding, budgeted CaDiCaL solving.

Natural, Occur and Proximity (no AMO detection) follow tools/order_and_encode.py,
tools/occur_ordering.py and tools/proximity/main.hpp of jreeves3/LiteralSorting at 391b51c (MIT).
Reversed and scrambled Proximity are additions for this study.
"""
import heapq
import random

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


def parse_knf(path):
    max_var = 0
    clauses, cards = [], []
    with open(path) as f:
        for line in f:
            tok = line.split()
            if not tok or tok[0] == "c":
                continue
            if tok[0] == "p":
                max_var = int(tok[2])
                continue
            if tok[0] == "k":
                cards.append((int(tok[1]), [int(x) for x in tok[2:-1]]))
            else:
                clauses.append([int(x) for x in tok[:-1]])
    return max_var, clauses, cards


def card_vars(cards):
    seen = []
    mark = set()
    for _, lits in cards:
        for lit in lits:
            v = abs(lit)
            if v not in mark:
                mark.add(v)
                seen.append(v)
    return seen


def order_natural(max_var, clauses, cards):
    return sorted(card_vars(cards))


def order_occur(max_var, clauses, cards):
    occ = [0] * (max_var + 1)
    for cl in clauses:
        for lit in cl:
            occ[abs(lit)] += 1
    return sorted(card_vars(cards), key=lambda v: (-occ[v], v))


def order_random(max_var, clauses, cards, seed):
    vs = sorted(card_vars(cards))
    random.Random(seed).shuffle(vs)
    return vs


def order_proximity(max_var, clauses, cards):
    """Proximity without AMO detection. Returns the cardinality variables in proximity order."""
    occ_lists = [[] for _ in range(max_var + 1)]
    occ = [0] * (max_var + 1)
    for idx, cl in enumerate(clauses):
        for lit in cl:
            occ_lists[abs(lit)].append(idx)
            occ[abs(lit)] += 1
    kset = set(card_vars(cards))

    def by_occur(state):
        best, best_occ = 0, 0
        for v in sorted(kset):
            if state[v] == 0 and occ[v] > best_occ:
                best, best_occ = v, occ[v]
        return best

    state = [0] * (max_var + 1)  # 0 unseen, 1 in frontier, 2 placed
    score = [0.0] * (max_var + 1)
    insert_rank = [0] * (max_var + 1)
    heap = []
    rank = 0
    first = by_occur(state)
    state[first] = 1
    heapq.heappush(heap, (-0.0, rank, first))
    bias = 0.000001
    remaining = len(kset)
    order = []
    while remaining > 0:
        nxt = 0
        while heap:
            negs, r, v = heapq.heappop(heap)
            if state[v] == 1 and -negs == score[v]:
                nxt = v
                break
        if nxt == 0:
            nxt = by_occur(state)
            if nxt == 0:
                # cardinality variables in no clause; the C++ tool has no case for this
                order.extend(sorted(v for v in kset if state[v] != 2))
                break
        state[nxt] = 2
        if nxt in kset:
            order.append(nxt)
            remaining -= 1
            if remaining == 0:
                break
        for idx in occ_lists[nxt]:
            lits = clauses[idx]
            n = len(lits)
            s = float(n * n) if n == 2 else 1.0 / n
            for lit in lits:
                u = abs(lit)
                if state[u] == 2:
                    continue
                if state[u] == 0:
                    state[u] = 1
                    rank += 1
                    insert_rank[u] = rank
                    score[u] += s - bias
                    bias += 0.000001
                else:
                    score[u] += s
                heapq.heappush(heap, (-score[u], insert_rank[u], u))
    return order


def scramble(order, fraction, seed):
    """Permute a random subset of round(fraction * n) positions among themselves."""
    rng = random.Random(seed)
    out = list(order)
    m = round(fraction * len(out))
    pos = sorted(rng.sample(range(len(out)), m))
    vals = [out[p] for p in pos]
    rng.shuffle(vals)
    for p, v in zip(pos, vals):
        out[p] = v
    return out


def locality(order, clauses):
    """Mean normalized position gap between cardinality variables that share a clause."""
    pos = {v: i for i, v in enumerate(order)}
    n = len(order)
    total, count = 0.0, 0
    for cl in clauses:
        ps = sorted(pos[abs(l)] for l in cl if abs(l) in pos)
        for a, b in zip(ps, ps[1:]):
            total += (b - a) / n
            count += 1
    return total / count if count else None


def encode(max_var, clauses, cards, order):
    rank = {v: i for i, v in enumerate(order)}
    out = list(clauses)
    top = max_var
    for bound, lits in cards:
        lits_sorted = sorted(lits, key=lambda l: rank[abs(l)])
        if bound > 1:
            enc = CardEnc.atleast(lits_sorted, bound, top_id=top, encoding=EncType.kmtotalizer)
            top = max(top, enc.nv)
            out.extend(enc.clauses)
        else:
            out.append(lits_sorted)
    return out, top


def solve(cnf_clauses, conflict_budget):
    with Solver(name="cadical195", bootstrap_with=cnf_clauses) as s:
        s.conf_budget(conflict_budget)
        res = s.solve_limited()
        st = s.accum_stats()
    status = {True: "SAT", False: "UNSAT", None: "UNKNOWN"}[res]
    return status, st["conflicts"]
