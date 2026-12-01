# Paper selection: Ruben Martins (CMU)

Checked: 2026-12-01. Depth: quick (Harsh, 1 Dec: at most 2 candidates, take the first that passes the gate, no survey). The professor did not name or offer a paper. The pre-screen at tracker/eligibility/ruben-martins-cmu.json was checked, not trusted: its first pick was tested first and failed the speed gate below.

Gate used: CPU-only Apple laptop, free tools, pip or npm code, public data, primary experiment under 30 minutes on a CPU at a scale where the effect still shows, no compile-from-source toolchain, no wall-clock timing study. SAT work measures solved counts or conflicts with pip solvers (python-sat), not wall-clock time.

## Candidate 1: Revisiting Unnaturalness for Automated Program Repair in the Era of Large Language Models

- Venue and year: ICSE 2025.
- Authors (his publication list): Aidan Z.H. Yang, Sophia Kolak, Vincent Hellendoorn, Ruben Martins, Claire Le Goues. Martins is 4 of 5. Per-author affiliations were not checked in the PDF because the paper failed the gate first.
- Open access: https://arxiv.org/abs/2404.15236 (from the pre-screen; not opened in this stage).
- Code: https://github.com/squaresLab/entropy-apr-replication, LICENSE read: MIT, Copyright (c) 2024 squaresLab.
- Data: Defects4J checkouts plus TBar, Shibboleth and Panther patch sets. Patch set licenses not checked.
- Feasibility gate: FAIL.
  - Authorship: pass.
  - Access: pass (arXiv).
  - Artifact: pass with MIT.
  - Data: the README requires cloning Defects4J and checking out all projects, plus the TBar setup. That is a Java and Perl toolchain, not pip.
  - Compute fit: fail. The README asks for CUDA 11.4 or newer and torch 2.0.1, and patches/shib_panther_patch_entropy.py loads facebook/incoder-6B. A 6B model scoring every patch line on CPU does not fit 30 minutes.
  - Scale: the only CPU path in under 30 minutes is replaying the released entropy files through the analysis notebook. That would be a released-output replay, not a reproduction.
- Substance scores: not scored, because the gate failed.

## Candidate 2: The Impact of Literal Sorting on Cardinality Constraint Encodings

- Venue and year: AAAI 2025 (AAAI-25, volume 39, issue 11, pages 11327 to 11335), DOI 10.1609/aaai.v39i11.33232.
- Authors and affiliations (paper header, read 2026-12-01): Joseph E. Reeves (CMU), João Filipe (CMU and University of Amsterdam), Min-Chien Hsu (CMU), Ruben Martins (CMU), Marijn J. H. Heule (CMU). Martins is 4 of 5. His contact email is in the paper header (kept out of public files). The paper is on his official publication list.
- Open access: https://www.cs.cmu.edu/~mheule/publications/AAAI25-sorting.pdf (co-author page; the AAAI OJS link returns a bot check to scripts).
- Code: https://github.com/jreeves3/LiteralSorting at commit 391b51c18f95b57ba7198ea079472adeb90e9a0b. LICENSE read: MIT, Copyright (c) 2025 jreeves3.
- Data: 7 KNF formulas ship in benchmarks/ under the repo's MIT license: 3 MaxSAT Evaluation 2023 instances, each as a satisfiable and an unsatisfiable SAT problem (6 files), plus 1 maxsquare test formula not from the evaluation. data/ holds the paper's per-instance results (kmtotalizer-paper.csv, 9,528 rows; all-encodings-paper.csv). The full set is the MaxSAT Evaluation 2023 unweighted track, which has no formal license and is redistributed for scientific evaluation.
- Feasibility gate: PASS.
  - Authorship: pass.
  - Access: pass.
  - Artifact: pass. The encodings are PySAT CardEnc (pip install python-sat). Natural, Random and Occur orderings are Python. Proximity is one 82-line C++ file plus two headers (main.hpp, knf-parse.hpp), built with a single g++ call; the paper describes it in enough detail to reimplement in Python if the build is not wanted. AMO detection (PAMO) needs a BDD library build, so PAMO is out of scope.
  - Data: pass. The formulas ship in the repo.
  - Compute fit: pass, pending the feasibility stage. CaDiCaL is available inside python-sat, so the solver is pip too. Solving the shipped formulas under each ordering with a fixed conflict budget, and counting solved formulas and conflicts, should fit 30 minutes of CPU. This is an estimate, not a measured time.
  - Scale: the paper reports solved counts on 796 formulas with a 1,800 second timeout on StarExec. Here, 7 shipped formulas (or a small public subset) under a conflict budget. The paper's Figure 7 formula (extension enforcement, unsatisfiable) is one of the shipped files. The paper reports Natural and Occur time out on it while Proximity solves it in 9 s, so the effect should show at this scale.
  - Timing: the paper's metric is runtime (PAR-2). Here, conflicts and solved-within-budget counts are used instead of wall-clock time.
- Substance scores (out of 100):
  - Scientific value: 24 of 30. It is a clear, testable claim that literal order changes solver behavior without changing encoding size.
  - Centrality: 18 of 25. Martins is a middle author, and the paper sits in his constraint solving line.
  - Headroom: 15 of 20. Open questions include which orderings help which encodings and whether conflicts track the runtime result.
  - Scale invariance: 11 of 15. A per-formula effect is visible on single formulas, but a small sample cannot show the paper's aggregate counts.
  - Application and fit: 8 of 10. The work is pure Python on CPU, with pip solvers.
  - Total: 76 of 100.

## Chosen paper

Winner: The Impact of Literal Sorting on Cardinality Constraint Encodings (AAAI 2025). It is the first of the 2 candidates that passes the gate. It has MIT code built on pip PySAT, the formulas ship in the repo, and the headline effect (Proximity versus Natural on the same encoding) can be measured with conflict counts on a CPU. Candidate 1 needs a 6B model on CUDA and a Defects4J toolchain.
