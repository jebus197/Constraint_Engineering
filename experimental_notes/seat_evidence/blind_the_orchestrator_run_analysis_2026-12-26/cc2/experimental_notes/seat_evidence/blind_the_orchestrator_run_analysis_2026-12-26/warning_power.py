# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6281271936796ab17dced2318f6abd47e7b18a89206c8b6462740d0159670295
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Q1, 'There is no sign of it'. Uses the REAL functions of did_the_warning_stop_them.py (its definitions, not its loop).
A. Power: which rounds-3-to-5 outcomes would its likelihood-ratio test have called an extra drop (P < 0.05)?
B. Counterfactual: under the decay fitted on rounds 0 to 2 alone (no warning effect), how likely was the stop rule
   (at most 2 new faults in each of rounds 3, 4, 5) to be met anyway? SciPy and mpmath must agree.
C. With the fault CC2-SIM withheld in round 3 put back: how many came against the 3.2 predicted?"""
import itertools, numpy as np, mpmath as mp
from scipy import stats
P = "experimental_notes/evidence/the_orchestrator_run_2026-12-26/did_the_warning_stop_them.py"
src = open(P).read(); ns = {}; exec(compile(src[:src.index("rng = np.random")], P, "exec"), ns)
fit3, without, grid_ll = ns["fit3"], ns["without"], ns["grid_ll"]
rng = np.random.default_rng(20261226)
def p_extra(x, sims=2000):
    r = without(x); ll0 = -r.fun; lr = 2 * (grid_ll(x, True) - ll0)
    mean = np.exp(r.x[0] + r.x[1] * np.arange(6)); S = rng.poisson(mean, (sims, 6))
    return lr, sum(2 * (grid_ll(s, True) - grid_ll(s, False)) >= lr - 1e-9 for s in S if s.sum()) / sims
early = [9, 5, 3]
print("A. rounds 3-5 outcome -> LR, P by simulation (2000)")
for late in [(1, 0, 1), (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0), (2, 0, 1)]:
    lr, p = p_extra(early + list(late)); print("  ", late, f"LR {lr:.2f}  P {p:.3f}")
a, q = fit3(early + [1, 0, 1]); a, q = float(a), float(q); mu = [a * q**k for k in (3, 4, 5)]
met_sp = np.prod([stats.poisson.cdf(2, m) for m in mu])
met_mp = mp.fprod([mp.exp(-m) * (1 + m + m**2 / 2) for m in mu])
assert abs(met_sp - float(met_mp)) < 1e-12
print(f"B. means for rounds 3,4,5 {[round(m, 3) for m in mu]} | P(stop rule met with no warning effect) = {met_sp:.4f} (SciPy) = {float(met_mp):.4f} (mpmath)")
print(f"   P(round 3 alone has 3 or more) = {1 - stats.poisson.cdf(2, mu[0]):.4f}")
want = sum(mu); print(f"C. predicted {want:.2f}; came 2, or 3 with the withheld fault; P(at most 3) = {stats.poisson.cdf(3, want):.4f}")
