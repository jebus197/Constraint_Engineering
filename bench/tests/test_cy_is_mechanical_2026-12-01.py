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
import shutil
import signal
import site
import subprocess
import sys
import tempfile
import time

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
GATE = pathlib.Path.home() / ".claude" / "hooks" / "chunk_the_board.py"
REPO_GATE = REPO / "hooks" / "chunk_the_board.py"
RUNNER = REPO / "scripts" / "chunked_suite_2026-11-30.py"
RESUME = REPO / "scripts" / "cy_resume_2026-12-01.py"

#: the exact command that caused this file to exist
THE_2026_12_01_COMMAND = ("nohup env CDSFL_CHUNK=12 python3 "
                          "scripts/chunked_suite_2026-11-30.py > x.log 2>&1 &")


#: Since 2026-12-23 the gate also asks for his own words before a whole run. These tests
#: ask about the PAUSE, so each run here is one he has asked for, in a made-up record.
HE_TYPED = "yes, run the board and then the full suite, chunked"
HE_ASKED = f'# BOARD-AGREED: "{HE_TYPED}"\n# SUITE-AGREED: "{HE_TYPED}"\n'
#: Later than any run. The next green run uses a permission up, and the gate reads this
#: project's own records: dated 2026-12-23, these words were spent by the green board of
#: 2026-12-25, and 3 cases below went red over a gate that was right.
UNUSED = "2099-01-01T00:00:00Z"


def drive(cmd: str, tool: str = "Bash") -> int:
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", encoding="utf-8") as fh:
        json.dump({"timestamp": UNUSED, "origin": {"kind": "human"},
                   "message": {"content": HE_TYPED}}, fh)
        fh.flush()
        payload = json.dumps({"tool_name": tool, "transcript_path": fh.name,
                              "tool_input": {"command": HE_ASKED + cmd}})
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
        assert "CDSFL_CHUNK_START=auto" in r.stdout
        assert "CDSFL_CHUNK_ONLY=23,40,55" in r.stdout
        assert "CDSFL_CHUNK_STOP_ON_FAIL=1" in r.stdout, (
            "the resume commands it prints must themselves carry the pause flag, "
            "or following its advice re-creates the defect")

    def test_an_empty_log_is_not_an_error(self, tmp_path):
        """An absent log is a normal state, not a fault: exit 0 and say so.

        ★ THE PHRASE THIS ONCE PINNED WAS RETIRED FOR BEING FALSE, 2026-12-05.
        It asserted `"nothing to resume" in stdout`. The subject's own comment at
        `scripts/cy_resume_2026-12-01.py:409` records why that wording went: it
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
        `scripts/cy_resume_2026-12-01.py:417`, on the exact path an absent log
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

    def test_every_gate_that_can_refuse_an_action_is_WRITTEN_DOWN(self):
        """Fix-list item 20. Every live PreToolUse gate is named in a CLAUDE.md.

        THE CONSEQUENCE. `bash_heavy_budget.py` was named in 0 of 2 instruction
        files while the other 3 were named, so a session that re-read them after
        a compaction concluded that Bash was ungated and started a 2nd heavy run.
        That froze his Mac on 2026-12-14. A gate nobody can read about is found
        only by hitting it.
        """
        home = pathlib.Path.home() / ".claude"
        s = json.loads((home / "settings.json").read_text(encoding="utf-8"))
        gates = {pathlib.PurePath(word.strip("'\"")).name
                 for item in s["hooks"]["PreToolUse"] for c in item.get("hooks", [])
                 for word in c.get("command", "").split()
                 if word.strip("'\"").endswith((".py", ".sh"))}
        assert gates, "no PreToolUse gate could be read out of settings.json"
        docs = "".join(p.read_text(encoding="utf-8") for p in
                       (home / "CLAUDE.md", REPO / ".claude" / "CLAUDE.md"))
        unnamed = sorted(g for g in gates if g not in docs)
        assert not unnamed, f"live gate(s) no instruction file names: {unnamed}"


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

    def test_the_board_runner_really_sets_the_pause_flag(self, monkeypatch, tmp_path):
        """If this goes red, the gate's unconditional allowance is unjustified. The
        starter's own `main` is run, and what it starts is written down instead of started.
        A switch left over in the operator's shell must not win."""
        spec = importlib.util.spec_from_file_location(
            "_board_starter", REPO / "scripts" / "chunked_board_2026-11-30.py")
        starter = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(starter)
        started = {}

        def write_down(cmd, *, env, **_kw):
            started[cmd[1]] = env.get("CDSFL_CHUNK_STOP_ON_FAIL")
            return subprocess.CompletedProcess(cmd, 0)

        monkeypatch.setattr(starter.subprocess, "run", write_down)
        monkeypatch.setattr(starter, "STATE", tmp_path / "state.json")
        monkeypatch.setenv("CDSFL_CHUNK_STOP_ON_FAIL", "0")
        assert starter.main([]) == 0
        assert started[str(starter.CHUNKED)] == "1", (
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


HOOK = REPO / "hooks" / "pre-commit"
STOP_GATE = REPO / "hooks" / "cy_monitor_gate.py"
#: pytest is installed under the user's own folder, so a moved HOME has to name it.
USER_BASE = site.getuserbase()


class Board:
    """A tiny repository holding the real runner, and a board of 1 test file per chunk.

    It stands where the Stop hook looks for the project, under a home of its own, so the
    hook is asked with no setting changed.
    """

    def __init__(self, home: pathlib.Path, **bodies):
        self.home = home
        self.root = root = home / "Developer_Projects/Constraint_Engineering"
        (home / ".claude/hooks").mkdir(parents=True)
        for name in ("chunked_suite_2026-11-30.py", "suite_record.py", "_cli_help.py",
                     "cy_resume_2026-12-01.py"):
            (root / "scripts").mkdir(parents=True, exist_ok=True)
            shutil.copy(REPO / "scripts" / name, root / "scripts" / name)
        (root / "bench/tests").mkdir(parents=True)
        shutil.copy(REPO / "bench/board_budget.py", root / "bench/board_budget.py")
        shutil.copy(REPO / ".gitignore", root / ".gitignore")
        self.files = [f"bench/tests/test_{n}.py" for n in bodies]
        for n, body in bodies.items():
            self.write(n, body)
        (home / "list.txt").write_text("\n".join(self.files) + "\n")
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.invalid",
                 "commit", "-qm", "x")

    def write(self, name: str, body: str):
        (self.root / f"bench/tests/test_{name}.py").write_text(
            "import pathlib, time\ndef test_it():\n    " + body + "\n")

    def git(self, *args) -> str:
        return subprocess.run(["git", *args], cwd=self.root, check=True,
                              capture_output=True, text=True).stdout

    def start(self, *, setup: str = "", **env):
        """The runner in a fresh interpreter, after `setup` has seen it as `m`."""
        code = ("import importlib.util as u, sys\n"
                "s = u.spec_from_file_location('m', 'scripts/chunked_suite_2026-11-30.py')\n"
                "m = u.module_from_spec(s); s.loader.exec_module(m)\n"
                + setup + "\nraise SystemExit(m.main())\n")
        return subprocess.Popen(
            [sys.executable, "-B", "-c", code], cwd=self.root, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            env={**self.env(), "CDSFL_CHUNK": "1",
                 "CDSFL_CHUNK_FILES": str(self.home / "list.txt"),
                 "CDSFL_CHUNK_STOP_ON_FAIL": "1", "CDSFL_POLL_S": "0.05", **env})

    def env(self) -> dict:
        keep = {k: v for k, v in os.environ.items() if not k.startswith("CDSFL_")}
        return {**keep, "HOME": str(self.home), "PYTHONUSERBASE": USER_BASE,
                "PYTHONDONTWRITEBYTECODE": "1"}

    def shell(self, command: str) -> str:
        return subprocess.run(command, shell=True, cwd=self.root, env=self.env(),
                              capture_output=True, text=True, timeout=120).stdout

    def run(self, **kw) -> str:
        return self.start(**kw).communicate(timeout=120)[0]

    def may_go_idle(self) -> tuple[bool, str]:
        """What the live Stop hook answers about this board."""
        r = subprocess.run(
            [sys.executable, str(STOP_GATE)], input=json.dumps({"session_id": "s"}),
            capture_output=True, text=True, timeout=30,
            env={**self.env(), "CDSFL_CY_NO_PGREP": "1"})
        return r.returncode == 0, r.stderr


class TestARunThatStoppedIsNotLeftBehind:
    """The 4 gaps in `cy` measured on 2026-12-23, each through the real scripts.

    THE CONSEQUENCE WAS A NIGHT LOST WITHOUT A WORD: a board that paused or died ended
    its own process, the hook that keeps the session at work saw nothing running, and
    the repair waited until he looked.
    """

    def test_paused_is_not_finished_and_a_pass_is(self, tmp_path):
        b = Board(tmp_path, a="pass", b="assert 0", c="pass")
        assert "PAUSED AT CHUNK 2 of 3" in b.run()
        idle, why = b.may_go_idle()
        assert not idle and "PAUSED at chunk 2 of 3" in why, why
        #: the 2 commands it prints finish the run, though the list it was started with
        #: is gone; and re-checking the chunk is not yet carrying on
        (b.home / "list.txt").unlink()
        b.write("b", "pass")
        again, on = [ln.strip() for ln in why.splitlines() if "chunked_suite" in ln]
        assert "1 passed" in b.shell(again)
        assert not b.may_go_idle()[0]
        assert "COVERAGE COMPLETE" in b.shell(on)
        assert b.may_go_idle() == (True, "")
        #: and what it needs to carry on is kept where a restart leaves it alone, in
        #: 1 folder that git does not see
        kept = {p.name for p in (b.root / ".cdsfl_tmp").iterdir()}
        assert {"suite_chunked_failures.log", "suite_chunked_coverage.jsonl"} <= kept
        assert b.git("status", "--porcelain").split() == ["M", "bench/tests/test_b.py"]

    def test_a_live_run_and_a_killed_one(self, tmp_path):
        b = Board(tmp_path, a="pass", b="time.sleep(4)")
        p, pulse = b.start(), b.root / ".cdsfl_tmp/cy_run/cy_pulse.json"
        for _ in range(400):
            if pulse.is_file() and json.loads(pulse.read_text()).get("chunk") == 2:
                break
            time.sleep(0.05)
        idle, why = b.may_go_idle()
        assert not idle and "LIVE" in why and "chunk 2 of 2" in why, why
        p.kill()
        p.communicate()
        idle, why = b.may_go_idle()
        assert not idle and "KILLED at chunk 2 of 2" in why, why

    @pytest.mark.parametrize("setup, body, reason", [
        ("m.time_cap_s = lambda: 1.0", "time.sleep(4)", "hung or ran out of memory"),
        ("", "pathlib.Path('new.py').write_text('x')", "CHANGED while it ran"),
    ], ids=["a hang", "a changed file"])
    def test_what_else_pauses_it(self, tmp_path, setup, body, reason):
        b = Board(tmp_path, a=body, b="pass")
        out = b.run(setup=setup)
        assert "PAUSED AT CHUNK 1 of 2" in out and reason in out, out

    def test_it_says_so_again_every_minute(self, tmp_path):
        """A run that has stopped speaking can then be told from one at work."""
        b = Board(tmp_path, a="time.sleep(1)")
        out = b.run(setup="real, m.time = m.time, type('T', (), {k: getattr(m.time, k) for k "
                          "in dir(m.time) if k[0] != '_'})\n"
                          "m.time.time = staticmethod(lambda: real.time() * 100)\n"
                          "said, w = [], m.json.dumps\n"
                          "m.json.dumps = lambda d, **k: (said.append(d.get('state')), "
                          "w(d, **k))[1]\n"
                          "import atexit; atexit.register(lambda: print('SAID', "
                          "said.count('running')))")
        assert int(out.rsplit("SAID", 1)[1]) > 2, out

    @pytest.mark.parametrize("sig", ["SIGTERM", "SIGHUP", "SIGINT"])
    def test_a_killed_commit_check_is_not_written_down_as_a_pass(self, tmp_path, sig):
        """2 real boards, of 9 and 10 December, were killed and recorded as passed."""
        start, _, rest = HOOK.read_text(encoding="utf-8").partition(
            "trap _cdsfl_on_exit EXIT\n")
        end = "\n".join(rest.rstrip().splitlines()[-3:])
        subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
        paused = tmp_path / ".cdsfl_tmp/cy_run/cy_pulse.json"
        paused.parent.mkdir(parents=True)
        paused.write_text("{}")

        def row(body, kill=None):
            sh = tmp_path / "gate.sh"
            sh.write_text(start + "trap _cdsfl_on_exit EXIT\n" + body)
            # Started with SIGHUP and SIGINT at their defaults (late panel round, 2026-12-24): a
            # board started by `nohup` or as a background job hands both down IGNORED, a shell
            # may not trap a signal ignored on entry, and 2 of the 3 cases went red, hook unchanged.
            p = subprocess.Popen(["/bin/sh", str(sh)], cwd=tmp_path, start_new_session=True,
                                 preexec_fn=lambda: [signal.signal(s, signal.SIG_DFL)
                                                     for s in (signal.SIGHUP, signal.SIGINT)])
            if kill:
                time.sleep(0.4)
                os.kill(p.pid, getattr(signal, kill))
            p.wait(30)
            return json.loads((tmp_path / ".cdsfl_tmp/precommit_durations.jsonl")
                              .read_text().splitlines()[-1])

        killed = row("sleep 1 &\nwait $!\n" + end, sig)
        assert killed["exit"] != 0 and killed["why"] == "stopped-before-the-end", killed
        assert row('CDSFL_REFUSAL="a-reason"\nexit 1\n')["why"] == "a-reason"
        assert paused.exists()
        assert row(end)["exit"] == 0
        assert not paused.exists(), "a commit landed and a pause was left behind it"
