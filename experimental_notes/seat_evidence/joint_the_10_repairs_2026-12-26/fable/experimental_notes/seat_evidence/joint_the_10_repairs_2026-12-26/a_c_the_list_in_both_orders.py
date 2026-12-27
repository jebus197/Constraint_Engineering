# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c291dc9aa16ee3625441e7d72bdde10fb36dbd1fb232f435403316ac54c61314
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(c): the list for a person of archived runs, read in both orders, cut after 10 rows.

`fable`: the gravest first, among equals the ones a tool handed over (as RR sorts now).
`cc2`  : the ones a tool handed over first, among them the gravest.
For each run with more than 10 rows it prints, for the first 10 rows of each order: how many are
critical (severity >= 0.7), how many a tool handed over (`hil_escalated`), and how many of the
run's critical rows and of its handed-over rows fall behind row 10. Then the 2 lists of the run
named as 1st argument (default: the longest). Each archived run once. Nothing is written.
"""
import contextlib
import io
import pathlib
import sys
import types

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "experimental_notes/evidence/the_10_repairs_2026-12-26"))
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
from registers import registers  # noqa: E402
import reference_runner_v3 as R  # noqa: E402


def sev(row):
    try:
        return float(row["severity"] or 0)
    except (TypeError, ValueError):
        return 0.0


rows_of, lost = {}, {"fable": [0, 0], "cc2": [0, 0]}
runs = differ = top_differs = grave_handed_cut = 0
for path, report, entries in registers():
    reg = types.SimpleNamespace(entries=entries)
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        fable = R.findings_for_a_person(reg)
    if len(fable) <= 10:
        continue
    runs += 1
    handed = lambda r, entries=entries: bool(entries[r["finding"]].get("hil_escalated"))     # noqa: E731
    cc2 = sorted(fable, key=lambda r: (not handed(r), -sev(r)))
    rows_of[path.parent.name] = (fable, cc2, handed)
    for name, order in (("fable", fable), ("cc2", cc2)):
        lost[name][0] += sum(sev(r) >= 0.7 for r in order[10:])
        lost[name][1] += sum(handed(r) for r in order[10:])
    differ += [x["finding"] for x in fable[:10]] != [x["finding"] for x in cc2[:10]]
    top_differs += fable[0]["finding"] != cc2[0]["finding"]
    grave_handed_cut += sum(handed(r) and sev(r) >= 0.7 for r in fable[10:]) > 0
print(f"{runs} archived runs leave a list of more than 10 rows")
print(f"  the first 10 rows differ between the 2 orders in {differ} of them, the 1st row in {top_differs}; "
      f"in {grave_handed_cut} a row that is both critical and handed over stands behind row 10 in fable's order")
for name, (crit, hand) in lost.items():
    print(f"  order of {name:5}: behind row 10 stand {crit} critical rows and {hand} rows a tool handed over")
name = sys.argv[1] if len(sys.argv) > 1 else max(rows_of, key=lambda k: len(rows_of[k][0]))
fable, cc2, handed = rows_of[name]
print(f"{name}: {len(fable)} rows, {sum(sev(r) >= 0.7 for r in fable)} critical, {sum(map(handed, fable))} handed over by a tool")
for label, order in (("fable", fable), ("cc2", cc2)):
    print(f"  first 10 in the order of {label}:")
    for r in order[:10]:
        print(f"    {r['finding']} sev {sev(r):.2f} {r['status']:11} {'TOOL' if handed(r) else '    '} {str(r['message'])[:80]}")
