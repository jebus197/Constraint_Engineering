# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0dae4691acdb155defb392475e50016889b9c60bb518d61c7cdc5ecdf9b3abe8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D(c). 2 things the tree does not hold, both worked out here exactly (nothing drawn).

1. `contrast`: the test whose power the amendment of 2026-12-28 quotes, applied to 4 scored cells: the
   2-sided exact sign test over the 24 pairs (12 planted faults x 2 pairs of cells), as `power()` of
   experimental_notes/evidence/the_lessons_2026-12-27/counts.py defines it. No program in bench/ or
   scripts/ works it out from results.
2. `level_with_run_noise`: how often that test says 'shown' when the directives do NOTHING, but each
   cell is 1 run with a detection rate of its own. The power figures assume 24 independent pairs.
"""
from fractions import Fraction as F
from itertools import product
from math import comb

import numpy as np
from scipy.signal import convolve2d
from scipy.stats import binomtest, multinomial

PAIRS = {"feedback": (("A", "B"), ("C", "D")), "divergence": (("A", "C"), ("B", "D"))}


def p2(k, n):                                             # the route of counts.py, in fractions
    return min(F(1), 2 * sum(F(comb(n, i), 2 ** n) for i in range(min(k, n - k) + 1))) if n else F(1)


def contrast(found: dict, planted: set) -> dict:
    """found = {"A": {claims found in cell A}, ...}. Per factor: pairs up, pairs down, 2-sided p."""
    out = {}
    for factor, pairs in PAIRS.items():
        up = sum(c in found[on] and c not in found[off] for off, on in pairs for c in planted)
        down = sum(c in found[off] and c not in found[on] for off, on in pairs for c in planted)
        p = binomtest(up, up + down).pvalue if up + down else 1.0
        assert abs(p - float(p2(up, up + down))) < 1e-12, "the 2 routes disagree"
        out[factor] = {"pairs": len(pairs) * len(planted), "up": up, "down": down,
                       "p_2_sided": round(p, 6), "shown_at_5_per_cent": p <= 0.05}
    return out


def level_with_run_noise(rates, faults=12, alpha=0.05):
    """P('shown') with NO effect of the directive: each of the 4 cells draws its rate from `rates`."""
    reject = np.array([[bool(u + d) and binomtest(u, u + d).pvalue <= alpha for d in range(2 * faults + 1)]
                       for u in range(2 * faults + 1)])

    def joint(off, on):
        up, down = (1 - off) * on, off * (1 - on)
        return np.array([[multinomial.pmf([u, d, faults - u - d], faults, [up, down, 1 - up - down])
                          if u + d <= faults else 0.0 for d in range(faults + 1)] for u in range(faults + 1)])

    total = 0.0
    for a, b, c, d in product(rates, repeat=4):
        total += (convolve2d(joint(a, b), joint(c, d)) * reject).sum() / len(rates) ** 4
    return total


if __name__ == "__main__":
    planted = {f"FX-{i:02d}" for i in range(1, 13)}       # stand-in names, not the key
    some = sorted(planted)
    made_up = {"A": set(some[:3]), "B": set(some[:9]), "C": set(some[:4]), "D": set(some[:10])}
    print("made-up cells 3, 9, 4, 10 of 12 found:", contrast(made_up, planted))
    print("level, every cell at 0.5 (the assumption of the power figures):", round(level_with_run_noise([0.5]), 4))
    for spread in ([0.4, 0.6], [0.3, 0.7], [0.25, 0.75]):
        print(f"level, no effect, each cell's own rate drawn from {spread}:", round(level_with_run_noise(spread), 4))
