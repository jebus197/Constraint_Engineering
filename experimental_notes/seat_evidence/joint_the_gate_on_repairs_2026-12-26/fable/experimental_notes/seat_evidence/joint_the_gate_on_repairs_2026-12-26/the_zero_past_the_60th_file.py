# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 7960fa133fcd3d094e7285ca54012f25b7e97a58ead49fe7d01a98317e76a3cc
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Is the 0 before B20 a count or a floor? The producer reads only the first 60
JSON files of each folder (`list(d.rglob("*.json"))[:60]`). This walks EVERY JSON
file of every folder the repaired test keeps, with the producer's own predicate
(a key `hil_review` whose value is True, at any depth).

usage: python3 -B the_zero_past_the_60th_file.py <tree>
"""
import json, pathlib, re, sys, time
TREE = pathlib.Path(sys.argv[1]).resolve()
LOGS = TREE / "bench/logs"
RX = re.compile(r"20\d\d-?[01]\d-?[0-3]\d")

def earlier(d):                      # the test's own rule, as dispatched
    day = RX.search(d.name)
    return day is None or day[0].replace("-", "") < "20261225"

def walk(o):                         # the producer's predicate
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "hil_review" and v is True:
                return True
            if walk(v):
                return True
    elif isinstance(o, list):
        return any(walk(x) for x in o)
    return False

t0 = time.time()
kept = sorted(d for d in LOGS.iterdir() if d.is_dir() and earlier(d))
over, unread, true_first, true_past, unparsed = 0, 0, [], [], 0
for d in kept:
    files = list(d.rglob("*.json"))
    if len(files) > 60:
        over += 1
        unread += len(files) - 60
    for i, f in enumerate(files):
        try:
            raw = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if '"hil_review"' not in raw:
            continue
        try:
            hit = walk(json.loads(raw))
        except (ValueError, RecursionError, TypeError):
            if i >= 60:
                unparsed += 1
            continue
        if hit:
            (true_first if i < 60 else true_past).append(str(f.relative_to(LOGS)))
print(f"folders the repaired test keeps: {len(kept)}")
print(f"of them with more than 60 JSON files: {over}  (JSON files the producer never opens: {unread})")
print(f"hil_review TRUE within the first 60 files: {len(true_first)}")
print(f"hil_review TRUE past the 60th file:        {len(true_past)}")
for x in true_past[:12]:
    print("   ", x)
print(f"files past the 60th that hold the key and do not parse: {unparsed}")
print(f"({time.time() - t0:.0f} s)")
if true_past:
    print("FALSIFIED: the 0 before B20 is a floor; a folder of an earlier day records the switch on")
