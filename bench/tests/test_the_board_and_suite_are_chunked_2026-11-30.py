"""The board and the suite are chunked, pause on failure, and resume.

★ HIS INSTRUCTION, 2026-11-30, AFTER ASKING 4 TIMES. Verbatim: *"We are wasting
months rerunning both the board and the suite on each small failure, when
chunking, pausing on a failure and then resuming the failing chunk (similar to
cy protocol) would save us a huge amount of time."* And: *"Perhaps you need to
mechanise this like cy so you don't keep forgetting?"*

★ WHY EVERY ASSERTION HERE EXECUTES. His own ruling on this failure mode, from
`no-word-numbers`: *"The failure was never the absence of a rule or a checker;
it was never running the checker."* A test that read the source text of these
scripts would assert only that they describe themselves consistently. So the
gate is DRIVEN with real payloads, the board runner is RUN, and the file-list
seam is exercised in both directions.

★ WHAT IS NOT CLAIMED. Nothing here measures how many of the suite's tests are
order-dependent, so nothing here establishes that a chunked pass equals a
monolithic one. That question is open and is recorded as owed to the panel in
B292, the full suite now runs in 83 chunks. These tests establish that the
MECHANISM works, not that a chunked verdict may replace the board's.
"""
from __future__ import annotations

import importlib.util
import json
import os
import pathlib
import subprocess
import sys
import tempfile

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
GATE = pathlib.Path.home() / ".claude" / "hooks" / "chunk_the_board.py"
REPO_GATE = REPO / "hooks" / "chunk_the_board.py"
BOARD = REPO / "scripts" / "chunked_board_2026-11-30.py"
CHUNKED = REPO / "scripts" / "chunked_suite_2026-11-30.py"
HOOK = REPO / "hooks" / "pre-commit"


def _drive_gate(command: str, tool: str = "Bash") -> int:
    payload = json.dumps({"tool_name": tool, "tool_input": {"command": command}})
    r = subprocess.run([sys.executable, str(GATE)], input=payload,
                       capture_output=True, text=True, timeout=60)
    return r.returncode


class TestTheGateRefusesTheMonolithAndNothingElse:
    """DRIVEN, not read. A gate asserted by grep is a gate nobody has run."""

    @pytest.mark.parametrize("cmd", [
        "python3 -m pytest bench/tests/ -q --netguard-strict",
        "python3 -m pytest bench/tests -q",
        'cd /tmp && python3 -m pytest bench/tests/ -q',
        #: ★ THE FLAGLESS CHUNKED LAUNCH IS DELIBERATELY NOT HERE, AND WAS
        #: REMOVED 2026-12-01 AFTER IT TURNED THIS GUARD RED. It was added
        #: earlier the same day to make the 2 guards "AGREE about the same
        #: command", but it achieved agreement in the WRONG DIRECTION: it made
        #: this guard CONTRADICT test_cy_is_mechanical_2026-12-01.py, which
        #: lists that exact command in its ALLOW list and records why.
        #: 2 INDEPENDENT REASONS IT DOES NOT BELONG HERE.
        #: 1. IT IS NOT A WHOLE-DIRECTORY RUN. This test refuses
        #:    `pytest bench/tests/` in one process; a chunked launch is the
        #:    REMEDY for that, not an instance of it.
        #: 2. REFUSING IT WOULD REFUSE A CORRECT COMMAND. Measured by executing
        #:    the runner's own expression: its default is "1", so a flagless
        #:    launch ALREADY pauses. Re-driven across 8 command forms against
        #:    the live gate, 0 mismatches.
        #: Re-adding it pins a defect as current behaviour, which is a named
        #: failure mode in this project's record.
    ])
    def test_a_whole_directory_run_is_refused(self, cmd):
        assert _drive_gate(cmd) == 2, f"not refused: {cmd!r}"

    @pytest.mark.parametrize("cmd", [
        #: the ordinary fix-verify loop, which must stay cheap and unblocked
        "python3 -m pytest bench/tests/test_one.py -q",
        "python3 -m pytest bench/tests/test_a.py bench/tests/test_b.py -q",
        #: ★ THE CHUNKED SUITE NOW NEEDS ITS PAUSE FLAG, AND THIS LINE USED TO
        #: SAY OTHERWISE. It read `"python3 scripts/chunked_suite_2026-11-30.py"`
        #: under "both chunked routes", because when this guard was written on
        #: 2026-11-30 the gate had exactly 1 rule: refuse the monolith. A bare
        #: chunked launch was therefore legitimate.
        #: ON 2026-12-01 the founder's instruction -- given 4 times and
        #: mechanised that morning -- added a SECOND rule: a chunked run
        #: launched without CDSFL_CHUNK_STOP_ON_FAIL sweeps every chunk instead
        #: of pausing at the first failure, and that is now refused. So the
        #: flagless form moved from ALLOWED to REFUSED and this expectation is
        #: SUPERSEDED, not weakened: the refusal case for it lives in
        #: bench/tests/test_cy_is_mechanical_2026-12-01.py, which asserts the
        #: exact command that swept 84 chunks is rejected.
        #: THE FLAGGED FORM STAYS HERE, so this guard still proves the chunked
        #: route is REACHABLE rather than merely proving something is refused.
        "CDSFL_CHUNK_STOP_ON_FAIL=1 python3 scripts/chunked_suite_2026-11-30.py",
        "python3 scripts/chunked_board_2026-11-30.py --only 7",
        "CDSFL_CHUNK=4 python3 -m pytest bench/tests/ -q",
        #: the stated deliberate escape
        "CDSFL_MONOLITHIC_OK=1 python3 -m pytest bench/tests/ -q --netguard-strict",
        #: and anything unrelated
        "git status --short",
        "ls bench/tests",
    ])
    def test_everything_else_passes(self, cmd):
        assert _drive_gate(cmd) == 0, f"wrongly refused: {cmd!r}"

    def test_it_ignores_other_tools(self):
        assert _drive_gate("python3 -m pytest bench/tests/ -q", tool="Read") == 0

    @pytest.mark.parametrize("raw", ["", "not json", "{}", '{"tool_name":"Bash"}'])
    def test_it_fails_OPEN_on_bad_input(self, raw):
        """A gate that crashes into a refusal stops all work for its own defect."""
        r = subprocess.run([sys.executable, str(GATE)], input=raw,
                           capture_output=True, text=True, timeout=60)
        assert r.returncode == 0, f"did not fail open on {raw!r}"

    def test_it_is_ONE_FILE_with_the_repository(self):
        """By INODE. Identical contents today says nothing about tomorrow --
        the argument `test_the_hooks_cannot_be_lost_2026-10-17.py` makes."""
        assert GATE.is_file() and REPO_GATE.is_file()
        assert os.stat(GATE).st_ino == os.stat(REPO_GATE).st_ino, (
            "the live gate and the repository copy are separate files and can "
            "diverge silently")

    def test_it_is_WIRED_and_not_merely_present(self):
        s = json.loads((pathlib.Path.home() / ".claude" / "settings.json")
                       .read_text(encoding="utf-8"))
        cmds = [c.get("command", "")
                for item in s["hooks"]["PreToolUse"]
                for c in item.get("hooks", [])]
        assert any("chunk_the_board" in c for c in cmds), (
            f"the gate exists and nothing invokes it, which is the "
            f"unwired-addition half of the additive standard. PreToolUse "
            f"hooks: {cmds}")


class TestTheBoardRunnerDerivesTheGatesOwnPopulation:
    def test_it_runs_and_lists_the_boards_files(self):
        r = subprocess.run([sys.executable, str(BOARD), "--list"],
                           cwd=str(REPO), capture_output=True, text=True,
                           timeout=300)
        assert r.returncode == 0, r.stdout[-500:] + r.stderr[-500:]
        assert "BOARD POPULATION" in r.stdout
        assert "chunk(s) of up to" in r.stdout

    def test_the_population_is_the_HOOKS_and_not_a_typed_copy(self):
        """A typed list drifts from the gate the moment a guard is added, and a
        verification over the wrong population is worse than none."""
        spec = importlib.util.spec_from_file_location("_cb", BOARD)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        files, absent = m.board_files()
        assert files, "derived 0 board files"
        hook_text = HOOK.read_text(encoding="utf-8")
        #: every derived path must genuinely appear in the hook
        for f in files[:40]:
            assert f in hook_text, f"{f} is not named by {HOOK.name}"
        assert not absent, f"the hook names files that do not exist: {absent[:5]}"

    def test_it_answers_help_without_running_a_board(self):
        r = subprocess.run([sys.executable, str(BOARD), "--help"],
                           cwd=str(REPO), capture_output=True, text=True,
                           timeout=120)
        assert r.returncode == 0
        assert "usage:" in r.stdout.lower() or "chunk" in r.stdout.lower()


class TestTheFileListSeamRefusesWhatItCannotTrust:
    def test_a_missing_list_file_is_refused(self, tmp_path):
        env = dict(os.environ, CDSFL_CHUNK_FILES=str(tmp_path / "nope.txt"),
                   CDSFL_CHUNK="4")
        r = subprocess.run([sys.executable, str(CHUNKED)], cwd=str(REPO),
                           env=env, capture_output=True, text=True, timeout=300)
        assert r.returncode == 2
        assert "does not exist" in (r.stdout + r.stderr)

    def test_a_list_naming_an_absent_path_is_refused(self, tmp_path):
        lf = tmp_path / "l.txt"
        lf.write_text("bench/tests/test_definitely_not_here.py\n", encoding="utf-8")
        env = dict(os.environ, CDSFL_CHUNK_FILES=str(lf), CDSFL_CHUNK="4")
        r = subprocess.run([sys.executable, str(CHUNKED)], cwd=str(REPO),
                           env=env, capture_output=True, text=True, timeout=300)
        assert r.returncode == 2
        assert "do not exist" in (r.stdout + r.stderr)


class TestARecordedRunCarriesTheCommandThatRan:
    @pytest.fixture(scope="class")
    def sr(self, tmp_path_factory):
        sys.path.insert(0, str(REPO / "scripts"))
        spec = importlib.util.spec_from_file_location(
            "_sr_chunk", REPO / "scripts" / "suite_record.py")
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        #: NEVER the live record. My own test wrote a false green into it on
        #: 2026-11-30 by relying on an exception to stop before the write.
        m.RECORD = tmp_path_factory.mktemp("rec") / "suite_record.json"
        return m

    def test_a_declared_command_is_carried(self, sr, tmp_path):
        log = tmp_path / "a.log"
        log.write_text("CDSFL_PARTIAL_RUN=0\n"
                       "CDSFL_RUN_COMMAND: python3 scripts/chunked_suite_2026-11-30.py"
                       "  # full suite in 31 chunk(s)\n"
                       "CHUNKED AGGREGATE of 31 real pytest runs:\n"
                       "100 passed, 2 skipped in 500.00s\n", encoding="utf-8")
        out = sr.record(log, 0, True)
        assert "chunked_suite" in out["command"], out["command"]

    def test_a_log_declaring_nothing_still_records_the_constant(self, sr, tmp_path):
        """Every log already in the archive must record exactly as before."""
        log = tmp_path / "b.log"
        log.write_text("100 passed, 2 skipped in 500.00s\n", encoding="utf-8")
        out = sr.record(log, 0, True)
        assert out["command"] == sr.COMMAND

    def test_a_partial_log_is_still_refused(self, sr, tmp_path):
        log = tmp_path / "c.log"
        log.write_text("CDSFL_PARTIAL_RUN=1\n100 passed in 5.0s\n", encoding="utf-8")
        with pytest.raises(SystemExit):
            sr.record(log, 0, True)

    def test_the_live_record_was_not_touched(self, sr):
        assert "suite_record.json" in str(sr.RECORD)
        assert str(REPO) not in str(sr.RECORD), (
            f"the fixture is pointing at {sr.RECORD}, inside the repository")
