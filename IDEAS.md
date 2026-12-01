# Ideas

## Candidates

1. Scrambled Proximity dose response. Permute a random fraction f of the Proximity order (f in 0, 0.05, 0.2, 0.5, 1.0) and measure conflicts under a fixed budget. Tests whether keeping clause neighbours together drives the gain. Cost: about 13 runs per formula.
2. Reversed Proximity. Same adjacency, opposite direction. If adjacency is the mechanism, reversed should match Proximity; if the first chosen variables matter, it should fall back toward Natural. Cost: 1 run per formula.
3. Conflicts as a proxy for runtime. Check whether the solved-within-budget ordering of the 4 baseline arms matches the paper's per-instance runtime ordering across the shipped formulas. Cheap, but it checks the measurement, not the method.
4. A locality score as a predictor. Compute the mean normalized gap between clause neighbours in each order and test whether it ranks orders by conflicts better than the order's name does. It serves as the mechanism check of candidate 1.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself (Reeves, Filipe, Hsu, Martins, Heule, AAAI 2025), whose Random and Graph orderings are the nearest controls; it does not report partial scrambles or reversed orders. Whether later work does is unknown.

## Chosen hypothesis

Candidate 1, with candidate 2 as a secondary arm and candidate 4 as the mechanism check.

- Mechanism: Proximity helps because clause neighbours sit next to each other in the literal sequence, so the kmtotalizer's lower tree nodes count over related literals.
- Prediction: as the scrambled fraction f grows from 0 to 1, the locality score rises and the conflict count rises (Spearman rho > 0 within a formula).
- Outcomes that can be told apart:
  - rho > 0 and significant on every resolved formula: supports adjacency.
  - rho near 0 while locality still rises: adjacency is not what drives the gain at this scale.
  - rho < 0: scrambling helps, which contradicts the explanation.
  - Locality not rising with f: the mechanism check fails and the run says nothing about the hypothesis.
