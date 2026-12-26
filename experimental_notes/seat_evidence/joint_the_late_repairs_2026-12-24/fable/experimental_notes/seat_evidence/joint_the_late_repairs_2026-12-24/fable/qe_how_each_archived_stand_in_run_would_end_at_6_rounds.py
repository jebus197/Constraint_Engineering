# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 33a28bc3951a714797c59e28d3df02a0d54575c99703281c6679a7c67720602d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION E, seat `fable` fork C: of the archived stand-in runs, how many would end converged,
halted by the alarm, or out of rounds under a limit of 4 and of 6 rounds, and so how often the
watching program would log DONE and how often HOLD. Read from each run's own report; a run whose
record is shorter than the limit and that neither converged nor halted is counted "unknown".

usage: python3 -B <this file>     from the project folder
"""
import collections
import json
import pathlib

from statsmodels.stats.proportion import proportion_confint

REPO = pathlib.Path.cwd()
seen = {}
for base in ("bench/logs", "bench/logs_quarantine"):
    for p in sorted((REPO / base).glob("*/*report*.json")):
        if p.parent.is_symlink() or ".errata" in str(p):
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if not isinstance(d, dict):
            continue
        seats = d.get("models") or []
        rounds = d.get("rounds") if isinstance(d.get("rounds"), list) else []
        if not rounds or not isinstance(seats, list) or not any("-SIM" in str(s) for s in seats):
            continue
        key = (d.get("start_time"), d.get("total_findings"), d.get("end_time"))
        seen.setdefault(key, (p.parent.name, len(rounds), d.get("converged_at"),
                              d.get("halted_at_round") if d.get("halted") else None))
print(f"{len(seen)} distinct archived stand-in runs")
for limit in (4, 6):
    ends = collections.Counter()
    for name, n, conv, halt in seen.values():
        if conv is not None and conv < limit:
            ends["converged (DONE)"] += 1
        elif halt is not None and halt < limit:
            ends["halted by the alarm (HOLD)"] += 1
        elif n >= limit:
            ends["out of rounds (HOLD)"] += 1
        else:
            ends["unknown: its record is shorter and gives no end"] += 1
    total = sum(ends.values())
    print(f"limit of {limit} rounds:")
    for what, k in sorted(ends.items()):
        lo, hi = proportion_confint(k, total, method="wilson")
        print(f"    {what:48s} {k:2d} of {total} = {k / total:.4f}, Wilson [{lo:.4f}, {hi:.4f}]")
