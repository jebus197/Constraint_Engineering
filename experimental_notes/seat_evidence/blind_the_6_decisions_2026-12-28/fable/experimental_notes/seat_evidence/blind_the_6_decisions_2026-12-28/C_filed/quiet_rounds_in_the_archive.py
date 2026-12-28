# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d9b04af0b3cdaf5c9340280620530b7b23ae60b3e9ac899e22b60e00c7b090d3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable`, question C (c). How many archived rounds pass the state rule's count of new findings
(at most 2, of any severity), and how many would still pass with 1, 2 or 3 more filed per round.
Every archived `runner_state.json` (a complete list). Reads json only."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
rounds = []
runs = 0
for f in sorted((ROOT / "bench" / "logs").glob("*/runner_state.json")):
    try:
        counts = json.loads(f.read_text(encoding="utf-8")).get("novelty_counts") or []
    except Exception:                                       # noqa: BLE001
        continue
    counts = [c for c in counts if isinstance(c, (int, float))]
    if counts:
        runs += 1
        rounds += counts


def streak(counts, more, need=3):
    run = 0
    for c in counts:
        run = run + 1 if c + more <= 2 else 0
        if run >= need:
            return True
    return False


print(f"runs with a count of new findings per round: {runs}; rounds: {len(rounds)}")
for more in (0, 1, 2, 3):
    ok = sum(1 for c in rounds if c + more <= 2)
    print(f"  with {more} more filed in every round: {ok} of {len(rounds)} rounds pass the count (at most 2 new)")
per_run = []
for f in sorted((ROOT / "bench" / "logs").glob("*/runner_state.json")):
    try:
        counts = [c for c in (json.loads(f.read_text(encoding="utf-8")).get("novelty_counts") or [])
                  if isinstance(c, (int, float))]
    except Exception:                                       # noqa: BLE001
        continue
    if counts:
        per_run.append(counts)
for more in (0, 1, 2, 3):
    print(f"  with {more} more: {sum(streak(c, more) for c in per_run)} of {len(per_run)} runs hold 3 such rounds in a row")
