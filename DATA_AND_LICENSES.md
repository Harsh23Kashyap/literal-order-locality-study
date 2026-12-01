# Data and licenses

## Data

- Formulas: 6 KNF files from https://github.com/jreeves3/LiteralSorting at 391b51c (MIT, Copyright 2025 jreeves3). 4 form the cohort (aes-key-recovery-AES2-70-62 SAT and UNSAT, drmx-cryptogen-wolfram72_1 SAT and UNSAT) and 2 the development slice (the extension-enforcement strict_com pair). They are read from a local clone and are not copied into this package or the site. SHA-256 hashes of all 6 are in FEASIBILITY.md.
- Paper: The Impact of Literal Sorting on Cardinality Constraint Encodings, AAAI 2025. Kept only in private/, not redistributed.
- Results in results/ are our own runs and are released under the same MIT licence as the code.

## Software

| Component | Version | Licence | Use |
|---|---|---|---|
| Our code (src, scripts, tests, validate, website) | this package | MIT | everything |
| python-sat | 1.8.dev16 | MIT | encoding and solver bindings |
| CaDiCaL (bundled in python-sat) | 1.9.5 | MIT | SAT solver |
| pytest, pluggy, iniconfig | 8.3.5, 1.7.0, 2.3.1 | MIT | tests |
| packaging | 26.4 | Apache-2.0 OR BSD-2-Clause | test dependency |
| six | 1.17.0 | MIT | python-sat dependency |
| vite | 7.3.8 | MIT | site build |
| typescript | 5.9.3 | Apache-2.0 | site build |

Exact Python pins are in environment/uv.lock and site pins in website/package-lock.json.
