# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 77cb40715f70f4209c3a3b9bc3b3a55c23767c725cb244aec8bfabf4da605048
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, question E(b) and E(d). (1) The power of 4 against 4 by a route `arms_of_56.py` does not
use: with 70 splits the exchange test reaches 5 per cent only when every run of 1 arm beats every run of
the other (count 2 of 70), so power = P(min D > max A) + P(max D < min A), from order statistics, exactly.
(2) Every per-model table of `bench/runner_core.py` read for CC2 and for its 4 copies.
Run: python3 -B experimental_notes/seat_evidence/blind_the_6_decisions_2026-12-28/E_power_and_tables.py
"""
import os, sys
from fractions import Fraction as F
from math import comb
from pathlib import Path
from types import SimpleNamespace
REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_seat_shadow")

def pmf(n, z): return [comb(n, x) * z**x * (1 - z)**(n - x) for x in range(n + 1)]
def power(n, r, p, q):
    a, d = pmf(n, p), pmf(n, q)
    cdf = lambda w, x: sum(w[: x + 1]) if x >= 0 else F(0)
    sf = lambda w, x: 1 - cdf(w, x)                      # P(X > x)
    total = F(0)
    for m in range(n + 1):                               # m = max of A's r runs
        p_max = cdf(a, m)**r - cdf(a, m - 1)**r
        total += p_max * sf(d, m)**r                     # every D run above it
    for m in range(n + 1):                               # m = max of D's r runs
        p_max = cdf(d, m)**r - cdf(d, m - 1)**r
        total += p_max * sf(a, m)**r
    return float(total)
half = F(1, 2)
for name, q in (("each of the 5 looks for itself", 1 - half**5), ("as much as 1 more", 1 - half**2), ("nothing", half)):
    print(f"4 against 4, 8 faults, {name}: {power(8, 4, half, q):.3f}")
print("committed figures: 0.876 | 0.191 | 0.011")

import runner_core as rc
import experiment_11_orchestrator as seats
from bench import paid_start
exp = seats.load_default_config()
paid_start.declared_reviewers(exp, SimpleNamespace(models=["CC2", *rc.CC2_COPIES]))
specs = rc.build_model_specs(exp)
rows = {}
for mc, s in zip(exp.models, specs):
    d = dict(vars(s)) if hasattr(s, "__dict__") else {f: getattr(s, f) for f in s.__dataclass_fields__}
    for k in [k for k, v in d.items() if v == mc.label]:
        d.pop(k)
    d.pop("label", None); d.pop("name", None)
    rows[mc.label] = (repr(sorted(d.items(), key=str)), rc.get_effective_context_budget(mc.label, {}), rc._spec_key(mc.label))
base = rows["CC2"]
for label, row in rows.items():
    print(f"{label}: table key {row[2]}, context budget {row[1]}, spec equal to CC2's: {row == base or row[:2] == base[:2]}")
stranger = [l for l, r in rows.items() if r[:2] != base[:2]]
assert not stranger, f"FALSIFIED: a copy is a stranger in a table of runner_core: {stranger}"
print("no copy is a stranger in MODEL_SPECS, INITIAL_FINGERPRINTS or CONTEXT_CHAR_BUDGET_CEILING")
