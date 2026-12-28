"""What the free arms A and D of experiment 56 can show with 1 run each, and with several.

A is 1 instance of a model, D is 5. The model of this sum: N serious faults, each found by 1 instance
in 1 run with the chance p, independently. D finds each with q. If the other instances add nothing,
q = p. If each of the 5 looks for itself, q = 1 - (1 - p)^5; if they add as much as 1 more, 1 - (1 - p)^2.

Every figure comes from 2 routes: an exact sum and a drawing of lots (seed 56).
Run: python3 -B experimental_notes/evidence/the_6_decisions_2026-12-28/arms_of_56.py
"""
from fractions import Fraction
from itertools import combinations
from math import comb, factorial

import numpy as np

rng = np.random.default_rng(56)
HALF, MOST = Fraction(1, 2), Fraction(4, 5)


def together(p, k):
    return 1 - (1 - p) ** k


def subset(n, p, q):
    """The chance that every fault D found is among A's: no fault may be D's alone."""
    exact = float((1 - q * (1 - p)) ** n)
    a, d = rng.random((400_000, n)) < float(p), rng.random((400_000, n)) < float(q)
    drawn = float((~(d & ~a).any(axis=1)).mean())
    assert abs(exact - drawn) < 0.004, (exact, drawn)
    return exact


print("1 RUN OF EACH ARM: the chance that D found nothing A had missed (the refutation written down)")
for n in (4, 8, 16):
    for p, said in ((HALF, "a run finds each fault with chance 0.5"), (MOST, "with chance 0.8")):
        none, all5 = subset(n, p, p), subset(n, p, together(p, 5))
        print(f"  {n:2d} faults, {said}: nothing is gained {none:.3f} | each of the 5 looks for itself {all5:.3f}"
              f" | ratio {none / all5:.1f}")

print("\nSEVERAL RUNS OF EACH ARM: the exchange test on the number of faults found, 2-sided")
for r in (2, 3, 4, 5):
    print(f"  {r} against {r}: smallest possible p = 2/{comb(2 * r, r)} = {2 / comb(2 * r, r):.4f}")


def power(n, r, p, q):
    """How often the exchange test reaches 5 per cent, over every possible outcome of r runs an arm."""
    chance = lambda x, z: comb(n, x) * float(z) ** x * (1 - float(z)) ** (n - x)      # noqa: E731
    runs, weight = [], {"a": [], "d": []}

    def grow(have, low):
        if len(have) == r:
            ways = factorial(r)
            for x in set(have):
                ways //= factorial(have.count(x))
            runs.append(have)
            for key, z in (("a", p), ("d", q)):
                w = float(ways)
                for x in have:
                    w *= chance(x, z)
                weight[key].append(w)
            return
        for x in range(low, n + 1):
            grow(have + [x], x)
    grow([], 0)
    runs = np.array(runs)
    wa, wd = np.array(weight["a"]), np.array(weight["d"])
    assert abs(wa.sum() - 1) < 1e-9 and abs(wd.sum() - 1) < 1e-9
    splits = [list(c) for c in combinations(range(2 * r), r)]

    def significant(a, d):
        both = np.concatenate([a, d], axis=1)
        total = both.sum(axis=1)
        seen = np.abs(2 * d.sum(axis=1) - total)
        at_least = sum((np.abs(2 * both[:, s].sum(axis=1) - total) >= seen).astype(int) for s in splits)
        return at_least / len(splits) <= 0.05
    exact = 0.0
    for i, a in enumerate(runs):
        exact += wa[i] * (wd * significant(np.repeat(a[None], len(runs), 0), runs)).sum()
    a, d = rng.binomial(n, float(p), (60_000, r)), rng.binomial(n, float(q), (60_000, r))
    drawn = significant(a, d).mean()
    assert abs(exact - drawn) < 0.01, (exact, drawn)
    return exact


for p, said in ((HALF, "0.5"), (MOST, "0.8")):
    print(f"\n  how often a real gain shows, 8 faults, a run of 1 instance finds each with chance {said}")
    for r in (3, 4, 5):
        print(f"  {r} against {r}: each of the 5 looks for itself {power(8, r, p, together(p, 5)):.3f}"
              f" | they add as much as 1 more would {power(8, r, p, together(p, 2)):.3f}"
              f" | nothing is gained {power(8, r, p, p):.3f}")
