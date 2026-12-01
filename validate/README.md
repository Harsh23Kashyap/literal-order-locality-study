# validate

- validate_extension.py: standard-library validator for results/extension. Imports nothing from src/ or scripts/. Recomputes rho, p, resolved, the verdict, the mechanism rho and the counts from rows and receipts, checks cohort formula hashes and runs 5 planted corruptions. Writes results/extension-validation.json and refuses to overwrite it.
- rerun_subset.py: reruns a subset of the sealed runs through scripts/run_one.py as a subprocess, into a new results directory.
- compare_rerun.py: compares a rerun directory with results/extension (exact on status, conflicts, variable and clause counts and budget; locality to 1e-12; timings excluded) and writes results/rerun.json.

The formula path (BENCH) is absolute for the machine these ran on.
