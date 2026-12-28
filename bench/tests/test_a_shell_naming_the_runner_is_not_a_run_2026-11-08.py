"""`pgrep -f` matched the `git commit` shell whose message named the runner.

THE DEFECT, OBSERVED TWICE WITH 2 DIFFERENT PIDS. `cy_monitor_gate.runner_processes`
finds runs that began before the pulse file existed with
`pgrep -f run_simulated_experiment.py`. `-f` matches the WHOLE COMMAND LINE, so
a process whose arguments merely NAME the runner is reported as a live run and
the gate refuses the stop up to `MAX_REFUSALS` times. On 2026-11-04T05:40 it
named pid 21974, which was the `git commit` shell itself -- its command line
carried a commit message describing this very blocker. Writing about the runner
was indistinguishable from running it. It recurred on the NEXT commit at
05:54:24 with pid 28697, `comm` `/bin/zsh`, whose command line named the runner
twice.

WHY SHELLS ARE EXCLUDED RATHER THAN PYTHON REQUIRED. The author's intent is kept:
ANY match counts, because over-refusing is recoverable and under-refusing is the
defect being closed. So what is removed is not a doubtful match but a
CATEGORICALLY IMPOSSIBLE one -- a shell cannot execute a `.py` in-process, and a
shell that SPAWNED a runner has a child that matches on its own with a non-shell
`comm`. Requiring python would instead UNDER-refuse for a runner started by any
other route, which is the failure the gate exists to prevent. A pid whose `comm`
cannot be read is KEPT, for the same reason.

WHY THIS FILE EXISTS AT ALL. `runner_processes` appeared in 0 test files. The 1
guard that existed, `test_the_cy_gate_refuses_while_a_run_is_live_2026-11-02.py`,
sets `CDSFL_CY_NO_PGREP` to switch this path OFF so it can isolate the pulse
path -- so the seam that made 1 path testable left the other covered by nothing.
That is the addition-nothing-reaches half of `additive-standard` applied to a
code path rather than a feature.
"""
from __future__ import annotations

import importlib.util
import json
import os
import pathlib
import subprocess
import time

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
HOOK = REPO / "hooks" / "cy_monitor_gate.py"
LIVE = pathlib.Path.home() / ".claude" / "hooks" / "cy_monitor_gate.py"
NAME = "run_simulated_experiment.py"


@pytest.fixture(scope="module")
def gate():
    spec = importlib.util.spec_from_file_location("cy_gate_under_test", HOOK)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _wait_for_pgrep(pid: int, timeout: float = 5.0, name: str = NAME) -> bool:
    """Poll until `pgrep -f` can see this pid, so the test is not a race."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        out = subprocess.run(["pgrep", "-f", name], capture_output=True, text=True)
        if str(pid) in (out.stdout or "").split():
            return True
        time.sleep(0.1)
    return False


@pytest.fixture
def shell_naming_the_runner():
    """A SHELL whose command line names the runner -- the false positive.

    ★ TWO COMMANDS, NOT ONE, AND THE ANTI-VACUITY TEST FOUND THIS BEFORE THE
    GUARD WAS EVEN PLACED. `sh -c 'sleep 20 # name'` EXECS `sleep` in place, so
    the process loses the whole comment from its command line and `pgrep -f`
    cannot see it -- measured 2026-11-08: comm became `sleep` and pgrep
    returned nothing. A second statement forces the shell to stay resident,
    comm `/bin/sh`. Without the anti-vacuity check this fixture would have
    passed the exclusion test by being invisible rather than by being excluded.
    """
    p = subprocess.Popen(["/bin/sh", "-c", f"sleep 20; true # {NAME}"])
    yield p
    p.kill()
    p.wait(timeout=5)


@pytest.fixture
def python_naming_the_runner():
    """A PYTHON process whose command line names the runner -- a true positive."""
    p = subprocess.Popen(["python3", "-c", f"import time; time.sleep(20)  # {NAME}"])
    yield p
    p.kill()
    p.wait(timeout=5)


class TestTheProbeIsFaithful:
    """ANTI-VACUITY. If `pgrep` cannot see the planted process, every assertion
    below passes while testing nothing -- the probe-manufactured failure of
    2026-11-02 in reverse."""

    def test_pgrep_sees_the_planted_shell(self, shell_naming_the_runner):
        assert _wait_for_pgrep(shell_naming_the_runner.pid), (
            "pgrep cannot see the planted shell, so the exclusion test is vacuous")

    def test_pgrep_sees_the_planted_python(self, python_naming_the_runner):
        assert _wait_for_pgrep(python_naming_the_runner.pid), (
            "pgrep cannot see the planted python, so the retention test is vacuous")


class TestAShellIsNotARun:
    def test_a_shell_naming_the_runner_is_not_reported(self, gate,
                                                       shell_naming_the_runner):
        """THE LIVE CASE: pids 21974 and 28697, both `git commit` shells."""
        assert _wait_for_pgrep(shell_naming_the_runner.pid)
        os.environ.pop("CDSFL_CY_NO_PGREP", None)
        assert str(shell_naming_the_runner.pid) not in gate.runner_processes()

    def test_a_python_naming_the_runner_is_still_reported(self, gate,
                                                          python_naming_the_runner):
        """NEGATIVE CONTROL. Excluding shells must not stop the gate working."""
        assert _wait_for_pgrep(python_naming_the_runner.pid)
        os.environ.pop("CDSFL_CY_NO_PGREP", None)
        assert str(python_naming_the_runner.pid) in gate.runner_processes()

    def test_the_program_that_starts_a_paid_run_is_reported_too(self, gate, monkeypatch):
        """This gate knew the name of the simulated start alone until 2026-12-27."""
        monkeypatch.delenv("CDSFL_CY_NO_PGREP", raising=False)
        name = "launch_exp42.py"
        p = subprocess.Popen(["python3", "-c", f"import time; time.sleep(20)  # bench/{name}"])
        try:
            assert _wait_for_pgrep(p.pid, name=name), "pgrep cannot see the stand-in"
            assert str(p.pid) in gate.runner_processes()
        finally:
            p.kill()
            p.wait(timeout=5)


class TestTheChoiceIsPinned:
    """★ `ps -o comm=` RETURNS A FULL PATH ON THIS MACHINE, measured 2026-11-08:
    `/bin/sh`, `/bin/zsh`, and for python
    `/Library/Frameworks/Python.framework/.../MacOS/Python`. So taking the
    BASENAME is load-bearing rather than tidy: comparing the raw string against
    a set of bare shell names would match nothing and the exclusion would be
    silently inert -- an addition nothing reaches."""

    def test_the_comm_is_read_as_a_basename(self, gate):
        """A full path must still classify, since that is what ps returns."""
        assert gate._shell_name("/bin/zsh") == "zsh"
        assert gate._shell_name("-zsh") == "zsh"
        assert gate._shell_name(
            "/Library/Frameworks/Python.framework/Versions/3.13/"
            "Resources/Python.app/Contents/MacOS/Python") == "Python"

    def test_a_dead_pid_keeps_the_pid(self, gate):
        """`ps` EXITS NON-ZERO for a pid that is gone, which is a different
        branch from an exception. Both must keep the pid."""
        assert gate._is_shell("99999999") is False

    def test_a_raising_ps_keeps_the_pid(self, gate, monkeypatch):
        """★ THE EXCEPT ARM HAD NO TEST REACHING IT, found 2026-11-08 by the
        mutation harness: inverting `except -> return True` left this guard
        GREEN, because `ps -p 99999999` exits non-zero rather than raising, so
        the test above exercises the returncode branch and never the handler.
        An untested arm is the addition-nothing-reaches half of
        `additive-standard` applied to error handling."""
        def _boom(*a, **k):
            raise subprocess.TimeoutExpired(cmd="ps", timeout=4)
        monkeypatch.setattr(gate.subprocess, "run", _boom)
        assert gate._is_shell("1") is False

    def test_the_exclusion_is_by_shell_not_by_interpreter(self, gate):
        """PINNED. Requiring python would UNDER-refuse for a runner started by
        any other route, which is the failure this gate exists to prevent."""
        assert "zsh" in gate._SHELLS and "bash" in gate._SHELLS
        assert "python3" not in gate._SHELLS and "python" not in gate._SHELLS

    def test_the_test_seam_still_isolates_the_pulse_path(self, gate, monkeypatch):
        """The older guard depends on this seam; it must keep working."""
        monkeypatch.setenv("CDSFL_CY_NO_PGREP", "1")
        assert gate.runner_processes() == []


class TestASecondSessionDoesNotRenewTheLimits:
    """★ WHY THIS GATE WAS PARKED FROM 2026-11-25 TO 2026-12-28. Its state held the
    count of 1 session, so the Stop of a 2nd live session reset `n` and `total`
    alike and neither limit could bind: 795 refusals against a ceiling of 180 on
    his machine. Played on the code as dispatched on 2026-12-27, 400 of 400 Stop
    events were refused for each of 2 sessions taking turns.

    Each test plays MORE Stop events than the ceiling, so a gate that never lets
    go cannot pass by running out of events first.
    """

    def _play(self, gate, sessions, observation):
        refused = {s: 0 for s in sessions}
        for i in range(gate.MAX_REFUSALS_PER_SESSION + 40):
            for s in sessions:
                refuse, _used, _total = gate.decide({"session_id": s}, [], [], observation(i))
                refused[s] += bool(refuse)
        return refused

    @pytest.mark.parametrize("sessions", [("A", "B"), ("A", "B", "C")])
    def test_sessions_taking_turns_are_each_let_go_at_the_limit_of_1_activity(
            self, gate, tmp_path, monkeypatch, sessions):
        monkeypatch.setenv("CDSFL_CY_STATE", str(tmp_path / "state.json"))
        refused = self._play(gate, sessions, lambda i: ["4242"])
        assert refused == {s: gate.MAX_REFUSALS for s in sessions}, refused

    def test_the_ceiling_of_a_session_holds_while_another_takes_turns(
            self, gate, tmp_path, monkeypatch):
        """A disjoint observation every time renews the count of the activity, by
        design. The ceiling of the session is then the only limit left."""
        monkeypatch.setenv("CDSFL_CY_STATE", str(tmp_path / "state.json"))
        refused = self._play(gate, ("A", "B"), lambda i: [str(50000 + i)])
        assert refused == {s: gate.MAX_REFUSALS_PER_SESSION for s in ("A", "B")}, refused

    def test_a_state_of_the_old_layout_is_carried_on_and_not_renewed(
            self, gate, tmp_path, monkeypatch):
        """The file on his machine is of the old layout. Its session goes on from
        its own count, and another session starts at 1."""
        state = tmp_path / "state.json"
        state.write_text('{"key": "S|e3", "n": 58, "act": ["pid:4242"], "epoch": 3, '
                         '"sess": "S", "total": 170}', encoding="utf-8")
        monkeypatch.setenv("CDSFL_CY_STATE", str(state))
        assert gate.decide({"session_id": "S"}, [], [], ["4242"]) == (True, 59, 171)
        assert gate.decide({"session_id": "T"}, [], [], ["4242"]) == (True, 1, 1)
        assert gate.decide({"session_id": "S"}, [], [], ["4242"]) == (True, 60, 172)
        assert gate.decide({"session_id": "S"}, [], [], ["4242"]) == (False, 61, 173)

    def test_a_session_silent_for_longer_than_a_pulse_may_count_is_forgotten(
            self, gate, tmp_path, monkeypatch):
        """So the file stays small. By TIME and not by number: no count of sessions
        taking turns can push one out, which would hand it a new limit."""
        state = tmp_path / "state.json"
        now, hour = time.time(), 3600
        state.write_text(json.dumps({"by_session": {
            "long ago": {"key": "long ago|e0", "n": 60, "total": 60,
                         "at": now - (gate.MAX_PULSE_AGE_HOURS + 1) * hour},
            "an hour ago": {"key": "an hour ago|e0", "n": 60, "total": 60, "at": now - hour}}}),
            encoding="utf-8")
        monkeypatch.setenv("CDSFL_CY_STATE", str(state))
        gate.decide({"session_id": "new"}, [], [], ["4242"])
        kept = json.loads(state.read_text(encoding="utf-8"))["by_session"]
        assert sorted(kept) == ["an hour ago", "new"], sorted(kept)
        assert gate.decide({"session_id": "an hour ago"}, [], [], ["4242"])[0] is False

    def test_a_session_alone_gets_its_own_limits_back_after_the_same_silence(
            self, gate, tmp_path, monkeypatch):
        """A session lives for weeks. Without this, 180 refusals would switch the gate
        off for the rest of its life, unless another session happened to stop."""
        state = tmp_path / "state.json"
        monkeypatch.setenv("CDSFL_CY_STATE", str(state))
        used = {"key": "A|e0", "n": 1, "total": gate.MAX_REFUSALS_PER_SESSION + 1}
        for hours, held in ((gate.MAX_PULSE_AGE_HOURS - 1, False),
                            (gate.MAX_PULSE_AGE_HOURS + 1, True)):
            state.write_text(json.dumps({**used, "sess": "A", "act": ["pid:1"], "epoch": 0,
                                         "by_session": {"A": {**used, "at": time.time() - hours * 3600}}}),
                             encoding="utf-8")
            assert gate.decide({"session_id": "A"}, [], [], ["4242"])[0] is held, hours

    def test_a_session_that_goes_on_being_held_is_not_renewed(
            self, gate, tmp_path, monkeypatch):
        """The silence is counted from its LAST refusal, not from its first one."""
        monkeypatch.setenv("CDSFL_CY_STATE", str(tmp_path / "state.json"))
        start = time.time()
        totals = []
        for hours in (0, 30, 60, 90):
            monkeypatch.setattr(gate.time, "time", lambda h=hours: start + h * 3600)
            totals.append(gate.decide({"session_id": "A"}, [], [], ["4242"])[2])
        assert totals == [1, 2, 3, 4], totals

    def test_a_session_is_judged_by_its_own_count_when_2_stop_at_once(
            self, gate, tmp_path, monkeypatch):
        """B, over its ceiling, stops between the count and the look of A."""
        monkeypatch.setenv("CDSFL_CY_STATE", str(tmp_path / "state.json"))
        spend = gate.spend
        for _ in range(gate.MAX_REFUSALS_PER_SESSION + 1):
            spend("B|e0")
        monkeypatch.setattr(gate, "spend", lambda key: (spend(key), spend("B|e0"))[0])
        assert gate.decide({"session_id": "A"}, [], [], ["4242"]) == (True, 1, 1)

    def test_a_session_let_go_beside_runs_is_held_again_after_the_silence(
            self, gate, tmp_path, monkeypatch):
        """★ seat cc2, 2026-12-28. A Stop let through past the ceiling is COUNTED, so
        if it renewed `at` a session working beside a run every 12 h was never
        forgotten: 0 of 28 such stops refused in 14 days, as with no forgetting at
        all. The silence that renews a session is 36 h without a REFUSAL."""
        monkeypatch.setenv("CDSFL_CY_STATE", str(tmp_path / "state.json"))
        clock = [time.time()]
        monkeypatch.setattr(gate.time, "time", lambda: clock[0])
        for i in range(gate.MAX_REFUSALS_PER_SESSION + 20):
            gate.decide({"session_id": "A"}, [], [], [str(50000 + i)])
            clock[0] += 1
        held = []
        for _ in range(8):                       # 4 days, 1 stop beside a run every 12 h
            clock[0] += 12 * 3600
            held.append(gate.decide({"session_id": "A"}, [], [], ["4242"])[0])
        assert held[:2] == [False, False], held  # within 36 h of the last refusal: let go
        assert held[2:] == [True] * 6, held      # from 48 h on: held again

    def test_refusals_stay_within_the_ceiling_in_any_36_hours(
            self, gate, tmp_path, monkeypatch):
        """The renewal must not hand out more: 1 stop every 10 min for 7 days, a new
        activity each time, and no 36 h ever hold more than the ceiling."""
        monkeypatch.setenv("CDSFL_CY_STATE", str(tmp_path / "state.json"))
        t0 = time.time()
        clock = [t0]
        monkeypatch.setattr(gate.time, "time", lambda: clock[0])
        times = []
        for i in range(7 * 24 * 6):
            clock[0] = t0 + i * 600
            if gate.decide({"session_id": "A"}, [], [], [f"y{i}"])[0]:
                times.append(clock[0])
        worst = max(sum(1 for u in times if t - 36 * 3600 <= u <= t) for t in times)
        assert worst == gate.MAX_REFUSALS_PER_SESSION, worst
        assert len(times) > gate.MAX_REFUSALS_PER_SESSION, len(times)  # it was renewed

    def test_a_session_that_reads_while_another_writes_sees_the_old_state_whole(
            self, gate, tmp_path, monkeypatch):
        """★ seat cc2, 2026-12-28. The state was emptied before it was written. A 2nd session
        reading in that moment read nothing and wrote back only itself."""
        state = tmp_path / "state.json"
        monkeypatch.setenv("CDSFL_CY_STATE", str(state))
        gate.decide({"session_id": "A"}, [], [], ["4242"])
        seen, new_files, put = [], [], os.replace

        def a_reader_first(new, old):
            seen.append(json.loads(state.read_text())["by_session"]["A"]["total"])
            new_files.append(new)
            put(new, old)
        monkeypatch.setattr(gate.os, "replace", a_reader_first)
        gate.decide({"session_id": "B"}, [], [], ["4242"])
        assert seen and set(seen) == {1}
        assert {"A", "B"} <= set(json.loads(state.read_text())["by_session"])
        assert new_files and not [f for f in new_files if os.path.exists(f)]

    @pytest.mark.parametrize("content", [
        "{broken", '{"by_session": {"A": 5}}', '{"by_session": [1]}',
        '{"sess": "A", "key": "A|e0", "n": "x", "total": null}',
        '{"by_session": {"A": {"key": "A|e9", "n": 1, "total": 1e999, "at": 4e9}}}',
        '{"act": 5}', '{"epoch": "x"}',
        '{"sess": "A", "key": "A|e9", "n": 1, "total": 1e999}',     # reaches the count whatever `at` is
        '{"by_session": {"A": {"key": "A|e0", "n": 61, "total": 181, "at": 4e9}}}',
        '{"by_session": {"A": {"key": "A|e0", "n": 61, "total": 181, "at": 1e999}}}'])
    def test_a_damaged_state_starts_anew_and_does_not_switch_the_gate_off(
            self, gate, tmp_path, monkeypatch, content):
        state = tmp_path / "state.json"
        state.write_text(content, encoding="utf-8")
        monkeypatch.setenv("CDSFL_CY_STATE", str(state))
        assert gate.decide({"session_id": "A"}, [], [], ["4242"]) == (True, 1, 1)


@pytest.mark.parametrize("content", [
    "null", "[1]", '{"written_at": "x", "pid": 1}', '{"written_at": NaN}', '{"written_at": 1e999}',
    '{"written_at": 17'])
def test_a_damaged_pulse_does_not_hide_the_run_beside_it(gate, tmp_path, monkeypatch, content):
    """Each of the first 3 raised outside the `try` of `live_runs()`, and `main()` then let every Stop
    through beside every live run for as long as the file lay there (seat fable, 2026-12-28)."""
    import json
    import os
    import time
    for name, text in (("run0_damaged", content), ("run1", json.dumps(
            {"written_at": time.time(), "pid": os.getpid(), "rounds": 1}))):
        (tmp_path / name).mkdir()
        (tmp_path / name / "cy_pulse.json").write_text(text, encoding="utf-8")
    monkeypatch.setenv("CDSFL_CY_LOGS", str(tmp_path))
    live, unwatched = gate.live_runs()
    assert [r["dir"] for r in live] == ["run1"] and unwatched == []
    assert "run1" in gate.message(live, unwatched, [])


def test_the_committed_hook_is_the_one_that_runs():
    """3 of the 4 earlier hooks existed in no repository at all."""
    assert HOOK.read_bytes() == LIVE.read_bytes()
    assert HOOK.stat().st_ino == LIVE.stat().st_ino, (
        "the repo copy and the live hook are no longer the same inode")
