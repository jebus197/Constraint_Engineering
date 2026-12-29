#!/usr/bin/env python3
"""A seat is asked to print Ready! before it is handed a brief.

THE FOUNDER'S ASK, 2026-10-06: *"perhaps we should build a simple 'aliveness test',
where the models get up to 3 attempts, by simply asking it to print 'Ready!'"*

MEASURED THE SAME NIGHT, which is the case for it. The cc2 seat was dispatched on a
1236-word brief at 03:41 and returned `ok: False` with a response of 0 words after
2423.7 seconds across 2 dispatcher attempts, because the network dropped mid-round.
The expense was not the failure; it was discovering the failure at the END of a
40-minute dispatch. The probe is 1 line of prompt and a 16-token ceiling.

THE 2 PROPERTIES THAT ARE EASY TO GET WRONG, and both are held here:

  * **"Non-empty" is not "alive".** A route returning an error string, a usage notice
    or a holding note is answering, but not answering THIS question. The project has
    already been bitten by a reply accepted on the sole condition of being non-empty
    (a 54-character holding note). `test_a_wrong_but_non_empty_reply_is_not_alive`.
  * **A dead seat REFUSES THE ROUND; it is never dropped.** `feedback_no_benching` is
    standing: models are never rested, skipped or benched. A probe that pruned the
    roster would be an automated benching mechanism.
    `test_the_refusal_does_not_reduce_the_roster`.

Every behavioural assertion CALLS the probe with an injected caller, so the guard runs
with no network and touches no credential. The 3 structural tests parse source, because
"does a caller exist, and does it run before the expensive step" is a structural claim
and the only kind source-reading can settle.
"""
import ast
import importlib.util
import os
import pathlib
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
PANEL = REPO / "bench" / "confer_maths_panel_2026-09-05.py"


def _load():
    spec = importlib.util.spec_from_file_location(
        "sa_under_test", REPO / "bench" / "seat_aliveness_2026-10-06.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules["sa_under_test"] = m          # dataclasses need this registered
    spec.loader.exec_module(m)
    return m


@pytest.fixture
def AL():
    return _load()


def _counter(replies):
    """A caller that returns each reply in turn, raising if asked once too often."""
    seq = list(replies)
    calls = {"n": 0}

    def _call():
        calls["n"] += 1
        if not seq:
            raise AssertionError("the probe called more times than attempts allow")
        v = seq.pop(0)
        if isinstance(v, Exception):
            raise v
        return v
    return _call, calls


class TestALiveSeatAnswers:
    def test_a_ready_reply_is_alive_on_the_first_attempt(self, AL):
        r = AL.probe_seat("s", lambda: "Ready!")
        assert r.alive is True and r.attempts_used == 1

    def test_the_token_is_matched_case_insensitively(self, AL):
        assert AL.probe_seat("s", lambda: "ready").alive is True
        assert AL.probe_seat("s", lambda: "READY!").alive is True

    def test_a_ready_inside_a_longer_reply_still_counts(self, AL):
        r = AL.probe_seat("s", lambda: "Sure thing. Ready!")
        assert r.alive is True

    def test_a_seat_recovering_on_the_third_attempt_is_alive(self, AL):
        """The founder's '3 attempts' exists for exactly the transient case."""
        call, counter = _counter(["", "", "Ready!"])
        r = AL.probe_seat("s", call, attempts=3)
        assert r.alive is True and r.attempts_used == 3
        assert counter["n"] == 3


class TestADeadSeatDoesNot:
    def test_an_empty_reply_is_not_alive(self, AL):
        r = AL.probe_seat("s", lambda: "", attempts=3)
        assert r.alive is False and r.attempts_used == 3

    def test_a_raising_route_is_not_alive_and_names_the_exception(self, AL):
        def boom():
            raise ConnectionError("network is down")
        r = AL.probe_seat("s", boom, attempts=2)
        assert r.alive is False
        assert any("ConnectionError" in x for x in r.replies), (
            f"the operator is not told why the route is dead: {r.replies}")

    def test_a_wrong_but_non_empty_reply_is_not_alive(self, AL):
        """THE KEY TEST. 'Non-empty' has already fooled this project once."""
        for bad in ("[HTTP Error 401]", "Usage limit reached.",
                    "Suite still running, will report back shortly."):
            r = AL.probe_seat("s", lambda b=bad: b, attempts=1)
            assert r.alive is False, (
                f"{bad!r} was accepted as an aliveness answer; the criterion has "
                f"collapsed back to 'the route returned something'")

    def test_attempts_are_bounded(self, AL):
        call, counter = _counter(["", "", "", ""])
        AL.probe_seat("s", call, attempts=3)
        assert counter["n"] == 3, (
            f"the probe made {counter['n']} calls for a 3-attempt budget")


class TestTheRefusal:
    def test_all_alive_is_no_refusal(self, AL):
        res = {"a": AL.probe_seat("a", lambda: "Ready!")}
        assert AL.refusal_for(res) is None

    def test_every_dead_seat_is_named(self, AL):
        res = {"a": AL.probe_seat("a", lambda: "Ready!"),
               "b": AL.probe_seat("b", lambda: "", attempts=1),
               "c": AL.probe_seat("c", lambda: "", attempts=1)}
        msg = AL.refusal_for(res)
        assert msg and "b" in msg and "c" in msg
        assert "2 of 3" in msg

    def test_the_refusal_does_not_reduce_the_roster(self, AL):
        """A probe that pruned the roster would be an automated benching
        mechanism, which `feedback_no_benching` forbids."""
        res = {"a": AL.probe_seat("a", lambda: "Ready!"),
               "b": AL.probe_seat("b", lambda: "", attempts=1)}
        msg = AL.refusal_for(res)
        assert "never benched" in msg or "NOT reduced" in msg
        assert len(res) == 2, "the probe mutated the roster it was handed"


class TestTheDispatcherRunsIt:
    def test_the_panel_calls_the_probe(self):
        tree = ast.parse(PANEL.read_text(encoding="utf-8"))
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
                 and (getattr(n.func, "id", None)
                      or getattr(n.func, "attr", None))
                 == "_refuse_if_a_seat_is_not_alive"]
        assert calls, (
            "confer_maths_panel never calls the aliveness probe, so it is a module "
            "nothing reaches")

    def test_the_probe_runs_BEFORE_the_sandboxes_are_built(self):
        """ORDERING IS THE WHOLE SAVING. Sandbox build is 6.53 s and 606 MB per
        seat. A probe placed after it saves none of that, and the point of the
        probe is to spend nothing before establishing the route works."""
        src = PANEL.read_text(encoding="utf-8")
        tree = ast.parse(src)
        probe_line = min(
            n.lineno for n in ast.walk(tree) if isinstance(n, ast.Call)
            and (getattr(n.func, "id", None) or getattr(n.func, "attr", None))
            == "_refuse_if_a_seat_is_not_alive")
        build_lines = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Call)
                       and getattr(n.func, "attr", None) == "build"
                       and getattr(getattr(n.func, "value", None), "id", "")
                       == "panel_sandbox"]
        in_main = [ln for ln in build_lines if ln > probe_line - 400]
        assert in_main, "no panel_sandbox.build call found to order against"
        assert probe_line < max(in_main), (
            f"the aliveness probe at line {probe_line} runs AFTER the sandbox "
            f"build at {max(in_main)}, so it saves none of the per-seat cost")

    def test_a_probe_that_cannot_load_refuses(self):
        """Same trap as the POST one level up: swallowing a load error and going on."""
        src = PANEL.read_text(encoding="utf-8")
        i = src.index("def _refuse_if_a_seat_is_not_alive")
        body = src[i:i + 2400]
        assert "could not be loaded" in body and "return 2" in body, (
            "a probe that fails to load does not refuse, so a broken probe passes")


class TestTheProbeIsCheap:
    def test_the_prompt_is_one_short_line(self, AL):
        assert "\n" not in AL.PROBE_PROMPT
        assert len(AL.PROBE_PROMPT) < 80, (
            f"the probe prompt is {len(AL.PROBE_PROMPT)} characters; its cheapness "
            f"is the reason it exists")

    def test_the_caller_builder_caps_output_tokens(self, AL, monkeypatch):
        """Capped, or a confused seat could return a full essay to a 1-word question; and with the room the
        runner's own probe gives, or a seat that thinks first ends without its word. RUN, not read, since
        2026-12-28: the text this test looked for (a room of 16) was the fault itself."""
        monkeypatch.syspath_prepend(str(REPO / "bench"))
        monkeypatch.setattr(sys, "argv", ["confer_maths_panel"])
        spec = importlib.util.spec_from_file_location("panel_that_probes", PANEL)
        panel = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(panel)
        asked = []
        for name in ("call_claude_cli", "call_openrouter", "call_deepseek", "call_moonshot"):
            monkeypatch.setattr(panel, name, lambda *a, **k: asked.append(k["max_tokens"]) or "Ready!")
        for route in ("claude_cli", "openrouter", "deepseek", "moonshot"):
            assert panel._probe_caller("m", route, AL.PROBE_PROMPT, 60)() == "Ready!"
        assert asked == [AL.ROOM_TOKENS] * 4 and 4096 <= AL.ROOM_TOKENS <= 16384


class TestEveryRunnerAdoptsIt:
    """THE FOUNDER'S RULING, 2026-10-06: *"the simple aliveness probe was my idea,
    right? We should adopt this for all our runners going forward too."*

    It was his idea. The panel dispatcher got it first; this holds the second half,
    the experiment runner in reference_runner_v3.
    """

    def test_the_experiment_runner_calls_the_probe(self):
        src = (REPO / "bench" / "reference_runner_v3.py").read_text(encoding="utf-8")
        calls = [n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Call)
                 and (getattr(n.func, "id", None)
                      or getattr(n.func, "attr", None))
                 == "_refuse_if_a_route_is_dead"]
        assert calls, (
            "reference_runner_v3 never calls the aliveness probe, so the ruling "
            "reaches the panel dispatcher only")

    def test_it_is_asked_after_every_check_that_costs_nothing(self, tmp_path):
        """The question is the first that costs money, and it came first: a run whose text was missing
        had paid for it (2026-12-28). In a process of its own, because a run sets the module's switches."""
        played = """
import sys, types
import bench.reference_runner_v3 as R
from live_dispatch_policy import install_paid_tripwire
install_paid_tripwire()
asked = []
R._refuse_if_a_route_is_dead = lambda *a: asked.append(a) or {"status": "REFUSED_DEAD_ROUTE"}
seat = R.ModelConfig(label="CC2", model_id="x", api="claude_cli", role="player", system_prompt_path="x",
                     timeout=60, max_retries=1)
def run(text):
    return R.run_experiment(types.SimpleNamespace(models=[seat], logs_dir=R.Path(sys.argv[1])), "",
                            R.RunnerConfig(experiment_name="played", models=["CC2"], test_article=text, routing_enabled=True,
                                           falsifier_gate_enabled=True, apply_fixes_back_enabled=False))
try:
    run("docs/there_is_no_such_text.md")
except Exception as e:
    print("WITHOUT ITS TEXT", type(e).__name__, len(asked))
print("WITH ITS TEXT", run("docs/GLOSSARY.md")["status"], len(asked))
"""
        r = subprocess.run([sys.executable, "-B", "-c", played, str(tmp_path)], cwd=REPO, capture_output=True,
                           text=True, timeout=120, env={**os.environ, "CDSFL_SHADOW_LOG_DIR": str(tmp_path),
                                                        "PYTHONPATH": f"{REPO}:{REPO / 'bench'}"})
        said = [ln for ln in r.stdout.splitlines() if ln.startswith("WITH")]
        assert said == ["WITHOUT ITS TEXT FileNotFoundError 0", "WITH ITS TEXT REFUSED_DEAD_ROUTE 1"], r.stdout + r.stderr

    def test_a_simulated_seat_is_SKIPPED_not_failed(self, AL):
        """A FALSE GREEN IS WORSE THAN NO CHECK, and the inverse error would be
        worse still: treating an unprobeable seat as dead refuses every simulated
        run. The simulated dispatch is installed by monkeypatching the real call
        functions, so a probe would be answered by the shim."""
        assert AL.caller_for("sim", "anything") is None
        assert "sim" in AL.UNPROBEABLE_APIS

        class _M:
            def __init__(self, label):
                self.label, self.api, self.model_id = label, "sim", "sim"
        results, skipped = AL.probe_models([_M("A-SIM"), _M("B-SIM")])
        assert results == {} and skipped == ["A-SIM", "B-SIM"]
        assert AL.refusal_for(results) is None, (
            "an all-simulated roster was refused, which would block every "
            "simulated run")

    def test_an_all_simulated_run_proceeds(self):
        """EXECUTED against the real runner, not reasoned about."""
        import bench.reference_runner_v3 as R

        class _EC:
            def __init__(self, models):
                self.models = models
        sim = [R.ModelConfig(label=f"{n}-SIM", model_id="sim", api="sim",
                             role="player", system_prompt_path="x",
                             timeout=60, max_retries=1)
               for n in ("A", "B")]
        cfg = R.RunnerConfig(experiment_name="t", models=["A-SIM", "B-SIM"])
        assert R._refuse_if_a_route_is_dead(_EC(sim), cfg) is None

    def test_an_empty_roster_proceeds(self):
        import bench.reference_runner_v3 as R

        class _EC:
            models = []
        assert R._refuse_if_a_route_is_dead(_EC(), None) is None

    def test_every_real_route_has_a_probe_caller(self, AL):
        """An unknown route must NOT pass unprobed. The runner dispatches on these
        5 api values (bench/decomposed_dispatch.py), so each needs a caller."""
        for api in ("claude_cli", "openrouter", "deepseek", "google",
                    "codex_exec"):
            assert AL.caller_for(api, "m") is not None, (
                f"api {api!r} has no aliveness caller, so a run on that route "
                f"would start unprobed")

    def test_a_model_that_thinks_first_has_room_for_its_word(self, AL, monkeypatch):
        """With room for 16 tokens it ends before its 1st word, and the paid run is refused at its start. It is
        asked at the level the run asks for, so that a level which a service does not take is found here."""
        sys.path.insert(0, str(REPO / "bench"))
        import experiment_11_orchestrator as seats
        asked = []
        for name in ("call_openrouter", "call_claude_cli"):
            monkeypatch.setattr(seats, name, lambda *a, **k: asked.append(k) or "Ready!")
        models = seats.load_default_config().models
        results, skipped = AL.probe_models(models)
        assert len(results) == len(models) == len(asked) and not skipped
        assert AL.refusal_for(results) is None
        assert [k.get("extra_body") or k.get("effort") for k in asked] == [m.extra_body or m.effort for m in models]
        assert min(k["max_tokens"] for k in asked) >= 4096

    def test_the_run_records_whom_it_asked_for_a_sign_of_life(self, AL, monkeypatch, tmp_path):
        """Its 4 paid requests stood in the meter under "not known", with their price (rehearsal of 2026-12-29)."""
        sys.path.insert(0, str(REPO / "bench"))
        import cost_ledger
        import experiment_11_orchestrator as seats
        monkeypatch.setenv(cost_ledger.CALLS, str(tmp_path))
        monkeypatch.setattr(seats, "call_openrouter",
                            lambda *a, **k: cost_ledger.note("request", usage={"cost": 0.01}) or "Ready!")
        [model] = [m for m in seats.load_default_config().models if m.label == "Codex"]
        assert AL.probe_models([model])[0]["Codex"].alive
        assert cost_ledger.meter(tmp_path).split("\n")[0].startswith("    Codex     1 calls, 0 without an answer, 0 cut off")
        assert "not known" not in cost_ledger.meter(tmp_path) and cost_ledger.meter(tmp_path).endswith("together  $0.01")

    def test_an_unknown_route_raises_rather_than_passing(self, AL):
        """A route nobody wrote a probe for must fail loudly, not silently pass."""
        c = AL.caller_for("some_new_vendor_api", "m")
        assert c is not None, "an unknown api returned None, which means 'skip'"
        with pytest.raises(Exception) as ei:
            c()
        assert "no aliveness route" in str(ei.value)

    def test_a_probe_that_cannot_load_refuses_in_the_runner(self):
        src = (REPO / "bench" / "reference_runner_v3.py").read_text(encoding="utf-8")
        i = src.index("def _refuse_if_a_route_is_dead")
        body = src[i:i + 3000]
        assert "REFUSED_ALIVENESS_UNAVAILABLE" in body, (
            "a probe that fails to load does not refuse the run, so a broken "
            "probe passes")
