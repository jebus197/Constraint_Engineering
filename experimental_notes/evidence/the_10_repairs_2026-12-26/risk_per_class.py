"""The remaining risk that the orchestrator run of 25 December 2026 reported for each class of fault, against the repaired rules.

In the run a repair was judged before anybody had tried it, a proven finding that a challenge kept open was judged again in every round, and a finding
that closed in the round of its trial was not judged at all. Now a repair is judged 1 time, once its trial has answered, also when its finding is closed.
The run's own register is given to the run program's own step, with the answers its trials had at the end. 48 repairs had a test, and 10 trials a round
reach all of them within the 6 rounds. The formula is checked beside it with SymPy, in whole fractions. Run from the project folder; some seconds."""
import collections
import contextlib
import io
import json
import os
import pathlib
import re
import sys
import tempfile

import sympy

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
sys.dont_write_bytecode = True
os.environ["CDSFL_SHADOW_LOG_DIR"] = tempfile.gettempdir()
RUN = ROOT / "bench/logs/orchestrator_sim_20261225T234012Z"
FILE = "bench/dm/_memory.py"
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    from bench import reference_runner_v3 as R

    reg = R.FindingRegistry()
    reg.entries.update(json.loads((RUN / "b20_memory_report.json").read_text())["registry"]["entries"])
    source, now = (ROOT / FILE).read_text(), {}
    before = {c: e.pop("sk_result", None) for c, e in reg.entries.items()}
    stats = R._evaluate_sk_for_findings(reg, source, FILE, R._capture_baseline(source, source_path=FILE), 5, rk_carry=now)

judged = re.findall(r"S_k \[(C\d+)\]: (\w+)", (RUN / "console.log").read_text())
often = collections.Counter(c for c, _ in judged)
print(len(judged), "judgements of", len(often), "repairs in the run; more than 1 time:", {c: n for c, n in often.items() if n > 1})
reported, steps = {}, collections.Counter()
for cid, how in judged:                                  # in the order of the run
    if how == "ADMISSIBLE":
        k = reg.entries[cid]["flaw_class"]
        steps[k] += 1
        reported[k] = min(reported.get(k, 1.0), before[cid]["R_new"])
moved = collections.Counter(e["flaw_class"] for e in reg.entries.values() if (e.get("sk_result") or {}).get("passes_threshold"))


def after(n):
    """The risk of a class behind n repairs that cured, by the formula of the appendix (q = 1/2, nu_b = 1/20, nu_f = 1/5, S_k = 1)."""
    r, q, nu = sympy.Rational(1, 2), sympy.Rational(1, 2), sympy.Rational(1, 20)
    for _ in range(n):
        base = r * (1 - q) / (1 - q * r)
        r = base + (1 - base) * nu
    return r


for k in sorted(set(reported) | set(now)):
    of = [e for e in reg.entries.values() if e["flaw_class"] == k]
    assert abs(now.get(k, 0.5) - float(after(moved[k]))) < 1e-6, (k, now.get(k), float(after(moved[k])))
    print(f"class {k}: {len(of)} findings; reported {reported.get(k, 0.5):.3f} behind {steps[k]} steps; now {now.get(k, 0.5):.3f} behind {moved[k]}")
print("now:", {k: stats[k] for k in ("evaluated", "admissible", "rejected", "escalated", "no_score")})
