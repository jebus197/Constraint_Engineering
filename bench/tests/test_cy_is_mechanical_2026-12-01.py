"""cy's PAUSE and RESUME halves are mechanical, not remembered.

★ HIS INSTRUCTION, 2026-12-01, after giving it 4 times and having it forgotten
4 times: *"So you need to fix cy now, so that when you use it again on the next
run, you can't just 'forget' again that you have been given this instruction!"*

★ WHAT WENT WRONG, so the guard is anchored to a real event rather than a worry.
On 2026-12-01 at 01:42 the full suite was launched as
    nohup env CDSFL_CHUNK=12 python3 scripts/chunked_suite_2026-11-30.py
with CDSFL_CHUNK_STOP_ON_FAIL UNSET. It swept 84 chunks recording failures
instead of pausing at the first. Measured consequence: a mutation harness
patched bench/ticket_store.py in place, died before its `finally` restored it,
and chunks 41 to 53 -- 13 chunks, 4045.9 s = 67.4 min = 0.373486 of all chunk
time -- were measured against INJECTED CODE. Stopping at the first failure would
have caught it at chunk 23.
Total COMPUTE is identical either way (SymPy: C*(R + 84) for both protocols,
difference exactly 0), so the case for pausing is CORRECTNESS, not speed.

★ WHY A GATE AND NOT A RULE. His own ruling, from `no-word-numbers`: *"The
failure was never the absence of a rule or a checker; it was never running the
checker."* The pause was already available in the runner; my remembering to ask
for it was the single point of failure. The gate removes me from the path.

EVERY ASSERTION DRIVES SOMETHING. The gate is run as a subprocess with real JSON
payloads, the runner's predicate is imported and called, and the 2 are compared.
"""
from __future__ import annotations

import importlib.util
import json
import os
import pathlib
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
GATE = pathlib.Path.home() / ".claude" / "hooks" / "chunk_the_board.py"
REPO_GATE = REPO / "hooks" / "chunk_the_board.py"
RUNNER = REPO / "scripts" / "chunked_suite_2026-11-30.py"
RESUME = REPO / "scripts" / "cy_resume_2026-12-01.py"

#: the exact command that caused this file to exist
THE_2026_12_01_COMMAND = ("nohup env CDSFL_CHUNK=12 python3 "
                          "scripts/chunked_suite_2026-11-30.py > x.log 2>&1 &")


def drive(cmd: str, tool: str = "Bash") -> int:
    payload = json.dumps({"tool_name": tool, "tool_input": {"command": cmd}})
    return subprocess.run([sys.executable, str(GATE)], input=payload,
                          capture_output=True, text=True, timeout=60).returncode


class TestThePauseIsForced:
    def test_the_command_that_swept_84_chunks_now_PAUSES(self):
        """REPLACED 2026-12-01: it asserted the GATE REFUSES this command.

        That assertion pinned the old design, where the runner's default was to
        SWEEP and the gate had to catch a flagless launch. On his ruling the
        runner now PAUSES by default, so this command is CORRECT and refusing
        it would refuse the right thing.

        The replacement is STRONGER, not weaker. It no longer asks whether a
        shell-text parser spots the command; it asks whether the runner would
        actually pause, which is the thing that stops the 84-chunk sweep. A
        gate sees only commands routed through it; the default binds every
        caller, including the 5 guards and the mutation harness that invoke the
        runner directly and never pass through the gate at all.
        """
        import importlib.util
        import os
        e = dict(os.environ)
        for k in ("CDSFL_CHUNK_STOP_ON_FAIL", "CDSFL_SWEEP_OK",
                  "CDSFL_CHUNK_ONLY", "CDSFL_CHUNK_START"):
            e.pop(k, None)
        #: the 08:17 command set CDSFL_CHUNK=12 and NOTHING else
        e["CDSFL_CHUNK"] = "12"
        old = dict(os.environ)
        try:
            os.environ.clear()
            os.environ.update(e)
            spec = importlib.util.spec_from_file_location("_cs_817", RUNNER)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            assert mod._STOP_ON_FAIL is True, (
                "the runner would SWEEP under the exact environment of the "
                "2026-12-01 08:17 command, so nothing has been mechanised")
        finally:
            os.environ.clear()
            os.environ.update(old)

    @pytest.mark.parametrize("cmd", [
        #: ★ A FALSY VALUE IS NOT A SET FLAG. The first version of the pattern
        #: allowed whitespace after the `=`, so `CDSFL_CHUNK_STOP_ON_FAIL= ` let
        #: `\\s*[^0\\s]` match the `p` of `python3` and an EMPTY value read as set.
        "CDSFL_CHUNK_STOP_ON_FAIL= python3 scripts/chunked_suite_2026-11-30.py",
        "CDSFL_CHUNK_STOP_ON_FAIL=0 python3 scripts/chunked_suite_2026-11-30.py",
        "CDSFL_CHUNK_STOP_ON_FAIL=off python3 scripts/chunked_suite_2026-11-30.py",
    ])
    def test_an_explicit_disable_of_the_pause_is_refused(self, cmd):
        """RENAMED AND NARROWED 2026-12-01, WITH THE RUNNER'S DEFAULT.

        It was `test_a_flagless_or_falsy_chunked_launch_is_refused` and it
        PINNED THE DEFECT: a flagless launch had to be REFUSED because the
        runner's default was to SWEEP. On his ruling -- "cy and chunking/pause
        on error and fix and resume from the fixed chunk should also be fully
        automated. It should not be considered an optional choice." -- the
        runner now PAUSES by default, so a flagless launch is CORRECT and
        refusing it would refuse the right thing.

        5 cases therefore MOVED to the allow list below and are named there, so
        the move is visible rather than silent. What remains here is an
        EXPLICIT disabling of the pause with no deliberate-sweep marker: the
        3 falsy spellings. This is the recorded lesson `a guard can pin the
        defect as current behaviour` -- fixing the defect turned this test red,
        and that is the test doing its job, not a regression.
        """
        assert drive(cmd) == 2, f"not refused: {cmd!r}"

    @pytest.mark.parametrize("cmd", [
        "CDSFL_CHUNK_STOP_ON_FAIL=1 python3 scripts/chunked_suite_2026-11-30.py",
        "CDSFL_CHUNK_STOP_ON_FAIL=yes python3 scripts/chunked_suite_2026-11-30.py",
        #: THE 5 CASES THAT MOVED HERE FROM THE REFUSE LIST ON 2026-12-01, when
        #: the runner's default became PAUSE. Each is now safe BY DEFAULT, so
        #: the gate has nothing left to catch. Named individually rather than
        #: deleted, so a reader can see what moved and why.
        #: 1. the bare launch -- pauses by default
        "python3 scripts/chunked_suite_2026-11-30.py",
        #: 2. a chunk size with no flag -- pauses by default
        "CDSFL_CHUNK=12 python3 scripts/chunked_suite_2026-11-30.py",
        #: 3. PREFIX COLLISION: a LONGER name is a DIFFERENT variable, so the
        #:    real flag is unset and the default pauses. The `frx` lesson still
        #:    holds; it just lands on the allow side now.
        "CDSFL_CHUNK_STOP_ON_FAILURE=1 python3 scripts/chunked_suite_2026-11-30.py",
        #: 4. a near-miss sweep escape: not the exact token, so no sweep is
        #:    authorised, and the default pauses, so there is nothing to refuse
        "CDSFL_SWEEP_OK=10 python3 scripts/chunked_suite_2026-11-30.py",
        #: 5. a RESUME. Still a sweep FROM N, but the pause is on by default so
        #:    it halts at the first failure from N onward. That was the whole of
        #:    the `cc2` seat's CLAIM 1, and the default closes it.
        "CDSFL_CHUNK_START=58 python3 scripts/chunked_suite_2026-11-30.py",
        #: 6. and the self-resolving resume his ruling asked for
        "CDSFL_CHUNK_START=auto python3 scripts/chunked_suite_2026-11-30.py",
        #: the KNOWING sweep, which he authorised on 2026-12-01; a gate with no
        #: stated escape gets switched off whole
        "CDSFL_SWEEP_OK=1 python3 scripts/chunked_suite_2026-11-30.py",
        #: a run already SCOPED to a repair IS the resume half of cy
        "CDSFL_CHUNK_ONLY=43 python3 scripts/chunked_suite_2026-11-30.py",

        "python3 scripts/chunked_board_2026-11-30.py --only 7",
        #: ★ THE BOARD RUNNER SETS THE PAUSE FLAG ITSELF, so these moved from the
        #: REFUSE list on 2026-12-01. This guard asserted that
        #: `... --chunk 8` must be refused, while CY_MESSAGE RECOMMENDS the bare
        #: board runner on the line "# already sets it itself" -- so the gate
        #: refused a command its own refusal text tells you to run. Found by the
        #: `fable` seat, round cy_and_gates_2026-12-01, D2, which measured 4 of
        #: 17 legitimate commands refused, Wilson [0.096, 0.473]. The allowance
        #: is justified by test_the_board_runner_really_sets_the_pause_flag below,
        #: not taken on trust.
        "python3 scripts/chunked_board_2026-11-30.py",
        "cd /repo && python3 scripts/chunked_board_2026-11-30.py --chunk 8",
        "python3 scripts/chunked_board_2026-11-30.py --resume-from 12",
        #: these RUN NOTHING; forcing a flag on them makes the gate the obstacle
        "python3 scripts/chunked_board_2026-11-30.py --list",
        "python3 scripts/chunked_board_2026-11-30.py --help",
        #: the ordinary cheap loop, never gated
        "python3 -m pytest bench/tests/test_one.py -q",
        "git status --short",
    ])
    def test_everything_legitimate_still_passes(self, cmd):
        assert drive(cmd) == 0, f"wrongly refused: {cmd!r}"

    def test_the_monolith_rule_did_not_regress(self):
        """The cy rule was inserted BEFORE the existing checks; prove the old
        one still fires."""
        assert drive("python3 -m pytest bench/tests/ -q --netguard-strict") == 2

    @pytest.mark.parametrize("raw", ["", "not json", "{}", '{"tool_name":"Bash"}'])
    def test_it_still_fails_OPEN(self, raw):
        r = subprocess.run([sys.executable, str(GATE)], input=raw,
                           capture_output=True, text=True, timeout=60)
        assert r.returncode == 0, f"did not fail open on {raw!r}"


class TestTheGateAndTheRunnerCannotDisagree:
    """★ `a preflight must judge the gate's population`, applied to a predicate.

    The gate decides whether the pause flag is set; the runner decides whether
    to pause. 2 copies of 1 decision. On 2026-12-01 they disagreed on exactly 1
    of 5 inputs -- "0" -- because the runner used
    `bool(os.environ.get(...).strip())`, which is True for "0", "false", "no"
    and "off". This test CALLS BOTH and compares, rather than reading either.
    """

    @pytest.fixture(scope="class")
    def runner(self):
        spec = importlib.util.spec_from_file_location("_cs_cy", RUNNER)
        m = importlib.util.module_from_spec(spec)
        #: importing the runner must not start a run
        spec.loader.exec_module(m)
        return m

    @pytest.mark.parametrize("value", ["", " ", "0", "00", "1", "yes", "true",
                                       "false", "no", "off", "none"])
    def test_the_two_predicates_agree_on_every_value(self, runner, value):
        assert hasattr(runner, "CY_FALSY"), (
            "the runner has no shared falsy set, so the gate and the runner each "
            "carry their own copy of one decision and will drift")
        runner_pauses = value.strip().lower() not in runner.CY_FALSY
        cmd = f"CDSFL_CHUNK_STOP_ON_FAIL={value} python3 scripts/chunked_suite_2026-11-30.py"
        gate_allows = drive(cmd) == 0
        assert gate_allows == runner_pauses, (
            f"value {value!r}: the gate {'allows' if gate_allows else 'refuses'} "
            f"the launch while the runner would "
            f"{'pause' if runner_pauses else 'NOT pause'} -- 1 decision, 2 answers")

    def test_a_falsy_looking_value_is_actually_falsy(self, runner):
        """The defect that happened: =0 ENABLED the pause."""
        for v in ("0", "false", "no", "off"):
            assert v in runner.CY_FALSY, f"{v!r} is still truthy to the runner"


class TestTheResumeHalfIsComputedNotJudged:
    def test_it_names_the_first_failing_chunk_as_the_resume_point(self, tmp_path):
        log = tmp_path / "f.log"
        log.write_text(
            "chunk  40  FAILED bench/tests/test_b.py::test_two\n"
            "chunk  23  FAILED bench/tests/test_a.py::test_one\n"
            "chunk  55  FAILED bench/tests/test_c.py::test_three\n",
            encoding="utf-8")
        r = subprocess.run([sys.executable, str(RESUME), "--faillog", str(log)],
                           cwd=str(REPO), capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stderr[-400:]
        #: the FIRST failing chunk, not the last written line
        assert "resume point: chunk 23" in r.stdout.lower(), r.stdout[-500:]
        assert "CDSFL_CHUNK_START=23" in r.stdout
        assert "CDSFL_CHUNK_ONLY=23,40,55" in r.stdout
        assert "CDSFL_CHUNK_STOP_ON_FAIL=1" in r.stdout, (
            "the resume commands it prints must themselves carry the pause flag, "
            "or following its advice re-creates the defect")

    def test_an_empty_log_is_not_an_error(self, tmp_path):
        """An absent log is a normal state, not a fault: exit 0 and say so.

        ★ THE PHRASE THIS ONCE PINNED WAS RETIRED FOR BEING FALSE, 2026-12-05.
        It asserted `"nothing to resume" in stdout`. The subject's own comment at
        `scripts/cy_resume_2026-12-01.py:341` records why that wording went: it
        printed "nothing to resume" and returned, "which was false whenever the
        GATE had refused: its position was in the ledger the whole time and
        nothing read it". So the guard outlived the sentence it was checking, and
        re-adding the phrase to satisfy it would put a known-false statement back
        in front of a reader -- a guard pinning the defect as current behaviour.
        Found 2026-12-06 by the commit gate, which refused on this test alone
        with 6446 of 6447 passing.

        WHAT IS ASSERTED INSTEAD is the contract that survived, and it is the
        one a reader actually needs: the run is not an error, and the output
        names the branch it took rather than leaving the reader to infer it.
        `no resume point available` is printed at
        `scripts/cy_resume_2026-12-01.py:349`, on the exact path an absent log
        reaches when no population is supplied.
        """
        r = subprocess.run([sys.executable, str(RESUME),
                            "--faillog", str(tmp_path / "nope.log")],
                           cwd=str(REPO), capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, (
            f"an absent faillog is a normal state and must not be an error; "
            f"exit {r.returncode}\n{(r.stdout + r.stderr)[-600:]}")
        out = r.stdout.lower()
        assert "no recorded failures" in out, (
            f"it must say the log held nothing:\n{r.stdout[-400:]}")
        assert "no resume point available" in out, (
            f"it must name the branch it took, not leave the reader to infer "
            f"it:\n{r.stdout[-400:]}")


class TestTheGateCannotBeLost:
    def test_it_is_ONE_FILE_with_the_repository(self):
        assert GATE.is_file() and REPO_GATE.is_file()
        assert os.stat(GATE).st_ino == os.stat(REPO_GATE).st_ino, (
            "the live gate and the repository copy are separate files")

    def test_the_repository_copy_IS_TRACKED_BY_GIT(self):
        """★ THE DEFECT THAT HAPPENED, 2026-12-01. The inode test above passed
        while hooks/chunk_the_board.py was UNTRACKED and absent from commit
        31490832: both paths existed and shared an inode, which is true of a
        file git has never seen. The filesystem claim was true and was not the
        claim that matters."""
        r = subprocess.run(["git", "ls-files", "--error-unmatch",
                            str(REPO_GATE.relative_to(REPO))],
                           cwd=str(REPO), capture_output=True, text=True)
        assert r.returncode == 0, (
            f"{REPO_GATE.relative_to(REPO)} is NOT tracked, so a fresh clone "
            f"gets no gate: {r.stderr.strip()}")

    def test_it_is_WIRED_and_not_merely_present(self):
        s = json.loads((pathlib.Path.home() / ".claude" / "settings.json")
                       .read_text(encoding="utf-8"))
        cmds = [c.get("command", "")
                for item in s["hooks"]["PreToolUse"] for c in item.get("hooks", [])]
        assert any("chunk_the_board" in c for c in cmds), cmds


class TestHisQuotaIsHonoured:
    """★ HIS INSTRUCTION, 2026-12-01: *"leave enough cores and enough memory to
    allow me to do basic web browsing and to watch YouTube while you work.
    That's sufficient for my needs."*

    MEASURED the same night: a Firefox video tab is 174.1 MiB and 256 MiB of
    slack keeps the compressor from being driven harder -- it was already
    holding 2370.4 MiB. z3 returned UNSAT for tonight's observed 1536.0 MiB
    chunk peak against that constraint, so the quota WAS being violated and
    these are not precautions against a hypothetical.
    """

    @pytest.fixture(scope="class")
    def runner(self):
        spec = importlib.util.spec_from_file_location("_cs_q", RUNNER)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def test_the_reserve_is_the_sum_of_its_measured_parts(self, runner):
        """Not a typed total: the parts must add up, so a reader can check it."""
        assert abs(runner.FOUNDER_RESERVE_MIB
                   - (runner.FOUNDER_VIDEO_TAB_MIB + runner.FOUNDER_SLACK_MIB)) < 1e-9

    def test_the_ceiling_always_leaves_him_the_reserve(self, runner):
        for head in (400.0, 1503.0, 1668.2, 2051.9, 8192.0):
            left = head - runner.founder_quota_ceiling(head)
            assert left >= min(head, runner.FOUNDER_RESERVE_MIB) - 1e-9, (
                f"at headroom {head} he is left only {left}")

    def test_the_ceiling_is_never_negative(self, runner):
        """A negative ceiling would refuse every chunk forever."""
        assert runner.founder_quota_ceiling(10.0) >= 0.0

    @pytest.mark.parametrize("n,peak,cap,want", [
        (12, 1536.0, 1238.0, 9),      # tonight's worst peak
        (12, 1240.9, 1238.0, 11),
        (12, 1231.5, 1238.0, 12),     # under the cap: no shrink
        (12, 400.0, 1238.0, 12),
        (12, 0.0, 1238.0, 12),        # no measurement: shrink nothing
        (1, 9999.0, 1238.0, 1),       # ★ NEVER 0: a 0-file chunk is an infinite loop
    ])
    def test_the_next_chunk_is_derived_from_the_measured_peak(self, runner, n, peak, cap, want):
        assert runner.chunk_size_for_peak(n, peak, cap) == want

    def test_it_never_returns_zero_for_any_input(self, runner):
        """Exhaustive over a grid, because a single 0 hangs the run for ever."""
        for n in (1, 2, 7, 12, 40):
            for peak in (0.0, 1.0, 500.0, 1536.0, 1e9):
                for cap in (0.0, 1.0, 1238.0, 1e9):
                    assert runner.chunk_size_for_peak(n, peak, cap) >= 1

    def test_tonights_observed_peak_would_now_shrink_the_chunk(self, runner):
        """The regression this exists to prevent: 1536.0 MiB passed unflagged
        3 times on 2026-12-01 because the live check reads a SAMPLED rss while
        `peak` comes from /usr/bin/time -l and exists only post-hoc."""
        cap = runner.founder_quota_ceiling(1668.2)
        assert runner.chunk_size_for_peak(12, 1536.0, cap) < 12


class TestTheAllowanceIsEarnedAndTheRunnerIsAuthoritative:
    """★ 2 THINGS A FREE PANEL MADE NECESSARY, round `cy_and_gates_2026-12-01`.

    D2: the gate now ALLOWS the board runner unconditionally, because that
    runner sets `CDSFL_CHUNK_STOP_ON_FAIL` itself. An allowance taken on trust
    would silently permit a sweep the day that stops being true, so it is
    asserted here instead.

    D1: the same round measured the GATE missing 17 of 30 adversarial launch
    forms, Wilson [0.392, 0.726] -- `python3 -X dev`, `./scripts/...`, `uv run`,
    `pypy3`, `python3 < file`, a quoted "0", the flag on a different command,
    and `CDSFL_CHUNK_START=1` which is the DEFAULT and scopes nothing. It also
    measured that with runner-side enforcement **0 of 30 sweeps actually
    proceed**. No parser of shell text can resolve `$PY <runner>` or
    `xargs python3`, and it should not have to: the decision belongs in the
    process about to do the sweeping.
    """

    def test_the_board_runner_really_sets_the_pause_flag(self):
        """If this goes red, the gate's unconditional allowance is unjustified."""
        src = (REPO / "scripts" / "chunked_board_2026-11-30.py").read_text(
            encoding="utf-8")
        assert 'CDSFL_CHUNK_STOP_ON_FAIL"] = "1"' in src, (
            "chunked_board no longer sets the pause flag, so the gate must stop "
            "allowing it unconditionally")

    #: ★ RECOMPUTED 2026-12-01 WHEN THE RUNNER'S DEFAULT BECAME PAUSE. Only an
    #: EXPLICIT disable refuses now; an ABSENT flag pauses, so there is nothing
    #: to refuse. 3 cases flipped True -> False and each says so on its line.
    #: The `cc2` seat's CLAIM 1 -- that CDSFL_CHUNK_START is a sweep FROM N and
    #: so never pauses at the next failure -- is ANSWERED BY THE DEFAULT rather
    #: than by a refusal: a resume now halts at the first failure from N onward.
    @pytest.mark.parametrize("env,want_refusal", [
        ({}, False),            # FLIPPED: no flag -> pauses by default
        ({"CDSFL_CHUNK_STOP_ON_FAIL": "1"}, False),
        ({"CDSFL_SWEEP_OK": "1"}, False),
        ({"CDSFL_CHUNK_ONLY": "1"}, False),
        ({"CDSFL_CHUNK_START": "3"}, False),   # FLIPPED: resume now pauses
        ({"CDSFL_CHUNK_START": "1"}, False),   # FLIPPED: resume now pauses
        #: an EXPLICIT falsy value is a deliberate disable and still refuses
        ({"CDSFL_CHUNK_STOP_ON_FAIL": "0"}, True),
        ({"CDSFL_CHUNK_STOP_ON_FAIL": ""}, True),
        ({"CDSFL_CHUNK_STOP_ON_FAIL": "off"}, True),
        #: ...unless the sweep is DECLARED beside it
        ({"CDSFL_CHUNK_STOP_ON_FAIL": "0", "CDSFL_SWEEP_OK": "1"}, False),
    ])
    def test_the_runner_itself_refuses_an_unpaused_sweep(self, env, want_refusal,
                                                         tmp_path):
        """★ LAUNCHED BY A FORM THE GATE CANNOT RESOLVE, deliberately: the script
        path goes through a shell variable, one of the forms the panel showed no
        shell-text parser can catch. The runner must still decide correctly.

        ★ AND IT IS BOUNDED TO 1 TEST FILE, because the first version of this
        test let every non-refusing case start a REAL run: 4 of 8 cases each
        launched the suite and the class took 324.93 s with 2 cases timing out.
        A guard that is slow because it does the work it is checking for is its
        own defect. `CDSFL_CHUNK_FILES` names a 1-file set, so a case that
        proceeds proceeds cheaply.
        """
        listfile = tmp_path / "one.txt"
        #: ★ NOT THIS FILE. The first bound pointed the 1-file list at
        #: test_cy_is_mechanical_2026-12-01.py -- the file containing THIS test
        #: -- so every case that proceeded re-ran the runner-spawning tests
        #: inside it. A bounded test that recurses into itself is not bounded.
        #: test_fix_complexity.py collects 14 tests in 0.16 s.
        listfile.write_text("bench/tests/test_fix_complexity.py\n",
                            encoding="utf-8")
        e = dict(os.environ)
        for k in ("CDSFL_CHUNK_STOP_ON_FAIL", "CDSFL_SWEEP_OK",
                  "CDSFL_CHUNK_ONLY", "CDSFL_CHUNK_START"):
            e.pop(k, None)
        e.update(env)
        e["CDSFL_CHUNK"] = "1"
        e["CDSFL_CHUNK_FILES"] = str(listfile)
        e["CDSFL_CHUNK_LOGDIR"] = str(tmp_path)
        r = subprocess.run(
            ["/bin/sh", "-c", 'R="' + str(RUNNER) + '"; exec python3 "$R"'],
            cwd=str(REPO), capture_output=True, text=True, env=e, timeout=600)
        txt = r.stdout + r.stderr
        refused = r.returncode == 2 and "would sweep every chunk" in txt
        assert refused == want_refusal, (
            f"env={env}: refused={refused}, wanted {want_refusal}. "
            f"rc={r.returncode} out={txt[:300]}")
