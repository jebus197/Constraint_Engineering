"""A partial chunked suite run must never be recordable as a full suite.

★ THE DEFECT, CONFIRMED BY EXECUTION BEFORE EITHER HALF WAS WRITTEN, 2026-11-30.
`scripts/chunked_suite_2026-11-30.py` splits 996 test files into 83 pytest
processes and ends with a summed, pytest-shaped tail. `suite_record.parse()`
takes the LAST duration-and-token line, so that tail records correctly for a
COMPLETE run -- and equally correctly for a PARTIAL one. A run of chunks 80 to
83 under `CDSFL_CHUNK_ONLY` emitted `48 passed in 45.00s`, which parsed as
failed=0 and derived exit code 0: **48 tests of about 18,400, recorded as a
GREEN FULL SUITE**. The runner already printed `★ PARTIAL RUN ... must never be
recorded as one`, and the recorder could not see it -- the warning was prose
addressed to a human while the machine recorded the opposite.

★ WHY IT MATTERS MORE THAN ITS SIZE. `bench/reference_runner_v3.py`'s preflight
REFUSES an experiment whose last full-suite record is not green, and its only
override is `RUNNER_SUITE_UNCHECKED=1`, which is forbidden in this project. The
record is therefore the single gate between a partly-verified harness and a run
whose result must be discarded. Re-running only the failing chunks is the whole
POINT of chunking, so this route sits on the ordinary path, not an exotic one.
The arm's own config says it: *"a run on a broken harness yields a result that
must be discarded."*

★ 2 HALVES, AND THIS FILE MEASURES THE COMPOSITION RATHER THAN ASSERTING IT.
Per `composability-requires-a-measurement`, a composed fix may be recommended
only with a committed measurement showing it dominates either part alone on a
NAMED property. The named property here is:

    a partial chunked run cannot be recorded as a full suite even if exactly
    one of the two halves is reverted

`TestEitherHalfAloneStillRefuses` reverts each half in turn, against the same
log text, and shows the other still refuses. That is the measurement; it is not
a claim that the halves are redundant, because they cover different producers:
the producer-side half protects any recorder, and the recorder-side half
protects against any producer that sets the sentinel.

★ WHAT THIS FILE DOES NOT CLAIM. It does not claim the recorder is safe against
a partial log from some OTHER source -- a `-k` filtered run, a `--lf` re-run, a
hand-truncated tail. None of those sets the sentinel, and none is defended.
That boundary is stated rather than hidden (`p-pass-partial-falsifiability`),
and it is the honest reason this is a 2-file fix and not a general one.
"""
from __future__ import annotations

import ast
import hashlib
import importlib.util
import os
import pathlib
import re
import subprocess
import json
import sys

import pytest

from _drive_the_runner import GREEN, SAME_FILES, drive, needs_vm_stat

REPO = pathlib.Path(__file__).resolve().parent.parent.parent
RECORDER = REPO / "scripts" / "suite_record.py"
RUNNER = REPO / "scripts" / "chunked_suite_2026-11-30.py"


def _load(path: pathlib.Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    saved = sys.argv[:]
    sys.argv = [name]
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.argv = saved
    return mod


#: ★ THE LIVE RECORD'S BYTES, CAPTURED AT IMPORT, so a test can prove nothing
#: here touched it. `None` when the file does not exist yet.
LIVE_RECORD = REPO / "resources" / "suite_record.json"
_LIVE_DIGEST_AT_IMPORT = (
    hashlib.sha256(LIVE_RECORD.read_bytes()).hexdigest()
    if LIVE_RECORD.is_file() else None)


@pytest.fixture(scope="module")
def sr():
    assert RECORDER.is_file(), f"{RECORDER} is cited here and does not exist"
    return _load(RECORDER, "suite_record_under_test")


@pytest.fixture(scope="module")
def runner():
    """MODULE-scoped deliberately: 3 classes need the producer, and a
    class-scoped copy left `TestEitherHalfAloneStillRefuses` unable to see it,
    which pytest reported as a missing fixture rather than as a pass."""
    assert RUNNER.is_file(), f"{RUNNER} is cited here and does not exist"
    return _load(RUNNER, "chunked_producer_under_test")


@pytest.fixture(autouse=True)
def _the_live_record_is_unreachable(sr, tmp_path, monkeypatch):
    """★ NO TEST IN THIS FILE MAY REACH `resources/suite_record.json`.

    THIS HAPPENED. On 2026-11-30, within the hour this fix was written, running
    the mutation harness left the LIVE record reading `exit_code: 0, passed: 48`
    at HEAD -- the exact false green this file exists to prevent, written by the
    tests for the prevention. The cause: 3 of 7 `record()` call sites relied on
    `pytest.raises(SystemExit)` to stop before the write, so under a mutation
    that removes the refusal, `record()` ran to completion and wrote
    `RECORD.write_text(...)` against the real path. A test that only writes the
    live file WHEN IT FAILS is the worst possible shape, because the failure
    report and the damage arrive together.

    AUTOUSE RATHER THAN PER-TEST, deliberately. The per-test repair is to add a
    `monkeypatch` line to each of the 3; that leaves the 4th future test to
    forget it. Redirecting for the whole module makes the live path unreachable
    by construction -- `wire the checker into the sequence, not into a rule`.
    `TestThisFileCannotTouchTheLiveRecord` then checks the redirection held.
    """
    monkeypatch.setattr(sr, "RECORD", tmp_path / "suite_record_under_test.json")


class TestThisFileCannotTouchTheLiveRecord:
    def test_the_recorder_under_test_points_somewhere_else(self, sr):
        assert sr.RECORD != LIVE_RECORD, (
            f"the module under test still writes to {LIVE_RECORD}; the autouse "
            f"redirection is not in force")
        assert REPO not in pathlib.Path(sr.RECORD).parents, (
            f"the record path {sr.RECORD} is inside the repository")

    def test_the_live_record_is_byte_identical_to_import_time(self):
        """Runs in every session of this file, so damage shows up here first."""
        if _LIVE_DIGEST_AT_IMPORT is None:
            pytest.skip("no live record existed when this module was imported")
        now = hashlib.sha256(LIVE_RECORD.read_bytes()).hexdigest()
        assert now == _LIVE_DIGEST_AT_IMPORT, (
            f"{LIVE_RECORD} changed while this file ran. A guard that writes "
            f"the gate it guards is how a 48-test false green reached the live "
            f"record on 2026-11-30.")

    def test_a_record_call_lands_in_the_redirected_path(self, sr, tmp_path):
        """EXECUTED: prove the redirection actually catches a real write."""
        log = tmp_path / "complete_probe.log"
        log.write_text("\n".join([
            sr.COMPLETE_SENTINEL,
            "7 passed in 1.00s",
        ]) + "\n")
        sr.record(log, None, True)
        assert pathlib.Path(sr.RECORD).is_file(), (
            "record() wrote nothing to the redirected path, so this fixture "
            "could be passing while the real write goes elsewhere")


#: The tail a PARTIAL run used to emit, verbatim in shape: a pytest-shaped
#: summed line and no coverage statement. Kept here so this guard cannot pass
#: vacuously -- if the recorder stops reading this as green, the test below that
#: asserts it DOES says so.
HISTORICAL_PARTIAL_TAIL = "\n".join([
    "CHUNKED SUITE RUN",
    "chunk  80/83     12.0s  peak   300.0 MiB  rc=0  12 passed in 11.50s",
    "chunk  83/83      9.0s  peak   280.0 MiB  rc=0  12 passed in  8.50s",
    "",
    "CHUNKED AGGREGATE of 4 real pytest runs:",
    "48 passed in 45.00s",
])


class TestTheHistoricalDefectIsReal:
    """ANTI-VACUITY. The shape this guard exists to refuse must still parse
    green, or the guard is defending against nothing."""

    def test_the_old_partial_tail_still_parses_as_green(self, sr):
        got = sr.parse(HISTORICAL_PARTIAL_TAIL)
        assert got, "the historical tail no longer parses at all"
        assert got["failed"] == 0 and got["passed"] == 48, (
            f"the historical partial tail parsed as {got['failed']} failed / "
            f"{got['passed']} passed; this guard's premise has moved")
        derived = 1 if (got["failed"] or got.get("errors")) else 0
        assert derived == 0, (
            "the historical partial tail no longer derives a green exit code, "
            "so the defect this file guards cannot be reproduced and the guard "
            "would pass for the wrong reason")


class TestTheSentinelHasOneDefinition:
    def test_the_recorder_defines_both_sentinels(self, sr):
        assert sr.PARTIAL_SENTINEL == "CDSFL_PARTIAL_RUN=1"
        assert sr.COMPLETE_SENTINEL == "CDSFL_PARTIAL_RUN=0"
        assert sr.PARTIAL_SENTINEL != sr.COMPLETE_SENTINEL

    def test_the_runner_imports_them_rather_than_restating_them(self, sr):
        """EXECUTED, not grepped: the runner's bound value must BE the
        recorder's, so a change to one reaches the other."""
        runner = _load(RUNNER, "chunked_under_test_partial")
        assert runner.PARTIAL_SENTINEL == sr.PARTIAL_SENTINEL, (
            f"the runner's partial sentinel is {runner.PARTIAL_SENTINEL!r} and "
            f"the recorder's is {sr.PARTIAL_SENTINEL!r}; 2 files describing one "
            f"contract differently is how each stays individually correct while "
            f"the pair is wrong")
        assert runner.COMPLETE_SENTINEL == sr.COMPLETE_SENTINEL

    def test_the_runner_does_not_spell_its_own_copy(self):
        """The literal may appear ONCE, in the fail-closed ImportError branch."""
        src = RUNNER.read_text(encoding="utf-8")
        assert src.count('"CDSFL_PARTIAL_RUN=1"') <= 1, (
            "the runner spells the sentinel literal more than once, so the "
            "import is decoration and a drift is possible again")


class TestTheRecorderRefusesADeclaredPartial:
    def test_the_predicate_reads_the_sentinel(self, sr):
        assert sr.declares_itself_partial(f"x\n{sr.PARTIAL_SENTINEL}\ny")
        assert not sr.declares_itself_partial(f"x\n{sr.COMPLETE_SENTINEL}\ny")
        assert not sr.declares_itself_partial("no sentinel at all")

    def test_record_refuses_and_names_the_reason(self, sr, tmp_path):
        log = tmp_path / "partial.log"
        log.write_text(HISTORICAL_PARTIAL_TAIL + "\n" + sr.PARTIAL_SENTINEL + "\n")
        with pytest.raises(SystemExit) as exc:
            sr.record(log, None, True)
        msg = str(exc.value)
        assert sr.PARTIAL_SENTINEL in msg, (
            f"the refusal must name the sentinel it saw, so a reader can act "
            f"on it; got {msg!r}")
        assert "REFUSING" in msg

    def test_record_refuses_BEFORE_parsing(self, sr, tmp_path):
        """A partial log with NO summary line at all must still refuse for
        being partial, not for being unparseable -- the reason a reader is
        given has to be the real one."""
        log = tmp_path / "partial_nosummary.log"
        log.write_text("CHUNKED SUITE RUN\n" + sr.PARTIAL_SENTINEL + "\n")
        with pytest.raises(SystemExit) as exc:
            sr.record(log, None, True)
        assert "REFUSING" in str(exc.value) and "partial" in str(exc.value).lower()
        assert "nothing to record" not in str(exc.value), (
            "the refusal gave the parse reason rather than the partial reason, "
            "so the check runs in the wrong order")

    def test_a_partial_log_that_would_CRASH_the_parser_still_refuses_as_partial(
            self, sr, tmp_path):
        """★ THE ORDERING HOLE, found by mutation on 2026-11-30.

        `parse()` raises SystemExit on an outcome word it does not model, and
        the chunked runner's per-chunk lines carry `peak 357.7 MiB`. So a
        partial log reaches the parser's refusal before the partial refusal
        unless the partial check runs FIRST. Both refuse, so the exit code is
        the same -- and the REASON a reader is given is wrong, which sends them
        to fix a parser that is working correctly.
        """
        log = tmp_path / "partial_with_mib.log"
        log.write_text("\n".join([
            "CHUNKED SUITE RUN",
            sr.PARTIAL_SENTINEL,
            "chunk  38/83  145.7s  peak   357.7 MiB  rc=1  9 failed, 596 passed in 144.64s",
        ]) + "\n")
        with pytest.raises(SystemExit) as exc:
            sr.record(log, None, True)
        msg = str(exc.value)
        assert sr.PARTIAL_SENTINEL in msg, (
            f"the refusal blamed something other than the partial coverage: "
            f"{msg[:200]!r}")
        assert "does not model" not in msg, (
            "the parser's unmodelled-word refusal fired first, so the partial "
            "check runs too late and the reason given is the wrong one")

    def test_a_complete_log_is_still_recorded(self, sr, tmp_path, monkeypatch):
        """THE FIX MUST NOT REFUSE EVERYTHING. A complete run still records."""
        log = tmp_path / "complete.log"
        log.write_text("\n".join([
            "CHUNKED SUITE RUN",
            sr.COMPLETE_SENTINEL,
            "CHUNKED AGGREGATE of 83 real pytest runs:",
            "18385 passed, 49 skipped in 11273.03s",
        ]) + "\n")
        monkeypatch.setattr(sr, "RECORD", tmp_path / "rec.json")
        out = sr.record(log, None, True)
        assert out["passed"] == 18385 and out["failed"] == 0
        assert out["exit_code"] == 0


class TestTheProducerBranchIsEXECUTED:
    """★ ADDED AFTER A MUTATION RUN, and it is the reason this class exists.

    `scripts/the_partial_suite_mutations_2026-11-30.py` reverted the fix 6 ways
    and the first version of this guard caught 3, missing ALL 3 producer-side
    reversions -- because every producer test asserted on log text written by
    hand here. Hand-written text is a DESCRIPTION of the runner's emit branch,
    not that branch, and both can be individually correct while disagreeing.
    These tests call `aggregate_lines` and judge its real output with the
    RECORDER'S OWN compiled patterns, imported rather than restated.
    """

    @staticmethod
    def _tail_shaped(sr, lines):
        """Lines the recorder would accept as a pytest tail. Its patterns, not
        a copy of them."""
        return [l for l in lines
                if sr.DURATION.search(l) and sr.TOKEN.search(l)]

    def test_a_partial_run_emits_NO_parseable_tail(self, runner, sr):
        lines = runner.aggregate_lines("48 passed", 45.0, 4, partial=True,
                                       only=(80, 81, 82, 83))
        shaped = self._tail_shaped(sr, lines)
        assert not shaped, (
            f"a partial run emitted {len(shaped)} line(s) the recorder reads as "
            f"a pytest tail: {shaped}. The recorder takes the LAST such line as "
            f"the suite's verdict, so this is the false green itself.")

    def test_a_partial_run_emits_the_partial_sentinel(self, runner, sr):
        lines = runner.aggregate_lines("48 passed", 45.0, 4, partial=True,
                                       only=(80, 81, 82, 83))
        assert sr.PARTIAL_SENTINEL in lines, (
            f"a partial run did not state it was partial; emitted {lines}")
        assert sr.COMPLETE_SENTINEL not in lines

    def test_a_resume_TOLD_it_is_partial_says_where_it_started(self, runner, sr):
        """★ RENAMED AND REDOCUMENTED 2026-12-06. IT WAS
        `test_a_resume_is_partial_too`, and its docstring read "`START > 1`
        leaves earlier chunks unexecuted, so it is partial." THAT SENTENCE IS
        NOW FALSE and it was the clearest statement of the defect his order
        deletes: a resume from chunk 44 leaves earlier chunks unexecuted BY
        THIS PROCESS, which says nothing about whether they were executed by an
        earlier leg at the same source state.

        EVERY ASSERTION IS PRESERVED BYTE FOR BYTE -- only the name and the
        reasoning change, because what this test actually exercises is still
        true and still worth holding: `aggregate_lines`, when TOLD a run is
        partial, must emit the sentinel, must emit no pytest-shaped tail, and
        must say where the run started so a reader knows what is missing.
        Whether a resume IS partial is now decided by `coverage_gap`, and
        `TestCoverageDecidesNotInvocationShape` below holds that half.
        """
        lines = runner.aggregate_lines("600 passed", 900.0, 40, partial=True,
                                       start=44)
        assert sr.PARTIAL_SENTINEL in lines
        assert not self._tail_shaped(sr, lines)
        assert any("44 onwards" in l for l in lines), (
            f"a resumed run must say where it started; emitted {lines}")

    def test_a_partial_run_STILL_REPORTS_ITS_COUNTS(self, runner):
        """Refusing to be recorded must not mean refusing to inform. A human
        needs the counts to choose which chunks to re-run."""
        lines = runner.aggregate_lines("9 failed, 596 passed", 144.6, 27,
                                       partial=True, only=(38,))
        assert any("9 failed, 596 passed" in l for l in lines), (
            f"the counts were suppressed along with the tail shape; {lines}")

    def test_a_complete_run_emits_EXACTLY_ONE_parseable_tail(self, runner, sr):
        lines = runner.aggregate_lines("18385 passed, 49 skipped", 11273.03, 83,
                                       partial=False)
        shaped = self._tail_shaped(sr, lines)
        assert len(shaped) == 1, (
            f"a complete run must emit exactly 1 parseable tail, or the "
            f"recorder's last-line rule picks an arbitrary one; got {shaped}")
        assert sr.COMPLETE_SENTINEL in lines

    def test_the_complete_tail_round_trips_through_the_RECORDER(self, runner, sr):
        """END TO END: the producer's own output, parsed by the live recorder."""
        lines = runner.aggregate_lines("18385 passed, 49 skipped", 11273.03, 83,
                                       partial=False)
        got = sr.parse("\n".join(lines))
        assert got["passed"] == 18385 and got["skipped"] == 49, (
            f"the recorder read the producer's real complete tail as {got}")
        assert got["failed"] == 0
        assert got["seconds"] == pytest.approx(11273.03)

    def test_the_partial_tail_does_not_round_trip(self, runner, sr):
        """The mirror of the test above, on the same function."""
        lines = runner.aggregate_lines("48 passed", 45.0, 4, partial=True,
                                       only=(80,))
        assert sr.parse("\n".join(lines)) == {}, (
            "the recorder found a summary in a partial run's output")

    @needs_vm_stat
    def test_main_uses_the_seam_rather_than_its_own_f_strings(self, sr, tmp_path,
                                                             monkeypatch):
        """A seam nothing calls is the unwired-addition half of the standard.

        ★ THE RUNNER IS RUN HERE SINCE 2026-12-24. This used to read its text, and that
        punished a correct repair on 2026-12-06: it pinned the ARGUMENT NAMES at the call,
        and went red when a stitched run began to declare SUMMED counts.

        2 legs of 1 chunk each. The 2nd must hand the seam the counts of BOTH, and must
        not call itself partial because it started at chunk 2: coverage is complete. That
        is his order of 2026-12-06. And whatever else the runner prints, nothing outside
        the seam can be read as a result.
        """
        asked = []

        def seam(*a, **k):
            asked.append((a, k))
            return ["THE SEAM"]

        first = drive(tmp_path, monkeypatch, only="1", aggregate_lines=seam)
        last = drive(tmp_path, monkeypatch, start="2", aggregate_lines=seam)
        (_, one), (counts, two) = [(a, k["partial"]) for a, k in asked]
        assert (one, two, counts[0]) == (True, False, "8 passed")
        for ran in (first, last):
            assert ran.out.splitlines().count("THE SEAM") == 1
            assert "AGGREGATE" not in ran.out
            with pytest.raises(SystemExit):
                sr.parse(ran.out)


class TestEitherHalfAloneStillRefuses:
    """★ THE COMMITTED MEASUREMENT behind the composed fix.

    Named property: a partial chunked run cannot be recorded as a full suite
    even if exactly one of the 2 halves is reverted.
    """

    def test_producer_half_alone_refuses(self, runner, sr, tmp_path, monkeypatch):
        """★ REBUILT AFTER THE PANEL, AND THE FIRST VERSION PASSED FOR THE
        WRONG REASON.

        It wrote a log by hand containing ONLY the aggregate, then asserted
        nothing was parseable. The `cc2` seat pointed out that a real chunked
        log carries a pytest-shaped tail on EVERY per-chunk line
        (`rc=0  12 passed in 9.10s`), so the hand-written log was not the
        population the claim is about -- the third time in this session a
        synthetic probe gave a flattering answer.

        The `fable` seat then supplied the case that genuinely isolates the
        producer half, by execution: a log whose SENTINEL IS LOST -- `tail -n 1`
        keeps only the last line -- so the recorder half cannot fire at all. In
        that log the producer half is the ONLY defence, and it is decisive
        because the last line is `chunks executed: ...`, which no tail parser
        matches. With the producer half reverted the last line would be
        `48 passed in 45.00s` and the log records GREEN.

        So both seats were right about different logs, and this is the log that
        measures the composition.
        """
        monkeypatch.setattr(sr, "declares_itself_partial", lambda _t: False)
        real_tail = runner.aggregate_lines("48 passed", 45.0, 4, partial=True,
                                           only=(80, 81, 82, 83))
        #: The sentinel is dropped, exactly as `tail -n 1` would drop it.
        lost_sentinel = [l for l in real_tail if l != sr.PARTIAL_SENTINEL]
        assert sr.PARTIAL_SENTINEL not in lost_sentinel
        log = tmp_path / "producer_only.log"
        log.write_text("\n".join(lost_sentinel) + "\n")
        monkeypatch.setattr(sr, "RECORD", tmp_path / "rec.json")
        with pytest.raises(SystemExit) as exc:
            sr.record(log, None, True)
        assert "nothing to record" in str(exc.value), (
            f"with the recorder check reverted AND the sentinel lost, the "
            f"producer's non-pytest tail must leave nothing parseable; instead "
            f"it recorded. Lines were: {lost_sentinel}")

    def test_the_producer_half_is_DECISIVE_on_that_same_log(self, sr, tmp_path,
                                                            monkeypatch):
        """THE CONTROL FOR THE TEST ABOVE: revert the producer half too, on the
        same sentinel-less log, and the false green returns. Without this the
        test above could pass because the log is unparseable for some other
        reason."""
        monkeypatch.setattr(sr, "declares_itself_partial", lambda _t: False)
        log = tmp_path / "both_reverted_no_sentinel.log"
        log.write_text("\n".join([
            "CHUNKED AGGREGATE of 4 real pytest runs:",
            "48 passed in 45.00s",
        ]) + "\n")
        monkeypatch.setattr(sr, "RECORD", tmp_path / "rec.json")
        out = sr.record(log, None, True)
        assert out["exit_code"] == 0 and out["passed"] == 48, (
            "with BOTH halves reverted on a sentinel-less log the false green "
            "did not reproduce, so the test above credits the producer half "
            "for something else")


class TestAnAbortedChunkMakesTheRunPartial:
    """★ THE `fable` SEAT'S FINDING, CONFIRMED AND FIXED.

    `partial` was `bool(_ONLY) or START > 1` -- the 2 DELIBERATE ways to skip
    chunks. A run whose chunks ABORTED with no summary therefore emitted the
    COMPLETE sentinel, and `record()` derived exit code 0 from the counts it did
    have: about 16,000 passes recorded as a green full suite. The runner's own
    exit code already accounted for `aborted`, `membound` and `hung`, so 2
    surfaces described the same run differently.

    A FAILURE IS NOT PARTIAL -- a failed test is a known outcome and belongs in
    the record as red. An aborted, hung or memory-bound file has an UNKNOWN
    outcome, and that is what must never read as green.
    """

    def test_unknown_outcomes_force_the_partial_sentinel(self, runner, sr):
        lines = runner.aggregate_lines("16000 passed", 9000.0, 80,
                                       partial=True, unknown=True)
        assert sr.PARTIAL_SENTINEL in lines
        assert sr.COMPLETE_SENTINEL not in lines
        assert not [l for l in lines
                    if sr.DURATION.search(l) and sr.TOKEN.search(l)], (
            "a run with unknown outcomes emitted a parseable tail")

    def test_it_says_WHY_it_is_partial(self, runner):
        unknown = runner.aggregate_lines("16000 passed", 9000.0, 80,
                                         partial=True, unknown=True)
        selected = runner.aggregate_lines("48 passed", 45.0, 4,
                                          partial=True, only=(80,))
        assert any("UNKNOWN" in l for l in unknown), (
            "an aborted run must say its outcomes are unknown, not merely that "
            "it is partial; the 2 cases need different actions")
        assert not any("UNKNOWN" in l for l in selected), (
            "a deliberate chunk selection was reported as having unknown "
            "outcomes, which would send a reader chasing a crash that did not "
            "happen")

    @needs_vm_stat
    @pytest.mark.parametrize(("reports", "unknown"), [
        ({"rc": -9, "out": "Killed\n"}, True),
        ({"timed_out": True}, True),
        ({"breached": True}, True),
        ({"rc": 1, "out": "1 failed, 3 passed in 0.01s\n"}, False),
        ({}, False),
    ], ids=["aborted", "hung", "out of memory", "red", "green"])
    def test_main_passes_the_unknown_flag_from_the_three_lists(
            self, tmp_path, monkeypatch, reports, unknown):
        """The flag must be WIRED, not merely accepted. Each of the 3 on its own, and a red
        chunk beside them, because a failure is a KNOWN outcome."""
        told = []
        drive(tmp_path, monkeypatch, chunk=1, reports={**GREEN, **reports},
              aggregate_lines=lambda *_a, **k: told.append(k["unknown"]) or [])
        assert told == [unknown]

    def test_recorder_half_alone_refuses(self, sr, tmp_path, monkeypatch):
        """Producer half REVERTED (the old pytest-shaped tail is back);
        recorder half stands."""
        log = tmp_path / "recorder_only.log"
        log.write_text(HISTORICAL_PARTIAL_TAIL + "\n" + sr.PARTIAL_SENTINEL + "\n")
        monkeypatch.setattr(sr, "RECORD", tmp_path / "rec.json")
        with pytest.raises(SystemExit) as exc:
            sr.record(log, None, True)
        assert sr.PARTIAL_SENTINEL in str(exc.value)

    def test_BOTH_halves_reverted_records_the_false_green(self, sr, tmp_path,
                                                          monkeypatch):
        """THE CONTROL. With both halves gone the defect returns, which is what
        makes the 2 tests above measurements rather than restatements."""
        monkeypatch.setattr(sr, "declares_itself_partial", lambda _t: False)
        log = tmp_path / "both_reverted.log"
        log.write_text(HISTORICAL_PARTIAL_TAIL + "\n")
        monkeypatch.setattr(sr, "RECORD", tmp_path / "rec.json")
        out = sr.record(log, None, True)
        assert out["exit_code"] == 0 and out["passed"] == 48, (
            "with both halves reverted the false green did NOT reproduce, so "
            "the composition is being credited for something else")


class TestCoverageDecidesNotInvocationShape:
    """★ HIS ORDER, 2026-12-06, verbatim: "No we don't resume from chunk 1. That
    is clearly nonsensical! It defeats the purpose of chunking to begin with,
    which is that we shouldn't have to keep resuming the full board, or the
    suite from the start after every failed chunk."

    THE DEFECT HE NAMED. `scripts/chunked_suite_2026-11-30.py` decided
    partiality with `partial=bool(_ONLY) or START > 1`, which asks WAS THE
    INVOCATION NARROWED rather than WAS COVERAGE INCOMPLETE -- so a resume from
    chunk 21 was stamped partial even when chunks 1 to 20 had just run green,
    and `suite_record.record()` then refused it. Nothing could have answered the
    right question, because the only state persisted across legs was the FAILURE
    log: a chunk that PASSED left no trace at all.

    WHAT THESE TESTS HOLD. Every one CALLS the ledger rather than reading its
    source, because the producer and the recorder each described the contract
    correctly while disagreeing about it before -- `execute-do-not-grep`. The
    property is 2-sided and both sides are held here: a stitched run at ONE
    source state is recordable, and a stitch across DIFFERENT source states,
    an UNKNOWN outcome, a foreign population or a truncated one is NOT.
    """

    POP = "popX"
    D1 = "digest0001"
    D2 = "digest0002"

    @pytest.fixture()
    def led(self, tmp_path):
        return tmp_path / "cov.jsonl"

    def _row(self, sr, led, i, *, n=5, digest=None, unknown=False,
             counts=None, el=1.0):
        sr.append_coverage(index=i, n_chunks=n, chunk_size=6,
                           population=self.POP, digest=digest or self.D1,
                           unknown=unknown, files=[f"f{i}.py"],
                           counts=counts if counts is not None else {"passed": 10},
                           elapsed=el, path=led)

    def _gap(self, sr, led, *, n=5, digest=None, pop=None, size=6):
        return sr.coverage_gap(n_chunks=n, chunk_size=size,
                               population=pop or self.POP,
                               digest=digest or self.D1, path=led)

    def test_a_resume_with_complete_coverage_is_NOT_partial(self, sr, led):
        """★ THE FIX ITSELF. 2 legs, 1 source state, full coverage -> no gap."""
        for i in (1, 2, 3):
            self._row(sr, led, i)
        assert self._gap(sr, led), "a 3-of-5 stitch read as complete"
        for i in (4, 5):
            self._row(sr, led, i)
        assert self._gap(sr, led) == "", (
            "a stitched run covering every chunk at one source state was still "
            "refused -- this is the restart-from-chunk-1 he called nonsensical")

    def test_the_gap_names_the_missing_chunks_BY_INDEX(self, sr, led):
        """A reader has to retype these, so a count alone is not enough."""
        for i in (1, 2, 3):
            self._row(sr, led, i)
        gap = self._gap(sr, led)
        assert "4-5" in gap, (
            f"the gap did not name which chunks to re-run: {gap}")

    def test_a_source_change_between_legs_refuses_and_SAYS_SO(self, sr, led):
        """★ THE SAFETY HALF. Results from a tree that no longer exists may not
        be stitched into a record describing the tree that does."""
        for i in (1, 2, 3):
            self._row(sr, led, i, digest=self.D1)
        for i in (4, 5):
            self._row(sr, led, i, digest=self.D2)
        gap = self._gap(sr, led, digest=self.D2)
        assert gap, "a stitch across 2 source states read as complete"
        assert "DIFFERENT source state" in gap and "1-3" in gap, (
            f"the refusal did not say the source had changed, or which chunks "
            f"it invalidated: {gap}")

    def test_an_unknown_outcome_refuses_at_FULL_coverage(self, sr, led):
        """An aborted, hung or memory-bound chunk has an UNKNOWN outcome, and an
        unknown outcome is exactly what must never read as green."""
        for i in range(1, 6):
            self._row(sr, led, i, unknown=(i == 4))
        gap = self._gap(sr, led)
        assert "UNKNOWN" in gap and "4" in gap, (
            f"a chunk with an unknown outcome was counted as covered: {gap}")

    def test_a_RED_chunk_DOES_count_toward_coverage(self, sr, led):
        """★ `A FAILURE IS NOT PARTIAL` -- the producer's own words. A failed
        test is a KNOWN outcome and belongs in the record as red. Refusing on
        it would make a red suite permanently unrecordable, which is the
        OVER-refusing direction and would hide the failure rather than report
        it."""
        self._row(sr, led, 1, n=2, counts={"failed": 1, "passed": 3}, el=11.0)
        self._row(sr, led, 2, n=2, counts={"passed": 7}, el=4.0)
        assert self._gap(sr, led, n=2) == "", (
            "a failing chunk blocked the record, so a red suite could never be "
            "recorded as red")
        totals, covered, el = sr.stitched_counts(
            n_chunks=2, chunk_size=6, population=self.POP, digest=self.D1,
            path=led)
        assert totals == {"failed": 1, "passed": 10}, (
            f"the stitched tail lost the failure: {totals}")
        assert covered == 2 and el == pytest.approx(15.0)

    def test_a_chunk_rerun_at_one_digest_is_counted_ONCE(self, sr, led):
        """★ THE LEDGER IS APPEND-ONLY BY DESIGN, so without this a chunk
        double-checked at the same source state would double its passes and the
        recorded total would exceed the suite's own size."""
        self._row(sr, led, 1, n=2, counts={"passed": 5})
        self._row(sr, led, 2, n=2, counts={"passed": 5})
        self._row(sr, led, 1, n=2, counts={"passed": 5})
        totals, covered, _ = sr.stitched_counts(
            n_chunks=2, chunk_size=6, population=self.POP, digest=self.D1,
            path=led)
        assert totals == {"passed": 10} and covered == 2, (
            f"a re-run chunk was counted twice: {totals}, covered {covered}")

    def test_the_stitch_uses_the_SAME_row_the_gap_does(self, sr, led):
        """★ THE z3 WITNESS, REPLAYED AGAINST THE LIVE CODE.

        The ledger is APPEND-ONLY, so one chunk may hold several rows at one
        source digest. `coverage_gap` selects with a dict comprehension, so the
        LAST row wins there; `stitched_counts` first skipped `if idx in seen`,
        so the FIRST row won there. 2 selectors over the same rows, disagreeing,
        and the record would have been declared COMPLETE while its counts came
        from SUPERSEDED rows.

        FOUND BY READING THE FIX, NOT BY A FAILING TEST, and confirmed on 2
        tools: z3 returns sat with this exact witness (gap_total 3 against
        stitch_total 5) and an exhaustive enumeration over the identical domain
        finds 815 of 1296 gap-empty states disagreeing = 0.628858. Producer:
        `scripts/the_two_row_selectors_disagree_2026-12-06.py`.
        """
        for idx, n in ((1, 2), (1, 1), (2, 3), (2, 2)):
            sr.append_coverage(index=idx, n_chunks=2, chunk_size=6,
                               population=self.POP, digest=self.D1,
                               unknown=False, files=[], counts={"passed": n},
                               elapsed=float(n), path=led)
        assert self._gap(sr, led, n=2) == ""
        tot, cov, el = sr.stitched_counts(
            n_chunks=2, chunk_size=6, population=self.POP, digest=self.D1,
            path=led)
        assert tot == {"passed": 3}, (
            f"the stitch reported {tot} where the gap's own selection totals 3. "
            f"The 2 functions are selecting different rows, so the record is "
            f"complete but its counts are superseded.")
        assert el == pytest.approx(3.0), (
            f"the duration came from different rows than the counts: {el}")
        assert cov == 2

    def test_a_rerun_SUPERSEDES_an_aborted_attempt(self, sr, led):
        """★ THE CASE HIS ORDER EXISTS TO SERVE, and the one a first-row
        selector silently breaks.

        Chunk 1 aborts, so it reports no counts. It is re-run alone and passes
        9. Selecting the FIRST row would keep the aborted attempt for ever: the
        gap would say COMPLETE, because its own selector sees the clean re-run,
        while the record lost all 9 passes. That is a complete record of a suite
        smaller than the suite.
        """
        sr.append_coverage(index=1, n_chunks=2, chunk_size=6,
                           population=self.POP, digest=self.D1, unknown=True,
                           files=["a.py"], counts={}, elapsed=30.0, path=led)
        sr.append_coverage(index=1, n_chunks=2, chunk_size=6,
                           population=self.POP, digest=self.D1, unknown=False,
                           files=["a.py"], counts={"passed": 9}, elapsed=5.0,
                           path=led)
        sr.append_coverage(index=2, n_chunks=2, chunk_size=6,
                           population=self.POP, digest=self.D1, unknown=False,
                           files=["b.py"], counts={"passed": 4}, elapsed=2.0,
                           path=led)
        assert self._gap(sr, led, n=2) == "", (
            "a chunk re-run clean after an abort still blocked the record, so "
            "an abort would be permanent")
        tot, cov, el = sr.stitched_counts(
            n_chunks=2, chunk_size=6, population=self.POP, digest=self.D1,
            path=led)
        assert tot == {"passed": 13}, (
            f"the re-run did not supersede the aborted attempt: {tot}. The "
            f"record would be COMPLETE and short by the whole chunk.")
        assert el == pytest.approx(7.0), (
            f"the elapsed sum kept the aborted attempt's 30.0 s: {el}")
        assert cov == 2

    def test_a_FOREIGN_population_cannot_stitch_in(self, sr, led):
        """Chunk 7 of a 169-chunk suite says nothing about chunk 7 of a
        48-chunk board, and the 2 are run by the same script."""
        for i in range(1, 6):
            self._row(sr, led, i)
        assert self._gap(sr, led, pop="someOtherPopulation"), (
            "one population's coverage satisfied another's")

    def test_a_DIFFERENT_chunk_size_cannot_stitch_in(self, sr, led):
        """The same files at a different chunk size are different chunks, so
        index 3 of 6 and index 3 of 8 are not the same subject."""
        for i in range(1, 6):
            self._row(sr, led, i)
        assert self._gap(sr, led, size=8), (
            "coverage at chunk size 6 satisfied a run at chunk size 8")

    def test_a_CORRUPT_or_ABSENT_ledger_fails_CLOSED(self, sr, tmp_path):
        """The one error this mechanism may not make is declaring a partly
        verified harness green, so an unreadable ledger means NO coverage."""
        missing = tmp_path / "nope.jsonl"
        assert self._gap(sr, missing), "an absent ledger read as complete"
        bad = tmp_path / "bad.jsonl"
        bad.write_text("{not json\n[]\nnull\n", encoding="utf-8")
        assert self._gap(sr, bad), "a corrupt ledger read as complete"
        assert sr.read_coverage(bad) == [], (
            "unparsable lines were admitted as coverage rows")

    def test_the_ledger_is_kept_where_the_digest_CANNOT_SEE_IT(self, sr, monkeypatch):
        """★ NOT TIDINESS. A ledger git can see dirties the very tree the NEXT chunk
        digests -- so chunk 2 would disagree with chunk 1 about the source state and no
        stitch could ever complete. The mechanism would destroy itself. It was kept
        outside the project for that until 2026-12-23; that folder is emptied by a
        restart, so a power cut lost the place of a run of hours."""
        monkeypatch.delenv("CDSFL_CHUNK_LOGDIR", raising=False)
        p = sr.ledger_path()
        assert p.relative_to(REPO).as_posix().startswith(sr.SOURCE_EXCLUDE), p
        assert subprocess.run(["git", "check-ignore", "-q", str(p)],
                              cwd=REPO).returncode == 0, f"git can see {p}"

    def test_the_digest_is_STABLE_when_nothing_changes(self, tmp_path):
        """A digest that moved on its own would refuse every stitch.

        ★ MOVED OFF THE LIVE TREE 2026-12-06, BECAUSE I MADE IT FLAKY IN THE
        SAME BATCH. It called the real `source_digest` twice against this
        repository, and the digest now also covers the founder's out-of-tree
        persistent-memory folder -- so a memory file written between the 2 calls
        fails it. Across a 4.74 h sweep that is a flake, and a flaky guard is
        worse than no guard: it teaches the reader to discount a red. A scratch
        repository nobody else writes to makes the property deterministic
        without weakening it.
        """
        sr, _repo, _git, _outside = _scratch_repo(tmp_path)
        assert sr.source_digest() == sr.source_digest()

    def test_the_exclusion_list_matches_the_panels_by_IMPORTING_both(self, sr):
        """★ 2 COPIES OF 1 LIST, ASSERTED EQUAL BY EXECUTION. The panel
        dispatcher's `batch_source_digest` excludes the same generated paths for
        the same reason. Comparing the imported tuples rather than reading
        either file is the only form that catches them disagreeing, since each
        file's own copy is individually correct."""
        #: `_load` takes (path, name), not (name, path). Getting that backwards
        #: gave `spec = None` and an AttributeError that looked like a defect in
        #: the panel module -- it was an unread signature.
        panel = _load(REPO / "bench" / "confer_maths_panel_2026-09-05.py",
                      "panel_for_exclude")
        #: ★ THIS ASSERTED EQUALITY UNTIL 2026-12-06 AND IT WAS THE WRONG
        #: INVARIANT -- it is what stopped seat `cc2` delivering its own fix.
        #: The 2 lists exist for DIFFERENT reasons: the panel's stops a BRIEF
        #: being refused by its own logging, the suite's stops a STITCH being
        #: refused by a run's own output. `bench/logs/` belongs in the first and
        #: not the second, because `.gitignore` already hides the bulk there
        #: while deliberately leaving the guard-walked reports VISIBLE.
        extra = set(sr.SOURCE_EXCLUDE) - set(panel._BATCH_EXCLUDE)
        assert not extra, (
            f"the suite excludes {sorted(extra)}, which the panel does not. "
            f"Adding to an exclusion list is a LOOSENING -- it makes the "
            f"digest blind to something -- so it needs its own reason here.")
        assert "bench/logs/" in panel._BATCH_EXCLUDE, (
            "the panel no longer excludes bench/logs/, so the documented "
            "difference between the 2 lists is gone and this test describes a "
            "relationship that no longer exists")
        assert "bench/logs/" not in sr.SOURCE_EXCLUDE, (
            "bench/logs/ is excluded from the SUITE digest again. git SEES the "
            "guard-walked *report*.json files under it -- .gitignore negates "
            "the ignore at lines 50, 51, 58 and 59 -- and "
            "test_a_declared_mode_is_reconciled_2026-10-18.py rglobs them, so "
            "excluding the prefix makes a stitch blind to a change in that "
            "guard's own population")


class TestTheStitchIsEXECUTED:
    """★ THE BEHAVIOURAL HALF, AND NO STRUCTURAL TEST CAN REPLACE IT.

    An AST check can see that `main()` CALLS `stitched_counts`. It cannot see
    the result being computed and then DISCARDED, which is the mutation that
    re-opens the exact false green this whole file exists to stop: a final leg
    of 2 chunks emitting its own pytest-shaped tail for the recorder to read as
    a full suite. Only running it twice can tell.

    IT ASSERTS A RELATIONSHIP, NOT LITERALS. The 2 populations' test counts
    change whenever either file does, so the assertion is
    `declared == leg1 + leg2`, which stays true as those counts move and is
    false both when the stitch is discarded (declared == leg2) and when a row
    is double-counted (declared > leg1 + leg2).

    BOUNDED, per `test_every_subprocess_launch_in_the_nested_tests_is_bounded`.
    """

    POP_FILES = ("bench/tests/test_build_experiment_tools.py",
                 "bench/tests/test_nested_suite_launches_are_bounded_2026-10-28.py")

    def _leg(self, which: int, tmp_path: pathlib.Path) -> str:
        listing = tmp_path / "pop.txt"
        listing.write_text("\n".join(self.POP_FILES) + "\n", encoding="utf-8")
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("CDSFL_CHUNK")}
        env.update({"CDSFL_CHUNK": "1", "CDSFL_CHUNK_ONLY": str(which),
                    "CDSFL_CHUNK_FILES": str(listing),
                    "CDSFL_CHUNK_LOGDIR": str(tmp_path)})
        r = subprocess.run([sys.executable, str(RUNNER)], cwd=str(REPO),
                           env=env, capture_output=True, text=True,
                           timeout=600)
        return r.stdout + r.stderr

    @staticmethod
    def _chunk_passed(out: str) -> int:
        """The `chunk N/2 ... X passed in Ys` line this leg printed."""
        m = re.search(r"^chunk\s+\d+/\d+\s.*?(\d+) passed", out, re.M)
        assert m, f"no per-chunk line in the leg's output:\n{out[-1500:]}"
        return int(m.group(1))

    @staticmethod
    def _declared(out: str) -> int:
        """The count in the AGGREGATE tail, which is what the recorder parses."""
        m = re.search(r"^(\d+) passed in [\d.]+s$", out, re.M)
        return int(m.group(1)) if m else -1

    def test_a_RED_chunk_still_stitches_and_records_as_RED(self, tmp_path):
        """★ THE OVER-REFUSAL CHECK ON THE EXIT-CODE FIX. Consulting `rc` could
        have traded a false green for a permanent refusal: an ordinary red chunk
        exits 1, and if that read as UNKNOWN no red suite could ever be
        recorded -- which HIDES the failure instead of reporting it. Driven end
        to end rather than reasoned about."""
        import json as _json
        listing = tmp_path / "redpop.txt"
        red = tmp_path / "test_zz_red.py"
        green = tmp_path / "test_zz_green.py"
        red.write_text("def test_p(): assert True\n"
                       "def test_f(): assert False\n", encoding="utf-8")
        green.write_text("def test_g(): assert True\n", encoding="utf-8")
        listing.write_text(f"{red}\n{green}\n", encoding="utf-8")
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("CDSFL_CHUNK")}
        env.update({"CDSFL_CHUNK": "1", "CDSFL_CHUNK_FILES": str(listing),
                    "CDSFL_CHUNK_LOGDIR": str(tmp_path)})
        out = ""
        for which in ("1", "2"):
            env["CDSFL_CHUNK_ONLY"] = which
            r = subprocess.run([sys.executable, str(RUNNER)], cwd=str(REPO),
                               env=env, capture_output=True, text=True,
                               timeout=600)
            out = r.stdout + r.stderr
        assert "CDSFL_PARTIAL_RUN=0" in out, (
            f"a sweep whose chunks were a known RED and a known green was "
            f"refused, so consulting the exit code traded a false green for a "
            f"permanent refusal:\n{out[-1400:]}")
        rows = [_json.loads(l) for l in
                (tmp_path / "suite_chunked_coverage.jsonl")
                .read_text(encoding="utf-8").splitlines() if l.strip()]
        assert not any(r["unknown"] for r in rows), (
            f"a chunk with a plain failing test was marked unknown: {rows}")

    def test_two_legs_at_one_source_state_stitch_into_one_record(self, tmp_path):
        first = self._leg(1, tmp_path)
        assert "CDSFL_PARTIAL_RUN=1" in first, (
            f"leg 1 of 2 declared itself complete:\n{first[-1200:]}")
        assert self._declared(first) == -1, (
            "a partial leg emitted a pytest-shaped tail the recorder would read")
        p1 = self._chunk_passed(first)

        second = self._leg(2, tmp_path)
        assert "CDSFL_PARTIAL_RUN=0" in second, (
            "2 legs covered every chunk at one source state and the run was "
            "STILL refused. That is the restart-from-chunk-1 he called "
            f"nonsensical:\n{second[-1800:]}")
        p2 = self._chunk_passed(second)
        declared = self._declared(second)
        assert declared == p1 + p2, (
            f"the complete tail declared {declared} passed, but the 2 legs ran "
            f"{p1} and {p2} = {p1 + p2}. A stitched run must declare the SUMMED "
            f"counts: declaring only the final leg's is the 2026-11-30 false "
            f"green, and declaring more is a double-counted row.")


class TestTheUnknownOutcomeSeam:
    """★ THE 1 HOLE THE MUTATION HARNESS FOUND, 2026-12-06, AND IT WAS THE ONE
    THAT MATTERED.

    `scripts/the_partial_suite_mutations_2026-11-30.py` reported 18 of 20
    mutations caught and 1 hole: replacing the per-chunk unknown derivation with
    a bare `False` was noticed by NO test. An aborted chunk counting as covered
    is the 2026-11-30 defect verbatim -- about 16,000 passes recorded as a green
    full suite -- so a hole there is the worst available place for one.

    IT COULD NOT BE CLOSED WITHOUT A NAME. The derivation was an inline
    expression, and a structural guard has nothing to assert against an
    expression; only behaviour could catch it, and behaviour here needs a chunk
    that genuinely aborts. Extracting `unknown_outcome` gives the call site a
    name, so both halves are reachable: these tests CALL the function, and the
    structural test below requires the call site to use it.
    """

    def test_an_unchanged_snapshot_is_a_KNOWN_outcome(self, runner):
        """A chunk that passed or FAILED touched none of the 3 lists. A failure
        is a known outcome and must not block the record."""
        assert runner.unknown_outcome((0, 0, 0), (0, 0, 0)) is False
        assert runner.unknown_outcome((2, 1, 3), (2, 1, 3)) is False

    def test_each_of_the_3_lists_ALONE_makes_it_unknown(self, runner):
        """An abort, a hang and a memory bound are 3 different faults with the
        same consequence: nobody knows what those tests would have done."""
        assert runner.unknown_outcome((0, 0, 0), (1, 0, 0)) is True, "aborted"
        assert runner.unknown_outcome((0, 0, 0), (0, 1, 0)) is True, "hung"
        assert runner.unknown_outcome((0, 0, 0), (0, 0, 1)) is True, "membound"

    def test_it_compares_the_SNAPSHOT_not_truthiness(self, runner):
        """★ THE SUBTLE HALF. The 3 lists are CUMULATIVE across a leg, so a
        truthiness test would mark every chunk after the first abort as unknown
        and make a stitch permanently unreachable once anything aborted."""
        assert runner.unknown_outcome((5, 0, 0), (5, 0, 0)) is False, (
            "a chunk was called unknown because an EARLIER chunk aborted, so "
            "one abort would poison every later chunk's coverage")

    @needs_vm_stat
    def test_the_call_site_USES_the_seam(self, sr, tmp_path, monkeypatch):
        """What the runner WRITES DOWN for each chunk, over a sweep that does not pause:
        the 1st aborts and the 2nd is green. A constant at the call would give both the
        same answer, and so would a test for truth on lists that only grow."""
        reports = iter([{**GREEN, "rc": -9, "out": "Killed\n"}, GREEN])
        monkeypatch.setenv("CDSFL_SWEEP_OK", "1")
        ran = drive(tmp_path, monkeypatch, stop="0", reports=lambda _g: next(reports))
        rows = [json.loads(r) for r in
                (tmp_path / sr.LEDGER_NAME).read_text(encoding="utf-8").splitlines()]
        assert [(r["index"], r["unknown"]) for r in rows] == [(1, True), (2, False)]
        assert "NOT RECORDABLE" in ran.out and ran.rc == 1


def _scratch_repo(tmp_path):
    """A real git repository, with the module's REPO and out-of-tree inputs
    pointed at it.

    ★ THIS REPLACES 2 MONKEYPATCHED DOUBLES, AND THE REASON IS THE WHOLE LESSON
    OF 2026-12-06. Those tests replaced `sr._git` with a lambda that returned
    canned porcelain WITHOUT the leading space a real `git status --porcelain`
    puts on an unstaged-only change, and tested exclusion with '?? ' only --
    the 1 status prefix that has no leading space and is therefore the 1 prefix
    immune to the defect. So the fixtures confirmed their own format assumption
    while a CONFIRMED false green sat in the code: the real `_git` stripped the
    output, `line[3:]` chopped 1 character too many off the first path, and that
    file's content was never hashed. Measured on the live tree, the blind path
    was THIS GUARD FILE.

    AND THE SIBLING PASSED VACUOUSLY. When `source_digest` stopped calling
    `_git` at all, one of the 2 doubles failed loudly and the other kept
    passing, patching a function nothing called. A test that cannot fail is not
    a test -- so both are gone, and what replaces them drives the real code
    against a real repository.

    The out-of-tree inputs are repointed too, so a test neither reads the
    founder's 410 persistent-memory files nor depends on them.
    """
    import subprocess as _sp
    repo = tmp_path / "scratch"
    repo.mkdir()

    def git(*a):
        r = _sp.run(["git", *a], cwd=repo, capture_output=True, text=True)
        assert r.returncode == 0, (a, r.stderr)
        return r.stdout

    git("init", "-q")
    git("config", "user.email", "t@t")
    git("config", "user.name", "t")
    (repo / "bench" / "logs").mkdir(parents=True)
    for n in ("aaa_first.py", "zzz_last.py", "with space.py", "to_rename.py"):
        (repo / n).write_text("x = 1\n", encoding="utf-8")
    (repo / "bench" / "logs" / "gen.json").write_text("{}\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-qm", "base")

    mod = _load(RECORDER, "sr_scratch")
    mod.REPO = repo
    outside = tmp_path / "outside"
    outside.mkdir()
    mod.OUT_OF_TREE_INPUTS = (outside,)
    return mod, repo, git, outside


class TestTheDigestSeesWhatAGuardSees:
    """★ EVERY CASE HERE WAS A CONFIRMED FALSE GREEN ON 2026-12-06, found by an
    isolated adversarial pass in a context that had not seen the author's
    reasoning. 48 tests had passed over the defective code.

    The root cause was 1 line: `_git` returned `.stdout.strip()`, and
    `git status --porcelain` puts a SPACE in the first status column for an
    unstaged-only change. So the first line of ' M path' lost its leading space,
    `line[3:]` chopped 1 character too many, the resulting path resolved to
    nothing, and the file hashed as ABSENT -- its content never read. 5 further
    defects rode on the same naive parse.

    EVERY TEST DRIVES THE REAL `source_digest` AGAINST A REAL REPOSITORY. The
    doubles that hid this are deleted, not repaired.
    """

    def test_an_unstaged_edit_to_the_FIRST_path_moves_the_digest(self, tmp_path):
        """★ THE DEFECT ITSELF. `aaa_first.py` sorts first, so it is the path
        whose leading space the strip ate."""
        sr, repo, _git, _ = _scratch_repo(tmp_path)
        base = sr.source_digest()
        (repo / "aaa_first.py").write_text("x = 2\n", encoding="utf-8")
        once = sr.source_digest()
        assert once != base, (
            "an unstaged edit to the alphabetically first path did not move the "
            "digest, so arbitrary edits to it are invisible and a stitch spans "
            "2 different trees")
        (repo / "aaa_first.py").write_text("x = 3\n", encoding="utf-8")
        assert sr.source_digest() != once, (
            "a SECOND edit to the same path did not move it either, which is "
            "the signature of a path hashed as ABSENT rather than by content")

    def test_a_path_with_a_SPACE_is_seen(self, tmp_path):
        """The line-oriented format QUOTES such a path; `-z` does not."""
        sr, repo, _git, _ = _scratch_repo(tmp_path)
        base = sr.source_digest()
        (repo / "with space.py").write_text("y = 1\n", encoding="utf-8")
        assert sr.source_digest() != base

    def test_a_STAGED_RENAME_is_seen(self, tmp_path):
        """Porcelain reports 'R  new -> old', which resolves to no file at all,
        so the whole rename hashed as a single ABSENT row."""
        sr, repo, git, _ = _scratch_repo(tmp_path)
        base = sr.source_digest()
        git("mv", "to_rename.py", "renamed.py")
        assert sr.source_digest() != base, (
            "a staged rename did not move the digest")
        recs = sr._porcelain_records()
        assert "renamed.py" in recs and "to_rename.py" in recs, (
            f"a rename must contribute BOTH paths -- the new one and the "
            f"original -- or the digest cannot tell a rename from a plain add, "
            f"and the `-z` record holding the original would be misread as the "
            f"next status row. got {recs}")

    def test_an_UNTRACKED_DIRECTORY_does_not_hide_its_files(self, tmp_path):
        """★ porcelain collapses a new directory to 1 '?? dir/' row, so ANY
        number of files inside it were invisible. `-uall` expands it."""
        sr, repo, _git, _ = _scratch_repo(tmp_path)
        base = sr.source_digest()
        d = repo / "newdir"
        d.mkdir()
        (d / "inner.py").write_text("a = 1\n", encoding="utf-8")
        one = sr.source_digest()
        assert one != base, "a new untracked directory was invisible"
        (d / "inner2.py").write_text("b = 1\n", encoding="utf-8")
        assert sr.source_digest() != one, (
            "a SECOND file inside the untracked directory was invisible, which "
            "is the '?? dir/' collapse: 1 row for any number of files")

    def test_a_HARVESTED_seat_file_moves_the_digest(self, sr):
        """★ cc2's SECOND finding, joint round 2026-12-06, reproduced in
        isolation. `experimental_notes/seat_evidence/` was excluded wholesale,
        but it is NOT gitignored, it holds 489 `.py` files, and
        `test_a_foldback_credits_the_origin_not_the_copy_2026-11-02.py` rglobs
        `*.py` over it and asserts on their CONTENTS. A panel round HARVESTS
        seat files there, so a round between 2 legs changed that guard's
        subjects while the stitch accepted the earlier chunks as green.
        Measured: the guard's population went 489 -> 490 and the digest moved on
        NEITHER creation NOR a content edit.
        """
        probe = (sr.REPO / "experimental_notes" / "seat_evidence"
                 / "zz_guard_probe" / "zz_probe_mod.py")
        probe.parent.mkdir(parents=True, exist_ok=True)
        try:
            before = sr.source_digest()
            probe.write_text("CREDIT = 'origin'\n", encoding="utf-8")
            rel = str(probe.relative_to(sr.REPO))
            assert rel in sr._porcelain_records(), (
                f"git does not report {rel}, so the premise is wrong")
            after = sr.source_digest()
            assert after != before, (
                "a harvested seat file did not move the digest, so a panel "
                "round between legs is invisible to the stitch")
            probe.write_text("CREDIT = 'copy'\n", encoding="utf-8")
            assert sr.source_digest() != after, (
                "an EDIT to its contents did not move the digest")
        finally:
            probe.unlink(missing_ok=True)
            try:
                probe.parent.rmdir()
            except OSError:
                pass

    def test_a_guard_WALKED_log_report_moves_the_digest(self, sr):
        """★ cc2's FINDING, REPRODUCED THEN FIXED, 2026-12-06.

        DRIVEN AGAINST THE LIVE REPOSITORY ON PURPOSE: the behaviour depends on
        THIS repository's own `.gitignore` negations, which a scratch repository
        does not have, so a scratch test would confirm nothing. The probe is
        removed in a `finally`.
        """
        #: ★ THE NAME IS CHOSEN, NOT CASUAL, AND THE FIRST ONE COLLIDED.
        #: `p_report.json` matched BOTH `.gitignore`'s negation `*report*.json`
        #: (so git sees it, which this test needs) AND
        #: `test_a_declared_mode_is_reconciled_2026-10-18.py:399`'s rglob
        #: `*_report.json` (so that guard would have tried to parse this
        #: probe's `{"mode": "a"}` as a run report). A guard that plants a file
        #: another guard walks is `a guard can write to the live file it
        #: guards`, one step removed. `zz_reportprobe.json` contains "report"
        #: and does NOT end `_report.json`; checked on 3 routes -- fnmatch,
        #: PurePath.match and git itself.
        probe = (sr.REPO / "bench" / "logs" / "zz_guard_probe"
                 / "zz_reportprobe.json")
        probe.parent.mkdir(parents=True, exist_ok=True)
        try:
            before = sr.source_digest()
            probe.write_text('{"mode": "a"}\n', encoding="utf-8")
            rel = str(probe.relative_to(sr.REPO))
            assert rel in sr._porcelain_records(), (
                f"git does not report {rel}, so the premise is wrong rather "
                f"than the code: check .gitignore's negations")
            after = sr.source_digest()
            assert after != before, (
                "a guard-walked report under bench/logs did not move the "
                "digest, so a round writing one between legs is invisible to "
                "the stitch")
            probe.write_text('{"mode": "b"}\n', encoding="utf-8")
            assert sr.source_digest() != after, (
                "an EDIT to it did not move the digest, which is the signature "
                "of an excluded prefix rather than a hashed file")
        finally:
            probe.unlink(missing_ok=True)
            try:
                probe.parent.rmdir()
            except OSError:
                pass

    def test_an_EXCLUDED_prefix_is_still_excluded_when_UNSTAGED(self, tmp_path):
        """★ THE CASE THE OLD FIXTURE COULD NOT REACH. It asserted exclusion
        using '?? {prefix}something.log' only, and '?? ' is the 1 status with no
        leading space. Driven with ' M ', the strip defeated exclusion on 5 of 5
        prefixes -- so a run's own generated output moved the digest and refused
        the very stitch the exclusion list exists to permit."""
        #: ★ THE PREFIX CHANGED 2026-12-06, FROM `bench/logs/` TO `.cdsfl_tmp/`.
        #: `bench/logs/` is no longer excluded: seat `cc2` showed that git SEES
        #: the guard-walked reports under it, so excluding the prefix made the
        #: digest blind to them -- and THIS TEST was a guard pinning that
        #: defect. `.cdsfl_tmp/` is still excluded for the original reason: a
        #: run writes its own log there, so digesting it refuses every stitch.
        sr, repo, git, _ = _scratch_repo(tmp_path)
        gen = repo / ".cdsfl_tmp" / "gen.json"
        gen.parent.mkdir(parents=True, exist_ok=True)
        gen.write_text('{"a": 0}\n', encoding="utf-8")
        git("add", "-A")
        git("commit", "-qm", "track the generated file")
        base = sr.source_digest()
        gen.write_text('{"a": 1}\n', encoding="utf-8")
        assert sr.source_digest() == base, (
            "an UNSTAGED edit under an excluded prefix moved the digest")
        gen.write_text('{"a": 2}\n', encoding="utf-8")
        assert sr.source_digest() == base, (
            "a second unstaged edit under an excluded prefix moved it")

    def test_an_EMPTY_commit_moves_the_digest(self, tmp_path):
        """★ THE HEAD HALF, ISOLATED -- and the sibling below cannot isolate it.
        A normal commit also changes the working set (the file goes from
        modified to clean), so the porcelain half moves the digest even when the
        HEAD half is deleted: the mutation harness reported dropping HEAD as a
        HOLE. An EMPTY commit moves HEAD and leaves the tree byte-identical, so
        only the HEAD half can see it. That is a `git checkout` between legs,
        which is the case the HEAD half exists for.
        """
        sr, repo, git, _ = _scratch_repo(tmp_path)
        before = sr.source_digest()
        git("commit", "-q", "--allow-empty", "-m", "empty")
        assert sr.source_digest() != before, (
            "an empty commit left the digest unchanged, so HEAD is not read at "
            "all and a checkout between legs would be invisible")

    def test_rev_parse_FAILING_raises_even_when_status_succeeds(self, tmp_path):
        """★ THE HEAD EXIT CODE, ISOLATED. In a repository with NO COMMITS,
        `git rev-parse HEAD` fails while `git status --porcelain` succeeds. The
        sibling test used a directory that is not a repository at all, where
        the porcelain check raises first -- so deleting the HEAD check stayed
        GREEN and the harness reported a hole.
        """
        import subprocess as _sp
        fresh = tmp_path / "no_commits"
        fresh.mkdir()
        _sp.run(["git", "init", "-q"], cwd=fresh, check=True)
        mod = _load(RECORDER, "sr_nocommit")
        mod.REPO = fresh
        mod.OUT_OF_TREE_INPUTS = ()
        assert _sp.run(["git", "status", "--porcelain"], cwd=fresh,
                       capture_output=True).returncode == 0, "status should work"
        with pytest.raises(mod.GitUnavailable):
            mod.source_digest()

    def test_a_COMMIT_moves_the_digest(self, tmp_path):
        """HEAD alone cannot see an uncommitted fix; the working set alone
        cannot see a checkout. Both halves are required."""
        sr, repo, git, _ = _scratch_repo(tmp_path)
        (repo / "zzz_last.py").write_text("q = 9\n", encoding="utf-8")
        dirty = sr.source_digest()
        git("add", "-A")
        git("commit", "-qm", "two")
        assert sr.source_digest() != dirty, (
            "committing the same content left the digest unchanged, so a "
            "checkout between legs would be invisible")

    def test_an_OUT_OF_TREE_input_moves_the_digest(self, tmp_path):
        """★ THE AUTHOR'S OWN SUSPECTED HOLE, CONFIRMED THEN CLOSED. A live
        guard decides by counting 410 files in the founder's persistent-memory
        folder, OUTSIDE the repository, and a digest over tracked paths could
        not see one of them. That is the 2026-11-23 board failure verbatim."""
        sr, repo, _git, outside = _scratch_repo(tmp_path)
        base = sr.source_digest()
        (outside / "a_memory.md").write_text("hello\n", encoding="utf-8")
        added = sr.source_digest()
        assert added != base, (
            "a file added OUTSIDE the repository did not move the digest, so a "
            "guard that decides on that directory can change its verdict "
            "between legs while the stitch reports one source state")
        (outside / "a_memory.md").write_text("changed\n", encoding="utf-8")
        assert sr.source_digest() != added, (
            "the CONTENT of an out-of-tree input did not move the digest")

    def test_a_MISSING_out_of_tree_dir_is_distinguishable_from_an_empty_one(
            self, tmp_path):
        """An absent input must not read as an empty one, or a deleted folder
        would silently agree with a present-but-empty folder."""
        sr, repo, _git, outside = _scratch_repo(tmp_path)
        empty = sr.source_digest()
        outside.rmdir()
        assert sr.source_digest() != empty

    def test_git_FAILING_raises_rather_than_collapsing_to_a_constant(
            self, tmp_path):
        """★ FAIL CLOSED. `_git` discarded git's exit code, so a failed call
        returned "" and the digest collapsed to the sha256 of a single newline
        -- the SAME value on every machine and every tree. A sweep on an unknown
        tree would then stitch into a sweep on a known one."""
        sr, repo, _git, _ = _scratch_repo(tmp_path)
        sr.REPO = tmp_path / "not_a_repo"
        (tmp_path / "not_a_repo").mkdir()
        with pytest.raises(sr.GitUnavailable):
            sr.source_digest()

    def test_the_two_digests_AGREE_WITH_THE_PANELS_by_derived_decision(
            self, tmp_path):
        """★ THE GUARD THAT WOULD HAVE CAUGHT IT, and the one this file lacked.
        An existing test compares `SOURCE_EXCLUDE` to the panel's
        `_BATCH_EXCLUDE` as TUPLES and they were always equal -- while the
        DERIVED path sets differed on exactly 1 path, because the panel reads
        `r.stdout.splitlines()` with no strip and this module stripped. Equal
        inputs are not equal decisions. This compares the decisions."""
        sr, repo, _git, _ = _scratch_repo(tmp_path)
        (repo / "aaa_first.py").write_text("x = 2\n", encoding="utf-8")
        #: ★ THIS RETYPED THE SIBLING'S PARSE INLINE UNTIL 2026-12-06, AND BOTH
        #: FREE SEATS FOUND IT INDEPENDENTLY. It never imported
        #: `batch_source_digest`, so it compared this module against a COPY of
        #: the sibling written inside the test -- and a copy cannot regress. It
        #: also exercised the 1 case where the 2 agree. It is the "compared the
        #: tuples, not the decisions" pattern 1 step further along.
        #:
        #: AND EQUALITY IS NOT THE INVARIANT. Measured the same day, the panel's
        #: digest is blind on 4 of 5 cases this one now sees, so demanding equal
        #: DECISIONS would pin the panel's blindness here. What must hold is a
        #: RELATIONSHIP: every path the panel derives, this module derives too.
        #: The suite may see MORE; it may never see LESS.
        panel_mod = _load(REPO / "bench" / "confer_maths_panel_2026-09-05.py",
                          "panel_for_decisions")
        panel_mod._REPO = repo
        mine = set(sr._porcelain_records())
        import subprocess as _sp
        raw = _sp.run(["git", "status", "--porcelain"], cwd=repo,
                      capture_output=True, text=True).stdout
        theirs = {ln[3:].strip() for ln in raw.splitlines() if ln[3:].strip()}
        missed = sorted(theirs - mine)
        assert not missed, (
            f"the panel derives {missed} and this module does not, so the "
            f"suite digest sees LESS than the panel's and a stitch could span "
            f"a change the panel would have refused a dispatch over")
        assert all((repo / p).exists() for p in mine), (
            f"a derived path does not resolve to anything, so its content "
            f"hashes as ABSENT and its edits are invisible: "
            f"{[p for p in mine if not (repo / p).exists()]}")
        #: AND the sibling must still be IMPORTABLE and CALLABLE, or this test
        #: silently stops comparing anything at all.
        assert callable(panel_mod.batch_source_digest)


class TestTheRemainingAdversarialFindings:
    """★ THE REST OF THE 2026-12-06 ISOLATED ADVERSARIAL PASS. Each test names
    the CONFIRMED finding it closes. Ledger-level properties are driven by
    calling the functions; wiring inside `main()` is asserted STRUCTURALLY,
    because an expression with no name cannot be asserted against at all --
    which is how the per-chunk unknown derivation came to have 0 tests.
    """

    def test_an_OUT_OF_RANGE_row_cannot_inflate_the_stitched_counts(
            self, sr, tmp_path):
        """`coverage_gap` intersects against range(1, n+1) so an out-of-range
        row is invisible to it, while `stitched_counts` summed every row it
        matched. The gap said COMPLETE and the counts were inflated."""
        led = tmp_path / "range.jsonl"
        for idx in (1, 2, 0, 99, -1):
            sr.append_coverage(index=idx, n_chunks=2, chunk_size=6,
                               population="p", digest="d", unknown=False,
                               files=[], counts={"passed": 100}, elapsed=1.0,
                               path=led)
        assert sr.coverage_gap(n_chunks=2, chunk_size=6, population="p",
                               digest="d", path=led) == ""
        tot, cov, _ = sr.stitched_counts(n_chunks=2, chunk_size=6,
                                         population="p", digest="d", path=led)
        assert tot == {"passed": 200} and cov == 2, (
            f"rows outside 1..2 were counted: {tot}, covered {cov}")

    def test_the_population_digest_is_ORDER_SENSITIVE(self, sr):
        """The chunker slices `files[i:i+CHUNK]` in the order GIVEN, and
        CDSFL_CHUNK_FILES names a hand-written list that need not be sorted. A
        sorted digest made the key permutation-invariant while chunk 7 meant
        different files in each ordering."""
        assert (sr.population_digest(["b.py", "a.py"])
                != sr.population_digest(["a.py", "b.py"])), (
            "2 orderings of one file set share a population identity, so their "
            "rows stitch into each other while chunk 7 means different files")

    def test_the_population_digest_cannot_be_collided_by_a_newline(self, sr):
        """★ THE DECISIVE PAIR, AND THE FIRST VERSION OF THIS TEST COULD NOT
        REACH THE DEFECT. It compared lists of DIFFERENT LENGTHS, which a length
        prefix distinguished on its own, so reverting the NUL delimiter to a
        newline stayed GREEN -- the mutation harness reported it as a hole.
        These 2 lists hold the SAME NUMBER of paths and differ only in where the
        newline falls, so only the delimiter can tell them apart. Measured over
        155 lists of legal paths: a newline delimiter collides on 24 pairs, a
        NUL on 0. Producer
        `scripts/is_the_population_length_prefix_reachable_2026-12-06.py`.
        """
        a = sr.population_digest(["a\nb", "a"])
        b = sr.population_digest(["a", "b\na"])
        assert a != b, (
            "2 populations of equal length collide, so the delimiter can occur "
            "inside an entry -- a path may contain a newline but never a NUL")

    @needs_vm_stat
    def test_main_samples_the_digest_BEFORE_AND_AFTER_each_chunk(self, sr, tmp_path,
                                                                 monkeypatch):
        """★ CONFIRMED BY 3 OF THE 5 LENSES INDEPENDENTLY. Sampling only after
        the chunk stamped a chunk that straddled a tree edit with the POST-edit
        digest, so it agreed with every later chunk although its own tests ran
        partly against a tree that no longer existed. Here the files change while
        chunk 1 runs."""
        tree = ["before"]

        def edited_meanwhile(_group):
            tree[0] = "after"
            return GREEN

        ran = drive(tmp_path, monkeypatch, reports=edited_meanwhile,
                    current_digest=lambda: tree[0])
        row, = [json.loads(r) for r in
                (tmp_path / sr.LEDGER_NAME).read_text(encoding="utf-8").splitlines()]
        assert row["unknown"] is True, row
        assert "PAUSED AT CHUNK 1 of 2" in ran.out and "CHANGED while it ran" in ran.out
        assert ran.rc == 1

    @needs_vm_stat
    @pytest.mark.parametrize("stitched", [({}, 0, 0.0), ({"passed": 4}, 1, 0.01)],
                             ids=["nothing", "1 of 2 chunks"])
    def test_main_REQUIRES_the_stitched_counts_before_declaring_complete(
            self, sr, tmp_path, monkeypatch, stitched):
        """★ CONFIRMED BY 2 LENSES. The complete branch fell back to this leg's
        own counts whenever `stitched_counts` returned nothing, silently
        emitting a 2-chunk leg's tail as the whole suite."""
        ran = drive(tmp_path, monkeypatch, stitched_counts=lambda **_k: stitched)
        assert "The 2 ledger reads disagree" in ran.out, ran.out[-900:]
        assert sr.PARTIAL_SENTINEL in ran.out and ran.rc == 1

    @needs_vm_stat
    def test_an_UNKNOWN_source_state_reaches_the_partial_reason(self, sr, tmp_path,
                                                                monkeypatch):
        """★ THE FAIL-CLOSED REFUSAL. Git fails DURING the sweep: every chunk is green, and
        the run must still refuse, for THAT reason and not on coverage alone."""
        ran = drive(tmp_path, monkeypatch, current_digest=lambda: None)
        reason, = [ln for ln in ran.out.splitlines() if ln.startswith("PARTIAL BECAUSE")]
        assert "the source state could not be determined" in reason, reason
        assert sr.PARTIAL_SENTINEL in ran.out and ran.rc == 1

    def test_the_log_path_honours_the_log_directory(self):
        """★ OUT was a single fixed path, so a GUARD driving this runner as a
        subprocess clobbered a real sweep's log -- and the behavioural stitch
        test in this very file does exactly that."""
        import importlib
        import os as _os
        mod = _load(RUNNER, "runner_logdir_probe")
        default = mod.OUT
        assert default.name == "suite_chunked_v2.log"
        old = _os.environ.get("CDSFL_CHUNK_LOGDIR")
        _os.environ["CDSFL_CHUNK_LOGDIR"] = "/tmp/cdsfl_logdir_probe"
        try:
            moved = _load(RUNNER, "runner_logdir_probe2")
            assert str(moved.OUT).startswith("/tmp/cdsfl_logdir_probe"), (
                f"CDSFL_CHUNK_LOGDIR did not move the log path: {moved.OUT}")
        finally:
            if old is None:
                _os.environ.pop("CDSFL_CHUNK_LOGDIR", None)
            else:
                _os.environ["CDSFL_CHUNK_LOGDIR"] = old
        assert importlib  # the import is used by _load

    @needs_vm_stat
    def test_the_declared_chunk_count_is_NOT_the_peak_count(self, tmp_path, monkeypatch):
        """`len(peaks)` grows by 1 per `attempt()` call and `attempt()` recurses
        on a memory breach, so a leg that bisected 1 chunk reported having run
        more chunks than it did. Here both chunks of 2 files are split: 4 peaks."""
        told = []
        ran = drive(tmp_path, monkeypatch,
                    reports=lambda group: {**GREEN, "breached": len(group) > 1},
                    aggregate_lines=lambda _parts, _el, n, **_k: told.append(n) or [])
        assert ran.out.count("splitting to 1 file per run") == 2
        assert told == [2]


class TestTheRunnersExitCodeIsPartOfTheOutcome:
    """★ THE FREE PANEL'S BATCH FALSIFIER, seat `fable`, 2026-12-06, and the
    worst defect this mechanism has had.

    The abort test was `"(no summary" in summary or "Timeout" in res["out"]`.
    `res["rc"]` was PRINTED on the next line and read by NO decision. A test
    calling `pytest.exit()`, or a SIGINT to the child, ends the session early:
    the runner exits 2 while printing a GREEN summary, and every test after that
    point never runs. Reproduced independently before the fix was adopted -- a
    file holding a pass, a `pytest.exit` and an `assert False` prints
    `1 passed` at rc=2 -- and end to end the chunk recorded `unknown=False`, the
    stitch completed, and `record()` derived exit code 0.

    ★ 37 OF 37 MUTATIONS HAD BEEN CAUGHT WITH 0 HOLES, AND THAT WAS NEVER
    EVIDENCE OF COVERAGE. The seat's own words: a mutation harness mutates lines
    that EXIST, and this was an ABSENT line, so no mutation could reach it.

    ★ THE SEAT'S PREDICATE WAS ALSO INCOMPLETE, which is why a panel proposal is
    tested rather than adopted. It proposed `rc != 0 and red == 0`. Enumerated
    over pytest's 6 exit codes against red counts 0, 1 and 7, that disagrees
    with the truth on 10 of 18 pairs, all UNDER-refusing: a session interrupted
    AFTER a failure has red > 0, so their form calls it KNOWN although the tests
    after the interrupt never ran. The form adopted disagrees on 0 of 18.
    """

    @pytest.fixture()
    def runner(self):
        return _load(RUNNER, "runner_rc")

    def test_rc_zero_with_no_reds_is_KNOWN(self, runner):
        assert runner.chunk_outcome_is_unknown(0, 0) is False

    def test_rc_one_with_reds_is_KNOWN(self, runner):
        """An ordinary red chunk must stay a KNOWN outcome, or a red suite
        becomes permanently unrecordable and the failure is hidden rather than
        reported."""
        assert runner.chunk_outcome_is_unknown(1, 1) is False
        assert runner.chunk_outcome_is_unknown(1, 9) is False

    def test_rc_one_with_NO_reds_is_UNKNOWN(self, runner):
        """pytest returns 1 only when something failed. A summary showing no
        reds beside it means the failure is invisible to the counts, so the
        chunk's outcome is not attributable from the summary alone."""
        assert runner.chunk_outcome_is_unknown(1, 0) is True

    def test_rc_two_with_a_GREEN_summary_is_UNKNOWN(self, runner):
        """★ THE FALSIFIER'S OWN CASE. `pytest.exit()` mid-session."""
        assert runner.chunk_outcome_is_unknown(2, 0) is True

    def test_rc_two_WITH_reds_is_also_UNKNOWN(self, runner):
        """★ THE CASE THE SEAT'S PREDICATE MISSED. Interrupted after a failure:
        red > 0, so `rc != 0 and red == 0` calls it known, but the tests after
        the interrupt still never ran."""
        assert runner.chunk_outcome_is_unknown(2, 3) is True

    def test_internal_usage_and_no_tests_collected_are_UNKNOWN(self, runner):
        for rc in (3, 4, 5):
            assert runner.chunk_outcome_is_unknown(rc, 0) is True, rc
            assert runner.chunk_outcome_is_unknown(rc, 4) is True, rc

    def test_rc_zero_WITH_reds_is_a_CONTRADICTION_and_UNKNOWN(self, runner):
        """pytest returns 1 if anything failed, so a green exit beside red
        counts means the 2 surfaces disagree about the same run."""
        assert runner.chunk_outcome_is_unknown(0, 1) is True

    @needs_vm_stat
    def test_main_CONSULTS_the_exit_code(self, sr, tmp_path, monkeypatch):
        """★ UNTIL 2026-12-24 THIS TEST COULD NOT FAIL FOR ITS OWN NAME -- seat `fable`,
        joint round 2026-12-06, and reproduced. It asked whether the NAME is called inside
        `main`, so the mutant `or (chunk_outcome_is_unknown(...) and False)` kept the call,
        discarded the answer, and left it green.

        No real session isolates the exit code: over 10 constructed ones, whatever ended
        early also printed a notice or no summary. A stand-in result can: green summary, no
        notice, exit code 2.
        """
        ran = drive(tmp_path, monkeypatch, reports={**GREEN, "rc": 2})
        assert "chunks that ABORTED (no summary): [1]" in ran.out, ran.out[-900:]
        assert sr.PARTIAL_SENTINEL in ran.out and ran.rc == 1


class TestAChunkRunsUnderTheRecordedCommandsNetworkGuard:
    """★ seat `fable`'s F2, 2026-12-06, CONFIRMED and adopted.

    `suite_record.COMMAND` is `python3 -m pytest bench/tests/ -q
    --netguard-strict`, and this runner launched `pytest -q --no-header` with
    nothing equivalent. The seat probed it with a test that attempts an outbound
    call and swallows the error: as the runner invoked it, `1 passed`; under the
    recorded command, `1 passed, 1 error`. So a chunked sweep could be GREEN
    where the suite the record stands for is RED.

    THE VARIABLE IS THE EXISTING ROUTE, CHECKED IN THE SOURCE rather than taken
    on the seat's word: `bench/tests/conftest.py` computes
    `_STRICT = os.environ.get("CDSFL_NETGUARD_STRICT") == "1" or
    "--netguard-strict" in sys.argv`. The variable is used rather than the flag
    because the flag exits 4 on a `CDSFL_CHUNK_FILES` population outside
    `bench/tests/`, which the board's own handoff uses.
    """

    def test_the_child_env_sets_the_strict_guard(self):
        runner = _load(RUNNER, "runner_env")
        env = runner.child_env()
        assert env.get("CDSFL_NETGUARD_STRICT") == "1", (
            f"the child environment does not enable the strict network guard, "
            f"so a chunk runs weaker than the command the record declares: "
            f"{env.get('CDSFL_NETGUARD_STRICT')!r}")

    def test_the_child_env_PRESERVES_the_rest_of_the_environment(self):
        """It must not be a bare dict: the child needs PATH, HOME and the
        offline-cache variables conftest sets, or every chunk fails for an
        unrelated reason."""
        import os as _os
        runner = _load(RUNNER, "runner_env2")
        env = runner.child_env()
        for k in ("PATH", "HOME"):
            if k in _os.environ:
                assert env.get(k) == _os.environ[k], f"{k} was dropped"
        assert len(env) >= len(_os.environ), (
            "the child environment is smaller than the parent's, so something "
            "was dropped rather than added")

    def test_the_variable_conftest_READS_is_the_one_we_SET(self):
        """★ EXECUTED AGAINST conftest's OWN EXPRESSION, not against a
        remembered name. A fix that sets a variable nothing reads is worse than
        no fix, because it looks like a fix."""
        conf = (REPO / "bench" / "tests" / "conftest.py").read_text(
            encoding="utf-8")
        runner = _load(RUNNER, "runner_env3")
        var = next(k for k in runner.child_env()
                   if k.startswith("CDSFL_NETGUARD"))
        assert f'os.environ.get("{var}") == "1"' in conf, (
            f"conftest does not read {var}, so setting it changes nothing")

    def test_run_files_PASSES_the_env_to_the_child(self, tmp_path):
        """1 real chunk of 1 file, which passes only if it finds the guard switched on."""
        probe = tmp_path / "test_zz_guard.py"
        probe.write_text("import os\n\n\ndef test_it_is_on():\n"
                         "    assert os.environ['CDSFL_NETGUARD_STRICT'] == '1'\n",
                         encoding="utf-8")
        ran = _load(RUNNER, "runner_env4").run_files([str(probe)], 4096.0, 120.0)
        assert ran["rc"] == 0 and "1 passed" in ran["out"], ran["out"][-900:]



class TestAnEarlyEndedSessionCannotBeRecorded:
    """★ THE JOINT ROUND'S FINDING, AND IT REFUTED MY OWN FIX. Both free seats,
    independently, by the same route, 2026-12-06.

    `pytest.exit()` takes a `returncode`, so the exit code is CALLER-CHOSEN and
    is NOT pytest's verdict on whether the session completed. A file holding a
    pass, `pytest.exit("stopping", returncode=0)` and an `assert False` exits
    **0** with the summary `1 passed` while the failing test never runs --
    and `chunk_outcome_is_unknown(0, 0)` called that a KNOWN GREEN.

    ★ THE JUSTIFICATION I GAVE FOR THAT FIX WAS A CATEGORY ERROR, which is the
    part worth keeping. I wrote that the predicate "disagrees with the truth on
    0 of 18 pairs". The figure was true. The domain was (exit code x red count)
    -- THE PREDICATE'S OWN INPUTS -- so a counterexample outside those inputs
    could not appear in it. An enumeration over a predicate's inputs cannot test
    its SUFFICIENCY, only its consistency.

    ★ THE FIX IS COMPOSED, AND THE COMPOSITION IS MEASURED rather than asserted.
    Producer `scripts/neither_the_exit_code_nor_the_notice_alone_2026-12-06.py`
    runs 8 REAL pytest sessions and takes truth from an INDEPENDENT oracle -- a
    separate `--collect-only` pass, sharing no input with either predicate.
    Measured: the exit code alone is wrong on **3 of 8**, all UNDER-refusing;
    the stop notice alone on **1 of 8**; the 2 together on **0 of 8**. Each part
    misses what the other catches, which is the founder's composability standard
    met by measurement.
    """

    @pytest.fixture()
    def runner(self):
        return _load(RUNNER, "runner_early")

    def test_the_notice_is_recognised(self, runner):
        for banner in (
                "!!!!!!! _pytest.outcomes.Exit: stopping !!!!!!!",
                "!!!!!! stopping after 1 failures !!!!!!",
                "!!!!!!!!!! KeyboardInterrupt !!!!!!!!!!",
                "!!!!!! Interrupted: 3 errors during collection !!!!!!"):
            assert runner.session_ended_early(f"x\n{banner}\ny") is True, banner

    def test_ordinary_output_is_NOT_a_notice(self, runner):
        """It must not fire on a test that merely prints exclamation marks, or
        a chunk becomes permanently unknown -- the over-refusal shape already
        ticketed for the `Timeout` substring."""
        for benign in ("1 passed in 0.10s", "!!! look at this !!!",
                       "assert 'no' == 'yes'", "", "Exit code conventions"):
            assert runner.session_ended_early(benign) is False, benign

    def test_it_is_COMPOSED_with_the_exit_code_in_main(self):
        """Neither part alone is sufficient, so main() must consult BOTH."""
        tree = ast.parse(RUNNER.read_text(encoding="utf-8"))
        main = next(n for n in ast.walk(tree)
                    if isinstance(n, ast.FunctionDef) and n.name == "main")
        called = {n.func.id for n in ast.walk(main) if isinstance(n, ast.Call)
                  and isinstance(n.func, ast.Name)}
        assert {"chunk_outcome_is_unknown", "session_ended_early"} <= called, (
            f"main() consults {sorted(called & {'chunk_outcome_is_unknown', 'session_ended_early'})}"
            f" only; each part alone is wrong somewhere, measured 3 of 8 and 1 of 8")

    def test_the_REAL_RUNNER_refuses_a_chunk_THAT_COLLECTED_NOTHING(
            self, tmp_path):
        """A chunk whose files collect NO TESTS must not be recorded as green.

        ★ THIS WAS WRITTEN TO CLOSE fable's CANNOT-FAIL MUTANT AND IT DOES NOT,
        which is recorded here rather than quietly left. The claim was that a
        no-tests chunk exits 5 with no stop notice, so only the exit code could
        see it. MEASURED, it is also caught by the `"(no summary"` term, because
        a run that collects nothing prints no parseable summary at all -- so the
        exit-code term is still not the unique catcher and the mutant still
        passes. Over 10 constructed sessions it is unique in 0 of 10, and the
        mutation was retired as unreachable rather than given a test that
        cannot fail.

        THE TEST IS KEPT BECAUSE THE PROPERTY IS REAL AND WORTH HOLDING: the
        file list NAMED files, so collecting 0 tests means they failed to import
        or were renamed, and recording that chunk as green records a file set
        nobody ran.

        A chunk that collected nothing is a real fault, not a curiosity: the
        file list named files, so collecting 0 tests means they did not import
        or were renamed, and recording that chunk as green records a file set
        nobody ran.
        """
        empty = tmp_path / "test_zz_collects_nothing.py"
        empty.write_text("def helper_not_a_test():\n    return 1\n",
                         encoding="utf-8")
        listing = tmp_path / "pop.txt"
        listing.write_text(f"{empty}\n", encoding="utf-8")
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("CDSFL_CHUNK")}
        env.update({"CDSFL_CHUNK": "1", "CDSFL_CHUNK_ONLY": "1",
                    "CDSFL_CHUNK_FILES": str(listing),
                    "CDSFL_CHUNK_LOGDIR": str(tmp_path)})
        r = subprocess.run([sys.executable, str(RUNNER)], cwd=str(REPO),
                           env=env, capture_output=True, text=True, timeout=600)
        out = r.stdout + r.stderr
        assert "CDSFL_PARTIAL_RUN=1" in out, (
            f"a chunk that collected 0 tests was declared recordable, so the "
            f"exit code is not being consulted at the call site:\n{out[-1500:]}")
        assert "UNKNOWN outcomes" in out, (
            f"it refused, but not as an unknown outcome:\n{out[-900:]}")

    def test_a_KNOWN_RED_chunk_is_not_unknown_because_a_TRACEBACK_says_timeout(
            self, tmp_path):
        """★ OBSERVED ON A REAL SWEEP, 2026-12-06, AND IT BLOCKED THE RECORD.

        The abort test carried `"Timeout" in res["out"]`. Chunk 35 of the sweep
        ran cleanly to `rc=1  1 failed, 117 passed, 4 skipped in 77.26s` -- a
        parseable summary and a perfectly KNOWN outcome -- and was marked
        UNKNOWN, because the FAILING test's own traceback carried 3 occurrences
        of `subprocess.TimeoutExpired`. A chunk unknown on EVERY run can never
        be covered, so no full-suite record was obtainable however often the
        suite was swept. Seat `fable` predicted exactly this over-refusal in the
        joint round; the sweep observed it.

        THE TERM WAS ALSO UNREACHABLE FOR ITS PURPOSE: a genuine wall-clock
        timeout is handled by `res["timed_out"]` at the top of `attempt()`,
        which extends `hung` and RETURNS before the abort test runs.
        """
        red = tmp_path / "test_zz_red_timeout_word.py"
        red.write_text(
            "import subprocess, sys\n"
            "def test_passes(): assert True\n"
            "def test_fails_with_a_timeout_in_its_traceback():\n"
            "    subprocess.run([sys.executable, '-c', "
            "'import time; time.sleep(5)'], timeout=0.2)\n",
            encoding="utf-8")
        listing = tmp_path / "pop.txt"
        listing.write_text(f"{red}\n", encoding="utf-8")
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("CDSFL_CHUNK")}
        env.update({"CDSFL_CHUNK": "1", "CDSFL_CHUNK_ONLY": "1",
                    "CDSFL_CHUNK_FILES": str(listing),
                    "CDSFL_CHUNK_LOGDIR": str(tmp_path)})
        r = subprocess.run([sys.executable, str(RUNNER)], cwd=str(REPO),
                           env=env, capture_output=True, text=True, timeout=600)
        out = r.stdout + r.stderr
        #: ★ THE PREMISE IS ESTABLISHED FROM THE CHILD, NOT FROM THE RUNNER'S
        #: STDOUT. A first version asserted the word appeared in the runner's
        #: output and FAILED: the runner prints only the chunk tail and its own
        #: banners, while the child's full output -- which `res["out"]` holds
        #: and the removed term DID match -- is never printed. Asserting on the
        #: wrong surface would have made this test pass for the wrong reason the
        #: moment the premise broke.
        direct = subprocess.run(
            [sys.executable, "-m", "pytest", str(red), "-q",
             "-p", "no:cacheprovider"],
            cwd=str(REPO), capture_output=True, text=True, timeout=300)
        child_out = direct.stdout + direct.stderr
        assert "Timeout" in child_out, (
            f"the probe does not put the word Timeout in the CHILD's output, so "
            f"this test does not exercise what it is named for:\n"
            f"{child_out[-600:]}")
        assert direct.returncode == 1, (
            f"the probe should be a plain RED chunk, not an abort; it exited "
            f"{direct.returncode}")
        assert "ABORTED (no summary): none" in out, (
            f"a chunk with a KNOWN outcome was marked unknown because a "
            f"traceback mentioned a timeout, which makes it permanently "
            f"uncoverable:\n{out[-1400:]}")
        import json as _json
        rows = [_json.loads(l) for l in
                (tmp_path / "suite_chunked_coverage.jsonl")
                .read_text(encoding="utf-8").splitlines() if l.strip()]
        assert rows and not any(x["unknown"] for x in rows), (
            f"the coverage row marks it unknown: {rows}")

    def test_the_REAL_RUNNER_refuses_a_green_early_exit(self, tmp_path):
        """★ THE BEHAVIOURAL HALF, and the only thing that could have caught
        this. A structural check sees the call; it cannot see a session that
        ended early while reporting success."""
        early = tmp_path / "test_zz_early.py"
        early.write_text("import pytest\n"
                         "def test_a(): assert True\n"
                         "def test_b(): pytest.exit('stopping', returncode=0)\n"
                         "def test_c(): assert False\n", encoding="utf-8")
        listing = tmp_path / "pop.txt"
        listing.write_text(f"{early}\n", encoding="utf-8")
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("CDSFL_CHUNK")}
        env.update({"CDSFL_CHUNK": "1", "CDSFL_CHUNK_ONLY": "1",
                    "CDSFL_CHUNK_FILES": str(listing),
                    "CDSFL_CHUNK_LOGDIR": str(tmp_path)})
        r = subprocess.run([sys.executable, str(RUNNER)], cwd=str(REPO),
                           env=env, capture_output=True, text=True, timeout=600)
        out = r.stdout + r.stderr
        assert "CDSFL_PARTIAL_RUN=1" in out, (
            f"a session that ended early with exit code 0 and a GREEN summary "
            f"was declared recordable:\n{out[-1500:]}")
        assert "UNKNOWN outcomes" in out, (
            f"it refused, but not because the outcome is unknown:\n{out[-900:]}")


class TestAPartialRunCannotExitZero:
    """`pf:19c0fc94e3db`, the chunked board exiting 0 on a partial run. CLOSED
    2026-12-07 on the founder's ruling that it leads this batch.

    WHAT WAS WRONG. `main` computed the coverage verdict as `_partial`, printed
    it as `CDSFL_PARTIAL_RUN` and as `NOT RECORDABLE at source digest ...`, and
    then returned an exit code that named only `red`, `aborted`, `membound` and
    `hung`. Proved by AST before the repair: the return expression referenced 4
    names and `_partial` was not among them. `hooks/pre-commit` keys the commit
    on that exit code and never reads the sentinel, so a run the chunker itself
    declared unrecordable still let the commit through.

    THE ROUTE IS THE ORDINARY ONE. `CDSFL_CHUNK_START` defaults to `auto`, so a
    refused board RESUMES. Fixing the failure moves the source, `coverage_gap`
    keys each banked chunk outcome to the digest it ran at, so the earlier
    chunks stop counting and coverage is incomplete -- while this leg's own
    chunks are green. z3 exhibits exactly that state as the disagreement
    between the old expression and the specification: `partial=True, red=0`,
    nothing aborted, old expression 0, specification 1.

    WHY THESE TESTS CAN EXIST AT ALL. The decision now lives in
    `run_exit_code`, a pure function of 5 arguments. Previously it was an inline
    expression reachable only by running 64 pytest processes, so no test could
    exercise its branches -- the ABSENT-line shape this module already records
    for `TestAnEarlyEndedSessionCannotBeRecorded`, where 37 of 37 mutations
    passed because no mutation can reach a line that is not there.
    """

    @pytest.fixture()
    def runner(self):
        return _load(RUNNER, "runner_exit_code")

    #: every combination of the 4 green-side inputs, so `partial` is tested
    #: against each rather than against one convenient case.
    _GREENS = [(red, ab, mb, hg)
               for red in (0, 1, 7)
               for ab in ([], [3])
               for mb in ([], ["x.py"])
               for hg in ([], ["y.py"])]

    def test_a_partial_run_never_exits_zero(self, runner):
        """The property the ticket is about. 24 combinations, not 1."""
        offenders = [c for c in self._GREENS
                     if runner.run_exit_code(red=c[0], aborted=c[1],
                                             membound=c[2], hung=c[3],
                                             partial=True) == 0]
        assert not offenders, (
            f"{len(offenders)} partial combination(s) exited 0, so a run whose "
            f"coverage is incomplete would be recorded as a green board: "
            f"{offenders[:4]}")

    def test_a_complete_all_green_run_still_exits_zero(self, runner):
        """The liveness half. A gate that refuses everything is not a gate."""
        assert runner.run_exit_code(red=0, aborted=[], membound=[], hung=[],
                                    partial=False) == 0

    def test_a_complete_run_with_reds_exits_one(self, runner):
        for red in (1, 7):
            assert runner.run_exit_code(red=red, aborted=[], membound=[],
                                        hung=[], partial=False) == 1, red

    def test_an_unknown_outcome_still_refuses_when_complete(self, runner):
        """`aborted`, `membound` and `hung` each refuse on their own, as before
        the repair. Asserted so the fix cannot be credited with behaviour it did
        not change, and cannot quietly drop any of the 3."""
        for kw in ("aborted", "membound", "hung"):
            kwargs = dict(red=0, aborted=[], membound=[], hung=[],
                          partial=False)
            kwargs[kw] = ["z"]
            got = runner.run_exit_code(**kwargs)
            assert got == 1, f"{kw} no longer refuses on its own"

    def test_complete_runs_behave_exactly_as_before_the_repair(self, runner):
        """NO REGRESSION, and this is the additive-standard half: the repair may
        only ever refuse MORE. Re-implements the pre-fix expression here and
        requires agreement on every COMPLETE case."""
        for red, ab, mb, hg in self._GREENS:
            before = 0 if (red == 0 and not ab and not mb and not hg) else 1
            after = runner.run_exit_code(red=red, aborted=ab, membound=mb,
                                         hung=hg, partial=False)
            assert after == before, (
                f"complete run (red={red}, aborted={ab}, membound={mb}, "
                f"hung={hg}) changed from {before} to {after}")

    def test_main_CONSULTS_the_coverage_verdict(self):
        """A computed verdict nothing reads is the unwired-addition half of the
        additive standard, and that is precisely what the defect was.

        This is a STRUCTURAL check and its limit is stated rather than hidden:
        it sees that the return names `_partial`, not that the answer is used.
        What covers a discarded answer is the behavioural tests above, which
        drive `run_exit_code` directly.
        """
        tree = ast.parse(RUNNER.read_text(encoding="utf-8"))
        main = next(n for n in ast.walk(tree)
                    if isinstance(n, ast.FunctionDef) and n.name == "main")
        rets = [r for r in ast.walk(main)
                if isinstance(r, ast.Return) and r.value is not None]
        consulting = [r for r in rets
                      if any(isinstance(x, ast.Name) and x.id == "_partial"
                             for x in ast.walk(r.value))]
        assert consulting, (
            "no return statement in main() references `_partial`, so the "
            "coverage verdict is computed and discarded -- the exact shape of "
            "pf:19c0fc94e3db")

    def test_the_removed_fail_closed_default_is_not_reintroduced(self):
        """The default `_partial = True` before the log block WAS REMOVED on
        2026-12-07, and this test replaces the one that required it.

        BOTH FREE PANEL SEATS FOUND IT UNREACHABLE, independently, by AST walk:
        the only assignment that matters is unconditional at the top level of
        the `with` body, no `return` or `try` in main's own frame precedes it,
        so every path to the final return passes through it and every other
        path leaves by exception. Without the default a skipping path would
        raise `UnboundLocalError`, which ALSO exits non-zero -- so the default
        bought nothing on the exit code and would have turned a programming
        error into a quiet refusal with no reason.

        AND MY OWN EVIDENCE FOR IT WAS WEAK, which `fable` said plainly: the
        mutation that flipped the default was caught only by a text-presence
        test, and a text test catching a text mutation is not evidence the line
        does anything.

        This test asserts the removal held AND that the unconditional
        assignment it depended on is still there, so removing the default
        cannot quietly become removing the verdict.
        """
        tree = ast.parse(RUNNER.read_text(encoding="utf-8"))
        main = next(n for n in ast.walk(tree)
                    if isinstance(n, ast.FunctionDef) and n.name == "main")
        pre = []
        with_stmt = None
        for stmt in main.body:
            if isinstance(stmt, ast.With):
                with_stmt = stmt
                break
            if isinstance(stmt, ast.Assign) and any(
                    isinstance(t, ast.Name) and t.id == "_partial"
                    for t in stmt.targets):
                pre.append(stmt)
        assert not pre, (
            "the unreachable fail-closed default was reintroduced before the "
            "log block; both panel seats measured it as read on no path")
        assert with_stmt is not None, "main has no `with` block any more"
        top = [st for st in with_stmt.body
               if isinstance(st, ast.Assign) and any(
                   isinstance(t, ast.Name) and t.id == "_partial"
                   for t in st.targets)]
        assert top, (
            "no UNCONDITIONAL top-level assignment to `_partial` inside the "
            "log block: the verdict every path depends on is gone, which is a "
            "far worse state than the default this test used to require")


class TestAStitchedRedReachesTheExitCode:
    """`red` had the SAME disease as `partial`, and the partial repair did not
    touch it. Found by BOTH free panel seats independently on 2026-12-07 and
    REPRODUCED in this tree before either proposal was adopted.

    WHAT WAS WRONG. `main` computed `red` from THIS LEG's totals, while the
    COMPLETE verdict and the printed tail come from `stitched_counts` across
    legs. A failure is a KNOWN outcome by `coverage_gap`'s own design, so a red
    chunk does not make a run partial. Executed against the real ledger
    functions: leg 1 banks chunk 1 green and chunk 2 RED at digest D; leg 2 at
    the SAME D starts at chunk 3 and passes; the gap is empty, `_partial` is
    False, this leg's `red` is 0 -- and the leg printed `1 failed, 60 passed`
    and returned 0. `hooks/pre-commit` keys the commit on that.

    WHY THE EARLIER PROOFS MISSED IT, in both seats' words and they are right:
    the z3 equivalence and the 48-combination enumeration are checks over
    `run_exit_code`'s own 5 inputs. They show the function treats its arguments
    correctly; they cannot show that `red` is the RIGHT red, because the defect
    is in what is passed. A specification that takes an input as given cannot
    test that input's provenance.
    """

    @pytest.fixture()
    def runner(self):
        return _load(RUNNER, "runner_stitched_red")

    def test_red_of_counts_all_three_key_spellings(self, runner):
        """pytest has used `error` and `errors`. A missed spelling reads a red
        run as green, so all 3 are asserted rather than assumed."""
        assert runner.red_of({}) == 0
        assert runner.red_of({"passed": 9}) == 0
        assert runner.red_of({"failed": 4, "error": 1, "errors": 2}) == 7

    def test_a_stitched_failure_reaches_the_exit(self, runner):
        """The finding itself."""
        assert runner.red_for_exit(0, {"passed": 60, "failed": 1}) == 1
        assert runner.run_exit_code(
            red=runner.red_for_exit(0, {"passed": 60, "failed": 1}),
            aborted=[], membound=[], hung=[], partial=False) == 1

    def test_an_all_green_stitch_still_exits_zero(self, runner):
        """THE ACCEPT PATH. A gate that refuses everything is not a gate, and
        `fable` noted that none of my evidence had executed the accept path."""
        assert runner.red_for_exit(0, {"passed": 60}) == 0
        assert runner.run_exit_code(red=runner.red_for_exit(0, {"passed": 60}),
                                    aborted=[], membound=[], hung=[],
                                    partial=False) == 0

    def test_a_poorer_stitch_cannot_lower_this_legs_verdict(self, runner):
        """`max`, not replacement: a stitch that knows of fewer failures than
        this leg saw must not talk the verdict down."""
        assert runner.red_for_exit(3, {"passed": 9}) == 3
        assert runner.red_for_exit(3, {}) == 3
        assert runner.red_for_exit(3, None) == 3

    def test_no_stitch_leaves_the_leg_count_alone(self, runner):
        """A partial leg has no stitched totals at all."""
        assert runner.red_for_exit(0, None) == 0
        assert runner.red_for_exit(7, None) == 7

    def test_main_FOLDS_the_stitch_into_red(self):
        """The wiring. A pure function nothing calls is the unwired-addition
        half of the additive standard -- and an unconsulted verdict is exactly
        what the partial defect was, so this is the same mistake one level up.

        Structural, and its limit is stated: it sees the call, not the result
        being used. What covers a discarded result is the behavioural tests
        above plus the mutation that discards it.
        """
        tree = ast.parse(RUNNER.read_text(encoding="utf-8"))
        main = next(n for n in ast.walk(tree)
                    if isinstance(n, ast.FunctionDef) and n.name == "main")
        calls = [n for n in ast.walk(main)
                 if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                 and n.func.id == "red_for_exit"]
        assert calls, (
            "main never calls red_for_exit, so the stitched failure cannot "
            "reach the exit code")
        folds = [n for n in ast.walk(main)
                 if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == "red"
                         for t in n.targets)
                 and "red_for_exit" in ast.unparse(n.value)]
        assert folds, (
            "red_for_exit is called but its result is not assigned to `red`, "
            "so the call is decorative")


class TestAResumeCarriesOnAndNeverGoesBackToTheStart:
    """★ "No we don't resume from chunk 1. That is clearly nonsensical!" His words,
    2026-12-06, and until 2026-12-23 an automatic resume did exactly that after
    every fix.

    WHY IT DID. A fix changes the files, so an earlier chunk's pass describes files
    that no longer exist. On 2026-12-08 a board skipped those chunks, ran 6743.78 s
    of green ones and was refused, correctly. That half is kept: every such chunk is
    run again before anything is called green. What was wrong was the ORDER. The run
    now carries on from the failing chunk to the end and goes round to the earlier
    chunks LAST, so the next fault is found before old ground is covered again.

    WHAT IS NOT CHANGED, and each has its own test below: an EXPLICIT
    `CDSFL_CHUNK_START=<n>` is the operator's decision and is honoured;
    `CDSFL_CHUNK_ONLY` runs what it names and nothing else; and a chunk that passed
    on these exact files is not run again.
    """

    #: The 2 figures the refusal message quotes, which must come from the
    #: producer and not from memory -- they read `149 of 169 = 0.881657` until
    #: 2026-12-08, lifted from a code comment.
    PRODUCER = REPO / "scripts" / "can_a_resumed_suite_be_recorded_2026-12-06.py"

    def _probe(self, tmp_path, monkeypatch, *, start, banked_digest, only=""):
        """`main()` at this position, after a leg that passed chunk 1 on the files that
        `banked_digest` names and then failed in chunk 2."""
        #: the previous leg's own failure log, which is what `auto` reads
        (tmp_path / "suite_chunked_failures.log").write_text(
            "chunk  2  FAILED  bench/tests/test_x.py::test_y\n", encoding="utf-8")
        #: THE LEDGER'S NAME COMES FROM THE RECORDER, never from a literal
        #: here: a test that spells its subject's filename itself cannot
        #: notice the subject renaming it, and would pass vacuously by
        #: seeding a file nothing reads.
        ledger = tmp_path / _load(RECORDER, "suite_record_for_ledger_name").LEDGER_NAME

        def bank_chunk_1(runner, files):
            ledger.write_text(json.dumps({
                "index": 1, "n_chunks": 2, "chunk_size": 2,
                "population": runner.population_digest(files), "digest": banked_digest,
                "unknown": False, "counts": {"passed": 4}}) + "\n", encoding="utf-8")

        ran = drive(tmp_path, monkeypatch, start=start, only=only, prepare=bank_chunk_1)
        return ran.runner, ran.rc, ran.out, ran.err

    # ---------------- the running order, on its own ----------------

    @staticmethod
    def _ledger(path, legs, *, n, **over):
        """`legs` is (chunk, digest, outcome) in the order the chunks finished."""
        import json
        counts = {"pass": {"passed": 3}, "fail": {"passed": 2, "failed": 1},
                  "error": {"error": 1}, "nothing": {}}
        path.write_text("".join(json.dumps({
            "index": i, "n_chunks": n, "chunk_size": 6, "population": "p",
            "digest": d, "unknown": o == "abort",
            "counts": counts.get(o, {"passed": 3}), **over}) + "\n"
            for i, d, o in legs), encoding="utf-8")
        return path

    @pytest.mark.parametrize(("legs", "digest", "expect"), [
        #: no leg has run: the caller's own position, then round
        ([], "new", [3, 4, 5, 1, 2]),
        #: paused at 3 and fixed, but not re-checked: 3 comes first
        ([(1, "old", "pass"), (2, "old", "pass"), (3, "old", "fail")],
         "new", [3, 4, 5, 1, 2]),
        #: HIS 3 STEPS: paused, fixed, re-checked alone, then carry on FROM THERE
        ([(1, "old", "pass"), (2, "old", "pass"), (3, "old", "fail"),
          (3, "new", "pass")], "new", [4, 5, 1, 2]),
        #: every chunk has passed on these files: nothing is owed
        ([(i, "new", "pass") for i in range(1, 6)], "new", []),
        #: a chunk that is RED on these files is never stepped over
        ([(i, "new", "pass") for i in range(1, 6)] + [(2, "new", "fail")],
         "new", [2]),
        ([(1, "new", "pass"), (2, "new", "error")], "new", [2, 3, 4, 5]),
        #: nor is one that was killed, nor one that reported nothing at all
        ([(1, "new", "pass"), (2, "new", "abort")], "new", [2, 3, 4, 5]),
        ([(1, "new", "pass"), (2, "new", "nothing")], "new", [2, 3, 4, 5]),
        #: the files cannot be identified: nothing is known to match them
        ([(1, "new", "pass"), (2, "new", "pass")], None, [3, 4, 5, 1, 2]),
    ])
    def test_where_it_carries_on_from(self, sr, tmp_path, legs, digest, expect):
        led = self._ledger(tmp_path / "led.jsonl", legs, n=5)
        assert sr.chunks_to_run(start=3, n_chunks=5, chunk_size=6,
                                population="p", digest=digest, path=led) == expect

    @pytest.mark.parametrize("other", [
        {"population": "q"}, {"chunk_size": 12}, {"n_chunks": 9}])
    def test_another_boards_results_move_nothing(self, sr, tmp_path, other):
        led = self._ledger(tmp_path / "led.jsonl",
                           [(4, "new", "pass")], n=5, **other)
        assert sr.chunks_to_run(start=3, n_chunks=5, chunk_size=6, population="p",
                                digest="new", path=led) == [3, 4, 5, 1, 2]

    def test_a_position_past_the_end_starts_at_the_first(self, sr, tmp_path):
        led = self._ledger(tmp_path / "led.jsonl", [], n=2)
        assert sr.chunks_to_run(start=9, n_chunks=2, chunk_size=6, population="p",
                                digest="new", path=led) == [1, 2]

    def test_every_small_board_ends_green_without_going_back_to_the_start(
            self, sr, tmp_path):
        """EXHAUSTIVE over boards of 1 to 4 chunks: every set of broken chunks, with
        a first fix that breaks nothing or any 1 other chunk. 128 boards, each
        driven through pause, fix, re-check alone, carry on, with the real reader.

        3 properties on every one. Nothing runs twice on the same files. It ends
        with every chunk passed on the files as they finally are, by the RECORD's
        own reader and not by this test's opinion. And where no fix broke anything
        else, it never costs more chunks than sweeping from 1 after each fix did.
        """
        import itertools
        boards = 0
        for n in range(1, 5):
            for bits in itertools.product((0, 1), repeat=n):
                for also in range(n + 1):
                    boards += 1
                    led = tmp_path / f"b{boards}.jsonl"
                    broken = {i for i, b in enumerate(bits, 1) if b}
                    first, legs, fixes = set(broken), [], 0

                    def ran(i, ok, at):
                        legs.append((i, f"v{at}", "pass" if ok else "fail"))
                        self._ledger(led, legs, n=n)

                    def order(at):
                        return sr.chunks_to_run(
                            start=1, n_chunks=n, chunk_size=6, population="p",
                            digest=f"v{at}", path=led)

                    self._ledger(led, legs, n=n)
                    while todo := order(fixes):
                        for i in todo:
                            ran(i, i not in broken, fixes)
                            if i in broken:
                                break
                        else:
                            continue
                        broken.discard(i)                              # the fix
                        fixes += 1
                        if fixes == 1 and also and also != i:
                            broken.add(also)
                        ran(i, True, fixes)                            # alone
                        after = order(fixes)
                        assert not after or after[0] == i % n + 1, (bits, after)
                    assert len(set((i, d) for i, d, _ in legs)) == len(legs), legs
                    assert sr.coverage_gap(
                        n_chunks=n, chunk_size=6, population="p",
                        digest=f"v{fixes}", path=led) == ""
                    counts, covered, _ = sr.stitched_counts(
                        n_chunks=n, chunk_size=6, population="p",
                        digest=f"v{fixes}", path=led)
                    assert covered == n and not counts.get("failed"), counts
                    if not also:
                        from_1 = sum(first) + len(first) + n
                        assert len(legs) <= from_1 - bool(first), (bits, legs)
        assert boards == 128

    # ---------------- one reader, not two ----------------

    def test_coverage_gap_consumes_coverage_missing_rather_than_rederiving(
            self, sr, tmp_path, monkeypatch):
        """EXECUTED, not grepped. Replace the set function and the sentence
        must change: that is the only evidence that there is 1 reader.
        """
        led = tmp_path / "led.jsonl"
        led.write_text("", encoding="utf-8")
        kw = dict(n_chunks=3, chunk_size=6, population="p", digest="d",
                  path=led)
        real = sr.coverage_gap(**kw)
        assert "3 of 3 chunk(s) have no outcome" in real, real
        monkeypatch.setattr(sr, "coverage_missing",
                            lambda **_k: ([], [], []))
        assert sr.coverage_gap(**kw) == "", (
            "coverage_gap still answers from its own derivation, so the "
            "resume and the record can disagree about coverage")

    def test_the_set_and_the_sentence_agree_on_random_ledgers(
            self, sr, tmp_path, monkeypatch):
        import json
        import random
        #: The rate is worked out anew for each sentence, and the next test checks it.
        #: Here it cost 202 s of the 300 s that 1 test may take.
        monkeypatch.setattr(sr, "_runtime_subject_rate", lambda: "")
        rnd = random.Random(20261208)
        for trial in range(300):
            n = rnd.randint(1, 8)
            rows = [{"index": rnd.randint(1, n), "n_chunks": n,
                     "chunk_size": 6, "population": "p",
                     "digest": rnd.choice(["d", "other"]),
                     "unknown": rnd.random() < 0.3}
                    for _ in range(rnd.randint(0, 10))]
            led = tmp_path / f"r{trial}.jsonl"
            led.write_text("".join(json.dumps(r) + "\n" for r in rows),
                           encoding="utf-8")
            kw = dict(n_chunks=n, chunk_size=6, population="p", digest="d",
                      path=led)
            miss, unk, els = sr.coverage_missing(**kw)
            gap = sr.coverage_gap(**kw)
            assert (not miss and not unk) == (gap == ""), (rows, miss, unk, gap)
            assert set(els) <= set(miss), (els, miss)

    def test_the_runtime_subject_rate_in_the_refusal_is_the_producers(self,
                                                                     sr):
        """The figure must be RE-DERIVED, never remembered.

        It read `149 of 169 = 0.881657` until 2026-12-08, taken from a code
        comment instead of from the producer, which answers `149 of 170 =
        0.876471`. A refusal message is read by the founder, so a stale rate in
        it breaches `measured-rate-travels-with-its-script` on the surface that
        matters most. Ticket `pf:58605064e8e3`, the stale runtime-subject chunk
        rate in the coverage refusal message.
        """
        import contextlib
        import io
        import re
        assert self.PRODUCER.is_file(), self.PRODUCER
        mod = _load(self.PRODUCER, "resumed_suite_producer_under_test")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            assert mod.main() == 0
        text = buf.getvalue()
        m = re.search(r"chunks of \d+\s*:\s*(\d+)", text)
        k = re.search(r"chunks holding >=1 such guard\s*:\s*(\d+)\s*=\s*"
                      r"([0-9.]+)", text)
        assert m and k, text
        n_chunks, held, rate = m.group(1), k.group(1), k.group(2)
        led = sr.ledger_path().parent / "nonexistent_for_this_test.jsonl"
        msg = sr.coverage_gap(n_chunks=2, chunk_size=6, population="p",
                              digest="d", path=led)
        #: an EMPTY ledger yields no `elsewhere`, so build the clause directly
        #: from the live function on a ledger that DOES have a foreign row
        assert "149 of 169" not in msg
        probe = sr.coverage_gap
        assert probe is not None
        import json
        import tempfile
        d = pathlib.Path(tempfile.mkdtemp())
        lp = d / "led.jsonl"
        lp.write_text(json.dumps({"index": 1, "n_chunks": 2, "chunk_size": 6,
                                  "population": "p", "digest": "elsewhere",
                                  "unknown": False}) + "\n", encoding="utf-8")
        msg2 = sr.coverage_gap(n_chunks=2, chunk_size=6, population="p",
                               digest="d", path=lp)
        assert "DID run, at a DIFFERENT source state" in msg2, msg2
        assert f"{held} of {n_chunks} suite chunks" in msg2, (msg2, held,
                                                              n_chunks)
        assert f"= {rate}" in msg2, (msg2, rate)
        assert "149 of 169" not in msg2 and "0.881657" not in msg2, msg2

    # ---------------- the wiring, EXECUTED through main() ----------------

    @needs_vm_stat
    def test_after_a_fix_it_carries_on_and_the_earlier_chunk_comes_last(
            self, tmp_path, monkeypatch):
        """THE WIRING. The order is worthless if `main` does not run it."""
        cs, rc, out, err = self._probe(
            tmp_path, monkeypatch, start="auto", banked_digest="stale0000000")
        assert "carrying on: 2 of 2" in err and "Order: 2, 1" in err, err
        assert out.index("chunk   2/2") < out.index("chunk   1/2"), out
        #: AND THE RESULT IS RECORDABLE, which is what running both of them buys
        assert rc == 0, out
        assert "COVERAGE COMPLETE: 2 of 2" in out, out

    @needs_vm_stat
    def test_a_chunk_that_passed_on_these_files_is_not_run_again(self, tmp_path,
                                                                monkeypatch):
        assert _load(RUNNER, "chunked_runner_digest_probe").current_digest(), (
            "the source digest must be derivable in this checkout")
        cs2, rc, out, err = self._probe(
            tmp_path, monkeypatch, start="auto", banked_digest=SAME_FILES)
        assert "Order: 2 " in err, err
        assert cs2.START == 2, cs2.START
        assert "chunk   1/2" not in out, (
            "chunk 1 is covered at this digest and must not be re-run")
        assert rc == 0, out

    @needs_vm_stat
    def test_an_explicit_start_is_never_overruled(self, tmp_path, monkeypatch):
        """`hooks/pre-commit` honours an explicit position and so does this."""
        cs, rc, out, err = self._probe(
            tmp_path, monkeypatch, start="2", banked_digest="stale0000000")
        assert "carrying on" not in err and "chunk   1/2" not in out, (err, out)
        assert cs.START == 2, cs.START
        assert rc == 1, "an explicit partial position still exits 1"

    @needs_vm_stat
    def test_the_named_chunk_path_keeps_its_own_semantics(self, tmp_path,
                                                          monkeypatch):
        cs, rc, out, err = self._probe(
            tmp_path, monkeypatch, start="auto", banked_digest="stale0000000",
            only="2")
        assert "carrying on" not in err and "chunk   1/2" not in out, (err, out)
        assert rc == 1


# ===========================================================================
# VALIDITY IS NOT SPEND -- pf:ece1a1e95b37, 2026-12-08
# ===========================================================================
#: ★ `cc2`, free panel round of 2026-12-08, rated CRITICAL: "No full board is
#: required before a 0-paid-seat experiment". `suite_record.gate` protects MONEY
#: and deliberately EXEMPTS a round with 0 paid seats -- documented there with a
#: measured reason, a deadlock found on the gate's first day where a red suite
#: blocked the free review that would clear it. That exemption is CORRECT for
#: spend and WRONG as a proxy for validity: a free-seat experiment on a broken
#: harness yields a result that must be discarded whether or not it cost
#: anything, and `reference_runner_v3.run_preflight` counts non-`claude_cli`
#: models, so a dry run of CLI seats passes 0.
#:
#: THE DEADLOCK ARGUMENT DOES NOT TRANSFER, which is what makes a separate
#: condition safe rather than a reversal of the 2026-09-20 ruling: a review
#: reaches the gate through `bench/confer_maths_panel_2026-09-05.py`, not through
#: the preflight, so refusing an EXPERIMENT leaves the route that fixes the
#: redness open.
class TestValidityIsNotSpend:

    def _sr(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "_sr_validity", REPO / "scripts" / "suite_record.py")
        m = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = m
        spec.loader.exec_module(m)
        return m

    def test_the_resume_branch_also_refuses_on_validity(self):
        """2026-12-09 joint round, seat `cc2`. `--resume` skips `run_preflight`,
        and with no checkpoint it starts a FRESH run, so the resume branch of
        `main` must consult validity itself and exit on anything but GREEN.

        COMPOSED IN JOINT ROUND 2. Both seats repaired this and each pinned its
        guard to its own spelling: this one to `validity_state` and a `_vstate`
        test, seat `fable`'s to `validity_refusal` anywhere in `main`. Measured
        in a git copy, each guard was RED on the other's runner. This is the 1
        guard kept: it names the BRANCH and requires the EXIT, which the other
        did not, and it accepts either consult because `validity_refusal` is
        `validity_state` with the refusal text attached."""
        import ast as _ast
        src = (REPO / "bench" / "reference_runner_v3.py").read_text(
            encoding="utf-8", errors="replace")
        fn = next(n for n in _ast.walk(_ast.parse(src))
                  if isinstance(n, _ast.FunctionDef) and n.name == "main"
                  and "run_experiment" in _ast.dump(n))
        branch = next(n for n in _ast.walk(fn) if isinstance(n, _ast.If)
                      and _ast.unparse(n.test) == "not cfg.resume")
        orelse = _ast.Module(body=branch.orelse, type_ignores=[])
        consults = ("validity_state", "validity_refusal")
        bound = set()
        for n in _ast.walk(orelse):
            if isinstance(n, _ast.Assign) and isinstance(n.value, _ast.Call) \
                    and isinstance(n.value.func, _ast.Attribute) \
                    and n.value.func.attr in consults:
                for tg in n.targets:
                    bound |= {x.id for x in _ast.walk(tg)
                              if isinstance(x, _ast.Name)}
        assert bound, "the resume branch reaches run_experiment without validity"
        guarded = [n for n in _ast.walk(orelse) if isinstance(n, _ast.If)
                   and bound & {x.id for x in _ast.walk(n.test)
                                if isinstance(x, _ast.Name)}
                   and "sys.exit" in _ast.unparse(n)]
        assert guarded, "validity is read on resume but never refuses"

    def test_the_state_reader_exists(self):
        assert callable(self._sr().validity_state)

    def test_a_green_record_reads_GREEN(self, tmp_path):
        sr = self._sr()
        rec = tmp_path / "suite_record.json"
        rec.write_text(json.dumps({"exit_code": 0, "commit": "abc1234",
                                   "passed": 10, "failed": 0}), encoding="utf-8")
        sr.RECORD = rec
        assert sr.validity_state()[0] == "GREEN"

    def test_a_red_record_reads_RED(self, tmp_path):
        sr = self._sr()
        rec = tmp_path / "suite_record.json"
        rec.write_text(json.dumps({"exit_code": 1, "commit": "abc1234",
                                   "passed": 9, "failed": 1}), encoding="utf-8")
        sr.RECORD = rec
        state, why = sr.validity_state()
        assert state == "RED", (state, why)
        assert "failed" in why

    def test_an_absent_record_reads_MISSING_not_green(self, tmp_path):
        """UNKNOWN is not a licence to run an experiment whose result would have
        to be discarded."""
        sr = self._sr()
        sr.RECORD = tmp_path / "does_not_exist.json"
        state, why = sr.validity_state()
        assert state == "MISSING", (state, why)
        assert "unknown is not a licence" in why

    def test_the_preflight_refusal_does_NOT_depend_on_the_paid_seat_count(self):
        """★ THE OPERATIVE STRUCTURAL CHECK, by AST and not by grep. The refusal
        must call `validity_refusal` (`validity_state` until 2026-12-23, which knows
        nothing of the quarantine lane) and must NOT sit inside any test of the
        paid-seat count, or it reproduces the hole it was written to close."""
        import ast as _ast
        src = (REPO / "bench" / "reference_runner_v3.py").read_text(
            encoding="utf-8", errors="replace")
        tree = _ast.parse(src)
        fn = next((n for n in _ast.walk(tree)
                   if isinstance(n, _ast.FunctionDef) and n.name == "run_preflight"),
                  None)
        assert fn is not None, "run_preflight is gone"
        calls = [n for n in _ast.walk(fn) if isinstance(n, _ast.Call)
                 and isinstance(n.func, _ast.Attribute)
                 and n.func.attr == "validity_refusal"]
        assert calls, (
            "run_preflight does not CALL validity_refusal, the 1 rule every other "
            "entry asks, so the ordinary start is weaker than a resume again")
        #: every `if` whose body mentions a refusal on validity must not test
        #: anything named like a paid-seat count
        bad = []
        for node in _ast.walk(fn):
            if not isinstance(node, (_ast.If, _ast.IfExp)):
                continue
            body = _ast.dump(node)
            if "VALIDITY" not in body and "validity_" not in body:
                continue
            test = _ast.dump(node.test)
            for needle in ("_paid", "paid_seats", "paid_apis"):
                if needle in test:
                    bad.append((needle, test[:120]))
        assert not bad, (
            f"the validity refusal is conditioned on the paid-seat count: {bad}")

        #: AND IT MUST BE REACHABLE. The first version asserted only that the
        #: condition was not paid-dependent, so replacing the test with a
        #: constant left this GREEN -- the mutation harness said so on
        #: 2026-12-08. Checking the SHAPE of a condition without checking that
        #: it can ever be true is `a mechanism can be inert at its default` in
        #: test form.
        reachable = []
        for node in _ast.walk(fn):
            if not isinstance(node, _ast.If):
                continue
            if "VALIDITY" not in _ast.dump(node):
                continue
            if isinstance(node.test, _ast.Constant):
                continue                      # a constant test never fires
            if "_vrefusal" in _ast.dump(node.test):
                reachable.append(_ast.unparse(node.test))
        assert reachable, (
            "no reachable validity refusal: the branch that refuses on a "
            "non-GREEN record has a constant test or no longer reads _vrefusal, "
            "so an experiment can start on an unverified harness")


# ===========================================================================
# EVERY EXPERIMENT ENTRY ASKS, NOT ONLY `run_preflight` -- seat `fable`,
# joint round, 2026-12-09
# ===========================================================================
#: The refusal was placed in `run_preflight`, and 3 routes reach
#: `run_experiment` without it: `--resume` in `reference_runner_v3.main`,
#: `launcher_core.dispatch_experiment` and `launch_exp40.py`.
class TestNoEntrySkipsTheValidityRefusal:

    def _sr(self, record):
        """A PRIVATE instance: other classes in this file re-load the module, so
        the name in `sys.modules` is not a stable object to patch."""
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "_sr_entry", REPO / "scripts" / "suite_record.py")
        m = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = m
        spec.loader.exec_module(m)
        return m

    @staticmethod
    def _harness(sr, monkeypatch, *, lane: bool):
        """★ THE LANE AND THE BOARD ARE SEALED HERE, 2026-12-23. These 2 tests were
        written when a green suite record was the whole rule; since 2026-12-11 it also
        needs the quarantine lane, so they were red on correct code, and they read this
        machine's own lane record to get there."""
        import types
        monkeypatch.setattr(sr, "in_severed_copy", lambda: False)
        monkeypatch.setattr(sr, "tested_files_changed_since_the_suite", lambda _x: False)
        monkeypatch.setattr(sr, "_board_budget", lambda: types.SimpleNamespace(
            HARNESS_EXCLUDE=(),
            launch_precondition=lambda state_reader: (lane, "a stand-in lane"),
            board_and_lane_state=lambda: (False, "no board was recorded")))

    def test_the_predicate_is_None_only_on_GREEN(self, tmp_path, monkeypatch):
        sr = self._sr(None)
        self._harness(sr, monkeypatch, lane=True)
        rec = tmp_path / "r.json"
        monkeypatch.setattr(sr, "RECORD", rec)
        assert "MISSING" in sr.validity_refusal()
        rec.write_text(json.dumps({"exit_code": 1, "failed": 1, "commit": "abc1234"}), encoding="utf-8")
        assert "RED" in sr.validity_refusal()
        rec.write_text(json.dumps({"exit_code": 0, "failed": 0, "commit": "abc1234", "passed": 1}), encoding="utf-8")
        assert sr.validity_refusal() is None
        self._harness(sr, monkeypatch, lane=False)
        assert "QUARANTINE LANE" in sr.validity_refusal()

    def test_the_launcher_route_refuses_and_then_admits(self, tmp_path,
                                                        monkeypatch):
        """BEHAVIOURAL, both directions, on the real `launcher_core`."""
        sr = self._sr(None)
        self._harness(sr, monkeypatch, lane=True)
        sys.path.insert(0, str(REPO))
        from bench import launcher_core
        rec = tmp_path / "r.json"
        monkeypatch.setattr(sr, "RECORD", rec)
        monkeypatch.setitem(sys.modules, "suite_record", sr)
        with pytest.raises(SystemExit):
            launcher_core._refuse_on_validity()
        rec.write_text(json.dumps({"exit_code": 0, "failed": 0, "commit": "abc1234", "passed": 1}), encoding="utf-8")
        launcher_core._refuse_on_validity()          # GREEN: must not raise

    def test_dispatch_experiment_asks_BEFORE_it_runs(self):
        import ast as _ast
        tree = _ast.parse((REPO / "bench" / "launcher_core.py").read_text(
            encoding="utf-8"))
        fn = next(n for n in _ast.walk(tree) if isinstance(n, _ast.FunctionDef)
                  and n.name == "dispatch_experiment")
        names = [(c.lineno, c.func.id) for c in _ast.walk(fn)
                 if isinstance(c, _ast.Call) and isinstance(c.func, _ast.Name)]
        asked = min((l for l, n in names if n == "_refuse_on_validity"),
                    default=None)
        ran = min(l for l, n in names if n == "run_experiment")
        assert asked is not None and asked < ran, names

    #: Its seats and its immune pipeline are stubs: a proof about the loop, whose
    #: result says nothing about a target, so there is no experiment to protect.
    NOT_AN_EXPERIMENT = {"prove_ouroboros_loop_close.py"}

    def test_no_launcher_calls_run_experiment_unasked(self):
        """THE CENSUS. Every non-test file under bench/ and bench/tools/ that CALLS
        the runner's `run_experiment` must also call a validity consult. Files
        that define their own `run_experiment` are a different runner."""
        import ast as _ast
        unasked = []
        for path in sorted([*(REPO / "bench").glob("*.py"),
                            *(REPO / "bench" / "tools").glob("*.py")]):
            if path.name in self.NOT_AN_EXPERIMENT:
                continue
            src = path.read_text(encoding="utf-8", errors="replace")
            if "reference_runner_v3" not in src or path.name == "reference_runner_v3.py":
                continue
            try:
                tree = _ast.parse(src)
            except SyntaxError:
                continue
            if any(isinstance(n, _ast.FunctionDef) and n.name == "run_experiment"
                   for n in _ast.walk(tree)):
                continue
            called = {(c.func.id if isinstance(c.func, _ast.Name) else
                       getattr(c.func, "attr", ""))
                      for c in _ast.walk(tree) if isinstance(c, _ast.Call)}
            if "run_experiment" in called and not (
                    called & {"_refuse_on_validity", "validity_refusal",
                              "run_preflight", "dispatch_experiment"}):
                unasked.append(path.name)
        assert unasked == [], (
            f"these start an experiment without asking for validity: {unasked}")
