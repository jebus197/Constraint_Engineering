# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3790fbdc6c2453ff33c987762519670b56b225998fb8eabc1bfca79b157d3072
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable: does every row of the cells name a registry entry that the run's final report still holds? The pass
mark joins the 2 by `canonical_id`; a row whose entry is gone could hide a filter or a confirmation. No key read.
Run: python3 -B <this file>"""
import json, pathlib
REPO = pathlib.Path(__file__).resolve().parents[4]
rows = gone = runs = with_gone = 0
for run in sorted((REPO / "bench" / "logs").glob("*")):
    logs = sorted(run.glob("specialist_verdicts_r*.json"))
    reports = sorted(run.glob("*_report.json"))
    if not logs or not reports:
        continue
    try:
        entries = json.loads(reports[0].read_text(encoding="utf-8")).get("registry", {}).get("entries", {})
    except ValueError:
        continue
    runs += 1
    missing = 0
    for f in logs:
        for r in json.loads(f.read_text(encoding="utf-8"))["verdicts"]:
            rows += 1
            missing += r.get("canonical_id") not in entries
    gone += missing
    with_gone += bool(missing)
print(f"{runs} runs with a record of the cells and a final report; rows whose registry entry is not in the report: "
      f"{gone} of {rows}, in {with_gone} of the runs")
