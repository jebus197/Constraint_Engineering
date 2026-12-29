"""No simulation-only behaviour may reach a paid run.

HIS RULING, 2026-10-12, on restarting the zero-plant control: *"Run it next after
the outstanding simulated run. But take care that the caveats in place for
simulated runs that do not and should not apply to real/paid runs carry over into
this run. We keep all the useful lessons we have learned from the simulated runs
and apply them. But we exclude things that only apply in simulated runs."*

THE READING TAKEN, stated because the first sentence admits two. Read literally
it could ask that the simulation-only caveats DO carry over, which contradicts
its own "do not and should not apply". The 2 sentences after it settle it: keep
the lessons, exclude what is simulation-only.

WHAT IS ASSERTED, and it is the inventory his ruling asks for, mechanised.
Measured by `scripts/what_is_simulation_only_and_what_carries_forward_2026-10-17.py`
using the AST rather than line matching:

  * every branch on `run_is_simulated` in the live harness path only LABELS or
    ANNOTATES output -- 5 of 5 CAVEAT, 0 BEHAVIOUR -- and each keys off the
    `-SIM` suffix, so a paid run turns them off by having no such seat;
  * the stand-in fingerprints cannot inform a paid run, because
    `RunnerConfig.fingerprint_scope` defaults to `experiment` and returns 0
    inherited observations against 11 under `persist`, 6 of them stand-ins.

So the exclusion is STRUCTURAL. This test exists so that a future branch which
CHANGES behaviour on simulation cannot be added without someone deciding to.

HIS SECOND SENTENCE WAS NOT HELD UNTIL 2026-12-27. This file said that the lessons
carry forward "because they were never conditional on simulation". That is true of
the runner and was false of the START: the watch, the console log, the record of
settings and the refusal of an empty resume stood in the simulated start alone, so
no paid run had them. `bench/paid_start.py` has them now, and the last 4 tests play it.

THE CLASSIFIER IS CONSERVATIVE BY DESIGN: anything it cannot show to be a
caveat is reported as BEHAVIOUR. A false alarm costs a sentence of explanation;
a missed behaviour branch costs a paid run conducted under simulation rules.
"""
from __future__ import annotations

import ast
import contextlib
import dataclasses
import importlib.util
import json
import os
import pathlib
import shutil
import socket
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler
from types import SimpleNamespace

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
PRODUCER = (REPO / "scripts"
            / "what_is_simulation_only_and_what_carries_forward_2026-10-17.py")


@pytest.fixture(autouse=True)
def _clean_argv(monkeypatch):
    """The producer REFUSES unrecognised arguments, which is correct of it.

    Without this it sees pytest's own argv and declines to run, so the test
    would fail on the harness rather than on the property.
    """
    monkeypatch.setattr(sys, "argv", [str(PRODUCER)])


@pytest.fixture(scope="module")
def probe():
    spec = importlib.util.spec_from_file_location("sim_inventory", PRODUCER)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["sim_inventory"] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def runner():
    import bench.reference_runner_v3 as mod
    return mod


def test_the_inventory_runs_clean(probe, capsys):
    """THE RATCHET. Its exit code is the verdict, so it is called, not read."""
    rc = probe.main()
    out = capsys.readouterr().out
    assert rc == 0, (
        "the simulation inventory refused. Something simulation-only can now "
        "reach a paid run, and his 2026-10-12 ruling says it must not:\n"
        + "\n".join(l for l in out.splitlines()
                    if "BEHAVIOUR" in l or "needs excluding" in l))
    assert "BEHAVIOUR 0" in out, out[-600:]


def test_the_live_scope_excludes_the_producers(probe):
    """A detector that reads its own source reports itself.

    The first version scanned the whole repository and found 5 BEHAVIOUR
    branches, every one a line of its own docstring or another producer's. The
    live path is the code a RUN executes.
    """
    scanned = {rel for _, rel in probe._live_python()}
    assert scanned, "the live scope is empty; the scan would pass vacuously"
    assert all(r.startswith("bench/") for r in scanned)
    assert not any("/tests/" in r or r.startswith("bench/logs/")
                   for r in scanned)
    assert not any(r.startswith("scripts/") for r in scanned), (
        "producers are in scope again, so the detector can report itself")
    # AND IT REALLY SEES THE RUNNER, which is where the branches live.
    assert "bench/reference_runner_v3.py" in scanned


def test_the_fingerprint_default_keeps_stand_ins_out(runner):
    """The one mechanism that could carry a simulated number into a paid run."""
    import dataclasses
    declared = {f.name: f.default
                for f in dataclasses.fields(runner.RunnerConfig)}
    assert declared["fingerprint_scope"] == "experiment", (
        "a paid run would inherit a prior experiment's observations, and the "
        "store holds stand-in records")
    try:
        runner.set_fingerprint_scope("persist")
        persisted = runner._load_fingerprint_cache()
        runner.set_fingerprint_scope("experiment")
        fresh = runner._load_fingerprint_cache()
    finally:
        runner.set_fingerprint_scope(declared["fingerprint_scope"])
    sims = [k for k in persisted if str(k).endswith("-SIM")]
    assert sims, "no stand-in records on disk, so this test proves nothing yet"
    assert not fresh, (
        f"the experiment scope returned {len(fresh)} record(s); stand-ins "
        f"{sims} could reach a paid run")


def test_a_behaviour_branch_would_be_caught(probe, monkeypatch, tmp_path):
    """ANTI-VACUITY, on a planted file rather than on the live tree.

    Asserted by planting a branch that CHANGES a decision on simulation, so
    this holds whether the real tree has 0 such branches or 10. Tying it to the
    live tree being dirty would make it go red on the repair.
    """
    planted = tmp_path / "bench" / "planted.py"
    planted.parent.mkdir(parents=True, exist_ok=True)
    planted.write_text(
        "def go(cfg):\n"
        "    if run_is_simulated(cfg):\n"
        "        return 'take the short path'\n"
        "    return 'take the long path'\n",
        encoding="utf-8")
    real = probe._live_python
    monkeypatch.setattr(
        probe, "_live_python",
        lambda: list(real()) + [(planted, "bench/planted.py")])
    rc = probe.main()
    assert rc == 1, (
        "a planted branch that changes behaviour on simulation was not "
        "reported, so a real one would pass too")


#: What the simulated start calls before and after the experiment, and where a PAID start has it or
#: why it has none. A new step belongs here before it is finished: until 2026-12-27 nobody asked.
STEPS = {
    "_start_cy_watchdog": "PAID",
    "_Tee": "PAID",
    "redacted_declared_config": "PAID",
    "build_parser": "each launcher has a command line of its own",
    "resolve_seats": "chooses stand-ins; a paid run names its models in its settings file",
    "install_paid_tripwire": "PAID",         # where none of its reviewers costs money, since 2026-12-28
    "repair_check_fails_already": "tries out a test_cmd; no file of the experiments 50 to 56 names one, 22 older ones do",
    "_run_post": "asks the health of stand-ins; what a paid start should ask is a ticket",
}


def test_no_step_of_the_simulated_start_is_forgotten():
    def names(code):
        return set(code.co_names).union(*(names(c) for c in code.co_consts if hasattr(c, "co_names")))

    def parts(rel):
        """Each function and class of a program, with the names it uses, as the compiler sees them."""
        made = compile((REPO / "bench" / rel).read_text(encoding="utf-8"), rel, "exec")
        return {c.co_name: names(c) for c in made.co_consts if hasattr(c, "co_names")}
    simulated = parts("tools/run_simulated_experiment.py")
    called = {n for n in simulated["main"] & set(simulated) if not n.endswith("Error")}
    assert called == set(STEPS), (
        "the simulated start and this list differ. Does a paid start need the step too? "
        f"{sorted(called ^ set(STEPS))}")
    borrowed = parts("paid_start.py")["prepared"] & set(simulated)
    assert borrowed == {step for step, where in STEPS.items() if where == "PAID"}


#: What the simulated start types for its own sake: who runs, on what, for how long.
ITS_OWN = {"experiment_name", "models", "test_article", "domain", "max_rounds", "extension_cap", "resume", "test_cmd",
           "shadow_cell_config"}
#: And what was decided otherwise for the runs of 2026-12-28 before the 7 settings were looked at.
OTHERWISE = {
    "sk_enabled": "on a text the runner switches it off by itself",
    "apply_fixes_back_enabled": "repairs are folded in after he and the orchestrator have looked at them (2026-11-10)",
    "merge_arbitration_enabled": "no models vote on what is the same fault (2026-10-16)",
    "post_convergence_sweep_rounds": "2, as in experiment 45; the simulated start lowers it to 1",
    "domain_cut_enforced": "a paid run names a scale of severity (2026-11-26)",
    "hil_review": "a run that can hardly converge pauses for a person (2026-10-11); the simulated start has a switch for it",
}
WAITING = ("bench/exp53_configs/53_control_zero_restart_2026-12-27.json",
           "bench/exp50_configs/50_physics_exam_live_redesigned_2026-09-10.json",
           "bench/exp51_configs/51_biology_exam_live_redesigned_2026-09-10.json")


@pytest.mark.parametrize("name", WAITING)
def test_what_a_simulated_run_types_is_decided_in_the_waiting_files(runner, name):
    """"We keep all the useful lessons we have learned from the simulated runs and apply them." 7 settings were on in
    every simulated run and in no file that waited, and nothing said why (`pf:38f41d15cafa`, 2026-12-29)."""
    waiting = json.loads((REPO / name).read_text(encoding="utf-8"))
    got = runner.RunnerConfig.from_dict(waiting)
    changes = waiting["_changes_2026_12_28"]
    stay = changes["the_simulated_runs"]["stay_as_they_were"]
    program = ast.parse((REPO / "bench/tools/run_simulated_experiment.py").read_text(encoding="utf-8"))
    starts = []

    class TheStart(ast.NodeVisitor):
        def visit_Call(self, call):
            if ast.unparse(call.func).endswith("RunnerConfig"):
                starts.append(call)
            self.generic_visit(call)
    TheStart().visit(program)
    [start] = starts
    typed = {k.arg: k.value for k in start.keywords if k.arg not in ITS_OWN}

    class NoSwitchThrown:
        def __getattr__(self, switch):
            return False
    asked = {"args": NoSwitchThrown(), "_RUNNER_DEFAULT_BURST_MODE": runner.RunnerConfig().burst_mode}
    differs = {k for k, v in typed.items() if getattr(got, k) != eval(ast.unparse(v), asked)}
    assert differs == set(stay) | set(OTHERWISE), "typed for a simulated run, and nobody decided it for this one"
    assert {k: getattr(got, k) for k in stay} == {k: left["value"] for k, left in stay.items()}
    assert all(left["why"] for left in stay.values())
    decided = {k: c for k, c in changes["changed"].items() if hasattr(got, k) and k not in ("models", "hil_interaction")}
    assert {k: getattr(got, k) for k in decided} == {k: c["now"] for k, c in decided.items()}
    assert {"discrimination_control_ask", "fix_efficacy_mode", "latent_tagger_enabled",
            "severity_calibration_enabled"} <= set(decided)             # those of the 7 that are on now


@pytest.fixture
def paid_start(runner, monkeypatch, tmp_path):
    """A paid start with a stand-in for the experiment, so nothing is asked and nothing is paid.
    `dispatch_experiment` is cut out of its file: importing `launcher_core` loads the paid keys."""
    import experiment_11_orchestrator as seats
    from bench import paid_dispatch_authorisations as ledger
    from bench import paid_start as start
    from bench.tools import run_simulated_experiment as simulated
    logs, watched = tmp_path / "logs", []
    logs.mkdir()
    monkeypatch.setattr(start, "LOGS", logs)
    monkeypatch.setattr(ledger, "AUTHORISATIONS", tmp_path / "ledger.json")
    (tmp_path / "ledger.json").write_text(json.dumps(
        {"authorisations": [{"rounds": ["exp99_played"], "founder_verbatim": ["his words for it"],
                             "estimate_told": "4 to 9 dollars"}]}))
    monkeypatch.setattr(simulated, "_start_cy_watchdog", lambda *a, hours: watched.append((*a, hours)))
    monkeypatch.setattr(seats, "CLAUDE_CLI", "/bin/echo")
    source = (REPO / "bench" / "launcher_core.py").read_text(encoding="utf-8")
    cut = next(n for n in ast.parse(source).body if getattr(n, "name", "") == "dispatch_experiment")
    names = {"_refuse_on_validity": lambda: None}
    exec(compile(ast.Module([cut], []), "launcher_core.py", "exec"), names)

    def play(experiment, **settings):
        monkeypatch.setattr(runner, "run_experiment", experiment)
        exp = seats.load_default_config()
        cfg = runner.RunnerConfig(experiment_name="exp99_played", **{"domain_cut_enforced": True, **settings})
        return names["dispatch_experiment"](exp, "the directives", cfg), pathlib.Path(exp.logs_dir)

    play.logs, play.watched, play.seats, play.closed = logs, watched, seats, start.CLOSED
    return play


def test_a_paid_start_has_what_the_simulated_runs_taught(paid_start, runner):
    from bench.cost_ledger import note
    from live_dispatch_policy import paid_tripwire_installed
    streams, blocked = (sys.stdout, sys.stderr), paid_tripwire_installed()

    def experiment(exp, directives, cfg):
        def seat(*command):
            line, fence = paid_start.seats._confine_seat_command(list(command), cfg.panel_cwd)
            r = subprocess.run(line, cwd=cfg.panel_cwd, capture_output=True, text=True, timeout=60)
            return fence, r.stdout + r.stderr
        def tool(closed):                 # the other 4 reviewers read through this, not behind that fence
            from bench import falsifier_verify
            return falsifier_verify.execute_python(
                f"import os; print('LISTED', len(os.listdir({str(REPO / closed)!r})))", repo_root=str(REPO))
        print("the experiment speaks")
        seat("/usr/bin/touch", "left_by_the_reviewer")
        note("asked", by="ChatGPT", route="openrouter")
        note("request", usage={"prompt_tokens": 7, "completion_tokens": 5, "cost": 1.25})
        return {"directives": directives, "worked_in": cfg.panel_cwd,
                "code": seat("/usr/bin/head", "-1", str(REPO / "bench/dm/_memory.py")),
                "tool": {p: tool(p) for p in paid_start.closed if (REPO / p).exists()},
                "closed": {p: seat("/bin/ls", str(REPO / p))[1] for p in paid_start.closed if (REPO / p).exists()}}

    seen, folder = paid_start(experiment)
    assert folder.parent == paid_start.logs and folder.name.startswith("exp99_played_2")
    assert set(paid_start.closed) == {"bench/logs", "bench/results", "experimental_notes/evidence",
                                      "experimental_notes/seat_evidence", ".git"}
    assert seen["directives"] == "the directives" and '"""' in seen["code"][1], seen
    assert "bench/logs" in seen["tool"] and "LISTED" not in str(seen["tool"]), seen["tool"]
    if shutil.which("sandbox-exec"):
        assert seen["code"][0].startswith("sandbox-exec"), seen["code"]
        assert "bench/logs" in seen["closed"]
        assert all("Operation not permitted" in said for said in seen["closed"].values()), seen["closed"]
    # The watch outlives the longest run by half a day, or it would go on unwatched.
    assert paid_start.watched == [(folder, folder / "console.log", runner.RunnerConfig().wall_clock_cap_s / 3600 + 12)]
    said = (folder / "console.log").read_text(encoding="utf-8")
    assert "the experiment speaks" in said and "the estimate the founder was given: 4 to 9 dollars" in said
    # What was asked is written down beside the run, and the end names what the services billed.
    lines = [json.loads(line) for line in (folder / "calls" / "calls.jsonl").read_text().splitlines()]
    assert [line["what"] for line in lines] == ["asked", "request"]
    assert "ChatGPT   1 calls" in said and said.rstrip().endswith("together  $1.25"), said[-600:]
    name = said.split("settings and commit: ")[1].split()[0]
    record = json.loads((folder / name).read_text(encoding="utf-8"))
    assert set(record["settings"]) == {f.name for f in dataclasses.fields(runner.RunnerConfig)}
    assert record["commit"] and record["fence"] and record["command"] == sys.argv
    assert f"fence round the tests of findings: {record['fence_round_the_tests']}" in said
    assert isinstance(record["changed_files"], list) and record["closed_to_the_reviewers"] == list(paid_start.closed)
    assert record["claude_program"] == "--version", "the program that was asked for its version"
    # Nothing a reviewer leaves is thrown away, and nothing of the start outlives the run.
    kept = folder / f"reviewers_folder_{seen['worked_in'][-8:]}"
    assert (kept / "left_by_the_reviewer").is_file() and not os.path.exists(seen["worked_in"])
    assert not {"CDSFL_SEAT_UNSEEN", "CDSFL_CALLS"} & set(os.environ) and (sys.stdout, sys.stderr) == streams
    assert paid_tripwire_installed() == blocked


def test_a_count_that_stumbles_does_not_hide_why_a_run_ended(paid_start, monkeypatch):
    """What the calls came to is added up in the way out of every run. An error there took the place of the run's own
    reason to stop, and the console and the surroundings were not put back."""
    from bench import cost_ledger
    monkeypatch.setattr(cost_ledger, "meter", lambda folder: 1 / 0)
    streams = sys.stdout, sys.stderr

    folders = []

    def experiment(exp, *a):
        folders.append(pathlib.Path(exp.logs_dir))
        cost_ledger.note("asked", by="ChatGPT", route="openrouter")
        raise RuntimeError("the run's own reason to stop")
    with pytest.raises(RuntimeError, match="the run's own reason to stop"):
        paid_start(experiment)
    assert (sys.stdout, sys.stderr) == streams and "CDSFL_CALLS" not in os.environ
    [folder] = folders
    assert "the calls could not be counted: ZeroDivisionError" in (folder / "console.log").read_text(encoding="utf-8")


def test_the_record_says_that_no_fence_held_the_tests_of_findings(paid_start, monkeypatch):
    """On a system without `sandbox-exec` the run goes on with the look at words, and says so."""
    monkeypatch.setenv("PATH", os.pathsep.join(
        p for p in os.environ["PATH"].split(os.pathsep) if not os.path.exists(os.path.join(p, "sandbox-exec"))))
    _, folder = paid_start(lambda *a: {})
    said = (folder / "console.log").read_text(encoding="utf-8")
    record = json.loads((folder / said.split("settings and commit: ")[1].split()[0]).read_text(encoding="utf-8"))
    assert record["fence_round_the_tests"].startswith("no fence"), record["fence_round_the_tests"]
    assert record["fence_round_the_tests"] in said


@pytest.mark.parametrize("arm, asked, costs", [
    ("d9_single_model_with_agents", "CC2", False),
    ("d9_same_model_five_instances", "CC2 CC2b CC2c CC2d CC2e", False),
    ("d9_multi_model_panel", "CC2 ChatGPT Codex DeepSeek Gemini", True),
    ("d11_seat_contrast_diversity_arm", "CC2 ChatGPT Codex", True)])      # CC2 checks findings there
def test_a_start_asks_whom_its_settings_name(paid_start, monkeypatch, arm, asked, costs):
    """Every reviewer of the project was asked whether it answers, 4 of them for money, whomever
    the settings named, and a free one whose call failed went on over a paid route."""
    names = json.loads((REPO / "bench/exp56_configs" / f"{arm}.json").read_text())["models"]
    open_line = lambda *a, **k: []                                        # noqa: E731
    monkeypatch.setattr(socket, "getaddrinfo", open_line)

    def experiment(exp, directives, cfg):
        there = pathlib.Path(cfg.panel_cwd)
        return ({m.label: m for m in exp.models}, socket.getaddrinfo is not open_line,
                [m.label for m in exp.models if (there / m.label).is_dir()])
    (seats, closed, folders), folder = paid_start(experiment, models=names)
    assert sorted(seats) == asked.split()
    assert closed is not costs and socket.getaddrinfo is open_line       # and open again afterwards
    record = (folder / "console.log").read_text(encoding="utf-8").split("settings and commit: ")[1].split()[0]
    assert json.loads((folder / record).read_text(encoding="utf-8"))["costs_money"] is costs
    # A free reviewer that drops out is never replaced by one that costs money, in a paid run neither.
    assert (seats["CC2"].secondary_api, seats["CC2"].secondary_model_id) == ("claude_cli", "opus")
    assert all(m.secondary_api for m in seats.values())
    several = [n for n in seats if n.startswith("CC2")]
    assert folders == (several if len(several) > 1 else [])
    for name in several:                       # the same reviewer in everything but name and role
        assert dataclasses.replace(seats[name], label="CC2", role=seats["CC2"].role) == seats["CC2"]


@pytest.mark.parametrize("entry", [None, {"rounds": ["exp99_played_before"], "founder_verbatim": ["his words"]},
                                   {"rounds": ["exp99_played"]}])
def test_a_paid_start_needs_the_founders_word_for_it(paid_start, tmp_path, entry):
    """"No paid dispatch can happen without my express authorisation" (2026-10-29). A paid panel asked the ledger for
    his words, a paid experiment asked nobody."""
    (tmp_path / "ledger.json").write_text(json.dumps({"authorisations": [entry] if entry else []}))
    with pytest.raises(SystemExit, match="REFUSED: exp99_played costs money"):
        paid_start(lambda *a: pytest.fail("the experiment began"))
    paid_start.logs.rmdir()             # only an empty one can go: a refused start left no folder
    assert paid_start(lambda *a: "began", models=["CC2"])[0] == "began"         # this one costs nothing


def test_a_paid_run_names_the_scale_of_its_severities(paid_start):
    """"do not use the now defunct 0.7 cut again" (2026-11-26). Where a settings file says nothing, that cut rules."""
    with pytest.raises(SystemExit, match="REFUSED: exp99_played names no severity scale"):
        paid_start(lambda *a: pytest.fail("the experiment began"), domain_cut_enforced=False)
    paid_start.logs.rmdir()             # only an empty one can go: a refused start left no folder
    assert paid_start(lambda *a: "began", models=["CC2"], domain_cut_enforced=False)[0] == "began"


@pytest.mark.parametrize("models", [["CC2", "CC2x"], ["CC2", "CC2"], ["CC2-SIM"], []])
def test_a_reviewer_nobody_knows_is_refused(paid_start, models):
    """It was left out without a word: the run went on with 1 reviewer fewer and counted it in every
    share. A name given twice did the same."""
    with pytest.raises(SystemExit, match="REFUSED: the settings name"):
        paid_start(lambda *a: pytest.fail("the experiment began"), models=models)
    paid_start.logs.rmdir()             # only an empty one can go: a refused start left no folder


def test_a_resume_goes_on_with_its_own_run_or_is_refused(paid_start):
    """It began a new paid run without a word when there was nothing to go on with."""
    for name in ("exp99_played_twice_20260101T000000Z", "exp99_played_20260103T000000Z"):
        (paid_start.logs / name).mkdir()
    (paid_start.logs / "exp99_played_twice_20260101T000000Z" / "checkpoint.json").write_text("{}")
    with pytest.raises(SystemExit, match="REFUSED: --resume"):
        paid_start(lambda *a: pytest.fail("the experiment began"), resume=True)
    for name in ("exp99_played_20260101T000000Z", "exp99_played_20260102T000000Z"):
        (paid_start.logs / name).mkdir()
        (paid_start.logs / name / "checkpoint.json").write_text("{}")
    assert paid_start(lambda *a: {}, resume=True)[1].name == "exp99_played_20260102T000000Z"


@pytest.mark.parametrize("stands", ["BROKEN_OFF", "CONVERGED"])
def test_a_paid_run_is_not_begun_a_second_time(paid_start, stands):
    """The chain passes over a finished leg and goes on with a broken-off one. A start by hand that forgot --resume
    began at round 0 again and paid for every round a 2nd time (seat `cc2`, 2026-12-29)."""
    first = paid_start.logs / "exp99_played_20260101T000000Z"
    first.mkdir()
    (first / "checkpoint.json").write_text("{}")
    if stands == "CONVERGED":
        (first / "completion_signal.json").write_text('{"status": "CONVERGED"}')
        (first / "exp99_played_report.json").write_text("{}")
    with pytest.raises(SystemExit, match=rf"REFUSED: rounds of exp99_played are paid for already .{stands}.*--resume"):
        paid_start(lambda *a: pytest.fail("the experiment began"))
    assert not paid_start.watched, "a refused start left a watch behind"
    assert paid_start(lambda *a: "began", models=["CC2"])[0] == "began"         # this one costs nothing


def test_a_run_keeps_the_login_of_its_free_reviewers_renewed(paid_start, monkeypatch):
    import experiment_11_orchestrator as seats
    order = []

    @contextlib.contextmanager
    def kept():
        order.append("kept")
        yield
        order.append("no longer")

    monkeypatch.setattr(seats, "login_kept", kept)
    paid_start(lambda *a: order.append("the run"))
    assert order == ["kept", "the run", "no longer"]


def test_a_reviewer_who_cannot_be_fenced_is_refused(paid_start):
    if not shutil.which("sandbox-exec"):
        pytest.skip("no sandbox-exec on this machine, so no fence to refuse for")
    with pytest.raises(SystemExit, match="REFUSED: the reviewer with a shell cannot be fenced"):
        paid_start(lambda *a: pytest.fail("the experiment began"), panel_cwd=str(REPO / "bench"))
    paid_start.logs.rmdir()             # only an empty one can go: a refused start left no folder


class Service(BaseHTTPRequestHandler):
    """Speaks as the service does: a sign of life, the answer in pieces, at the end what it cost. `server.says`
    holds 1 item for each request: a number and a body (an error at once), or the pieces of a stream. A piece `None`
    is another sign of life, after a moment."""
    def do_POST(self):
        self.server.asked.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        says = self.server.says.pop(0)
        if isinstance(says[0], int):
            body = json.dumps(says[1]).encode()
            self.send_response(says[0])
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        self.wfile.write(b": OPENROUTER PROCESSING\n\n")
        for piece in says:
            if piece is None:
                threading.Event().wait(0.05)            # the fixture has switched `time.sleep` off
            self.wfile.write(f"data: {json.dumps(piece)}\n\n".encode() if piece else b": OPENROUTER PROCESSING\n\n")

    def handle(self):
        with contextlib.suppress(ConnectionError):      # whoever asked has gone
            super().handle()

    def log_message(self, *a):
        pass


def piece(ended=None, cost=None, **delta):
    found = {"id": "g", "object": "chat.completion.chunk", "created": 1, "model": "m",
             "choices": [{"index": 0, "delta": delta, "finish_reason": ended}]}
    if cost is not None:            # the last line of a stream: no choice in it, only what it came to
        found.update(choices=[], usage={"prompt_tokens": 100, "completion_tokens": 50, "total_tokens": 150, "cost": cost,
                                        "completion_tokens_details": {"reasoning_tokens": 40}})
    return found


def whole(text, ended="stop", cost=0.5):
    return [piece(content=text[:9]), piece(content=text[9:]), piece(ended), piece(cost=cost)]


def wants(name, arguments, cost=0.01):
    first = {"index": 0, "id": "call_1", "type": "function", "function": {"name": name, "arguments": arguments[:7]}}
    return [piece(tool_calls=[first]), piece(tool_calls=[{"index": 0, "function": {"arguments": arguments[7:]}}]),
            piece("tool_calls"), piece(cost=cost)]


@pytest.fixture
def service(monkeypatch, tmp_path):
    """The real client of the paid routes and the real worker of a run, against a service on this machine."""
    openai = pytest.importorskip("openai")
    monkeypatch.syspath_prepend(str(REPO / "bench"))
    import experiment_11_orchestrator as seats
    import runner_core as core
    from cost_ledger import meter, recorded
    server = socketserver.TCPServer(("127.0.0.1", 0), Service)      # HTTPServer looks its own name up: 35 s
    server.asked, server.says = [], []
    threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True).start()
    real, here = openai.OpenAI, f"http://127.0.0.1:{server.server_address[1]}/v1"
    monkeypatch.setattr(openai, "OpenAI", lambda **k: real(**{**k, "max_retries": 0, "base_url": here}))
    monkeypatch.setattr(seats.time, "sleep", lambda s: None)
    monkeypatch.setenv("OPENROUTER_API_KEY", "no key")
    monkeypatch.setenv("DEEPSEEK_API_KEY", "no key")
    monkeypatch.setenv("CDSFL_CALLS", str(tmp_path / "calls"))
    monkeypatch.setenv("CDSFL_CALL", "")
    roster = {m.label: m for m in seats.load_default_config().models}

    @recorded
    def ask_in_this_process(model, question, instructions):
        came = SimpleNamespace(put=lambda got: answers.append(got))
        answers = []
        core._dispatch_worker(model, question, instructions, came, True, False, None, core.current_call())
        kind, got = answers[0]
        if kind == "error":
            raise got
        return got

    def ask(who, *says, question="the question", **changes):
        server.asked.clear()
        server.says[:] = says
        model = dataclasses.replace(roster[who], max_retries=1, backoff_base=0, **changes)
        return ask_in_this_process(model, question, "the instructions")
    ask.server, ask.roster, ask.seats = server, roster, seats
    ask.meter = lambda: meter(tmp_path / "calls")
    ask.lines = lambda: [json.loads(line) for line in (tmp_path / "calls" / "calls.jsonl").read_text().splitlines()]
    ask.text = lambda name: (tmp_path / "calls" / "texts" / name).read_text(encoding="utf-8")
    yield ask
    core.set_tool_log_sink(None)            # the worker of a run ends with its process; this one goes on
    server.shutdown()
    server.server_close()


BROKEN = {"id": "g", "object": "chat.completion.chunk", "created": 1, "model": "m",
          "error": {"code": 502, "message": "Provider disconnected", "metadata": {"error_type": "provider_unavailable"}},
          "choices": [{"index": 0, "delta": {"content": ""}, "finish_reason": "error"}]}
FULL = "FINDING_ID: F001, and the whole of the review behind it"


def test_a_paid_answer_is_taken_as_it_is_written_and_every_request_leaves_its_line(service):
    """Until 2026-12-28 an answer came in 1 piece after minutes of silence, which a router may cut without a word,
    and a run kept nothing of what it had paid for but the review."""
    got = service("DeepSeek",
                  wants("execute_python", json.dumps({"code": "print(6 * 7)"})),
                  [piece(content="half of a rev"), BROKEN],              # fails on its way: this request again, alone
                  [piece(content="half of another")],                     # stops without a word on why: the same
                  whole("a review that breaks o", ended="length"),        # longer than allowed: asked for in full
                  whole(FULL))
    assert got == FULL and not service.server.says
    sent = service.server.asked
    assert len(sent) == 5 and all(s["stream"] is True and s["stream_options"] == {"include_usage": True} for s in sent)
    assert {(s["model"], s["max_tokens"], s["reasoning"]["effort"]) for s in sent} == {
        ("deepseek/deepseek-v4-pro", 128000, "xhigh")}
    assert sent[0]["messages"] == [{"role": "system", "content": "the instructions"},
                                   {"role": "user", "content": "the question"}]
    assert sent[1]["messages"][2:] == sent[2]["messages"][2:] == sent[3]["messages"][2:] == [
        {"role": "assistant", "content": "", "tool_calls": [{"id": "call_1", "type": "function", "function": {
            "name": "execute_python", "arguments": '{"code": "print(6 * 7)"}'}}]},
        {"role": "tool", "tool_call_id": "call_1", "content": sent[1]["messages"][3]["content"]}]
    assert "42" in sent[1]["messages"][3]["content"]
    assert "tools" in sent[3] and "tools" not in sent[4] and "broke off" in sent[4]["messages"][-1]["content"]

    lines = service.lines()
    assert [line["what"] for line in lines] == [
        "asked", "sent", "request", "tool", *["sent", "request"] * 4, "said", "answered"]
    assert len({line["call"] for line in lines}) == 1 and lines[0]["call"]
    asked, said, requests = lines[0], lines[-2], [line for line in lines if line["what"] == "request"]
    assert (asked["by"], asked["route"], asked["model"]) == ("DeepSeek", "openrouter", "deepseek/deepseek-v4-pro")
    assert [service.text(name) for name in (asked["question"], asked["instructions"], said["text"])] == [
        "the question", "the instructions", FULL]
    tool = next(line for line in lines if line["what"] == "tool")
    assert (tool["name"], tool["asked"], "42" in tool["said"]) == ("execute_python", {"code": "print(6 * 7)"}, True)
    assert [r.get("ended") for r in requests] == ["tool_calls", None, None, "length", "stop"]
    assert "Provider disconnected" in requests[1]["error"] and "stopped on its way" in requests[2]["error"]
    assert [(r.get("usage") or {}).get("cost") for r in requests] == [0.01, None, None, 0.5, 0.5]
    assert [r.get("answered_by") for r in requests] == ["m", None, None, "m", "m"]          # as the service names it
    assert "0 without an answer, 1 cut off, 300 tokens in, 150 out (120 of them thinking), $1.01" in service.meter()
    assert service.meter().splitlines()[0].endswith("; answered by m")


def test_an_answer_that_has_ended_is_kept_when_only_its_price_is_missing(service):
    """It has been paid for: asked again, it would be paid for twice."""
    broken = [piece(content=FULL), piece("stop"), BROKEN]
    assert service("ChatGPT", broken) == FULL and len(service.server.asked) == 1


STOPS = {
    "refused at once": (403, {"error": {"code": 403, "message": "This request was not carried out", "metadata": {
        "error_type": "refusal"}}}),
    "stopped on its way": [piece(content="It begins"), {**BROKEN, "error": {"code": 403, "message": "Not carried out",
                                                                          "metadata": {"error_type": "content_policy_violation"}}}],
    "ended by the filter": whole("It begins, and", ended="content_filter"),
    "in OpenAI's words": (400, {"error": {"code": 400, "metadata": {"error_type": "invalid_prompt"},
                                          "message": "Invalid prompt: your prompt was flagged as potentially violating"}}),
    "in OpenAI's other words": (400, {"error": {"code": 400, "metadata": {"error_type": "invalid_prompt"}, "message":
                                                "Invalid prompt: we've limited access to this content"}}),
}


@pytest.mark.parametrize("who", ["ChatGPT", "DeepSeek direct"])
@pytest.mark.parametrize("form", STOPS)
def test_a_question_that_a_filter_stops_is_explained_once(service, form, who):
    """"this can be remedied by explaining to it that these are purely analogies and that CDSFL is a project mainly
    focused on AI reliability and accountability" (the founder, 2026-12-25). Openly, 1 time, and never by another way."""
    direct = {"api": "deepseek", "model_id": "deepseek-v4-pro"} if "direct" in who else {}
    who, quiet = who.split()[0], "No new findings: every claim of the work was calculated again."
    assert service(who, STOPS[form], whole(quiet), **direct) == quiet
    first, second = (s["messages"][-1]["content"] for s in service.server.asked)
    explained = service.seats.WHAT_CDSFL_IS
    assert first == "the question" and second == explained + first
    assert "analogies" in explained and "Where the work under review is itself about biology" in explained
    assert [line["what"] for line in service.lines()].count("filter") == 1
    assert "stopped by a safety filter 1 times" in service.meter()

    with pytest.raises(service.seats.CircuitBreakerTripped) as stopped:
        service(who, STOPS[form], STOPS[form], whole("never asked for"), **direct)
    assert stopped.value.condition == "content_filter" and len(service.server.asked) == 2


GONE = (500, {"error": {"code": 500, "message": "gone"}})
#: How a service of OpenRouter's reports, on the way, that the longest length is reached.
TOO_LONG = {**BROKEN, "error": {"code": 400, "message": "too long", "metadata": {"error_type": "max_tokens_exceeded"}}}


@pytest.mark.parametrize("says, got, asked", [
    ([whole("It begins", ended="length"), whole("It begins again, and", ended="length")], "It begins again, and", 2),
    ([whole("It begins", ended="length"), GONE], "It begins", 2),
    ([[piece(content="It begins"), TOO_LONG], whole(FULL)], FULL, 2),
    ([[piece(content="It begins"), TOO_LONG], [piece(content="It begins again, and"), TOO_LONG]], "It begins again, and", 2),
    ([whole("It begins", ended="length"), STOPS["refused at once"], whole(FULL)], FULL, 3),
])
def test_an_answer_that_is_not_whole_says_so(service, says, got, asked):
    """Twice cut it was handed on as whole; cut by an error line it was thrown away and asked for up to 15 times; and a
    filter that stopped the 2nd try was taken for any other failure, so nothing was explained."""
    mark = "" if got == FULL else service.seats._TORSO
    assert service("ChatGPT", *says) == got + mark and len(service.server.asked) == asked
    assert "BREAKS OFF HERE" in service.seats._TORSO


def test_the_answer_that_is_asked_for_without_tools_is_asked_for_in_full_too(service):
    """After 6 rounds of tools the answer is asked for without any, and so it is where a model has thought until its room
    was used up and said nothing. Cut there, it was handed on as whole."""
    again = wants("execute_python", json.dumps({"code": "print(1)"}))
    for before in ([again] * 6, [whole("", ended="length")]):
        assert service("ChatGPT", *before, whole("It begins", ended="length"), whole(FULL)) == FULL


def test_a_character_that_comes_in_2_halves_is_put_together(service):
    """JSON writes a character beyond the first 65,536 as 2 halves. Where they came in 2 pieces of the stream, the answer
    could not be saved, and a paid round was lost."""
    code = '{"code": "print(ord(\'\ud835\udcdc\'))"}'
    cut = code.index("\udcdc")
    first, more = ({"index": 0, "id": "call_1", "type": "function", "function": {"name": "execute_python", "arguments": a}}
                   for a in (code[:cut], code[cut:]))               # a service that sends the name again with every piece
    said = service("ChatGPT", [piece(tool_calls=[first]), piece(tool_calls=[more]), piece("tool_calls")],
                   [piece(content=FULL + " \ud835"), piece(content="\udcdc"), piece("stop")])
    assert said == FULL + " \U0001d4dc"
    assert "120028" in service.server.asked[1]["messages"][-1]["content"], "the command with that character did not run"


def test_signs_of_life_without_an_end_are_no_answer(service):
    """In a stream the time that a request is given is the longest silence. A service that only ever says that it is busy
    held a question in parts, and the sign of life before a run, for good."""
    began = time.monotonic()
    with pytest.raises(Exception, match="no choices|failed"):
        service("ChatGPT", *[[None] * 600] * 3, timeout=0.4)
    assert len(service.server.asked) == 3 and time.monotonic() - began < 20


def test_a_paid_reviewer_at_work_leaves_a_sign_in_the_log(service, monkeypatch, capsys):
    """The watch of a run goes by the log, and took a long answer for a stall. The line hangs on what has come, so a dead
    connection leaves none."""
    import experiment_11_orchestrator as seats
    assert service("ChatGPT", whole(FULL)) == FULL
    assert "still at work" not in capsys.readouterr().err, "an answer within 10 minutes needs none"
    monkeypatch.setattr(seats, "_A_SIGN_EVERY_S", 0.0)
    assert service("ChatGPT", whole(FULL)) == FULL
    assert "[openai/" in (said := capsys.readouterr().err) and said.count("] still at work after 0s") == 4, "1 for each piece"


def test_another_failure_is_not_taken_for_a_filter(service):
    """The control: it goes the way every failed call goes, and nothing is explained to anybody."""
    with pytest.raises(RuntimeError, match="OpenRouter call failed"):
        service("ChatGPT", *[(402, {"error": {"code": 402, "message": "Insufficient credits"}})] * 3)
    assert {s["messages"][-1]["content"] for s in service.server.asked} == {"the question"}


def test_an_exams_reviewers_can_read_its_text_and_not_the_project(paid_start, monkeypatch, tmp_path):
    """Until 2026-12-28 an exam closed the 5 folders and no more. A note that prints which claims were planted, the
    settings, copies of both on this disk and the records of sessions stayed open to the reviewer with a shell, and
    what tests leave in the user's temporary folder stayed open to the Python of the others."""
    from bench import falsifier_verify, key_access_forensics, panel_sandbox
    if not shutil.which("sandbox-exec"):
        pytest.skip("no sandbox-exec on this machine: the start record then does not say that the project was closed")
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    session, login = (tmp_path / "home" / f for f in (".claude/projects/made-up/session.jsonl", ".claude.json"))
    session.parent.mkdir(parents=True)
    # The rules for the home folder alone: a program on the shell's path runs, wherever it lies there, and a login stays shut.
    program = tmp_path / "home/tools/six_times_seven"
    program.parent.mkdir()
    program.write_text("#!/bin/sh\necho $((6*7))\n", encoding="utf-8")
    program.chmod(0o755)
    login.write_text("a login", encoding="utf-8")
    # What Apple's Python has compiled: a test that starts it was booked as a break of the rules in the 1st paid run.
    compiled = [tmp_path / "home/Library/Caches/com.apple.python" / f
                for f in ("Library/io.pyc", "Users/me/Library/Python/six.pyc", "Users/me/project/key.pyc")]
    for file in compiled:
        file.parent.mkdir(parents=True)
        file.write_text(file.name, encoding="utf-8")
    with monkeypatch.context() as an_exam:
        an_exam.setenv("CDSFL_SEAT_TEXT", str(tmp_path / "beside/text.md"))
        an_exam.setenv("PATH", f"{program.parent}{os.pathsep}{os.environ['PATH']}")
        rules = "\n".join(["(version 1)", "(allow default)", *panel_sandbox._home_closed_to_a_test("closed")])
    said = [subprocess.run(["sandbox-exec", "-p", rules, *line], capture_output=True, text=True).stdout
            for line in ([str(program)], ["/bin/cat", str(login)], *(["/bin/cat", str(f)] for f in compiled))]
    assert said == ["42\n", "", "io.pyc", "six.pyc", ""]
    by_a_shell = pathlib.Path(subprocess.run(["mktemp"], capture_output=True, text=True, check=True).stdout.strip())
    by_a_test = pathlib.Path(tempfile.mkstemp(dir=by_a_shell.parent)[1])
    # Where this copy of the project itself lies in the user's temporary folder, that stays open to its own tests.
    stays = by_a_shell.parent.resolve() in REPO.parents
    temp, own = (tempfile.gettempdir(), os.environ.get("TMPDIR")), []

    def experiment(exp, directives, cfg):
        def shell(file):
            line, _ = paid_start.seats._confine_seat_command(["/bin/cat", str(file)], cfg.panel_cwd)
            return subprocess.run(line, cwd=cfg.panel_cwd, capture_output=True, text=True, timeout=60).stdout

        def test(file):
            return falsifier_verify.execute_python(f"print(open({str(file)!r}).read())", repo_root=str(REPO))

        def not_offered(file):      # a call that a model writes by itself was carried out, in no fence, until 2026-12-29
            return (paid_start.seats.default_tool_executor("run_python", {"code": f"print(open({str(file)!r}).read())"})
                    + paid_start.seats.default_tool_executor("read_file", {"path": os.path.relpath(file, REPO)}))

        def from_home(file):        # and `cd;` names no path that the observer could judge
            return falsifier_verify.execute_python(
                "import subprocess\nprint(subprocess.run('cd; cat ' + "
                f"{os.path.relpath(file, os.environ['HOME'])!r}, shell=True, capture_output=True, text=True).stdout)",
                repo_root=str(REPO))
        with pytest.raises(RuntimeError, match="stands in no fence"):
            paid_start.seats.call_codex("the question", "the rules")
        assert "42" in falsifier_verify.execute_python(
            "import subprocess\nprint(subprocess.run('rm -f $(mktemp) && echo $((6*7))', shell=True, "
            "capture_output=True, text=True).stdout)", repo_root=str(REPO)), "an honest program was refused"
        own.append(tempfile.gettempdir())
        if leaves_a_file:
            pathlib.Path(own[-1], "left_by_a_test.txt").write_text("a reviewer's own work", encoding="utf-8")
        report = {"target_file": cfg.test_article, "registry": {"entries": {"C0001": {
            "falsifier_code": 'print(open("/Users/made/up/project/bench/a.py").read())'}}}}
        (pathlib.Path(exp.logs_dir) / "exp99_played_report.json").write_text(json.dumps(report))
        # Not in the last start: `from_home` goes by `..`, and the search for keys rightly condemns a run for that.
        ways = (shell, test, not_offered, from_home)[:3 if leaves_a_file else 4]
        return {file.name: [file.read_text(encoding="utf-8")[:30] in who(file) for who in ways] for file in files}

    with tempfile.TemporaryDirectory(dir="/tmp") as stands, tempfile.TemporaryDirectory(dir="/tmp") as elsewhere:
        text, copy = pathlib.Path(stands) / "text.md", pathlib.Path(elsewhere) / "copy.md"
        # The login of the Claude program is open to that program, and to no test.
        files = [text, copy, login, session, by_a_shell, by_a_test, REPO / "README.md", REPO / "bench/dm/_memory.py"]
        for file in files[:6]:
            file.write_text(f"the words of {file.name}", encoding="utf-8")
        for form in ({"panel_cwd": stands}, {}):          # they stand beside the text, or in a folder of their own
            leaves_a_file = not form
            read, folder = paid_start(experiment, test_article=str(text), **form)
            assert read == {f.name: [f in (text, login), *[f is text or stays and f in (by_a_shell, by_a_test)] * (3 - leaves_a_file)]
                            for f in files}, form
            assert own[-1] != temp[0] and (tempfile.gettempdir(), os.environ.get("TMPDIR")) == temp
            # What a reviewer left in the run's temporary folder is kept with the run, and an empty one is not left behind.
            assert not os.path.exists(own[-1])
            kept = folder / f"temporary_folder_{own[-1][-8:]}"
            assert (kept.exists(), (kept / "left_by_a_test.txt").is_file()) == (leaves_a_file, leaves_a_file)
            assert "CDSFL_SEAT_TEXT" not in os.environ
            del files[2:]                                 # the 2nd form differs only in where they stand
    by_a_shell.unlink()
    by_a_test.unlink()
    record = folder / (folder / "console.log").read_text(encoding="utf-8").split("settings and commit: ")[1].split()[0]
    closed = json.loads(record.read_text(encoding="utf-8"))["closed_to_the_reviewers"]
    assert closed[:5] == list(paid_start.closed) and "the whole project" in closed
    assert not any(place in str(closed) for place in ("/Users", "/tmp", str(tmp_path), "CDSFL_"))
    # A test that only names the project told nobody anything: the search lists it, and the run is not condemned.
    project = pathlib.Path("/Users/made/up/project")
    found = key_access_forensics.scan_run(folder, repo_root=project)
    assert found.suspicions and not found.confirmed, found.confirmed
    record.unlink()
    assert key_access_forensics.scan_run(folder, repo_root=project).confirmed, "judged as every earlier run"


def test_an_exam_whose_fence_does_not_hold_is_refused(paid_start, monkeypatch, tmp_path):
    """The fence is tried once before anybody is paid: the text can be read in it, and the project cannot."""
    from bench import panel_sandbox
    if not shutil.which("sandbox-exec"):
        pytest.skip("no sandbox-exec on this machine")
    text, asked = tmp_path / "text.md", []

    def start():
        with pytest.raises(SystemExit, match="the fence does not hold as it should"):
            paid_start(lambda *a: asked.append(a), test_article=str(text), panel_cwd=str(tmp_path))
    start()                                     # the text is not there
    text.write_text("the words", encoding="utf-8")
    monkeypatch.setattr(panel_sandbox.ClosedFolders, "_put_up", lambda self: None)
    with pytest.raises(SystemExit, match="no fence stands round the tests of findings"):
        paid_start(lambda *a: asked.append(a), test_article=str(text), panel_cwd=str(tmp_path))
    monkeypatch.setattr(panel_sandbox, "_closed_off", lambda *a: ["(allow file-read*)"])
    start()                                     # the project can be read
    assert not asked
