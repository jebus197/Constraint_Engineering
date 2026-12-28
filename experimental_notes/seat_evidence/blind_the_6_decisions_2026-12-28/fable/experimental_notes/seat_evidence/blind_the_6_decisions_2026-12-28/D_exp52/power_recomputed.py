# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 66a7e8601b1fa63981b1f81eabf9ab6dc3bd135856b86809fab33397d1c18b61
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D(c): the 4 figures of the amendment of 2026-12-28, recomputed by a 2nd route.

Route of counts.py: exact rational sums over a trinomial, own 2-sided sign test.
Route here: scipy.stats.binomtest for the p-value, scipy.stats.multinomial for the weights.
Exact enumeration, nothing drawn.
"""
from scipy.stats import binomtest, multinomial


def shown(pairs, a, b, alpha=0.05):
    up, down = (1 - a) * b, a * (1 - b)
    total = 0.0
    for u in range(pairs + 1):
        for d in range(pairs + 1 - u):
            if u + d and binomtest(u, u + d, 0.5, alternative="two-sided").pvalue <= alpha:
                total += multinomial.pmf([u, d, pairs - u - d], pairs, [up, down, 1 - up - down])
    return total


def smallest_p(pairs):
    return binomtest(0, pairs, 0.5, alternative="two-sided").pvalue


print("smallest 2-sided p, 4 pairs (4 faults, 1 cell against 1):", smallest_p(4))
print("smallest 2-sided p, 8 pairs (4 faults, 2 cells against 2):", smallest_p(8))
quoted = {(24, 0.75): 0.905, (24, 0.5): 0.307, (18, 0.75): 0.771, (18, 0.5): 0.209}
for (pairs, b), q in quoted.items():
    got = shown(pairs, 0.25, b)
    print(f"{pairs} pairs, 0.25 -> {b}: {got:.6f}; the amendment says {q}; agrees to 3 places: {round(got, 3) == q}")
    assert round(got, 3) == q
for b in (0.75, 0.5):
    print(f"8 pairs (the 4 of Tier 3, 2 cells against 2), 0.25 -> {b}: {shown(8, 0.25, b):.6f}")
if smallest_p(8) <= 0.05:
    print("FALSIFIED: on the footing the amendment uses for the 12 (2 cells against 2) the Tier-3 "
          "sub-score has 8 pairs and CAN reach 5 per cent; 'with 4 pairs no difference can reach "
          "5 per cent' holds only for 1 cell against 1")
