import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import analyze  # noqa: E402
import litsort as L  # noqa: E402
from pysat.solvers import Solver  # noqa: E402

KNF = "p knf 6 3\n1 2 0\n-3 4 5 0\nk 2 1 3 5 6 0\n"


def _write(tmp_path):
    p = tmp_path / "t.knf"
    p.write_text(KNF)
    return str(p)


def test_parse_and_orders(tmp_path):
    mv, cl, ca = L.parse_knf(_write(tmp_path))
    assert mv == 6 and cl == [[1, 2], [-3, 4, 5]] and ca == [(2, [1, 3, 5, 6])]
    assert L.order_natural(mv, cl, ca) == [1, 3, 5, 6]
    assert sorted(L.order_proximity(mv, cl, ca)) == [1, 3, 5, 6]
    assert L.order_occur(mv, cl, ca)[-1] == 6


def test_proximity_follows_clause_neighbours():
    clauses = [[1, 7], [7, 3], [2, 4, 8, 9]]
    order = L.order_proximity(9, clauses, [(2, [1, 2, 3, 4])])
    assert order.index(3) < order.index(2)


def test_scramble():
    base = list(range(1, 101))
    assert L.scramble(base, 0.0, 1) == base
    s = L.scramble(base, 0.2, 1)
    assert sorted(s) == base and 0 < sum(a != b for a, b in zip(s, base)) <= 20
    assert L.scramble(base, 0.2, 1) == s


def test_encoding_is_at_least_k(tmp_path):
    mv, cl, ca = L.parse_knf(_write(tmp_path))
    cnf, top = L.encode(mv, [], ca, L.order_proximity(mv, cl, ca))
    with Solver(name="cadical195", bootstrap_with=cnf) as s:
        assert s.solve(assumptions=[-1, -3, -5]) is False
        assert s.solve(assumptions=[1, 3, -5, -6]) is True


def test_analyze_dose_response():
    rows = [{"knf": "f", "arm": "proximity_scrambled", "fraction": f, "status": "SAT", "conflicts": int(10 ** (2 + 3 * f)) + i}
            for f in (0.05, 0.2, 0.5, 1.0) for i in range(3)]
    rows.append({"knf": "f", "arm": "proximity", "fraction": 0.0, "status": "SAT", "conflicts": 50})
    res = analyze.analyze(rows, 50000)
    assert res["per_formula"]["f"]["supports"] and res["verdict"] == "inconclusive"


def test_runner_refuses_without_valid_seal(tmp_path):
    script = os.path.join(HERE, "..", "scripts", "extension.py")
    r = subprocess.run([sys.executable, "-c", f"import runpy,sys; sys.argv=['x','pytest-probe']; "
                        f"import prt.integrity as I; I.check_seal=lambda p: ['changed: x']; runpy.run_path({script!r}, run_name='__main__')"],
                       capture_output=True, text=True, env={**os.environ, "PYTHONPATH": "../../toolkit"})
    assert r.returncode != 0 and "seal check failed" in r.stderr
    assert not os.path.exists(os.path.join(HERE, "..", "results", "pytest-probe"))
