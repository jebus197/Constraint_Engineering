"""The 2026-11-30 batch's 3 producers must RUN, not merely exist.

★ WHY THIS FILE EXISTS. `scripts/the_unreached_producer_debt_is_not_todays_2026-11-08.py`
reported all 3 of this batch's producers as UNREACHED, and
`bench/tests/test_an_unreached_producer_set_cannot_grow_2026-11-08.py` refused
the board because they are not in its pin. The pin is the wrong remedy: adding
a producer to the unreached pin admits it to a 223-strong backlog, where
`additive-standard`'s symmetric form says an addition nothing reaches is not
additive. Wiring them to a test that EXECUTES them is the remedy the standard
actually asks for.

★ THE ANCHORS CARRY NO VOLATILE NUMBER, DELIBERATELY. Earlier the same night a
mutation anchor in `scripts/the_render_write_split_mutations_2026-11-29.py`
resolved 0 times because it pinned "17 resolved, 10 open." and 2 of his actions
had settled since. Within the hour, 2 of these producers' own figures moved
again -- the retained board duration tables went from 19 to 20 when this night's
board wrote one, and the fully-clean file count went from 11 to 12 when the
report was regenerated. So each anchor below is a HEADLINE, a sentence with no
count in it that changes when the measurement changes. `an_open_entrys_measurement_is_a_snapshot`
applied to a test anchor.

★ WHAT IS NOT ASSERTED. No figure is pinned here. These tests assert that each
producer exits 0 and prints its own headline, which is the property that rots;
the figures themselves live in the producers and in the entries that cite them.
"""
from __future__ import annotations
import pathlib
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parent.parent.parent
SCRIPTS = REPO / "scripts"

#: (script name WITH its extension, argv after it, an anchor from its OWN stdout)
#: Full `.py` names, because `scripts/scripts_are_reached_2026-09-11.py` matches
#: on `pathlib.Path(s).name in t` -- a bare stem leaves a producer reading as
#: unreached the moment this is the only citation it has.
PRODUCERS = [
    ("which_8_guards_carry_the_board_2026-11-30.py", [],
     "THE 8 GUARD FILES CARRYING THE BOARD"),
    ("a_pronominal_one_is_not_a_count_2026-11-30.py", [],
     "TOKENS SILENCED -- must be `one` and nothing else"),
    ("a_mention_is_not_an_exercise_2026-11-30.py", [],
     "MENTIONED BUT NEVER EXERCISED"),
    #: ★ ADDED 2026-11-30 10:50, when the producer behind the panel brief's
    #: note-standard figure was written. It was cited in
    #: `bench/logs/batch_the_chunked_suite_2026-11-30/BRIEF.md` the moment it
    #: existed, and a cited producer no test runs is the unwired-addition half
    #: of the standard -- the same debt that made this whole file necessary.
    #: Anchor is the DIGIT-FREE headline. A first version used
    #: "RULES 27/28 ON GENERATED FILES" and `test_no_anchor_carries_a_digit`
    #: refused it at 4 digits. Those 4 are RULE NUMBERS and do not move -- but
    #: the guard cannot tell a fixed rule number from a measured count, and a
    #: predicate that has to is a predicate that will get it wrong. Taking the
    #: headline instead costs nothing and keeps the rule absolute.
    ("the_note_standard_leak_2026-11-30.py", [],
     "THE NOTE-STANDARD LEAK"),
    #: ★ ADDED 2026-11-30 EVENING, and the commit board is what caught it.
    #: `test_an_unreached_producer_set_cannot_grow_2026-11-08.py` refused the
    #: batch with "1 producer(s) are reached by NO test": this producer was
    #: cited in the joint round's brief as a DECLARED FIGURE, re-executed by
    #: the brief validator, and reached by 0 tests. A cited producer no test
    #: runs is the unwired-addition half of the additive standard, which is
    #: exactly the debt this file exists to pay -- committed a second time, in
    #: the same session, by me.
    ("my_triage_covered_a_third_of_the_failing_files_2026-11-30.py", [],
     "COVERAGE OF THE FULL RECORD'S FAILING FILES BY TODAY'S TRIAGE"),
]

#: ★ REACHED BY `--help` ONLY, AND THE REASON IS STATED RATHER THAN HIDDEN.
#: `scripts/the_partial_suite_mutations_2026-11-30.py` runs 7 pytest
#: invocations and WRITES TO 2 TRACKED FILES before restoring them. Executing
#: its main path from inside a guard would mean pytest inside pytest against a
#: mutating tree, and the measured heavy-work budget on this machine is 1
#: concurrent process. So its contract is checked at the surface that costs
#: nothing, and its main path is exercised by hand with its output pasted into
#: the batch's entry -- `p-pass-partial-falsifiability`.
HELP_ONLY = [
    ("the_partial_suite_mutations_2026-11-30.py",
     "MUTATING THE PARTIAL-SUITE FIX"),
]


class TestEachProducerRunsAndPrintsItsHeadline:
    @pytest.mark.parametrize("name,argv,anchor", PRODUCERS,
                             ids=[p[0] for p in PRODUCERS])
    def test_it_exits_zero_and_prints_its_headline(self, name, argv, anchor):
        target = SCRIPTS / name
        assert target.is_file(), f"{name} is cited here and does not exist"
        r = subprocess.run([sys.executable, str(target), *argv],
                           capture_output=True, text=True,
                           cwd=str(REPO), timeout=600)
        assert r.returncode == 0, (
            f"{name} exited {r.returncode}; a producer cited as evidence that "
            f"does not run is the 6.2 defect.\n{r.stderr[-800:]}")
        assert anchor in r.stdout, (
            f"{name} ran but did not print the headline it is cited for.\n"
            f"wanted: {anchor!r}\ngot the tail:\n{r.stdout[-900:]}")

    @pytest.mark.parametrize("name,argv,anchor", PRODUCERS,
                             ids=[p[0] for p in PRODUCERS])
    def test_help_answers_without_measuring(self, name, argv, anchor):
        """`--help` must cost nothing, and must not print the headline.

        This is the defect this night's own slow-guard work was about: a
        producer with no `__main__` guard fired a 68 s measurement on every
        import, and a first repair put `answer_help` at module level where it
        saw pytest's argv and raised SystemExit 2.
        """
        target = SCRIPTS / name
        r = subprocess.run([sys.executable, str(target), "--help"],
                           capture_output=True, text=True,
                           cwd=str(REPO), timeout=120)
        assert r.returncode == 0, (
            f"{name} --help exited {r.returncode}\n{r.stderr[-500:]}")
        assert anchor not in r.stdout, (
            f"{name} --help printed its measurement headline, so --help is "
            f"doing the work it is supposed to describe")


class TestTheHelpOnlyHarnesses:
    """A harness too heavy to execute here must still answer `--help` for free.

    This is the cheapest contract that still fails when the file is broken: an
    import error, a syntax fault or a module-level measurement all surface here.
    """

    @pytest.mark.parametrize("name,anchor", HELP_ONLY, ids=[h[0] for h in HELP_ONLY])
    def test_help_exits_zero_and_measures_nothing(self, name, anchor):
        target = SCRIPTS / name
        assert target.is_file(), f"{name} is cited here and does not exist"
        r = subprocess.run([sys.executable, str(target), "--help"],
                           capture_output=True, text=True,
                           cwd=str(REPO), timeout=120)
        assert r.returncode == 0, (
            f"{name} --help exited {r.returncode}\n{r.stderr[-600:]}")
        assert anchor not in r.stdout, (
            f"{name} --help printed its run banner, so asking for help started "
            f"the work -- and this harness's work MUTATES 2 tracked files")
        assert len(r.stdout) > 200, f"{name} --help printed nothing useful"

    @pytest.mark.parametrize("name,anchor", HELP_ONLY, ids=[h[0] for h in HELP_ONLY])
    def test_it_restores_what_it_mutates(self, name, anchor):
        """READ, not run: the restoration must be in a `finally`.

        Executing it is out of budget, so what is checked is the property that
        makes an interrupted run safe -- that the write-back cannot be skipped
        by an exception or a KeyboardInterrupt.
        """
        src = (SCRIPTS / name).read_text(encoding="utf-8")
        assert "finally:" in src, (
            f"{name} mutates tracked files with no `finally`, so an interrupted "
            f"run strands them -- which happened on 2026-11-30 to 4 files and "
            f"invalidated every measurement taken afterwards")
        assert "write_bytes" in src, (
            f"{name} does not write bytes back; a text round-trip can change "
            f"line endings and leave the subject modified")


class TestThisGuardCannotPassVacuously:
    def test_the_producer_set_is_not_empty(self):
        assert len(PRODUCERS) == 5, (
            f"this guard exists to reach EVERY producer of the 2026-11-30 "
            f"batch and currently names {len(PRODUCERS)}; if the batch grew, "
            f"extend the list rather than letting the new ones sit unreached")
        assert HELP_ONLY, (
            "the help-only list is empty, so the heavy harness is reached by "
            "nothing at all")

    def test_every_named_producer_exists(self):
        missing = [n for n, _, _ in PRODUCERS if not (SCRIPTS / n).is_file()]
        assert not missing, f"cited but absent: {missing}"

    def test_no_anchor_carries_a_digit(self):
        """A count in an anchor is a treadmill; this is the check for that.

        The exception is the fixed `8` in the first headline, which is `TOP_N`
        in the producer and changes only if the producer's own constant does.
        """
        for name, _, anchor in PRODUCERS:
            digits = [c for c in anchor if c.isdigit()]
            assert len(digits) <= 1, (
                f"the anchor for {name} carries {len(digits)} digits "
                f"({anchor!r}); an anchor that pins a measured count resolves "
                f"0 times the moment the measurement moves")
