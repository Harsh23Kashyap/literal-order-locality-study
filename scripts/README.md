# scripts

- run_one.py: orders, encodes and solves one formula and prints one JSON row. Refuses to run if the seal in results/freeze.json does not match.
- baseline.py: development-slice baseline (Natural, Occur, Random seed 1, Proximity) at a 200,000 conflict budget, into results/baseline/.
- extension.py: the sealed 60-run extension at a 50,000 conflict budget, into results/<name>/.
- analyze.py: per-formula Spearman rho, one-sided permutation p, resolved count and verdict from runs.jsonl.

baseline.py and extension.py hold absolute TOOLKIT and BENCH paths for the machine they ran on. run_one.py, extension.py and analyze.py are sealed, so a new machine needs the toolkit and the LiteralSorting clone at those paths.
