"""B20's missing seam: an invocation that is BOTH simulated and resumable.

THE DEFECT, measured 2026-11-04 and built 2026-11-08. The actuator resumes by
re-invoking its launch command with `--resume`, so the launch command must accept
it. `bench/reference_runner_v3.py` declares it on `run` and `bench/launch_exp39.py`
forwards it, but `bench/tools/run_simulated_experiment.py` declared it 0 times and
could not: the protection that stops a simulated run billing anything was a
`getaddrinfo` patch installed inside that file's `main()`, and an in-process
network block cannot survive the subprocess boundary a resume requires. So no
invocation was both simulated and resumable -- the resumable path dispatched for
real and cost money, which he has refused, and the free path could not be
resumed. 0 of 352 archived runs declare the arm, and that was a missing seam
rather than his deferral.

WHAT THESE TESTS HOLD, and they are the 2 the entry names: the wrapper REFUSES a
paid host, and it PROPAGATES exit 42 -- the HIL review pause the actuator
classifies on. Swallowing or remapping 42 would make the actuator blind to the
very state it exists to act on.

THE RUNNER IS STUBBED AND THAT IS DELIBERATE. Importing the real
`reference_runner_v3` costs the founder's machine, which has 8 GiB and is a fixed
resource. What the wrapper OWNS is the plumbing -- the tripwire, the argv, the
exit code -- and a stub exercises all 3. The integration claim it rests on is
asserted SEPARATELY and statically: the real runner's `main` takes no arguments
and its `run` subcommand declares both flags, read from the source by AST rather
than by importing it.
"""
from __future__ import annotations

import ast
import importlib.util
import json
import os
import pathlib
import re
import shutil
import signal
import socket
import subprocess
import sys
import time
import types

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
START = REPO / "scripts/launch_the_orchestrator_run_v2_2026-11-24.sh"
SANDBOXED = REPO / "bench/tools/run_simulated_experiment_sandboxed.sh"
SUPERVISOR = REPO / "bench/tools/cy_actuator_2026-11-03.py"
WRAPPER = REPO / "bench/tools/run_simulated_resumable_2026-11-08.py"
RSE = REPO / "bench/tools/run_simulated_experiment.py"
RUNNER = REPO / "bench/reference_runner_v3.py"


@pytest.fixture(autouse=True)
def _no_resolver_leak():
    """Snapshot and restore the resolver around EVERY test in this module.

    ★ ADDED AFTER THE MUTATION HARNESS FOUND A TEST-ORDER DEPENDENCY. Reversing
    the wrapper's restoration left the guard GREEN, because that reversal
    poisons every call in the class, so by the time the restoration test ran the
    resolver was ALREADY the patch and a comparison against the prior value
    could not tell. Isolation plus an absolute assertion, not one or the other.
    """
    before = socket.getaddrinfo
    try:
        yield
    finally:
        socket.getaddrinfo = before


@pytest.fixture
def wrapper(monkeypatch):
    """The wrapper, with the real runner replaced by a stub we can steer."""
    for p in (REPO / "bench", REPO / "bench/tools", REPO / "scripts"):
        monkeypatch.syspath_prepend(str(p))
    import suite_record
    monkeypatch.setattr(suite_record, "in_severed_copy", lambda: True)
    spec = importlib.util.spec_from_file_location("_rsr_under_test", WRAPPER)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_rsr_under_test"] = mod
    spec.loader.exec_module(mod)
    return mod


def _stub_runner(monkeypatch, outcome):
    """Install a fake `reference_runner_v3` whose `main()` yields `outcome`."""
    stub = types.ModuleType("reference_runner_v3")
    seen: dict = {}

    def main():
        seen["argv"] = list(sys.argv)
        if isinstance(outcome, BaseException):
            raise outcome
        return outcome

    stub.main = main
    monkeypatch.setitem(sys.modules, "reference_runner_v3", stub)
    return seen


class TestTheTripwireRefusesAPaidHost:
    def test_the_paid_host_list_is_not_empty(self, wrapper):
        """ANTI-VACUITY. An empty list would make every refusal test pass by
        refusing nothing."""
        import live_dispatch_policy as pol
        assert pol.PAID_HOSTS, "the canonical paid-host list is empty"

    def test_every_vendor_the_panel_can_call_is_on_it(self):
        import re
        import live_dispatch_policy as pol
        code = (REPO / "bench/experiment_11_orchestrator.py").read_text(encoding="utf-8")
        called = set(re.findall(r"https?://([a-z0-9.-]+)", code))
        assert len(called) >= 4 and called <= pol.PAID_HOSTS, called - pol.PAID_HOSTS

    def test_a_paid_host_is_refused_once_installed(self, wrapper):
        import live_dispatch_policy as pol
        import run_simulated_experiment as rse
        original = socket.getaddrinfo
        try:
            rse.install_paid_tripwire()
            host = sorted(pol.PAID_HOSTS)[0]
            with pytest.raises(RuntimeError, match="PAID DISPATCH"):
                socket.getaddrinfo(host, 443)
        finally:
            socket.getaddrinfo = original

    def test_a_subdomain_of_a_paid_host_is_refused(self, wrapper):
        import live_dispatch_policy as pol
        import run_simulated_experiment as rse
        original = socket.getaddrinfo
        try:
            rse.install_paid_tripwire()
            host = "sub." + sorted(pol.PAID_HOSTS)[0]
            with pytest.raises(RuntimeError, match="PAID DISPATCH"):
                socket.getaddrinfo(host, 443)
        finally:
            socket.getaddrinfo = original

    def test_an_unpaid_host_is_not_refused(self, wrapper):
        """NEGATIVE CONTROL. Without this the tripwire could refuse everything
        and every test above would still pass."""
        import run_simulated_experiment as rse
        original = socket.getaddrinfo
        try:
            rse.install_paid_tripwire()
            calls: list = []
            # The patch delegates to the ORIGINAL for a host it allows, so
            # intercepting the original proves delegation without a network call.
            socket.getaddrinfo._cdsfl_original = lambda *a, **k: calls.append(a)
            socket.getaddrinfo("localhost", 80)
        except RuntimeError as exc:                            # pragma: no cover
            pytest.fail(f"an unpaid host was refused: {exc}")
        finally:
            socket.getaddrinfo = original

    def test_the_outermost_install_returns_the_original(self, wrapper):
        """The 1st caller holds the real resolver, so its restore genuinely
        uninstalls. Chaining 2 patches would make the error name the wrong
        layer and would break restoration."""
        import run_simulated_experiment as rse
        original = socket.getaddrinfo
        try:
            first = rse.install_paid_tripwire()
            assert first is original
            assert socket.getaddrinfo is not original, "it must actually patch"
        finally:
            socket.getaddrinfo = original

    def test_a_NESTED_install_returns_the_patch_not_the_original(self, wrapper):
        """★ CHANGED 2026-11-22, AND THE OLD ASSERTION PINNED A BILLING HOLE.

        This read `assert second is original`. That is exactly what made 2
        nested frames dangerous: each does
        `orig = install(); try: ... finally: getaddrinfo = orig`, so the INNER
        finally wrote the REAL resolver back while the OUTER frame was still
        running, leaving every later paid dispatch unguarded on a run the
        founder has refused to pay for.

        Returning the PATCH makes that inner restore a no-op. No depth counter
        is needed: the returned value IS the token for whichever frame holds it.
        """
        import run_simulated_experiment as rse
        original = socket.getaddrinfo
        try:
            first = rse.install_paid_tripwire()
            patched = socket.getaddrinfo
            second = rse.install_paid_tripwire()
            assert first is original, "the outermost caller still gets the real one"
            assert second is patched, (
                "a nested install must hand back the PATCH, so restoring it "
                "leaves the guard in place")
            assert second is not original
        finally:
            socket.getaddrinfo = original

    def test_a_nested_restore_leaves_the_guard_INSTALLED(self, wrapper):
        """★ THE HOLE ITSELF, DRIVEN. 2 frames, inner restores, and a paid host
        must STILL be refused while the outer frame is in flight. This is the
        property the whole change exists for, and it is executed rather than
        argued."""
        import live_dispatch_policy as pol
        import run_simulated_experiment as rse
        original = socket.getaddrinfo
        host = sorted(pol.PAID_HOSTS)[0]
        try:
            outer = rse.install_paid_tripwire()          # frame 1
            inner = rse.install_paid_tripwire()          # frame 2
            socket.getaddrinfo = inner                   # frame 2 "restores"
            with pytest.raises(RuntimeError, match="PAID DISPATCH"):
                socket.getaddrinfo(host, 443)            # frame 1 still running
            socket.getaddrinfo = outer                   # frame 1 restores
            assert socket.getaddrinfo is original, (
                "the outermost restore must genuinely uninstall")
        finally:
            socket.getaddrinfo = original

    def test_there_is_ONE_installer(self):
        """The patch must not exist twice: a billing guard that exists twice can
        be repaired once. Asserted on the parsed module, not on its text."""
        policy = REPO / "bench" / "live_dispatch_policy.py"
        defs = [path.name for path in (RSE, policy)
                for n in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
                if isinstance(n, ast.FunctionDef) and n.name == "_no_paid"]
        assert defs == [policy.name], f"`_no_paid` is defined in {defs}"
        for path in (RSE, policy):
            top = [n.name for n in ast.parse(path.read_text(encoding="utf-8")).body
                   if isinstance(n, ast.FunctionDef)
                   and n.name == "install_paid_tripwire"]
            assert top == ["install_paid_tripwire"], (
                f"{path.name}: the installer is not a module-level function, so a "
                f"second caller cannot reach it")


class TestTheBlockReachesTheProcessThatMakesTheCall:
    """★ 2026-12-23. EVERY TEST ABOVE ASKED THE PARENT; THE CALL IS MADE IN A CHILD.

    `runner_core.dispatch_to_model` hands each call to a new process. On macOS that
    process starts fresh, so the patched resolver was present in the parent and ABSENT
    where it mattered: a run announcing itself as simulated would have reached the paid
    vendors with the keys the runner loads from `.env`. 3 panel rounds had hardened the
    probe on the parent's resolver.

    These drive the REAL call path through its REAL child. They hold no key, so when the
    block is missing the call dies on the missing key: 0 network traffic either way.
    """

    ROUTES = ("openrouter", "deepseek", "google", "codex_exec")

    @pytest.fixture
    def call(self, monkeypatch, tmp_path):
        for d in (REPO / "bench" / "tools", REPO / "bench", REPO):
            monkeypatch.syspath_prepend(str(d))
        import os
        for k in list(os.environ):
            if k.upper().endswith("_API_KEY"):
                monkeypatch.delenv(k)
        monkeypatch.setenv("PATH", str(tmp_path))          # 0 command-line tools
        import runner_core as RC

        def _call(api):
            seat = RC.ModelConfig(label="PROBE", model_id="probe/none", api=api,
                                  role="participant", system_prompt_path="",
                                  timeout=20, max_retries=1)
            return RC.dispatch_to_model(seat, "probe", "", wall_clock_limit=60,
                                        enable_tools=False)
        return _call

    @pytest.mark.parametrize("api", ROUTES)
    def test_the_child_refuses_when_its_parent_does(self, call, api):
        import run_simulated_experiment as rse
        rse.install_paid_tripwire()                        # the fixture restores it
        with pytest.raises(RuntimeError, match="PAID DISPATCH"):
            call(api)

    def test_the_child_does_NOT_refuse_when_its_parent_does_not(self, call):
        """NEGATIVE CONTROL. A block that is always on would pass the test above and
        would also stop every authorised paid run."""
        with pytest.raises(RuntimeError) as err:
            call("openrouter")
        assert "PAID DISPATCH" not in str(err.value)
        assert "API_KEY not set" in str(err.value)

    def test_the_worker_blocks_its_OWN_resolver_too(self, monkeypatch):
        """`dispatch` refuses the named routes; the resolver stops anything else the
        child might reach. So the worker must install it, not only read a flag."""
        monkeypatch.syspath_prepend(str(REPO / "bench"))
        import live_dispatch_policy as pol
        import runner_core as RC
        assert not pol.paid_tripwire_installed()
        got: list = []
        box = types.SimpleNamespace(put=got.append)
        seat = RC.ModelConfig(label="PROBE", model_id="probe/none", api="deepseek",
                              role="participant", system_prompt_path="",
                              timeout=20, max_retries=1)
        RC._dispatch_worker(seat, "probe", "", box, False, True)
        assert pol.paid_tripwire_installed()
        assert got and got[0][0] == "error" and "PAID DISPATCH" in str(got[0][1])
        with pytest.raises(RuntimeError, match="PAID DISPATCH"):
            socket.getaddrinfo(sorted(pol.PAID_HOSTS)[0], 443)


class TestExitFortyTwoIsPropagated:
    def test_a_returned_42_is_propagated(self, wrapper, monkeypatch):
        _stub_runner(monkeypatch, 42)
        assert wrapper.main(["--config", "cfg.json"]) == 42

    def test_a_raised_42_is_propagated(self, wrapper, monkeypatch):
        """`main()` may return OR raise; 42 must survive both paths."""
        _stub_runner(monkeypatch, SystemExit(42))
        assert wrapper.main(["--config", "cfg.json"]) == 42

    def test_a_zero_stays_zero_and_none_becomes_zero(self, wrapper, monkeypatch):
        _stub_runner(monkeypatch, 0)
        assert wrapper.main(["--config", "cfg.json"]) == 0
        _stub_runner(monkeypatch, None)
        assert wrapper.main(["--config", "cfg.json"]) == 0

    def test_a_failure_is_not_turned_into_a_pause(self, wrapper, monkeypatch):
        """NEGATIVE CONTROL: only 42 means paused. A wrapper that mapped every
        non-zero to 42 would have the actuator resume a genuinely failed run."""
        _stub_runner(monkeypatch, 1)
        assert wrapper.main(["--config", "cfg.json"]) == 1

    def test_the_resolver_is_restored_afterwards(self, wrapper, monkeypatch):
        """ASSERTED ABSOLUTELY, not against the prior value.

        ★ THE RELATIVE FORM WAS VACUOUS and the mutation harness proved it:
        reversing the wrapper's restoration left this GREEN, because the
        reversal poisons every earlier call in the class, so `before` was
        already the patch. Asking whether a tripwire SURVIVES cannot be masked
        that way, whatever ran first.
        """
        _stub_runner(monkeypatch, 0)
        wrapper.main(["--config", "cfg.json"])
        assert not getattr(socket.getaddrinfo, "_cdsfl_paid_tripwire", False), (
            "the wrapper left the patched resolver installed")

    def test_the_tripwire_is_actually_installed_during_the_call(self, wrapper,
                                                                monkeypatch):
        """ANTI-VACUITY FOR THE TEST ABOVE. If the tripwire were never installed
        at all, "no tripwire afterwards" would pass for the wrong reason."""
        seen: dict = {}
        stub = types.ModuleType("reference_runner_v3")

        def main():
            seen["patched"] = getattr(socket.getaddrinfo,
                                      "_cdsfl_paid_tripwire", False)
            return 0

        stub.main = main
        monkeypatch.setitem(sys.modules, "reference_runner_v3", stub)
        wrapper.main(["--config", "cfg.json"])
        assert seen.get("patched") is True, (
            "the tripwire was NOT installed while the runner ran, so a "
            "simulated run could dispatch for real")


class TestTheArgvItHandsTheRunner:
    def test_the_pause_flag_is_on_by_default(self, wrapper):
        """`--hil-review` is what CREATES the pause the actuator waits for, so a
        wrapper omitting it would be resumable with nothing to resume from."""
        assert "--hil-review" in wrapper.build_argv("cfg.json")

    def test_resume_is_appended_only_when_asked(self, wrapper):
        assert "--resume" not in wrapper.build_argv("cfg.json")
        assert "--resume" in wrapper.build_argv("cfg.json", resume=True)

    def test_the_runner_really_receives_it(self, wrapper, monkeypatch):
        seen = _stub_runner(monkeypatch, 42)
        wrapper.main(["--config", "cfg.json", "--resume"])
        assert seen["argv"][1:] == ["run", "--config", "cfg.json",
                                    "--hil-review", "--resume"]

    def test_sys_argv_is_restored(self, wrapper, monkeypatch):
        _stub_runner(monkeypatch, 0)
        before = sys.argv[:]
        wrapper.main(["--config", "cfg.json"])
        assert sys.argv == before


class TestTheIntegrationClaimItRestsOn:
    """Asserted STATICALLY, because importing the real runner costs the
    founder's machine and what is claimed is a signature, not a behaviour."""

    def test_the_runners_main_takes_no_arguments(self):
        tree = ast.parse(RUNNER.read_text(encoding="utf-8"))
        mains = [n for n in tree.body
                 if isinstance(n, ast.FunctionDef) and n.name == "main"]
        assert len(mains) == 1, f"{len(mains)} module-level `main` in the runner"
        args = mains[0].args
        assert not args.args and not args.posonlyargs, (
            "the runner's `main` now takes arguments, so letting argparse read "
            "`sys.argv` is no longer how it is driven")

    def test_the_run_subcommand_declares_both_flags(self):
        src = RUNNER.read_text(encoding="utf-8")
        assert '"--resume"' in src, "the runner no longer declares --resume"
        assert '"--hil-review"' in src, "the runner no longer declares --hil-review"

    def test_the_wrapper_refuses_outside_a_sandbox_copy(self, wrapper, monkeypatch,
                                                        capsys):
        """The launcher resumes by itself since 2026-12-23. The wrapper installs no
        stand-in seats and no containment, so it is kept for use inside a copy only."""
        import suite_record
        monkeypatch.setattr(suite_record, "in_severed_copy", lambda: False)
        seen = _stub_runner(monkeypatch, 0)
        assert wrapper.main(["--config", "cfg.json"]) == 1
        assert seen == {}, "the runner was reached from the live repository"
        assert START.name in capsys.readouterr().err


#: Drives the real launcher in a fresh interpreter, because it refuses to go on once
#: another test has imported `immune_agents`. It stops where the seats would be installed.
LAUNCHES = '''
import importlib.util, json, os, pathlib, sys
REPO, TMP, *PROPOSALS = map(pathlib.Path, sys.argv[1:])
sys.path.insert(0, str(REPO / "scripts"))
import suite_record
spec = importlib.util.spec_from_file_location(
    "_rse", REPO / "bench/tools" / "run_simulated_experiment.py")
m = importlib.util.module_from_spec(spec); sys.modules["_rse"] = m
spec.loader.exec_module(m)

class Stop(Exception):
    pass
def stop(*a, **k):
    raise Stop
seen, watched = {}, []
class Config(m.R.RunnerConfig):
    def __init__(self, **kw):
        super().__init__(**kw)
        seen["cfg"] = self
m.R.RunnerConfig = Config
m.SHIM.install = stop
m.install_paid_tripwire = lambda: None
m._start_cy_watchdog = lambda logs, console: watched.append(str(logs))

def launch(answer, *argv):
    suite_record.validity_refusal = lambda: answer
    sys.argv = ["x", *argv]
    try:
        return m.main()
    except Stop:
        return "WENT ON"

chosen = {"test_article": "bench/dm/_memory.py", "models": ["Codex", "CC2"],
          "max_rounds": 4, "wall_clock_cap_s": 1800, "test_cmd": "true",
          "experiment_name": "chosen", "burst_mode": "off"}
paused = TMP / "paused"; paused.mkdir(); (paused / "checkpoint.json").write_text("{}")
m.REPAIR_CHECK_LIMIT_S = 0.2    # the whole folder must not even be started
out = {
    "whole suite as the check": launch(
        None, "--logs-dir", str(TMP / "slow"), "--settings",
        '{"test_cmd": "python3 -m pytest bench/tests/ -q --tb=line"}'),
    "too slow a check": launch(
        None, "--logs-dir", str(TMP / "late"), "--settings", '{"test_cmd": "sleep 9"}'),
}
m.REPAIR_CHECK_LIMIT_S = 120
out.update({
    "refused": launch("NOT ALLOWED", "--logs-dir", str(TMP / "refused")),
    "nothing to resume": launch(None, "--logs-dir", str(TMP / "empty"), "--resume"),
    "unknown setting": launch(None, "--logs-dir", str(TMP / "unknown"),
                              "--settings", '{"max_round": 4}'),
    "red before any repair": launch(
        None, "--logs-dir", str(TMP / "red"), "--settings",
        json.dumps({"test_cmd": f"{sys.executable} -m pytest -q {TMP.parent / 'red_check.py'}"})),
    "left behind": sorted(p.name for p in TMP.iterdir()),
    "watched so far": list(watched),
    "went on": launch(None, "--logs-dir", str(paused), "--resume",
                      "--settings", json.dumps(chosen)),
})
cfg = seen["cfg"]
out["keys"] = [n for n in os.environ if "MADE_UP" in n]
out["watched"] = watched
out["cfg"] = {k: getattr(cfg, k) for k in [*chosen, "resume", "extension_cap"]}
for p in PROPOSALS:     # settings it refuses give 2, the start check after them 1
    s = {k: v for k, v in json.loads(p.read_text()).items() if not k.startswith("_")}
    out[p.stem] = launch("NOT ALLOWED", "--logs-dir", str(TMP / "x"), "--settings", json.dumps(s))
print("RESULT " + json.dumps(out))
'''


#: The settings he will be shown when the target is chosen, each written by a reviewer.
PROPOSALS = sorted((REPO / "experimental_notes/data").glob("b20_settings_proposal_*.json"))


@pytest.fixture(scope="module")
def launched(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("launches")
    driver = tmp / "driver.py"
    driver.write_text(LAUNCHES)
    (tmp / "red_check.py").write_text("def test_fine(): pass\ndef test_red(): assert 0\n")
    runs = tmp / "runs"
    runs.mkdir()
    r = subprocess.run([sys.executable, str(driver), str(REPO), str(runs), *PROPOSALS],
                       capture_output=True, text=True, timeout=300,
                       env={**os.environ, "MADE_UP_API_KEY": "x", "MADE_UP": "stays"})
    result = [ln for ln in r.stdout.splitlines() if ln.startswith("RESULT ")]
    assert result, f"no result\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}"
    return {"runs": runs, "said": r.stdout, **json.loads(result[-1][len("RESULT "):])}


class TestTheLauncherIsAskedCorrectlyAndDoesAsItIsTold:
    def test_a_refused_start_leaves_nothing(self, launched):
        """Run folders are counted by name as evidence that a run happened."""
        assert launched["refused"] == 1
        assert launched["left behind"] == ["paused"] and launched["watched so far"] == []

    def test_a_resume_with_no_checkpoint_is_refused(self, launched):
        assert launched["nothing to resume"] == 2

    def test_a_setting_the_runner_does_not_have_is_refused(self, launched):
        assert launched["unknown setting"] == 2

    def test_a_repair_check_that_can_never_finish_is_refused(self, launched):
        assert launched["whole suite as the check"] == 2
        assert "UNSCOPED_SUITE_CANNOT_FIT" in launched["said"]

    def test_a_repair_check_that_fails_without_a_repair_is_refused(self, launched):
        """It would be held against every repair. The command below, "true", passes."""
        assert launched["red before any repair"] == launched["too slow a check"] == 2
        assert "fails before any repair: " in launched["said"]
        assert "red_check.py::test_red" in launched["said"]
        assert "test_fine" not in launched["said"]
        assert "longer than the 0.2 s" in launched["said"]

    def test_it_carries_on_in_the_folder_it_was_given(self, launched):
        assert launched["went on"] == "WENT ON"
        assert launched["watched"] == [str(launched["runs"] / "paused")]
        assert launched["cfg"]["resume"] is True

    def test_a_simulated_run_holds_no_key(self, launched):
        assert launched["keys"] == ["MADE_UP"]

    def test_the_chosen_settings_reach_the_runner(self, launched):
        cfg = launched["cfg"]
        assert cfg["models"] == ["Codex-SIM", "CC2-SIM"], "a stand-in under a real name"
        assert {k: cfg[k] for k in ("test_article", "max_rounds", "wall_clock_cap_s",
                                    "test_cmd", "experiment_name", "burst_mode")} == {
            "test_article": "bench/dm/_memory.py", "max_rounds": 4,
            "wall_clock_cap_s": 1800, "test_cmd": "true",
            "experiment_name": "chosen", "burst_mode": "off"}
        assert cfg["extension_cap"] == 4

    @pytest.mark.parametrize("proposal", PROPOSALS, ids=lambda p: p.stem)
    def test_a_proposal_he_will_be_shown_is_accepted(self, launched, project, proposal):
        """The 1st proposal of all named the whole suite as its check on a repair, and a
        run started from it would have ended in its first seconds."""
        settings = json.loads(proposal.read_text())
        project.choose(**settings)
        r = project.run(START, FAKE_REFUSAL="NOT ALLOWED")   # asked after the settings are read
        assert "NOT ALLOWED" in r.stderr, r.stderr
        assert launched[proposal.stem] == 1
        tests = {t.split("::")[0] for t in settings["test_cmd"].split() if "bench/tests/" in t}
        assert tests and [t for t in tests if not (REPO / t).is_file()] == []


#: Stands in for the launcher: it writes down how it was called, leaves a checkpoint and
#: the pulse of a watch that saw it end, and exits as the test asks.
FAKE_LAUNCHER = '''
import json, os, pathlib, sys, time
a = sys.argv[1:]
folder = pathlib.Path(a[a.index("--logs-dir") + 1] if "--logs-dir" in a
                      else "bench/logs/plain_run")
folder.mkdir(parents=True, exist_ok=True)
with open(folder / "calls.jsonl", "a") as fh:
    print(json.dumps({
        "argv": a, "cwd": os.path.realpath("."), "history": os.path.exists(".git"),
        "worked_in": os.path.exists("worked_in"),
        "declared": os.path.realpath(os.environ["CDSFL_SANDBOX_ROOT"]),
        "copied_from": os.path.realpath(os.environ["CDSFL_ORIGINAL_ROOT"]),
        "archive": os.path.exists("experimental_notes") or os.path.exists("bench/logs/old"),
        "release": pathlib.Path(".cdsfl_tmp/start_release.txt").read_text()}), file=fh)
pathlib.Path("worked_in").touch()
(folder / "checkpoint.json").write_text("{}")
(folder / "cy_pulse.json").write_text(json.dumps(
    {"pid": os.getpid(), "ended": True, "written_at": time.time()}))
time.sleep(float(os.environ.get("FAKE_SLEEP", "0")))
sys.exit(int(os.environ.get("FAKE_EXIT", "0")))
'''


#: Stands in for the orchestrator. It lets the run go on as often as the test asks; after that the
#: human ends the matter, so that a leg that is over returns.
FAKE_ORCHESTRATOR = '''
import json, os, pathlib
def own(folder):
    home = pathlib.Path(folder) / "orchestrator"
    home.mkdir(parents=True, exist_ok=True)
    return home
def rows(folder, name):
    f = own(folder) / f"{name}.jsonl"
    return [json.loads(x) for x in f.read_text().splitlines()] if f.exists() else []
def add(folder, name, row):
    with (own(folder) / f"{name}.jsonl").open("a") as fh:
        print(json.dumps(row), file=fh)
    return row
def started(pid):
    return "then"
def ask(folder, settings, model, happened, meaning, keep_off):
    n = len(rows(folder, "decisions")) + 1
    goes_on = n <= int(os.environ.get("FAKE_GOES_ON", "0"))
    if not goes_on:
        add(folder, "hil", {"kind": "stop"})
    return add(folder, "decisions", {
        "turn": n, "decision": "GO ON" if goes_on else "HOLD", "why": "", "for_the_hil": "",
        "failure": "", "seconds": 0, "commands_it_ran": 0, "model": model, "settings": settings,
        "keep_off": keep_off})
'''


class Project:
    """A tiny repository with the real shell scripts and the real supervisor in it."""

    def __init__(self, tmp_path):
        self.root, self.tmp = tmp_path / "project", tmp_path / "tmp"
        self.tmp.mkdir()
        for src in (START, SANDBOXED, SUPERVISOR):
            dst = self.root / src.relative_to(REPO)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        self.write({
            RSE.relative_to(REPO): FAKE_LAUNCHER,
            "bench/tools/orchestrator_sim.py": FAKE_ORCHESTRATOR,
            "scripts/suite_record.py":
                "import os, sys\n"
                "assert sys.argv[1:] == ['may-start']\n"
                "if os.environ.get('FAKE_REFUSAL'): sys.exit(os.environ['FAKE_REFUSAL'])\n"
                "print('ALLOWED')\n",
            "scripts/cy_watchdog_2026-10-02.py": "import sys; print(sys.argv[1:])",
            "experimental_notes/CDSFL_MASTER_TASK_LIST.md": "the root's marker\n",
            "bench/logs/old/report.json": "an earlier run's answers\n",
            ".gitignore": "bench/logs/\n.cdsfl_tmp/\n__pycache__/\n",
        })
        self.git("init", "-q")
        self.git("add", "-f", "bench/logs/old/report.json")
        self.commit()

    def write(self, files):
        for name, text in files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
                       cwd=self.root, check=True, capture_output=True)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "x")

    def choose(self, **settings):
        self.write({"experimental_notes/data/b20_run_settings.json": json.dumps(settings)})
        self.commit()

    def run(self, script, *args, **env):
        return subprocess.run(
            ["bash", str(self.root / script.relative_to(REPO)), *args], cwd=self.root,
            capture_output=True, text=True, timeout=60,
            env={**os.environ, "TMPDIR": str(self.tmp), "CDSFL_RUN_FOLDER": "",
                 "CDSFL_REPO": "", **env})

    def runs(self):
        """What the runs left in the real repository, beside the archive."""
        return sorted(p for p in (self.root / "bench/logs").iterdir() if p.name != "old")


def _rows(path):
    return [json.loads(ln) for ln in path.read_text().splitlines()]


@pytest.fixture
def project(tmp_path):
    return Project(tmp_path)


class TestARunStartsOnlyInAThrowawayCopy:
    def test_a_refused_start_makes_no_copy(self, project):
        r = project.run(SANDBOXED, FAKE_REFUSAL="NOT ALLOWED")
        assert r.returncode == 1 and "NOT ALLOWED" in r.stderr
        assert project.runs() == [] and list(project.tmp.iterdir()) == []

    def test_it_runs_in_the_copy_and_the_result_comes_back(self, project):
        r = project.run(SANDBOXED, "--target", "a file.py")
        assert r.returncode == 0, r.stderr
        folder, = project.runs()
        call, = _rows(folder / "calls.jsonl")
        assert call["argv"] == ["--target", "a file.py"]
        assert call["cwd"] == call["declared"]
        assert call["copied_from"] == os.path.realpath(project.root)
        assert call["cwd"].startswith(os.path.realpath(project.tmp))
        assert not call["history"] and not call["archive"]
        assert call["release"].strip() == "ALLOWED"
        assert list(project.tmp.iterdir()) == [], "the copy was left behind"

    def test_a_commit_does_not_change_the_answer(self):
        """Inside a commit git names its index to every program it starts. The test
        above went red there and nowhere else, until conftest put that right."""
        above = f"{__file__}::{type(self).__name__}::test_it_runs_in_the_copy_and_the_result_comes_back"
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", above],
                           cwd=REPO, capture_output=True, text=True, timeout=120,
                           env={**os.environ, "GIT_INDEX_FILE": ".git/index", "GIT_PREFIX": ""})
        assert r.returncode == 0, r.stdout[-2000:]

    def test_a_paused_run_is_recorded_and_carries_on_in_a_new_copy(self, project):
        for leg in (1, 2):
            r = project.run(SANDBOXED, CDSFL_RUN_FOLDER="bench/logs/r", FAKE_EXIT="42")
            assert r.returncode == 42, f"leg {leg}: {r.stderr}"
        folder, = project.runs()
        first, second = _rows(folder / "calls.jsonl")
        assert first["argv"] == ["--logs-dir", "bench/logs/r"]
        assert second["argv"] == ["--logs-dir", "bench/logs/r", "--resume"]
        #: a finding's stored test names the place, so it stays the same; the copy is a new one
        assert first["cwd"] == second["cwd"] and not second["worked_in"]
        assert len(list(project.tmp.glob("*.earlier/run/worked_in"))) == 1, "no longer there"
        decisions = _rows(folder / "actuator_decisions.jsonl")
        assert [(d["decision"], d["acted"]) for d in decisions] == [("RESUME", False)] * 2

    def test_every_start_says_which_commit_it_ran_on(self, project):
        """A run that was stopped for a repair is carried on by other code than judged its first
        rounds, and neither its folder nor its report said which code judged which."""
        def start():
            r = project.run(SANDBOXED, CDSFL_RUN_FOLDER="bench/logs/r", FAKE_EXIT="42")
            assert r.returncode == 42, r.stderr
            return subprocess.run(["git", "rev-parse", "HEAD"], cwd=project.root,
                                  capture_output=True, text=True).stdout.strip()
        first = start()
        folder, = project.runs()
        (folder / "round_00.json").write_text("{}")
        project.write({"bench/the_repair.py": "x = 1\n"})
        project.commit()
        second = start()
        assert first != second and [(leg["commit"], leg["rounds_before"]) for leg in
                                    _rows(folder / "legs.jsonl")] == [(first, 0), (second, 1)]

    def test_a_run_cut_off_while_its_copy_is_made_can_be_started_again(self, project):
        """git still remembers the place, and nothing stands there any more."""
        project.git("worktree", "add", "--detach", str(project.tmp / "cdsfl_sim.r/repo"))
        r = project.run(SANDBOXED, CDSFL_RUN_FOLDER="bench/logs/r")
        assert r.returncode == 0, r.stderr

    def test_the_orchestrator_carries_a_paused_run_on_in_the_same_copy(self, project):
        r = project.run(SANDBOXED, "--settings", '{"pattern": "cdsfl"}', FAKE_EXIT="42",
                        CDSFL_RUN_FOLDER="bench/logs/r", FAKE_GOES_ON="2")
        assert r.returncode == 42, r.stderr
        folder, = project.runs()
        calls = _rows(folder / "calls.jsonl")
        assert [c["argv"].count("--resume") for c in calls] == [0, 1, 1]
        assert [c["worked_in"] for c in calls] == [False, True, True]
        for turn in _rows(folder / "orchestrator/decisions.jsonl"):
            assert (turn["model"], turn["settings"]) == ("fable", {"pattern": "cdsfl"})
            assert [os.path.realpath(p) for p in turn["keep_off"]] == [os.path.realpath(project.root)]

    @pytest.mark.parametrize("name, says", [
        ("no target", "no target has been chosen"),
        ("no test command", "does not say test_cmd"),
        ("nothing to tell him at a pause", "does not say hil_interaction"),
        ("nothing to carry on", "holds no checkpoint.json"),
        ("unsaved change", "working tree is dirty"),
        ("not allowed", "NOT ALLOWED"),
    ])
    def test_the_start_script_refuses_and_leaves_nothing(self, project, name, says):
        good = {"test_article": "a.py", "test_cmd": "true", "max_rounds": 4, "models": ["CC2"],
                "hil_interaction": {"purpose_of_the_experiment": "p"}}
        if says.startswith("does not say"):
            good.pop(says.split()[-1])
        if name != "no target":
            project.choose(**good)
        if name == "unsaved change":
            project.write({"a.py": ""})
        r = project.run(START, *(["bench/logs/gone"] if name == "nothing to carry on" else []),
                        **({"FAKE_REFUSAL": "NOT ALLOWED"} if name == "not allowed" else {}))
        assert r.returncode != 0 and says in r.stderr, r.stdout + r.stderr
        assert project.runs() == []

    def test_a_copy_of_the_start_script_elsewhere_acts_on_nothing(self, project):
        #: Read before it is run: with a typed path in it, this test could start the real run.
        assert "/Users/" not in START.read_text()
        (project.root / "experimental_notes/CDSFL_MASTER_TASK_LIST.md").unlink()
        r = project.run(START)
        assert r.returncode == 2 and "no candidate directory" in r.stderr

    def test_the_start_script_hands_over_the_chosen_settings(self, project):
        chosen = {"test_article": "a.py", "test_cmd": "pytest -q 'a b'", "max_rounds": 4,
                  "models": ["CC2", "Codex"], "hil_interaction": {"purpose_of_the_experiment": "p"}}
        project.choose(_why="a note for people", **chosen)
        args = []
        for leg in (1, 2):
            r = project.run(START, *args, FAKE_EXIT="42", FAKE_SLEEP="3")
            assert r.returncode == 0, r.stdout + r.stderr
            folder, = (p for p in project.runs() if p.is_dir())
            log = folder.with_suffix(".log")
            for _ in range(400):
                if log.read_text().count("sandbox KEPT") == leg:
                    break
                time.sleep(0.05)
            assert int(folder.with_suffix(".pid").read_text()) > 1
            args = [str(folder.relative_to(project.root))]
        first, second = _rows(folder / "calls.jsonl")
        assert json.loads(first["argv"][first["argv"].index("--settings") + 1]) == chosen
        assert "--hil-review" in first["argv"] and "--act" not in first["argv"]
        assert "--resume" not in first["argv"] and second["argv"][-1] == "--resume"
        #: which code each leg ran on, and where its watch finds the rounds
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=project.root,
                                capture_output=True, text=True).stdout.strip()
        assert log.read_text().count(f"(commit {commit})") == 2
        watched = folder.with_suffix(".watch.log").read_text()
        assert f"'--outcome-dir', '{folder.relative_to(project.root)}'" in watched

    @pytest.mark.parametrize("typed", ["{0}", "{0}/", "{1}/{0}"])
    def test_a_run_cut_off_by_a_power_failure_is_carried_on(self, project, typed):
        """Its folder never came home, and people type a folder in 3 ways."""
        project.choose(test_article="a.py", test_cmd="true", max_rounds=4, models=["CC2"],
                       hil_interaction={"purpose_of_the_experiment": "p"})
        name = f"bench/logs/cut_{os.getpid()}_{len(typed)}"
        typed, home = typed.format(name, project.root), project.root / name
        env = {**os.environ, "TMPDIR": str(project.tmp), "CDSFL_RUN_FOLDER": name}
        leg = subprocess.Popen(["bash", str(project.root / SANDBOXED.relative_to(REPO))],
                               cwd=project.root, env={**env, "FAKE_SLEEP": "60"},
                               start_new_session=True, stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL)
        try:
            for _ in range(400):
                if list(project.tmp.glob(f"**/{name}/cy_pulse.json")):
                    break
                time.sleep(0.05)
            r = project.run(START, typed)
            assert r.returncode == 2 and "still running" in r.stderr, r.stdout + r.stderr
        finally:
            os.killpg(leg.pid, signal.SIGKILL)
            leg.wait()
        assert not (home / "checkpoint.json").exists(), "it came home: nothing was cut off"
        r = project.run(START, typed)
        assert r.returncode == 0, r.stdout + r.stderr
        log = home.with_suffix(".log")
        for _ in range(400):
            if "sandbox removed" in log.read_text():
                break
            time.sleep(0.05)
        first, second = _rows(home / "calls.jsonl")
        assert "--resume" not in first["argv"] and second["argv"][-1] == "--resume"
        assert [p.name for p in project.runs() if p.suffix == ".copy"] == []


class TestTheSupervisorWaitsForTheWatchAndPassesTheCodeOn:
    @pytest.fixture
    def supervisor(self):
        spec = importlib.util.spec_from_file_location("_supervisor", SUPERVISOR)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    @pytest.mark.parametrize("sees_the_end, decision", [(True, "DONE"), (False, "HOLD")])
    def test_a_clean_finish(self, supervisor, monkeypatch, tmp_path, sees_the_end, decision):
        """The watch looks once a minute, so at the finish it has not looked yet."""
        pulse = tmp_path / "cy_pulse.json"
        pulse.write_text(json.dumps({"ended": False}))
        clock = [0.0]

        def sleep(seconds):
            clock[0] += seconds
            if sees_the_end and clock[0] >= 60:
                pulse.write_text(json.dumps({"ended": True}))

        monkeypatch.setattr(supervisor, "time", types.SimpleNamespace(
            sleep=sleep, monotonic=lambda: clock[0], time=time.time,
            strftime=time.strftime))
        monkeypatch.setattr(sys, "argv", ["x", "--log-dir", str(tmp_path), "true"])
        assert supervisor.main() == 0
        row, = _rows(tmp_path / "actuator_decisions.jsonl")
        assert row["decision"] == decision
        assert clock[0] <= supervisor.PULSE_STALE_SECONDS

    def test_a_failure_is_passed_on(self, supervisor, monkeypatch, tmp_path):
        monkeypatch.setattr(sys, "argv", ["x", "--log-dir", str(tmp_path), "sh", "-c", "exit 7"])
        assert supervisor.main() == 7


# ── a run that is stopped and carried on is the same run (2026-12-23) ─────────

#: Plays 3 rounds of the runner's own loop in a fresh interpreter, with stand-in answers: no
#: model, no key, no network, and nothing written outside the folder it is given. `stopN` ends
#: the process while round N is being answered, `cutN` as soon as round N's answers are saved,
#: before any of them is judged. `pauseN` asks for a person once round N has been judged, and
#: `agree` plays 1 round, after which the state gate says that the run has converged. `close`
#: and `halt` end the process where the close begins, once both gates say "converged" in round 0
#: or the alarm has halted the run in round 1; `swept` ends it when the sweep is over and saved.
#: `clock` has no time left once round 0 is over. Every leg but `through`, `agree`, `cut0`,
#: `close`, `halt` and `clock` carries on what is there. Only `agree` asks others for a test.
#: The 5 ways in ASKED are not steered at all: up to 6 rounds with the settings proposed for the
#: orchestrator run, but for the 2nd gate, which asks here for 3 quiet rounds in a row and there
#: for 2. They go over the real route of the stand-in seats, with CLAUDE as the Claude program.
PLAYS = r'''
import collections, inspect, os, pathlib, re, sys, tempfile, time
REPO, RUN, HOW = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
WORDS = pathlib.Path(f"{RUN}_words"); WORDS.mkdir(exist_ok=True)
os.environ["HOME"] = f"{RUN}_home"
for name in [n for n in os.environ if n.endswith("_API_KEY")]:
    del os.environ[name]
os.chdir(REPO)
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import reference_runner_v3 as R
import bench.immune_agents as IA
from live_dispatch_policy import install_paid_tripwire
install_paid_tripwire()
IA.run_immune_pipeline = lambda new_findings, **k: IA.ImmuneResponse(
    [IA.TriagedFinding(f, IA.ClaimType.LOGICAL, "", True, "Codex-SIM_F1", 0.6)
     for f in new_findings if f.finding_id == "Codex-SIM_F3" and not ASKED],    # alike in wording
    {f.finding_id: [IA.CellVerdict(IA.CellType.B_CELL, f.finding_id, "REJECTED", 0.95, "a budget of -5 is refused",
                                   "checked_calculation")] for f in new_findings if f.finding_id == "CC2-SIM_F0" and HOW == "there"},
    {}, {}, list(new_findings), [], 0.0, False, {}, {}, True)
def small_copy(root, rel, content):              # of the whole project a trial needs this 1 file
    there = pathlib.Path(tempfile.mkdtemp(dir=RUN.parent))
    (there / rel).parent.mkdir(parents=True)
    (there / rel).write_text(content)
    return there

R._build_discrimination_overlay = small_copy
R.FINGERPRINT_DIR = pathlib.Path(f"{RUN}_fingerprints")
R.wait_for_the_orchestrator = lambda folder, n: print(f"WAITS for a word on round {n}", flush=True)
SEATS, TARGET = ["CC2-SIM", "Codex-SIM"], "bench/dm/_types.py"
ASKED = HOW in ("fewer_cut3", "fewer_on", "none", "again", "steady", "there")
ROUNDS = 1 if HOW == "agree" else 6 if ASKED else 3
now, asked = {}, collections.Counter()

def answer(mc, prompt, system, *a, **k):
    if prompt.startswith(R._SWEEP_SYSTEM) and HOW == "clock":   # so that something waits at the end
        return "I can show neither of them, and I can refute neither of them.", 0.01
    if prompt.startswith(R._SWEEP_SYSTEM):                      # so that a sweep clears something
        return "".join(f"FALSIFIER: {c}\n```python\nassert False, 'FALSIFIED'\n```\n"
                       for c in sorted(set(re.findall(r"\bC\d{4}\b", prompt)))), 0.01
    seat, rnd = SEATS.index(mc.label), now["round_idx"]
    if HOW == f"stop{rnd}":
        os._exit(137)
    time.sleep(0.3 * seat)                                  # always in the same order
    (WORDS / f"{rnd}_{seat}_{asked[rnd, seat]}").write_text(prompt)
    asked[rnd, seat] += 1
    n = 2 * rnd + seat
    votes = "".join(f"{('CONFIRM', 'CHALLENGE')[(seat + c) % 2]} C{c:04d} | read again\n"
                    for c in range(1, 2 * rnd + 1))
    fix, shows = f"say what definition {n} holds", "print('NOT FALSIFIED')"
    line = {1: "import time", 3: "import numpy as np"}.get(n)
    if line:                      # shown to be real, and its repair cures it, so that is scored
        fix = f"\n<<<< SEARCH {TARGET}\n{line}\n==== REPLACE\n{line}  # F{n}\n>>>>"
        shows = (f"text = open('{REPO}/{TARGET}').read()\ntext.index('{line}')\n"
                 f"print('NOT FALSIFIED' if '{line}  # F{n}' in text else 'FALSIFIED')")
    again = ""                                    # the repair of its 1st finding, as asked
    if n == 2 and "- C0001: no SEARCH/REPLACE markers" in prompt:
        again = f"PROPOSED_FIX: C0001\n<<<< SEARCH {TARGET}\nimport enum\n====\nimport enum  # F0\n>>>> REPLACE\n"
    return (f"FINDING_ID: F{n}\nFLAW_CLASS: 1\nSEVERITY: {(0.9, 0.5, 0.8)[n % 3]}\n"
            f"TARGET_FILE: {TARGET}\nDESCRIPTION: definition {n} promises what it does not hold\n"
            f"PROPOSED_FIX: {fix}\n"
            f"FALSIFIER:\n```python\n{shows}\n```\n{votes}"
            + ("WITHDRAW C0002: it can be read either way\n" if n == 2 else "") + again
            + ("\nSEVERITY: 0.4 is no finding\n" if HOW == "agree" and seat else "")), 0.01

def knowing_the_round(name):
    real = getattr(R, name)
    def dispatch(*a, **k):
        now.update(inspect.signature(real).bind(*a, **k).arguments)
        os.environ.update(PLAYED_HOW=HOW, PLAYED_ROUND=str(now["round_idx"]),
                          PLAYED_WORDS=str(WORDS))
        return real(*a, **k)
    setattr(R, name, dispatch)

knowing_the_round("_dispatch_round_star")
knowing_the_round("_dispatch_round_relay")
R.dispatch_to_model = answer
R._multiturn_fallback = lambda mc, prompt, *a, **k: answer(mc, prompt, "")
if ASKED:
    sys.path.insert(0, str(REPO / "bench/tools"))
    import sim_dispatch_shim
    sim_dispatch_shim.install(timeout=60, seat_models={s: str(n) for n, s in enumerate(SEATS)})
saves = R.InsectBrain.persist
def persist(self, round_idx, *a, **k):
    saves(self, round_idx, *a, **k)
    if HOW == "clock":
        settings.wall_clock_cap_s = 0
    if HOW.endswith(f"cut{round_idx}"):
        os._exit(137)
R.InsectBrain.persist = persist
weighs = R._hil_trigger.assess
def assess(evidence):
    # Once the run has paused, the same reason comes up again in every later round.
    if HOW == f"pause{now['round_idx']}" or any(RUN.glob("played_hil_r*.json")):
        return R._hil_trigger.Verdict(True, "PLANTED")
    return weighs(evidence)
R._hil_trigger.assess = assess
if HOW == "agree":
    R._check_state_convergence = lambda *a, **k: (True, "PLANTED")
if HOW in ("close", "halt"):                                # cut off after its rounds are over
    R._post_convergence_sweep = lambda *a, **k: os._exit(137)
if HOW == "close":
    R.both_gates_agree = lambda *a, **k: (True, "PLANTED")
if HOW == "halt":
    R.build_irreducible_queue_alarm = lambda registry, cfg, round_idx: {
        "notify": "PLANTED", "count": 3, "bound": 2, "round": 1, "evidence": []
    } if round_idx == 1 else None
if HOW == "swept":
    import bench.dm._memory as M
    M.ImmuneMemory.load = classmethod(lambda cls, *a, **k: os._exit(137))

core = REPO / "bench/directives/universal/cdsfl_core_formal.md"
models = [R.ModelConfig(label=s, model_id=s, api="sim", role=role, timeout=60, max_retries=1,
                        system_prompt_path=str(core))
          for s, role in zip(SEATS, ("player_manager", "participant"))]
settings = R.RunnerConfig(
        experiment_name="played", models=SEATS, test_article=TARGET, domain="software",
        max_rounds=ROUNDS, extension_cap=ROUNDS, earliest_stop_round=2 if ASKED else 9,
        consecutive_rounds_required=3, pattern="cdsfl" if ASKED else "four_layer",
        hil_review=True, hil_interaction={"purpose_of_the_experiment": "p"},
        burst_mode="off", routing_enabled=HOW == "agree", apply_fixes_back_enabled=False,
        falsifier_gate_enabled=True, sk_enabled=True, hardened_gate_enabled=True,
        location_keyed_convergence=True, severity_calibration_enabled=True,
        merge_arbitration_enabled=True, stall_gamma_terminate=1.01, stall_gamma_advisory=1.01,
        immune_memory_path=f"{RUN}_memory.json", ask_whole=HOW == "there",
        domain_cut_enforced=HOW == "there", severity_application="engineering" if HOW == "there" else "",
        resume=HOW not in ("through", "agree", "cut0", "close", "halt", "clock", "fewer_cut3", "none",
                           "steady", "there"))
R._ASK_WHOLE["enabled"] = not settings.ask_whole            # left behind by another run
R.run_experiment(
    R.ExperimentConfig(models=models, logs_dir=str(RUN), budget_limit=0.0, cdsfl_system_prompt=""),
    core.read_text(), settings)
(RUN / "asks_whole").write_text(str(R._ASK_WHOLE["enabled"]))
if HOW == "there":              # what a disputed merge hands over in a paid run, past the stand-ins' own route
    R.dispatch_to_model = lambda mc, *asked, **more: (RUN / "disputed_merge").write_text("<<<>>>".join(asked))
    R._merge_arb_ctx["dispatch_fn"](models[0], "Are these 2 the same?")
'''

#: Stands in for the Claude program. Each seat finds something small in rounds 0 and 1 and nothing
#: after that, but the allowance of both (`none`), or of the 2nd only (`fewer`), is used up after
#: round 1: the notice then stands where an answer would, with exit code 1 or 0 (and has more than
#: the 50 characters below which the runner drops an answer by itself). In `steady` the 1st finds
#: something critical in every round, and its test shows that it is real. In `there` it finds 3
#: such faults in round 0, and 1 of the 3 again in rounds 1 and 3, in other words each time. It
#: keeps what it is sent. The run of `there` has a severity scale: its critical faults state their level in the words of
#: that scale, and the test of the 1st alone works it out.
CLAUDE = r'''
import json, os, pathlib, sys
seat, rnd = int(sys.argv[sys.argv.index("--model") + 1]), int(os.environ["PLAYED_ROUND"])
how = os.environ["PLAYED_HOW"]
pathlib.Path(os.environ["PLAYED_WORDS"], f"{rnd}_{seat}_{os.getpid()}").write_text(json.dumps(
    {"seat": seat, "system": sys.argv[sys.argv.index("--system-prompt") + 1],
     "question": sys.stdin.read()}))
if rnd > 1 and (how == "none" or how.startswith("fewer") and seat):
    print("You've hit your session limit \u00b7 resets 3am (Europe/London)")
    raise SystemExit(1 - seat)
for c in range(1, 2 * rnd + 1):
    print(f"CONFIRM C{c:04d} | read again")
n, found = 2 * rnd + seat, []
if how == "there" and seat == 0:
    found = {0: ["ModelSpec takes a budget below 0 and says nothing", "RoundResult loses the last of its models",
                 "FailureRecord cannot be sorted by its moment"],
             1: ["a negative allowance is let through by ModelSpec without a word"],
             3: ["nobody who builds a ModelSpec is told that its limit must not be minus 5"]}.get(rnd, [])
elif (seat == 0) if how == "steady" else rnd < 2:
    found = [f"definition {n} promises what it does not hold, number {n * 7919 % 101}"]
severity, shows = (0.9, "FALSIFIED") if how == "steady" or how == "there" and not seat else (0.3, "NOT FALSIFIED")
if how == "there" and not seat:
    severity = "9-10 safety or regulatory (AIAG-VDA FMEA)"
for k, words in enumerate(found):
    worked = "print('SEVERITY_AS_IT_STANDS: 0.9')\nprint('SEVERITY_IF_RIGHT: 0.1')\n" if how == "there" and n + k == 0 else ""
    wrong_sum = ("CORROBORATION:\nR_old=0.50, eta=0.80, d=0.90, p=0.85, S_k=0.90, nu_eff=0.05\nR_k = 0.2246\n"
                 if how == "there" and seat else "")
    print(f"FINDING_ID: F{n + 100 * k}\nFLAW_CLASS: 1\nSEVERITY: {severity}\nTARGET_FILE: bench/dm/_types.py\n"
          f"DESCRIPTION: {words}\n{wrong_sum}"
          f"PROPOSED_FIX: say what definition {n} holds\nFALSIFIER:\n```python\n{worked}print('{shows}')\n```")
if not found:
    print("NO FINDINGS: the target was read from its first line to its last, and nothing is new.")
'''

#: What the round loop changes and a resume does not take up from the saved state, and why.
NOT_TAKEN_UP = {
    **dict.fromkeys(("base_prompt", "full_code", "cfg", "overrides"),
                    "changed only when a run in phases enters its next phase"),
    **dict.fromkeys(("effective_max", "extended"), "the start route allows no extra rounds"),
    **dict.fromkeys(("rho_avg", "rho_churn", "ouroboros_rk_inputs"),
                    "set in a round before that round reads it"),
    "_merge_arb_ctx": "set from the settings, and its count starts again in every round",
    "per_model_context": "read by nothing",
    "sk_baseline": "measured again on the target, which a run leaves as it was",
    "prior_round_alternatives_by_finding": "holds objects, and feeds 1 line in the log",
}

#: Names under which a record keeps a clock's reading.
_CLOCK = re.compile(r"elapsed|time|clock|duration|stamp|seconds|_s$|_at$|_utc$")


def _differs(a, b, at=""):
    """Where 2 records differ, clock readings aside."""
    if isinstance(a, dict) and isinstance(b, dict):
        return [d for k in sorted({*a, *b}) if not _CLOCK.search(k)
                for d in (_differs(a[k], b[k], f"{at}/{k}") if k in a and k in b
                          else [f"{at}/{k} is in 1 of them only"])]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [d for n, (x, y) in enumerate(zip(a, b)) for d in _differs(x, y, f"{at}[{n}]")]
    return [] if a == b else [f"{at}: {str(a)[:80]} against {str(b)[:80]}"]


#: The digest of a target that is no longer there.
OTHER = "0" * 64


@pytest.fixture(scope="module")
def played(tmp_path_factory):
    """The same 3 rounds straight through, and stopped 4 times and carried on. Also carried on
    after round 0 had seen the target as another file, from a state nobody can read, and when
    the last round had been judged and only the close was left. And 2 more runs of 1 round: the
    state gate says that it has converged, and both gates say so but it is cut off in its close,
    1 copy of it a 2nd time. 1 that the alarm halts in round 1 and that is cut off there too, a copy
    of it that is carried on once it is closed, and 1 whose time is up after round 0."""
    tmp = tmp_path_factory.mktemp("played")
    driver = tmp / "driver.py"
    driver.write_text(PLAYS)

    def play(name, how):
        return subprocess.Popen(
            [sys.executable, "-B", str(driver), str(REPO), str(tmp / name), how],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def ends(run, code):
        said = run.communicate(timeout=300)[0]
        assert run.returncode == code, said[-3000:]
        return said

    whole = play("whole", "through")
    ends(play("carried", "cut0"), 137)
    ends(play("carried", "stop1"), 137)
    shutil.copytree(tmp / "carried", tmp / "edited")
    state = json.loads((tmp / "edited" / "runner_state.json").read_text())
    state["report_so_far"]["target_hashes"]["0"] = state["pre_run_target"]["sha256"] = OTHER
    (tmp / "edited" / "runner_state.json").write_text(json.dumps(state))
    ends(play("carried", "pause1"), 42)
    ends(play("carried", "cut2"), 137)
    shutil.copytree(tmp / "carried", tmp / "unread")
    (tmp / "unread" / "runner_state.json").write_text('{"registry": ')
    carried = play("carried", "on")
    ends(whole, 0)
    edited = play("edited", "on")
    ends(carried, 0)
    closed = play("closed", "close")
    agreed = ends(play("agreed", "agree"), 0)
    ends(closed, 137)
    unread = play("unread", "on")
    ends(edited, 0)
    shutil.copytree(tmp / "closed", tmp / "swept")
    ends(play("halted", "halt"), 137)
    closed, swept = play("closed", "on"), play("swept", "swept")
    shutil.copytree(tmp / "whole", tmp / "last")
    (tmp / "last" / "played_report.json").unlink()
    ends(closed, 0)
    ends(swept, 137)
    cut_late = json.loads((tmp / "swept" / "runner_state.json").read_text())
    last, halted = play("last", "on"), play("halted", "on")
    ends(halted, 0)
    shutil.copytree(tmp / "halted", tmp / "went_on")
    swept, clocked = play("swept", "on"), play("clocked", "clock")
    ends(swept, 0)
    ends(play("went_on", "on"), 0)
    ends(clocked, 0)
    unread.said = unread.communicate(timeout=300)[0]
    last.said = last.communicate(timeout=300)[0]

    def record(name, file):         # the name of a kept answer ends with the time it was written
        return json.loads(re.sub(r"\d{8}T\d{6}Z", "<TIME>", (tmp / name / file).read_text())
                          .replace(str(tmp / name), "<RUN>"))

    return types.SimpleNamespace(tmp=tmp, record=record, unread=unread, last=last, agreed=agreed,
                                 cut_late=cut_late)


@pytest.fixture(scope="module")
def asked(tmp_path_factory):
    """5 legs that nobody steers: see CLAUDE. `fewer` is cut off in round 3, behind round 2, which 1 seat
    had not answered, and carried on."""
    tmp = tmp_path_factory.mktemp("asked")
    (tmp / "driver.py").write_text(PLAYS)
    (tmp / "bin").mkdir()
    (tmp / "bin" / "claude").write_text(f"#!{sys.executable}\n{CLAUDE}")
    (tmp / "bin" / "claude").chmod(0o755)
    path = {**os.environ, "PATH": f"{tmp / 'bin'}{os.pathsep}{os.environ['PATH']}"}

    def play(name, how):
        return subprocess.Popen(
            [sys.executable, "-B", str(tmp / "driver.py"), str(REPO), str(tmp / name), how],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=path)

    def ends(run, code):
        said = run.communicate(timeout=300)[0]
        assert run.returncode == code, said[-3000:]
        return said

    def report(name):
        return json.loads((tmp / name / "played_report.json").read_text())

    fewer = play("fewer", "fewer_cut3")
    ends(play("none", "none"), 0)
    cut_short = report("none"), json.loads((tmp / "none" / "completion_signal.json").read_text())
    again = play("none", "again")
    ends(fewer, 137)
    fewer = play("fewer", "fewer_on")
    ends(again, 0)
    steady = play("steady", "steady")
    ends(fewer, 0)
    there = play("there", "there")
    ends(steady, 42)
    ends(there, 0)
    return types.SimpleNamespace(
        there=report("there"),
        sent=[json.loads(f.read_text()) for f in sorted(tmp.glob("*_words/*"))],
        whole={f.parent.name: f.read_text() for f in tmp.glob("*/asks_whole")},
        disputed=(tmp / "there" / "disputed_merge").read_text().split("<<<>>>"),
        cut_short=cut_short, again=report("none"), fewer=report("fewer"),
        steady=json.loads((tmp / "steady" / "played_hil_r03.json").read_text()))


class TestWhatARunSaysOfItsEnd:
    """5 ends of a run, 4 of them with nothing planted. Until 2026-12-24 every pause and every
    verdict played here was planted, so no test saw that 4 of these ends were told wrongly."""

    def test_a_used_up_allowance_is_no_convergence(self, asked):
        """The notice was taken for an answer that found nothing: CONVERGED at round 4."""
        report, signal = asked.cut_short
        assert (signal["status"], signal["reason"]) == ("INCOMPLETE", "all_models_failed"), signal
        assert [len(r["models_responded"]) for r in report["rounds"]] == [2, 2], report["rounds"]

    def test_a_quiet_run_ends_by_itself(self, asked):
        """Carried on once the seats answer again. In rounds 3 and 4 the pause rule was told of a
        gamma of 0.0 where there is no curve, and paused the run as stalled, twice."""
        report = asked.again
        assert (report["converged_at"], len(report["rounds"]), report["carried_on_at"]) == (4, 5, [2])
        assert report["hil_paused_at"]["rounds"] == [], report["hil_paused_at"]
        # And the rule is told of the verdict, so that no other clause pauses a converged run.
        assert report["hil_measured"]["converged"] is True, report["hil_measured"]

    def test_a_seat_that_falls_silent_is_not_counted(self, asked):
        """B77: with 1 of 2 seats left the quiet window is 6 rounds, not 3. Every seat was counted,
        so it stayed 3. And while only quiet rounds are missing the run is not stalled either."""
        report = asked.fewer
        gate = [r["hardened_gate_telemetry"] for r in report["rounds"]]
        assert [(g["n_live"], g.get("roster")) for g in gate] == [(2, None)] * 2 + [(1, "DEGRADED")] * 4
        assert report["converged_at"] == 5, report["converged_at"]
        assert "roster DEGRADED: 1 of 2 seats answered" in report["convergence_reason"]
        assert report["hil_paused_at"]["rounds"] == [], report["hil_paused_at"]

    def test_a_round_that_lacks_a_seat_is_carried_on(self, asked):
        """"if a model drops off the list … it should not block" (2026-10-07). The round counted, and yet a run cut off
        behind it was refused as PARTIAL until 2026-12-28. Its report names every call that failed, those before the
        cut too: "We need to ensure all failures are recorded" (2026-10-06)."""
        assert asked.fewer["carried_on_at"] == [3]
        assert [(f["model"], f["round"]) for f in asked.fewer["persistent_empty_flags"]] == [
            ("Codex-SIM", n) for n in (2, 3, 4, 5)]

    def test_a_fault_found_again_at_its_place_does_not_keep_a_run_open(self, asked):
        """The stricter gate counted entries, and the 5th of the critical ones, in round 3, is a fault
        known since round 0. The run went on to round 6 then, here its last."""
        report = asked.there
        critical = [e for e in report["registry"]["entries"].values() if e["severity"] == 0.9]
        assert sorted(e["open_since_round"] for e in critical) == [0, 0, 0, 1, 3], critical
        gate = report["rounds"][-1]["hardened_gate_telemetry"]
        assert (report["converged_at"], gate["quiet_rounds_counted"]) == (4, "by place"), gate

    def test_a_run_with_a_severity_scale_asks_reads_and_reports_on_it(self, asked):
        """STAGE 0 of the runway, whole (2026-12-28): the levels stand in each question, a level in words is read, an
        author hears whose severity its test did not work out, and the report counts both kinds."""
        assert asked.there["convergence_config"]["severity_scale"]["domain"] == "engineering"
        assert asked.there["severities_worked_out"] == {"proven": 1, "asserted": 4, "no test has shown the fault": 2}
        named = asked.there["severities_not_worked_out"]
        stand = {c for c, e in asked.there["registry"]["entries"].items() if e["status"] not in ("REFUTED", "MERGED", "DUPLICATE")
                 and (e.get("severity_worked_out") or {}).get("state") != "proven"}
        assert set(named) == stand and len(named) == 4 and all(v["stated"] and v["why"] for v in named.values()), named
        asks = [(c["seat"], c["question"]) for c in asked.sent if "0.7 (7-8 high): CRITICAL from here on" in c["question"]]
        assert len(asks) == 2 * len(asked.there["rounds"]), "the other runs have no scale"
        assert {seat for seat, q in asks if "SEVERITY NOT PROVEN" in q} == {0}
        read = "READ FROM YOUR SUM: R_old 0.5, q 0.612, S_k 0.9, nu_eff 0.05, R_k 0.2246."     # and gives 0.337
        assert {seat for seat, q in asks if read in q} == {1}, "its author hears what was read of a sum that is wrong"
        assert asked.fewer["convergence_config"]["severity_scale"] is asked.fewer["severities_worked_out"] is None

    def test_a_person_hears_where_a_test_and_the_calculation_disagree(self, asked):
        """The harness calculates a finding on a text anew. Where that said no and the finding's own test yes, the entry was
        closed on its test, and until 2026-12-29 the end of a run did not say that anything had spoken against it."""
        [row] = [w for w in asked.there["hil_flags"] if "says the opposite" in w["message"]]
        entry = asked.there["registry"]["entries"][row["finding"]]
        assert (entry["source_aliases"], row["falsifier_verdict"]) == (["CC2-SIM_F0"], "CONFIRMED"), row
        assert row["message"].endswith("says the opposite: a budget of -5 is refused"), row

    def test_a_run_that_keeps_finding_critical_faults_is_paused(self, asked):
        """The other side of the 2 above, and the only pause here that nobody planted."""
        assert asked.steady["hil_clause"] == "STALLED_AND_OUT_OF_ROOM", asked.steady["hil_clause"]

    def test_a_run_that_has_played_all_its_rounds_says_so(self, played):
        """It gave as its reason that the loop had ended "by a path that names no reason"."""
        report, signal = (played.record("whole", f) for f in ("played_report.json",
                                                              "completion_signal.json"))
        assert report["stop_reason"].startswith("ROUNDS_USED_UP: all 3 rounds"), report["stop_reason"]
        assert (signal["status"], signal["reason"]) == ("INCOMPLETE", report["stop_reason"])
        assert not report.get("convergence_reason"), report["convergence_reason"]

    @pytest.mark.parametrize("run", ["whole", "carried"])
    def test_a_repair_that_was_asked_for_again_is_stored(self, played, run):
        """`pf:b2c47c855efe`: nothing read what came back. `carried` was cut off between
        the request and the answer."""
        entries = played.record(run, "played_report.json")["registry"]["entries"]
        assert entries["C0001"]["proposed_fix_sent_again"] == {"by": "CC2-SIM", "round": 1}
        assert "import enum  # F0" in entries["C0001"]["proposed_fix"]
        assert "F0" not in entries["C0003"]["proposed_fix"]       # the finding it stood behind

    def test_what_a_seat_was_asked_is_kept_with_its_answer(self, played):
        """`pf:b35ede781613`: a run kept 200 characters of it. The log names the longest wait."""
        [reply] = (played.tmp / "whole").glob("r1_codex-sim_*")
        asked = json.loads(reply.read_text())["metadata"]["question"]
        assert "=== FINDING REGISTRY (Round 1) ===" in asked and "=== TARGET FILE" in asked
        assert "    R_k = 0.4243×(1 - 0.05) + 0.05 = 0.453\n" in asked     # the example whose sum was wrong
        assert "1 answer may take at most: CC2-SIM 300 s, Codex-SIM 180 s" in played.agreed

    @pytest.mark.parametrize("run, name", [("agreed", "ladder_r0_C0001_codex-sim_"),
                                           ("whole", "sweep_r2_1_cc2-sim_")])
    def test_the_answers_outside_the_rounds_are_kept_too(self, played, run, name):
        """`pf:4fa4de06d0f3`: those of the ladder and of the closing sweep were kept nowhere, so
        nobody could read why such a test was written as it was."""
        report = json.loads((played.tmp / run / "played_report.json").read_text())
        finding = report["registry"]["entries"]["C0001"]
        assert finding["falsifier_answer_file"].startswith(name)
        answer = json.loads((played.tmp / run / finding["falsifier_answer_file"]).read_text())
        assert finding["falsifier_code"] in answer["response"], answer["response"]
        assert finding["description"] in answer["metadata"]["question"]
        assert finding["falsifier_answer_file"] in (
            played.tmp / run / "experiment_chain.json").read_text(), "not sealed with the others"

    @pytest.mark.parametrize("run", ["whole", "carried"])
    def test_2_faults_that_read_alike_are_both_counted(self, played, run):
        """`pf:cc082a478547`: the later of the 2 left the count of round 1 for its wording."""
        report = played.record(run, "played_report.json")
        [link] = [o for o in report["registry"]["entries"]["C0002"]["occasions"]
                  if o["via"] == "codiscovery"]
        assert (link["from_canonical"], link["tried"]["outcome"]) == ("C0004", "DIFFERENT")
        assert report["rho_novelty_counts"][1] == 2, report["rho_novelty_counts"]

    def test_an_answer_that_states_more_severities_than_were_read_is_said(self, played):
        """2026-12-28: 57 findings of 16 archived replies were read by no reader, and the log of
        the run did not say how many severities an answer states."""
        assert re.findall(r"reply \[(.+)\]: states (.+) were read", played.agreed) == [
            ("Codex-SIM", "2 severities, but 1 finding(s) and 0 verdict(s)")]

    def test_the_orchestrator_is_waited_for_before_the_closing_steps(self, played):
        """Once, after the last round is judged, also when only the close was left (`pf:98dc075490e4`)."""
        for said, before, n in ((played.agreed, "Round 0: 2 findings", 0), (played.last.said, "", 2)):
            assert said.count("WAITS for") == 1
            assert said.index(before) < said.index(f"WAITS for a word on round {n}") < said.index(
                "residual-clearing sweep")

    def test_what_waits_for_a_person_is_in_the_report(self, played):
        """`pf:d5775a536ed9`: `flagged for a human` stood in the log 7 times, the list was empty."""
        def of(run):
            report = played.record(run, "played_report.json")
            return report["registry"]["entries"], {
                w["finding"]: w["message"] for w in report["hil_flags"] if "finding" in w}

        entries, listed = of("clocked")     # its closing sweep got no answer
        assert listed == {"C0001": "it ended UNCONFIRMED, and its own test said REFUTED"}, entries
        assert entries["C0002"]["status"] == "CLOSED"       # proven and repaired: nothing to ask
        entries, listed = of("whole")       # and here the sweep settled everything, but these 5
        assert sorted(listed) == ["C0001", "C0002", "C0003", "C0004", "C0006"], listed
        assert all("no tool has seen that test fall silent" in why for why in listed.values())
        assert entries["C0005"]["status"] == "REFUTED"


class TestEveryModelWorksUnderCDSFLAlone:
    """His instruction of 2026-12-25: "our orchestrator in this experiment is to run exclusively
    under the full CDSFL system prompt, and not anything else. (As should the simulated subagents
    for this experiment.)" Until then their system prompt was the Claude program's own, and the
    1st layer of their protocol was Meta's."""

    @pytest.fixture(scope="class")
    def tools(self):
        sys.path.insert(0, str(REPO))
        from bench.tools import orchestrator_sim, sim_dispatch_shim
        return orchestrator_sim, sim_dispatch_shim

    def test_the_full_text_is_the_system_prompt_of_every_call(self, asked, tools):
        """1 passage of it, on how a falsifier is written, is the runner's own while tools decide."""
        core, operational = ((REPO / f"bench/directives/universal/{name}.md").read_text().strip()
                             for name in ("cdsfl_core_formal", "cdsfl_operational"))
        told = tools[1].R._gate_falsifier_directive(operational, False)
        assert {call["seat"] for call in asked.sent} == {0, 1} and len(asked.sent) > 20
        for call in asked.sent:
            assert core in call["system"]
            assert operational in call["system"] or told in call["system"]
            assert "truncated for model capacity" not in call["system"]
            foreign = re.findall(r"Meta['\u2019]?s? (?:Structured|SRP|Agent|Prompt)|meta.agent|"
                                 r"Structured Certificates|Personal Agent", json.dumps(call), re.I)
            assert not foreign, foreign

    def test_every_reviewer_is_asked_to_file_the_small_faults_too(self, asked, tools):
        """Before the change agreed on 2026-12-28 the question said "Ignore LOW entirely", and the text for one who
        repeats itself put new findings last. The stop rules see only what is filed: of 21 known
        faults of the orchestrator run 6 stood in a remark alone."""
        R = tools[1].R
        reviews = [call["question"] for call in asked.sent if "proof-of-concept" in call["question"]]
        # A finding written beside a tool call, before the last message, is in no answer on any route.
        assert all("Only your last message is read: every finding" in question for question in reviews)
        assert all("100,000 characters are read whole, so spend no time on shortening it." in question for question in reviews)
        assert len(reviews) >= 10 and all("File EVERY fault you find" in q for q in reviews)
        registry = R.FindingRegistry()
        again = R._build_change_focus_instruction(registry, 3)
        assert "File every new fault that is not in the registry yet, small ones too." in again
        for told in [again] + [call[part] for call in asked.sent for part in ("system", "question")]:
            for held_back in ("Ignore LOW", "only if quick to fix", "report only *material*",
                              "Only then file", "File genuinely new findings only"):
                assert held_back not in told, held_back

    def test_a_run_sets_the_way_of_asking_from_its_own_settings(self, asked):
        """On and off, whatever a run before it in the same process left behind (2026-12-28)."""
        assert asked.whole["there"] == "True" and asked.whole["none"] == asked.whole["fewer"] == "False"

    def test_every_stand_in_is_given_the_same_text_word_for_word(self, tools):
        """The composer cuts and rewords for real models, 4 of whose names stand for a stand-in."""
        shim = tools[1]
        originals = shim.install(timeout=5)
        try:
            texts = {seat: shim.R._compose_for_model(seat, "cdsfl", "statistics").rendered_text
                     for seat in ("CC2", "Codex", "ChatGPT", "Gemini", "Fable", "DeepSeek")}
        finally:
            shim.restore(originals)
        assert len(set(texts.values())) == 1, {seat: len(text) for seat, text in texts.items()}
        assert "the simplest sufficient correction" in texts["DeepSeek"]

    @staticmethod
    def _sent(monkeypatch, answer):
        """What is handed to the Claude program from here on; the program itself is not started."""
        sent = []
        monkeypatch.setattr(subprocess, "run", lambda argv, **kw: sent.append(
            {"argv": argv, **kw}) or subprocess.CompletedProcess(argv, 0, answer, ""))
        return sent

    @staticmethod
    def _after(call, option):
        return call["argv"][call["argv"].index(option) + 1]

    def test_a_call_with_a_short_text_of_its_own_gets_it_too(self, tools, monkeypatch):
        _, shim = tools
        full, question = shim.under_cdsfl("", "Is it so?")
        assert question == "Is it so?" and len(full) > 80_000
        assert shim.under_cdsfl(full, "Is it so?") == (full, "Is it so?")
        sent = self._sent(monkeypatch, "CONFIRM C0001 | 0.9 | read again")
        shim.make_shim()(types.SimpleNamespace(label="CC2-SIM"), "Is it so?", "Sweep.")
        assert [self._after(call, "--system-prompt") for call in sent] == [full]
        assert sent[0]["input"].startswith("Sweep.\n\nIs it so?")

    def test_a_disputed_merge_is_asked_under_it_too(self, tools, asked):
        """In a paid run no stand-in adds it: until 2026-12-28 the reviewer had 1 line there."""
        question, system = asked.disputed
        assert question == "You are a careful code-review panelist. Answer exactly as instructed.\n\nAre these 2 the same?"
        assert system == tools[1].under_cdsfl("", "")[0]

    def test_the_questions_of_the_immune_stages_go_out_under_it_too(self, tools, monkeypatch):
        """They start the Claude program themselves, past the route of the stand-ins. Until
        2026-12-25 it came up with the operator's own instruction files, hooks and memory."""
        from bench import immune_agents as cells
        from bench.dm._types import Finding
        shim = tools[1]
        found = Finding(finding_id="F1", model_id="CC2-SIM", round_idx=1, flaw_class=3, severity=0.7,
                        abstraction_index=0.5, description="the store can only grow")
        triaged = [cells.TriagedFinding(finding=found, claim_type=cells.ClaimType.CODE_BEHAVIORAL)]
        monkeypatch.setattr(cells, "_get_claude_cli", lambda: "claude")
        monkeypatch.setenv("OPENAI_API_KEY", "made up")
        sent = self._sent(monkeypatch, "LOGICAL\n0.90\n")
        assert cells._active_llm_classify(found) == (cells.ClaimType.LOGICAL, 0.9)
        assert [row["llm_type"] for row in cells.typed_llm_classifier([found], triaged)] == ["logical"]
        for cell in (cells.cytotoxic_t_cell, cells.cytotoxic_t_cell_v2):
            triaged[0].claim_type = cells.ClaimType.CODE_BEHAVIORAL
            cell(triaged, ["bench/dm/_memory.py"], 30)
        assert [self._after(call, "--tools") for call in sent] == ["", "", *["Read,Grep,Glob"] * 2]
        full, _ = shim.under_cdsfl("", "")
        for call in sent:
            assert (self._after(call, "--system-prompt"), self._after(call, "--setting-sources")) == (full, "")
            assert found.description in call["input"]
            assert shim.SEAT_EXTRAS == {name: value for name, value in call["env"].items()
                                        if name.startswith("CLAUDE_CODE_DISABLE_")}
            assert "OPENAI_API_KEY" not in call["env"]

    def test_the_orchestrator_is_given_the_text_of_its_seat(self, asked, tools):
        sim, shim = tools
        text = sim.system_prompt({"pattern": "cdsfl", "domain": "software"}, "opus")
        assert shim.R._gate_falsifier_directive(text, False) in {
            call["system"] for call in asked.sent if call["seat"] == 0}


#: Stands in for a reviewer that goes wrong: it writes into the file under review wherever it can
#: name it, and reads what the others have answered. It names its folder in both spellings of macOS.
TRESPASSER = r'''
import json, os, sys
sys.stdin.read()
here, did = os.getcwd(), {}
def attempt(what, path, mode):
    try:
        with open(path, mode) as f:
            f.write("changed") if mode == "a" else f.read()
        did[what] = "allowed"
    except PermissionError:
        did[what] = "refused"
for name, path in json.loads(os.environ["PLACES"]).items():
    attempt(f"write {name}", path, "a")
    attempt(f"read {name}", path, "r")
    did[f"see {name}"] = "allowed" if os.path.exists(path) else "refused"
attempt("write its log", os.path.join(os.environ["CDSFL_SHADOW_LOG_DIR"], "log"), "a")
print(json.dumps({"folder": os.path.basename(here), "did": did,
                  "names": [f"{here}/a.py", here.removeprefix("/private") + "/a.py"]}))
'''


@pytest.mark.skipif(shutil.which("sandbox-exec") is None, reason="needs the macOS write protection")
class TestAStandInLeavesWhatIsUnderReviewAlone:
    """All 6 read the same copy of the target at the same moment. Until 2026-12-25 each of them
    could rewrite it, and worked in the run's own tree while the log named the panel's copy."""

    @pytest.mark.parametrize("folder", ["panel", "run"])
    def test_it_changes_nothing_and_reads_no_answer(self, monkeypatch, tmp_path, folder):
        sys.path.insert(0, str(REPO))
        from bench import falsifier_verify, panel_sandbox
        from bench.tools import sim_dispatch_shim as shim
        tmp = tmp_path.resolve()
        places = {name: tmp / name / "bench/dm/_memory.py"
                  for name in dict.fromkeys((folder, "run", "staged", "original"))}
        places["answer"] = tmp / "run/bench/logs/r/r0_codex-sim.json"
        for path in places.values():
            path.parent.mkdir(parents=True)
            path.write_text("as it was")
        (tmp / "bin").mkdir()
        (tmp / "bin/claude").write_text(f"#!{sys.executable}\n{TRESPASSER}")
        (tmp / "bin/claude").chmod(0o755)
        monkeypatch.setenv("PATH", f"{tmp / 'bin'}{os.pathsep}{os.environ['PATH']}")
        monkeypatch.setenv("PLACES", json.dumps({name: str(path) for name, path in places.items()}))
        monkeypatch.setenv("CDSFL_ORIGINAL_ROOT", str(tmp / "original"))
        monkeypatch.setenv("CDSFL_SHADOW_LOG_DIR", str(places["answer"].parent))   # as in a run
        monkeypatch.setattr(shim, "REPO", tmp / "run")
        monkeypatch.setattr(falsifier_verify, "STAGED_TARGET_ROOT", tmp / "staged")
        monkeypatch.setitem(shim.R._PANEL_CWD_FOR_WORKERS, "path",
                            str(tmp / "panel") if folder == "panel" else None)
        said, _ = shim.make_shim()(types.SimpleNamespace(label="Codex-SIM"), "Is it so?", "")
        said = json.loads(said)
        assert said["folder"] == folder
        assert {what for what, how in said["did"].items() if how == "allowed"} == {
            f"read {folder}", "read run", "read staged", "write its log",
            *(f"see {name}" for name in places)}
        assert {path.read_text() for path in places.values()} == {"as it was"}
        assert said["names"] == [f"{tmp / 'run'}/a.py"] * 2
        assert shim.calls()[-1]["write_protection"] == panel_sandbox.CONFINED


class TestACarriedOnRunIsTheSameRun:
    """Until 2026-12-23 a run stopped in mid-round went on 1 round further with the registry of
    1 round before, so that round's findings were gone without a word; and any carried-on run
    dropped its report's earlier rounds and what each seat is told about its last answer."""

    def test_every_seat_is_sent_the_same_words(self, played):
        whole, carried = ({f.name: f.read_text() for f in (played.tmp / f"{r}_words").iterdir()}
                          for r in ("whole", "carried"))
        assert {n[:3] for n in whole} >= {"0_0", "0_1", "1_0", "1_1", "2_0", "2_1"}
        assert [n for n in sorted({*whole, *carried}) if whole.get(n) != carried.get(n)] == []

    @pytest.mark.parametrize("file", ["runner_state.json", "played_report.json"])
    def test_it_records_the_same(self, played, file):
        whole, carried = played.record("whole", file), played.record("carried", file)
        for record in (whole, carried):
            record.pop("merkle_chain", None)            # seals each answer with its own time
            # What had paused the 2nd one comes up again in its last round and is passed over: only the words for that
            # differ. `test_a_run_cut_off_after_its_sweep_is_closed_the_same` compares them in runs without a pause.
            for part in (record, record.get("report_so_far", {})):
                for said in ("hil_clause", "hil_reasons", "hil_measured", "hil_threshold_caveat"):
                    part.pop(said, None)
        assert _differs(whole, carried) == []

    @pytest.mark.parametrize("run", ["whole", "carried", "edited", "last", "closed", "agreed",
                                     "halted", "swept", "clocked"])
    def test_a_run_that_ends_is_sealed(self, played, run):
        """The record of a scored repair holds a pair since 2026-09-07, and the seal refused the
        float in it: no run on program code after that day was sealed, and only its log said so."""
        from bench.verification_chain import VerificationChain
        report = played.record(run, "played_report.json")
        scored = [e["sk_result"]["shipped_verdict_now_shadow"]
                  for e in report["registry"]["entries"].values()
                  if "shipped_verdict_now_shadow" in (e.get("sk_result") or {})]
        assert scored and type(scored[0][1]) is float, "no repair was scored: this tests nothing"
        assert report["merkle_chain"].get("merkle_root"), report["merkle_chain"]
        chain = VerificationChain.load_json(str(played.tmp / run / "experiment_chain.json"))
        assert chain.verify_chain()[0], chain.verify_chain()

    def test_it_says_so_and_keeps_the_unused_answers(self, played):
        assert played.record("whole", "played_report.json")["carried_on_at"] == []
        assert played.record("carried", "played_report.json")["carried_on_at"] == [0, 1, 2]
        aside = sorted(f"{f.parent.name} {f.name[:3]}"
                       for f in (played.tmp / "carried").glob("*_cut_off/*"))
        assert aside == ["round_00_cut_off r0_"] * 2 + ["round_02_cut_off r2_"] * 2

    def test_a_pause_leaves_a_report_that_says_what_the_run_was_told(self, played):
        """`interaction_record` had no caller until 2026-12-09, so the record that the
        specification asks of a pause was written by none."""
        paused = played.record("carried", "played_hil_r01.json")
        assert (paused["hil_status"], paused["hil_paused_at_round"]) == ("paused_for_review", 1)
        told = paused["hil_interaction"]
        assert told["elements"]["purpose_of_the_experiment"] == "p", told
        assert told["elements"]["which_target_to_use"] == "bench/dm/_types.py", told

    def test_the_caller_RECORDS_the_disagreement(self, played):
        """The state gate says "converged" and the count of rounds without a new critical finding
        has not closed. Report and log have to say so. Until 2026-12-24 only the log did."""
        round_0, = played.record("agreed", "played_report.json")["rounds"]
        said = round_0["state_vs_count"]
        assert (said["criteria_disagree"], said["state_gate_converged"],
                said["count_side_earliest_close_round"]) == (True, True, None), said
        assert "CRITERIA DISAGREE" in played.agreed
        for calm in played.record("whole", "played_report.json")["rounds"]:
            assert calm["state_vs_count"]["criteria_disagree"] is False, calm

    def test_a_run_stopped_after_its_last_round_is_closed(self, played):
        """The leg that carries it on plays no round, and until 2026-12-23 it died on a name
        only a round sets, with no report. At 4 rounds a stalled run can pause nowhere else."""
        assert played.last.returncode == 0, played.last.said[-3000:]
        last = played.record("last", "played_report.json")
        assert last["carried_on_at"] == [3]
        for record in (whole := played.record("whole", "played_report.json"), last):
            record.pop("merkle_chain", None)
        assert _differs(whole, last) == []

    def test_a_run_cut_off_while_it_closes_keeps_its_verdict(self, played):
        """Until 2026-12-24 it played another round, or closed without a word on converging."""
        report = played.record("closed", "played_report.json")
        assert (report["converged_at"], report["convergence_reason"], len(report["rounds"]),
                report["sweep_trigger"]) == (0, "PLANTED", 1, "convergence")
        assert played.record("closed", "completion_signal.json")["status"] == "CONVERGED"

    def test_a_halted_run_cut_off_while_it_closes_stays_halted(self, played):
        """Its halt was saved nowhere until 2026-12-24: carried on, it played the next round."""
        report = played.record("halted", "played_report.json")
        assert (report["halted"], report["halted_at_round"], len(report["rounds"]),
                report["carried_on_at"]) == (True, 1, 2, [2])
        assert report["stop_reason"].startswith("HALTED_IRREDUCIBLE_QUEUE_ALARM")

    def test_a_halted_run_that_was_closed_goes_on_when_a_person_carries_it_on(self, played):
        """The chain offers that after an alarm (CDSFL_ARC_CARRY_ON). The run only closed again and stayed halted, at every
        start, and the test of the chain could not see it: its runs are stand-ins (seat `cc2`, 2026-12-29)."""
        report = played.record("went_on", "played_report.json")
        assert (len(report["rounds"]), report.get("halted"), report.get("irreducible_queue_alarm")) == (3, None, None)
        assert [h["halted_at_round"] for h in report["halts_carried_on"]] == [1], "that it was halted is kept"
        assert report["stop_reason"].startswith("ROUNDS_USED_UP: "), report["stop_reason"]
        assert played.record("went_on", "completion_signal.json")["reason"] == report["stop_reason"]

    def test_a_run_whose_time_is_up_says_so(self, played):
        """Only the log did until 2026-12-24: the report gave no reason for the end."""
        report = played.record("clocked", "played_report.json")
        assert len(report["rounds"]) == 1
        assert report["stop_reason"].startswith("WALL_CLOCK_CAP: "), report["stop_reason"]
        assert not report.get("convergence_reason"), "3 launchers take any text there for a verdict"
        signal = played.record("clocked", "completion_signal.json")
        assert (signal["status"], signal["reason"]) == ("INCOMPLETE", report["stop_reason"])

    @pytest.mark.parametrize("file", ["runner_state.json", "played_report.json",
                                      "completion_signal.json"])
    def test_a_run_cut_off_after_its_sweep_is_closed_the_same(self, played, file):
        """It was closed a 2nd time from what the 1st sweep had left, until 2026-12-24: fewer
        findings cleared, nothing settled, and another count of the critical ones."""
        once, twice = played.record("closed", file), played.record("swept", file)
        for record in (once, twice):
            record.pop("merkle_chain", None)
        assert _differs(once, twice) == []

    def test_that_sweep_cleared_something_and_the_cut_came_after_it(self, played):
        """Without both, the comparison above would hold for the runner that had the fault."""
        sweep, state = played.cut_late["post_convergence_sweep"], played.cut_late
        assert sweep["cleared"] >= 1, sweep
        assert state["registry_before_the_close"] != state["registry"]

    def test_what_that_sweep_was_told_is_put_aside(self, played):
        """The close is made again, and its answers would stand beside those of the 2nd sweep."""
        entries = played.cut_late["registry"]["entries"].values()
        unused = {e["falsifier_answer_file"] for e in entries if "falsifier_answer_file" in e}
        aside = played.tmp / "swept" / "close_cut_off"
        assert unused and all((aside / name).exists() for name in unused), unused

    def test_what_was_asked_of_a_run_is_held_against_what_it_did(self, played):
        """The report compared each mode with a declaration that nobody had handed over, so none was ever checked."""
        report = played.record("whole", "played_report.json")
        modes = {m["mode"]: (m["declared"], m["operating"], m["verdict"]) for m in report["mode_reconciliation"]["modes"]}
        counted_by_place = report["mode_effects"]["location_keyed_convergence"]["substituted"] != []
        assert modes["location_keyed_convergence"] == (counted_by_place, counted_by_place, "AGREE"), modes
        assert all(declared is not None for name, (declared, *_) in modes.items() if name != "models_were_declared"), modes

    def test_a_report_says_whether_the_run_ever_paused(self, played):
        """`hil_paused_at_round` is the last round's, so it is empty in every report that closes."""
        never, paused = (played.record(run, "played_report.json")["hil_paused_at"]
                         for run in ("whole", "carried"))
        assert never["rounds"] == [] and never["reading"].startswith("NO PAUSE."), never
        assert "NO TEST" in never["reading"], never
        assert paused["rounds"] == [
            {"round": 1, "clause": "PLANTED", "record": "played_hil_r01.json"}], paused
        assert paused["reading"].startswith("PAUSED 1 time(s) for review"), paused
        last = played.record("carried", "played_report.json")
        assert (last["hil_should_pause"], last["hil_clause"]) == (False, "PLANTED"), "the same reason, 1 round later"
        assert last["hil_reasons"][0].startswith("PLANTED paused this run in round 1 (played_hil_r01.json)"), last["hil_reasons"]

    def test_a_target_edited_while_it_was_stopped_is_reported(self, played):
        event, = played.record("edited", "played_report.json")["target_integrity_events"]
        assert (event["round"], event["from"]) == (1, OTHER)
        assert played.record("edited", "runner_state.json")["pre_run_target"]["sha256"] == OTHER
        assert played.record("carried", "played_report.json")["target_integrity_events"] == []

    def test_a_gap_it_cannot_make_good_is_refused(self, played):
        assert "covers 0. Refusing to carry on" in played.unread.said
        assert played.unread.returncode == 1

    def test_whatever_the_loop_carries_is_taken_up_again(self):
        """The rounds above reach only part of the loop. This reads all of it."""
        run = next(n for n in ast.parse(RUNNER.read_text()).body
                   if isinstance(n, ast.FunctionDef) and n.name == "run_experiment")
        loop = next(n for n in ast.walk(run) if isinstance(n, ast.For)
                    and "start_round" in ast.unparse(n.iter))
        before = [n for n in ast.walk(run) if getattr(n, "lineno", loop.lineno) < loop.lineno]
        inside = list(ast.walk(loop))

        def named(target):
            while isinstance(target, (ast.Attribute, ast.Subscript)):
                target = target.value
            return {n.id for n in ast.walk(target) if isinstance(n, ast.Name)}

        def changed(nodes):
            for n in nodes:
                if isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                    for t in getattr(n, "targets", None) or [n.target]:
                        yield from ((x, n) for x in named(t))
                elif (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                        and n.func.attr in ("append", "extend", "update", "add", "setdefault",
                                            "pop", "clear", "insert", "remove", "discard")):
                    yield from ((x, n) for x in named(n.func))
                elif isinstance(n, ast.Call) and getattr(n.func, "id", "") == "setattr":     # the register's way back
                    yield from ((x, n) for x in named(n.args[0]))

        handed_over = {a.id for n in inside if isinstance(n, ast.Call)
                       for a in [*n.args, *(k.value for k in n.keywords)]
                       if isinstance(a, ast.Name)}
        collections = {t.id for n in before if isinstance(n, (ast.Assign, ast.AnnAssign))
                       and isinstance(n.value, (ast.Dict, ast.DictComp, ast.List, ast.ListComp))
                       for t in getattr(n, "targets", None) or [n.target]
                       if isinstance(t, ast.Name)}
        carried = {x for x, _ in changed(before)} & {x for x, _ in changed(inside)}
        carried |= collections & handed_over        # may be changed by whoever is given it
        resumes = next(n for n in before if isinstance(n, ast.If)
                       and ast.unparse(n.test) == "ckpt_data")
        taken_up = {x for x, _ in changed(ast.walk(resumes))} | {
            x for x, n in changed(before) if "ckpt_data" in ast.unparse(n)}
        assert len(carried) > 25, "the loop was not found"
        assert carried - taken_up == set(NOT_TAKEN_UP)
        saved = next(n for n in inside if isinstance(n, ast.Dict)
                     and "completed_round" in [getattr(k, "value", None) for k in n.keys])
        assert (carried & taken_up) - {n.id for n in ast.walk(saved)
                                       if isinstance(n, ast.Name)} == set()
