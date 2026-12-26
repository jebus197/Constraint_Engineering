# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e8ebf8f64e3a207058e0d55c1a4a2fa523d06773c0f64d50fcfd30f06a23a640
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Falsifier for the repair of score_o2: the scorer BEFORE (kept copy) and AFTER (real path), same inputs.

1. every archived run: which verdicts change (expected: exactly the runs whose report names a stall);
2. the orchestrator run itself: HOLDS before and after;
3. the rows of the existing test (bench/tests/test_the_orchestrator_scorer_rule_2026-11-03.py), called without pytest's
   runner: all must pass AFTER, and the 3 stall rows must fail BEFORE (a test that cannot fail tests nothing).
Prints FALSIFIED and raises when any of this is not so."""
import importlib.util, pathlib, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]; HERE = pathlib.Path(__file__).resolve().parent
def load(p, name):
    spec = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
before, after = load(HERE / "before/score_the_orchestrator_arm_2026-11-03.py", "sb"), load(REPO / "scripts/score_the_orchestrator_arm_2026-11-03.py", "sa")
runs = sorted(p for p in after.LOGS.glob("*") if p.is_dir()); changed = []
for r in runs:
    b, a = before.score_o2(r), after.score_o2(r)
    if b["verdict"] != a["verdict"]: changed.append((r.name, b["verdict"], a["verdict"], str(a.get("ended"))[:40]))
print("archived runs", len(runs), "| verdict changed in", len(changed), changed)
b20 = after.LOGS / "orchestrator_sim_20261225T234012Z"; print("the orchestrator run: before", before.score_o2(b20)["verdict"], "| after", after.score_o2(b20)["verdict"])
T = load(REPO / "bench/tests/test_the_orchestrator_scorer_rule_2026-11-03.py", "tt")
fn = T.TestTheEndOfARunIsReadFromItsReport.test_converged_held_or_out_of_rounds; rows = fn.pytestmark[0].args[1]
def passes(S, report, verdict):
    with tempfile.TemporaryDirectory() as d:
        try: fn(T.TestTheEndOfARunIsReadFromItsReport(), S, pathlib.Path(d), report, verdict); return True
        except AssertionError: return False
res = [(passes(before, *r), passes(after, *r)) for r in rows]
print("test rows", len(rows), "| pass before", sum(b for b, _ in res), "| pass after", sum(a for _, a in res), "| rows that only the repair passes", sum((not b) and a for b, a in res))
ok = (len(changed) == 1 and "STALL" in changed[0][3] and before.score_o2(b20)["verdict"] == after.score_o2(b20)["verdict"] == "HOLDS"
      and all(a for _, a in res) and sum((not b) and a for b, a in res) == 3)
print("REPAIR HOLDS" if ok else "FALSIFIED"); assert ok
