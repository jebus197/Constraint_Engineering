"""How long the review panel's 2 Claude reviewers thought at their highest level (`max`, since 2026-12-13).

The time a reviewer of a paid run gets for 1 answer rests on these times (the list of reviewers in
bench/experiment_11_orchestrator.py). Each record of a round names the seconds of the whole question, all attempts together,
and 1 row for each attempt; the panel cuts an attempt off after 5,400 s.
usage: python3 -I panel_times.py [THE PROJECT]"""
import json
import statistics
import sys
from pathlib import Path

LOGS = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]) / "bench" / "logs"
rows = []
for record in sorted(p for name in ("cc2", "fable") for p in LOGS.glob(f"*_2026-12-*/{name}.json")):
    day = record.parent.name[-10:]
    said = json.loads(record.read_text(encoding="utf-8"))
    if "2026-12-13" <= day <= "2026-12-28" and said.get("elapsed_s") and (said.get("text") or said.get("reply") or said.get("chars")):
        rows.append((said["elapsed_s"], len(said.get("attempts") or [1]), record.parent.name, record.stem))
took = sorted(r[0] for r in rows)
print(len(took), "answers; the middle one after", statistics.median(took), "s, the longest after", took[-1], "s;",
      sum(t > 3600 for t in took), "took longer than 3,600 s")
print("asked more than once, because an attempt was cut off or refused:")
for t, n, where, who in rows:
    if n > 1:
        print(f"  {who} in {where}: {n} attempts, {t} s together")
