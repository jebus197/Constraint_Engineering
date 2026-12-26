"""Did the wrong HIGH REDUNDANCY warning (told to all reviewers in rounds 3, 4 and 5) end the run, or was the fall under way before?

Model: the findings of a round follow a Poisson law whose mean falls by the same factor q from round to round. The question is whether rounds
3 to 5 need an extra factor d on top. 1. fit on rounds 0 to 2 alone, predict rounds 3 to 5; 2. likelihood ratio with and without d, its
P value by simulation under the fitted model without d (small numbers, so no chi square table). SciPy and mpmath must agree on the first,
the second is done with 2 separate fits (SciPy minimiser, and a closed form profile on a grid with NumPy)."""
import mpmath as mp, numpy as np
from scipy import optimize, stats
SERIES = {"filed by the reviewers": [18, 12, 12, 2, 3, 5], "separate new faults, by running the tests": [9, 5, 3, 1, 0, 1]}
R = np.arange(6)
def fit3(x):                                                       # rounds 0 to 2: closed form, (q + 2q^2) / (1 + q + q^2) = (x1 + 2 x2) / (x0 + x1 + x2)
    n, m = sum(x[:3]), x[1] + 2 * x[2]; q = mp.findroot(lambda q: (q + 2 * q**2) * n - m * (1 + q + q**2), 0.6); a = n / (1 + q + q**2); return a, q
def loglik(mean, x): return float(np.sum(stats.poisson.logpmf(x, np.maximum(mean, 1e-12))))
def without(x):
    f = lambda p: -loglik(np.exp(p[0] + p[1] * R), x); return min((optimize.minimize(f, s, method="Nelder-Mead", options={"xatol": 1e-9, "fatol": 1e-11, "maxiter": 9000}) for s in ([2, -0.4], [1, -1.0])), key=lambda r: r.fun)
GRID = np.linspace(-4, 1.0, 5001)                                   # log q; the level a (and the extra factor) has a closed form for every q
def grid_ll(x, extra):
    x = np.asarray(x); w = np.exp(np.outer(GRID, R)); early, late = w[:, :3].sum(1), w[:, 3:].sum(1); s = (x * R).sum()
    lg = -float(np.sum([mp.loggamma(int(v) + 1) for v in x]))
    if not extra: a = x.sum() / (early + late); return float(np.max(x.sum() * np.log(np.maximum(a, 1e-300)) + GRID * s - x.sum())) + lg
    ne, nl = x[:3].sum(), x[3:].sum(); part = lambda n, tot: n * np.log(n / tot) - n if n else 0 * tot
    return float(np.max(part(ne, early) + part(nl, late) + GRID * s)) + lg
rng = np.random.default_rng(20261226)
for name, x in SERIES.items():
    a, q = fit3(x); want = a * q**3 * (1 + q + q**2); got = sum(x[3:])
    p1 = float(stats.poisson.cdf(got, float(want))); p2 = mp.nsum(lambda k: mp.exp(-want) * want**k / mp.factorial(k), [0, got]); assert abs(p1 - float(p2)) < 1e-10
    r = without(x); ll0 = -r.fun; assert abs(ll0 - grid_ll(x, False)) < 1e-4, (ll0, grid_ll(x, False)); lr = 2 * (grid_ll(x, True) - ll0)
    mean = np.exp(r.x[0] + r.x[1] * R); sims = rng.poisson(mean, (4000, 6)); more = sum(2 * (grid_ll(s, True) - grid_ll(s, False)) >= lr - 1e-9 for s in sims if s.sum())
    lo, hi = stats.beta.ppf([0.025, 0.975], [max(more, 1), more + 1], [4000 - more + 1, 4000 - more])
    print(f"{name}: {x} | rounds 0 to 2 alone: start {float(a):.2f}, factor {float(q):.3f} a round; they predict {float(want):.1f} for rounds 3 to 5, found {got}, P(at most {got}) = {p1:.4f}")
    print(f"    extra drop from round 3 on: likelihood ratio {lr:.2f}, P by simulation {more / 4000:.4f} [{lo:.4f}, {hi:.4f}]")

print("COULD THIS TEST HAVE SHOWN AN EFFECT AT ALL? (asked by both reviewers of the free panel, 26 December)")
x = SERIES["separate new faults, by running the tests"]; r = without(x); mean = np.exp(r.x[0] + r.x[1] * R)
def ratio(s): return 2 * (grid_ll(s, True) - grid_ll(s, False))
def wilson(k, n):
    c = stats.binomtest(int(k), n).proportion_ci(0.95, "wilson"); z = float(mp.sqrt(2) * mp.erfinv(mp.mpf("0.95"))); f = k / n; mid = (f + z * z / (2 * n)) / (1 + z * z / n)
    half = z * (f * (1 - f) / n + z * z / (4 * n * n)) ** 0.5 / (1 + z * z / n); assert abs(c.low - (mid - half)) < 1e-9 and abs(c.high - (mid + half)) < 1e-9; return f"{k / n:.3f} [{c.low:.3f}, {c.high:.3f}]"
null = np.array([ratio(s) for s in rng.poisson(mean, (4000, 6)) if s.sum()]); limit = float(np.quantile(null, 0.95))
for words, cut in (("halves the new faults of rounds 3 to 5", 0.5), ("ends them altogether", 0.0)):
    m = mean.copy(); m[3:] *= cut; print(f"    a warning that {words} would be seen in", wilson(sum(ratio(s) >= limit for s in rng.poisson(m, (4000, 6)) if s[:3].sum()), 4000), "of such runs")
z = [9, 5, 3, 0, 0, 0]; r0 = without(z); m0 = np.exp(r0.x[0] + r0.x[1] * R); had = ratio(z); print("    even 3 rounds without any new fault would give P", wilson(sum(ratio(s) >= had - 1e-9 for s in rng.poisson(m0, (4000, 6)) if s.sum()), 4000))
a, q = fit3(x); hold = np.prod([stats.poisson.cdf(2, float(a * q**k)) for k in (3, 4, 5)]); exact = mp.mpf(1)
for k in (3, 4, 5): v = a * q**k; exact *= mp.exp(-v) * (1 + v + v**2 / 2)
assert abs(hold - float(exact)) < 1e-12; print(f"    by the fall of rounds 0 to 2 alone the limit of 2 new faults holds in all of rounds 3, 4 and 5 with probability {float(exact):.4f}")
