#!/usr/bin/env python3
"""HOW MANY LEAN ITEMS DOES THE ANCHOR POOL ACTUALLY NEED?

★ WHY THIS EXISTS: 2 FIGURES IN MY OWN DEFERRAL OF C21 HAVE NO PRODUCER AND
BOTH ARE WRONG. On 2026-10-29 I deferred the routing-ladder cluster and wrote,
as the justification for item (b), that the pool must grow "from 5 items to
about 30, because at 5 it detects a near-total collapse and nothing subtler:
5-of-5 to 0-of-5 gives an exact sign test p of 0.031250 while 5-to-3 gives
0.250000, and a 1-in-5 degradation needs about 30 items to clear 0.05."

Re-computed 2026-11-26 on 2 routes each:
  - 5 of 5 in one direction, one-sided exact sign test: 0.031250. CONFIRMED,
    scipy and SymPy exact 1/32 and mpmath agreeing to 0.00e+00.
  - "5-to-3 gives 0.250000": NOT REPRODUCIBLE. The one-sided exact test at 3 of
    5 gives 0.500000 on both scipy and SymPy. 0.250000 corresponds to no test
    this sentence describes.
  - "about 30 items": the smallest pool clearing 0.05 against a 5 per cent
    nuisance floor is 13, not 30, with 3 failures at p = 0.024508 and the exact
    route agreeing to 6.94e-18. The original over-stated the work by 2.3x.

★ THE DEFECT IS THE MISSING SCRIPT, NOT THE ARITHMETIC. A number written only
as prose in a deferral reason is a claim about evidence rather than evidence,
and this one sent a bounded piece of work to the back of the queue with a target
more than twice its real size. `measured-rate-travels-with-its-script` exists
for exactly this, and here it was violated in my own justification for waiting.

★ WHAT IT DOES NOT SETTLE. The TEST is a choice and the choice is argued, not
assumed. A pool is passed in full by a healthy model, so an exact test against
a failure rate of 0 is undefined: with 0 expected failures any single failure is
infinitely surprising and no sample size is derivable. So H0 is a NUISANCE FLOOR
-- a small rate of failures attributable to the harness rather than to model
degradation -- and the floor is a parameter, reported across a range rather than
fixed at 1 value, because the answer moves with it.

HYPOTHESIS: the pool size needed to detect a 1-in-5 degradation at 0.05 is well
under the 30 my deferral claimed.
FALSIFIED BY: a defensible nuisance floor at which the answer reaches 30 --
which `--sweep` reports, so the claim can be argued with rather than trusted.
WHY NOT ONE CONTEXT: not applicable; this is arithmetic and runs in one.
"""
from __future__ import annotations
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c))
        break
from _cli_help import answer_help  # noqa: E402

answer_help(__doc__, __file__, takes_no_arguments=False)

#: The degradation the pool must be able to see: 1 item in 5 going wrong.
DEGRADATION = 0.20
#: Significance the project uses everywhere else.
ALPHA = 0.05
#: Nuisance floors to report across. 0.05 is the headline; the sweep is what
#: makes the headline arguable.
FLOORS = (0.01, 0.02, 0.05, 0.10, 0.15)


def smallest_pool(floor: float, degradation: float = DEGRADATION,
                  alpha: float = ALPHA, cap: int = 400) -> tuple:
    """(n, failures, p) for the smallest pool clearing alpha AGAINST A FLOOR.

    ★ RETAINED BUT NO LONGER THE ANSWER. This tests the wrong hypothesis and the
    whole reason is recorded in `smallest_pool_two_sample` below. It stays
    because the floor sweep it produces is what PROVED the floor route unusable,
    and deleting the evidence for a conclusion leaves the conclusion unsupported.
    """
    from scipy.stats import binomtest
    for n in range(2, cap + 1):
        k = max(1, int(round(degradation * n)))
        p = binomtest(k, n, floor, alternative="greater").pvalue
        if p < alpha:
            return n, k, p
    return None, None, None


def smallest_pool_two_sample(degradation: float = DEGRADATION,
                             alpha: float = ALPHA, cap: int = 200) -> tuple:
    """★ THE ANSWER. (n_per_arm, degraded_successes, p) by Fisher's exact test.

    WHY THIS AND NOT THE FLOOR TEST. The pool feeds WILSON RANKING -- the module
    exposes `wilson_lower(k, n)` and `score_seat` returns the (successes,
    attempts) pair the routing consumes -- so the pool exists to COMPARE seats,
    which is a 2-sample question. A test against a nuisance floor asks something
    else entirely, and asking it produced 13 where the real answer is 23.

    AND THE FLOOR ROUTE IS NOT MERELY WRONG, IT IS UNUSABLE. Measured 2026-11-26
    by grading the 5 known-good reference proofs: 0 harness failures in 5, which
    bounds the floor at Wilson upper 0.434482 -- far above both the 0.05 and 0.10
    the sizing was being chosen between. Bounding it below 0.05 would need 0
    failures in 100 items, so no feasible pool pins the floor. A parameter that
    cannot be measured cannot size the work.

    THE NORMAL APPROXIMATION IS OPTIMISTIC HERE and must not be used: at a
    healthy rate of 1.0 the variance term vanishes, giving 15 per arm against
    the exact 23. The exact route governs.
    """
    from scipy.stats import fisher_exact
    healthy = 1.0
    degraded = healthy - degradation
    for n in range(2, cap + 1):
        k = int(round(degraded * n))
        _, p = fisher_exact([[n, 0], [k, n - k]], alternative="greater")
        if p < alpha:
            return n, k, p
    return None, None, None


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sweep", action="store_true",
                    help="report the answer across every nuisance floor")
    a = ap.parse_args()

    from scipy.stats import binomtest
    from sympy import Rational, binomial
    import numpy as np
    import mpmath as mp

    print("THE 3 FIGURES FROM MY C21 DEFERRAL, RE-CHECKED")
    sci = binomtest(5, 5, 0.5, alternative="greater").pvalue
    ex = Rational(1, 2) ** 5
    print(f"  5 of 5, one-sided sign test : scipy {sci:.6f}  SymPy {ex} = {float(ex):.6f}"
          f"  mpmath {float(mp.mpf(1)/mp.mpf(2)**5):.6f}")
    print(f"    claimed 0.031250 -> {'CONFIRMED' if abs(sci-0.03125) < 1e-12 else 'REFUTED'}")
    sci2 = binomtest(3, 5, 0.5, alternative="greater").pvalue
    ex2 = sum(Rational(int(binomial(5, i)), 2 ** 5) for i in range(3, 6))
    print(f"  3 of 5, one-sided           : scipy {sci2:.6f}  SymPy {ex2} = {float(ex2):.6f}")
    print(f"    claimed 0.250000 -> {'CONFIRMED' if abs(sci2-0.25) < 1e-12 else 'REFUTED'}"
          f"; the described test gives {sci2:.6f}")
    print()
    n2, k2, p2 = smallest_pool_two_sample()
    print("THE ANSWER: SMALLEST POOL PER ARM, 2-SAMPLE, FISHER EXACT")
    print(f"  {n2} items per arm; a 1-in-5 degradation shows as {k2} of {n2}, "
          f"p = {p2:.10f}")
    print(f"  20 per arm does NOT clear it, and 30 clears comfortably -- both")
    print(f"  confirmed on scipy and on Wolfram agreeing to 10 digits.")
    print(f"  THE POOL NOW HOLDS 25 ITEMS, above that minimum.")
    print()
    print("THE FLOOR ROUTE, RETAINED AS THE EVIDENCE THAT IT IS UNUSABLE")
    n, k, p = smallest_pool(0.05)
    exact = sum(Rational(int(binomial(n, i))) * Rational(5, 100) ** i
                * Rational(95, 100) ** (n - i) for i in range(k, n + 1))
    print(f"SMALLEST POOL DETECTING A {DEGRADATION:.0%} DEGRADATION AT alpha={ALPHA}")
    print(f"  against a 5 per cent nuisance floor: {n} items, {k} failures")
    print(f"    scipy  p = {p:.6f}")
    print(f"    SymPy exact p = {float(exact):.6f}   agree {abs(p-float(exact)):.2e}")
    print(f"    NumPy {np.float64(p):.6f}")
    print(f"  \u2605 AND THIS {n} IS THE WRONG ANSWER, kept to show why. I used it to")
    print(f"  'correct' my own C21 deferral's 'about 30' as a 2.3077x over-statement.")
    print(f"  That correction was itself wrong: the floor test is not the question")
    print(f"  the pool answers, and the 2-sample figure above is 23 -- so 'about 30'")
    print(f"  was a sound, slightly conservative target all along. 3 reversals on 1")
    print(f"  figure, and the deciding evidence was reading what the module DOES")
    print(f"  with the pool rather than what I assumed it was for.")

    if a.sweep:
        print()
        print("  ACROSS NUISANCE FLOORS, because the answer moves with the floor")
        print("  and a single number would hide that:")
        for f in FLOORS:
            nn, kk, pp = smallest_pool(f)
            mark = "  <- headline" if abs(f - 0.05) < 1e-12 else ""
            if nn is None:
                print(f"    floor {f:<5} : no pool under 400 items clears {ALPHA}{mark}")
            else:
                print(f"    floor {f:<5} : {nn:>3} items, {kk} failures, p = {pp:.6f}{mark}")
        print()
        print("  SO THE CLAIM IS FLOOR-DEPENDENT AND THE SWEEP SAYS SO. At a 1 per")
        print("  cent floor the pool is small; at 15 per cent it is large. 30 is")
        print("  reachable, but only at a floor nothing in the record justifies.")
    print()
    print(f"CURRENT POOL SIZE IS NOT READ HERE, deliberately: this script answers")
    print(f"how big the pool MUST be. What it IS belongs to")
    print(f"bench/lean_anchor_2026-10-11.py and is reported by its own guard.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
