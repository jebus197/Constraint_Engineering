# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_batch16_20261124T071000Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1c1b1a70679aea7a9c0b6bcfe1ee3078e0f96362dee025fabefdc84ca22a2e1c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Is the pre-board ladder worth its cost, and is the break-even figure well-posed?

DESTINATION `scripts/`. Written 2026-11-24 by the batch-16 review seat, because
batch 16 rests a decision on `q* = L/B = 840.27 / 2651.53 = 0.316900` compared
against `44 of 92 = 0.478261`, and NO SCRIPT IN THE REPOSITORY EMITS EITHER
FIGURE. Under `measured-rate-travels-with-its-script` a number that exists only
as prose is a claim ABOUT evidence rather than evidence, so this producer exists
to emit them, with their windows and their intervals.

★ THE ARGUMENT IS ARITHMETICALLY RIGHT AND SUBSTITUTES THE WRONG QUANTITY.

  THE RULE, derived. Per commit attempt, policy BOARD costs B. Policy
  LADDER-THEN-BOARD costs L always, plus B on the (1 - q) share of attempts the
  ladder lets through, where q = P(the LADDER refuses this attempt):

      L + (1 - q)B < B   <=>   L < qB   <=>   q > L/B =: q*

  So the threshold is a statement about **the LADDER's refusal probability**,
  not the board's.

  WHAT THE BATCH COMPARES IT TO is the BOARD's refusal rate r. Those are
  different quantities and the relation between them is one-sided and provable.
  The ladder runs a SUBSET S of the gate's guard list G on the same working
  tree (`deciding = (naming & board) - CONTAINS_THE_BOARD`, so S is a subset of
  G by construction). Hence

      ladder refuses  =>  some guard in S is red
                      =>  some guard in G is red
                      =>  the board refuses

  i.e. {ladder refuses} is a SUBSET of {board refuses}, so **q <= r**.
  Therefore `r > q*` is NECESSARY and NOT SUFFICIENT: it is what you would see
  whether the ladder's recall were 1.0 or 0.0. The batch's own B241 reports the
  gap in concrete form -- the ladder found 2 failures on a batch where the
  board found 5 -- so recall is known to be below 1 and q is strictly below r.

  AND MULTIPLICITY DOES NOT MOVE THE THRESHOLD, which this script derives
  symbolically rather than asserting. If N attempts are needed to land a commit,
  total cost is N*B against N*(L + (1-q)B); N > 0 cancels. Multiplicity scales
  the STAKE (about 1/(1-r) times) and leaves the SIGN alone. N is equal under
  both policies because an attempt the ladder catches still consumes a
  fix cycle.

  WHAT IS ACTUALLY MISSING is a measurement of q. Nothing logs ladder outcomes:
  `.cdsfl_tmp/precommit_durations.jsonl` records BOARD runs only. So the
  decision rule cannot be evaluated on current evidence, and this script says so
  rather than supplying a plausible number.

★ AND B IS NOT A CONSTANT. The board's own per-board growth is 17.396874 s per
board (p = 1.064722e-32), so q* = L/B falls as the board slows and any q* quoted
without its window is already stale. 2651.53 s is the mean of the LAST HALF of
the ledger, not of the ledger; both are printed here, named.

It decides nothing and refuses nothing. It prints the rule, the bound and what
is unmeasured.
"""
from __future__ import annotations

import argparse
import importlib.util
import pathlib
import sys

LADDER_SECONDS = 840.27          #: the batch's 1-shot ladder observation, 1 run


def _repo() -> pathlib.Path:
    for base in (pathlib.Path.cwd().resolve(), pathlib.Path(__file__).resolve()):
        for d in (base, *base.parents):
            if (d / "hooks" / "pre-commit").is_file() and (d / "bench").is_dir():
                return d
    raise SystemExit("cannot locate the repository root by marker")


REPO = _repo()


def _board_producer():
    """Reuse the committed ledger reader rather than re-deriving the population."""
    src = REPO / "scripts" / "why_is_the_board_getting_slower_2026-11-23.py"
    spec = importlib.util.spec_from_file_location("_board_growth_ro", src)
    m = importlib.util.module_from_spec(spec)
    sys.modules["_board_growth_ro"] = m
    spec.loader.exec_module(m)
    return m


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ladder-seconds", type=float, default=LADDER_SECONDS)
    a = ap.parse_args(argv)

    import numpy as np
    import sympy as sp
    from scipy import stats as sstats
    from statsmodels.stats.proportion import proportion_confint

    board = _board_producer()
    rows = board.determinate_rows()
    secs = np.array([s for _, s, _ in rows])
    refused = sum(1 for _, _, e in rows if e != 0)
    n = len(rows)

    print("=" * 76)
    print("IS THE PRE-BOARD LADDER WORTH ITS COST?")
    print("=" * 76)

    # ---------------- 1. the rule, derived symbolically ------------------- #
    L, B, q, N = sp.symbols("L B q N", positive=True)
    with_ladder = N * (L + (1 - q) * B)
    without = N * B
    cond = sp.simplify(sp.solve(sp.Eq(with_ladder, without), q)[0])
    print("\n  1. THE RULE, solved rather than asserted")
    print(f"     cost with ladder    : {sp.simplify(with_ladder)}")
    print(f"     cost without        : {without}")
    print(f"     break-even q        : q* = {cond}")
    assert sp.simplify(cond - L / B) == 0, cond
    print("     -> q* = L/B, and N has CANCELLED: multiplicity does not move")
    print("        the threshold. It scales the stake, not the sign.")
    stake = sp.simplify((without - with_ladder))
    print(f"     saving per landed commit = {stake}  (linear in N)")

    # ---------------- 2. the bound q <= r --------------------------------- #
    print("\n  2. THE BOUND, and it is why r cannot stand in for q")
    print("     the ladder runs S, a SUBSET of the gate's list G, on the same tree")
    print("     {ladder refuses} is a subset of {board refuses}  =>  q <= r")
    print("     so r > q* is NECESSARY and NOT SUFFICIENT for the ladder to pay.")

    # ---------------- 3. the figures, with windows ------------------------ #
    print("\n  3. THE FIGURES, each with its window")
    half = n // 2
    bases = {
        f"whole ledger, {n} boards": float(secs.mean()),
        f"last half, {len(secs[half:])} boards": float(secs[half:].mean()),
        f"last 20 boards": float(secs[-20:].mean()),
    }
    print(f"     ladder cost L = {a.ladder_seconds:.2f} s  "
          f"(1 observation, no variance, no producer)")
    for label, b in bases.items():
        # bootstrap interval on q* = L/B through the mean of B
        sample = (secs if "whole" in label
                  else secs[half:] if "last half" in label else secs[-20:])
        res = sstats.bootstrap((sample,), np.mean, n_resamples=20000,
                               confidence_level=0.95, random_state=20261124)
        blo, bhi = res.confidence_interval
        print(f"     B [{label}] = {b:.2f} s  "
              f"-> q* = {a.ladder_seconds/b:.6f}, "
              f"bootstrap 95% [{a.ladder_seconds/bhi:.6f}, "
              f"{a.ladder_seconds/blo:.6f}]")

    rlo, rhi = proportion_confint(refused, n, method="wilson")
    print(f"\n     BOARD refusal rate r = {refused} of {n} = {refused/n:.6f}, "
          f"Wilson [{rlo:.6f}, {rhi:.6f}]  (window: the whole ledger)")

    # the batch's 44 of 92, located
    det = rows
    pre = det[:92]
    pref = sum(1 for _, _, e in pre if e != 0)
    plo, phi = proportion_confint(pref, 92, method="wilson")
    print(f"     the batch quotes 44 of 92 = 0.478261. REPRODUCED as the FIRST 92")
    print(f"     determinate rows: {pref} of 92 = {pref/92:.6f}, "
          f"Wilson [{plo:.6f}, {phi:.6f}], window "
          f"{pre[0][0]:%Y-%m-%dT%H:%M:%SZ} to {pre[-1][0]:%Y-%m-%dT%H:%M:%SZ}.")
    print(f"     It is a STALE WINDOW, not a wrong figure. Current r is "
          f"{refused/n:.6f} on {n} rows.")

    # ---------------- 4. the verdict -------------------------------------- #
    print("\n  4. WHAT FOLLOWS")
    qstar = a.ladder_seconds / bases[f"last half, {len(secs[half:])} boards"]
    print(f"     On the last-half base, q* = {qstar:.6f} and r = {refused/n:.6f},")
    print(f"     so r > q*. That is the NECESSARY condition met and nothing more.")
    print(f"     The ladder pays iff q > {qstar:.6f}, and q is NOT MEASURED:")
    print("     no artefact in this repository records a ladder outcome. The")
    print("     ledger `.cdsfl_tmp/precommit_durations.jsonl` holds BOARD runs.")
    print("     THE NEXT MEASUREMENT is to log each ladder run's verdict beside")
    print("     the board's, which makes q observable. Until then the break-even")
    print("     comparison is not a decision rule, and this is NOT a reason to")
    print("     loosen the gate -- the additive standard needs a committed")
    print("     measurement showing a replacement dominates, and none exists.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
