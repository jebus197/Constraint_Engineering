# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6c274d675b412f349f49caac12ba5e76c0c9dcdb3c1b8a7763285a481ef40f8a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A(b): every name the old reader gave and the new one does not, by answer, with what each
reader returned and what the new reader said. usage: qa_the_names_that_are_gone.py"""
import json, pathlib, collections
E = pathlib.Path(__file__).resolve().parent
a = json.loads((E / "qa_archive_old.json").read_text()); b = json.loads((E / "qa_archive_new.json").read_text())
L = json.loads((E / "qa_lists.json").read_text())
by = collections.defaultdict(list)
for kind, f, i in L["gone"]:
    by[kind, f].append(i)
short = lambda n, seat: n[len(seat) + 1:] if n.startswith(seat + "_") else n
for (kind, f), names in sorted(by.items()):
    seat = a[f][0]
    print(f"{kind} | {f}\n   gone {[short(n, seat) for n in names]}")
    print(f"   old {[(short(x[0], seat), x[2], (x[3] or '')[:38]) for x in a[f][2]][:6]}")
    print(f"   new {[(short(x[0], seat), x[2], (x[3] or '')[:38]) for x in b[f][2]][:6]}")
    print(f"   said {[s.split(']', 1)[-1].strip()[:110] for s in b[f][3]][:3]}")
print(len(by), "answers;", sum(len(v) for v in by.values()), "names")
