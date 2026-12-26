# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: abbbf4fd57e3d998f7e13c8998fa78808c153ee15ae111c0110e8ad30d8e7df3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Question F (7): how long did a reviewer's reply take in the earlier simulated runs on
bench/dm/_memory.py? Reads every r<round>_<seat>-sim_<stamp>.json of every run folder whose
report names that file. Nothing is started."""
import json, pathlib, statistics, sys
from statsmodels.stats.proportion import proportion_confint
REPO = pathlib.Path(__file__).resolve().parents[3]
KEYS = ("duration_s", "elapsed_s", "duration", "elapsed", "latency_s", "wall_s")
runs, took, no_key = [], [], 0
for rep in sorted((REPO / "bench/logs").glob("sim45_*/*_report.json")):
    if "_memory.py" not in rep.read_text(encoding="utf-8", errors="replace")[:400000]:
        continue
    runs.append(rep.parent.name)
    for reply in sorted(rep.parent.glob("r[0-9]*_*-sim_*.json")):
        try:
            d = json.loads(reply.read_text(encoding="utf-8"))
        except ValueError:
            continue
        meta = d.get("metadata") if isinstance(d.get("metadata"), dict) else {}
        v = meta.get("elapsed") if isinstance(meta.get("elapsed"), (int, float)) else next(
            (d[k] for k in KEYS if isinstance(d.get(k), (int, float))), None)
        if v is None:
            no_key += 1
        else:
            took.append(float(v))
took.sort()
n = len(took)
print(f"{len(runs)} run folders, {n} replies with a duration, {no_key} without")
if n:
    over = lambda s: sum(t > s for t in took)
    lo, hi = proportion_confint(over(3600), n, method="wilson")
    print(f"median {statistics.median(took):.1f} s | 95th of 100 {took[min(n - 1, int(0.95 * n))]:.1f} s | longest {took[-1]:.1f} s")
    print(f"over 900 s: {over(900)} | over 3,600 s: {over(3600)} of {n}, Wilson 95% [{lo:.4f}, {hi:.4f}] | over 5,400 s: {over(5400)}")
