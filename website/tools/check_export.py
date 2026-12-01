"""Accept a case-note export only if it ties back to the built data.json: same sha256, known claim ids, and run fields equal to the projected rows."""
import hashlib
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KEYS = ("knf", "arm", "seed", "fraction", "budget", "status", "conflicts", "locality")


def load_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("FAIL no data.json in dist/ or public/")


def main(path):
    note = json.load(open(path))
    data = load_data()
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    problems = []
    if digest != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if note.get("schema") != 1 or note.get("kind") != "case-note":
        problems.append("not a schema 1 case-note")
    if note.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from data.json")
    if note.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    ids = {c["id"] for c in data["claims"]}
    if not note.get("claim_ids") or not set(note["claim_ids"]) <= ids:
        problems.append("claim_ids missing or unknown")
    runs = note.get("runs") or []
    if len(runs) != 2:
        problems.append("a case note holds exactly 2 runs (selected and compared)")
    for r in runs:
        match = [d for d in data["runs"] if all(d[k] == r.get(k) for k in KEYS)]
        if len(match) != 1:
            problems.append(f"run {r.get('knf')} {r.get('arm')} f={r.get('fraction')} seed={r.get('seed')} does not match exactly one projected row")
    if runs and len({r.get("knf") for r in runs}) != 1:
        problems.append("both runs must come from the same formula")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
