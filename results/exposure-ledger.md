# Exposure ledger

Every look at solver outcomes before the seal, so that the evaluation cohort stays unseen.

| Date | Formulas | Arms | What was seen | Why |
|---|---|---|---|---|
| 2026-12-01 | maxsquare-7-33-unsat (not from the evaluation) | Proximity | UNSAT in 32,164 conflicts, 0.87 s | throughput preflight for choosing the budget |
| 2026-12-01 | extension-enforcement strict_com pair (SAT and UNSAT) | none solved | Proximity order time on the UNSAT file, 5.89 s CPU | preflight |
| 2026-12-01 | 4 held-out MaxSAT formulas (aes-key-recovery pair, drmx-cryptogen pair) | none of ours | the authors' released per-instance runtimes in data/kmtotalizer-paper.csv | read for the Reported section and the power check |
