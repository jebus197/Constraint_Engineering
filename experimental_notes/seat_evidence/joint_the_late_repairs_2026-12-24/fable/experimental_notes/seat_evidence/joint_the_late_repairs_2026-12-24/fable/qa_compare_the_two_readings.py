# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 27f023f157ae83401f53a6b467f6cb365b368d9c39809fdc236ce795792baa65
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A: the table of archive_counts.py `reader`, from the 2 saved readings, and the lists
behind it: every new name, every name that is gone, every same name with other content.

usage: qa_compare_the_two_readings.py <old.json> <new.json> [<lists out.json>]
"""
import collections, json, pathlib, sys
from statsmodels.stats.proportion import proportion_confint

a = json.loads(pathlib.Path(sys.argv[1]).read_text())
b = json.loads(pathlib.Path(sys.argv[2]).read_text())
assert a.keys() == b.keys()
n = collections.Counter()
runs = {"stand-in": [set(), set()], "real": [set(), set()]}
lists = {"new": [], "gone": [], "changed": []}
for f, (seat, _phase, was, _said) in a.items():
    now = b[f][2]
    kind = "stand-in" if seat.endswith("-SIM") else "real"
    n[kind, "answers"] += 1
    n[kind, "findings before"] += len(was)
    n[kind, "findings now"] += len(now)
    runs[kind][0].add(f.split("/")[0])
    old_ids, new_ids = {x[0]: x for x in was}, {x[0]: x for x in now}
    new = [i for i in new_ids if i not in old_ids]
    gone = [i for i in old_ids if i not in new_ids]
    changed = [i for i, x in new_ids.items() if i in old_ids and old_ids[i] != x]
    n[kind, "names that are new"] += len(new)
    n[kind, "names that are gone"] += len(gone)
    n[kind, "same name, now with other content"] += len(changed)
    n[kind, "said DROPPED or set aside"] += len(b[f][3])
    for name, l in (("new", new), ("gone", gone), ("changed", changed)):
        lists[name] += [[kind, f, i] for i in l]
    if new:
        n[kind, "answers with a new name"] += 1
        runs[kind][1].add(f.split("/")[0])
for (kind, what), k in sorted(n.items()):
    print(f"{k:6d}  {kind}: {what}")
for kind, (every, some) in runs.items():
    k, m = n[kind, "answers with a new name"], n[kind, "answers"]
    lo, hi = proportion_confint(k, m, method="wilson")
    print(f"{kind}: answers that gained a finding {k} of {m} = {k / m:.4f}, Wilson [{lo:.4f}, {hi:.4f}]; "
          f"runs {len(some)} of {len(every)}")
if len(sys.argv) > 3:
    pathlib.Path(sys.argv[3]).write_text(json.dumps(lists, indent=1))
