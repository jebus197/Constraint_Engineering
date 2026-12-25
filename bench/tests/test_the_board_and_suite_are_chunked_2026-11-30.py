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


#: Since 2026-12-23 a whole run also needs his own words. The tests below ask what is
#: CHUNKED, so each hands the gate a made-up session record in which he asked for both.
#: Whose words count has its own class: `TestAWholeRunStartsOnlyOnHisOwnWords`.
HE_TYPED = "yes, run the board and then the full suite, chunked"
HE_ASKED = f'# BOARD-AGREED: "{HE_TYPED}"\n# SUITE-AGREED: "{HE_TYPED}"\n'


def _typed(text, when="2026-12-23T08:03:07.940Z") -> dict:
    """A session-record row for a message he typed, as the app writes it."""
    return {"type": "user", "timestamp": when, "origin": {"kind": "human"},
            "message": {"role": "user", "content": text}}


def _run_gate(hook, command: str, tool: str = "Bash", asked: bool = True):
    """The gate as the app runs it, for a command he has (or has not) asked for.

    His words carry a date no run can follow. The gate reads this project's own records,
    and a green run uses up every permission given before it.
    """
    with tempfile.TemporaryDirectory() as d:
        record = pathlib.Path(d) / "session.jsonl"
        record.write_text(json.dumps(_typed(HE_TYPED, "2099-01-01T00:00:00Z")) + "\n",
                          encoding="utf-8")
        payload = json.dumps({"tool_name": tool, "transcript_path": str(record),
                              "tool_input": {"command": HE_ASKED * asked + command}})
        return subprocess.run([sys.executable, str(hook)], input=payload, cwd=REPO,
                              capture_output=True, text=True, timeout=60)


def _drive_gate(command: str, tool: str = "Bash") -> int:
    return _run_gate(GATE, command, tool).returncode


def _limit_is_stated(stdout: str) -> str:
    """"OK", or a reason the resume producer failed to state its own limit.

    ★ ONE DEFINITION, TWO CALLERS, fix list item 15 / `pf:a3b9d3616c88`,
    2026-12-12. `scripts/why_the_resume_never_recorded_2026-12-08.py` prints a
    2x2 of recorded-versus-not by resume start position. Its arms come from
    `$TMPDIR/suite_chunked_coverage.jsonl`, which is UNVERSIONED: any reboot or
    temp sweep empties an arm, and a 2x2 with an empty margin has no exact test
    defined on it. The producer is RIGHT to decline one -- what was wrong was
    that it declined in SILENCE, while this guard asserted the computed
    branch's 3 strings unconditionally and so refused commits for correct
    behaviour. `a guard accusing correct code`.

    THE RULE: the caveat is owed whichever branch runs, and the producer must
    then EITHER report the exact test on 2 agreeing routes OR say in as many
    words that no test is defined on an empty margin. Never both -- 2 branches
    printing at once would make the disjunction a tautology -- and never
    neither, because silence leaves a reader unable to tell an absent
    MEASUREMENT from a null RESULT.
    """
    if "2x2 recorded/not by start position" not in stdout:
        return "NO 2x2: the producer no longer prints the table this rule governs"
    if "TOO SMALL to be significant" not in stdout:
        return ("NO CAVEAT: the 2x2 was printed without the small-n caveat, which "
                "is the flattering-measure reading this project has recorded 3 times")
    computed = "2 routes agree to" in stdout
    declined = "Fisher exact: NOT COMPUTED" in stdout
    if computed and declined:
        return ("BOTH branches printed, so this rule can no longer tell them apart "
                "and would pass vacuously")
    if not (computed or declined):
        return ("SILENT: the 2x2 was printed and nothing was said about whether an "
                "exact test was computed")
    if computed:
        for needed in ("Fisher exact, 2-sided, closed form",
                       "Fisher exact, 2-sided, scipy"):
            if needed not in stdout:
                return (f"COMPUTED ON 1 ROUTE: {needed!r} is absent, so the "
                        "2-route rule is unmet")
        return "OK"
    for needed in ("one arm of the 2x2 is EMPTY", "THE LEDGER IS UNVERSIONED"):
        if needed not in stdout:
            return (f"DECLINED WITHOUT ITS REASON: {needed!r} is absent, so an "
                    "empty arm reads as a finding about the world")
    return "OK"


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

class TestTheStarterHandsTheRunnerWhatWasAsked:
    """★ 1 RESOLVER, NOT 2. This script used to work out `--resume-from auto` itself
    and hand the runner a NUMBER, so a position nothing but the script had chosen
    arrived looking like the operator's own, and a second check was needed here to
    undo that. Since 2026-12-23 it hands on what was asked and the runner settles it.
    """

    @pytest.mark.parametrize("argv, start, only", [
        ([], "1", None),
        (["--resume-from", "auto"], "auto", None),
        (["--resume-from", "AUTO"], "auto", None),
        (["--resume-from", "7"], "7", None),
        (["--only", "3,5"], "1", "3,5"),
    ])
    def test_what_the_runner_is_given(self, tmp_path, monkeypatch, argv, start, only):
        import types
        spec = importlib.util.spec_from_file_location("board_handoff_probe", BOARD)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        given = {}
        monkeypatch.delenv("CDSFL_CHUNK_ONLY", raising=False)
        monkeypatch.setattr(mod, "STATE", tmp_path / "state.json")
        monkeypatch.setattr(mod.subprocess, "run", lambda *_a, env, **_k: (
            given.update(env), types.SimpleNamespace(returncode=0))[1])
        assert mod.main([*argv, "--chunk", "6"]) == 0
        assert given["CDSFL_CHUNK_START"] == start
        assert given.get("CDSFL_CHUNK_ONLY") == only
        assert given["CDSFL_CHUNK"] == "6"
        assert given["CDSFL_CHUNK_STOP_ON_FAIL"] == "1", "it would not pause"
        #: THE BOARD'S OWN LIST, ALWAYS: without it the runner takes the full suite.
        assert pathlib.Path(given["CDSFL_CHUNK_FILES"]).read_text(
            encoding="utf-8").split() == mod.board_files()[0]


class TestTheProjectIsPutInOrderFirst:
    """Most tests on record as failing said that a file made from other files had not
    been made again, or that a new file broke a written rule. The step before a run
    does the first and asks the second, and it has to SAY what it could not do: a step
    that fails in silence would send a run into the same red it exists to prevent.
    """
    READY = REPO / "scripts" / "ready_for_a_run_2026-12-23.py"

    @pytest.fixture()
    def ready(self, tmp_path):
        spec = importlib.util.spec_from_file_location("ready_probe", self.READY)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.REPO = tmp_path
        (tmp_path / "scripts").mkdir()
        (tmp_path / "source.txt").write_text("1")
        (tmp_path / "scripts" / "make.py").write_text(
            "import pathlib\n"
            "pathlib.Path('made.txt').write_text(pathlib.Path('source.txt').read_text())\n")
        (tmp_path / "scripts" / "crash.py").write_text("raise SystemExit(3)\n")
        (tmp_path / "scripts" / "refuse.py").write_text("print('REFUSED: no answer')\n")
        for args in (["init", "-q"], ["add", "-A"],
                     ["-c", "user.name=t", "-c", "user.email=t@example.invalid",
                      "commit", "-qm", "x"]):
            subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)
        return mod

    def test_a_stale_file_is_made_again_and_a_current_one_is_left(self, ready, capsys):
        rows = (("the copy", ("scripts/make.py",)),)
        assert ready.rebuild(rows) == []
        assert "rebuilt" in capsys.readouterr().out
        assert ready.rebuild(rows) == []
        assert "in order" in capsys.readouterr().out, "a 2nd run changed something"
        (ready.REPO / "source.txt").write_text("2")
        assert ready.rebuild(rows) == []
        assert "rebuilt" in capsys.readouterr().out
        assert (ready.REPO / "made.txt").read_text() == "2"

    def test_what_could_not_be_done_is_named(self, ready, monkeypatch, capsys):
        monkeypatch.setattr(ready, "REBUILDS", tuple(
            (name, (f"scripts/{name}.py",)) for name in ("crash", "refuse", "absent", "make")))
        monkeypatch.setattr(ready.rebuild, "__defaults__", (ready.REBUILDS,))
        assert ready.main(["--rebuild"]) == 1
        said = capsys.readouterr().out
        assert "NOT READY: 3 thing(s)" in said
        for name in ("crash", "refuse", "absent"):
            assert f"- {name}: scripts/{name}.py" in said
        assert (ready.REPO / "made.txt").is_file(), "it stopped at the first one"

    def test_a_broken_rule_is_named_and_only_changed_scripts_are_tried(self, ready, capsys):
        (ready.REPO / "test_rules.py").write_text(
            "import pathlib, pytest\n"
            "def test_every_script_says_hello():\n"
            "    bad = [p.name for p in pathlib.Path('scripts').glob('*.py')\n"
            "           if p.name.startswith('new') and 'hello' not in p.read_text()]\n"
            "    assert not bad\n"
            "@pytest.mark.parametrize('name', [p.name for p in\n"
            "                                  pathlib.Path('scripts').glob('*.py')])\n"
            "def test_1_script(name):\n"
            "    print('TRIED', name)\n"
            "    assert name != 'crash.py', 'an old script was tried again'\n")
        ask = lambda: ready.rules(("test_rules.py::test_every_script_says_hello",),  # noqa: E731
                                  ("test_rules.py::test_1_script",))
        assert ask() == []
        (ready.REPO / "scripts" / "new.py").write_text("print('hello')\n")
        assert ask() == []
        assert "1 new or changed script(s)" in capsys.readouterr().out
        (ready.REPO / "scripts" / "new.py").write_text("print('hi')\n")
        assert len(ask()) == 1
        assert "new.py" in capsys.readouterr().out, "the refusal does not name the file"

    def test_every_program_and_every_rule_it_names_exists(self):
        """A rule whose test was renamed would refuse every commit, or ask nothing."""
        spec = importlib.util.spec_from_file_location("ready_real", self.READY)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        assert len(mod.REBUILDS) >= 5 and len(mod.RULES) >= 5
        for _what, (script, *_args) in mod.REBUILDS:
            assert (REPO / script).is_file(), script
        #: Its own test goes red after every closed ticket, unless this made it again.
        assert "scripts/build_his_drilldown_list_2026-11-26.py" in {
            script for _what, (script, *_args) in mod.REBUILDS}
        for asked in (*mod.RULES, *mod.RULES_FOR_1_SCRIPT):
            path, *names = asked.split("::")
            nodes = ast.parse((REPO / path).read_text(encoding="utf-8")).body
            for name in names:
                here = [n for n in nodes if getattr(n, "name", None) == name]
                assert here, f"{path} holds no {name}"
                nodes = getattr(here[0], "body", [])

    @pytest.mark.parametrize("staged, answer, asked, ends", [
        ("scripts/new.py", 1, "--rules", "refused: rules-for-new-files"),
        ("scripts/new.py", 0, "--rules", "went on"),
        ("experimental_notes/new.md", 1, "--rules", "refused: rules-for-new-files"),
        ("hooks/pre-commit", 1, "--rules", "refused: rules-for-new-files"),
        ("resources/record.json", 1, "", "went on"),
        ("scripts/new.py", None, "", "went on"),
    ])
    def test_a_commit_that_breaks_a_rule_is_refused(self, tmp_path, staged, answer, asked, ends):
        """The commit check's own lines, run by its own shell. A commit that holds only
        records is not asked, and a tree without the program is not refused for it."""
        hook = HOOK.read_text(encoding="utf-8")
        lines = hook[hook.index("# >>> CDSFL rules for new files"):
                     hook.index("# <<< CDSFL rules for new files")]
        for name in ("scripts", str(pathlib.PurePath(staged).parent)):
            (tmp_path / name).mkdir(exist_ok=True)
        if answer is not None:
            (tmp_path / "scripts" / self.READY.name).write_text(
                "import pathlib, sys\n"
                "pathlib.Path('asked.txt').write_text(' '.join(sys.argv[1:]))\n"
                f"raise SystemExit({answer})\n")
        (tmp_path / staged).write_text("anything\n")
        for args in (["init", "-q"], ["add", staged]):
            subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)
        r = subprocess.run(
            ["sh", "-c", "trap '[ -z \"$CDSFL_REFUSAL\" ] || echo \"refused: $CDSFL_REFUSAL\"'"
             f" EXIT\n{lines}\necho went on"], cwd=tmp_path, capture_output=True, text=True)
        said = tmp_path / "asked.txt"
        assert (r.stdout.strip(), r.returncode, said.read_text() if said.is_file() else "") == (
            ends, int("refused" in ends), asked), r.stderr

    @pytest.mark.parametrize("argv, asked", [([], True), (["--only", "3"], False)])
    def test_the_boards_starter_waits_for_it(self, monkeypatch, tmp_path, argv, asked):
        import types
        spec = importlib.util.spec_from_file_location("board_ready_probe", BOARD)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        ran = []
        monkeypatch.setattr(mod, "STATE", tmp_path / "state.json")
        monkeypatch.setattr(mod.subprocess, "run", lambda cmd, **_k: (
            ran.append(pathlib.Path(cmd[1] if cmd[1] != "-u" else cmd[2]).name),
            types.SimpleNamespace(returncode=int(self.READY.name in ran[-1])))[1])
        code = mod.main(argv)
        if asked:
            assert (code, ran) == (2, [self.READY.name]), "it started all the same"
        else:
            assert self.READY.name not in ran and ran, ran

    @pytest.mark.parametrize("env, asked", [
        ({}, True), ({"CDSFL_CHUNK_ONLY": "3"}, False), ({"CDSFL_CHUNK_FILES": "LIST"}, False)])
    def test_the_suites_runner_waits_for_it(self, monkeypatch, tmp_path, env, asked):
        """Stopped right behind the question, so that no test file is ever started."""
        import types
        listed = tmp_path / "files.txt"
        listed.write_text(f"{pathlib.Path(__file__).resolve().relative_to(REPO)}\n")
        monkeypatch.setenv("CDSFL_CHUNK_STOP_ON_FAIL", "1")
        monkeypatch.setenv("CDSFL_CHUNK_LOGDIR", str(tmp_path))
        for name in ("CDSFL_CHUNK_ONLY", "CDSFL_CHUNK_FILES", "CDSFL_CHUNK_START"):
            monkeypatch.delenv(name, raising=False)
        for name, value in env.items():
            monkeypatch.setenv(name, value.replace("LIST", str(listed)))
        spec = importlib.util.spec_from_file_location("suite_ready_probe", CHUNKED)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        class Past(Exception):
            pass

        ran, really = [], subprocess.run

        def not_ready(cmd, **kw):
            """Answers for the step before a run only: `main()` starts other programs too."""
            if self.READY.name not in str(cmd):
                return really(cmd, **kw)
            ran.append(self.READY.name)
            return types.SimpleNamespace(returncode=1, stdout="", stderr="")

        for name, stand_in in (("population_digest", lambda _files: (_ for _ in ()).throw(Past())),
                               ("headroom_mib", lambda: 6000.0),
                               ("floor_fits_machine", lambda *_a: True)):
            monkeypatch.setattr(mod, name, stand_in)
        monkeypatch.setattr(mod.subprocess, "run", not_ready)
        if asked:
            assert mod.main() == 2 and ran == [self.READY.name]
        else:
            with pytest.raises(Past):
                mod.main()
            assert ran == []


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

    def _run_over(self, tmp_path, starts):
        """The real producer over a SEALED ledger: 1 sweep per start position.

        ★ SEALED 2026-12-23. These tests read the machine's own ledger, which a
        restart clears: the power cut of December emptied it and both refused the
        board with no defect present. The question here is whether the PRODUCER is
        right, so it gets a fixed input; `starts` empty means no ledger at all.
        """
        if starts:
            (tmp_path / "suite_chunked_coverage.jsonl").write_text("".join(
                json.dumps({"index": i, "n_chunks": 3, "chunk_size": 6,
                            "population": "p", "digest": f"d{k}", "unknown": 0,
                            "elapsed": 10.0}) + "\n"
                for k, lo in enumerate(starts) for i in range(lo, 4)))
        return subprocess.run([sys.executable, str(self.PRODUCER)],
                              capture_output=True, text=True, cwd=str(REPO),
                              env={**os.environ, "CDSFL_CHUNK_LOGDIR": str(tmp_path)},
                              timeout=600)

    def test_with_no_ledger_it_says_so_and_reports_no_result(self, tmp_path):
        r = self._run_over(tmp_path, ())
        assert r.returncode == 2 and "NO LEDGER" in r.stderr, (r.returncode, r.stderr)

    def test_the_resume_cost_producer_runs_and_prints_its_framings(self, tmp_path):
        assert self.PRODUCER.is_file(), self.PRODUCER
        r = self._run_over(tmp_path, (1, 1, 2))
        assert r.returncode == 0, (r.returncode, r.stderr[-800:])
        for anchor in ("FRAMING 1 -- EVERY board sweep",
                       "FRAMING 2 -- sweeps that BEGAN above chunk 1",
                       "FRAMING 3 -- sweeps that RAN THROUGH to the final chunk",
                       "FRAMING 3, SPLIT BY WHERE THE SWEEP STARTED"):
            assert anchor in r.stdout, (anchor, r.stdout[-600:])

    @pytest.mark.parametrize("starts, branch", [
        ((1, 1, 2), "2 routes agree to"),
        ((1, 1), "Fisher exact: NOT COMPUTED")])
    def test_the_producer_states_its_own_limit_rather_than_hiding_it(
            self, tmp_path, starts, branch):
        """A 2x2 of 4 must never be presented as significant.

        The figure is reported BECAUSE it is the cost; the mechanism rests on
        the z3 and execution evidence. A producer that printed the proportion
        without the caveat would invite exactly the flattering-measure reading
        this project has recorded 3 times.

        ★ REPAIRED 2026-12-12, fix list item 15 / `pf:a3b9d3616c88`. This
        asserted the 3 strings below UNCONDITIONALLY, and all 3 are printed only
        when BOTH arms of the 2x2 are non-empty. The arms come from
        `$TMPDIR/suite_chunked_coverage.jsonl`, which is UNVERSIONED -- any reboot
        or temp sweep empties an arm -- so this guard, which sits ON THE COMMIT
        BOARD, refused commits whenever the producer CORRECTLY declined to compute
        a Fisher p on a table with an empty margin. `a guard accusing correct
        code`, the class the 2026-10-28 baseline measured at 9 of 36.

        THE PROPERTY IS A DISJUNCTION, and it is stricter than the old form in the
        direction that matters: whichever branch runs, the producer must STATE ITS
        LIMIT. It may print the exact test on 2 agreeing routes, or it may say in
        as many words that no test is defined on an empty margin -- it may never
        fall silent, and it may never print the 2x2 without the caveat. The repair
        is NOT to make the producer print a p-value it cannot compute.
        """
        r = self._run_over(tmp_path, starts)
        assert r.returncode == 0, (r.returncode, (r.stdout + r.stderr)[-900:])
        assert branch in r.stdout, f"the {starts} ledger did not reach its branch"
        verdict = _limit_is_stated(r.stdout)
        assert verdict == "OK", (
            f"{verdict}\n--- producer tail ---\n{r.stdout[-900:]}")

    def test_the_limit_predicate_catches_BOTH_degenerate_PRODUCERS(self):
        """★ THE CONTROL, AND WITHOUT IT THE DISJUNCTION ABOVE IS UNTESTABLE.

        A test that only ever sees outputs the producer gets right cannot tell a
        disjunction from a tautology
        (`a falsifier on a satisfied precondition proves nothing`).

        So the predicate is driven over 4 synthetic outputs instead, including
        the 2 degenerate ones the repair exists to refuse: SILENCE after the 2x2,
        and BOTH branches printing at once. The real-producer test above calls the
        same function, so the rule is written down once.
        """
        caveat = ("  2x2 recorded/not by start position: [[1, 0], [0, 0]]\n"
                  "  ! n is TOO SMALL to be significant, and that is stated\n")
        computed = (caveat
                    + "  Fisher exact, 2-sided, closed form : p = 1.000000\n"
                    + "  Fisher exact, 2-sided, scipy       : p = 1.000000"
                      "   (2 routes agree to 0.000e+00)\n")
        declined = (caveat
                    + "  Fisher exact: NOT COMPUTED -- one arm of the 2x2 is EMPTY "
                      "(started above chunk 1 has 0 sweeps), so the table has an "
                      "empty margin and no exact test is defined on it.\n"
                    + "  THE LEDGER IS UNVERSIONED: it lives under $TMPDIR\n")
        assert _limit_is_stated(computed) == "OK"
        assert _limit_is_stated(declined) == "OK"
        #: DEGENERATE 1 -- the HEAD behaviour, and the reason this guard was red:
        #: the producer printed nothing at all for an empty margin.
        assert _limit_is_stated(caveat).startswith("SILENT"), _limit_is_stated(caveat)
        #: DEGENERATE 2 -- both branches, which would make the disjunction vacuous.
        both = computed + declined
        assert _limit_is_stated(both).startswith("BOTH"), _limit_is_stated(both)
        #: and the caveat itself is still unconditional
        assert _limit_is_stated(
            computed.replace("TOO SMALL to be significant", "x")).startswith(
                "NO CAVEAT")
        assert _limit_is_stated(
            declined.replace("THE LEDGER IS UNVERSIONED", "x")).startswith(
                "DECLINED WITHOUT")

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
        assert "THE BOARD STARTER'S HAND-OFF" in r.stdout, r.stdout[:400]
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
        disarm the guard on what the starter hands the runner.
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


class TestTheBoardIsNeverAliasedToTheSuite:
    """★ `board-is-not-the-suite`, clause 1 -- founder ruling 2026-12-09.

    HIS WORDS: "The term 'board' does not mean the full suite. Any rename or
    alias that equates them is refused."

    WHAT THIS GUARDS AGAINST IS A THING I ACTUALLY DID, hours before he ruled.
    `scripts/suite_record.py` gained `REQUIRED_POPULATION = "board"` and a
    `covers_requirement()` that let a BOARD result satisfy a gate reading
    `resources/suite_record.json` -- an artefact whose every message calls its
    subject "the full-suite record". Both were removed the same hour. A label
    inside 1 slot is still 1 slot.

    The 2 populations, from their own declarations: the BOARD is the 373 files
    named in `GUARDS` in `hooks/pre-commit`; the SUITE is the 1016 `test_*.py`
    files under `bench/tests`. The board is a SUBSET of the suite, which is why
    an alias is so easy to write and so expensive -- 45.02 min against 4.77 h.
    """

    #: ★ NAMED SYMBOLS, NOT A SHAPE. A regex for "anything that looks like an
    #: alias" would accuse honest code -- `population_of()` MENTIONS both words
    #: and is exactly the function that makes the distinction visible. So this
    #: refuses the 2 specific symbols that were written, and any live code that
    #: declares a board population to SATISFY a suite requirement.
    FORBIDDEN = ("REQUIRED_POPULATION", "REQUIREMENT_AUTHORITY",
                 "covers_requirement")
    SURFACES = ("scripts/suite_record.py", "bench/board_budget.py",
                "scripts/chunked_suite_2026-11-30.py",
                "scripts/chunked_board_2026-11-30.py",
                "bench/reference_runner_v3.py", "bench/launcher_core.py",
                "hooks/chunk_the_board.py", "hooks/pre-commit")

    @pytest.mark.parametrize("rel", SURFACES)
    def test_no_live_code_equates_the_two_populations(self, rel):
        """A USE, not a mention: a comment naming the removed symbol is allowed.

        The removal comment in `suite_record.py` names `REQUIRED_POPULATION` to
        explain its own absence, and the first version of this check refused on
        that comment -- `a substring is not a call`, run backwards.
        """
        import re as _re
        p = REPO / rel
        if not p.is_file():
            pytest.skip(f"{rel} is not in this tree")
        body = p.read_text(encoding="utf-8", errors="replace")
        hits = []
        for name in self.FORBIDDEN:
            for pat in (rf"^{name}\s*=", rf"\{{{name}\}}", rf"\b{name}\s*\("):
                if _re.search(pat, body, _re.M):
                    hits.append(f"{name} ({pat})")
        assert not hits, (
            f"{rel} carries a LIVE USE of {hits}. Those symbols made a BOARD "
            f"result satisfy a SUITE requirement, which is the alias his "
            f"2026-12-09 ruling refuses. Report the conflict between the code "
            f"and the plan; do not bridge the 2 populations.")

    def test_the_scope_reader_exists_and_separates_them(self):
        """The REPLACEMENT must be present, or this class is a bare prohibition.

        `additive-standard`: removing the alias is only additive if what makes
        the distinction VISIBLE is wired and executed. `population_of` reads a
        record's own recorded command and says which population it covered.
        """
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "_suite_record_scope_probe", REPO / "scripts" / "suite_record.py")
        sr = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sr)
        assert hasattr(sr, "population_of"), (
            "scripts/suite_record.py no longer says which population a record "
            "covered, so a board result and a suite result read identically "
            "again -- which is how an agreed plan item got rewritten")
        assert not hasattr(sr, "covers_requirement"), (
            "covers_requirement is back: it let a board result satisfy a suite "
            "requirement")
        board = ("python3 scripts/chunked_suite_2026-11-30.py  "
                 "# CDSFL_CHUNK_FILES=/tmp/b.txt (64 chunk(s), NOT the full suite)")
        suite = ("python3 scripts/chunked_suite_2026-11-30.py  "
                 "# full suite in 170 chunk(s)")
        assert sr.population_of(board) == "board", (
            f"a scoped sweep classified as {sr.population_of(board)!r}. "
            f'"NOT the full suite" CONTAINS "full suite", so a classifier that '
            f"asks about the suite first calls a BOARD run a SUITE run -- the "
            f"`NOT FALSIFIED matched FALSIFIED` shape this project has already "
            f"paid for.")
        assert sr.population_of(suite) == "suite"
        assert sr.population_of("") == "unknown"

    def test_the_two_populations_are_measurably_different_sizes(self):
        """Not decoration: if these ever coincide the distinction is moot, and a
        reader of this file should see the numbers rather than trust the prose."""
        import re as _re
        m = _re.search(r'^GUARDS="(.*?)"', HOOK.read_text(encoding="utf-8"),
                       _re.S | _re.M)
        assert m, "hooks/pre-commit declares no GUARDS list"
        board = {x.strip() for x in m.group(1).split() if x.strip()}
        suite = {p.relative_to(REPO).as_posix()
                 for p in (REPO / "bench" / "tests").rglob("test_*.py")}
        assert board, "the board is empty"
        assert board < suite, (
            f"the board is not a strict subset of the suite: "
            f"{len(board)} board file(s), {len(suite)} suite file(s), "
            f"{len(board - suite)} board file(s) outside it")
        assert len(suite) > len(board) * 2, (
            f"board {len(board)} against suite {len(suite)}: these are supposed "
            f"to be a cheap gate and a milestone measurement, and if they have "
            f"converged the cost argument in his ruling no longer holds")
import shutil


# ========================================================================
# THE CHUNK GATE JUDGES WHAT ACTUALLY RUNS -- folded in 2026-12-15.
#
# Written by the `fable` seat in the joint round
# `joint_the_batch_and_the_heredoc_class_2026-12-15` as its own guard file.
# IT IS FOLDED HERE RATHER THAN LANDED AS A 371st BOARD FILE, because the
# board ceiling can only FALL (`bench/board_budget.BOARD_CEILING`) and a new
# guard file adds 16.9 s to every future full suite, for ever. The coverage
# is GAINED and nothing is removed: `hooks/chunk_the_board.py` is a LIVE
# REFUSING GATE that had 0 tests, so a broken edit to it refused every Bash
# command with nothing to catch it.
# ========================================================================

SUBJECT = pathlib.Path(os.environ.get("CDSFL_CHUNK_GATE_SUBJECT")
                       or REPO / "hooks" / "chunk_the_board.py")

MONOLITH = "REFUSED by chunk_the_board"
CY = "REFUSED by the cy pause rule"

#: (label, command, the refusal that must be printed)
MUST_REFUSE = [
    ("the plain monolith",
     "python3 -m pytest bench/tests/ -q --netguard-strict", MONOLITH),
    ("after a cd, piped to tail",
     "cd /repo && python3 -m pytest bench/tests -q 2>&1 | tail -5", MONOLITH),
    ("under env -- `env` RUNS what follows it",
     "env PYTHONPATH=. python3 -m pytest bench/tests/", MONOLITH),
    ("backgrounded under nohup",
     "nohup python3 -m pytest bench/tests/ > /tmp/s.log 2>&1 &", MONOLITH),
    ("a line continuation between pytest and the directory",
     "python3 -m pytest \\\n  bench/tests/ -q", MONOLITH),
    ("after an echo on the same line",
     "echo start; python3 -m pytest bench/tests/", MONOLITH),
    ("a heredoc handed to a shell",
     "bash <<'EOF'\npython3 -m pytest bench/tests/ -q\nEOF", MONOLITH),
    ("a heredoc piped into a shell",
     "cat <<'EOF' | sh\npython3 -m pytest bench/tests/\nEOF", MONOLITH),
    ("a Python program that spawns it, double-quoted",
     "python3 - <<'PY'\nimport subprocess\n"
     "subprocess.run([\"python3\", \"-m\", \"pytest\", \"bench/tests/\", \"-q\"])\nPY",
     MONOLITH),
    ("a script written by heredoc and run by the same command",
     "cat > /tmp/run_all.sh <<'EOF'\npython3 -m pytest bench/tests/ -q\nEOF\n"
     "bash /tmp/run_all.sh", MONOLITH),
    ("a command substitution inside a reader's arguments",
     "echo \"$(python3 -m pytest bench/tests/ -q | tail -1)\"", MONOLITH),
    ("an unquoted heredoc whose body the shell expands",
     "cat > /tmp/note.txt <<EOF\nresult: $(python3 -m pytest bench/tests/ -q | tail -1)\nEOF",
     MONOLITH),
    ("cy: the pause disabled inline",
     "CDSFL_CHUNK_STOP_ON_FAIL=0 python3 scripts/chunked_suite_2026-11-30.py", CY),
    ("cy: the pause disabled by an export on the line before",
     "export CDSFL_CHUNK_STOP_ON_FAIL=0\npython3 scripts/chunked_suite_2026-11-30.py", CY),
]

#: Launches the RAW rule missed because `_DIR_SUITE` ends on whitespace or a
#: double quote. Refusing them is the half of the repair that refuses MORE.
MUST_REFUSE_AND_WAS_MISSED = [
    ("a Python program that spawns it, single-quoted",
     "python3 - <<'PY'\nimport subprocess, sys\n"
     "subprocess.run([sys.executable, '-m', 'pytest', 'bench/tests', '-q'])\nPY",
     MONOLITH),
    ("bash -c with a single-quoted program",
     "bash -c 'python3 -m pytest bench/tests/'", MONOLITH),
    ("python3 -c spawning through a shell string",
     "python3 -c \"import subprocess; "
     "subprocess.run('python3 -m pytest bench/tests/', shell=True)\"", MONOLITH),
    #: ★ 2026-12-23. A file named only to be left out, or in another command of the line:
    #: found by free panel seat `cc2`.
    ("the directory with 1 file ignored",
     "python3 -m pytest bench/tests/ --ignore=bench/tests/test_x.py -q", MONOLITH),
    ("the directory with 1 test deselected",
     "python3 -m pytest bench/tests/ --deselect bench/tests/test_a.py::test_b -q", MONOLITH),
    ("a file named only in a comment",
     "python3 -m pytest bench/tests # bench/tests/test_x.py", MONOLITH),
    ("a file named in another command of the line",
     "cat bench/tests/test_a.py && python3 -m pytest bench/tests/ -q", MONOLITH),
    #: ...and a run that never spells the directory: pytest collects wherever it is pointed.
    ("no target at all", "python3 -m pytest -q > /tmp/out.txt 2>&1", MONOLITH),
    ("no target, from the folder above", "cd ~/Developer_Projects && python3 -m pytest -q", MONOLITH),
    ("the folder above the directory", "python3 -m pytest bench -q", MONOLITH),
    ("every file by a pattern", "python3 -m pytest bench/tests/test_*.py -q", MONOLITH),
    ("from inside bench/", "cd bench && python3 -m pytest tests/ -q", MONOLITH),
    ("from inside the directory", "cd bench/tests && nohup python3 -u -m pytest -x", MONOLITH),
]

#: (label, command). `record:` arms reduce a shape the dispatched gate refused.
MUST_ALLOW = [
    ("record: the quoted pattern of a pgrep",
     "pgrep -fl \"python3 -m pytest bench/tests\" || echo none running"),
    ("record: a fixture list in a Python program",
     "python3 - <<'PY'\nARMS = [\"python3 -m pytest bench/tests/ -q\", \"ls\"]\n"
     "print(len(ARMS))\nPY"),
    ("record: a printed sentence in a Python program",
     "python3 - <<'PY'\nprint(\"the monolith is: python3 -m pytest bench/tests/ -q\")\nPY"),
    ("record: a Python program that writes the sentence to a file",
     "python3 - <<'PY'\nimport pathlib, tempfile\n"
     "note = \"never run pytest bench/tests as a whole\"\n"
     "pathlib.Path(tempfile.gettempdir(), 'n.txt').write_text(note)\nPY"),
    ("record: `pytest` on one line and the directory 3 lines later",
     "python3 - <<'PY'\nimport pytest\nROOT = 'repo'\nN = 3\n"
     "TESTS = \"bench/tests\"\nprint(ROOT, N, TESTS)\nPY"),
    ("record: a note written by heredoc and never run",
     "cat > /tmp/brief.md <<'EOF'\nDo NOT run `python3 -m pytest bench/tests/ -q`.\nEOF"),
    ("record: a script written by heredoc and only listed",
     "cat > /tmp/sweep.py <<'EOF'\nCMD = \"python3 -m pytest bench/tests/ -q\"\nEOF\n"
     "ls -l /tmp/sweep.py"),
    ("a grep for the launch line",
     "grep -rn \"pytest bench/tests\" experimental_notes/ | head -3"),
    ("stopping a board by its command line",
     "pkill -f \"pytest bench/tests\""),
    ("specific files, the ordinary fix-verify run",
     "python3 -m pytest bench/tests/test_one_thing.py bench/tests/test_another.py -q"),
    ("the deliberate override",
     "CDSFL_MONOLITHIC_OK=1 python3 -m pytest bench/tests/ -q --netguard-strict"),
    ("the chunked suite, flagless -- it pauses by default",
     "python3 scripts/chunked_suite_2026-11-30.py"),
    ("the chunked board",
     "python3 scripts/chunked_board_2026-11-30.py --only 12"),
    ("cy: the disabling assignment only ECHOED, then a flagless launch",
     "echo CDSFL_CHUNK_STOP_ON_FAIL=0\npython3 scripts/chunked_suite_2026-11-30.py"),
    ("a written script that is run, and starts no monolith",
     "cat > /tmp/count.py <<'EOF'\nprint(\"pytest bench/tests would be the monolith\")\nEOF\n"
     "python3 /tmp/count.py"),
    ("nothing to do with tests at all",
     "ls -la && git status --short"),
    ("1 named file from inside bench/",
     "cd bench && python3 -m pytest tests/test_a.py -q"),
    ("the files a search returns", "python3 -m pytest $(grep -rl gamma bench/tests/*.py) -q"),
    ("a program that hands over files its text does not show",
     "python3 - <<'PY'\nimport subprocess\nsubprocess.run(['python3', '-m', 'pytest', f])\nPY"),
    ("another project's tests", "cd /tmp && python3 -m pytest -q"),
    ("asking pytest its version", "python3 -m pytest --version"),
]


def ask(command: str, subject: pathlib.Path | None = None) -> tuple:
    """(exit code, stderr) of the hook for 1 Bash command. Never runs the command."""
    r = _run_gate(subject or SUBJECT, command)
    return r.returncode, r.stderr


class TestAWholeRunStartsOnlyOnHisOwnWords:
    """Fix-list item 22, and clause 3 of `board-is-not-the-suite`.

    His rulings: "You shouldn't run it without my express consent, and until all fixes
    are in and applied." (the board, 2026-12-10) and "A full suite run can only be
    launched on my express instruction and/or agreement." (2026-12-09). Until 2026-12-23
    both chunked runners started for anyone. Every record here is made up.
    """

    BOARD = [
        "python3 scripts/chunked_board_2026-11-30.py --chunk 6",
        "python3 scripts/chunked_board_2026-11-30.py --chunk 6 --resume-from auto",
        "nohup python3 -u scripts/chunked_board_2026-11-30.py > /tmp/b.log 2>&1 &",
        #: what stands behind a `#` is not asked for: these 3 passed until 2026-12-24
        "python3 scripts/chunked_board_2026-11-30.py --chunk 6   # --only 7 comes later",
        "bash <<'EOF'\npython3 scripts/chunked_board_2026-11-30.py\nEOF",
        #: what the runner itself prints for carrying on a paused board
        "CDSFL_CHUNK=6 CDSFL_CHUNK_FILES=/r/.cdsfl_tmp/cy_run/files.txt CDSFL_CHUNK_START=auto "
        "CDSFL_CHUNK_STOP_ON_FAIL=1 python3 scripts/chunked_suite_2026-11-30.py",
        #: the commit check runs the whole board when either is set
        "CDSFL_MILESTONE_GATE=1 git commit -F message.txt",
        "export CDSFL_SKIP_LADDER=1\ngit commit -F message.txt",
    ]
    SUITE = [
        "python3 scripts/chunked_suite_2026-11-30.py",
        "python3 scripts/chunked_suite_2026-11-30.py  # see --list",
        "python3 scripts/dev_board_2026-11-26.py # more than bench/tests/test_one.py",
        "CDSFL_CHUNK_START=auto python3 scripts/chunked_suite_2026-11-30.py",
        "CDSFL_CHUNK_ONLY= python3 scripts/chunked_suite_2026-11-30.py",
        "CDSFL_MONOLITHIC_OK=1 python3 -m pytest bench/tests/ -q",
        "CDSFL_MONOLITHIC_OK=1 python3 -m pytest -q",
        #: pytest reads no CDSFL_CHUNK, so this was the monolith and it was allowed
        "CDSFL_CHUNK=4 python3 -m pytest bench/tests/ -q",
        "python3 scripts/cdsfl_qc.py --with-suite",
        "python3 scripts/dev_board_2026-11-26.py",
        "python3 scripts/fresh_clone_suite_2026-09-11.py --keep",
        "python3 scripts/sandbox_survives_the_suite_2026-09-11.py",
    ]
    SMALLER = [
        "python3 -m pytest bench/tests/test_one.py bench/tests/test_two.py -q",
        "python3 scripts/chunked_board_2026-11-30.py --only 7",
        "python3 scripts/chunked_board_2026-11-30.py --only 7  # the chunk just repaired",
        "python3 scripts/chunked_board_2026-11-30.py --list",
        "python3 scripts/chunked_board_2026-11-30.py --help",
        "CDSFL_CHUNK_ONLY=43 python3 scripts/chunked_suite_2026-11-30.py",
        "python3 scripts/dev_board_2026-11-26.py bench/tests/test_one.py",
        "python3 scripts/fresh_clone_suite_2026-09-11.py --subset",
        "python3 scripts/cdsfl_qc.py",
        "git commit -F message.txt",
        "python3 -m ruff check scripts/chunked_suite_2026-11-30.py",
        "grep -n CDSFL_MILESTONE_GATE=1 hooks/pre-commit",
        "cat scripts/chunked_board_2026-11-30.py",
    ]

    @pytest.fixture
    def gate(self, tmp_path):
        spec = importlib.util.spec_from_file_location("_his_word", SUBJECT)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        m.REPO = tmp_path                       # no real board or suite record is read
        return m

    @staticmethod
    def record(folder, *rows) -> str:
        p = folder / "session.jsonl"
        p.write_text("".join((r if isinstance(r, str) else json.dumps(r)) + "\n"
                             for r in rows), encoding="utf-8")
        return str(p)

    @staticmethod
    def quoting(words: str, kind: str = "BOARD") -> str:
        run = "board" if kind == "BOARD" else "suite"
        return f'# {kind}-AGREED: "{words}"\npython3 scripts/chunked_{run}_2026-11-30.py'

    def test_every_whole_run_waits_for_words_about_its_own_kind(self, gate, tmp_path):
        rec, wrong = self.record(tmp_path, _typed(HE_TYPED)), []
        for own, other, commands in (("BOARD", "SUITE", self.BOARD),
                                     ("SUITE", "BOARD", self.SUITE)):
            for c in commands:
                got = [gate.verdict(head + c, rec)[0]
                       for head in ("", f'# {other}-AGREED: "{HE_TYPED}"\n',
                                    f'# {own}-AGREED: "{HE_TYPED}"\n')]
                if got != [2, 2, 0]:
                    wrong.append((c, dict(zip(("none", other, own), got))))
        assert not wrong, wrong

    def test_2_runs_in_1_command_need_both(self, gate, tmp_path):
        rec = self.record(tmp_path, _typed(HE_TYPED))
        both = ("python3 scripts/chunked_board_2026-11-30.py && "
                "python3 scripts/chunked_suite_2026-11-30.py")
        for only in ("BOARD", "SUITE"):
            assert gate.verdict(f'# {only}-AGREED: "{HE_TYPED}"\n{both}', rec)[0] == 2, only
        assert gate.verdict(HE_ASKED + both, rec)[0] == 0

    def test_a_smaller_run_needs_no_words(self, gate):
        wrong = [c for c in self.SMALLER if gate.verdict(c)[0] != 0]
        assert not wrong, f"refused although it starts no whole run: {wrong}"

    @pytest.mark.parametrize("who,row,his", [
        ("typed at rest", _typed(HE_TYPED), True),
        ("typed beside a picture", _typed([{"type": "image", "source": {}},
                                           {"type": "text", "text": HE_TYPED}]), True),
        ("typed in mid-turn", {"type": "attachment", "timestamp": "2026-12-23T09:36:10Z",
                               "attachment": {"type": "queued_command", "prompt": HE_TYPED,
                                              "origin": {"kind": "human"}}}, True),
        ("a background notice", {"type": "attachment", "timestamp": "2026-12-23T09:36:10Z",
                                 "attachment": {"type": "queued_command", "prompt": HE_TYPED,
                                                "origin": {"kind": "task-notification"}}}, False),
        ("this assistant, naming a human",
         {"type": "assistant", "timestamp": "2026-12-23T09:36:10Z", "by": "human",
          "message": {"content": [{"type": "text", "text": HE_TYPED}]}}, False),
        ("a compaction summary",
         {"type": "user", "timestamp": "2026-12-23T09:36:10Z", "isCompactSummary": True,
          "of": "human", "message": {"content": f"He said {HE_TYPED}"}}, False),
        ("a tool result holding such a row",
         {"type": "user", "timestamp": "2026-12-23T09:36:10Z", "seen": "human",
          "message": {"content": [{"type": "tool_result",
                                   "content": json.dumps(_typed(HE_TYPED))}]}}, False),
    ])
    def test_only_what_he_typed_counts(self, gate, tmp_path, who, row, his):
        rec = self.record(tmp_path, _typed("something else that he typed earlier"), row)
        code, why = gate.verdict(self.quoting(HE_TYPED), rec)
        assert (code == 0) is his, f"{who}: exit {code}\n{why[:200]}"

    def test_the_words_must_be_exactly_his(self, gate, tmp_path):
        rec = self.record(tmp_path, _typed(HE_TYPED), _typed("y"))
        assert gate.verdict(self.quoting(HE_TYPED[5:35]), rec)[0] == 0, "part of what he typed"
        assert gate.verdict(self.quoting("y"), rec)[0] == 0, "the whole of a short message"
        assert gate.verdict(self.quoting(HE_TYPED.replace("yes", "no")), rec)[0] == 2
        assert gate.verdict(self.quoting("run the board"), rec)[0] == 2, "too little to go on"

    def test_words_nobody_can_check_are_not_his(self, gate, tmp_path):
        cmd = self.quoting(HE_TYPED)
        for missing in (None, str(tmp_path / "gone.jsonl"), str(tmp_path)):
            code, why = gate.verdict(cmd, missing)
            assert code == 2 and "could not be checked" in why, (missing, code, why[:200])
        #: a row still being written must not hide the ones above it
        torn = self.record(tmp_path, _typed(HE_TYPED), '{"origin": {"kind": "human"')
        assert gate.verdict(cmd, torn)[0] == 0

    @pytest.mark.parametrize("kind,other", [("BOARD", "SUITE"), ("SUITE", "BOARD")])
    def test_1_permission_is_1_green_result(self, gate, tmp_path, kind, other):
        rec, cmd = self.record(tmp_path, _typed(HE_TYPED)), self.quoting(HE_TYPED, kind)

        def after(result_of, exit_code, when):
            p = tmp_path / gate._RESULT[result_of]
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps({"exit_code": exit_code, "passed": 9, "when": when}))
            code = gate.verdict(cmd, rec)[0]
            p.unlink()
            return code
        assert after(kind, 0, "2026-12-23T10:00:00Z") == 2, "a green result uses it up"
        assert after(kind, 1, "2026-12-23T10:00:00Z") == 0, "a red run carries on under it"
        assert after(kind, 0, "2026-12-23T07:00:00+00:00") == 0, "he spoke after that one"
        assert after(other, 0, "2026-12-23T10:00:00Z") == 0, "the other kind's result"

    def test_the_app_really_hands_the_gate_his_messages(self):
        """Through the process and its payload, with the 2 fields the app sends."""
        cmd = "python3 scripts/chunked_board_2026-11-30.py"
        assert _run_gate(SUBJECT, cmd).returncode == 0
        r = _run_gate(SUBJECT, cmd, asked=False)
        assert r.returncode == 2 and "takes his own words" in r.stderr, r.stderr[:300]


def _wrong(arms, refuse: bool) -> list:
    out = []
    for arm in arms:
        code, err = ask(arm[1])
        if refuse and not (code == 2 and arm[2] in err):
            out.append(f"{arm[0]!r}: exit {code}, wanted 2 with {arm[2]!r}")
        if not refuse and code != 0:
            out.append(f"{arm[0]!r}: exit {code}, wanted 0 -- refused text that does not run")
    return out


def test_the_subject_exists_and_the_population_is_not_empty():
    assert SUBJECT.is_file(), SUBJECT
    assert len(MUST_REFUSE) >= 14 and len(MUST_ALLOW) >= 16
    assert len(MUST_REFUSE_AND_WAS_MISSED) >= 3


def test_every_real_launch_is_still_refused():
    wrong = _wrong(MUST_REFUSE, refuse=True)
    assert not wrong, f"{len(wrong)} of {len(MUST_REFUSE)} launches ALLOWED: {wrong}"


def test_a_launch_spelled_in_single_quotes_is_refused_too():
    wrong = _wrong(MUST_REFUSE_AND_WAS_MISSED, refuse=True)
    assert not wrong, (f"{len(wrong)} of {len(MUST_REFUSE_AND_WAS_MISSED)} launches "
                       f"ALLOWED: {wrong}")


def test_text_that_is_written_or_read_is_never_refused():
    wrong = _wrong(MUST_ALLOW, refuse=False)
    assert not wrong, f"{len(wrong)} of {len(MUST_ALLOW)} refused wrongly: {wrong}"


def test_a_reviewers_28_commands_get_no_worse():
    """4 starts assembled inside a Python program still pass (ticket pf:201d73e7aeca). A7, an
    override handed over in `env=`, is refused on purpose: it needs his words now."""
    script = REPO / "scripts" / "the_board_gate_judges_what_runs_2026-12-15.py"
    out = subprocess.run([sys.executable, str(script)], capture_output=True, text=True,
                         timeout=120).stdout
    wrong = {line.split("got rc=")[1].split()[1] for line in out.splitlines() if line.startswith("  WRONG ")}
    assert "of 28 arms wrong, 0 fallback" in out and wrong <= {"A7", "B12", "B14", "B15", "B20"}, out


def test_a_missing_sibling_restores_the_raw_rule_and_never_silence():
    """The hook alone in a directory, with no `bash_heavy_budget.py` beside it.

    It must still refuse the plain monolith. And it must refuse the heredoc
    literal again, which shows the fallback is the 2026-12-14 rule rather than
    an allow-everything: a gate that fails open INTO SILENCE is the state this
    hook's own docstring records as "INSTALLED, REPORTED INSTALLED, AND REFUSED
    NOTHING".
    """
    with tempfile.TemporaryDirectory() as d:
        alone = pathlib.Path(d) / "chunk_the_board.py"
        shutil.copyfile(SUBJECT, alone)
        code, err = ask(MUST_REFUSE[0][1], alone)
        assert code == 2 and MONOLITH in err, (code, err[:80])
        code, _ = ask(MUST_ALLOW[1][1], alone)
        assert code == 2, ("with no sibling the gate must fall back to the raw "
                           f"rule, which refuses this literal; it answered {code}")


def test_a_non_bash_tool_and_an_empty_payload_pass():
    r = subprocess.run([sys.executable, str(SUBJECT)], input="", capture_output=True,
                       text=True, timeout=60)
    assert r.returncode == 0
    r = subprocess.run([sys.executable, str(SUBJECT)], capture_output=True, text=True,
                       timeout=60, input=json.dumps(
                           {"tool_name": "Write",
                            "tool_input": {"command": MUST_REFUSE[0][1]}}))
    assert r.returncode == 0


def main(argv: list) -> int:
    global SUBJECT
    if argv:
        SUBJECT = pathlib.Path(argv[0]).resolve()
    print(f"subject: {SUBJECT}")
    failed = 0
    for name, fn in sorted(globals().items()):
        if not name.startswith("test_") or not callable(fn):
            continue
        try:
            fn()
            print(f"  ok         {name}")
        except AssertionError as exc:
            failed += 1
            print(f"  FALSIFIED  {name}\n             {str(exc)[:900]}")
    total = len(MUST_REFUSE) + len(MUST_REFUSE_AND_WAS_MISSED) + len(MUST_ALLOW)
    print(f"{total} arms ({len(MUST_REFUSE)} + {len(MUST_REFUSE_AND_WAS_MISSED)} must "
          f"refuse, {len(MUST_ALLOW)} must allow); {failed} test(s) falsified")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
