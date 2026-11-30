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

import hashlib
import importlib.util
import pathlib
import sys

import pytest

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

    def test_a_resume_is_partial_too(self, runner, sr):
        """`START > 1` leaves earlier chunks unexecuted, so it is partial."""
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

    def test_main_uses_the_seam_rather_than_its_own_f_strings(self):
        """A seam nothing calls is the unwired-addition half of the standard."""
        src = RUNNER.read_text(encoding="utf-8")
        assert "aggregate_lines(parts, total_el" in src, (
            "main() no longer calls aggregate_lines, so the function the guard "
            "exercises is not the one a run emits")
        assert src.count("CHUNKED AGGREGATE of") == 1, (
            "the complete-run tail is spelled in more than 1 place, so main() "
            "and the seam can disagree")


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

    def test_main_passes_the_unknown_flag_from_the_three_lists(self):
        """The flag must be WIRED, not merely accepted."""
        src = RUNNER.read_text(encoding="utf-8")
        assert "_unknown = bool(aborted) or bool(hung) or bool(membound)" in src, (
            "the unknown flag is not derived from the runner's own abort, hang "
            "and memory-bound lists, so aggregate_lines can never see it")
        assert "unknown=_unknown" in src, (
            "the derived flag is not passed to aggregate_lines")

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
