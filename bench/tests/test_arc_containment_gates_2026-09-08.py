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
