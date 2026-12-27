# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3581d3bdfad7d40d38b4457db9ff543077ae584985139ea98d9f9f2bf440d5a8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""F(c): where in the list for a person does its gravest finding stand?

It imports the REAL `findings_for_a_person` and reads the register at the end of every archived
run that has a report with a register (complete list of bench/logs/*/*_report.json). A list is
read from the top, so FALSIFIED where the gravest finding of a list (the greatest severity, which
is a selection and not a sum) does not stand first in at least 1 run. Exits cleanly otherwise.
Run: CDSFL_SHADOW_LOG_DIR=/tmp/fable_shadow python3 <this file>"""
import json, os, pathlib, sys, types
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_shadow")
import bench.reference_runner_v3 as R

def sev(w):
    try:
        return float(w["severity"] or 0)
    except (TypeError, ValueError):
        return 0.0

runs = late = 0
worst = (0, 0, "")
longest = 0
for f in sorted((ROOT / "bench/logs").glob("*/*_report.json")):
    try:
        entries = json.loads(f.read_text(errors="replace"))["registry"]["entries"]
    except Exception:
        continue
    if not isinstance(entries, dict) or not entries:
        continue
    rows = R.findings_for_a_person(types.SimpleNamespace(entries=entries))
    if not rows:
        continue
    runs += 1
    longest = max(longest, len(rows))
    top = max(map(sev, rows))
    place = next(n for n, w in enumerate(rows, 1) if sev(w) == top)
    if place > 1:
        late += 1
        if place > worst[0]:
            worst = (place, len(rows), f.parent.name)
print(f"runs with a list: {runs}; the longest list: {longest} rows")
print(f"runs whose gravest finding does not stand first: {late}; at worst at place {worst[0]} of "
      f"{worst[1]} ({worst[2]})")
if late:
    print("FALSIFIED: a reader who begins at the top does not meet the gravest finding first")
