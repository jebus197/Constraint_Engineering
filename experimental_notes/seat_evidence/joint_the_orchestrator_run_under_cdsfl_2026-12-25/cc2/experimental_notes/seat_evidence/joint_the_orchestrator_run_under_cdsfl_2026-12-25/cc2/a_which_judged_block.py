# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 24e61e88fa44c4b839929230d0de38fa45f32b1df40e30a4c9ea726afd333093
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Which judged block does the reader since 25 December hand to a finding although the 6 readers
judged it belongs to none, and which finding gets it? Runs the real script and reader."""
import collections, importlib.util, json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[4]
spec = importlib.util.spec_from_file_location("w", REPO / "scripts/where_each_test_went_2026-12-25.py")
w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
w.reader()._log = lambda *a, **k: None
items = json.loads(w.JUDGED.read_text(encoding="utf-8"))["blocks"]
by = collections.defaultdict(list)
for x in items:
    by[x["reply"]].append(x)
for name, blocks in sorted(by.items()):
    got = w.reply_of(w.LOGS / name)
    if got is None:
        continue
    rows = w.both_ways(*got, old=False)
    for x in blocks:
        holders = sorted({r[0] for r in rows if r[2] and w.digest(r[2]) == x["block"]})
        if x["finding"] in ("NONE", "UNCLEAR") and holders:
            print("HANDED OVER:", name, "| judged:", x["finding"], "| to:", holders,
                  "| fields:", {k: v for k, v in x.items() if k not in ("reply", "block")})
        elif x["finding"] not in ("NONE", "UNCLEAR") and x["finding"] not in holders and holders:
            print("TO ANOTHER:", name, x["finding"], holders)
