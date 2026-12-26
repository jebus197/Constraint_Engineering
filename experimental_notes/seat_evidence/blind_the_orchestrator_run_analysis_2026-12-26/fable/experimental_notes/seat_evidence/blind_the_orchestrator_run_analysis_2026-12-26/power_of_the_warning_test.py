# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5a73e8ef6cd563c0deb8d36727ec647c9615d44f569910d272f3389031e03341
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Could did_the_warning_stop_them.py have shown a sign at all? Its power, with its own functions (imported, not retyped).

Null: new faults per round ~ Poisson, mean falling by 1 factor (its own fit on all 6 rounds). Alternative: the same, with rounds
3 to 5 multiplied by d. d = 10/22 is the drop that the entries series did show; d = 0.25 and d = 0 are stronger still.
Critical value: the 95th percentile of its likelihood ratio under the null (4000 draws, its own seed style). Power = share of
draws under the alternative whose ratio reaches it. FALSIFIED is printed when the power at d = 10/22 is below 0.5: then
'no sign' is what the test returns whether or not the warning halved the new faults."""
import contextlib, importlib.util, io, pathlib, sys
import numpy as np
from scipy import stats
REPO = pathlib.Path(__file__).resolve().parents[3]
src = REPO / "experimental_notes/evidence/the_orchestrator_run_2026-12-26/did_the_warning_stop_them.py"
spec = importlib.util.spec_from_file_location("w", src); w = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(w)
x = [9, 5, 3, 1, 0, 1]; r = w.without(x); mean = np.exp(r.x[0] + r.x[1] * w.R)
rng = np.random.default_rng(20261226); lr = lambda s: 2 * (w.grid_ll(s, True) - w.grid_ll(s, False))
null = np.array([lr(s) for s in rng.poisson(mean, (4000, 6)) if s.sum()]); crit = float(np.quantile(null, 0.95))
print(f"null fit on all 6 rounds: means {np.round(mean, 2)}; expected new faults in rounds 3 to 5: {mean[3:].sum():.2f}; critical ratio {crit:.2f}")
low = None
for d in (10 / 22, 0.25, 0.0):
    m = mean.copy(); m[3:] *= d; sims = rng.poisson(m, (2000, 6)); hit = sum(lr(s) >= crit for s in sims if s[:3].sum())
    ci = stats.binomtest(int(hit), 2000).proportion_ci(0.95, "wilson")
    print(f"  warning cuts new faults of rounds 3 to 5 to {d:.3f} of the trend: the test shows it in {hit} of 2000 = {hit / 2000:.3f} [{ci.low:.3f}, {ci.high:.3f}]")
    low = hit / 2000 if low is None else low
a, q = w.fit3(x); want = float(a * q**3 * (1 + q + q**2))
print(f"  its other check (rounds 0 to 2 predict {want:.2f}): P(0 new faults) = {stats.poisson.pmf(0, want):.4f}, P(at most 1) = {stats.poisson.cdf(1, want):.4f} -> only 0 of 3 rounds could have reached 0.05")
if low < 0.5: print("FALSIFIED: a test with this power returns 'no sign' in most runs in which the warning more than halves the new faults")
