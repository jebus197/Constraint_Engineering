"""The pre-flight's break-even used the WRONG EXPECTATION, and its catch rate
cannot be reproduced by any script -- 2 free-panel findings, both reproduced.

DRAFTED 2026-11-24; destination `scripts/`. Guards entries B249 and B251.

★ WHY THIS EXISTS. The 2 free seats split on target 1 of the batch-16 joint
round. cc2 returned UNSOUND, fable returned SOUND, and BOTH WERE RIGHT ABOUT
DIFFERENT THINGS. This producer is the execution that settles it, and it is
committed because the figures it corrects were quoted to the founder.

FINDING 1, cc2, AND IT MOVES A PUBLISHED FIGURE. The break-even catch rate is
`cost / (refusal_rate x mean_board_duration)`. Catching a refusal skips a board
THAT WOULD HAVE REFUSED, so the saving is `E[dur | refused]`, not `E[dur]` over
all boards. Refusals run LONGER here, so every break-even was UNDERSTATED and
every headroom claim OVERSTATED. Measured: E[dur | refused] 2302.916667 s
against E[dur] 2137.752066 s, a factor of 1.077261.

FINDING 2, cc2. One catch rate was applied to BOTH candidates, and it is a
THIRD set's rate -- the derived ladder's, as the subject producer says in its
own output. cc2 put this as monotonicity: the wide set contains the narrow, so
`catch_wide >= catch_narrow`, and one rate for a set and its subset is
incoherent. ★ THE ARGUMENT IS STATED HERE WITHOUT THAT ASSUMPTION, because the
producer records 0 file paths and so containment is precisely what cannot be
checked. If the sets nest, monotonicity refuses the single rate; if they do not,
nothing makes them share a rate. Either way the claim that the wide subset
"fails even optimistically" rests on a bound belonging to a different set.

FINDING 3, fable. The verdict pair is INVARIANT over the catch rate, which this
producer proves rather than judges: it holds for every k of 5 strictly between
0 and 5. So the DIRECTION survives both findings above, and fable's SOUND
verdict on that axis is correct.

FINDING 4, fable, AND IT IS WORSE THAN "NO PRODUCER EXISTS". The 3-of-5 figure
violates `measured-rate-travels-with-its-script`. Following it found the reason:
a ladder's membership derives from the STAGED SET, and
`scripts/record_the_failing_set_2026-11-22.py:90` stores that set as
`len(...)` -- a COUNT. So the rate is not merely unproduced, it is
UNREPRODUCIBLE IN PRINCIPLE from what was recorded. ★ And that is the same
defect the recorder's own docstring was written against: *"A COUNT CANNOT BE
DIFFERENCED"*, after a predecessor *"recorded its COUNT and not its
COMPOSITION"*. The lesson was applied to `failing_set` and not to its sibling.

Run: python3 the_preflight_denominator_is_conditional_2026-11-24.py
"""
from __future__ import annotations

import glob
import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parent
if not (REPO / ".cdsfl_tmp").is_dir():                     # drafted outside the tree
    REPO = pathlib.Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering")
LEDGER = REPO / ".cdsfl_tmp" / "precommit_durations.jsonl"
PRODUCER = REPO / "scripts" / "what_a_cheap_preflight_is_worth_2026-11-17.py"
RECORDER = REPO / "scripts" / "record_the_failing_set_2026-11-22.py"

INTERRUPTED_UNDER_SECONDS = 120
COSTS = {"narrow (4 files, 88 tests)": 122.64, "wide (16 files, 2255 tests)": 1044.15}


def _cli(doc: str) -> None:
    import argparse                                        # noqa: PLC0415
    argparse.ArgumentParser(
        description=doc.strip().split("\n")[0],
        formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()


def break_even(cost_s: float, board_s: float, refusal_rate: float) -> float:
    """The share of refusals a subset must catch to pay for itself.

    Independent re-derivation, NOT imported from the subject, so the 2 can
    disagree. `board_s` is the expectation the CALLER chooses -- which is
    precisely the quantity cc2's finding is about.
    """
    if board_s <= 0 or refusal_rate <= 0:
        raise ValueError("a non-positive denominator has no break-even")
    return cost_s / (board_s * refusal_rate)


def membership_is_recoverable(manifests: list[dict]) -> bool:
    """Can a ladder's membership be recovered from these board manifests?

    A ladder's membership derives from the STAGED SET, so the catch rate is
    recomputable only where a manifest records that set's COMPOSITION. A manifest
    recording its SIZE answers a different question and cannot be differenced.

    ★ EXTRACTED SO IT CAN BE CALLED. fable's attack on a sibling guard was that
    reading a producer's output catches a WRONG computation and not an ABSENT
    one, because an absent computation prints agreeing figures trivially. A
    predicate reachable only through stdout has that hole; this one does not.
    """
    if not manifests:
        return False
    #: ★ IT READS `staged_set`, THE FIELD ENTRY B252 ADDS, AND NOT
    #: `tree_dirty_files`. Found by execution while drafting the repair: a
    #: predicate keyed on the cleanliness count returns False even after the fix
    #: lands, so the fix would be unreached by the very check that diagnosed the
    #: gap -- `additive-standard`'s symmetric form, an addition nothing reaches.
    #: `tree_dirty_files` is accepted as a list ONLY for a hypothetical manifest
    #: that stored composition there; the live field is a COUNT and correct as one.
    return any(isinstance(m.get("staged_set"), list)
               or isinstance(m.get("tree_dirty_files"), list)
               for m in manifests)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--help" in argv or "-h" in argv:
        _cli(__doc__ or "")
        return 0

    import numpy as np                                     # noqa: PLC0415
    import sympy as sp                                     # noqa: PLC0415
    from scipy import stats                                # noqa: PLC0415
    from statsmodels.stats.proportion import proportion_confint  # noqa: PLC0415

    rows = [json.loads(ln) for ln in LEDGER.read_text().splitlines() if ln.strip()]
    det = [r for r in rows if r["seconds"] >= INTERRUPTED_UNDER_SECONDS]
    ref = [r["seconds"] for r in det if r["exit"] != 0]
    pas = [r["seconds"] for r in det if r["exit"] == 0]
    assert len(ref) + len(pas) == len(det), "the partition must close"
    rate = len(ref) / len(det)
    m_all, m_ref, m_pas = (float(np.mean(x)) for x in (det and [r["seconds"] for r in det], ref, pas))

    print("== 1. WHICH EXPECTATION? cc2's finding ==")
    print(f"   ledger rows {len(rows)}  determinate {len(det)}  "
          f"INDETERMINATE (<{INTERRUPTED_UNDER_SECONDS}s) {len(rows)-len(det)} EXCLUDED")
    print(f"   refused n = {len(ref)}   E[dur | refused] = {m_ref:.6f} s")
    print(f"   passed  n = {len(pas)}   E[dur | passed ] = {m_pas:.6f} s")
    print(f"   all     n = {len(det)}   E[dur]           = {m_all:.6f} s")
    print(f"   refusal rate = {rate:.6f}")
    print(f"   -> refusals run LONGER by {m_ref - m_pas:.2f} s")
    tt = stats.ttest_ind(ref, pas, equal_var=False)
    mw = stats.mannwhitneyu(ref, pas, alternative="two-sided")
    print(f"      route 1 Welch t        p = {tt.pvalue:.6e}")
    print(f"      route 2 Mann-Whitney U p = {mw.pvalue:.6e}")
    print("   WHY IT IS THE CONDITIONAL ONE: catching a refusal skips a board")
    print("   that WOULD HAVE REFUSED, so the saving is drawn from the refused")
    print("   distribution. Using E[dur] averages in boards that would have passed,")
    print("   which the pre-flight never saves.")

    print()
    print("== 2. THE CORRECTION, on 2 routes each ==")
    corrected: dict[str, float] = {}
    for name, cost in COSTS.items():
        old = break_even(cost, m_all, rate)
        new = break_even(cost, m_ref, rate)
        exact = float(sp.Rational(str(round(cost, 6)))
                      / (sp.Rational(str(round(m_ref, 6))) * sp.Rational(len(ref), len(det))))
        corrected[name] = new
        print(f"   {name}")
        print(f"      printed (E[dur])      {old:.6f}")
        print(f"      corrected (E[dur|ref]) {new:.6f}   sympy exact {exact:.6f} "
              f"agrees to {abs(new-exact):.3e}")
        print(f"      overstated by a factor of {old/new:.6f}")

    print()
    print("== 3. IS THE VERDICT INVARIANT? fable's finding, PROVED not judged ==")
    narrow_be = corrected["narrow (4 files, 88 tests)"]
    wide_be = corrected["wide (16 files, 2255 tests)"]
    pairs = []
    for k in range(6):
        p = k / 5
        pairs.append((k, narrow_be <= p, wide_be <= p))
    interior = [(k, a, b) for k, a, b in pairs if 0 < k < 5]
    invariant = all(a and not b for _, a, b in interior)
    for k, a, b in pairs:
        edge = "" if 0 < k < 5 else "   <- edge, excluded from the invariance claim"
        print(f"   k = {k} of 5 -> catch {k/5:.4f}: narrow pays {a!s:5}  wide pays {b!s:5}{edge}")
    print(f"   VERDICT PAIR INVARIANT over every interior k: {invariant}")
    print("   So the DIRECTION survives the correction, which is fable's point and")
    print("   it stands. The direction was never what cc2 disputed.")

    print()
    print("== 4. THE MONOTONICITY OBJECTION, cc2's 2nd finding ==")
    lo, hi = proportion_confint(3, 5, method="wilson")
    src = PRODUCER.read_text() if PRODUCER.is_file() else ""
    import re                                              # noqa: PLC0415
    blk = re.search(r"CANDIDATES = \{(.*?)\}", src, re.S)
    named = len(re.findall(r"test_[a-z0-9_]+\.py", blk.group(1))) if blk else -1
    print(f"   file paths recorded for either candidate: {named}")
    print("   -> containment is UNCHECKABLE from the producer; it records costs only")
    print(f"   the narrow set's Wilson upper bound (3 of 5) = {hi:.6f}")
    print(f"   the wide subset needs                        = {wide_be:.6f}")
    print(f"   wide exceeds that bound: {wide_be > hi}  (gap {wide_be-hi:+.6f})")
    print("   ★ AND THE OBJECTION NEEDS NO CONTAINMENT ASSUMPTION, which matters")
    print("     because section 4's own measurement is that containment CANNOT be")
    print("     checked. Both branches refuse the single rate:")
    print("       - if the wide set CONTAINS the narrow, monotonicity gives")
    print("         catch_wide >= catch_narrow, so one rate for both is wrong and")
    print("         the wide set's true ceiling is 1.0, above the requirement;")
    print("       - if they are disjoint or overlapping, nothing makes them share")
    print("         a rate at all.")
    print("     Either way `fails even optimistically` is NOT established, because")
    print("     the bound is borrowed from a set that is not the one being judged.")
    print("     The rate's own source is a THIRD set -- the derived ladder -- which")
    print("     the subject producer states in its own output.")

    print()
    print("== 5. CAN THE CATCH RATE BE REPRODUCED AT ALL? fable's finding ==")
    mans = sorted(glob.glob(str(REPO / ".cdsfl_tmp" / "board_failing_set_*.json")))
    print(f"   committed board manifests: {len(mans)}")
    kinds: set[str] = set()
    for p in mans:
        d = json.load(open(p))
        t = d.get("tree_dirty_files")
        kinds.add(type(t).__name__)
        print(f"      {pathlib.Path(p).name}: failures={d.get('failing_count')} "
              f"tree_dirty_files={t} (type {type(t).__name__})")
    rec = RECORDER.read_text() if RECORDER.is_file() else ""
    stores_count = bool(re.search(r'"tree_dirty_files":\s*len\(', rec))
    says_rule = "A COUNT CANNOT BE DIFFERENCED" in rec
    print(f"   recorder stores the dirty set as len(...): {stores_count}")
    print(f"   recorder's own docstring states the count rule: {says_rule}")
    reproducible = membership_is_recoverable([json.load(open(p)) for p in mans])
    kinds |= {type(m.get("staged_set")).__name__ for m in
              [json.load(open(p)) for p in mans]} if mans else set()
    assert reproducible == ("list" in kinds), (
        "the extracted predicate and the inline type scan disagree, which means "
        "one of them is not reading what it claims to read")
    print(f"   -> catch rate RECOMPUTABLE from the record: {reproducible}")
    print("   A ladder's membership derives from the STAGED SET. Recorded as an")
    print("   integer, so for any board but the live one that membership is gone,")
    print("   and NO script can recompute the catch rate. The figure is therefore")
    print("   unreproducible IN PRINCIPLE, not merely unproduced.")
    if stores_count and says_rule:
        print("   ★ SAME DEFECT, SAME FILE: the rule is stated in the docstring and")
        print("     applied to `failing_set` while its sibling field breaks it.")

    print()
    print("== WHAT THIS PRODUCER DOES NOT CLAIM ==")
    print("   It does not supply a catch rate. It establishes that the one quoted")
    print("   cannot be checked, which is a reason to stop quoting it rather than a")
    print("   replacement for it. The break-even needs no catch-rate estimate and")
    print("   is the figure that should be reported.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
