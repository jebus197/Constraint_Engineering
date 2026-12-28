# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5242563917dc90c5f75ffdec324f561b8c742cd68a7976c1bb6cda1b699ca9a5
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable`, question C (c). Does filing the small faults raise the chance of the halt on
findings no instrument read? Counts over every archived `runner_state.json` (a complete list,
so no interval), by the runner's own membership rule. Starts nothing.

    python3 experimental_notes/seat_evidence/blind_the_6_decisions_2026-12-28/C_filed/halt_on_small_findings.py
"""
from __future__ import annotations

import json
import math
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[4]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="fable_C_shadow_"))
sys.path.insert(0, str(ROOT))
import bench.reference_runner_v3 as rr                      # noqa: E402

CUT = rr.CRITICAL_SEVERITY_THRESHOLD
BOUND = rr.RunnerConfig().max_irreducible_queue
TERMINAL = {"MERGED", "CLOSED", "REFUTED", "DUPLICATE", "CONFIRMED"}


def wilson(k: int, n: int, z: float = 1.959964) -> str:
    if not n:
        return "[n/a]"
    p = k / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return f"[{max(0.0, mid - half):.4f}, {min(1.0, mid + half):.4f}]"


print(f"critical cut {CUT}, bound {BOUND}, NO_READING_ROUTING_VERDICTS {sorted(rr.NO_READING_ROUTING_VERDICTS)}")
runs = small_open = small_members = runs_with_small_member = turned = 0
worst = []
for f in sorted((ROOT / "bench" / "logs").glob("*/runner_state.json")):
    try:
        entries = json.loads(f.read_text(encoding="utf-8"))["registry"]["entries"]
    except Exception:                                       # noqa: BLE001
        continue
    runs += 1
    members = {cid for cid, _ in rr._irreducible_queue_members(entries)}
    opens = [c for c, e in entries.items() if e.get("status") not in TERMINAL and (e.get("severity") or 0.0) < CUT]
    had_turn = [c for c in opens if entries[c].get("routing_history")]
    mine = [c for c in opens if c in members]
    small_open += len(opens)
    turned += len(had_turn)
    small_members += len(mine)
    runs_with_small_member += bool(mine)
    worst.append((len(members), len(mine), len(opens), len(had_turn), f.parent.name[:60]))
print(f"archived states read: {runs} (complete list)")
print(f"small findings left open at the end: {small_open}; of them the ladder had a turn on {turned}; "
      f"of them counted by the halt: {small_members}")
print(f"runs in which at least 1 small finding is counted by the halt: {runs_with_small_member} of {runs}")
for row in sorted(worst, reverse=True)[:6]:
    print("   queue=%d of them small=%d | small open=%d, ladder had a turn=%d | %s" % row)

# What the runner does with 3 of them: its own alarm, on a register that holds nothing else.
class Reg:
    def __init__(self, entries): self.entries = entries
    irreducible_queue_count = rr.FindingRegistry.irreducible_queue_count


for n in (2, 3):
    entries = {f"C{i:04d}": {"status": "OPEN", "severity": 0.2, "description": "a small fault, filed",
                             "verdicts": [], "routing_history": [{"round": 2, "verdict": "UNRESOLVED"}]}
               for i in range(n)}
    try:
        alarm = rr.build_irreducible_queue_alarm(Reg(entries), rr.RunnerConfig(), 4)
        print(f"{n} small findings (severity 0.2) the ladder answered UNRESOLVED: alarm "
              + ("None, the run goes on" if alarm is None else
                 f"FIRES -> the run halts, keys {sorted(alarm)[:6]}"))
    except Exception as exc:                                # noqa: BLE001
        print(f"{n}: could not play the alarm itself ({type(exc).__name__}: {exc}); "
              f"split={rr._irreducible_queue_split(entries)} against bound {BOUND}")
