# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_batch16fixes_20261124T130557Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5b776b6fbe8c63f2316233d18f1b0ee8023125be1d867cd928fb0484ad4e091b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The pre-flight producer's 2nd arithmetic route must be ASSERTED, not printed.

Written 2026-11-24 by the `fable` panel seat.

★ WHAT WAS MEASURED, AND IT IS A MUTATION RESULT RATHER THAN A READING.

`bench/tests/test_the_nineteen_producers_run_2026-11-17.py::
TestThePreflightArithmeticHolds` was rewritten on 2026-11-24. Its docstring
states that among "WHAT IS ASSERTED HERE" is "that the arithmetic is
cross-checked on 2 routes". NO TEST IN THAT CLASS ASSERTS IT. All 5 assert
substrings of the producer's own stdout plus `returncode == 0`.

THE MUTANT THAT SURVIVED. In
`scripts/what_a_cheap_preflight_is_worth_2026-11-17.py:break_even`, replacing

    return cost_s / (mean_board_s * refusal_rate)
with
    return cost_s / (mean_board_s * (1.0 - refusal_rate))

uses the PASS rate where the REFUSAL rate belongs -- a semantic inversion, not a
rounding slip. Run on 2026-11-24 against 121 determinate ledger rows it moved
break-even from 0.115693 to 0.113797 (narrow) and 0.985008 to 0.968860 (wide).
All 5 tests of that class stayed GREEN: `5 passed, 18 deselected in 8.25s`.

WHY IT SURVIVED, DERIVED. The 2 candidate costs are fixed, so wide/narrow =
1044.15/122.64 = 8.5139 whatever the denominator is. The asserted verdict pair
needs narrow <= 0.230724 (the Wilson lower bound) and wide > 0.882379 (the upper
bound), i.e. narrow in (0.103640, 0.230724]. The true value is 0.115693, so ANY
multiplicative error in the denominator between 0.8958x and 1.9942x leaves every
asserted string unchanged. That is a factor-of-2 blind spot, and the inversion
above lands at 0.9836x inside it.

★ THE PRODUCER ALREADY COMPUTES THE THING THAT CATCHES IT. It recomputes each
break-even through `sympy.Rational` and prints the disagreement. Under the mutant
that line read `agrees to 1.61e-02`, against `5.33e-11` unmutated -- 8 orders of
magnitude, unambiguous. The second route WORKED and DETECTED THE MUTANT, and
nothing read it: no threshold, no exit code, no assertion. Under the founder's
additive standard that is the named failure mode of an addition nothing reaches,
which this project has shipped 11 times since 2026-08-01.

SO THIS FILE READS IT. One assertion, on the quantity the producer already
derives twice. It is deliberately NOT a re-derivation of the arithmetic here: a
2nd declaration of 1 rule is the `execute-do-not-grep` shape, and the producer's
sympy route is already the independent instrument.
"""
from __future__ import annotations

import pathlib
import re
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
PRODUCER = ROOT / "scripts" / "what_a_cheap_preflight_is_worth_2026-11-17.py"

#: Both routes are exact rationals over the same inputs, so they differ only by
#: float rounding. Unmutated on 2026-11-24: 6.26e-12 and 5.33e-11. The mutant
#: sat at 1.90e-03 and 1.61e-02. Any cut in between separates them; 1e-6 is 4
#: orders above the observed noise and 3 below the observed mutant.
AGREEMENT_TOLERANCE = 1e-6

AGREES = re.compile(r"sympy exact\s+([0-9.]+)\s+agrees to\s+([0-9.eE+-]+)")


@pytest.fixture(scope="module")
def out() -> str:
    if not PRODUCER.is_file():
        pytest.fail(f"the producer is missing: {PRODUCER}")
    r = subprocess.run([sys.executable, str(PRODUCER)], cwd=ROOT,
                       capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-1500:]
    return r.stdout


class TestTheSecondRouteIsReadAndNotMerelyPrinted:
    def test_both_candidates_report_an_agreement(self, out):
        """ANTI-VACUITY. A producer that stopped printing the cross-check would
        otherwise make the assertion below pass over an empty set."""
        rows = AGREES.findall(out)
        assert len(rows) == 2, (
            f"expected 1 sympy cross-check line per candidate, found {len(rows)}: "
            f"{rows}. The 2nd arithmetic route is the only instrument here that "
            f"detects a wrong break-even formula; if it stopped printing, nothing "
            f"does.\n{out[-900:]}")

    def test_the_two_routes_agree_to_float_noise(self, out):
        """THE ASSERTION THE REWRITTEN CLASS CLAIMS TO MAKE AND DOES NOT."""
        rows = AGREES.findall(out)
        assert rows, "no cross-check lines; see the anti-vacuity test"
        for value, delta in rows:
            d = float(delta)
            assert d < AGREEMENT_TOLERANCE, (
                f"the 2 arithmetic routes disagree by {d:.3e} on a break-even of "
                f"{value}, against a tolerance of {AGREEMENT_TOLERANCE:.0e}. Both "
                f"routes read the SAME ledger and the SAME costs, so they can "
                f"only differ by float rounding -- a disagreement this large "
                f"means the closed-form `break_even` and the sympy Rational "
                f"recomputation are no longer computing the same quantity. This "
                f"is the mutation that left all 5 of "
                f"TestThePreflightArithmeticHolds green on 2026-11-24.")

    def test_the_tolerance_is_not_wide_enough_to_pass_the_known_mutant(self):
        """★ The cut is pinned against the MEASURED mutant, so a later widening
        of the tolerance cannot quietly re-open the blind spot. 1.61e-02 is the
        disagreement the inverted-rate mutant actually produced."""
        measured_mutant_disagreement = 1.61e-2
        assert AGREEMENT_TOLERANCE < measured_mutant_disagreement, (
            f"the tolerance {AGREEMENT_TOLERANCE:.0e} would admit the inverted-"
            f"rate mutant, whose disagreement was "
            f"{measured_mutant_disagreement:.3e}")
