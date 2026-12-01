# Feasibility

Checked 2026-12-01 on an Apple M4 Pro laptop, CPU only.

## Tools

| Tool | Version | Source |
|---|---|---|
| uv | 0.11.31 | Homebrew |
| CPython | 3.12.13 | uv managed |
| python-sat | 1.8.dev16 | PyPI wheel, pinned in environment/uv.lock |
| CaDiCaL | 1.9.5, bundled in python-sat as `cadical195` | inside the wheel |
| pytest | 8.3.5 | PyPI wheel |

No compiler was used. The C++ Proximity tool was not built; Proximity without AMO is reimplemented in src/litsort.py from tools/proximity/main.hpp (MIT).

## Install commands used

```
cd environment
uv lock --python 3.12
uv sync --python 3.12
```

## Pinned inputs

Repo jreeves3/LiteralSorting at 391b51c18f95b57ba7198ea079472adeb90e9a0b, cloned to cache/repos/study-027-LiteralSorting.

| File | sha256 |
|---|---|
| benchmarks/aes-key-recovery-AES2-70-62-sat.knf | 73d2602e241e2b79c81db00844b8f14f2cdbde4134a97bc8b0e6adc95f84d5fc |
| benchmarks/aes-key-recovery-AES2-70-62-unsat.knf | c7eede644d28e04f430aeb59ffe9ce811b75c78dd5e70e2adc52b4e953ec73b7 |
| benchmarks/drmx-cryptogen-wolfram72_1-sat.knf | b7e48ceb9303a33f820d795bca94b58216017d878749868cbf198e30eec9a5ca |
| benchmarks/drmx-cryptogen-wolfram72_1-unsat.knf | c0964756694c722115480880f5f366c716b950b4f142b5999f7dade0312c32f2 |
| benchmarks/extension-enforcement-..._strict_com_100_0.05_4_20_3-sat.knf | f3612fc0920eb55f9dc05c7e4032f3200fbf44e5dd660072be672877123399d4 |
| benchmarks/extension-enforcement-..._strict_com_100_0.05_4_20_3-unsat.knf | 9cdf0b8db3c8530a1e126c43d6771adacdf43574e3c9db262c79c0554606f69f |
| benchmarks/maxsquare-7-33-unsat.knf | 574588885e8c84a586987830b78ada74dba30255b8fd4620e3b690f8656b2639 |
| data/kmtotalizer-paper.csv | a3de8995ae732ede0702ed288dcc93e7775dc7f51bb9b0fdd1ac00fb3ead277a |

## Preflight

- `cadical195` accepts `conf_budget` and `solve_limited`, and `accum_stats()` returns a conflict count (checked on a 4-clause formula).
- maxsquare-7-33-unsat with Proximity: UNSAT in 32,164 conflicts, 0.87 s.
- Proximity order on the extension-enforcement UNSAT file (16,000 variables, 142,480 clauses, 9,600 cardinality literals): 5.89 s wall in the preflight, 3.7 s CPU inside the baseline.
- Throughput on the extension-enforcement pair: about 1,400 to 3,000 conflicts per CPU second; a 200,000 conflict budget costs 89 to 146 s wall per unsolved run.
- Unit tests: `environment/.venv/bin/python -m pytest -q tests` gave 6 passed.
- Disk: the environment and results use well under 1 GB; the formulas stay in the shared cache.
