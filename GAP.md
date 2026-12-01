# Gap

## Demonstrated

- Claim: sorting the literals of a cardinality constraint before encoding changes CDCL behavior while leaving the clause and variable counts unchanged. A structure-aware order (Proximity, PAMO) solves more formulas than the Natural order on all 5 encodings tested (Table 1, out of 796).
- Data: 398 MaxSAT Evaluation 2023 unweighted instances, each turned into 1 SAT and 1 UNSAT problem by setting the bound to the optimum or the optimum minus 1.
- Setup: CaDiCaL (version not given), StarExec, 1,800 s timeout, runtime including ordering and encoding. Metrics are solved counts and PAR-2.
- Kmtotalizer, Table 2: Proximity solves 343 of 398 SAT and 312 of 398 UNSAT; Natural 334 and 301; Occur 317 and 271; BestRandom 313 and 248.
- Mechanism offered: clause coverage. Proximity puts variables that share clauses next to each other, so the encoding's auxiliary variables count over related literals. This is shown on 1 formula family (Figure 7) and called "one possible explanation".

## Reproducible here

- The ordering effect on the paper's Figure 7 formula pair, with Natural, Occur, Random and Proximity (no AMO) on kmtotalizer, using conflict budgets instead of seconds. Done in BASELINE_FIDELITY.md: the reported ordering held on 2 of 2 formulas.
- Not reproducible here at quick depth: the 796-formula aggregate (needs the full MaxSAT 2023 download and many CPU hours), PAMO (BDD build), Graph (Louvain up to 50 runs per formula) and the other 4 encodings.

## Weakness

- The causal story is untested. The paper compares whole orderings that differ in many ways at once (which variable comes first, how clause neighbours sit, how occurrence counts rank), and the coverage explanation rests on 1 family.
- No experiment varies the amount of structure in an order while keeping everything else fixed, so it is unknown whether the gain grows smoothly as neighbours stay together or appears only for the exact Proximity order.
- Order direction is not studied: a totalizer tree built over a reversed sequence groups the same neighbours, so if adjacency is what matters, reversed Proximity should help as much as Proximity.

## Prior work

- The paper itself tests Random (5 seeds) as the no-structure control and Graph as a second structure-aware order; neither isolates adjacency.
- Not searched (quick depth). The closest work already met in the reading is the paper's own Related Works section on encoding choice and on variable orderings for BDD-based encodings; whether later work scrambles Proximity orders is unknown.

## Outcomes

- Useful: conflicts rise with the fraction of the Proximity order that is scrambled, on most resolved formulas. That ties the gain to keeping clause neighbours together, which is the paper's offered explanation.
- Tie: no trend; then the gain needs the exact order, or comes from something the scramble does not remove (the first variables chosen), and the coverage story is not supported at this scale.
- Failure of the design: every run on a formula hits the conflict budget, so that formula says nothing. If fewer than 2 formulas resolve, the study is inconclusive.
