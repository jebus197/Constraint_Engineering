# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 06cfe89c6f98749c6d5157aa69b8d6a8b6d12a9aac30f9f63e13d879d0c88cd0
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""E: the checkable sentences of the 2 settings files, against the archive and the files.

    python3 -B <this>
"""
import json, pathlib, collections
from scipy.stats import fisher_exact
REPO = pathlib.Path(__file__).resolve().parents[3]
runs = {}
for p in sorted((REPO / "bench/logs").glob("*/*_report.json")):
    if p.parent.is_symlink():
        continue
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except ValueError:
        continue
    if not isinstance(d, dict):
        continue
    tgt = str(d.get("target_file") or d.get("test_article") or "")
    seats = d.get("models") or d.get("active_models") or []
    seats = [s if isinstance(s, str) else s.get("label", "") for s in seats] if isinstance(seats, list) else []
    sim = any(str(s).endswith("-SIM") for s in seats) or "sim" in p.parent.name.lower()
    key = (d.get("start_time"), d.get("total_findings"), d.get("end_time"))
    runs.setdefault(key, (p.parent.name, tgt, sim, len(seats), d.get("convergence_reason") or d.get("stop_reason"),
                          d["rounds"] if isinstance(d.get("rounds"), int) else len(d.get("rounds") or [])))
for want in ("bench/dm/_memory.py", "bench/runner_core.py"):
    rows = [r for r in runs.values() if r[1].endswith(want) and r[2]]
    print(f"\n{want}: {len(rows)} stand-in run(s) with a report")
    for r in rows:
        print(f"   {r[0][:48]:48s} seats {r[3]}  rounds {r[5]:2d}  {str(r[4])[:60]}")
for f in ("bench/dm/_memory.py", "bench/runner_core.py"):
    print(f, sum(1 for _ in open(REPO / f, encoding="utf-8")), "lines in this copy")
print("Fisher 8/14 against 11/14, 2 sides: p =", round(fisher_exact([[8, 6], [11, 3]]).pvalue, 4))
