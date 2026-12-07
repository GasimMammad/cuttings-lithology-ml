"""Check the frozen copies in this repository against the SHA-256 records written before each run.

Records: results/v11/PLAN_HASH.txt (v11, frozen 2 Dec 2026), results/v12/PREREAD_HASH.txt and
results/v12/V12_PLAN_HASH.txt (v12, frozen 6 Dec 2026), results/v12/human_check/kit_hash.json (blinded human check).
The runs used a working folder outside the repository; each recorded path is looked up here under scripts/ or
results/. Files that are not in the repository (large feature arrays, mud-log image tiles, the human-check key and
tiles) are listed as absent, not as failures. V12_PLAN.md was hashed before the mud logs were read
(PREREAD_HASH.txt, 19:04) and edited again before the scoring freeze (V12_PLAN_HASH.txt, 23:28:42, before any label met
a prediction; see docs/results/V12_RESULTS.md); the earlier record is reported as superseded.

Run from the repository root: python scripts/verify_frozen.py"""
import hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def locate(key, rnd):
    """Repository path for a recorded path of round rnd ('v11', 'v12' or 'v12/human_check')."""
    k = key.replace("\\", "/")
    m = re.search(r"cuttings-lithology-ml-v2/(.+)$", k)
    if m:
        return [ROOT / m.group(1)]
    m = re.search(r"sinkite_ml_work_v2/(v1[12])/(.+)$", k)
    if m:
        rnd, k = m.group(1), m.group(2)
    return [ROOT / "scripts" / rnd / k, ROOT / "results" / rnd / k, ROOT / "results" / rnd / "readers" / Path(k).name]


def records():
    j = json.loads((ROOT / "results/v11/PLAN_HASH.txt").read_text())
    yield from (("v11", k, v) for k, v in j.items() if re.fullmatch(r"[0-9a-f]{64}", str(v)) and "." in k)
    for line in (ROOT / "results/v12/PREREAD_HASH.txt").read_text().splitlines():
        if line.strip():
            h, k = line.split(None, 1)
            yield "v12", k.strip(), h
    j = json.loads((ROOT / "results/v12/V12_PLAN_HASH.txt").read_text())
    yield from (("v12", k, v) for k, v in j.items() if re.fullmatch(r"[0-9a-f]{64}", str(v)) and "." in k)
    j = json.loads((ROOT / "results/v12/human_check/kit_hash.json").read_text())
    yield from (("v12/human_check", k, v) for k, v in j.items() if re.fullmatch(r"[0-9a-f]{64}", str(v)))


last = {}  # a later record of the same file supersedes an earlier one (records are read in time order)
rows = []
for rnd, key, h in records():
    hits = [p for p in locate(key, rnd) if p.is_file()]
    rows.append((rnd, key, h, hits))
    for p in hits:
        last[p] = h
ok = bad = absent = superseded = 0
for rnd, key, h, hits in rows:
    if not hits:
        absent += 1
    elif any(sha(p) == h for p in hits):
        ok += 1
    elif any(last[p] != h and sha(p) == last[p] for p in hits):
        superseded += 1
        print(f"superseded {rnd}: {key} (an earlier record; the file matches its later record)")
    else:
        bad += 1
        print(f"MISMATCH {rnd}: {key} -> {hits[0].relative_to(ROOT)}")
print(f"{ok} records match, {superseded} superseded by a later record, {bad} differ, {absent} recorded files are not in the repository")
sys.exit(1 if bad else 0)
