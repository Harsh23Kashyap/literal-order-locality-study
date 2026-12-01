# Findings

Paper: The Impact of Literal Sorting on Cardinality Constraint Encodings (AAAI 2025, Reeves, Filipe, Hsu, Martins, Heule). Code: jreeves3/LiteralSorting at 391b51c.

## Primary result: inconclusive

Question: if a fraction f of the Proximity literal order is randomly permuted, does the solver need more conflicts as f grows?

- 59 of 60 runs hit the 50,000 conflict budget. Evidence: actual local execution.
- 1 of 4 cohort formulas resolved (aes-key-recovery UNSAT). The protocol needs at least 2 resolved formulas for a verdict, so the result is inconclusive.
- The one finish was scrambled Proximity at f = 0.5, seed 12: UNSAT at 41,519 conflicts.
- On that formula, Spearman rho between f and log10(conflicts + 1) is -0.158 over 13 runs, one-sided permutation p = 0.768. Taken alone, that formula gives no support.
- Supporting formulas: 0 of 4.

## Control beside it

- Proximity (f = 0), Natural and reversed Proximity all hit the 50,000 budget on 4 of 4 cohort formulas. So this cohort at this budget cannot test the paper's claim that Proximity needs fewer conflicts than Natural.
- Mechanism check: scrambling did separate clause neighbours as planned. Spearman rho between f and the locality score is 0.978 on 4 of 4 formulas, 13 runs each. This was computed after the sealed analysis, using the same spearman function.

## Baseline (development slice, separate from the cohort)

On the extension-enforcement strict_com pair with a 200,000 conflict budget, the baseline was within tolerance of the paper:

- UNSAT: Proximity finished in 13,676 conflicts. Natural, Occur and Random seed 1 hit the budget.
- SAT: all 4 orders solved. Proximity used 3,097 conflicts, Occur 15,451, Random seed 1 18,606 and Natural 30,325.
- One difference in setup: on the SAT formula the paper's fastest order was Random_1, and here it was Proximity. The random seed is not the authors' seed.

## What failed

- The budget was too small. The extension used 50,000 conflicts, a quarter of the baseline's 200,000, so that about 60 runs would fit the time box. Almost every run stopped at the cap, and the primary endpoint had nothing to rank.
- Seed spread at a fixed f was not measured before the seal. That spread was the main known risk to precision.

## Limits

- Proximity is a Python reimplementation without AMO detection. The authors' C++ tool was not built, and the two orders were not compared literal by literal.
- The solver is CaDiCaL 1.9.5 from python-sat. The paper does not state its CaDiCaL version.
- The cohort is 4 formulas, all shipped with the repository. Runs within a formula are not independent.
- aes SAT and aes UNSAT give identical locality values for every arm, so they probably share their cardinality structure. Not checked.
- Validation: a standard-library validator that imports nothing from the package code recomputed rho, p, the verdict and the mechanism rho from the rows and receipts. 35 of 35 checks passed, and it rejected 5 of 5 planted corruptions. Evidence: separately implemented local validation.
- Clean rerun: 5 of 60 runs were rerun with the locked environment and matched exactly on status, conflicts, variable and clause counts. The other 55 were not rerun. Evidence: clean rerun, for those 5 runs only.

## Unrun

- The extension at a larger budget, for example 200,000 conflicts. This needs an AMENDMENT-1.md and a new run directory. At 4 times the budget it does not fit quick depth.
- The other 55 of 60 runs of the clean rerun (about 70 minutes). The exact command is in results/rerun.json under unrun.
- The authors' C++ Proximity tool, PAMO and Graph orderings.
