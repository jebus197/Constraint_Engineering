# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 7590dd9deb198260073691984f81dbea71a71f3bf24d3a12ce5152757bc9c944
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable` (fork C_E), question E(a). How often the parser's last arm (a reply with no finding in it,
filed whole as 1 finding of severity 0.3) has put an entry into a run's register, over every archived
`*_report.json` directly below `bench/logs/<run>/`. Reads only; each run folder once.

    python3 -B E_unstructured_in_the_archive.py
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]
runs = entries = unstructured = runs_with = n_any = 0
status = {}
for run in sorted(p for p in (ROOT / "bench/logs").iterdir() if p.is_dir()):
    reports = sorted(run.glob("*_report.json"))
    if not reports:
        continue
    try:
        reg = json.loads(reports[0].read_text(encoding="utf-8")).get("registry", {}).get("entries", {})
    except (OSError, ValueError):
        continue
    if not isinstance(reg, dict) or not reg:
        continue
    runs += 1
    here = 0
    for e in reg.values():
        entries += 1
        # `source_aliases` holds the name each reviewer gave the finding; the 1st is the name it was filed under.
        names = e.get("source_aliases") or []
        first = str(names[0]) if isinstance(names, list) and names else str(names)
        n_any += any("_UNSTRUCTURED" in str(a) for a in (names if isinstance(names, list) else [names]))
        if first.endswith("_UNSTRUCTURED"):
            here += 1
            status[e.get("status")] = status.get(e.get("status"), 0) + 1
    unstructured += here
    runs_with += bool(here)
print(f"runs with a register: {runs} | entries: {entries} | entries filed by the parser's last arm: {unstructured} "
      f"| runs holding at least 1 such entry: {runs_with}")
print(f"entries with such a name among ALL their names: {n_any}")
print("their final status:", dict(sorted(status.items(), key=lambda kv: -kv[1])))
