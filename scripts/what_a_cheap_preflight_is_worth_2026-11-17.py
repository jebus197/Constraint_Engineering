#!/usr/bin/env python3
"""What a cheap pre-flight is worth, and why the wide one does not pay.

★ CORRECTED 2026-11-24. The title read "why the wide one can NEVER pay",
and its own arithmetic refuted that on this date: the wide subset's
break-even fell from 1.163232 to 0.985008 and so became REACHABLE. Nothing
about the pre-flight changed. The denominator did -- `refusal rate x mean
board duration` grew from 897.63 s to 1060.04 s, a factor of 1.180936,
because the board got slower (entry B218) AND began refusing more often
(0.478261 to 0.495868). "Never" is not a claim this script can make about a
quantity it reads from a ledger that grows by a row per board.

Measured on the night of 2026-11-17, when 2 commit boards refused in a row and
a 3rd passed. Each refusal costs a full board and produces nothing, so a cheap
subset of guards run BEFORE the board is worth whatever it saves minus what it
costs. That trade is arithmetic and is computed here rather than argued.

THE DECISIVE RESULT IS THE NEGATIVE ONE. A 16-file pre-flight measured at
1044.15 s would have to catch MORE THAN ALL refusals to break even, which is
impossible, so it is refused on arithmetic and not on taste. The 4-file version
at 122.64 s needs about 1 refusal in 7.

WHAT IS MEASURED AND WHAT IS NOT, STATED BECAUSE THE DIFFERENCE IS THE WHOLE
HONESTY OF THE THING. The COSTS are measured: 122.64 s and 1044.15 s, both
timed by wall clock on this machine. The refusal RATE is measured from the
gate's own ledger. The CATCH RATE is NOT measured: the 4 files were chosen
AFTER seeing which guards refused the 2 boards, so "it caught both" is a
post-hoc fit and carries no predictive weight. What the script therefore
reports is the break-even catch rate -- the share of refusals the subset must
catch to pay for itself -- which needs no estimate of how often it will.

Run: python3 scripts/what_a_cheap_preflight_is_worth_2026-11-17.py
"""
from __future__ import annotations

import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
LEDGER = REPO / ".cdsfl_tmp" / "precommit_durations.jsonl"

#: Rows under this are indeterminate, not fast refusals: a board killed by hand
#: records a short duration and exit 1, shape-identical to a quick refusal, so
#: counting them reports an interruption as a verdict. Same constant the cost
#: producer has used since commit fc0b2e60.
INTERRUPTED_UNDER_SECONDS = 120

#: Wall-clock costs timed on 2026-11-17 on this machine.
CANDIDATES = {
    "4 files, 88 tests": 122.64,
    "16 files, 2255 tests": 1044.15,
}


def _cli(doc: str) -> None:
    """Answer --help WITHOUT reading the ledger or computing anything."""
    import argparse                                        # noqa: PLC0415
    argparse.ArgumentParser(
        description=doc.strip().split("\n")[0],
        epilog="Takes no options. Running it performs the measurement.",
    ).parse_args()


def determinate_rows() -> list[dict]:
    if not LEDGER.is_file():
        return []
    out = []
    for line in LEDGER.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        s = r.get("seconds")
        if isinstance(s, (int, float)) and float(s) >= INTERRUPTED_UNDER_SECONDS:
            out.append(r)
    return out


def break_even(cost_s: float, mean_board_s: float, refusal_rate: float) -> float:
    """Share OF REFUSALS the subset must catch to pay for itself.

    Running it on every board costs `cost_s` per board. Catching a refusal saves
    a whole board. So it breaks even when
        cost_s = P(caught) * mean_board_s
    and P(caught) = refusal_rate * catch_rate, giving
        catch_rate = cost_s / (mean_board_s * refusal_rate).
    A value above 1 is unreachable: the subset cannot pay for itself even if it
    caught every refusal there is.
    """
    return cost_s / (mean_board_s * refusal_rate)


def main(argv: list[str] | None = None) -> int:
    _cli(__doc__)
    print(__doc__.strip().split("\n")[0])
    print()

    rows = determinate_rows()
    if not rows:
        print("  the ledger is absent or holds no determinate row; nothing to compute")
        return 1

    import numpy as np                                     # noqa: PLC0415
    from statsmodels.stats.proportion import proportion_confint  # noqa: PLC0415
    import mpmath as mp                                    # noqa: PLC0415
    mp.mp.dps = 40

    d = np.array([float(r["seconds"]) for r in rows])
    #: ★ THE DENOMINATOR IS CONDITIONAL, AND IT WAS NOT. Free-panel finding of
    #: 2026-11-24, reproduced by execution. Catching a refusal skips a board THAT
    #: WOULD HAVE REFUSED, so the saving is drawn from the REFUSED distribution.
    #: E[dur] averages in boards that would have passed, which a pre-flight never
    #: saves. Refusals run LONGER here, so every break-even below was UNDERSTATED
    #: and every headroom claim OVERSTATED -- the stated expiry by a factor of 3.2.
    d_ref = np.array([float(r["seconds"]) for r in rows
                      if r.get("exit") not in (0, None)])
    refused = sum(1 for r in rows if r.get("exit") not in (0, None))
    n = len(rows)
    rate = refused / n

    print(f"== the gate's own ledger, {n} determinate row(s) ==")
    print(f"   mean board   {d.mean():.2f} s = {d.mean() / 60:.2f} min  "
          f"(ALL boards -- NOT the break-even denominator)")
    if d_ref.size:
        print(f"   mean REFUSED board {d_ref.mean():.2f} s = {d_ref.mean() / 60:.2f} min"
              f"  <- the denominator, because this is the board a catch skips")
    print(f"   median board {float(np.median(d)):.1f} s = {float(np.median(d)) / 60:.2f} min")
    w = proportion_confint(refused, n, method="wilson")
    c = proportion_confint(refused, n, method="beta")
    print(f"   REFUSED {refused} of {n} = {rate:.6f}")
    print(f"     Wilson [{w[0]:.6f}, {w[1]:.6f}]  Clopper-Pearson [{c[0]:.6f}, {c[1]:.6f}]")

    def tail_le(q, k, nn):
        return mp.fsum([mp.binomial(nn, i) * mp.mpf(q) ** i * (1 - mp.mpf(q)) ** (nn - i)
                        for i in range(0, k + 1)])

    def bisect(f, lo, hi, it=200):
        for _ in range(it):
            m = (lo + hi) / 2
            if f(m) < 0:
                lo = m
            else:
                hi = m
        return float((lo + hi) / 2)

    hi2 = 1.0 if refused == n else bisect(
        lambda q: float(mp.mpf("0.025") - tail_le(q, refused, n)), 0.0, 1.0)
    print(f"     mpmath exact upper tail {hi2:.6f} (agrees to {abs(hi2 - c[1]):.2e})")
    print()

    print("== break-even catch rate for each candidate ==")
    print("   (the share OF REFUSALS it must catch to pay for itself)")
    verdicts = {}
    for name, cost in CANDIDATES.items():
        be = break_even(cost, float(d_ref.mean()), rate)
        reachable = be < 1.0
        verdicts[name] = (cost, be, reachable)
        note = (f"needs 1 refusal in {1 / be:.1f}" if reachable
                else "UNREACHABLE -- costs more than every refusal is worth")
        print(f"   {name:24s} {cost:8.2f} s  break-even {be:.6f}  {note}")
    print()

    #: sympy as an independent route to the same ratio, per the 2-tool rule.
    import sympy as sp                                     # noqa: PLC0415
    for name, (cost, be, _) in verdicts.items():
        exact = sp.Rational(str(cost)) / (sp.Rational(str(round(float(d_ref.mean()), 6)))
                                          * sp.Rational(refused, n))
        agree = abs(float(exact) - be)
        print(f"   {name:24s} sympy exact {float(exact):.6f}  agrees to {agree:.2e}")
    print()

    print("== VERDICT ==")
    narrow = verdicts["4 files, 88 tests"]
    wide = verdicts["16 files, 2255 tests"]

    #: ★ REACHABILITY IS NOT VIABILITY, and conflating them is what broke this
    #: script on 2026-11-24. `be < 1.0` asks only whether the required catch rate
    #: is POSSIBLE. It was printed as "can pay for itself", which is a different
    #: claim. A break-even of 0.985008 is reachable and means catching 98.5 per
    #: cent of every refusal, which no selection has ever achieved here.
    print("   REACHABILITY -- is the required catch rate even below 1.0?")
    print(f"      narrow : break-even {narrow[1]:.6f}  reachable {narrow[2]}")
    print(f"      wide   : break-even {wide[1]:.6f}  reachable {wide[2]}")

    #: ★ THIS RATE HAS NO PRODUCER AND CANNOT BE GIVEN ONE. It is the derived
    #: ladder's catch on the 5 failures a board named: post-hoc, n = 5. A free
    #: seat raised it against `measured-rate-travels-with-its-script` on
    #: 2026-11-24 and following it found the harder fact -- a ladder's membership
    #: derives from the STAGED SET, and `record_the_failing_set_2026-11-22.py`
    #: records that set's COMPOSITION in no field at all. So for any board but
    #: the live one the membership is gone and NO script can recompute this
    #: figure. It is unreproducible IN PRINCIPLE, not merely unproduced. Entry
    #: B252, the staged set's composition is recorded nowhere, carries the
    #: finding -- and records that `tree_dirty_files` is a CLEANLINESS count that
    #: is correct in its own scope, so the repair there is additive. The citation
    #: here previously read "entry B251", which is the panel-refutation entry and
    #: not this figure's: a dead citation. The BREAK-EVEN needs no catch-rate
    #: estimate and is the figure to report.
    #: Producer for everything in this block:
    #: `scripts/the_preflight_denominator_is_conditional_2026-11-24.py`.
    k_catch, n_catch = 3, 5
    p_catch = k_catch / n_catch
    lo_catch, hi_catch = proportion_confint(k_catch, n_catch, method="wilson")
    print()
    print("   VIABILITY -- does it pay at a catch rate anyone has actually measured?")
    print(f"      measured catch rate {k_catch} of {n_catch} = {p_catch:.6f}, "
          f"Wilson [{lo_catch:.6f}, {hi_catch:.6f}]")
    narrow_pays = narrow[1] <= p_catch
    wide_pays = wide[1] <= p_catch
    print(f"      narrow : pays at the point estimate {narrow_pays}, "
          f"and at the LOWER bound {narrow[1] <= lo_catch}")
    print(f"      wide   : pays at the point estimate {wide_pays}, "
          f"and at the UPPER bound {wide[1] <= hi_catch}")
    print("      -> the narrow subset pays even at the LOWER bound. The wide")
    print("         one is NOT shown to fail 'even optimistically', because that")
    print("         bound belongs to the DERIVED LADDER and not to either")
    print("         candidate, and this script records 0 file paths for either, so")
    print("         containment cannot be checked. Both branches still refuse the")
    print("         single rate: if the sets nest, monotonicity gives")
    print("         catch_wide >= catch_narrow; if they do not, nothing makes them")
    print("         share a rate. Free-panel finding, 2026-11-24.")

    print()
    print(f"   the wide one is {wide[0] / narrow[0]:.2f}x the cost and "
          f"{wide[1] / narrow[1]:.2f}x the required catch rate")
    print()
    print("   NOT MEASURED: the actual catch rate of THIS selection. The 4 files")
    print("   were selected after seeing which guards refused 2 boards on")
    print("   2026-11-17, so no predictive claim is made here and none should be")
    print("   quoted from it. The 3-of-5 figure above is the DERIVED ladder's, not")
    print("   this selection's, and is itself post-hoc on 5 observations.")
    print()
    #: ★ DRIFT, STATED RATHER THAN DISCOVERED BY A RED GUARD. Both comparisons
    #: set a drifting quantity against a threshold, so both will flip eventually.
    #: The reachability test had about 1.18x of headroom and has already flipped.
    need = wide[0] / hi_catch
    cur = rate * float(d_ref.mean())
    print("   DRIFT: every comparison here is a drifting quantity against a")
    print("   threshold, so each one expires. For the WIDE subset to pay at the")
    print(f"   catch rate's upper bound, `rate x mean board` must reach {need:.2f} s")
    print(f"   against {cur:.2f} s today, a further factor of {need / cur:.4f}.")

    #: ★ EXIT 0 BECAUSE THE MEASUREMENT SUCCEEDED. This returned 1 whenever the
    #: 2 verdicts stopped pointing opposite ways, which is a fact about the WORLD
    #: and not about whether the script ran -- and the guard reading it asserts
    #: `returncode == 0`, so a changed world read as a broken producer. Entry
    #: B255 is the same category error in another producer, found the same day.
    print()
    print(f"   verdicts point opposite ways (reachability): "
          f"{narrow[2] and not wide[2]}")
    print(f"   verdicts point opposite ways (viability)   : "
          f"{narrow_pays and not wide_pays}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
