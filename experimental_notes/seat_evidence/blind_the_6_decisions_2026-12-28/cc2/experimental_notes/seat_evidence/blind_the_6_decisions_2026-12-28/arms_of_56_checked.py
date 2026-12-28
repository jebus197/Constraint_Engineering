# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 251735dbee95abe9dbed1022e43d8af71f9f1dac577653f81626d617fdb8e024
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat cc2: an independent check of arms_of_56.txt (own code, own seed). Exact subset chances by
algebra; power by Monte Carlo of a 2-sided exchange test on the difference of the arm means."""
import itertools, numpy as np
from statsmodels.stats.proportion import proportion_confint
for n, p in ((8, .5), (8, .8), (4, .5)):
    for q, name in ((p, "nothing gained"), (1 - (1 - p) ** 5, "each looks")):
        print(f"subset n={n} p={p} {name}: {(1 - q * (1 - p)) ** n:.4f}")
rng = np.random.default_rng(2812)
r, n, K = 4, 8, 40000
splits = np.array([[1 if i in c else 0 for i in range(2 * r)] for c in itertools.combinations(range(2 * r), r)])
for q, name in ((1 - .5 ** 5, "each looks"), (1 - .5 ** 2, "as 1 more"), (.5, "nothing")):
    a, d = rng.binomial(n, .5, (K, r)), rng.binomial(n, q, (K, r))
    both = np.concatenate([a, d], 1)
    stat = lambda s: np.abs(both @ s.T - both @ (1 - s).T)          # |sum in split - sum out|
    seen = np.abs(d.sum(1) - a.sum(1))[:, None]
    pval = (stat(splits) >= seen).mean(1)
    hits = int((pval <= .05).sum()); lo, hi = proportion_confint(hits, K, method="wilson")
    print(f"power 4 v 4, {name}: {hits / K:.3f} Wilson 95% [{lo:.3f}, {hi:.3f}]")
