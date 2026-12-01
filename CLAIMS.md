# Claims

Every sentence and number meant for the site or the email. Evidence pointers and display values are in claims.json.

- C1 (actual local execution): 59 of 60 runs hit the 50,000 conflict budget, so 1 of 4 formulas resolved and the result is inconclusive. Evidence: results/extension-run.json, results/extension/analysis.json.
- C2 (actual local execution): The one finish was scrambled Proximity at f = 0.5, seed 12: UNSAT at 41,519 conflicts. Evidence: results/extension-run.json.
- C3 (separately implemented local validation): On that formula, Spearman rho between f and log10(conflicts + 1) is -0.158 over 13 runs, one-sided permutation p = 0.768. Evidence: results/extension/analysis.json, results/extension-validation.json.
- C4 (actual local execution): Proximity, Natural and reversed Proximity all hit the 50,000 budget on 4 of 4 cohort formulas, so the paper's Proximity before Natural ordering is not tested at this budget. Evidence: results/extension/analysis.json.
- C5 (separately implemented local validation): Scrambling did separate clause neighbours: Spearman rho between f and locality is 0.978 on 4 of 4 formulas, 13 runs each. Evidence: results/extension/mechanism-check.json, results/extension-validation.json.
- C6 (actual local execution): Baseline within tolerance: on the UNSAT development formula Proximity finished in 13,676 of 200,000 conflicts while Natural, Occur and Random seed 1 hit the budget. Evidence: results/baseline/baseline.jsonl, BASELINE_FIDELITY.md.
- C7 (actual local execution): On the SAT development formula Proximity used 3,097 conflicts, Occur 15,451, Random seed 1 18,606 and Natural 30,325. Evidence: results/baseline/baseline.jsonl.
- C8 (separately implemented local validation): A standard-library validator recomputed the result from rows and receipts: 35 of 35 checks passed and 5 of 5 planted corruptions were rejected. Evidence: results/extension-validation.json.
- C9 (clean rerun): 5 of 60 runs were rerun in the locked environment and matched exactly on status and conflicts; the other 55 are unrun. Evidence: results/rerun.json.
- C10 (actual local execution): The extension used a 50,000 conflict budget, a quarter of the baseline's 200,000, to fit about 60 runs in the time box. Evidence: PROTOCOL.md, results/extension-run.json.
- C11 (actual local execution): Proximity here is a Python reimplementation without AMO detection, run with CaDiCaL 1.9.5 from python-sat. Evidence: BASELINE_FIDELITY.md, src/litsort.py.
- C12 (unrun): A rerun at a larger budget such as 200,000 conflicts is unrun; it needs an amendment and a new run directory. Evidence: results/extension-run.json.
