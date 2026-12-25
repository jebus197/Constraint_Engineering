# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: be69d816864997ab24cc0ab41e897e409a54882a8052d2b9798758381c10957c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Which judged blocks does the new reader hand over wrongly or lose? Prints each with context."""
import collections, json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))
import importlib.util
spec = importlib.util.spec_from_file_location("w", REPO / "scripts" / "where_each_test_went_2026-12-25.py")
w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
w.reader()._log = lambda *a, **k: None
items = json.loads(w.JUDGED.read_text())["blocks"]
by_reply = collections.defaultdict(list)
for x in items: by_reply[x["reply"]].append(x)
for name, blocks in sorted(by_reply.items()):
    got = w.reply_of(w.LOGS / name)
    if got is None: continue
    rows = w.both_ways(*got, old=False)
    for x in blocks:
        holders = {r[0] for r in rows if r[2] and w.digest(r[2]) == x["block"]}
        if x["finding"] in ("NONE", "UNCLEAR"):
            what = "no test, yet handed over" if holders else "ok"
        elif x["finding"] in holders: what = "ok"
        elif holders: what = "to another finding"
        elif any(r[0] == x["finding"] and r[2] for r in rows): what = "its finding has another of its tests"
        else: what = "lost"
        if what != "ok":
            print(what, "|", x["item"], name, "| judged:", x["finding"], "| holders:", sorted(holders), "| chosen_as:", x["chosen_as"], "| why:", x["why"][:200])
