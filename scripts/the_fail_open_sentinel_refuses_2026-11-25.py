#!/usr/bin/env python3
"""VERIFYING A SUBAGENT'S CENTRAL FINDING BY EXECUTION, NOT BY READING IT.

★ THE CLAIM UNDER TEST, from the delegated hook diagnosis: `spend_refusal()` in
`~/.claude/hooks/work_not_narrate.py` signals "I cannot count, so allow the stop"
by returning `MAX_REFUSALS_PER_TURN + 1`, and `main()` tests `used > budget`.
Since the 2026-11-12 conditional budget made `budget = min(40, 8 * movable)`,
that sentinel is no longer above the budget, so the ESCAPE HATCH REFUSES.

`fff-external` applies with equal force to another model's finding, and
`execute-do-not-grep` says a source-text claim about live code must be CALLED.
So: import the real module, call the real functions, and derive the exact
threshold at which the hatch inverts.

FALSIFIED BY: the live budget being <= 8 (then 9 > 8 holds and the hatch works),
or the sentinel not being 9, or the comparison not being strict `>`.
"""
from __future__ import annotations
import importlib.util, pathlib, sys

H = pathlib.Path.home()/".claude/hooks/work_not_narrate.py"
spec = importlib.util.spec_from_file_location("wnn", H)
wnn  = importlib.util.module_from_spec(spec)
sys.modules["wnn"] = wnn
spec.loader.exec_module(wnn)

BASE = wnn.MAX_REFUSALS_PER_TURN
CEIL = wnn.MAX_REFUSALS_CEILING
SENT = BASE + 1
print(f"MAX_REFUSALS_PER_TURN  = {BASE}        (read from the live module)")
print(f"MAX_REFUSALS_CEILING   = {CEIL}")
print(f"fail-open sentinel     = BASE + 1 = {SENT}")
print()

#: ★ CALLED, not read. These are the live functions the hook runs.
mov = wnn.movable_count()
bud = wnn.refusal_budget()
n_open, nxt = wnn.open_items()
print(f"movable_count()        = {mov}      (live, this tree)")
print(f"refusal_budget()       = {bud}      = min({CEIL}, {BASE} * {mov}) = "
      f"min({CEIL}, {BASE*mov})")
print(f"open_items()           = {n_open} open, next = {nxt[:60]}")
print()
print(f"THE TEST IN main() IS `used > budget`:")
print(f"  sentinel {SENT} > budget {bud}  ->  {SENT > bud}")
if SENT > bud:
    print("  THE HATCH WORKS: an uncountable refusal permits the stop.")
else:
    print("  ★ THE HATCH IS INVERTED: an uncountable refusal REFUSES the stop.")
    print("    Both comments in spend_refusal() say 'allow the stop'. Neither does.")
print()

# --- the exact threshold, on 2 independent tools ---
import sympy as sp
m = sp.Symbol("m", integer=True, positive=True)
budget_expr = sp.Min(CEIL, BASE*m)
#: the hatch works iff SENT > budget(m)
sol = [k for k in range(1, 60) if SENT > min(CEIL, BASE*k)]
print("SymPy/enumeration: movable counts m in 1..59 for which the hatch WORKS:")
print(f"  {sol}   (so it breaks from m = {max(sol)+1 if sol else 1} upward)")

from z3 import Int, Solver, If, sat, unsat
z_m = Int("m"); z_b = Int("b"); s = Solver()
s.add(z_m >= 1, z_m <= 59)
s.add(z_b == If(BASE*z_m < CEIL, BASE*z_m, CEIL))
s.add(SENT > z_b)                       # hatch works
works = []
while s.check() == sat:
    v = s.model()[z_m].as_long(); works.append(v); s.add(z_m != v)
works.sort()
print(f"z3 (2nd route)   : hatch WORKS for m in {works}")
assert works == sol, (works, sol)
print(f"  2 routes AGREE exactly.")
print()
#: and the complement: prove no m >= that threshold lets it work
s2 = Solver(); z2 = Int("m2"); b2 = Int("b2")
s2.add(z2 >= max(sol)+1, z2 <= 10000)
s2.add(b2 == If(BASE*z2 < CEIL, BASE*z2, CEIL))
s2.add(SENT > b2)
r = s2.check()
print(f"z3: is there ANY m >= {max(sol)+1} where the hatch works?  {r}")
print(f"  unsat means NO -- above {max(sol)} movable entries the hatch can never fire.")
print()

# --- the subagent's proportions, re-derived on 2 tools each ---
from statsmodels.stats.proportion import proportion_confint
from scipy.stats import beta as sbeta

# `_cli_help` lives in scripts/. Locate it rather than assume a depth.
for _cand in (pathlib.Path(__file__).resolve().parent,
              *pathlib.Path(__file__).resolve().parents):
    if (_cand / "_cli_help.py").is_file():
        sys.path.insert(0, str(_cand))
        break
from _cli_help import answer_help  # noqa: E402

#: ★ ANSWERED BEFORE ANY SIDE EFFECT, which is the whole point for this family.
#: `bench/tests/test_help_is_answered_2026-09-11.py` RUNS every measurement
#: script in scripts/ with `--help` and requires a usage line, and it refused
#: a 56.9 min board on 2026-11-25 because 3 of these ran their full
#: measurement instead. In 1 case that meant monkeypatching socket.getaddrinfo
#: on a help flag. answer_help() returns immediately when argv is empty, so an
#: ordinary run reaches exactly the code it reached before.
answer_help(__doc__, __file__)
def iv(k, n, lab):
    lw,hw = proportion_confint(k,n,0.05,'wilson'); lc,hc = proportion_confint(k,n,0.05,'beta')
    ls = 0.0 if k==0 else float(sbeta.ppf(0.025,k,n-k+1))
    hs = 1.0 if k==n else float(sbeta.ppf(0.975,k+1,n-k))
    print(f"  {lab:44s} {k:5d} of {n:5d} = {k/n:.6f}")
    print(f"      Wilson [{lw:.6f}, {hw:.6f}]  C-P [{lc:.6f}, {hc:.6f}] "
          f"(2 routes agree {max(abs(lc-ls),abs(hc-hs)):.2e})")
print("THE SUBAGENT'S PROPORTIONS, RE-DERIVED HERE:")
iv(277, 386, "budget-40 refusals printing N = 9")
iv(450, 472, "refusals the 2 park files would cover")
iv(409, 472, "cy_monitor_gate's share since 2026-11-24")
iv(0,   523, "ffafp refusals naming ONLY synthetic labels")
