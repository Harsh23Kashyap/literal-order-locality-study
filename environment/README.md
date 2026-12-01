# Environment

Needs uv and an internet connection for the first sync. No compiler, GPU or Docker.

```
cd environment
uv sync --python 3.12      # installs python-sat 1.8.dev16 and pytest 8.3.5 from uv.lock
cd ..
environment/.venv/bin/python -m pytest -q tests
```

The formulas are read from cache/repos/study-027-LiteralSorting (a clone of https://github.com/jreeves3/LiteralSorting at 391b51c). On a fresh machine, clone that commit to the same path or change BENCH in scripts/baseline.py and scripts/extension.py.

Heavy runs go through the toolkit's lock:

```
cd <workspace>/toolkit
python3 -m prt heavy -- <package>/environment/.venv/bin/python <package>/scripts/extension.py
```
