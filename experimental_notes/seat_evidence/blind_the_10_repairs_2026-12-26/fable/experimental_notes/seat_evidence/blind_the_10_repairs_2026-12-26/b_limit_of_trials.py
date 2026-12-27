# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d0b31df76456b93c11aa100d1ea3663736a1546726c824bef4dc51744091296c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B(a): what a trial of a repair costs in a real run, and what the limit per round leaves untried.

Cost: from the console log of the orchestrator run itself, the seconds between each line
`fix-efficacy C....: OUTCOME` and the line before it (an upper bound for that trial).
Backlog: the repairs that could be tried (a repair in block form and a test), by the round their
finding was filed, from the run's own register; then first come, first tried, under a limit.
FALSIFIED where the limit in force leaves repairs untried at the end of the run's 6 rounds.
Run: CDSFL_SHADOW_LOG_DIR=/tmp/fable_shadow python3 <this file>"""
import collections, json, os, pathlib, re, statistics, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_shadow")
import bench.reference_runner_v3 as R
RUN = ROOT / "bench/logs/orchestrator_sim_20261225T234012Z"

def at(line):
    m = re.match(r"\[(\d\d):(\d\d):(\d\d)\]", line)
    return int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) if m else None

before, costs = None, []
for line in (RUN / "console.log").read_text(errors="replace").splitlines():
    now = at(line)
    if "fix-efficacy C" in line and None not in (now, before):
        costs.append((now - before) % 86400)
    before = now if now is not None else before
print(f"trials logged: {len(costs)}; seconds each, at most: median {statistics.median(costs)}, "
      f"largest {max(costs)}, all together {sum(costs)}")

entries = json.loads((RUN / "b20_memory_report.json").read_text())["registry"]["entries"]
filed = collections.Counter(e.get("open_since_round", 0) for e in entries.values()
                            if "<<<<" in (e.get("proposed_fix") or "") and e.get("falsifier_code"))
rounds = max(filed) + 1
print("repairs that can be tried, by the round of their finding:", [filed[r] for r in range(rounds)])

def left_untried(limit):
    waiting = 0
    for r in range(rounds):
        waiting = max(0, waiting + filed[r] - limit)
    return waiting

for limit in sorted({5, 10, R.FIX_EFFICACY_PER_ROUND_LIMIT}):
    print(f"  limit {limit:2}: untried after round {rounds - 1}: {left_untried(limit):2}; "
          f"cost of a full round at the largest trial: {limit * max(costs)} s")
if left_untried(R.FIX_EFFICACY_PER_ROUND_LIMIT):
    print(f"FALSIFIED: under the limit in force ({R.FIX_EFFICACY_PER_ROUND_LIMIT}) "
          f"{left_untried(R.FIX_EFFICACY_PER_ROUND_LIMIT)} repairs of this run never come to their trial")
