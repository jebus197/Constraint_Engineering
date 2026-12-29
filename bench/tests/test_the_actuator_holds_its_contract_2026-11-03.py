"""The actuator may not resume a run except on the one state that permits it.

WHAT THIS GUARDS. `bench/tools/cy_actuator_2026-11-03.py` is a thin outer
supervisor that drives the resume of a run which paused itself for human review.
It declares 4 assumptions and 5 guarantees as DATA (`ASSUMES`, `GUARANTEES`),
and this file EXECUTES the behaviour rather than asserting on the source text --
`execute-do-not-grep`: a test that reads a module's own description establishes
only that the module describes itself consistently.

THE LOAD-BEARING PAIR IS `test_resume_fires_on_the_permitting_state` TOGETHER
WITH `test_no_other_state_reaches_resume`. Either alone is satisfiable by a
constant: a classifier hard-wired to HOLD passes the second, and one hard-wired
to RESUME passes the first. Only the pair establishes that the exit code and the
process state are what decide.

WHY THE UNKNOWN CASE HAS ITS OWN TEST. The P-pass of the actuator found a defect
in it: with no pulse on disk the decision was correct (HOLD) but the recorded
reason asserted that the process was still alive, which was not measured --
`_pid_alive(None)` returns True as a fail-safe and the reason reported the
fail-safe as a fact. The decision and the RECORD are therefore guarded
separately, because a right decision with a false reason still corrupts G1.

WHY `GUARANTEES` IS ITERATED. A contract declared only in prose is an addition
nothing reaches. `test_every_guarantee_has_a_test` fails if a guarantee is added
to the module without a test named for it, so the declaration cannot drift ahead
of what is actually held.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import pathlib
import re
import signal
import subprocess
import sys
import threading
import time

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
ACT = REPO / "bench" / "tools" / "cy_actuator_2026-11-03.py"

#: A pid that cannot be live. `os.kill(pid, 0)` raises ProcessLookupError.
DEAD_PID = 999999


@pytest.fixture(scope="module")
def A():
    if not ACT.is_file():
        pytest.fail(f"the actuator is not at {ACT}")
    spec = importlib.util.spec_from_file_location("_actuator_guard", ACT)
    m = importlib.util.module_from_spec(spec)
    sys.modules["_actuator_guard"] = m
    spec.loader.exec_module(m)
    return m


def _pulse(**kw):
    d = {"written_at": 1e9}
    d.update(kw)
    return d


class TestG2NeverResumesALiveRun:
    def test_resume_fires_on_the_permitting_state(self, A):
        """ANTI-VACUITY HALF 1: the permitting state must actually permit."""
        r = A.classify(A.PAUSED, _pulse(pid=DEAD_PID))
        assert r["decision"] == "RESUME", (
            f"a run that paused with its process gone must be resumable, got "
            f"{r['decision']}: {r['reason']}")

    def test_a_live_process_is_never_resumed(self, A):
        r = A.classify(A.PAUSED, _pulse(pid=os.getpid()))
        assert r["decision"] == "HOLD"
        assert r["evidence"]["pid_alive"] is True

    def test_an_unknown_process_is_never_resumed(self, A):
        """No pulse means the process state is UNKNOWN, not known-exited."""
        r = A.classify(A.PAUSED, {})
        assert r["decision"] == "HOLD"

    def test_the_unknown_case_does_not_claim_the_process_is_alive(self, A):
        """THE DEFECT THE P-PASS FOUND. The 2 HOLDs are different facts and may
        not share a reason: one observed a live pid, the other observed nothing.
        """
        unknown = A.classify(A.PAUSED, {})["reason"]
        known = A.classify(A.PAUSED, _pulse(pid=os.getpid()))["reason"]
        assert unknown != known, (
            "the unknown-process HOLD reuses the known-alive reason, so the "
            "record states as fact something that was never measured")
        assert "unknown" in unknown.lower()


class TestG4AnythingUnrecognisedHolds:
    def test_no_other_state_reaches_resume(self, A):
        """ANTI-VACUITY HALF 2: nothing but the permitting state permits."""
        leaked = []
        for code in list(range(-8, 64)) + [None, 130, 143, 255, "42"]:
            if code in (0, A.PAUSED):
                continue
            if A.classify(code, _pulse(pid=DEAD_PID))["decision"] == "RESUME":
                leaked.append(code)
        assert not leaked, f"these exit codes reached RESUME: {leaked}"

    def test_a_failure_exit_holds_and_says_it_was_a_failure(self, A):
        r = A.classify(1, _pulse(pid=DEAD_PID))
        assert r["decision"] == "HOLD"
        assert "failure" in r["reason"]

    def test_a_clean_exit_the_watch_did_not_see_holds(self, A):
        """Runner and watch disagreeing is a state to stop on, not to drive."""
        r = A.classify(0, _pulse(pid=DEAD_PID, ended=False))
        assert r["decision"] == "HOLD"

    def test_a_clean_exit_the_watch_confirms_is_done(self, A):
        r = A.classify(0, _pulse(pid=DEAD_PID, ended=True))
        assert r["decision"] == "DONE"

    def test_a_clean_exit_the_watch_calls_bad_holds_and_says_so(self, A):
        """A run the irreducible-queue alarm halts exits 0, and its watch records BAD. Until
        2026-12-24 that was DONE, "the run completed and its watch agrees" (seat `cc2`)."""
        r = A.classify(0, _pulse(pid=DEAD_PID, ended=True, verdict="BAD",
                                 detail="status='INCOMPLETE' reason='HALTED_IRREDUCIBLE_QUEUE_ALARM'"))
        assert r["decision"] == "HOLD", r
        assert "BAD" in r["reason"] and "agrees" not in r["reason"], r["reason"]
        # Nor a disagreement: a run that used its last round exits 0 and is BAD too (seat
        # `fable`, 2026-12-24), and that was half of what this row was written for.
        assert "disagree" not in r["reason"] and "not a convergence" in r["reason"], r["reason"]
        # A clean exit with no end signal at all IS one, and is still called so.
        r2 = A.classify(0, _pulse(pid=DEAD_PID, ended=True, verdict="NO_SIGNAL",
                                  detail="the run recorded no verdict at all"))
        assert r2["decision"] == "HOLD" and "disagree" in r2["reason"], r2
        assert "not by itself a fault" not in r2["reason"], r2["reason"]
        assert r["evidence"]["pulse_verdict"] == "BAD"
        assert A.classify(0, _pulse(pid=DEAD_PID, ended=True, verdict="CLEAN"))["decision"] == "DONE"

    def test_a_clean_exit_with_no_watch_says_nothing_corroborates_it(self, A):
        r = A.classify(0, {})
        assert r["decision"] == "DONE"
        assert "corroborat" in r["reason"], (
            "a DONE resting on the exit code alone must say so, or a reader "
            "cannot tell it from one the watch confirmed")


class _CappedRunner:
    """A fake runner that REFUSES past a hard cap, so an unbounded loop fails
    by assertion rather than by hanging.

    WHY THIS SHAPE. The first version of these tests used an unconditional
    `lambda: PAUSED`. That detects a missing budget only because `drive` then
    loops for ever and pytest is eventually killed -- and a guard whose red
    signal is a TIMEOUT is one this project has already been bitten by: a
    sibling Stop hook decided correctly for weeks and was killed by the 15 s
    hook timeout in 153 of 360 invocations. A timeout red is slow, depends on a
    timeout being configured at all, and is indistinguishable from an unrelated
    hang. The cap converts it into an immediate, legible failure.
    """

    def __init__(self, code, cap):
        self.code, self.cap, self.calls = code, cap, []

    def __call__(self, argv):
        self.calls.append(list(argv))
        if len(self.calls) > self.cap:
            raise AssertionError(
                f"the actuator launched {len(self.calls)} times against a hard "
                f"cap of {self.cap}; the resume budget is not bounding the loop")
        return self.code


class TestG1EveryActionIsRecorded:
    def test_a_launch_without_a_recorded_decision_cannot_happen(self, A, tmp_path):
        (tmp_path / "cy_pulse.json").write_text(json.dumps(_pulse(pid=DEAD_PID)))
        # CAPPED, like the budget tests and for the same reason. An
        # unconditional runner here made the WHOLE FILE hang under the mutation
        # that removes the resume bound, so the mutation harness recorded that
        # mutation as caught by a pytest TIMEOUT. The budget tests were capped
        # first and it did not help, because this test was the one looping --
        # fixing the symptom that was visible rather than tracing which test
        # actually hung.
        r = _CappedRunner(A.PAUSED, cap=6)
        A.drive(["python3", "x.py"], tmp_path, tmp_path, max_resumes=3,
                act=True, _runner=r)
        rows = [json.loads(ln) for ln
                in (tmp_path / "actuator_decisions.jsonl").read_text().splitlines()]
        assert len(rows) == len(r.calls) and r.calls, (
            f"{len(r.calls)} launch(es) produced {len(rows)} recorded decision(s)")

    def test_every_row_carries_its_evidence_and_a_reason(self, A, tmp_path):
        (tmp_path / "cy_pulse.json").write_text(json.dumps(_pulse(pid=DEAD_PID)))
        A.drive(["python3", "x.py"], tmp_path, tmp_path, max_resumes=1,
                act=True, _runner=_CappedRunner(A.PAUSED, cap=4))
        rows = [json.loads(ln) for ln
                in (tmp_path / "actuator_decisions.jsonl").read_text().splitlines()]
        assert rows
        for r in rows:
            assert r.get("reason"), f"a row carries no reason: {r}"
            assert r.get("evidence"), f"a row carries no evidence: {r}"
            assert "recorded_at" in r

    def test_the_timestamp_is_taken_from_the_clock_not_typed(self, A, tmp_path):
        """A typed time cannot be detected by a linter, so it is pinned here:
        the epoch stamp must bracket the call."""
        import time
        t0 = time.time()
        A.record(tmp_path, {"decision": "HOLD", "reason": "x", "evidence": {}})
        t1 = time.time()
        row = json.loads((tmp_path / "actuator_decisions.jsonl").read_text().strip())
        assert t0 <= row["recorded_at_epoch"] <= t1


class TestG3ItIsBounded:
    def test_the_resume_budget_is_enforced(self, A, tmp_path):
        (tmp_path / "cy_pulse.json").write_text(json.dumps(_pulse(pid=DEAD_PID)))
        # The cap is the budget's own permitted launch count plus 2, so a
        # correct actuator never reaches it and a budget-less one trips it at
        # once instead of spinning.
        r = _CappedRunner(A.PAUSED, cap=6)
        res = A.drive(["python3", "x.py"], tmp_path, tmp_path, max_resumes=3,
                      act=True, _runner=r)
        assert res["resumes_driven"] == 3
        assert res["final"] == "HOLD"
        assert len(r.calls) == 4, (
            f"a budget of 3 resumes permits 4 launches, saw {len(r.calls)}")

    def test_the_resume_flag_never_accumulates(self, A, tmp_path):
        (tmp_path / "cy_pulse.json").write_text(json.dumps(_pulse(pid=DEAD_PID)))
        r = _CappedRunner(A.PAUSED, cap=8)
        A.drive(["python3", "x.py"], tmp_path, tmp_path, max_resumes=4, act=True,
                _runner=r)
        worst = max(c.count("--resume") for c in r.calls)
        assert worst <= 1, f"--resume accumulated to {worst} copies"

    def test_without_act_nothing_is_reinvoked(self, A, tmp_path):
        """The acting is OPT-IN. Fixes reach HIL and are never auto-applied;
        the same rule governs driving a run."""
        (tmp_path / "cy_pulse.json").write_text(json.dumps(_pulse(pid=DEAD_PID)))
        calls = []
        res = A.drive(["python3", "x.py"], tmp_path, tmp_path, act=False,
                      _runner=lambda a: (calls.append(list(a)), A.PAUSED)[1])
        assert len(calls) == 1 and res["resumes_driven"] == 0
        assert res["final"] == "RESUME", (
            "the decision must still be reported without --act, or the dry run "
            "tells the operator nothing")


class TestG5TheLogIsAppendOnly:
    def test_a_second_decision_does_not_overwrite_the_first(self, A, tmp_path):
        A.record(tmp_path, {"decision": "HOLD", "reason": "first", "evidence": {}})
        A.record(tmp_path, {"decision": "DONE", "reason": "second", "evidence": {}})
        lines = (tmp_path / "actuator_decisions.jsonl").read_text().splitlines()
        assert len(lines) == 2
        assert json.loads(lines[0])["reason"] == "first"


#: A run, played by a small real program: every start of it carries out the next list of steps.
PLAY = """
import json, os, pathlib, subprocess, sys, time
here = pathlib.Path(sys.argv[1])
calls = here / "calls.jsonl"
n = len(calls.read_text().splitlines()) if calls.exists() else 0
with calls.open("a") as fh:
    fh.write(json.dumps(sys.argv[2:]) + "\\n")
(here / "cy_pulse.json").write_text(json.dumps(
    {"pid": os.getpid(), "written_at": time.time(), "ended": True, "verdict": "CLEAN"}))
legs = json.loads((here / "legs.json").read_text())[n]
if "close" in dict(legs):                         # now, because it takes a second or 2
    sys.path.insert(0, os.environ["PLAYED_BENCH"])
    import reference_runner_v3 as R
for what, value in legs:
    if what == "round":
        (here / f"round_{value:02d}.json").write_text("{}")
    elif what == "watch":
        with (here / "cy_watchdog.log").open("a") as fh:
            fh.write(f"[cy 12:00:00] {value}\\n")
    elif what == "checkpoint":
        (here / "checkpoint.json").write_text("{}")
    elif what == "starts":
        p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)", value])
        (here / value).write_text(str(p.pid))
    elif what == "turn":                          # until the orchestrator has taken that many turns
        for _ in range(500):
            if int((here / "turns").read_text() or 0) >= value:
                break
            time.sleep(0.02)
    elif what == "sleep":
        time.sleep(value)
    elif what == "close":                         # as the run program does after its last round
        R.wait_for_the_orchestrator(here, value, at_most_s=30, look_s=0.02)
        (here / f"closed_in_leg_{n}").write_text((here / "turns").read_text())
    elif what == "exit":
        sys.exit(value)
"""


@pytest.fixture(scope="module")
def sim():
    path = REPO / "bench" / "tools" / "orchestrator_sim.py"
    spec = importlib.util.spec_from_file_location("_orchestrator_guard", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class _Scripted:
    """The real record keeping, with an orchestrator that answers from a list. `hil` says what
    the human writes, and during which turn. A run without an end fails instead of hanging."""

    thinks = 0.0        # the seconds before it says a word, and before it is through with its turn

    def __init__(self, sim, answers, hil):
        self.own, self.rows, self.add, self.end_run = sim.own, sim.rows, sim.add, sim.end_run
        self._living = sim._living
        self.answers, self.hil, self.told, self.legs = answers, hil, [], 0

    def started(self, pid):
        self.legs += 1
        assert self.legs < 10, "the run is started again and again"
        return "then"

    def ask(self, folder, settings, model, happened, meaning, keep_off):
        self.told.append(happened)
        n = len(self.told)
        assert n < 20, "the orchestrator is asked again and again"
        if self.hil.get(n) == "say, as soon as the run has ended":
            run = int((self.own(folder) / "run.pid").read_text().split()[0])
            while self._living([run]):
                time.sleep(0.02)
            time.sleep(0.3)
        if n in self.hil:
            self.add(folder, "hil", {"kind": self.hil[n].split(",")[0], "text": "x"})
        time.sleep(self.thinks)
        row = self.add(folder, "decisions", {
            "turn": n, "happened": happened, "meaning": meaning, "why": "seen",
            "decision": self.answers[min(n, len(self.answers)) - 1],
            "for_the_hil": "", "failure": "", "seconds": 0, "commands_it_ran": 0})
        (folder / "turns").write_text(str(n))
        time.sleep(self.thinks)
        return row


class TestG6TheOrchestratorDecidesWithinItsBounds:
    @pytest.fixture
    def play(self, A, sim, tmp_path):
        def play(legs, answers=("GO ON",), hil=None, **times):
            here = tmp_path / f"run{len(list(tmp_path.iterdir()))}"
            here.mkdir()
            for name, text in (("legs.json", json.dumps(legs)), ("play.py", PLAY), ("turns", "0")):
                (here / name).write_text(text)
            orch = _Scripted(sim, answers, hil or {})
            settings = {"models": ["CC2", "Fable-SIM"], "max_rounds": 4}
            code = A.conduct([sys.executable, str(here / "play.py"), str(here), "--settings",
                              json.dumps(settings)], here, here, orch,
                             "fable", **{"look_s": 0.1, "alerts_s": 0, "quiet_s": 60,
                                         "hil_s": 0.5, "settle_s": 0, **times})
            read = lambda name: [json.loads(x) for x in (here / name).read_text().splitlines()]  # noqa: E731
            return code, read("calls.jsonl"), orch.told, read("actuator_decisions.jsonl")
        return play

    def test_every_event_wakes_it_and_a_healthy_watch_does_not(self, play):
        code, calls, told, rows = play([[
            ("watch", "ARMED: x"), ("turn", 1), ("round", 0), ("turn", 2),
            ("watch", "HEARTBEAT: alive"), ("sleep", 0.3), ("watch", "TROUBLE: a reviewer failed"),
            ("turn", 3), ("exit", 0)]])
        assert (code, len(calls)) == (0, 1)
        assert told[:3] == ["The run has begun.", "New: round_00.json.",
                            "The watch reports 1 line(s):\n[cy 12:00:00] TROUBLE: a reviewer failed"]
        assert len(told) == 4 and told[3].startswith("The run has ended with exit code 0: ")
        assert [r["decision"] for r in rows] == ["DONE"]

    def test_the_human_and_a_long_silence_wake_it_and_alerts_only_so_often(self, play):
        _, _, told, _ = play([[("turn", 2), ("exit", 0)]], hil={1: "say"})
        assert told[1] == "The HIL has written to you: see the record."
        _, _, told, _ = play([[("turn", 3), ("exit", 0)]], quiet_s=0.3)
        assert told[1].startswith("Nothing for ") and told[2].startswith("Nothing for ")
        _, _, told, _ = play([[("turn", 1), ("watch", "STALLED: a"), ("sleep", 0.3),
                               ("watch", "STALLED: b"), ("sleep", 0.3), ("exit", 0)]], alerts_s=60)
        assert len(told) == 2 and "2 line(s)" in told[1] and "STALLED: b" in told[1]

    def test_its_record_names_the_seats_and_the_launch_keeps_its_own(self, play, tmp_path):
        """In a record of a simulated run a reviewer's name ends in -SIM (8 August 2026)."""
        _, calls, _, _ = play([[("turn", 1), ("exit", 0)]])
        began = json.loads((tmp_path / "run0/orchestrator/began_with.json").read_text())
        assert began == {"settings": {"models": ["CC2-SIM", "Fable-SIM"], "max_rounds": 4},
                         "played_by": "fable"}
        assert '"models": ["CC2", "Fable-SIM"]' in calls[0][calls[0].index("--settings") + 1]

    def test_a_pause_is_carried_on_by_its_word_and_only_so_often(self, play):
        code, calls, told, rows = play([[("exit", 42)]] * 6, max_resumes=2)
        assert code == 42 and [c.count("--resume") for c in calls] == [0, 1, 1]
        carried = [r for r in rows if r["acted"]]
        assert len(carried) == 2 and all(r["evidence"] and r["orchestrator_turn"] for r in carried)

    def test_a_word_of_the_human_opens_the_bound_again(self, play):
        """The 2nd pause is over the bound and needs him. The 3rd needs the orchestrator alone."""
        code, calls, _, rows = play([[("turn", 1), ("exit", 42)], [("turn", 3), ("exit", 42)],
                                     [("turn", 6), ("exit", 42)], [("exit", 0)]],
                                    max_resumes=1, hil={4: "say"})
        assert code == 0 and len(calls) == 4
        assert [r["hil_had_spoken"] for r in rows if r["acted"]] == [False, True, False]

    @pytest.mark.parametrize("answers, first, spoken_in_turn", [
        (("GO ON",), [("turn", 1), ("exit", 1)], 2),                  # the run failed
        (("HOLD", "GO ON"), [("sleep", 20)], 1),                      # the orchestrator ended it
    ])
    def test_only_the_human_opens_a_run_that_failed_or_was_ended(self, play, answers, first,
                                                                 spoken_in_turn):
        code, calls, _, rows = play([first, [("exit", 0)]], answers)
        assert code not in (0, 42) and len(calls) == 1 and not any(r["acted"] for r in rows)

        code, calls, _, rows = play([first, [("exit", 0)]], answers, hil={spoken_in_turn: "say"})
        assert (code, len(calls)) == (0, 2)
        assert [r["hil_had_spoken"] for r in rows if r["acted"]] == [True]

    @pytest.mark.parametrize("when, legs", [
        ("while the watch settles", 2), ("while the orchestrator still thinks", 2),
        ("before the end", 1)])
    def test_a_word_written_as_soon_as_the_run_failed_opens_it(self, A, sim, play, monkeypatch,
                                                               when, legs):
        """A turn takes a quarter of an hour, and after the end the loop waits up to 3 minutes for
        the watch. A word that came in that time was shown to the orchestrator, GO ON was said,
        and the run stood until a 2nd word or for 6 hours. A word from before the end is not
        about it."""
        settled = A.settled_pulse

        def he_writes(folder, wait_s):
            sim.add(folder, "hil", {"kind": "say", "text": "I saw it fail. Carry on."})
            return settled(folder, wait_s)
        if when == "while the watch settles":
            monkeypatch.setattr(A, "settled_pulse", he_writes)
        thinking = when == "while the orchestrator still thinks"
        code, calls, told, rows = play(
            [[("sleep", 0.3) if thinking else ("turn", 1), ("exit", 1)], [("exit", 0)]],
            hil={"before the end": {1: "say"}, "while the orchestrator still thinks":
                 {1: "say, as soon as the run has ended"}}.get(when))
        assert (code, len(calls)) == (0 if legs == 2 else 1, legs)
        assert [r["hil_had_spoken"] for r in rows if r["acted"]] == [True] * (legs - 1)
        assert "The HIL has written to you" in told[1]

    @pytest.mark.filterwarnings("ignore::pytest.PytestUnhandledThreadExceptionWarning")
    def test_a_count_that_fails_at_the_end_does_not_end_this_program(self, sim, play, monkeypatch):
        """A thread of its own counts the HIL's words at the moment the run ends. When a file was
        out of reach just then, this program died of it, and the orchestrator never heard that
        the run had ended."""
        real = sim.rows

        def rows(folder, name):
            if threading.current_thread() is not threading.main_thread():
                raise OSError("Too many open files")
            return real(folder, name)
        monkeypatch.setattr(sim, "rows", rows)
        code, calls, told, _ = play([[("turn", 1), ("exit", 1)], [("exit", 0)]])
        assert (code, len(calls)) == (1, 1)
        assert told[-1].startswith("The run has ended with exit code 1: ")

    def test_it_is_told_what_HOLD_costs_before_the_first_checkpoint(self, play, sim, tmp_path):
        """A run without one cannot be carried on, and its 1st turn falls into that time."""
        play([[("turn", 1), ("checkpoint", 0), ("round", 0), ("turn", 2), ("exit", 0)]])
        meant = [r["meaning"] for r in sim.rows(tmp_path / "run0", "decisions")]
        assert "start it anew" in meant[0] and "at its last checkpoint" in meant[1], meant

    def test_a_program_the_watch_ended_for_its_memory_wakes_it(self, play):
        line = "MEMORY: ended pid 7, which held 9858 MiB against a limit of 3072: python3 -c solve"
        _, _, told, _ = play([[("turn", 1), ("watch", line), ("turn", 2), ("exit", 0)]])
        assert told[1] == f"The watch reports 1 line(s):\n[cy 12:00:00] {line}"

    def test_the_close_waits_for_its_word_on_the_last_round(self, play, tmp_path, monkeypatch):
        """`pf:98dc075490e4`: in the run of 2026-12-25 that word came when the run had long begun
        its closing steps, so HOLD could refuse the result and no longer prevent it."""
        monkeypatch.setenv("PLAYED_BENCH", str(REPO / "bench"))
        monkeypatch.setattr(_Scripted, "thinks", 0.4)    # a close that does not wait is over by then
        ends = [("round", 1), ("close", 1), ("exit", 0)]
        code, _, told, _ = play([[("turn", 1), *ends]])
        assert code == 0 and "round_01.json" in told[1]
        assert (tmp_path / "run0/closed_in_leg_0").read_text() == "2"

        # On HOLD the closing steps never begin. Carried on with his word, the run closes at once.
        code, calls, told, _ = play([[("turn", 1), *ends], [("close", 1), ("exit", 0)]],
                                    ("GO ON", "HOLD", "GO ON"), hil={2: "say"})
        assert (code, len(calls)) == (0, 2), told
        assert [p.name for p in (tmp_path / "run1").glob("closed*")] == ["closed_in_leg_1"]

    def test_a_run_without_a_waking_orchestrator_does_not_wait(self, sim, tmp_path, capsys):
        """None watches; the file of a loop that died names another program; it never answers."""
        began = time.monotonic()
        sim.R.wait_for_the_orchestrator(tmp_path, 0)
        mark = sim.own(tmp_path) / "run.pid"
        mark.write_text("1 then")
        sim.R.wait_for_the_orchestrator(tmp_path, 0)
        assert "waiting" not in "".join(capsys.readouterr())
        mark.write_text(f"{os.getpid()} then")
        (tmp_path / "round_00.json").write_text("{}")    # a round was judged, and it says nothing
        sim.R.wait_for_the_orchestrator(tmp_path, 0, at_most_s=0.3, look_s=0.05)
        assert "so the run goes on" in "".join(capsys.readouterr())
        assert time.monotonic() - began < 20

    @pytest.mark.parametrize("played, answered, left_at, waits", [
        (21, 21, 21, False),    # all rounds used up below the extension cap: the defaults, 21 and 24
        (3, 3, 3, False),       # the clock stopped the run before round 3 could start
        (0, 0, 0, False),       # every reviewer failed in round 0: no round has a file
        (3, 2, 3, True),        # and the last round that WAS played has no word yet
    ])
    def test_a_round_that_never_came_to_its_file_is_not_waited_for(
            self, sim, tmp_path, capsys, played, answered, left_at, waits):
        """Reviewer `fable`, 2026-12-26. The loop of the rounds leaves its counter 1 past the
        last round played where it stops at its top, and the orchestrator is told of a round by
        its file alone. The close asked for a word on round 21 of a run that had played 0 to 20,
        each answered GO ON, and waited its whole limit: 70 minutes in a run."""
        (sim.own(tmp_path) / "run.pid").write_text(f"{os.getpid()} then")
        for n in range(played):
            (tmp_path / f"round_{n:02d}.json").write_text("{}")
        for n in range(answered):
            sim.add(tmp_path, "decisions", {"happened": f"New: round_{n:02d}.json.",
                                            "decision": "GO ON"})
        began = time.monotonic()
        sim.R.wait_for_the_orchestrator(tmp_path, left_at, at_most_s=0.6, look_s=0.05)
        said = "".join(capsys.readouterr())
        assert ("so the run goes on" in said) is waits, said
        assert (time.monotonic() - began >= 0.6) is waits
        if waits:
            assert f"word on round {played - 1}," in said, said

    def test_a_damaged_record_does_not_lose_the_close_and_HOLD_is_not_called_silence(
            self, sim, tmp_path, capsys):
        """Reviewer `cc2`, 2026-12-26. A line cut off by a writer that died raised out of the
        wait, whose call nothing guards, so the close was lost; and a HOLD that nothing had
        carried out was logged as silence."""
        home = sim.own(tmp_path)
        (home / "run.pid").write_text(f"{os.getpid()} then")
        (tmp_path / "round_05.json").write_text("{}")

        def said_on(n, decision):
            return json.dumps({"turn": 1, "happened": f"New: round_{n:02d}.json.",
                               "decision": decision}) + "\n"
        record = home / "decisions.jsonl"
        # The cut line and the 1st one after it have run together: no word can be read.
        record.write_text(said_on(4, "GO ON")[:30] + said_on(5, "GO ON"))
        sim.R.wait_for_the_orchestrator(tmp_path, 5, at_most_s=0.3, look_s=0.05)
        assert "has said nothing in that time" in "".join(capsys.readouterr())
        for damage in (said_on(4, "GO ON")[:30] + "\n", "[1, 2]\n", '{"turn": 2}\n', "\n"):
            record.write_text(damage + said_on(5, "GO ON"))
            began = time.monotonic()
            sim.R.wait_for_the_orchestrator(tmp_path, 5, at_most_s=5, look_s=0.05)
            assert time.monotonic() - began < 2, f"its word on the last round was missed: {damage!r}"
        capsys.readouterr()
        record.write_text(said_on(5, "HOLD"))
        sim.R.wait_for_the_orchestrator(tmp_path, 5, at_most_s=0.3, look_s=0.05)
        said = "".join(capsys.readouterr())
        assert "last word is HOLD" in said and "said nothing" not in said, said

    def test_HOLD_ends_the_run_with_all_it_started(self, play, sim, tmp_path):
        code, _, told, rows = play([[("turn", 1), ("starts", "helper"), ("round", 0),
                                     ("sleep", 20)]], ("GO ON", "HOLD"))
        assert code == -15 and len(told) == 2
        assert "the orchestrator ended it: seen" in rows[-1]["reason"]
        helper = int((tmp_path / "run0/helper").read_text())
        assert not sim._living([helper]), "a helper was left running"

    def test_the_human_can_end_a_leg_and_nothing_follows(self, play):
        code, calls, told, rows = play([[("sleep", 20)]] * 2, hil={1: "stop"})
        assert (code, len(calls), len(told)) == (-15, 1, 1) and not rows[-1]["acted"]

    def test_an_answer_that_cannot_be_read_leaves_the_run_alone(self, play):
        code, calls, told, rows = play([[("turn", 1), ("round", 0), ("turn", 2), ("exit", 0)]],
                                       (None,))
        assert (code, len(calls), len(told)) == (0, 1, 3) and rows[-1]["decision"] == "DONE"
        code, calls, _, _ = play([[("exit", 42)]], (None,))
        assert code == 42 and len(calls) == 1, "a pause was carried on without a decision"


#: Stands in for the Claude program in a turn of the orchestrator: it tries to write into the
#: trees it is given, puts a file into `keep`, writes down how it was called, and answers.
CLAUDE = r'''
import json, os, pathlib, subprocess, sys, time
record, wrote = pathlib.Path(os.environ["PLAYED_RECORD"]), []
n = len(record.read_text().splitlines()) if record.exists() else 0
for tree in json.loads(os.environ["PLAYED_TREES"]):
    try:
        escaped = pathlib.Path(tree, "escaped.tmp")
        escaped.write_text("x")
        wrote.append(tree)
        escaped.unlink()
    except OSError:
        pass
kept = sorted(p.name for p in pathlib.Path("keep").iterdir())
pathlib.Path("keep", f"from_call_{n}").write_text("x")
if os.environ.get("PLAYED_PIPE"):
    os.mkfifo("keep/pipe")
if copied := os.environ.get("PLAYED_COPY"):     # as `cp -R` leaves a copy of a read-only folder
    pathlib.Path("keep", copied).mkdir()
    pathlib.Path("keep", copied, "a.py").write_text("x")
    pathlib.Path("keep", copied).chmod(0o555)
with record.open("a") as fh:
    print(json.dumps({"argv": sys.argv[1:], "question": sys.stdin.read(), "wrote": wrote,
                      "kept": kept, "here": os.getcwd()}), file=fh)
code, text = json.loads(os.environ["PLAYED_ANSWERS"])[n]
if text == "HANGS":
    helper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pathlib.Path("keep", "helper").write_text(str(helper.pid))
    time.sleep(60)
print(json.dumps({"type": "assistant", "message": {"content": [
    {"type": "tool_use", "name": "Bash", "input": {"command": "true"}}]}}))
print(json.dumps({"type": "result", "result": text}))
if os.environ.get("PLAYED_LATE"):               # as the program does when a command left running ends
    print(json.dumps({"type": "result", "result": "The background command finished."}))
sys.exit(code)
'''

SAID = """The round file and the registry agree (console.log, line 12).

**DECISION:** GO ON
WHY: both reviewers answered about the file.
NOTE TO SELF: compare the 2nd round's gamma
FOR THE HIL: NONE"""


class TestATurnOfTheOrchestrator:
    @pytest.fixture
    def turn(self, sim, tmp_path, monkeypatch):
        run, original, staged = (tmp_path / name for name in ("run", "original", "staged"))
        for folder in (run, original, staged):
            folder.mkdir()
        monkeypatch.setattr(sim.R, "_staged_root", lambda: str(staged))
        (tmp_path / "claude").write_text(f"#!{sys.executable}\n{CLAUDE}")
        (tmp_path / "claude").chmod(0o755)
        monkeypatch.setenv("PATH", f"{tmp_path}{os.pathsep}{os.environ['PATH']}")
        monkeypatch.setenv("PLAYED_RECORD", str(tmp_path / "calls"))
        monkeypatch.setenv("PLAYED_TREES", json.dumps(
            [str(REPO / "bench"), str(original), str(staged)]))

        def turn(*answers, happened="New: round_01.json.", **more):
            (tmp_path / "calls").unlink(missing_ok=True)
            monkeypatch.setenv("PLAYED_ANSWERS", json.dumps(answers))
            row = sim.ask(run, {"test_article": "a.py", "pattern": "cdsfl"}, "fable", happened,
                          "what the 2 words do", (original,), **{"waits": (0, 0), **more})
            return row, [json.loads(x) for x in (tmp_path / "calls").read_text().splitlines()]
        turn.run = run
        return turn

    def test_it_looks_decides_and_remembers_by_its_record(self, sim, turn):
        row, (call,) = turn([0, SAID])
        assert (row["decision"], row["why"], row["note"], row["for_the_hil"]) == (
            "GO ON", "both reviewers answered about the file.",
            "compare the 2nd round's gamma", "NONE")
        assert (row["turn"], row["commands_it_ran"], row["failure"]) == (1, 1, "")
        assert (row["seat"], row["played_by"]) == ("Orchestrator-SIM", "fable")
        assert "model" not in row, "a record of a simulated run names the seat"
        system = call["argv"][call["argv"].index("--system-prompt") + 1]
        assert system == sim.system_prompt({"pattern": "cdsfl"}, "fable")
        assert hashlib.sha256(system.encode()).hexdigest() == row["system_prompt_sha256"]
        assert call["argv"][call["argv"].index("--model") + 1] == "fable"
        for said in ("a.py", str(turn.run), "nothing yet", "New: round_01.json.",
                     "GO ON or HOLD (what the 2 words do)"):
            assert said in call["question"], said

        sim.add(turn.run, "hil", {"kind": "say", "text": "Look at the 2nd reviewer."})
        row, (call,) = turn([0, "I could not tell."])
        assert (row["turn"], row["decision"]) == (2, None)
        for said in ("you decided GO ON: both reviewers", "compare the 2nd round's gamma",
                     "THE HIL, say: Look at the 2nd reviewer."):
            assert said in call["question"], said
        assert call["kept"] == ["from_call_0"], "what it kept the first time did not come back"
        assert not pathlib.Path(call["here"]).exists(), "its work folder was left behind"

    @pytest.mark.parametrize("line, reported", [
        ("corrected copy REFUSED C0007", True), ("0 REJECTED, a probe refused it", False),
        ("Traceback (most recent call last):", True), ("3 failed", True), ("0 failed", False)])
    def test_what_its_brief_says_of_the_watch_is_so(self, sim, line, reported):
        """`pf:b35ede781613`: told that the watch looks for "refused", it warned the HIL of 19
        reports that the watch would never have made."""
        spec = importlib.util.spec_from_file_location("watch", REPO / re.search(
            r"TROUBLE in (scripts/[\w-]+\.py)", sim.JOB)[1])
        watch = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(watch)
        assert bool(watch.TROUBLE.search(line)) is reported

    def test_what_it_keeps_never_costs_it_a_decision(self, turn, tmp_path, monkeypatch):
        """A link that came back a 2nd time could not be written over itself, and from then on
        every turn was written down without a decision, HOLD included."""
        turn([0, SAID])
        kept = turn.run / "orchestrator/keep"
        (kept / "the_run").symlink_to(tmp_path / "original")
        (tmp_path / "original").chmod(0o755)
        row, (call,) = turn([0, SAID])
        assert (row["decision"], row["failure"]) == ("GO ON", "")
        assert "the_run" in call["kept"] and (kept / "the_run").is_symlink()
        assert (tmp_path / "original").stat().st_mode & 0o777 == 0o755, "changed through the link"

        monkeypatch.setenv("PLAYED_PIPE", "1")
        row, _ = turn([0, SAID])
        assert row["decision"] == "GO ON" and "pipe" in row["failure"]
        assert (kept / "the_run").is_symlink(), "the rest was not kept"

    def test_a_folder_it_left_read_only_does_not_stop_it_from_keeping(self, turn, monkeypatch):
        """`cp -R` of a read-only folder leaves a read-only copy, which cannot be cleared: `keep`
        stood still from then on, and every later turn lost what it had put there."""
        for name in ("1st", "2nd"):
            monkeypatch.setenv("PLAYED_COPY", name)
            row, (call,) = turn([0, SAID])
            assert (row["decision"], row["failure"]) == ("GO ON", "")
            assert not pathlib.Path(call["here"]).exists(), "its work folder was left behind"
        monkeypatch.delenv("PLAYED_COPY")
        assert turn([0, SAID])[1][0]["kept"] == ["1st", "2nd", "from_call_0"]

    def test_it_is_not_told_what_is_looked_for(self, sim, turn):
        """Told what the experiment hopes to see, it could show just that."""
        sim.ask(turn.run, {"max_rounds": 16, "hil_interaction": {
            "purpose_of_the_experiment": "what is looked for",
            "same_register_he_uses_now": "Plain English"}}, "fable", "x", "y", timeout=0)
        brief = (turn.run / "orchestrator/turn_001_brief.md").read_text(encoding="utf-8")
        assert "what is looked for" not in brief
        assert '"max_rounds": 16' in brief and '"Plain English"' in brief
        # Among them stands "Read resources/ONBOARDING.md first", a long file, for the HIL.
        assert "`hil_interaction` is what a pause tells the HIL, and no task of\n  yours: {" in brief

    def test_a_row_that_is_still_being_written_is_left_for_the_next_look(self, sim, turn):
        """The 2 programs write and read at the same time. A line separator inside a text is part
        of it: read as the end of a row, it stopped the supervising program for good."""
        row = sim.add(turn.run, "hil", {"kind": "say", "text": "1st line\u20282nd line"})
        with (turn.run / "orchestrator/hil.jsonl").open("a") as fh:
            fh.write('{"at": "20')
        assert sim.rows(turn.run, "hil") == [row]

    def test_it_can_write_neither_into_this_tree_nor_into_the_others(self, turn):
        """The project the run was copied from, and the staged copy the reviewers are handed."""
        row, (call,) = turn([0, SAID])
        if row["write_protection"].startswith("none"):
            pytest.skip(row["write_protection"])
        assert call["wrote"] == []

    def test_it_is_asked_again_and_a_turn_that_fails_is_written_down(self, sim, turn):
        row, calls = turn([1, "API Error"], [0, SAID])
        assert (len(calls), row["decision"], row["failure"]) == (2, "GO ON", "")
        row, calls = turn([1, "You've hit your session limit"], [1, SAID])
        assert len(calls) == 2 and row["decision"] is None and "exit code 1" in row["failure"]

        row, _ = turn([0, "HANGS"], timeout=3)
        assert row["decision"] is None and row["failure"] == "no answer within 3 s"
        helper = int((turn.run / "orchestrator/keep/helper").read_text())
        assert not sim._living([helper]), "what it had started was left running"

    def test_its_decision_stands_though_the_program_closes_again(self, turn, monkeypatch):
        monkeypatch.setenv("PLAYED_LATE", "1")
        row, _ = turn([0, SAID])
        assert (row["decision"], row["why"], row["failure"]) == ("GO ON", "both reviewers answered about the file.", "")

    @pytest.mark.parametrize("code", [0, 1])
    def test_a_turn_that_a_filter_stops_is_explained_once(self, sim, turn, code):
        """The founder, 2026-12-25, of this seat: "this can be remedied by explaining to it that these are purely
        analogies"; and once is enough, a 2nd stop is written down."""
        stop = [code, "API Error: Opus 5's safeguards flagged this message for a biology topic. To continue, start a n"
                      "ew session. (https://www.anthropic.com/legal/aup)"]
        row, (first, again) = turn(stop, [0, SAID], waits=(0, 0, 0))
        assert (row["decision"], row["failure"]) == ("GO ON", "")
        assert again["question"] == sim.WHAT_CDSFL_IS + first["question"]
        row, calls = turn(stop, stop, [0, SAID], waits=(0, 0, 0))
        assert len(calls) == 2 and row["decision"] is None and "safeguards flagged" in row["failure"]

    def test_a_fault_in_it_never_costs_the_run(self, sim, turn, monkeypatch):
        monkeypatch.setattr(sim.panel_sandbox, "confine", lambda *a: 1 / 0)
        row = sim.ask(turn.run, {}, "fable", "x", "y")
        assert row["decision"] is None and row["failure"].startswith("ZeroDivisionError")
        assert sim.rows(turn.run, "decisions") == [row]

    @pytest.mark.parametrize("said, decision", [
        ("DECISION: HOLD\nWHY: x", "HOLD"), ("- **DECISION**: `GO ON`", "GO ON"),
        ("DECISION: GO ON\n\nOn a 2nd look:\nDECISION: HOLD (round 3 never closed)", "HOLD"),
        ("DECISION: HOLDING", None), ("DECISION: wait", None), ("I say GO ON.", None), ("", None)])
    def test_only_a_plain_word_is_a_decision(self, sim, said, decision):
        assert sim.read_answer(said)["decision"] == decision


class TestTheHumanSpeaksToTheOrchestrator:
    """The run in these tests is a program that sleeps; its folder lies in the run's own copy."""

    @pytest.fixture
    def at(self, sim, tmp_path):
        home, there = tmp_path / "r", tmp_path / "copy/bench/logs/r"
        there.mkdir(parents=True)
        (tmp_path / "r.copy").write_text(f"{tmp_path / 'copy'}\n")
        return home, there

    def test_as_a_program_it_reaches_the_folder_in_the_copy(self, sim, at):
        home, there = at
        r = subprocess.run([sys.executable, str(REPO / "bench/tools/orchestrator_sim.py"),
                            f"{home}/", "--say", "Read on."], capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stderr[-2000:]
        assert [(w["kind"], w["text"]) for w in sim.rows(there, "hil")] == [("say", "Read on.")]
        assert not home.exists()

    @pytest.mark.parametrize("same", [True, False])
    def test_it_ends_the_run_it_belongs_to_and_no_other(self, sim, at, monkeypatch, same):
        """The number in the file may by now belong to another program."""
        home, there = at
        run = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        try:
            (sim.own(there) / "run.pid").write_text(
                f"{run.pid} {sim.started(run.pid) if same else 'Mon 1 Jan 00:00:00 2001'}")
            monkeypatch.setattr(sys, "argv", ["x", str(home), "--stop", "a repair"])
            assert sim.main() == 0
            assert sim.rows(there, "hil")[0]["kind"] == "stop"
            assert sim._living([run.pid]) is not same
        finally:
            run.kill()
            run.wait()

    def test_the_watch_of_a_run_outlives_it(self, sim):
        """It writes down how the run ended, and then ends itself."""
        run = subprocess.Popen(
            [sys.executable, "-c", "import subprocess, sys, time\n"
             "for name in ('cy_watchdog_x', 'helper'):\n"
             "    p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)', name])\n"
             "    print(p.pid, flush=True)\n"
             "time.sleep(60)"], stdout=subprocess.PIPE, text=True)
        watch, helper = int(run.stdout.readline()), int(run.stdout.readline())
        sim.end_run(run.pid)
        assert (sim._living([run.pid]), sim._living([helper]), sim._living([watch])) == (
            False, False, True)
        os.kill(watch, signal.SIGKILL)
        run.wait()


class TestTheContractIsReachable:
    def test_every_guarantee_has_a_test(self, A):
        """The declaration may not drift ahead of what is held.

        Each key of `GUARANTEES` must appear in a class name in THIS file, so
        adding a guarantee without a test fails here rather than passing
        silently.
        """
        text = pathlib.Path(__file__).read_text()
        classes = [ln for ln in text.splitlines() if ln.startswith("class ")]
        missing = [k for k in A.GUARANTEES
                   if not any(k in c for c in classes)]
        assert not missing, (
            f"these guarantees are declared but no test class names them: "
            f"{missing}")

    def test_the_contract_is_not_empty(self, A):
        assert len(A.ASSUMES) >= 4 and len(A.GUARANTEES) >= 5

    def test_the_assumed_line_citations_resolve(self, A):
        """A2 and A3 cite exact lines in the runner and the launcher. A citation
        that has drifted is worse than none, because it reads as verified."""
        import re
        cites = re.findall(r"([a-z_0-9]+\.py):(\d+)", " ".join(A.ASSUMES.values()))
        assert cites, "A2/A3 cite no line, so this test would be vacuous"
        # RESOLVED EXPLICITLY, NEVER BY SEARCHING THE REPOSITORY.
        #
        # This used to be `REPO.rglob(name)` with `hits[0]`. For
        # `reference_runner_v3.py` that is 75 matches, 74 of them sandbox
        # copies under `bench/logs/`, so the file this test validated against
        # was decided by directory traversal order. It happened to pick the
        # real one; nothing made it do so. A guard whose subject depends on
        # iteration order can validate a citation against a 5-week-old copy
        # and report success.
        KNOWN = {
            "reference_runner_v3.py": REPO / "bench" / "reference_runner_v3.py",
            "launch_exp39.py": REPO / "bench" / "launch_exp39.py",
        }
        for name, ln in cites:
            path = KNOWN.get(name)
            assert path is not None, (
                f"A2/A3 cite {name}, which this test has no explicit path for. "
                f"Add it to KNOWN rather than searching for it: a repository "
                f"search finds sandbox copies and picks one by traversal order.")
            if not path.is_file():
                pytest.skip(f"{name} is not present here")
            src = path.read_text(errors="replace").splitlines()
            assert int(ln) <= len(src), (
                f"{name}:{ln} is past the end of a {len(src)}-line file")


class TestTheDeclaredCitationsStillPointAtWhatTheyName:
    """`CITATIONS` is checked, because the prose version of it had drifted.

    WHY THIS EXISTS. A2 and A3 used to carry their line numbers as prose. Of
    the 4 line numbers in A2, 1 was exact, 1 sat a single line off on the
    comment explaining the gate, and 2 had DRIFTED -- `:21274` by 23 lines
    onto a `_log("")` call and `:21368` by 7 onto a phase-name log. A3 named
    `is_hil_paused()`, a symbol which appeared nowhere in the project except
    in that sentence; the real symbol is the property `hil_paused`. Nothing
    checked any of it, inside a declaration whose entire purpose is to be
    checkable.

    So the numbers moved into a dict and this class reads it. Drift is now
    caught by the commit that causes it rather than by a reader months later.
    """

    def test_the_citations_dict_exists_and_is_not_empty(self, A):
        cites = getattr(A, "CITATIONS", None)
        assert isinstance(cites, dict) and cites, (
            "CITATIONS is missing or empty, so the declaration's line numbers "
            "are unverified again and this guard measures nothing")
        assert len(cites) >= 9, (
            f"only {len(cites)} citation(s); each was added for a statement "
            f"the declaration makes, and removing one removes a check")

    def test_every_citation_points_at_a_line_holding_its_substring(self, A):
        """The whole point: an exact check, not an adjacency allowance.

        An adjacency window is what let `:21298` look acceptable while sitting
        on a comment. A declaration can afford to be exact, because this test
        tells it the moment it is not.
        """
        wrong = []
        for label, (rel, lineno, expect) in sorted(A.CITATIONS.items()):
            path = REPO / rel
            if not path.is_file():
                wrong.append(f"{label}: {rel} does not exist")
                continue
            lines = path.read_text(encoding="utf-8").splitlines()
            if not (0 < lineno <= len(lines)):
                wrong.append(
                    f"{label}: {rel}:{lineno} is outside the file "
                    f"({len(lines)} lines)")
                continue
            got = lines[lineno - 1]
            if expect not in got:
                near = [i + 1 for i, l in enumerate(lines) if expect in l]
                wrong.append(
                    f"{label}: {rel}:{lineno} does not hold {expect!r}; "
                    f"it holds {got.strip()[:50]!r}. "
                    + (f"That text is now at line(s) {near[:4]}."
                       if near else "That text is nowhere in the file."))
        assert not wrong, (
            f"{len(wrong)} of {len(A.CITATIONS)} declared citation(s) "
            f"no longer point at what they name:\n  " + "\n  ".join(wrong))

    def test_the_named_symbols_exist_where_claimed(self, A):
        """A2 and A3 name symbols, not only lines. Check the symbols too.

        `is_hil_paused()` was named by the declaration and existed nowhere.
        A citation can be line-correct and still name a thing that is not
        there, so the symbol is checked separately from the line.
        """
        must_exist = {
            "cfg.hil_review": "bench/reference_runner_v3.py",
            "hil_paused": "bench/launch_exp39.py",
        }
        missing = []
        for sym, rel in must_exist.items():
            path = REPO / rel
            if not path.is_file() or sym not in path.read_text(encoding="utf-8"):
                missing.append(f"{sym!r} is not in {rel}")
        assert not missing, "; ".join(missing)

        # POSITIVE, not negative. The correction note in the declaration
        # legitimately mentions the invented name in order to record that it
        # was invented, so asserting that name's absence would be brittle.
        # What matters is that the REAL symbol is the one named as the symbol.
        src = ACT.read_text(encoding="utf-8")
        assert "`hil_paused`" in src, (
            "the declaration no longer names the real symbol `hil_paused`")
        assert "A3.property" in A.CITATIONS, (
            "A3's symbol is no longer carried as a checkable citation")

class TestTheRemedyForADriftedCitation:
    """The guard above DETECTS drift. This is the thing that REPAIRS it.

    `scripts/repoint_the_actuator_citations_2026-11-09.py` exists because the 6
    A2 citations moved twice on 2026-11-09, +144 and then +15, and the
    arithmetic was done by hand both times. `sys.exit(42)` occurs at the round
    site AND the phase site, so a re-pointer that takes the first match leaves
    one citation on the WRONG block while this guard goes green -- a worse
    outcome than the red it replaces.

    A remedy nothing calls is the addition-nothing-reaches half of the additive
    standard, so it is executed here.
    """

    def _mod(self):
        import importlib.util
        p = (pathlib.Path(__file__).resolve().parents[2]
             / "scripts/repoint_the_actuator_citations_2026-11-09.py")
        assert p.exists(), "the remedy for a drifted citation is not present"
        spec = importlib.util.spec_from_file_location("_repoint", p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def test_it_reports_no_drift_on_the_current_tree(self):
        """EXECUTED, not grepped: the citations are correct right now."""
        m = self._mod()
        src = m.ACTUATOR.read_text(encoding="utf-8")
        plan = m._plan(src)
        assert plan, "the citation table's shape has changed"
        drifted = [(e[0].group("key"), e[1], e[2]) for e in plan if e[1] != e[2]]
        assert not drifted, (
            f"these citations no longer point at their substring: {drifted}. "
            f"Run scripts/repoint_the_actuator_citations_2026-11-09.py --apply "
            f"and READ the distinct-delta line before accepting it.")

    def test_an_identical_substring_resolves_by_block_order(self):
        """THE WHOLE POINT. 2 sites, 1 substring, and order decides.

        Both A2 exit citations hold `sys.exit(42)`. A re-pointer that searched
        from the top of the file for each would map BOTH to the round site.
        """
        m = self._mod()
        src = m.ACTUATOR.read_text(encoding="utf-8")
        plan = m._plan(src)
        exits = [(e[0].group("key"), e[2]) for e in plan
                 if e[3] == "sys.exit(42)"
                 and e[0].group("path") == "bench/reference_runner_v3.py"]
        assert len(exits) == 2, f"expected 2 sys.exit(42) citations, got {exits}"
        keys = [k for k, _ in exits]
        lines = [n for _, n in exits]
        assert keys == ["A2.exit.round", "A2.exit.phase"], keys
        assert lines[0] < lines[1], (
            f"the round and phase exits resolved to {lines}; they must be "
            f"distinct and in block order, or one citation is on the wrong "
            f"block with this guard still green")

    @pytest.mark.parametrize("inside", [False, True],
                             ids=["all-moved-alike", "the-block-changed-too"])
    def test_what_the_commit_check_may_write_by_itself(self, tmp_path, monkeypatch,
                                                       capsys, inside):
        """`--apply-clean`, 2026-12-23. The commit check and the step before a run
        call it, so that moved line numbers no longer turn a board red.

        1. Every cited line moved by the same amount: it writes, says which file the
           commit must take, and nothing is left to repair.
        2. Lines were also added BETWEEN 2 cited ones: it writes nothing, says so and ends
           with 1, or the step before a run would call them in order. Somebody has to
           read those, and this file stays red until they have.
        """
        m = self._drifted(tmp_path, monkeypatch, inside)
        before = m.ACTUATOR.read_text(encoding="utf-8")
        assert m.main(["--apply-clean"]) == int(inside)
        said, after = capsys.readouterr().out, m.ACTUATOR.read_text(encoding="utf-8")
        if inside:
            assert after == before and "NOT WRITTEN" in said and "STAGE:" not in said
        else:
            assert f"  STAGE: {m.ACTUATOR.relative_to(tmp_path)}" in said
            assert all(old == new for _m, old, new, *_ in m._plan(after)), said
            assert after.count("\n") == before.count("\n")

    def _drifted(self, tmp_path, monkeypatch, inside=False):
        """The tool, pointed at a copy in which every cited line has moved."""
        m = self._mod()
        plan = m._plan(m.ACTUATOR.read_text(encoding="utf-8"))
        cited = [(e[0].group("path"), e[2]) for e in plan]
        runner = max({p for p, _ in cited}, key=[p for p, _ in cited].count)
        at = sorted(n for p, n in cited if p == runner)
        for rel in {p for p, _ in cited} | {str(m.ACTUATOR.relative_to(m.REPO))}:
            copy = tmp_path / rel
            copy.parent.mkdir(parents=True, exist_ok=True)
            lines = (m.REPO / rel).read_text(encoding="utf-8").splitlines(keepends=True)
            if rel == runner:
                if inside:
                    lines[at[-1] - 1:at[-1] - 1] = ["# 1 more line inside the block\n"]
                lines[:0] = ["# a new line above everything\n"] * 3
            copy.write_text("".join(lines), encoding="utf-8")
        monkeypatch.setattr(m, "ACTUATOR", tmp_path / m.ACTUATOR.relative_to(m.REPO))
        monkeypatch.setattr(m, "REPO", tmp_path)
        return m

    def test_the_drifted_case_is_what_the_floor_is_for(self, A):
        """RE-RUN THE INPUT THAT FAILED, not the one that passes.

        The sibling test above asserts the 2 `sys.exit(42)` citations resolve
        in block order, and it was VACUOUS when written: with the citations
        already correct, nearest-match alone returns each one's own line and
        the floor never bites. Removing the floor left it green.

        The floor bites on the DRIFTED input. Before the +144 shift the 2
        exits were cited at 21354 and 21424 while the true sites were 21498
        and 21568. Nearest-match maps 21354 -> 21498 correctly, then maps
        21424 -> 21498 as well, because 74 is nearer than 144. Both citations
        land on the ROUND site, the phase citation is wrong, and the contract
        guard goes GREEN because the line it names does hold `sys.exit(42)`.
        That is the exact failure this script was written to prevent, so it is
        the input the test has to use.
        """
        m = self._mod()
        #: ★ THE TRUE SITES ARE READ FROM THE LIVE TABLE, NOT RETYPED —
        #: CHANGED 2026-11-10 AFTER THE 3rd STALE PIN IN 2 DAYS. They were
        #: pinned as 21513/21583, re-pinned to 21613/21683 on 2026-11-09 when
        #: B21 step 1 added a 100-line block above them, and went stale AGAIN
        #: on 2026-11-10 when the B22 and B88 routes added 170 lines above
        #: them. Each time the guard accused correct code and the repair was
        #: to retype 2 integers, which is `a_pin_must_live_outside_what_it_
        #: measures` with the pin INSIDE what it measures.
        #:
        #: READING THE ANCHOR FROM THE SUBJECT IS CORRECT HERE AND READING
        #: THE EXPECTATION FROM IT WOULD NOT BE. The anchor is WHERE the 2
        #: `sys.exit(42)` sites are, and that is a fact about the runner which
        #: only the runner can state. The EXPECTATION is independent and
        #: stays here: that a DRIFTED pair of citations is mapped back to
        #: those 2 sites in BLOCK ORDER rather than collapsing onto the
        #: nearer one. The sibling `test_every_citation_points_at_a_line_
        #: holding_its_substring` independently establishes that the live
        #: table's lines do hold `sys.exit(42)`, so this is not circular.
        _cites = getattr(A, "CITATIONS", {})
        assert "A2.exit.round" in _cites and "A2.exit.phase" in _cites, (
            "the live table no longer declares both exit citations, so the "
            f"drifted case cannot be constructed from it: {sorted(_cites)}")
        true_round = int(_cites["A2.exit.round"][1])
        true_phase = int(_cites["A2.exit.phase"][1])
        assert true_round < true_phase, (true_round, true_phase)
        #: The offset must be large enough that nearest-match WOULD collapse
        #: the phase citation onto the round site, which is the failure the
        #: floor prevents. It collapses when the stale phase line is nearer to
        #: the round site than to its own, i.e. when the offset exceeds half
        #: the gap between the 2 sites. Derived, so it cannot go stale.
        _gap = true_phase - true_round
        _offset = _gap // 2 + _gap
        stale_round, stale_phase = true_round - _offset, true_phase - _offset
        assert abs(stale_phase - true_round) < abs(stale_phase - true_phase), (
            "the constructed input does not actually provoke the collapse, so "
            f"it would pass without the floor: gap={_gap} offset={_offset}")
        synthetic = (
            'CITATIONS = {\n'
            f'    "A2.exit.round":   ("bench/reference_runner_v3.py", {stale_round},\n'
            '                        "sys.exit(42)"),\n'
            f'    "A2.exit.phase":   ("bench/reference_runner_v3.py", {stale_phase},\n'
            '                        "sys.exit(42)"),\n'
            '}\n')
        plan = m._plan(synthetic)
        got = {e[0].group("key"): e[2] for e in plan}
        assert got.get("A2.exit.round") == true_round, got
        assert got.get("A2.exit.phase") == true_phase, (
            f"the phase exit resolved to {got.get('A2.exit.phase')} instead of "
            f"{true_phase}: both citations collapsed onto the nearer site, "
            f"which is a wrong citation that the contract guard cannot see")
        assert got["A2.exit.round"] < got["A2.exit.phase"], got

    def test_a_new_occurrence_inside_the_block_does_not_capture_the_citation(
            self, tmp_path, monkeypatch):
        """WHY NEAREST-MATCH AND NOT MERELY FIRST-MATCH-ABOVE-THE-FLOOR.

        A 3rd reversion came back GREEN: replacing nearest-match with
        `cands[0]` changed nothing, because on the current table the floor
        alone already separates the 2 `sys.exit(42)` sites. So nearest-match
        looked redundant -- and it is redundant ON THAT INPUT, which is
        precisely why that input cannot decide whether to keep it.

        It stops being redundant on the edit that actually happens: a NEW
        occurrence of the substring added INSIDE the block, between the floor
        and the true site. First-match then captures the citation onto the new
        line, which holds the substring, so the contract guard stays green
        while the citation names code that has nothing to do with the claim.

        The target here is synthetic because the behaviour needs an
        interposed occurrence that the real runner does not have. The synthetic
        file is the SUBJECT, not an artefact of where the probe runs.
        """
        m = self._mod()
        target = tmp_path / "synthetic_runner.py"
        lines = ["# filler"] * 120
        lines[29] = "        sys.exit(42)      # the round site, line 30"
        lines[59] = "        sys.exit(42)      # INTERPOSED later, line 60"
        lines[99] = "        sys.exit(42)      # the phase site, line 100"
        target.write_text("\n".join(lines) + "\n", encoding="utf-8")
        monkeypatch.setattr(m, "REPO", tmp_path)

        synthetic = (
            'CITATIONS = {\n'
            '    "X.round": ("synthetic_runner.py", 30,\n'
            '                "sys.exit(42)"),\n'
            '    "X.phase": ("synthetic_runner.py", 100,\n'
            '                "sys.exit(42)"),\n'
            '}\n')
        got = {e[0].group("key"): e[2] for e in m._plan(synthetic)}
        assert got.get("X.round") == 30, got
        assert got.get("X.phase") == 100, (
            f"the phase citation resolved to {got.get('X.phase')} instead of "
            f"100: a line inserted inside the block captured it. The line it "
            f"names does hold the substring, so the contract guard cannot see "
            f"that the citation is now wrong.")

    def test_a_citation_whose_file_is_gone_is_reported_not_passed_over(self):
        """THE BRANCH NOTHING ON THE CURRENT TABLE REACHES.

        A 5th reversion came back green -- making a vanished file report
        no-drift changed nothing, because every citation on the table names a
        file that exists. An unreached branch is not a tested one, and this is
        the branch that tells a human a citation CANNOT be repaired
        mechanically. Reported as no-drift, a deleted subject reads as a
        healthy citation.
        """
        m = self._mod()
        synthetic = (
            'CITATIONS = {\n'
            '    "X.gone": ("bench/a_file_that_does_not_exist_2026-11-09.py", 7,\n'
            '               "anything at all"),\n'
            '}\n')
        plan = m._plan(synthetic)
        assert len(plan) == 1, plan
        _, old_line, new_line, _, why = plan[0]
        assert new_line is None, (
            "a citation whose file is gone was given a line number, so it "
            "reports as repaired rather than as needing a human")
        assert old_line == 7
        assert "gone" in why or "not found" in why, why

    def test_reporting_is_the_default_and_writing_is_opt_in(self, tmp_path,
                                                            monkeypatch, capsys):
        """A REMEDY THAT WRITES BY DEFAULT CAN DESTROY WORK.

        Recorded 2026-11-04: an instrument's own remedy pointed at
        destruction. This one must say what it would do unless asked to act.

        RUN SINCE 2026-12-23. It looked for 1 line of the source, and went red
        when that line was reworded and nothing about the writing had changed.
        """
        m = self._drifted(tmp_path, monkeypatch)
        before = m.ACTUATOR.read_text(encoding="utf-8")
        assert m.main([]) == 0
        assert m.ACTUATOR.read_text(encoding="utf-8") == before, "it wrote unasked"
        assert "report only" in capsys.readouterr().out
        assert m.main(["--apply"]) == 0
        assert m.ACTUATOR.read_text(encoding="utf-8") != before

