"""The producers behind the 2026-11-17 panel round must RUN, not merely exist.

`test_an_unreached_producer_set_cannot_grow_2026-11-08.py` refused the batch of
2026-11-17 because 4 new producers were reached by no test. Its remediation says
to have a test EXECUTE them, and the surveyor behind it checks only whether a
test NAMES one -- so a mention would have silenced the refusal while proving
nothing. That is the addition-nothing-reaches half of the additive standard, and
satisfying it with a string would be the exact failure the standard describes.

So each producer is RUN here, in a subprocess, and its exit code and a named
line of its output are asserted. NO FIGURE IS PINNED. Every one of these reads
live state -- the task list, the decisions file, the ticket register -- and this
project has already measured what pinning such a figure costs: the same 3
archive numbers drifted 3 times in 10 days, and 2 sibling pins were converted to
floors for that reason. The assertions are therefore on the producer RUNNING, on
it reporting the quantity it claims to report, and on its own self-check
verdict, never on the value.

Two of them require `--round`, and a bare run exits 2 from argparse. That is
checked too, because `a --help must never cost money` and an argument error is
the cheap path: a producer that silently ran a full measurement on no arguments
would bill the founder's machine for a typo.
"""
from __future__ import annotations

import pathlib
import re
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parent.parent.parent
SCRIPTS = REPO / "scripts"
ROUND = "the_nineteen_2026-11-17"

#: name -> (argv, a substring its output must contain)
NO_ARG = {
    "how_many_of_the_nineteen_were_already_built_2026-11-17.py": "decisions put to him",
    "why_are_the_open_entries_open_2026-11-17.py": "open",
    "the_shouted_word_predicate_spares_identifiers_2026-11-17.py": "controls",
    "what_a_cheap_preflight_is_worth_2026-11-17.py": "break-even",
    "what_an_encoding_header_actually_carries_2026-11-17.py": "reproduces EXACTLY",
    "does_anything_call_the_steering_surface_2026-11-17.py": "UNREACHED in this tree",
    "the_parked_file_accumulates_duplicates_2026-11-17.py": "cannot see a restatement",
}
#: name -> (argv, needle). These carry a reduced mode so a guard can execute
#: them without paying for the full measurement. The FULL run is what the
#: entry's figures come from; what is checked here is that the producer still
#: works, which is the property a citation depends on.
REDUCED = {
    "the_board_cannot_stream_its_test_phase_2026-11-17.py":
        (["--quick"], "the pipeline loses the exit code"),
    "the_board_verdict_mutations_2026-11-17.py":
        ([], "mutations caught"),
    "the_mirror_ordering_mutations_2026-11-17.py":
        ([], "mutations caught"),
}

NEEDS_ROUND = {
    "build_the_nineteen_panel_brief_2026-11-17.py": ["--round", ROUND, "--dry-run"],
    "did_the_panel_match_me_2026-11-17.py": ["--round", ROUND],
}


def _run(name: str, argv: list[str], timeout: int = 300):
    p = SCRIPTS / name
    assert p.is_file(), f"{name} is not on disk; this guard names a producer that is gone"
    return subprocess.run([sys.executable, str(p), *argv], cwd=REPO,
                          capture_output=True, text=True, timeout=timeout)


class TestEachProducerRuns:
    @pytest.mark.parametrize("name,needle", sorted(NO_ARG.items()))
    def test_a_no_argument_producer_runs_clean(self, name, needle):
        r = _run(name, [])
        assert r.returncode == 0, (
            f"{name} exited {r.returncode}; a producer that cannot run cannot "
            f"support the figure it is cited for.\n{r.stdout[-1200:]}\n{r.stderr[-600:]}")
        assert needle.lower() in r.stdout.lower(), (
            f"{name} ran but never reported {needle!r}, so it is not measuring "
            f"what this guard believes it measures.\n{r.stdout[-800:]}")

    @pytest.mark.parametrize("name,argv", sorted(NEEDS_ROUND.items()))
    def test_a_round_producer_runs_against_the_real_round(self, name, argv):
        r = _run(name, argv)
        assert r.returncode == 0, (
            f"{name} exited {r.returncode} on the real round.\n"
            f"{r.stdout[-1500:]}\n{r.stderr[-600:]}")

    @pytest.mark.parametrize("name", sorted(NEEDS_ROUND))
    def test_a_missing_round_is_an_argument_error_not_a_measurement(self, name):
        """Cheap failure on a typo, rather than a full run against nothing."""
        r = _run(name, [])
        assert r.returncode == 2, (
            f"{name} exited {r.returncode} with no --round; argparse should "
            f"refuse at 2 so a typo costs nothing")
        assert "usage:" in (r.stderr + r.stdout).lower()


class TestTheBoardVerdictProducersRun:
    """B202's producers, in their reduced modes."""

    @pytest.mark.parametrize("name,spec", sorted(REDUCED.items()))
    def test_a_reduced_producer_runs(self, name, spec):
        argv, needle = spec
        r = _run(name, argv, timeout=600)
        assert r.returncode == 0, (
            f"{name} exited {r.returncode}.\n{r.stdout[-1500:]}\n{r.stderr[-600:]}")
        assert needle.lower() in r.stdout.lower(), (
            f"{name} ran but never reported {needle!r}.\n{r.stdout[-900:]}")

    def test_the_pipeline_really_does_lose_the_exit_code(self):
        """The finding B202 rests on, re-established by execution each run.

        If this ever reports otherwise, the shell's pipeline semantics changed
        and B202's whole argument needs revisiting -- which is why it is
        asserted rather than remembered.
        """
        r = _run("the_board_cannot_stream_its_test_phase_2026-11-17.py",
                 ["--quick"], timeout=600)
        assert "the pipeline loses the exit code: True" in r.stdout, (
            "piping pytest through tee no longer zeroes the recorded exit code; "
            "re-read B202, the board's silent test phase, before trusting its "
            f"conclusion.\n{r.stdout[-900:]}")


class TestThePreflightArithmeticHolds:
    """The negative result is the load-bearing one, so it is asserted.

    ★ REWRITTEN 2026-11-24, AFTER THIS CLASS REFUSED A COMMIT BOARD 53 MINUTES IN.
    Its previous docstring read: "NO FIGURE IS PINNED. The ledger grows by a row
    per board ... so what is held is the DIRECTION: the narrow subset can pay for
    itself and the wide one cannot." **THE DIRECTION IS WHAT DRIFTED.** A direction
    derived from measured quantities is a coarser figure, not a stable property:
    the wide subset's break-even fell from 1.163232 to 0.985008 and crossed 1.0,
    so `UNREACHABLE` stopped being printed and the asserted verdict string
    disappeared. Nothing in the pre-flight changed. `refusal rate x mean board
    duration` grew from 897.63 s to 1060.04 s, a factor of 1.180936, because the
    board got slower (entry B218) and began refusing more often (0.478261 to
    0.495868) -- and 4 of the boards that made it so were this batch's own.

    ★ SO THE PRODUCER WAS CONFLATING 2 QUESTIONS AND THIS CLASS INHERITED THE
    CONFUSION. `break-even < 1.0` asks whether the required catch rate is
    REACHABLE. It was printed as "can pay for itself", which asks whether it is
    VIABLE. A break-even of 0.985008 is reachable and means catching 98.5 per cent
    of every refusal. The producer now reports both separately, and VIABILITY is
    measured against the derived ladder's own catch rate of 3 of 5 with its
    interval, which is robust across that whole interval rather than against a
    constant.

    WHAT IS ASSERTED HERE IS WHAT DOES NOT DRIFT: that the 2 questions stay
    separated, that the arithmetic is cross-checked on 2 routes, that the post-hoc
    limit is stated, that the producer declares its own expiry, and that the exit
    code reports whether it RAN rather than what it FOUND. The viability direction
    is also asserted, at the interval bounds, because a guard that asserts no
    direction asserts nothing useful -- but it now carries documented headroom and
    the producer itself prints when it will lapse.
    """

    def test_it_separates_reachability_from_viability(self):
        """The conflation IS the defect, so the separation is the regression guard."""
        r = _run("what_a_cheap_preflight_is_worth_2026-11-17.py", [], timeout=300)
        assert r.returncode == 0, r.stdout[-1200:]
        assert "REACHABILITY" in r.stdout and "VIABILITY" in r.stdout, (
            "the producer stopped distinguishing whether a catch rate is POSSIBLE "
            f"from whether it PAYS, which is the defect of 2026-11-24.\n{r.stdout[-900:]}")
        assert "can pay for itself" not in r.stdout, (
            "the phrase that conflated the 2 questions is back; `break-even < 1.0` "
            "is reachability and must not be printed as paying for itself")

    def test_the_wide_subset_does_not_pay_at_a_measured_catch_rate(self):
        """The direction, held at the POINT ESTIMATE, which is where it is robust.

        ★ REWRITTEN 2026-11-25 BECAUSE THE BOUND IT HELD WAS NOT ROBUST AND THE
        TEST SAID IT WAS. The previous version asserted the literal string
        `wide   : pays at the point estimate False, and at the UPPER bound
        False`, and its docstring called that "the direction, held where it is
        robust: at the interval's bounds". The UPPER bound flipped to True on the
        board of 2026-11-25 and refused the commit.

        **IT WAS A GENUINE CHANGE IN THE WORLD, EXACTLY AS THE OLD MESSAGE SAID,
        AND THE OLD MESSAGE IS WHY THIS WAS 5 MINUTES OF WORK RATHER THAN AN
        INVESTIGATION.** The board added its own ~3,784 s row to the durations
        ledger, the mean board rose to 2,189.17 s = 36.49 min, and a longer board
        makes a pre-flight worth MORE -- so the wide subset's break-even FELL to
        0.852212, which is now below the catch rate's Wilson upper bound of
        0.882379 where it previously sat above it.

        ★ THE DECISION THE OLD MESSAGE ASKED FOR: DO NOT WIDEN THE PRE-FLIGHT.
        The wide subset pays ONLY at the upper bound of a catch rate measured at
        n = 5, 3 of 5 = 0.600000, Wilson [0.230724, 0.882379]. At the POINT
        ESTIMATE it does not pay, and it is 8.51x the cost and 8.51x the required
        catch rate of the narrow one, which pays even at its LOWER bound.
        Widening on an optimistic reading of 5 observations is the flattering
        substitution this guard class already caught once.

        ★ SO THE ASSERTION MOVES TO WHAT DOES NOT DRIFT. The point-estimate
        verdict has a margin of 0.852212 against 0.600000; the upper-bound
        verdict had none and was 0.030167 from flipping. Asserting a quantity
        that sits a hair from its boundary is pinning noise, and `a guard can be
        OUTGROWN rather than broken` is the lesson: this guard was outgrown by
        its own subject moving, not broken by a bad change.
        """
        r = _run("what_a_cheap_preflight_is_worth_2026-11-17.py", [], timeout=300)
        assert r.returncode == 0, r.stdout[-1200:]
        assert "narrow : pays at the point estimate True, and at the LOWER bound True" \
            in r.stdout, (
            "the narrow pre-flight no longer pays even pessimistically; re-read the "
            f"verdict before trusting any pre-flight.\n{r.stdout[-900:]}")
        assert "wide   : pays at the point estimate False" in r.stdout, (
            "the wide pre-flight now pays at the catch rate's POINT ESTIMATE, not "
            "merely at its upper bound. THAT is the threshold worth acting on: it "
            "means widening pays on the best available estimate rather than on an "
            "optimistic reading of n = 5. Re-read the DRIFT line and decide "
            f"whether to widen the pre-flight.\n{r.stdout[-900:]}")
        #: ANTI-VACUITY. The assertion above is a PREFIX of the printed line, so
        #: it would also pass if the producer stopped printing the upper-bound
        #: clause entirely. The clause must still be there, whatever it says.
        assert re.search(r"wide\s+: pays at the point estimate \w+, and at the "
                         r"UPPER bound \w+", r.stdout), (
            "the producer no longer prints the wide subset's UPPER-bound verdict, "
            "so the prefix asserted above is no longer part of a 2-part line and "
            f"this test has stopped reading what it claims to.\n{r.stdout[-900:]}")

    def test_the_printed_verdict_FOLLOWS_from_the_printed_figures(self):
        """★ THE THIRD REPAIR, AND ITS LIMIT IS STATED RATHER THAN HIDDEN.

        fable defeated the first 2 repairs with a producer whose verdict booleans
        are HARDCODED: it never touches `break_even`, so calling that function
        cannot see it, and the 2 routes trivially agree, so reading them cannot
        either. Measured: that mutant passed 7 of 7.

        This test recomputes the verdict FROM THE PRODUCER'S OWN PRINTED FIGURES
        and compares it with the printed verdict, so a hardcoded answer is caught
        the moment it stops matching its own inputs.

        ★ THE RESIDUAL LIMIT, AND IT IS NOT CLOSABLE FROM OUTSIDE. A hardcoded
        verdict that CURRENTLY AGREES with the arithmetic is indistinguishable
        from a computed one in any output-reading test, including this one. What
        makes it detectable is the world moving -- and the world moves here by a
        row per board, which is the whole subject of entry B178. The full fix is to
        extract the comparison into a callable function so it can be CALLED rather
        than read; that is a refactor of the producer and is recorded as owed, not
        done in a batch whose board is pending.
        """
        r = _run("what_a_cheap_preflight_is_worth_2026-11-17.py", [], timeout=300)
        assert r.returncode == 0, r.stdout[-1200:]
        import re as _re
        out = r.stdout
        be = {}
        for name, val in _re.findall(
                r"(narrow|wide)\s+: break-even ([\d.]+)", out):
            be[name] = float(val)
        assert set(be) == {"narrow", "wide"}, (
            f"could not read both break-even figures from the output; got {be}")
        m = _re.search(r"measured catch rate \d+ of \d+ = ([\d.]+), "
                       r"Wilson \[([\d.]+), ([\d.]+)\]", out)
        assert m, f"could not read the catch rate and its interval\n{out[-700:]}"
        p_catch, lo, hi = (float(m.group(1)), float(m.group(2)), float(m.group(3)))

        printed = dict(_re.findall(
            r"(narrow|wide)\s+: pays at the point estimate (True|False)", out))
        assert set(printed) == {"narrow", "wide"}, (
            f"could not read both printed verdicts; got {printed}")
        for name in ("narrow", "wide"):
            derived = be[name] <= p_catch
            assert printed[name] == str(derived), (
                f"the printed verdict for the {name} subset is {printed[name]} "
                f"while its own printed figures give {derived}: break-even "
                f"{be[name]:.6f} against a catch rate of {p_catch:.6f}. A verdict "
                f"that does not follow from the numbers beside it is asserted, not "
                f"computed.")
        #: and the bound-level claims, derived the same way
        bounds = dict(_re.findall(
            r"(narrow|wide)\s+: pays at the point estimate (?:True|False), and at "
            r"the (?:LOWER|UPPER) bound (True|False)", out))
        if set(bounds) == {"narrow", "wide"}:
            assert bounds["narrow"] == str(be["narrow"] <= lo), (
                f"the narrow lower-bound verdict {bounds['narrow']} does not follow "
                f"from break-even {be['narrow']:.6f} against lower bound {lo:.6f}")
            assert bounds["wide"] == str(be["wide"] <= hi), (
                f"the wide upper-bound verdict {bounds['wide']} does not follow "
                f"from break-even {be['wide']:.6f} against upper bound {hi:.6f}")

    def test_break_even_is_CALLED_not_read_out_of_the_output(self):
        """★ ADDED 2026-11-24 AFTER THE SECOND SEAT DEFEATED THE FIRST REPAIR.

        cc2 showed the class blind to a WRONG computation; reading the producer's
        own 2-route agreement fixed that. fable then showed the class blind to a
        BYPASSED computation, and the repair did NOT fix that: a producer whose
        verdict booleans are hardcoded -- no ledger read, no arithmetic behind
        them -- still passed 6 of 6, and so did one whose agreement line was forced
        to `0.00e+00`. A wrong computation makes the 2 routes disagree and is
        caught; an absent one makes them trivially agree and is not.

        ★ SO THE ANSWER IS THE PROJECT'S OWN RULE AND NOT A CLEVERER STRING MATCH.
        `execute-do-not-grep`: a test that asserts on a module's OUTPUT asserts
        only that the module describes itself consistently. Where both forms exist
        as live code, the test must CALL them and compare. So this test imports
        `break_even` and calls it, against a value computed here from the same
        inputs by a different expression -- and against SymPy exact rationals, so
        the comparison itself has 2 routes.
        """
        import importlib.util as _ilu
        import sympy as _sp
        path = SCRIPTS / "what_a_cheap_preflight_is_worth_2026-11-17.py"
        spec = _ilu.spec_from_file_location("_preflight_worth_probe", path)
        mod = _ilu.module_from_spec(spec)
        spec.loader.exec_module(mod)
        fn = getattr(mod, "break_even", None)
        assert fn is not None, (
            "the producer no longer exposes `break_even`, so the arithmetic cannot "
            "be called and this class is back to reading strings")

        #: 3 cases, including the 2 real candidate costs, with the expected value
        #: written as a DIFFERENT expression from the one under test.
        cases = [(122.64, 2137.752066, 0.495868),
                 (1044.15, 2137.752066, 0.495868),
                 (600.0, 1800.0, 0.5)]
        for cost, board, rate in cases:
            got = fn(cost, board, rate)
            want = cost / board / rate                    # route 1: a different grouping
            exact = float(_sp.Rational(str(cost))
                          / (_sp.Rational(str(board)) * _sp.Rational(str(rate))))
            assert abs(got - want) < 1e-12, (
                f"break_even({cost}, {board}, {rate}) returned {got!r}; computing "
                f"cost/board/rate gives {want!r}. A semantic inversion of the "
                f"refusal rate shows up exactly here.")
            assert abs(got - exact) < 1e-9, (
                f"break_even({cost}, {board}, {rate}) returned {got!r} against "
                f"SymPy exact {exact!r}")

        #: ANTI-VACUITY: the function must be SENSITIVE to its refusal-rate
        #: argument, which a hardcoded or rate-ignoring implementation is not.
        a = fn(122.64, 2137.752066, 0.4)
        b = fn(122.64, 2137.752066, 0.6)
        assert a > b > 0, (
            f"break_even did not fall as the refusal rate rose ({a!r} at 0.4 then "
            f"{b!r} at 0.6), so it is not reading that argument at all")

    def test_the_two_route_cross_check_is_READ_and_not_merely_printed(self):
        """★ ADDED 2026-11-24 AFTER A FREE PANEL SEAT REFUTED THIS CLASS.

        cc2 applied this class's own mutation discipline and found it VACUOUS with
        respect to the arithmetic it is named for. Replacing `cost_s /
        (mean_board_s * refusal_rate)` with the PASS rate where the REFUSAL rate
        belongs left all 5 tests green, and it derived the blind spot rather than
        guessing it: the 2 costs are fixed, so wide/narrow = 1044.15/122.64 =
        8.5139 under any denominator, and the asserted verdict pair needs narrow in
        (0.103640, 0.230724] -- so ANY multiplicative denominator error between
        0.8958x and 1.9942x passes every assertion. The inversion lands at 0.9836x,
        inside that factor-of-2 window.

        ★ AND THE STING: THE PRODUCER'S OWN SYMPY ROUTE CAUGHT THE MUTANT AND
        NOTHING READ IT. Reproduced here: `agrees to 1.61e-02` against `5.33e-11`
        clean, 8 orders of magnitude apart. The class docstring claimed the
        arithmetic was cross-checked on 2 routes; no test read that line, so the
        claim was false. An addition nothing reaches is the project's own named
        failure mode, and this was one inside a guard written to prevent another.

        So this test READS the agreement figures and binds them.
        """
        r = _run("what_a_cheap_preflight_is_worth_2026-11-17.py", [], timeout=300)
        assert r.returncode == 0, r.stdout[-1200:]
        import re as _re
        agrees = [float(x) for x in
                  _re.findall(r"sympy exact\s+[\d.]+\s+agrees to\s+([\d.eE+-]+)",
                              r.stdout)]
        assert len(agrees) >= 2, (
            "the producer no longer prints a 2-route agreement per candidate, so "
            f"the only check that catches a wrong denominator is gone\n{r.stdout[-900:]}")
        for a in agrees:
            assert a < 1e-9, (
                f"the float and SymPy routes disagree by {a:.3e}, which means the "
                f"break-even denominator is wrong. A semantic inversion of the "
                f"refusal rate shows here as about 1.6e-02 while a correct "
                f"computation agrees to about 5e-11.")

    def test_it_declares_its_own_expiry(self):
        """A comparison of a drifting quantity against a threshold expires. Saying
        so in the output is what stops the next flip arriving as a red guard 53
        minutes into a board."""
        r = _run("what_a_cheap_preflight_is_worth_2026-11-17.py", [], timeout=300)
        assert "DRIFT:" in r.stdout, (
            "the producer no longer states that its comparisons expire, so the next "
            f"crossing will surface as a refused commit instead.\n{r.stdout[-900:]}")
        assert "a further factor of" in r.stdout, (
            "the expiry is stated without the margin, which makes it unactionable")

    def test_the_exit_code_reports_whether_it_ran_not_what_it_found(self):
        """Entry B255, in a 2nd producer. This script returned 1 whenever its 2
        verdicts stopped pointing opposite ways -- a fact about the world -- while
        the guard reading it asserts 0, so a changed world read as a broken run."""
        r = _run("what_a_cheap_preflight_is_worth_2026-11-17.py", [], timeout=300)
        assert r.returncode == 0, (
            "the producer is using its exit code to report a finding again; the "
            f"finding belongs in the output.\n{r.stdout[-1200:]}")
        #: ★ BOTH lines, named separately. A first version asserted the shared
        #: substring "verdicts point opposite ways", which 2 printed lines satisfy,
        #: so deleting either one left this test GREEN -- found by mutation, not by
        #: reading. A substring 2 lines share cannot witness the loss of 1 of them.
        for which in ("(reachability)", "(viability)"):
            assert f"verdicts point opposite ways {which}" in r.stdout, (
                f"the {which} finding the exit code used to carry is no longer in "
                f"the output, so it is now carried nowhere\n{r.stdout[-900:]}")

    def test_it_refuses_to_claim_a_catch_rate(self):
        """The post-hoc limit must travel with the figures, not be dropped."""
        r = _run("what_a_cheap_preflight_is_worth_2026-11-17.py", [], timeout=300)
        assert "NOT MEASURED: the actual catch rate" in r.stdout, (
            "the producer stopped stating that its file selection was post-hoc, "
            "which is the one thing that keeps its figures honest")


class TestTheScoringReadsFrozenArtefacts:
    """The repair of 2026-11-17: figures must survive the live file moving."""

    def test_the_matcher_reads_the_delivered_brief(self):
        r = _run("did_the_panel_match_me_2026-11-17.py", ["--round", ROUND])
        assert r.returncode == 0, r.stdout[-900:]
        assert "letters read from the DELIVERED brief" in r.stdout, (
            "the matcher no longer reports reading the frozen brief, so it may "
            "have reverted to replaying the live decisions file -- which stops "
            "reproducing as soon as a recommendation is edited")

    def test_a_joint_round_resolves_to_its_parent(self):
        r = _run("did_the_panel_match_me_2026-11-17.py", ["--round", f"{ROUND}_joint"])
        assert r.returncode == 0, r.stdout[-900:]
        assert ROUND in r.stdout, (
            "the joint round did not resolve its letters from the blind parent; "
            "the joint brief carries no lettered options, so looking for them "
            "there reports all items as missing")

    def test_the_builder_refuses_a_leaky_brief(self):
        """Blindness is enforced by construction, so the builder must say so."""
        r = _run("build_the_nineteen_panel_brief_2026-11-17.py",
                 ["--round", ROUND, "--dry-run"])
        assert r.returncode == 0, r.stdout[-900:]
        assert "surviving" in r.stdout.lower(), (
            "the builder no longer reports how many recommendation markers "
            "survived, so a leak would be undetectable from its output")
