# Protocol: does scrambling the Proximity order raise conflicts?

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `prt seal`. The baseline in BASELINE_FIDELITY.md ran on the development slice only. No run of the extension exists.

## Question

Is the Proximity ordering's gain on kmtotalizer tied to keeping clause neighbours next to each other in the literal sequence, as the paper's clause coverage explanation suggests?

## Hypothesis

As the fraction f of the Proximity order that is randomly permuted grows from 0 to 1, the conflict count to solve the formula rises. Mechanism: scrambling separates clause neighbours, so the totalizer's lower nodes count over unrelated literals.

## Data

The 4 shipped MaxSAT Evaluation 2023 formulas not used in the baseline, from jreeves3/LiteralSorting at 391b51c (hashes in FEASIBILITY.md): aes-key-recovery-AES2-70-62 SAT and UNSAT, drmx-cryptogen-wolfram72_1 SAT and UNSAT.

## Evaluation cohort

- Rule, fixed now: every shipped MaxSAT-derived KNF formula that was not in the development slice. That is 4 formulas.
- Development slice, used before the seal: the extension-enforcement strict_com pair (baseline) and maxsquare-7-33-unsat (preflight). It is excluded from the cohort. Exposures are logged in results/exposure-ledger.md; for the 4 cohort formulas only the authors' released runtimes were read, no run of ours.
- Why this is the smallest cohort: the repo ships 6 evaluation formulas and 2 are spent on the baseline. Adding formulas needs the full MaxSAT 2023 download and the C++ converter, which does not fit quick depth.

## Methods

- Per formula, 15 runs: Proximity (f = 0), scrambled Proximity at f in {0.05, 0.2, 0.5, 1.0} with seeds {11, 12, 13} (12 runs), Natural, and reversed Proximity.
- Ordering, encoding (PySAT CardEnc kmtotalizer) and solving (CaDiCaL 1.9.5 in python-sat) as in src/litsort.py, one subprocess per run with a gzip receipt, by scripts/extension.py.
- Conflict budget: 50,000 per run.
- Mechanism check: the locality score (mean normalized position gap between cardinality variables sharing a clause) must rise with f on every formula, Spearman rho > 0 between f and locality. If it does not, the run says nothing about the hypothesis.

## Control

Proximity itself (f = 0) is the reference for the dose response, and f = 1 is a full random permutation of the same variables, the paper's Random control drawn from the Proximity order. Natural is run as the paper's default to check that the reported ordering (Proximity needs fewer conflicts than Natural) holds on the cohort.

## Primary endpoint

Per formula, Spearman rho between f and log10(conflicts + 1), conflicts capped at the 50,000 budget, over the 13 dose runs (f = 0 once, 4 fractions times 3 seeds). Target: rho > 0 with a one-sided permutation p < 0.05 (10,000 permutations, seed 0) on every resolved formula.

## Analysis plan

- Independent unit: the formula. Runs within a formula share it and are not independent across formulas; the verdict counts formulas, not runs.
- Resolved: a formula where at least 1 of its 13 dose runs finishes within the budget.
- Verdict: fewer than 2 resolved formulas is inconclusive. If every resolved formula supports, the hypothesis is supported; if none does, not supported; otherwise mixed.
- Discriminating power (dev slice, one calculation): at a 50,000 budget the dev slice still separates Proximity from Natural on 2 of 2 formulas (UNSAT 13,676 against more than 200,000; SAT 3,097 against 30,325). On the SAT dev formula the gap between Proximity and Random seed 1 is log10(18,606) minus log10(3,097) = 0.78 decades. With 13 runs the one-sided 5 percent critical Spearman rho is about 0.48, which a 0.78 decade trend clears if the spread between seeds at one f stays under about 0.3 decades. Seed spread was not measured before the seal; that is the main risk to precision.
- Design change made after this check: the budget is 50,000 rather than the baseline's 200,000, to fit about 60 runs into the time box; the paper's drmx runtimes (Proximity 320 and 785 s) suggest the drmx pair may not resolve at this budget, which the resolved rule handles.
- Equivalence margin for a tie: |rho| < 0.2 on a resolved formula counts as no trend.
- Seeds: scramble seeds 11, 12, 13; permutation test seed 0.
- Computed by scripts/analyze.py from results/extension/runs.jsonl.

## Secondary measures

- Reversed Proximity against Proximity: conflicts and status per formula.
- Natural against Proximity: does the paper's ordering hold on each cohort formula.
- Locality score per run, and order and solve CPU seconds.

## Costs

60 solver runs. From the baseline throughput, a run that hits 50,000 conflicts takes about 20 to 40 s; Proximity ordering on the aes files is larger and not measured. Estimated 20 to 45 minutes of CPU, through `prt heavy`.

## Rerun tolerance

The order, encoding and CaDiCaL search are deterministic given the seed. A clean rerun must match status and conflicts exactly for every run; locality must match to 1e-12; CPU seconds are excluded.

## Failure handling

- A run that errors or times out at 900 s is kept with its receipt and counted as unresolved; no retries inside the run.
- Any change to code, cohort or budget after the seal is written as AMENDMENT-1.md and run into a new directory; results/extension is never overwritten.
- If the mechanism check fails on a formula, that formula is reported but not counted in the verdict.

## Validation scope

A separate validator recomputes rho, p and the verdict from runs.jsonl and the receipts without importing src/ or scripts/. Not covered: CaDiCaL version effects, the other 4 encodings, PAMO, and anything about runtime.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/extension.py`
- The analysis: `./environment/.venv/bin/python ./scripts/analyze.py ./results/extension/runs.jsonl 50000`
- Seed spread at a fixed f, the main precision risk.
- Novelty search for scrambled or reversed orders in later work.
