# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 11c43837f24f40cbd03a89ad0b1962f47ae9ddd154130bfe1c471c0967681e97
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Q1: the analysis says 'only 3 rounds without any new fault would have shown an effect'. Its own likelihood-ratio test,
4000 simulations as in did_the_warning_stop_them.py, on 9, 5, 3, 0, 0, 0; Wilson interval by statsmodels and by a closed form."""
import numpy as np, math
from statsmodels.stats.proportion import proportion_confint
P = "experimental_notes/evidence/the_orchestrator_run_2026-12-26/did_the_warning_stop_them.py"
src = open(P).read(); ns = {}; exec(compile(src[:src.index("rng = np.random")], P, "exec"), ns)
x = [9, 5, 3, 0, 0, 0]; r = ns["without"](x); lr = 2 * (ns["grid_ll"](x, True) - (-r.fun))
mean = np.exp(r.x[0] + r.x[1] * np.arange(6)); sims = np.random.default_rng(20261226).poisson(mean, (4000, 6))
k = sum(2 * (ns["grid_ll"](s, True) - ns["grid_ll"](s, False)) >= lr - 1e-9 for s in sims if s.sum()); n = 4000
lo, hi = proportion_confint(k, n, method="wilson"); z = 1.959963984540054; p = k / n
c = (p + z*z/(2*n)) / (1 + z*z/n); h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
assert abs(lo - (c - h)) < 1e-12 and abs(hi - (c + h)) < 1e-12
print(f"9,5,3,0,0,0: LR {lr:.3f}, P = {k}/{n} = {p:.4f}, Wilson [{lo:.4f}, {hi:.4f}] | below 0.05: {hi < 0.05}")
