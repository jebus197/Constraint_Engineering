"""If the reviewers file the small faults too, how many of the archived runs would still have 3 rounds in a
row with at most 2 new findings, as the state rule asks (bench/reference_runner_v3.py, max_novel_findings)?

It adds the same number to every round of a run and counts again. How many more will really be filed is not
known. Each archived run is counted once. Run from the project:
python3 -B experimental_notes/evidence/the_6_decisions_2026-12-28/quiet_when_more_is_filed.py
"""
import importlib.util
import json
import pathlib

from scipy.stats import binomtest
from statsmodels.stats.proportion import proportion_confint

REPO = pathlib.Path(__file__).resolve().parents[3]
at = REPO / "experimental_notes/evidence/the_10_repairs_2026-12-26/registers.py"
spec = importlib.util.spec_from_file_location("registers", at)
registers = importlib.util.module_from_spec(spec)
spec.loader.exec_module(registers)

twice = registers.other_names()
runs = []
for f in sorted({p.resolve() for p in (REPO / "bench/logs").glob("*/runner_state.json")}):
    new = json.loads(f.read_text(encoding="utf-8")).get("novelty_counts") or []
    if new and f.parent.name not in twice:
        runs.append(new)


def quiet(new, more):
    return any(max(new[i:i + 3]) + more <= 2 for i in range(len(new) - 2))


def quiet_again(new, more):                                     # the same, counted along the rounds
    row = best = 0
    for n in new:
        row = row + 1 if n + more <= 2 else 0
        best = max(best, row)
    return best >= 3


print(f"{len(runs)} archived runs, {sum(map(len, runs))} rounds")
for more in range(4):
    k = sum(quiet(r, more) for r in runs)
    assert k == sum(quiet_again(r, more) for r in runs)
    low, high = proportion_confint(k, len(runs), method="wilson")
    also = binomtest(k, len(runs)).proportion_ci(method="wilson")
    assert abs(low - also.low) + abs(high - also.high) < 1e-9, "statsmodels and SciPy disagree"
    print(f"{more} more new findings in every round: {k} runs hold 3 quiet rounds in a row = {k / len(runs):.4f}, "
          f"Wilson [{low:.4f}, {high:.4f}]")
