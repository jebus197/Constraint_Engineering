"""The exam arc's containment gates must traverse the WHOLE tree, not its top level.

WHAT THESE GATES ARE FOR. `bench/arc_sequencer.sh` launches the withheld-exam legs
(Exp 48-53). Each leg must be able to see exactly one document: if a leg can read a
sibling paper, the exam is no longer blind and the arc's results are worthless. Two
checks enforce that, and until 2026-09-08 both counted only the top level:

    check_staging()   N=$(find "$PCWD" -maxdepth 1 -type f | wc -l)
    run_leg()      SIBS=$(find ~/CDSFL_review_targets -mindepth 1 -maxdepth 1 -type d | wc -l)

The first could not see a second document one directory down. The second did not
count a sibling staged as a FILE rather than a directory. Both are the shape that
produced 5 defects in `vault_keys.sh` the night before: a bounded traversal standing
in for a complete one.

WHY THIS FILE EXECUTES RATHER THAN READS. `execute-do-not-grep`: a test asserting on
the source text of a shell script proves only that the script describes itself
consistently. So this EXTRACTS each `find` invocation from the live script and RUNS
it against fixtures built to defeat the bounded form. Revert either gate and the
corresponding test goes red, because the extracted command is the one that runs.
"""
import importlib.util
import json
import os
import pathlib
import re
import subprocess
import sys
import time
from types import SimpleNamespace

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
SCRIPT = REPO / "bench" / "arc_sequencer.sh"


def _extract(assign: str) -> str:
    """Pull one `VAR=$(find ...)` command out of the script as executable text."""
    src = SCRIPT.read_text()
    m = re.search(rf"^\s*{assign}=\$\((find .*?)\)\s*$", src, re.MULTILINE)
    assert m, f"no `{assign}=$(find ...)` line in {SCRIPT}; the gate was renamed or removed"
    return m.group(1)


def _count(cmd: str, target: str) -> int:
    """Run the real command with its directory replaced by the fixture."""
    cmd = re.sub(r'(find\s+)("\$PCWD"|~/CDSFL_review_targets)', rf'\1"{target}"', cmd, count=1)
    r = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    return int(r.stdout.strip())


@pytest.mark.parametrize("answer, goes_on", [("42", True), ("I will wait for the run.", False)])
def test_the_sign_of_life_is_asked_for_without_the_operators_settings(tmp_path, answer, goes_on):
    """The probe itself, taken out of the script and run with a stand-in for the CLI on its path."""
    stand_in = tmp_path / "claude"
    stand_in.write_text(f'#!/bin/sh\nfor a in "$@"; do echo "[$a]" >> "{tmp_path}/said"; done\necho "{answer}"\n')
    stand_in.chmod(0o755)
    probe = re.search(r"^cc2_probe\(\) \{\n.*?^\}\n", SCRIPT.read_text(), re.MULTILINE | re.DOTALL).group(0)
    r = subprocess.run(["bash", "-c", f'log() {{ echo GOES ON; }}; halt() {{ echo HALTS; exit 1; }}\n{probe}cc2_probe "{tmp_path}"'],
                       capture_output=True, text=True, timeout=60,
                       env={**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"})
    assert r.stdout.split() == (["GOES", "ON"] if goes_on else ["HALTS"]), r.stdout + r.stderr
    said = (tmp_path / "said").read_text().splitlines()
    assert said[said.index("[--setting-sources]") + 1] == "[]", said


def test_panel_cwd_gate_sees_a_document_hidden_one_level_down(tmp_path):
    """A second document in a subdirectory must be counted, and so must halt the leg."""
    pcwd = tmp_path / "current"
    pcwd.mkdir()
    (pcwd / "SW-21-REF-04.md").write_text("the paper this leg is meant to sit")
    assert _count(_extract("N"), str(pcwd)) == 1, "the legitimate single-document layout must count 1"

    (pcwd / "notes").mkdir()
    (pcwd / "notes" / "SW-22-REF-05.md").write_text("a second paper the leg must never see")
    n = _count(_extract("N"), str(pcwd))
    assert n == 2, (
        f"the gate counted {n}; a bounded `-maxdepth 1` traversal counts 1 here and lets "
        "the leg launch with two documents reachable"
    )


def test_sibling_gate_counts_a_document_staged_as_a_file(tmp_path):
    """A stray file beside `current/` must count; `-type d` skipped it entirely."""
    stage = tmp_path / "CDSFL_review_targets"
    (stage / "current").mkdir(parents=True)
    (stage / "current" / "SW-21-REF-04.md").write_text("the staged paper")
    assert _count(_extract("SIBS"), str(stage)) == 1, "one staged document must count 1"

    (stage / "SW-22-REF-05.md").write_text("a sibling paper staged as a bare file")
    n = _count(_extract("SIBS"), str(stage))
    assert n == 2, (
        f"the gate counted {n}; with `-type d` a sibling staged as a FILE is invisible "
        "and the leg launches believing one document is staged"
    )


@pytest.mark.parametrize("assign,forbidden", [("N", "-maxdepth 1"), ("SIBS", "-type d")])
def test_the_bounded_forms_do_not_come_back(assign, forbidden):
    """A ratchet. Restoring either bound silently re-opens the evasion above."""
    cmd = _extract(assign)
    assert forbidden not in cmd, (
        f"`{forbidden}` is back in the {assign} gate: {cmd!r}. That bound is what made "
        "the check unable to see the thing it exists to detect."
    )


# ── What starts, and what counts as converged (2026-12-27) ────────────────────────────────────


def _line(begins: str) -> str:
    """The 1 line of the script that begins so. It is RUN below, alone: the script starts paid runs."""
    found = [ln.strip() for ln in SCRIPT.read_text().splitlines() if ln.strip().startswith(begins)]
    assert len(found) == 1, f"{len(found)} lines of {SCRIPT.name} begin with {begins!r}"
    return found[0]


def test_an_argument_is_refused_before_anything_runs():
    """`--help` started the chain of paid experiments."""
    refusal = _line("[ $# -eq 0 ]")
    above = SCRIPT.read_text().split(refusal)[0].splitlines()
    assert {ln for ln in above if ln.strip() and not ln.startswith("#")} == {"set -u"}
    for arguments, code in (([], 0), (["--help"], 2)):
        r = subprocess.run(["bash", "-c", refusal + "; echo goes on", "arc", *arguments],
                           capture_output=True, text=True, timeout=60)
        assert (r.returncode, "goes on" in r.stdout) == (code, code == 0), r


def test_no_leg_names_a_superseded_settings_file():
    """2 of the 3 legs did: the exams of July, redesigned on 10 September."""
    superseded = set()
    for path in (REPO / "bench").glob("exp5*_configs/*.json"):
        for value in json.loads(path.read_text(encoding="utf-8")).values():
            if isinstance(value, dict) and value.get("supersedes"):
                superseded.add(value["supersedes"])
    legs = re.findall(r'run_leg \S+ "\$REPO/(bench/\S+\.json)"', SCRIPT.read_text())
    assert len(legs) == 3 and all((REPO / leg).is_file() for leg in legs), legs
    assert superseded and not superseded & {pathlib.Path(leg).name for leg in legs}


@pytest.mark.parametrize("converged,said", [
    (True, "  Convergence: STATE_CONVERGED at round 5 (3 consecutive passes)\n[01:04:24] \n"
           "  CONVERGED at round 5: BOTH GATES AGREE: state gate [STATE_CONVERGED at round 5]\n"),
    (True, "\n  INTEGRATION CONVERGED at round 11\n"),
    (False, "[01:00:00]   Convergence: STATE_CONVERGED at round 5 (3 consecutive passes): All\n"
            "[01:00:00]   convergence HELD OPEN: the gamma gate did not agree\n"),
    (False, "\n  Phase 0 (io) CONVERGED at round 5\n  Transitioning to Phase 1: core\n"),
    (False, "\n  STALL_CONVERGED at round 9: STALL_CONVERGED (churn): 3\n"),
    (False, "\n  *** IRREDUCIBLE-QUEUE ALARM at round 7: 4 criticals are\n"),
])
def test_only_the_closing_line_of_a_converged_run_counts(tmp_path, converged, said):
    log = tmp_path / "leg.log"
    log.write_text(said, encoding="utf-8")
    question = _line("grep -").split(" || ")[0]
    r = subprocess.run(["bash", "-c", question], env={**os.environ, "LOG": str(log)}, timeout=60)
    assert (r.returncode == 0) == converged


@pytest.mark.parametrize("code", [0, 1, 42, 130])
def test_the_chain_goes_on_only_after_the_code_0(code):
    """1 line reads it, and without it the closing line alone would decide, which an alarm can follow."""
    r = subprocess.run(["bash", "-c", 'halt() { echo "STOP: $*"; exit 1; }; LABEL=leg; RC=' + f"{code}; "
                        + _line("[ $RC -eq 0 ]") + "; echo goes on"], capture_output=True, text=True, timeout=60)
    assert ("goes on" in r.stdout, r.returncode) == ((True, 0) if code == 0 else (False, 1)), r


@pytest.mark.parametrize("ending,code", [
    ("CONVERGED", 0), ("STALL_CONVERGED", 1), ("HALTED_IRREDUCIBLE_QUEUE_ALARM", 1),
    ("ROUNDS_USED_UP", 1), (None, 1),
])
def test_the_exit_code_says_converged_only_when_the_run_did(tmp_path, monkeypatch, capsys, ending, code):
    """The chain goes on when the code is 0, and it was 0 for every ending the runner gives a reason in its result.
    The verdict file is written by the run's own `InsectBrain`; the paid module is a stand-in."""
    import bench
    from bench.dm._types import DynamicManagementConfig
    from bench.insect_brain import InsectBrain

    def experiment(exp, directives, cfg):
        if ending:
            brain = InsectBrain(DynamicManagementConfig(), exp.logs_dir, ["x.py"])
            brain.state.stop_reason, brain.state.converged = ending, ending == "CONVERGED"
            brain.signal_complete()
        if ending == "ROUNDS_USED_UP":                   # that one stands in the verdict file alone
            return {}
        return {"converged_at": 5, "convergence_reason": ending or ""}

    paid = SimpleNamespace(
        load_env_file=dict, load_cdsfl_directive=str, dispatch_experiment=experiment,
        load_experiment_config=lambda: SimpleNamespace(logs_dir=tmp_path),
        build_runner_config_from_dict=lambda *a: None)
    monkeypatch.setitem(sys.modules, "bench.launcher_core", paid)
    monkeypatch.setattr(bench, "launcher_core", paid, raising=False)
    settings = tmp_path / "settings.json"
    settings.write_text('{"experiment_name": "exp99_played"}', encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["launch_exp42.py", "--config", str(settings)])
    spec = importlib.util.spec_from_file_location("launch_played", REPO / "bench" / "launch_exp42.py")
    launcher = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(launcher)
    assert launcher.main() == code
    said = capsys.readouterr().out
    assert ("WITHOUT convergence" in said) == bool(code) and (ending or "no completion_signal.json") in said


# ── The whole chain, played (2026-12-28) ──────────────────────────────────────────────────────


@pytest.mark.parametrize("ending,stands", [
    ("CONVERGED", "CONVERGED"), ("ROUNDS_USED_UP: all 16 rounds allowed were played", "ENDED"),
    ("WALL_CLOCK_CAP: 86400 s", "ENDED"), ("STALL_CONVERGED", "STOPPED"),
    ("HALTED_IRREDUCIBLE_QUEUE_ALARM", "STOPPED"), ("a crash", "STOPPED"), (None, "BROKEN_OFF"),
    ("all_models_failed", "BROKEN_OFF")])       # no credit is no fault of the run, which can go on
def test_a_run_says_itself_how_it_stands(tmp_path, monkeypatch, ending, stands):
    """The chain asks this before a leg and after it. The verdict is written by the run's own `InsectBrain`."""
    from bench import paid_start
    from bench.dm._types import DynamicManagementConfig
    from bench.insect_brain import InsectBrain
    monkeypatch.setattr(paid_start, "LOGS", tmp_path)
    refused = tmp_path / "exp99_played_20260109T000000Z"          # a start that was refused: no round is kept
    other = tmp_path / "exp99_played_twice_20260108T000000Z"      # another run, whose name begins like this one
    run = tmp_path / "exp99_played_20260102T000000Z"
    for folder in (refused, other, run):
        folder.mkdir()
    (other / "checkpoint.json").write_text("{}")
    assert paid_start.how_it_stands("exp99_played") == ("NONE", "")
    (run / "checkpoint.json").write_text("{}")
    if ending:
        brain = InsectBrain(DynamicManagementConfig(), run, ["x.py"])
        brain.state.stop_reason = ending
        brain.state.converged, brain.state.failed = ending == "CONVERGED", ending == "a crash"
        brain.signal_complete()
        assert paid_start.how_it_stands("exp99_played") == ("BROKEN_OFF", run), "cut off in its closing part"
        (run / "exp99_played_report.json").write_text("{}")
    assert paid_start.how_it_stands("exp99_played") == (stands, run)
    later = (run / "checkpoint.json").stat().st_mtime + 60        # carried on by hand, and cut off again
    os.utime(run / "checkpoint.json", (later, later))
    assert paid_start.how_it_stands("exp99_played") == ("BROKEN_OFF", run)


#: What a run leaves behind, for each way it can end. It stands in for bench/launch_exp42.py.
A_RUN = """
import json, pathlib, sys, time
bench = pathlib.Path(__file__).parent
settings = json.loads(pathlib.Path(sys.argv[2]).read_text())
name, plan = settings["experiment_name"], json.loads((bench / "plan.json").read_text())
end = plan[name].pop(0)
(bench / "plan.json").write_text(json.dumps(plan))
with (bench / "asked").open("a") as said:
    print(name, *sys.argv[3:], pathlib.Path(settings["test_article"]).read_text().split()[-1], file=said)
run = bench / "logs" / (name + "_20260101T00000%dZ" % (len(plan[name]) if "--resume" not in sys.argv else 1))
run.mkdir(parents=True, exist_ok=True)
if end == "slow":
    time.sleep(4)
if end != "refused":
    (run / "checkpoint.json").write_text("{}")
if end in ("refused", "cut off"):
    sys.exit(1)
if end == "paused":
    (run / (name + "_hil_r08.json")).write_text(json.dumps({"hil_paused_at_round": 8, "hil_clause": "the curve"}))
    sys.exit(42)
if end.endswith("saw the keys"):
    (run / "trace").write_text("")
if end == "looked round":
    (run / "suspicions").write_text("")
status = "CONVERGED" if end in ("converged", "slow", "crashed afterwards") else "INCOMPLETE"
reason = {"alarm": "HALTED_IRREDUCIBLE_QUEUE_ALARM"}.get(end.split(",")[0], "ROUNDS_USED_UP: all 16 rounds")
(run / "completion_signal.json").write_text(json.dumps({"status": status, "reason": reason}))
(run / (name + "_report.json")).write_text("{}")
print("  CONVERGED at round 5" if status == "CONVERGED" else "  ended WITHOUT convergence")
sys.exit(end == "crashed afterwards" or status != "CONVERGED")
"""


@pytest.fixture
def chain(tmp_path):
    """The real chain, staging and look at a run, in a project of their own whose reviewers, runs, keys and
    window are stand-ins. `chain(plan)` plays a start and gives back which runs it began and what it said."""
    project, home, store = tmp_path / "work" / "project", tmp_path / "home", tmp_path / "store"
    bench, logs, answers = project / "bench", tmp_path / "logs", tmp_path / "bin"
    for folder in (bench / "logs", bench / "cdsfl_registry" / "targets", project / "scripts" / "local",
                   home / ".config" / "cdsfl", home / "CDSFL_review_targets", store, logs, answers):
        folder.mkdir(parents=True)
    for real in ("arc_sequencer.sh", "stage_targets.sh", "paid_start.py"):
        (bench / real).write_text((REPO / "bench" / real).read_text(encoding="utf-8"), encoding="utf-8")
    (bench / "launch_exp42.py").write_text(A_RUN)
    (bench / "vault_keys.sh").write_text("echo VAULTED\n")
    (bench / "key_access_forensics.py").write_text(
        "import pathlib, sys\nrun = pathlib.Path(sys.argv[1])\n"
        "with (pathlib.Path(__file__).parent / 'searched').open('a') as f: print(run.name, file=f)\n"
        "print('  VERDICT: CLEAN' + ' (suspicions logged)' * (run / 'suspicions').exists())\n"
        "sys.exit((run / 'trace').exists())\n")
    (project / "scripts" / "local" / "open_run_tail.sh").write_text(f'echo "$1" >> "{logs}/windows"\n')
    (answers / "claude").write_text("#!/bin/sh\necho 42\n")
    (answers / "claude").chmod(0o755)
    (home / ".config" / "cdsfl" / "scoring.env").write_text(
        f"CDSFL_STORE={tmp_path}/keys\nCDSFL_VAULT={tmp_path}/vault\nCDSFL_TARGETS={store}\n")
    for number, settings, text in re.findall(
            r'^require_cleared (\d+); run_leg \S+ "\$REPO/(\S+)" (\S+)$', SCRIPT.read_text(), re.MULTILINE):
        current = home / "CDSFL_review_targets" / "current"
        (bench / "cdsfl_registry" / "targets" / f".cleared_exp{number}").write_text("")
        (store / text).write_text(f"**Document ID:** DOC-{number}\n\ntext{number}\n")
        (project / settings).parent.mkdir(exist_ok=True)
        (project / settings).write_text(json.dumps({
            "experiment_name": f"played{number}", "panel_cwd": str(current), "test_article": f"{current}/DOC-{number}.md"}))
    env = {**os.environ, "HOME": str(home), "CDSFL_ARC_OUT": str(logs), "PATH": f"{answers}:{os.environ['PATH']}"}

    def lines(path):
        return path.read_text().splitlines() if path.exists() else []

    def play(plan=None, apart=False, **more):
        if plan is not None:
            (bench / "plan.json").write_text(json.dumps({**{f"played{n}": [] for n in (53, 50, 51)}, **plan}))
        before = len(lines(bench / "asked")), len(lines(bench / "searched"))
        r = subprocess.run(["bash", str(bench / "arc_sequencer.sh")], capture_output=True, text=True, timeout=120,
                           env={**env, **({} if apart else {"CDSFL_ARC_APART": "1"}), **more})
        return SimpleNamespace(code=r.returncode, said=r.stdout + r.stderr, began=lines(bench / "asked")[before[0]:],
                               searched=lines(bench / "searched")[before[1]:])
    play.home, play.store, play.bench, play.logs, play.lines, play.project = home, store, bench, logs, lines, project
    return play


def test_the_chain_goes_on_where_it_stopped_and_pays_for_nothing_twice(chain):
    beside = chain.home / "CDSFL_review_targets" / "a_run_of_the_autumn"
    beside.mkdir()
    (beside / "its_text.md").write_text("made nowhere else")
    beside.chmod(0o555)
    first = chain({"played53": ["used up"], "played50": ["cut off", "converged"], "played51": ["alarm", "converged"]})
    assert (first.code, first.began) == (1, ["played53 text53"]), first.said
    assert "did not converge. That is a result" in first.said and first.searched == ["played53_20260101T000000Z"]
    aside = chain.project.parent / "CDSFL_review_targets_set_aside"
    kept, = aside.iterdir()
    assert kept.name.startswith("a_run_of_the_autumn_2") and (kept / "its_text.md").read_text() == "made nowhere else"
    assert [p.name for p in (chain.home / "CDSFL_review_targets").iterdir()] == ["current"]

    second = chain()
    assert (second.code, second.began) == (1, ["played50 text50"]), second.said
    assert "exp53 has run already and is passed over" in second.said and "has not come to its end" in second.said
    assert second.searched == ["played53_20260101T000000Z"], "a leg that is passed over is searched again"

    third = chain()
    assert (third.code, third.began) == (1, ["played50 --resume text50", "played51 text51"]), third.said
    assert "exp50 CONVERGED" in third.said and "stopped by an alarm or a fault" in third.said

    fourth = chain()
    assert (fourth.code, fourth.began) == (1, []), fourth.said
    (chain.bench / "logs" / "played51_20260101T000001Z").rename(chain.logs / "looked_at")
    last = chain()
    assert (last.code, last.began) == (0, ["played51 text51"]) and "THREE LEGS COMPLETE" in last.said, last.said
    assert chain.store.is_dir() and not pathlib.Path(f"{chain.store}.away").exists()
    assert chain.lines(chain.logs / "windows") == [str(chain.logs / f"exp{n}_launch.log") for n in (53, 50, 50, 51, 51)]


@pytest.mark.parametrize("end,why", [("saw the keys", "KEY-ACCESS EVIDENCE"), ("refused", "has not come to its end"),
                                     ("crashed afterwards", "exited rc=1")])
def test_the_chain_stops_at_the_first_leg(chain, end, why):
    r = chain({"played53": [end], "played50": ["converged"], "played51": ["converged"]})
    assert (r.code, r.began) == (1, ["played53 text53"]) and why in r.said, r.said


def test_a_pause_for_a_person_is_said_as_one_and_carried_on(chain):
    """A run that paused to ask a person (code 42) read like one that was killed, and the chain, started again, carries
    it on without asking a 2nd time (seat `fable`, 2026-12-29)."""
    first = chain({"played53": ["paused", "converged"], "played50": ["cut off"], "played51": ["converged"]})
    assert (first.code, first.began) == (1, ["played53 text53"]), first.said
    assert "exp53 PAUSED FOR A PERSON" in first.said and "_hil_" in first.said, first.said
    assert "has not come to its end" not in first.said and first.searched == []
    second = chain()
    assert second.began == ["played53 --resume text53", "played50 text50"], second.said
    assert "PAUSED" not in second.said and "exp50 has not come to its end" in second.said


def test_a_stopped_run_goes_on_or_stands_by_its_folders_name(chain):
    """The only way on after an alarm was to move the folder away, which pays for every round again and uses the text a
    2nd time (seat `fable`, 2026-12-29)."""
    first = chain({"played53": ["alarm", "converged"], "played50": ["alarm"], "played51": ["alarm"]})
    run53, run50 = "played53_20260101T000001Z", "played50_20260101T000000Z"
    assert first.code == 1 and f"CDSFL_ARC_CARRY_ON={run53}" in first.said and f"CDSFL_ARC_STANDS={run53}" in first.said
    for another in ({"CDSFL_ARC_CARRY_ON": "exp53"}, {"CDSFL_ARC_STANDS": f"{run53}9 {run50}"}):
        still = chain(**another)
        assert (still.code, still.began) == (1, []) and "exp53 was stopped by an alarm" in still.said, still.said
    second = chain(CDSFL_ARC_CARRY_ON=f"{run50} {run53}")
    assert (second.code, second.began) == (1, ["played53 --resume text53", "played50 text50"]), second.said
    assert "exp53 CONVERGED" in second.said and "exp50 was stopped by an alarm" in second.said
    third = chain(CDSFL_ARC_STANDS=run50)
    assert (third.code, third.began) == (1, ["played51 text51"]), third.said
    assert "exp50 STOPPED" in third.said and "exp51 was stopped by an alarm" in third.said


def test_traces_that_a_person_has_read_hold_the_chain_no_longer(chain):
    """A false alarm of the search condemned a finished leg at every later start, and only a change of the code, which
    costs a whole board, would have let the next leg begin (seat `cc2`, 2026-12-29)."""
    first = chain({"played53": ["saw the keys"], "played50": ["saw the keys"], "played51": ["converged"]})
    run = "played53_20260101T000000Z"
    assert (first.code, first.began) == (1, ["played53 text53"]) and f"CDSFL_ARC_STANDS={run}" in first.said, first.said
    assert (again := chain()).code == 1 and again.began == [] and "KEY-ACCESS EVIDENCE" in again.said
    second = chain(CDSFL_ARC_STANDS=run)
    assert (second.code, second.began) == (1, ["played50 text50"]), second.said
    assert "read by a person" in second.said and "exp50: KEY-ACCESS EVIDENCE" in second.said, second.said


def test_a_person_hears_of_the_alarm_and_of_the_traces(chain):
    """1 word lets a leg stand that an alarm has stopped and that has traces of a look at a key as well. The halt named
    the traces alone, and the alarm was passed over without a word (seat `cc2`, 2026-12-29)."""
    both = chain({"played53": ["alarm, and it saw the keys"], "played50": ["saw the keys"], "played51": []})
    assert both.code == 1 and "KEY-ACCESS EVIDENCE" in both.said and "alarm or a fault had stopped it too" in both.said, both.said
    second = chain(CDSFL_ARC_STANDS="played53_20260101T000000Z")
    assert second.began == ["played50 text50"] and "had stopped it too" not in second.said, "this one only left traces"


def test_a_person_is_told_that_there_are_traces_to_judge(chain):
    """In a closed run a step out of the reviewer's own folder is listed and halts nothing. The chain said "forensics
    clean", and the list stood unannounced in another log (seat `cc2`, 2026-12-29)."""
    said = chain({"played53": ["looked round"], "played50": ["rounds"], "played51": []}).said + chain().said
    told = {leg: ["only a person can judge" in line for line in said.splitlines() if f"{leg} forensics clean" in line]
            for leg in ("exp53", "exp50")}
    assert told["exp53"] and all(told["exp53"]) and told["exp50"] == [False], said


def test_a_missing_text_costs_nothing(chain):
    """The staging emptied the reviewers' folder first and looked for the text afterwards."""
    (chain.home / "CDSFL_review_targets" / "current").mkdir()
    (chain.home / "CDSFL_review_targets" / "current" / "the_last_one.md").write_text("still here")
    (chain.store / "exp53_zone_controller.md").write_text("a text without a name of its own")
    r = chain({"played53": ["converged"]})
    assert (r.code, r.began) == (1, []) and "staging failed" in r.said, r.said
    assert (chain.home / "CDSFL_review_targets" / "current" / "the_last_one.md").read_text() == "still here"


def test_the_chain_outlives_its_start_and_runs_once(chain):
    """It called itself detached and ran in the foreground of the session that started it."""
    r = chain({"played53": ["slow"], "played50": ["converged"], "played51": ["converged"]}, apart=True)
    status, until = chain.logs / "arc_sequencer_status.txt", time.time() + 60
    assert r.code == 0 and "goes on by itself as process" in r.said and "THREE LEGS" not in r.said, r.said
    number = int(re.search(r"process (\d+)", r.said).group(1))
    while not chain.lines(chain.bench / "asked") and time.time() < until:
        time.sleep(0.1)
    assert os.getsid(number) == number, "it is still in the session that started it"
    beside = chain()
    assert (beside.code, beside.began) == (1, []) and "runs already" in beside.said and str(number) in beside.said
    while "THREE LEGS COMPLETE" not in status.read_text() and time.time() < until:
        time.sleep(0.1)
    assert chain.lines(chain.bench / "asked") == ["played53 text53", "played50 text50", "played51 text51"]
