# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 2e4ce54ed7a13f12641164c717deb072216861c815d75e4c510ff88d1442e4cb
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A(c): call the producer test that runs the triage script, by hand, in a copy
without .git; and list which real archive folders make the loop count nonzero.
Usage: python3 -B a_triage_without_history.py REPO"""
import importlib.util, io, contextlib, pathlib, sys, json, re
REPO = pathlib.Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location("prod", REPO / "bench/tests/test_this_batchs_producers_execute_2026-11-30.py")
P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
row = [p for p in P.PRODUCERS if p[0].startswith("my_triage")][0]
print("has .git:", (REPO / ".git").exists())
try:
    P.TestEachProducerRunsAndPrintsItsHeadline().test_it_exits_zero_and_prints_its_headline(*row)
    print("producer test: PASS")
except AssertionError as e:
    print("producer test: FAIL ->", str(e).splitlines()[0], "|", str(e).strip().splitlines()[-1][:110])
# which folders carry hil_review TRUE (same predicate as the producer's walk)
def walk(o):
    if isinstance(o, dict):
        return any((k == "hil_review" and v is True) or walk(v) for k, v in o.items())
    if isinstance(o, list):
        return any(walk(x) for x in o)
    return False
hits = []
for d in sorted(x for x in (REPO / "bench/logs").iterdir() if x.is_dir()):
    for f in list(d.rglob("*.json"))[:60]:
        raw = f.read_text(encoding="utf-8", errors="replace")
        if '"hil_review"' in raw:
            try:
                if walk(json.loads(raw)):
                    hits.append(d.name); break
            except ValueError:
                pass
print("folders recording hil_review TRUE:", hits)
