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
import dataclasses
import importlib.util
import json
import os
import pathlib
import shutil
import subprocess
import sys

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
    "install_paid_tripwire": "refuses every paid call",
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


@pytest.fixture
def paid_start(runner, monkeypatch, tmp_path):
    """A paid start with a stand-in for the experiment, so nothing is asked and nothing is paid.
    `dispatch_experiment` is cut out of its file: importing `launcher_core` loads the paid keys."""
    import experiment_11_orchestrator as seats
    from bench import paid_start as start
    from bench.tools import run_simulated_experiment as simulated
    logs, watched = tmp_path / "logs", []
    logs.mkdir()
    monkeypatch.setattr(start, "LOGS", logs)
    monkeypatch.setattr(simulated, "_start_cy_watchdog", lambda *a: watched.append(a))
    monkeypatch.setattr(seats, "CLAUDE_CLI", "/bin/echo")
    source = (REPO / "bench" / "launcher_core.py").read_text(encoding="utf-8")
    cut = next(n for n in ast.parse(source).body if getattr(n, "name", "") == "dispatch_experiment")
    names = {"_refuse_on_validity": lambda: None}
    exec(compile(ast.Module([cut], []), "launcher_core.py", "exec"), names)

    def play(experiment, **settings):
        monkeypatch.setattr(runner, "run_experiment", experiment)
        exp = seats.load_default_config()
        cfg = runner.RunnerConfig(experiment_name="exp99_played", **settings)
        return names["dispatch_experiment"](exp, "the directives", cfg), pathlib.Path(exp.logs_dir)

    play.logs, play.watched, play.seats, play.closed = logs, watched, seats, start.CLOSED
    return play


def test_a_paid_start_has_what_the_simulated_runs_taught(paid_start, runner):
    from live_dispatch_policy import paid_tripwire_installed
    streams, blocked = (sys.stdout, sys.stderr), paid_tripwire_installed()

    def experiment(exp, directives, cfg):
        def seat(*command):
            line, fence = paid_start.seats._confine_seat_command(list(command), cfg.panel_cwd)
            r = subprocess.run(line, cwd=cfg.panel_cwd, capture_output=True, text=True, timeout=60)
            return fence, r.stdout + r.stderr
        def tool(closed):                 # the other 4 reviewers read through this, not behind the fence
            from bench import falsifier_verify
            return falsifier_verify.execute_python(
                f"import os; print('LISTED', len(os.listdir({str(REPO / closed)!r})))", repo_root=str(REPO))
        print("the experiment speaks")
        seat("/usr/bin/touch", "left_by_the_reviewer")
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
    assert paid_start.watched == [(folder, folder / "console.log")]
    said = (folder / "console.log").read_text(encoding="utf-8")
    assert "the experiment speaks" in said
    name = said.split("settings and commit: ")[1].split()[0]
    record = json.loads((folder / name).read_text(encoding="utf-8"))
    assert set(record["settings"]) == {f.name for f in dataclasses.fields(runner.RunnerConfig)}
    assert record["commit"] and record["fence"] and record["command"] == sys.argv
    assert isinstance(record["changed_files"], list) and record["closed_to_the_reviewers"] == list(paid_start.closed)
    assert record["claude_program"] == "--version", "the program that was asked for its version"
    # Nothing a reviewer leaves is thrown away, and nothing of the start outlives the run.
    kept = folder / f"reviewers_folder_{seen['worked_in'][-8:]}"
    assert (kept / "left_by_the_reviewer").is_file() and not os.path.exists(seen["worked_in"])
    assert "CDSFL_SEAT_UNSEEN" not in os.environ and (sys.stdout, sys.stderr) == streams
    assert paid_tripwire_installed() == blocked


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


def test_a_reviewer_who_cannot_be_fenced_is_refused(paid_start):
    if not shutil.which("sandbox-exec"):
        pytest.skip("no sandbox-exec on this machine, so no fence to refuse for")
    with pytest.raises(SystemExit, match="REFUSED: the reviewer with a shell cannot be fenced"):
        paid_start(lambda *a: pytest.fail("the experiment began"), panel_cwd=str(REPO / "bench"))
    paid_start.logs.rmdir()             # only an empty one can go: a refused start left no folder
