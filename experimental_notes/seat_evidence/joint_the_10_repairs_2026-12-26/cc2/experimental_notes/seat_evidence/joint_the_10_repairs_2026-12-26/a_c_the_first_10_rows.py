# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b9311840c6fb311b2c9417a4abb38552e620314e9739e0bb199a4b31a471c5e6
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(c): the list for a person read in both orders; what do the first 10 rows hold?

For every archived run (counted once, by `registers.py` of the evidence folder) the list that
`findings_for_a_person` gives now (fable's order: gravest first, then the ones a tool handed over)
is set beside cc2's blind-round order (the ones a tool handed over first, then the gravest).
Counted: in the first 10 rows, critical rows (severity >= 0.7) and rows a tool handed over; and the
critical rows and tool-handed rows that fall BELOW row 10. Complete list of runs, so no interval.
"""
import contextlib, io, os, pathlib, sys, tempfile, types, collections
EV = pathlib.Path(__file__).resolve().parents[3] / "experimental_notes/evidence/the_10_repairs_2026-12-26"
sys.path.insert(0, str(EV))
from registers import ROOT, registers  # noqa: E402
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
os.environ["CDSFL_SHADOW_LOG_DIR"] = tempfile.gettempdir()
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    from bench.reference_runner_v3 import findings_for_a_person

def sev(r):
    try:
        return float(r["severity"] or 0)
    except (TypeError, ValueError):
        return 0.0

tot = collections.Counter()
for f, report, entries in registers():
    rows = findings_for_a_person(types.SimpleNamespace(entries=entries))
    if len(rows) <= 10:
        continue
    tot["runs with more than 10 rows"] += 1
    tool = lambda r: bool(entries[r["finding"]].get("hil_escalated"))
    cc2 = sorted(rows, key=lambda r: (not tool(r), -sev(r)))
    for name, order in (("fable (in force)", rows), ("cc2 (blind)", cc2)):
        top, rest = order[:10], order[10:]
        tot[(name, "critical in first 10")] += sum(sev(r) >= 0.7 for r in top)
        tot[(name, "tool-handed in first 10")] += sum(tool(r) for r in top)
        tot[(name, "critical below row 10")] += sum(sev(r) >= 0.7 for r in rest)
        tot[(name, "critical AND tool-handed below row 10")] += sum(sev(r) >= 0.7 and tool(r) for r in rest)
        tot[(name, "tool-handed below row 10")] += sum(tool(r) for r in rest)
    tot["critical rows in all"] += sum(sev(r) >= 0.7 for r in rows)
    tot["tool-handed rows in all"] += sum(tool(r) for r in rows)
    tot["tool-handed rows below 0.7"] += sum(tool(r) and sev(r) < 0.7 for r in rows)
for k, v in tot.items():
    print(f"{v:5d}  {k}")
