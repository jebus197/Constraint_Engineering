# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d347016d4c41fd73c65bca1c8614ef6ce25295e4e069c1867fe162cf8f84c22f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION F, seat `fable` (fork): the 25 stand-in runs of `archive_counts.py ends`, one by one, as
that part tells them apart, and what "cut to N rounds" makes of each.

usage: python3 -B <this file>       from the project folder
"""
import importlib.util
import pathlib
import sys

REPO = pathlib.Path.cwd()
spec = importlib.util.spec_from_file_location(
    "archive_counts", REPO / "experimental_notes/evidence/archive_counts_2026-12-24/archive_counts.py")
AC = importlib.util.module_from_spec(spec)
spec.loader.exec_module(AC)
seen = {}
for p, d in AC.reports():
    rows = [r for r in (d.get("rounds") if isinstance(d.get("rounds"), list) else []) if isinstance(r, dict)]
    if rows and any(str(m).endswith("-SIM") for m in d.get("models") or []):
        took = tuple(round(r.get("elapsed_s") or 0) for r in rows)
        seen.setdefault((took, d.get("start_time")), (
            p.parent.name[:46], len(rows), d.get("converged_at"), bool(d.get("halted")), d.get("halted_at_round"),
            d.get("max_rounds") or (d.get("_declared_config") or {}).get("max_rounds"),
            str(d.get("stop_reason") or d.get("convergence_reason") or "")[:34]))
runs = sorted(seen.values())
short = {4: [], 6: []}
for name, n, at, halted, halted_at, cap, why in runs:
    print(f"  {name:47s}{n:2d} rounds  converged_at={at!s:5s} halted={halted!s:5s} at={halted_at!s:5s} cap={cap!s:5s} {why}")
    for limit in short:
        if n < limit and at is None and not halted:
            short[limit].append(name)
print(f"{len(runs)} runs")
for limit, names in short.items():
    print(f"cut to {limit}: counted 'out of rounds' though fewer than {limit} rounds are on record and no verdict "
          f"or halt ended them (what rounds {min(limit, 99)} would have brought is not known): {len(names)} {names}")
