# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 02aaaad39b5fa9afcbd6060b1e76baadc15b44257561926c657ff70ce2cd4f7f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(a)/(b): draw a fixed-seed sample of the new (or gone) finding names and show each in its answer.

    python3 -B <this> DIFF.json {new,gone} KIND N SEED
Prints, for each drawn name, the lines of the archived answer that carry its F-number.
"""
import json, pathlib, random, re, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
rows = json.loads(pathlib.Path(sys.argv[1]).read_text())
which, kind, n, seed = sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
pool = [(r["file"], r["seat"], x) for r in rows if r["kind"] == kind for x in r[which]]
print(f"pool {len(pool)}")
pick = random.Random(seed).sample(pool, min(n, len(pool)))
for i, (f, seat, x) in enumerate(pick, 1):
    resp = json.loads((REPO / "bench/logs" / f).read_text())["response"]
    num = re.search(r"F\d{2,4}$", x[0])
    num = num.group(0) if num else x[0]
    print(f"\n#{i} {f} seat={seat} id={x[0]} sev={x[2]} desc={x[3][:110]!r}")
    lines = resp.splitlines()
    shown = 0
    for j, ln in enumerate(lines):
        if num in ln and shown < 5:
            print(f"   L{j}: {ln.strip()[:170]}")
            shown += 1
