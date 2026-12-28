"""What the main comparison of experiment 52 can show: 2 cells with a directive against 2 without it.

The test is the 2-sided exact sign test at 5 per cent. Each planted fault, in each of the 2 settings of
the other directive, is 1 pair of cells; a pair counts where 1 cell found the fault and the other did not.
Every figure comes from 2 routes: an exact sum in whole numbers and a drawing of lots (seed 52) with
SciPy's own test. Run: python3 -B experimental_notes/evidence/the_6_decisions_2026-12-28/the_test_of_52.py
"""
from fractions import Fraction
from math import comb

import numpy as np
from scipy.stats import binomtest

rng = np.random.default_rng(52)
DRAWS = 60_000
_seen: dict = {}


def p_value(up, down):
    m = up + down
    return min(Fraction(1), Fraction(2 * sum(comb(m, i) for i in range(min(up, down) + 1)), 2 ** m))


def shown(up, down):
    """Of all draws, the part in which SciPy's test reaches 5 per cent."""
    hits = 0
    for pair in zip(up.tolist(), down.tolist()):
        if pair not in _seen:
            _seen[pair] = bool(sum(pair)) and binomtest(pair[0], sum(pair)).pvalue <= 0.05
        hits += _seen[pair]
    return hits / DRAWS


def power(faults, low, high):
    n, a, b = 2 * faults, Fraction(low), Fraction(high)
    up, down = b * (1 - a), a * (1 - b)
    exact = float(sum(comb(n, m) * comb(m, k) * up ** k * down ** (m - k) * (1 - up - down) ** (n - m)
                      for m in range(n + 1) for k in range(m + 1) if p_value(k, m - k) <= Fraction(1, 20)))
    x, y = rng.random((DRAWS, n)) < float(a), rng.random((DRAWS, n)) < float(b)
    drawn = shown((y & ~x).sum(1), (x & ~y).sum(1))
    assert abs(exact - drawn) < 0.008, (exact, drawn)
    return exact


for faults, said in ((4, "the 4 at Tier 3"), (9, "the 9 at Tiers 2 and 3"), (12, "all 12")):
    print(f"{said:24s} {2 * faults:2d} pairs | the rate rises from 0.25 to 0.75: shown in "
          f"{power(faults, '1/4', '3/4'):.3f} | from 0.25 to 0.50: {power(faults, '1/4', '1/2'):.3f}")

# No directive has any effect, but each cell is 1 run, and a run's own luck sets its rate to 0.3 or 0.7.
rate = rng.choice([0.3, 0.7], size=(DRAWS, 4))
with_it = [rng.random((DRAWS, 12)) < rate[:, [i]] for i in (0, 1)]
without = [rng.random((DRAWS, 12)) < rate[:, [i]] for i in (2, 3)]
false_alarm = shown(sum((w & ~o).sum(1) for w, o in zip(with_it, without)),
                    sum((o & ~w).sum(1) for w, o in zip(with_it, without)))
# The same in whole numbers: the 16 settings of the 4 rates, each pair of cells with its own chances.
exact = Fraction(0)
for bits in range(16):
    r = [Fraction(3, 10) if bits >> i & 1 else Fraction(7, 10) for i in range(4)]
    dist = {(0, 0): Fraction(1)}
    for w, o in ((r[0], r[2]), (r[1], r[3])):
        up, down = w * (1 - o), o * (1 - w)
        one = {(u, d): comb(12, u) * comb(12 - u, d) * up ** u * down ** d * (1 - up - down) ** (12 - u - d)
               for u in range(13) for d in range(13 - u)}
        dist2: dict = {}
        for (u, d), p in dist.items():
            for (v, e), q in one.items():
                dist2[u + v, d + e] = dist2.get((u + v, d + e), 0) + p * q
        dist = dist2
    exact += sum(p for (u, d), p in dist.items() if p_value(u, d) <= Fraction(1, 20)) / 16
assert abs(float(exact) - false_alarm) < 0.008, (float(exact), false_alarm)
print(f"no directive has an effect, but the luck of a run sets its rate to 0.3 or 0.7: a difference is "
      f"shown in {float(exact):.3f} of all cases (all 12, 24 pairs)")
