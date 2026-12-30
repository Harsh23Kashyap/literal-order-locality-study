"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    withheld_inputs = []
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            path = os.path.join(PKG, rel)
            if os.path.isfile(path):
                assert sha256(path) == digest, f"{rel} changed after {name}"
            else:
                withheld_inputs.append(rel)
    expected_withheld = {
        rel
        for rel in withheld_inputs
        if rel == "results/extension-run.json" or rel.startswith("results/extension/receipts/")
    }
    assert len(withheld_inputs) == 61 and set(withheld_inputs) == expected_withheld, "unexpected missing validation inputs"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results", "extension", "runs.jsonl"))]
    assert len(rows) == 60, "public run rows changed"
    assert sum(r["status"] == "UNKNOWN" for r in rows) == 59, "public capped-run count changed"
    assert sum(r["status"] != "UNKNOWN" for r in rows) == 1, "public completed-run count changed"
    keep = ("knf", "arm", "seed", "fraction", "budget", "status", "conflicts", "locality")
    data["runs"] = [{k: r[k] for k in keep} for r in rows]
    data["formulas"] = sorted({r["knf"] for r in rows})
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), "from 60 public rows; 61 private validation inputs remain withheld")


if __name__ == "__main__":
    main()
