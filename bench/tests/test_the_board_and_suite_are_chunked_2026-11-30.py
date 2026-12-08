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
import ast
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


class TestTheBoardCostProducerRuns:
    """`scripts/why_board_cost_grows_2026-12-07.py` must RUN, not merely exist.

    WHY THIS CLASS EXISTS AT ALL. He asked on 2026-12-07 why board cost keeps
    growing, and `measured-rate-travels-with-its-script` makes the producer for
    every figure quoted in that answer part of the answer. A committed producer
    that nothing executes is then the unwired-addition half of the additive
    standard, and this project has a ratchet that says so:
    `test_an_unreached_producer_set_cannot_grow_2026-11-08.py` refused the board
    with "1 producer(s) are reached by NO test" before this class was written.
    That refusal was reproduced deliberately rather than pre-empted, so the
    ratchet is known to bite rather than assumed to.

    IT EXECUTES RATHER THAN GREPS. The ratchet's own predicate is TEXTUAL -- it
    asks whether a producer's name appears in any test -- so a mention would
    satisfy it while proving nothing. `execute-do-not-grep` is a standing rule
    of this project and the ratchet's own docstring records that a producer
    which stops running keeps its mention and passes.

    THE COST IS STATED. Running the producer takes about 7 s, and that is 7 s
    added to every future board and suite run. It is paid because the figures
    it reproduces are the ones a retirement decision rests on.

    IT SKIPS RATHER THAN FAILS ON A FRESH CLONE. The producer reads
    `.cdsfl_tmp/precommit_durations.jsonl`, which is unversioned by design, so
    a clone cannot have it. A guard that fails for an absent-by-design input
    reports a defect that cannot exist.
    """

    PRODUCER = REPO / "scripts" / "why_board_cost_grows_2026-12-07.py"
    LEDGER = REPO / ".cdsfl_tmp" / "precommit_durations.jsonl"

    def test_it_is_in_this_checkout(self):
        assert self.PRODUCER.is_file(), (
            f"the producer for the 2026-12-07 board-cost figures is missing: "
            f"{self.PRODUCER}")

    def test_it_answers_help_without_writing(self):
        """A producer must be safe to invoke bare, and `--help` must not write.

        A script of this project once wrote to the tree on `--help`; that is why
        the tree is compared before and after rather than trusted.
        """
        before = subprocess.run(["git", "status", "--porcelain"], cwd=str(REPO),
                                capture_output=True, text=True).stdout
        r = subprocess.run([sys.executable, str(self.PRODUCER), "--help"],
                           cwd=str(REPO), capture_output=True, text=True,
                           timeout=120)
        assert r.returncode == 0, f"--help exited {r.returncode}: {r.stderr[-400:]}"
        assert "usage:" in (r.stdout + r.stderr), "no usage line in --help"
        after = subprocess.run(["git", "status", "--porcelain"], cwd=str(REPO),
                               capture_output=True, text=True).stdout
        assert before == after, (
            "--help changed the working tree; a producer must be read-only")

    def test_it_runs_and_reports_the_decomposition(self):
        """The substantive execution. Asserts the SHAPE of the answer, not the
        values: the ledger is unversioned and grows by a row per board, so
        pinning a figure here would redden on the next board and teach nobody
        anything."""
        if not self.LEDGER.is_file():
            pytest.skip("the board ledger is unversioned by design and is not "
                        "in this checkout")
        r = subprocess.run([sys.executable, str(self.PRODUCER)], cwd=str(REPO),
                           capture_output=True, text=True, timeout=600)
        out = r.stdout + r.stderr
        assert r.returncode == 0, f"exited {r.returncode}:\n{out[-1200:]}"
        for needed in ("THE DECOMPOSITION", "SHARE OF LOG GROWTH",
                       "guard ratio", "s/guard ratio",
                       "TIME TO A GREEN VERDICT", "THE 2 HONEST LIMITS"):
            assert needed in out, (
                f"the producer ran but did not report {needed!r}:\n"
                f"{out[-1200:]}")

    def test_it_reports_both_routes_for_every_interval(self):
        """The 21 April 2026 two-tool rule, checked as an OUTCOME. Every
        proportion it prints must carry both a Wilson and a Clopper-Pearson
        interval with a stated route agreement."""
        if not self.LEDGER.is_file():
            pytest.skip("the board ledger is not in this checkout")
        r = subprocess.run([sys.executable, str(self.PRODUCER)], cwd=str(REPO),
                           capture_output=True, text=True, timeout=600)
        out = r.stdout
        wilson = out.count("Wilson")
        cp = out.count("Clopper-Pearson")
        assert wilson >= 3 and wilson == cp, (
            f"{wilson} Wilson interval(s) against {cp} Clopper-Pearson: every "
            f"proportion must carry both routes")
        assert out.count("2 routes agree to") >= 2 * wilson, (
            "an interval is printed without naming its route agreement")

    def test_the_pinned_board_cannot_drift_from_the_run_it_describes(self):
        """The producer pins one real board's 64 chunk durations. A first
        version of that tuple carried 8 values that were never observed -- read
        only as far as chunk 60 and the rest filled from memory. The producer
        asserts its own sum against the board's recorded total for that reason,
        and this test requires that assertion to be present and to hold."""
        src = self.PRODUCER.read_text(encoding="utf-8")
        assert "7309.7" in src, (
            "the producer no longer asserts its pinned chunk durations against "
            "the board's recorded total, so a hand edit could drift silently")
        spec = importlib.util.spec_from_file_location("bcp", self.PRODUCER)
        mod = importlib.util.module_from_spec(spec)
        saved = sys.argv[:]
        sys.argv = ["bcp"]
        try:
            spec.loader.exec_module(mod)
        finally:
            sys.argv = saved
        chunks = mod.CHUNK_SECONDS_2026_12_07
        assert len(chunks) == 64, f"{len(chunks)} pinned chunks, not 64"
        assert abs(sum(chunks) - 7309.7) < 0.05, (
            f"the pinned durations sum to {sum(chunks):.1f}s against the "
            f"board's recorded 7309.7s")

class TestADerivedResumePositionIsVettedOnThisRouteToo:
    """★ THE SECOND ROUTE INTO AN UNVETTED RESUME, 2026-12-08.

    `scripts/chunked_suite_2026-11-30.py` lowers an `auto` resume to chunk 1
    when chunks below it have no outcome at the CURRENT source digest, and
    exempts an EXPLICIT `CDSFL_CHUNK_START=<n>` because that is the operator's
    decision. `chunked_board --resume-from auto` RESOLVES the position itself
    and then sets `env["CDSFL_CHUNK_START"]` to a NUMBER -- so a position this
    script derived reached the runner wearing the operator's clothes, and the
    downgrade was bypassed on this route alone.

    THAT IS THE SHAPE THE FREE PANEL CAUGHT ON 2026-12-07 -- the partial-exit
    repair closed `partial` and left `red` -- so it is closed here rather than
    left for a panel to find a second time.
    """

    def _board(self):
        spec = importlib.util.spec_from_file_location("board_vet_probe", BOARD)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def test_the_vet_exists_and_passes_a_position_it_cannot_fault(self):
        mod = self._board()
        assert hasattr(mod, "vet_resume_position"), (
            "chunked_board has no vet, so a derived position still reaches the "
            "runner as an explicit one")
        files = [f"bench/tests/test_x{i}.py" for i in range(12)]
        got, why = mod.vet_resume_position(1, files, 6)
        assert got == 1 and why == "", (got, why)

    def test_a_derived_position_over_an_uncovered_chunk_is_lowered(self,
                                                                   tmp_path,
                                                                   monkeypatch):
        """EXECUTED against a real, isolated coverage ledger."""
        monkeypatch.setenv("CDSFL_CHUNK_LOGDIR", str(tmp_path))
        mod = self._board()
        files = [f"bench/tests/test_x{i}.py" for i in range(12)]
        #: the ledger is EMPTY, so chunk 1 has no outcome at any digest
        got, why = mod.vet_resume_position(2, files, 6)
        assert got == 1, (got, why)
        assert "no known outcome" in why, why

    def test_a_derived_position_whose_earlier_chunks_are_covered_is_kept(
            self, tmp_path, monkeypatch):
        """THE SAVING MUST SURVIVE. A vet that always answers 1 is a removal."""
        import json
        monkeypatch.setenv("CDSFL_CHUNK_LOGDIR", str(tmp_path))
        mod = self._board()
        suite = importlib.util.spec_from_file_location(
            "sr_for_board_vet", REPO / "scripts" / "suite_record.py")
        sr = importlib.util.module_from_spec(suite)
        suite.loader.exec_module(sr)
        files = [f"bench/tests/test_x{i}.py" for i in range(12)]
        (tmp_path / sr.LEDGER_NAME).write_text(json.dumps({
            "index": 1, "n_chunks": 2, "chunk_size": 6,
            "population": sr.population_digest(files),
            "digest": sr.source_digest(), "unknown": False,
            "counts": {"passed": 3}}) + "\n", encoding="utf-8")
        got, why = mod.vet_resume_position(2, files, 6)
        assert got == 2 and why == "", (got, why)

    def test_the_import_does_not_resolve_a_resume_as_a_side_effect(self,
                                                                   monkeypatch,
                                                                   capsys):
        """`chunked_suite` resolves CDSFL_CHUNK_START AT IMPORT.

        Importing it while that variable reads `auto` would print a second,
        contradictory `[cy]` line from inside a vet. The vet forces the
        variable to its own default across the import and restores it.
        """
        monkeypatch.setenv("CDSFL_CHUNK_START", "auto")
        mod = self._board()
        capsys.readouterr()
        files = [f"bench/tests/test_x{i}.py" for i in range(12)]
        mod.vet_resume_position(1, files, 6)
        err = capsys.readouterr().err
        assert "CDSFL_CHUNK_START=auto -> chunk" not in err, err
        assert os.environ.get("CDSFL_CHUNK_START") == "auto", (
            "the vet did not restore the variable it borrowed")

    def test_the_call_site_uses_the_vetted_position_not_the_raw_one(self):
        """BY AST: a vet whose result is discarded is decorative."""
        tree = ast.parse(BOARD.read_text(encoding="utf-8"))
        calls = [n for n in ast.walk(tree)
                 if isinstance(n, ast.Call)
                 and isinstance(n.func, ast.Name)
                 and n.func.id == "vet_resume_position"]
        assert len(calls) == 1, f"{len(calls)} call sites, expected 1"
        assigns = [n for n in ast.walk(tree)
                   if isinstance(n, ast.Assign)
                   and "vet_resume_position" in ast.unparse(n.value)]
        assert assigns, "the vet is called and its result assigned nowhere"
        #: and the env var handed to the runner must come from `_idx`, which the
        #: vet is allowed to lower -- not from a separately kept raw value
        src = BOARD.read_text(encoding="utf-8")
        assert 'env["CDSFL_CHUNK_START"] = str(a.resume_from)' in src, src[:0]
        assert "a.resume_from = _idx" in src


class TestTheResumeCostProducerAndItsHarnessAreReached:
    """★ `additive-standard`'s SYMMETRIC HALF: an addition nothing reaches is
    not additive either. Both scripts added on 2026-12-08 were reached by 0
    tests when written, which is the same debt that made
    `TestTheBoardCostProducerRuns` necessary 1 day earlier.

    THEY ARE WIRED HERE AND NOT IN
    `test_this_batchs_producers_execute_2026-11-30.py`, WHICH ALREADY HOLDS
    THAT MECHANISM, FOR 1 MEASURED REASON: that file is NOT in
    `hooks/pre-commit`'s declared `GUARDS`, so a reach placed there is checked
    by the full suite and NOT by the board. This file is on the board. A guard
    that cannot refuse the commit it is written for is the shape this project
    records as a mechanism reaching no caller.
    """

    PRODUCER = REPO / "scripts" / "why_the_resume_never_recorded_2026-12-08.py"
    HARNESS = (REPO / "scripts"
               / "the_board_resume_vet_mutations_2026-12-08.py")

    def test_the_resume_cost_producer_runs_and_prints_its_framings(self):
        assert self.PRODUCER.is_file(), self.PRODUCER
        r = subprocess.run([sys.executable, str(self.PRODUCER)],
                           capture_output=True, text=True, cwd=str(REPO),
                           timeout=600)
        assert r.returncode == 0, (r.returncode, r.stderr[-800:])
        for anchor in ("FRAMING 1 -- EVERY board sweep",
                       "FRAMING 2 -- sweeps that BEGAN above chunk 1",
                       "FRAMING 3 -- sweeps that RAN THROUGH to the final chunk",
                       "FRAMING 3, SPLIT BY WHERE THE SWEEP STARTED"):
            assert anchor in r.stdout, (anchor, r.stdout[-600:])

    def test_the_producer_states_its_own_limit_rather_than_hiding_it(self):
        """A 2x2 of 4 must never be presented as significant.

        The figure is reported BECAUSE it is the cost; the mechanism rests on
        the z3 and execution evidence. A producer that printed the proportion
        without the caveat would invite exactly the flattering-measure reading
        this project has recorded 3 times.
        """
        r = subprocess.run([sys.executable, str(self.PRODUCER)],
                           capture_output=True, text=True, cwd=str(REPO),
                           timeout=600)
        assert "TOO SMALL to be significant" in r.stdout, r.stdout[-600:]
        assert "Fisher exact" in r.stdout, r.stdout[-600:]
        #: and the 2 routes must AGREE, not merely both be printed
        assert "2 routes agree to" in r.stdout, r.stdout[-600:]

    def test_the_second_route_harness_is_reached_by_help(self):
        """`--help` ONLY, and the reason is stated rather than hidden.

        The harness runs 6 pytest invocations and WRITES to a tracked file
        before restoring it. Executing its main path from inside a guard would
        be pytest inside pytest against a mutating tree, and the measured
        heavy-work budget on this machine is 1 concurrent process. Its main
        path is exercised by hand and its output recorded in the batch.
        """
        assert self.HARNESS.is_file(), self.HARNESS
        r = subprocess.run([sys.executable, str(self.HARNESS), "--help"],
                           capture_output=True, text=True, cwd=str(REPO),
                           timeout=120)
        assert r.returncode == 0, (r.returncode, r.stderr[-400:])
        #: `--help` PRINTS THE DOCSTRING, not the run banner, and asserting the
        #: banner here was my own error -- caught by running the test rather
        #: than by reading it. The anchor is what `--help` can actually
        #: establish: that the script loads, exits 0, and names its subject.
        assert "SECOND-ROUTE resume vet" in r.stdout, r.stdout[:400]
        assert "a mutation harness must derive its anchors" in r.stdout, (
            "the docstring no longer states WHY this is a second harness, "
            "which is the one thing a reader needs to not merge it into the "
            "first and blind it")

    def test_every_mutation_anchor_still_resolves_exactly_once(self):
        """★ THE TEST THAT EARNS ITS 2 SECONDS. A mutation whose anchor no
        longer matches tests NOTHING and the harness reports it as
        `[UNRESOLVED]` -- but only when somebody runs the harness. This makes
        the staleness refuse the BOARD instead, so an edit to
        `chunked_board_2026-11-30.py` that moves a mutated line cannot quietly
        disarm the guard on the second resume route.
        """
        spec = importlib.util.spec_from_file_location(
            "board_vet_mutations_probe", self.HARNESS)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        assert mod.MUTATIONS, "the harness declares 0 mutations"
        for name, path, anchor, _repl, _reverts in mod.MUTATIONS:
            src = pathlib.Path(path).read_text(encoding="utf-8")
            n = src.count(anchor)
            assert n == 1, (
                f"{name}: its anchor resolves {n} times in "
                f"{pathlib.Path(path).name}, so that mutation would test "
                f"nothing")
