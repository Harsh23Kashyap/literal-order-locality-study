# Baseline fidelity

Written 2026-12-01 before the baseline ran. Verdict appended after.

## Reported

- Source: data/kmtotalizer-paper.csv in jreeves3/LiteralSorting at 391b51c (the per-instance results behind Table 2), kmtotalizer, CaDiCaL, 1,800 s timeout on StarExec. Figure 7 of the paper names the same unsatisfiable formula.
- extension-enforcement strict_com_100_0.05_4_20_3, unsatisfiable: Proximity solves in 3.18 s CPU; Natural, Occurrence and Random_1 all hit the 1,800 s timeout.
- Same formula, satisfiable: Proximity 0.91 s, Natural 2.80 s, Occurrence 5.47 s, Random_1 0.04 s. All 4 solve.
- The authors release runtimes per formula, not solver logs or encoded CNF files, so there is no released output our pipeline can match byte for byte. The baseline is therefore the smallest run that shows the reported ordering on a development slice.

## Ours

- Development slice: the 2 formulas above (1 SAT, 1 UNSAT). The other 4 shipped MaxSAT formulas are held out for the evaluation cohort and are not solved in this stage.
- Orderings: Natural, Occur, Random seed 1 (Python `random`, not the authors' seed), and Proximity reimplemented in Python from tools/proximity/main.hpp without AMO detection. The paper's Proximity row also has no AMO detection, so this is the like-for-like arm.
- Encoding: PySAT 1.8.dev16 CardEnc.atleast with EncType.kmtotalizer, literals sorted by the order as in order_and_encode.py.
- Solver: CaDiCaL 1.9.5 bundled in python-sat (`cadical195`); the paper does not state its CaDiCaL version.
- Metric: solved within a budget of 200,000 conflicts, and the conflict count, instead of CPU seconds under 1,800 s. One run per cell; no repeats.

## Tolerance

The baseline counts as reproducing the reported ordering if both hold:
1. On the UNSAT formula, Proximity finishes within the 200,000 conflict budget and Natural and Occur do not. Random seed 1 is reported but not required (a different seed from the authors).
2. On the SAT formula, all 4 orderings finish within the budget.
Anything else is a discrepancy, recorded here before the protocol is written, and the protocol's design changes accordingly.

## Verdict

Within tolerance (actual local execution, 2026-12-01, `scripts/baseline.py` through `prt heavy`; rows in results/baseline/baseline.jsonl, one gzip receipt per run in results/baseline/receipts/).

| Formula | Natural | Occur | Random seed 1 | Proximity |
|---|---|---|---|---|
| UNSAT, status | budget hit | budget hit | budget hit | UNSAT |
| UNSAT, conflicts | 200,000 | 200,003 | 200,000 | 13,676 |
| SAT, status | SAT | SAT | SAT | SAT |
| SAT, conflicts | 30,325 | 15,451 | 18,606 | 3,097 |

- Criterion 1 holds: on the UNSAT formula Proximity finished in 13,676 of 200,000 conflicts, and Natural and Occur hit the budget. Random seed 1 also hit it, as in the paper's Random_1 row.
- Criterion 2 holds: all 4 orderings solved the SAT formula.
- One difference from the paper: on the SAT formula the paper's Random_1 was fastest (0.04 s) while here Proximity used the fewest conflicts (3,097 of 4). The seed differs, so this was not part of the tolerance.
- Cost: 8 runs, 430 s wall in total; a run that hits the 200,000 budget takes 89 to 146 s wall.
- Proximity order time here is 3.7 to 3.9 s CPU in Python, against the paper's 1.96 to 1.97 s preprocessing (C++ order plus encoding).
- After this run, `order_proximity` gained one branch for cardinality variables that occur in no clause (found by a unit test). Every cardinality variable of both development formulas is placed by the walk, so the branch is not reached on them and the baseline rows stand.
