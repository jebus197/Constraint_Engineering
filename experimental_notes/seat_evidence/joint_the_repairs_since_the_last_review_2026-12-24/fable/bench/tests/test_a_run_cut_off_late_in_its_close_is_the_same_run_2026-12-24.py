# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 670748d11a315ec8734b7b28929e00c83eee3fb23032e3c005cdbe2e6108a797
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A run that is cut off LATE in its close, or after it has HALTED, is the same run.

The rehearsal of 2026-12-23 cuts a run off in its close at 1 point, the first instruction of
the sweep, on a run that converged, with a sweep that has nothing to clear. 3 things lay
outside it, each shown on the runner as it stood on 2026-12-24 (panel round
joint_the_repairs_since_the_last_review_2026-12-24, seat `fable`, question A):

  1. a run HALTED by the irreducible-queue alarm and cut off in its close played the next
     round when carried on, as if it had never halted: the halt is set after the round's
     state is saved;
  2. a run cut off AFTER its sweep was closed a 2nd time from the registry the 1st sweep
     had left, so the 2nd close reported fewer cleared findings, an empty reconciliation
     and another critical series than the same run closed once (54 differences);
  3. a report could not say whether the run had ever paused: the key that should say so,
     `hil_paused_at_round`, is null in every final report, paused or not.

Every leg plays the rounds of `PLAYS`, the rehearsal program of
test_a_simulated_run_can_be_resumed_2026-11-08.py, unchanged, with the ways below to end a
run put in front of its last statement. No model, no key, no network.
"""
import importlib.util
import json
import os
import pathlib
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location(
    "the_resumed_run_tests", REPO / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py")
resumed = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(resumed)

#: Asked for through the environment, so that `PLAYS` and its HOW are left as they are.
#: PLAY_CONVERGE_AT=K: both gates say "converged" in round K. PLAY_HALT_AT=K: the alarm halts
#: the run in round K. PLAY_CUT=sweep: the process ends at the first instruction of the sweep;
#: PLAY_CUT=swept: when the sweep is over and its registry is saved, before the immune memory
#: is. The seats asked by the sweep hand in a falsifier that confirms for every residual
#: finding, so the sweep has something to clear.
MORE_WAYS = r'''
import re as _re
_AT, _HALT, _CUT = (os.environ.get(n, "") for n in ("PLAY_CONVERGE_AT", "PLAY_HALT_AT", "PLAY_CUT"))
if _AT:
    _both = R.both_gates_agree
    R.both_gates_agree = lambda *a, **k: (
        (True, "PLANTED") if now.get("round_idx") == int(_AT) else _both(*a, **k))
if _HALT:
    _alarm = R.build_irreducible_queue_alarm
    R.build_irreducible_queue_alarm = lambda registry, cfg, round_idx: (
        {"notify": "PLANTED ALARM", "count": 3, "bound": 2, "round": round_idx, "evidence": []}
        if round_idx == int(_HALT) else _alarm(registry, cfg, round_idx))
if _CUT == "sweep":
    R._post_convergence_sweep = lambda *a, **k: os._exit(137)
if _CUT == "swept":
    import bench.dm._memory as _M
    _M.ImmuneMemory.load = classmethod(lambda cls, *a, **k: os._exit(137))
_rounds = answer
def answer(mc, prompt, system, *a, **k):
    if system is R._SWEEP_SYSTEM:
        return "".join(f"FALSIFIER: {c}\n```python\nassert False, 'FALSIFIED'\n```\n"
                       for c in sorted(set(_re.findall(r"\bC\d{4}\b", prompt)))), 0.01
    return _rounds(mc, prompt, system, *a, **k)
R.dispatch_to_model = answer
'''

#: The last statement of `PLAYS` begins here.
LAST = 'core = REPO / "bench/directives/universal/cdsfl_core_formal.md"'


def play_them(tmp, repo=REPO):
    """The 4 runs, each in its own folder under `tmp`: 2 straight through and 2 stopped."""
    if resumed.PLAYS.count(LAST) != 1:
        raise RuntimeError("the rehearsal program has changed: its last statement was not found")
    driver = tmp / "driver.py"
    driver.write_text(resumed.PLAYS.replace(LAST, MORE_WAYS + LAST))

    def play(name, how, **env):
        return subprocess.Popen(
            [sys.executable, "-B", str(driver), str(repo), str(tmp / name), how],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            env={**os.environ, **env})

    def ends(run, code):
        said = run.communicate(timeout=300)[0]
        assert run.returncode == code, said[-3000:]

    halts, sweeps = {"PLAY_HALT_AT": "1"}, {"PLAY_CONVERGE_AT": "2"}
    halted = play("halted", "through", **halts)
    ends(play("halted_cut", "through", **halts, PLAY_CUT="sweep"), 137)
    halted_cut = play("halted_cut", "on", **halts)
    ends(halted, 0)
    swept = play("swept", "through", **sweeps)
    ends(halted_cut, 0)
    ends(play("swept_cut", "cut0", **sweeps), 137)
    ends(play("swept_cut", "pause1", **sweeps), 42)
    ends(play("swept_cut", "on", **sweeps, PLAY_CUT="swept"), 137)
    swept_cut = play("swept_cut", "on", **sweeps)
    ends(swept, 0)
    ends(swept_cut, 0)

    def record(name, file):
        return json.loads((tmp / name / file).read_text().replace(str(tmp / name), "<RUN>"))
    return record


@pytest.fixture(scope="module")
def record(tmp_path_factory):
    return play_them(tmp_path_factory.mktemp("closed_late"))


FILES = ["runner_state.json", "played_report.json", "completion_signal.json"]


class TestARunCutOffLateInItsCloseIsTheSameRun:
    @pytest.mark.parametrize("file", FILES)
    def test_a_halted_run_cut_off_in_its_close_stays_halted(self, record, file):
        whole, cut = record("halted", file), record("halted_cut", file)
        for one in (whole, cut):
            one.pop("merkle_chain", None)               # seals each answer with its own time
        assert resumed._differs(whole, cut) == []

    def test_the_halted_run_plays_no_round_after_its_halt(self, record):
        report = record("halted_cut", "played_report.json")
        assert (report["halted"], report["halted_at_round"], len(report["rounds"]),
                report["carried_on_at"]) == (True, 1, 2, [2])
        assert report["stop_reason"].startswith("HALTED_IRREDUCIBLE_QUEUE_ALARM")

    @pytest.mark.parametrize("file", FILES)
    def test_a_run_cut_off_after_its_sweep_records_the_same(self, record, file):
        whole, cut = record("swept", file), record("swept_cut", file)
        for one in (whole, cut):
            one.pop("merkle_chain", None)
        assert resumed._differs(whole, cut) == []

    def test_the_sweep_cleared_something_and_the_cut_came_after_it(self, record):
        """Without both, the comparison above would hold on the runner that had the fault."""
        report = record("swept_cut", "played_report.json")
        assert report["post_convergence_sweep"]["cleared"] >= 1
        assert (report["converged_at"], report["carried_on_at"]) == (2, [0, 2, 3])
        state = record("swept_cut", "runner_state.json")
        assert state["registry_before_the_close"] != state["registry"]

    def test_the_report_says_whether_the_run_ever_paused(self, record):
        never = record("swept", "played_report.json")["hil_paused_at"]
        assert never["rounds"] == [] and never["reading"].startswith("NO PAUSE."), never
        assert "NO TEST" in never["reading"]
        paused = record("swept_cut", "played_report.json")["hil_paused_at"]
        assert paused["rounds"] == [
            {"round": 1, "clause": "PLANTED", "record": "played_hil_r01.json"}], paused
        assert paused["reading"].startswith("PAUSED 1 time(s) for review"), paused
