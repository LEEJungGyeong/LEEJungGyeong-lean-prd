import hashlib, json, sys, unicodedata, os
from pathlib import Path
root = Path(sys.argv[1])
for bl in ["design/starter-baseline.sha256.json", "design/design-baseline.sha256.json"]:
    data = json.loads((root/bl).read_text(encoding="utf-8"))
    ok = bad = miss = 0
    for rel, exp in data.items():
        p = root/rel
        if not p.exists():
            # try NFD form
            alt = root/unicodedata.normalize("NFD", rel)
            p = alt if alt.exists() else p
        if not p.exists():
            print("MISSING", rel); miss += 1; continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        if h == exp: ok += 1
        else: print("MISMATCH", rel, h); bad += 1
    print(f"{bl}: entries={len(data)} match={ok} mismatch={bad} missing={miss}")
# files on disk not covered by either baseline
covered = set()
for bl in ["design/starter-baseline.sha256.json", "design/design-baseline.sha256.json"]:
    covered |= {unicodedata.normalize("NFC", k) for k in json.loads((root/bl).read_text(encoding="utf-8"))}
for p in sorted(root.rglob("*")):
    if p.is_file():
        rel = unicodedata.normalize("NFC", p.relative_to(root).as_posix())
        if rel not in covered:
            print("NOT_IN_BASELINE", rel, hashlib.sha256(p.read_bytes()).hexdigest())
# filename normalization on disk
for p in (root/"design/official").iterdir():
    n = p.name
    print("NAME", repr(n) if False else n, "NFC" if unicodedata.is_normalized("NFC", n) else "NOT_NFC", "NFD" if unicodedata.is_normalized("NFD", n) else "")
