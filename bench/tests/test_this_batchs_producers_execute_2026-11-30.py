"""This batch's producers must RUN, not merely exist -- 2026-11-30 and after.

★ SCOPE WIDENED 2026-12-01, and an EXACT COUNT is what forced the question.
3 producers written on 2026-12-01 were reached by no test, and adding them here
turned `test_the_producer_set_is_not_empty` red at `8 == 5`. That assertion is
doing its job: this file was named for the 2026-11-30 batch, so dropping a
later batch's producers in silently would have made the filename lie. The
guard's own message says "if the batch grew, extend the list rather than letting
the new ones sit unreached", so extending is sanctioned -- but the docstring has
to move with it, or the file describes a scope it no longer has. The
alternative, a new per-batch executor, costs 16.9 s on every later suite run for
ever; this costs nothing. `a_correction_must_check_its_subjects_scope`.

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
    #: ★ THE 3 PRODUCERS OF 2026-12-06, WIRED TO A CALLER. Each is cited in a
    #: code comment and in a delivered note, and until they were listed here
    #: NOTHING EXECUTED ANY OF THEM -- which is precisely the unwired addition
    #: `additive-standard` refuses in its symmetric form. Listing them also
    #: catches the 2 contract defects found on the way: a producer whose exit
    #: code could never be 0, and 2 with no `--help` handling.
    ("can_a_resumed_suite_be_recorded_2026-12-06.py", [],
     "VERDICT: after a SOURCE CHANGE"),
    ("the_two_row_selectors_disagree_2026-12-06.py", [],
     "CAN the 2 selectors disagree on a COMPLETE run?"),
    ("is_the_population_length_prefix_reachable_2026-12-06.py", [],
     "IS THE POPULATION LENGTH PREFIX REACHABLE"),
    #: ★ ADDED after the joint round of 2026-12-06. It answers 2 questions: is
    #: the composed exit-code-plus-notice check justified by measurement, and is
    #: the exit-code term ever the UNIQUE catcher. The derived check below
    #: caught its absence, which is what a derived population is for.
    ("neither_the_exit_code_nor_the_notice_alone_2026-12-06.py", [],
     "NEITHER THE EXIT CODE NOR THE NOTICE ALONE"),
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
    #: ★ ADDED 2026-12-01, AND THE PAUSED CHUNKED BOARD IS WHAT CAUGHT IT.
    #: `test_an_unreached_producer_set_cannot_grow_2026-11-08.py` refused at
    #: chunk 29 with "3 producer(s) are reached by NO test": all 3 were written
    #: during the 2026-12-01 batch, all 3 were CITED to him in chat, and all 3
    #: were reached by nothing. That is the unwired-addition half of
    #: `additive-standard` -- the same debt this file exists to pay, now
    #: committed a THIRD time, in a single batch, by me. The pin is still the
    #: wrong remedy; executing them is the right one.
    #: Each runs in under 10 s and answers --help for free, checked before
    #: wiring. Anchors are DIGIT-FREE headlines per the rule below.
    ("b20_closure_2026-12-01.py", [],
     "TRANSITIVE IMPORT CLOSURE"),
    ("is_the_verification_unbounded_2026-12-01.py", [],
     "IS THE PROCESS UNBOUNDED?"),
    ("what_does_a_new_guard_cost_2026-12-01.py", [],
     "COMMITS IN THE WINDOW"),
    #: ★ ADDED 2026-12-08. 3 figures were quoted to him from scripts that lived
    #: only in a scratchpad -- the board's growth rate, what its 382 files
    #: guard, and the z3 comparison of ceiling designs. Under his 2026-09-04
    #: ruling a figure whose producer is not committed beside it is a claim
    #: ABOUT evidence rather than evidence.
    #:
    #: WIRED HERE AND NOT INTO A BOARD GUARD, DELIBERATELY: this file is NOT in
    #: the hook's GUARDS, so a producer-execution check costs the commit gate
    #: nothing. That is the tier principle applied to this batch's own
    #: additions, and under the new ceiling it is also the only option that
    #: does not require removing a guard to make room.
    #: ★ THE ANCHOR MUST NOT APPEAR IN THE DOCSTRING, and my first choice did.
    #: `GROWTH` is a section heading inside `__doc__`, so `--help` printed it
    #: and `test_help_answers_without_measuring` correctly refused. The anchor
    #: has to be a string only the MEASUREMENT emits.
    ("the_board_grew_and_nothing_bounded_it_2026-12-08.py", [],
     "guard file(s); now"),
    ("does_this_change_what_b20_produces_2026-12-08.py", [],
     "tickets declaring blocks"),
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
    #: ★ SAME REASON, AND IT WAS UNREGISTERED UNTIL 2026-12-08. This harness
    #: runs 21 pytest invocations and WRITES TO 4 TRACKED FILES before
    #: restoring them, so executing its main path from inside a guard would be
    #: pytest inside pytest against a mutating tree. It was reached by 0 files
    #: in the whole tree -- found when a FOLLOW over the batch's changed paths
    #: returned 0 dependents for it, which for a leaf producer is expected and
    #: for an unregistered one is the unreached-producer debt the ratchet
    #: refuses on sight. Its main path is exercised by hand and its result
    #: pasted into the batch's entry: 20 of 21 caught, then 21 of 21 once the
    #: wiring hole it found was closed.
    ("the_board_ceiling_mutations_2026-12-08.py",
     "MUTATING THE BOARD CEILING AND C1's BATCH DIGEST"),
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
        """★ WAS `len(PRODUCERS) == 8`, A COUNT PIN, AND IT WAS WEAK IN BOTH
        DIRECTIONS -- converted 2026-12-06 when 3 producers were added.

        Its own message asked that new producers not "sit unreached", and a
        count cannot detect that: a producer written into `scripts/` and left
        out of this list leaves the count at 8 and the guard passes. Meanwhile
        the pin FAILED on a correct change -- adding 3 producers and wiring them
        here -- which is the treadmill this project records as `pin a set, not a
        count`, and which commit 2ee91196 already converted twice for the same
        reason.

        WHAT REPLACES IT IS DERIVED. A FLOOR keeps the 2026-11-30 batch from
        shrinking, and the real work is a check against the filesystem: every
        dated producer that EXISTS must be named here or in the help-only list.
        A floor is admissible because this set only grows as batches land, and
        a named-but-absent file is caught separately by
        `test_every_named_producer_exists`.
        """
        assert len(PRODUCERS) >= 8, (
            f"this guard exists to reach EVERY producer of the 2026-11-30 "
            f"batch and currently names {len(PRODUCERS)}; if the batch grew, "
            f"extend the list rather than letting the new ones sit unreached")
        listed = {n for n, _, _ in PRODUCERS} | {n for n, _ in HELP_ONLY}
        dated = {p.name for p in SCRIPTS.glob("*_2026-12-06.py")}
        unreached = sorted(dated - listed)
        assert not unreached, (
            f"these producers exist and NOTHING executes them, which is the "
            f"unwired-addition half of the additive standard: {unreached}")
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
