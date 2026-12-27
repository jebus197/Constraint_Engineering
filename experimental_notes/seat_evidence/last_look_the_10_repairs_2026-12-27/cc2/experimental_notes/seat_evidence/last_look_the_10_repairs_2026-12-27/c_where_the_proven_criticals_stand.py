# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f42c69c232ab1a3124d5d5264d462643aa1416ab919962b34292128fefa74531
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question C: the measurement the brief did not print, the other side of its own.

The brief: sorted together, 18 critical UNDECIDED findings in 7 of 51 runs would drop below the
10th row. Here, for the order of this tree (every undecided row first, then the proven ones),
the same count for the critical PROVEN rows (severity >= 0.7, its test shows the fault, no tool
saw a repair cure it), and how many of them stand behind an undecided row of LOWER severity.
Every archived run once (registers.py); complete list, so no interval. Nothing is written.
    python3 <this file>
"""
import collections, contextlib, io, os, pathlib, sys, tempfile, types
EV = pathlib.Path(__file__).resolve().parents[3] / "experimental_notes/evidence/the_10_repairs_2026-12-26"
sys.path.insert(0, str(EV))
from registers import ROOT, registers  # noqa: E402
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/opus_last/shadow")
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    from bench.reference_runner_v3 import findings_for_a_person
UNSEEN = "its test shows the fault, and no tool has seen that test fall silent"
sev = lambda x: float(x["severity"] or 0)  # noqa: E731
c = collections.Counter()
worst = (0, "", 0)
for f, report, entries in registers():
    rows = findings_for_a_person(types.SimpleNamespace(entries=entries))
    if not rows:
        continue
    c["runs with a list"] += 1
    proven = [(n, x) for n, x in enumerate(rows) if x["message"].startswith(UNSEEN)]
    waiting = [x for x in rows if not x["message"].startswith(UNSEEN)]
    crit = [(n, x) for n, x in proven if sev(x) >= 0.7]
    c["critical proven rows"] += len(crit)
    low = [(n, x) for n, x in crit if n >= 10]
    c["of these below the 10th row"] += len(low)
    c["runs in which that is so"] += bool(low)
    behind = [(n, x) for n, x in crit if any(sev(w) < sev(x) for w in waiting)]
    c["critical proven rows behind an undecided row of lower severity"] += len(behind)
    c["runs in which that is so (2)"] += bool(behind)
    c["of these, behind an undecided row below 0.7"] += sum(any(sev(w) < 0.7 for w in waiting) for _ in behind)
    for n, x in crit:
        if n > worst[0]:
            worst = (n + 1, f.parent.name, len(rows))
for k, v in c.items():
    print(f"{v:5d}  {k}")
print("worst place of a critical proven row:", worst)
