#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED -- his message of 2026-12-23, quoted below.
"""What the tests on record as failing had found, and which repair covers each.

WHY. On 2026-12-23 he asked for the tests that keep failing to be repaired "in
such a way that they will remain valid/useful, but would be unlikely to happen
again". That needs their causes first, and a cause is read, not guessed: the data
file holds 2 separate readings of all 176.

WHAT THE FIGURES ARE. A full list and not a sample: every failing test that a saved
result or log names. The intervals say what the same shares would be worth as a
forecast for later failures, and no more. Each comes from 2 routes that must agree.

WHAT IT DOES NOT SAY. That a failure not in a saved log never happened; nor that a
repaired class cannot fail again for a reason nobody has met yet.

    python3 scripts/why_the_tests_keep_failing_2026-12-23.py

Data: experimental_notes/data/why_the_tests_failed_2026-12-23.json
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import pathlib

DATA = (pathlib.Path(__file__).resolve().parent.parent
        / "experimental_notes/data/why_the_tests_failed_2026-12-23.json")
Z = 1.959963984540054


def intervals(k: int, n: int) -> tuple[tuple, tuple]:
    """(Wilson, Clopper-Pearson), from statsmodels, held against a 2nd route:
    Wilson's own formula, and the exact binomial tails, which are each 0.025."""
    from scipy.stats import binom
    from statsmodels.stats.proportion import proportion_confint
    w = proportion_confint(k, n, method="wilson")
    c = proportion_confint(k, n, method="beta")
    p, z2 = k / n, Z * Z
    mid, half = p + z2 / (2 * n), Z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n))
    for got, want in zip(w, ((mid - half) / (1 + z2 / n), (mid + half) / (1 + z2 / n))):
        assert abs(got - want) < 1e-9, (k, n, got, want)
    assert k == 0 or abs(binom.sf(k - 1, n, c[0]) - 0.025) < 1e-9
    assert k == n or abs(binom.cdf(k, n, c[1]) - 0.025) < 1e-9
    return w, c


def kappa(rows: list[dict]) -> float:
    """Agreement of the 2 readers beyond chance, by hand and by scikit-learn."""
    from sklearn.metrics import cohen_kappa_score
    a, b = [r["reader_a"] for r in rows], [r["reader_b"] for r in rows]
    n, ca, cb = len(rows), collections.Counter(a), collections.Counter(b)
    seen = sum(x == y for x, y in zip(a, b)) / n
    chance = sum(ca[x] * cb[x] for x in ca) / n ** 2
    k = (seen - chance) / (1 - chance)
    assert abs(k - cohen_kappa_score(a, b)) < 1e-12
    return k


def main() -> int:
    argparse.ArgumentParser(description=__doc__.splitlines()[0]).parse_args()
    d = json.loads(DATA.read_text(encoding="utf-8"))
    rows, n = d["rows"], len(d["rows"])
    same = sum(r["reader_a"] == r["reader_b"] for r in rows)
    print(f"{n} tests on record as failing; the 2 readers name the same cause for "
          f"{same}, kappa {kappa(rows):.6f}\n")
    print("THE CAUSE, where both readers agree")
    for cause, k in collections.Counter(
            r["reader_a"] for r in rows if r["reader_a"] == r["reader_b"]).most_common():
        print(f"  {k:4d}  {d['causes'][cause]}")
    print(f"  {n - same:4d}  they differ\n\nTHE REPAIR THAT COVERS IT")
    for cure, k in collections.Counter(r["cure"] for r in rows).most_common():
        w, c = intervals(k, n)
        print(f"  {k:4d}  {k / n:.6f}  Wilson [{w[0]:.6f}, {w[1]:.6f}]  Clopper-Pearson "
              f"[{c[0]:.6f}, {c[1]:.6f}]  {cure}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
