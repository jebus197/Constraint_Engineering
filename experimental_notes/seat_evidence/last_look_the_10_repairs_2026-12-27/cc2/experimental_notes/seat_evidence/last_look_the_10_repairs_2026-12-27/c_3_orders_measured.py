# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6777fe6f3ebdd3cb295e116cdacd1108356097401b97f5b8786a6668773f0e8a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question C: 3 orders of the list for a person, measured on every archived run once.

  together : gravest first, undecided before proven among equals (the order before this batch)
  this tree: every undecided row first, then the proven ones, each part gravest first
  tiers    : the critical rows first (severity >= CRITICAL_SEVERITY_THRESHOLD), undecided before
             proven, then the rest, undecided before proven; each part gravest first
Counts: critical undecided rows below the 10th row; critical proven rows below the 10th row;
critical rows behind a row that is not critical. Complete list of runs, so no interval.
    python3 <this file>
"""
import collections, contextlib, io, os, pathlib, sys, types
EV = pathlib.Path(__file__).resolve().parents[3] / "experimental_notes/evidence/the_10_repairs_2026-12-26"
sys.path.insert(0, str(EV))
from registers import ROOT, registers  # noqa: E402
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/opus_last/shadow")
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    from bench.reference_runner_v3 import findings_for_a_person, CRITICAL_SEVERITY_THRESHOLD as T
UNSEEN = "its test shows the fault, and no tool has seen that test fall silent"
sev = lambda x: float(x["severity"] or 0)  # noqa: E731
c = collections.Counter()
for f, report, entries in registers():
    rows = findings_for_a_person(types.SimpleNamespace(entries=entries))
    if not rows:
        continue
    filed = list(entries)
    hil = lambda x: not entries[x["finding"]].get("hil_escalated")  # noqa: E731
    proven = lambda x: x["message"].startswith(UNSEEN)  # noqa: E731
    orders = {
        "together": sorted(rows, key=lambda x: (-sev(x), proven(x), hil(x), filed.index(x["finding"]))),
        "this tree": rows,
        "tiers": sorted(rows, key=lambda x: (sev(x) < T, proven(x), -sev(x), hil(x), filed.index(x["finding"]))),
    }
    for name, order in orders.items():
        for n, x in enumerate(order):
            if sev(x) >= T and n >= 10:
                c[(name, "critical " + ("proven" if proven(x) else "undecided") + " rows below the 10th row")] += 1
            if sev(x) >= T and any(sev(y) < T for y in order[:n]):
                c[(name, "critical rows behind a row that is not critical")] += 1
        c[(name, "rows")] += len(order)
print("threshold", T)
for name in ("together", "this tree", "tiers"):
    print(name, {k[1]: v for k, v in sorted(c.items()) if k[0] == name})
