# Literal order locality in cardinality encodings: a small replication and extension

This is an independent study of one paper: The Impact of Literal Sorting on Cardinality Constraint Encodings (AAAI 2025, Reeves, Filipe, Hsu, Martins, Heule). Code and formulas: https://github.com/jreeves3/LiteralSorting at commit 391b51c (MIT).

## Question

The paper sorts the literals of each cardinality constraint before encoding it, and its Proximity order puts literals that share clauses next to each other. If a fraction f of the Proximity order is randomly permuted, does CaDiCaL need more conflicts as f grows?

## Finding

The result is inconclusive. 59 of 60 runs hit the 50,000 conflict budget, so 1 of 4 cohort formulas resolved, and the protocol needs at least 2 for a verdict.

- The one finish was scrambled Proximity at f = 0.5, seed 12: UNSAT at 41,519 conflicts.
- On that formula, Spearman rho between f and log10(conflicts + 1) is -0.158 over 13 runs, one-sided permutation p = 0.768.
- Control beside it: Proximity, Natural and reversed Proximity all hit the 50,000 budget on 4 of 4 formulas. So the paper's claim that Proximity needs fewer conflicts than Natural is not tested at this budget.
- Mechanism check: scrambling did separate clause neighbours. Spearman rho between f and a locality score is 0.978 on 4 of 4 formulas, 13 runs each. This was computed after the sealed analysis.
- Main limit: the budget was set to fit about 60 runs into the time box, a quarter of the baseline's 200,000.

## What was reproduced, extended and measured

- Reproduced (baseline, development slice): on the extension-enforcement strict_com UNSAT formula with a 200,000 conflict budget, Proximity finished in 13,676 conflicts while Natural, Occur and Random seed 1 hit the budget. On the SAT formula, Proximity used 3,097 conflicts, Occur 15,451, Random seed 1 18,606 and Natural 30,325. Judged within tolerance of the paper; see BASELINE_FIDELITY.md.
- Extended: a sealed protocol (PROTOCOL.md, results/freeze.json) scrambles f in {0.05, 0.2, 0.5, 1.0} of the Proximity order with 3 seeds each, on 4 held-out formulas shipped with the repository (aes and drmx, SAT and UNSAT), with Natural, Proximity and reversed Proximity as controls.
- Validated: a standard-library validator that imports nothing from src/ or scripts/ recomputed the result from rows and receipts. 35 of 35 checks passed and 5 of 5 planted corruptions were rejected.
- Rerun: 5 of 60 runs were rerun in the locked environment and matched exactly on status and conflicts. The other 55 are unrun.
- The website shows these results with a formula picker, a comparison with each control, and an export of the shown rows with their provenance.

## Install and run

Needs uv and Python 3.12. No compiler, GPU or Docker.

```
cd environment && uv sync --python 3.12 && cd ..
environment/.venv/bin/python -m pytest -q tests
```

The scripts read formulas from a local clone of the LiteralSorting repository at 391b51c; the path is the BENCH constant in scripts/baseline.py, scripts/extension.py and validate/validate_extension.py.

- Extension (about 73 minutes on one laptop): `environment/.venv/bin/python scripts/extension.py <run-dir-name>`
- Analysis: `environment/.venv/bin/python scripts/analyze.py results/extension/runs.jsonl 50000`
- Validator: `python3 validate/validate_extension.py` (refuses to overwrite results/extension-validation.json; move it aside first)
- Rerun subset and comparison: `python3 validate/rerun_subset.py <dir>` then `python3 validate/compare_rerun.py <dir>`

## Site

Live site: https://harsh23kashyap.github.io/literal-order-locality-study/

```
cd website
npm ci
npm run build      # writes website/dist/
npm run check      # projection check
npm run preview    # serves on 127.0.0.1
```

Set SITE_BASE to the path the host serves the site under before building.

## Evidence labels

Each claim in CLAIMS.md and claims.json carries one label: actual local execution, separately implemented local validation, clean rerun (5 of 60 runs only) or unrun.

## Limits

- Proximity here is a Python reimplementation without AMO detection. The authors' C++ tool was not built, and the two orders were not compared literal by literal.
- The solver is CaDiCaL 1.9.5 from python-sat 1.8.dev16. The paper does not state its CaDiCaL version.
- The cohort is 4 formulas; runs within a formula are not independent.
- aes SAT and aes UNSAT give identical locality values for every arm, so they probably share their cardinality structure. Not checked.
- Unrun: the extension at a larger budget such as 200,000 conflicts (needs an amendment), the other 55 of 60 rerun runs, and the PAMO and Graph orderings.

## Licenses and credits

Our code is MIT (LICENSE). Formulas and reference code are from jreeves3/LiteralSorting (MIT). Dependencies and their licenses are in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

The study is independent and is not affiliated with, reviewed or endorsed by the paper's authors or their institutions.
