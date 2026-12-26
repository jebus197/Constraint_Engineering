#!/usr/bin/env python3
"""The spend-gate both paid launchers share: a RED suite record stops a dispatch.

FOUNDER, 2026-09-20, approving this as 1 of 3 items: the launchers should
consult the suite record before dispatching. 4 of the 6 seats are paid.

WHY A RED SUITE IS A SPEND QUESTION AND NOT A HOUSEKEEPING ONE. This project
has twice paid for a round it could not use. On 2026-09-05, 16 of 17 tool calls
errored and the errors were read as results. On 2026-09-10 a brief carried a
gamma figure wrong in its 3rd decimal and 2 seats spent part of their round on
it. A red suite is the cheapest available statement that the harness the seats
are about to reason over does not presently do what it says.

THE ASYMMETRY IS THE DESIGN, and it is what keeps the gate switched on. A record
1 commit behind HEAD is STALE, which is the normal condition of every record
after every save, and refusing on that would refuse nearly every dispatch. A RED
record is a positive claim that something is broken. A MISSING record is neither,
and unknown is not a licence to spend.

ONE IMPLEMENTATION, TWO CALLERS. `suite_record.gate` is called by
`bench/confer_maths_panel_2026-09-05.py` and by `reference_runner_v3.run_preflight`.
2 copies of a rule drift, and a drifted gate is worse than no gate: it reads as
protection that is not there. Both call sites are executed below, not read.

Every case below is EXECUTED against the real function with a real record file.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PANEL = ROOT / "bench" / "confer_maths_panel_2026-09-05.py"

GREEN = {"command": "python3 -m pytest bench/tests/ -q --netguard-strict",
         "commit": "abc1234", "when": "2026-09-20T02:00:00+01:00", "exit_code": 0,
         "tree_clean_at_record_time": True, "passed": 8011, "failed": 0,
         "skipped": 5, "xfailed": 1, "seconds": 1399.53}
RED = {**GREEN, "exit_code": 1, "passed": 8029, "failed": 5}


@pytest.fixture
def panel(monkeypatch, tmp_path):
    """The real dispatcher module, with its suite record pointed at a temp file.

    Imported by path rather than by name so this file does not depend on the
    package layout, and dispatched nothing: the gate under test runs before any
    seat is built.
    """
    sys.path.insert(0, str(ROOT / "bench"))
    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location("panel_under_test", PANEL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    import suite_record
    monkeypatch.setattr(suite_record, "RECORD", tmp_path / "suite_record.json")
    monkeypatch.delenv("PANEL_SUITE_UNCHECKED", raising=False)

    #: THE PREMISE, NOW STATED INSTEAD OF INHERITED (2026-09-28). This gate
    #: protects a SPEND, and its own refusal message says so: with 0 paid seats it
    #: prints "there is no spend to protect. Proceeding." These tests used to get a
    #: paid roster for free, because the module's default was ALL 6 SEATS, 5 of them
    #: paid -- the very default the founder's 2026-09-28 ruling removed, since it
    #: made the expensive path the one you got by forgetting an environment
    #: variable. When the default became the 2 free seats, every refusal case here
    #: stopped raising: correctly, because nothing was at risk.
    #:
    #: So the roster is pinned EXPLICITLY. Nothing asserted below is weakened --
    #: the gate is still driven with a real record file and a real spend at stake.
    #: `TestTheGateIsAnUnconditionalNoOpWithoutSpend` guards the other half.
    monkeypatch.setattr(mod, "MODELS", [
        ("cx",    "openai/gpt-5.3-codex", "openrouter"),  # PAID -- the spend at risk
        ("cc2",   "opus",                 "claude_cli"),
        ("fable", "fable",                "claude_cli"),
    ])
    return mod, suite_record


def _write(rec, data):
    rec.RECORD.write_text(json.dumps(data), encoding="utf-8")


class TestAGreenRecordLetsTheDispatchProceed:
    """ANTI-VACUITY. A gate that refuses everything is not a gate."""

    def test_green_returns_without_raising(self, panel, capsys):
        mod, rec = panel
        _write(rec, GREEN)
        mod._refuse_if_the_suite_state_is_unknown()
        assert "GREEN" in capsys.readouterr().out

    def test_green_but_stale_still_proceeds_and_says_so(self, panel, capsys):
        """Every commit ages the record. Refusing on age would refuse nearly
        every dispatch, and a gate that refuses everything gets switched off."""
        mod, rec = panel
        _write(rec, {**GREEN, "commit": "0000000"})
        mod._refuse_if_the_suite_state_is_unknown()
        out = capsys.readouterr().out
        assert "GREEN" in out
        assert "0000000" in out, "a stale green record did not report its age"


class TestARedRecordStopsTheSpend:

    def test_red_raises_SystemExit_2(self, panel):
        mod, rec = panel
        _write(rec, RED)
        with pytest.raises(SystemExit) as e:
            mod._refuse_if_the_suite_state_is_unknown()
        assert e.value.code == 2

    def test_the_refusal_names_the_failure_count_and_the_repair_command(self, panel, capsys):
        mod, rec = panel
        _write(rec, RED)
        with pytest.raises(SystemExit):
            mod._refuse_if_the_suite_state_is_unknown()
        err = capsys.readouterr().err
        assert "5 failed" in err
        assert "suite_record.py record" in err, (
            "the refusal does not tell the operator how to clear it, which is "
            "how a gate becomes something people route around")
        assert "PANEL_SUITE_UNCHECKED=1" in err


class TestAMissingRecordIsUnknownNotGreen:

    def test_no_record_raises(self, panel):
        mod, rec = panel
        assert not rec.RECORD.exists()
        with pytest.raises(SystemExit) as e:
            mod._refuse_if_the_suite_state_is_unknown()
        assert e.value.code == 2

    def test_an_unreadable_record_raises_rather_than_passing(self, panel):
        """A failed lookup is a failed lookup. It is never a green suite."""
        mod, rec = panel
        rec.RECORD.write_text("{not json", encoding="utf-8")
        with pytest.raises(SystemExit):
            mod._refuse_if_the_suite_state_is_unknown()


class TestTheOverrideIsDeliberateAndLoud:

    def test_the_env_var_lets_a_red_record_through(self, panel, monkeypatch, capsys):
        mod, rec = panel
        _write(rec, RED)
        monkeypatch.setenv("PANEL_SUITE_UNCHECKED", "1")
        mod._refuse_if_the_suite_state_is_unknown()
        err = capsys.readouterr().err
        assert "dispatching anyway" in err, (
            "an override that is silent turns a deliberate decision into an "
            "invisible one")

    def test_the_override_says_what_it_is_overriding(self, panel, monkeypatch, capsys):
        mod, rec = panel
        _write(rec, RED)
        monkeypatch.setenv("PANEL_SUITE_UNCHECKED", "1")
        mod._refuse_if_the_suite_state_is_unknown()
        assert "exit code 1" in capsys.readouterr().err


class TestItIsWiredIntoTheOnlyPathToAPaidSeat:

    def test_main_calls_it(self):
        import ast
        tree = ast.parse(PANEL.read_text(encoding="utf-8"))
        main = next(n for n in tree.body
                    if isinstance(n, ast.FunctionDef) and n.name == "main")
        assert any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                   and n.func.id == "_refuse_if_the_suite_state_is_unknown"
                   for n in ast.walk(main)), (
            "main() no longer calls the suite gate, so it guards nothing")

    def test_it_runs_before_any_sandbox_is_built(self):
        """Order matters: a copy is 6.53 s and 606 MB per seat, measured. The
        refusal must land before that cost, not after it."""
        import ast
        tree = ast.parse(PANEL.read_text(encoding="utf-8"))
        main = next(n for n in tree.body
                    if isinstance(n, ast.FunctionDef) and n.name == "main")
        gate_line = build_line = None
        for n in ast.walk(main):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) \
                    and n.func.id == "_refuse_if_the_suite_state_is_unknown":
                gate_line = n.lineno
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) \
                    and n.func.attr == "build" and build_line is None:
                build_line = n.lineno
        assert gate_line is not None and build_line is not None
        assert gate_line < build_line, (
            f"the suite gate is at line {gate_line}, after the first sandbox "
            f"build at {build_line}; it would refuse only after paying the copy cost")


class TestTheExperimentRunnerUsesTheSameGate:
    """`run_preflight` dispatches a connectivity probe to EVERY configured
    model, which is a paid call on every paid route. The suite check therefore
    has to sit above that probe, not beside it."""

    @pytest.fixture
    def runner(self, monkeypatch, tmp_path):
        sys.path.insert(0, str(ROOT / "bench"))
        sys.path.insert(0, str(ROOT / "scripts"))
        import reference_runner_v3 as rr
        import suite_record
        monkeypatch.setattr(suite_record, "RECORD", tmp_path / "suite_record.json")
        monkeypatch.delenv("RUNNER_SUITE_UNCHECKED", raising=False)
        return rr, suite_record

    @staticmethod
    def _configs(apis):
        """A roster and the cfg that selects it, as run_preflight reads them."""
        class _M:
            def __init__(self, label, api):
                self.label, self.api = label, api

        class _Exp:
            pass

        class _Cfg:
            pass

        exp, cfg = _Exp(), _Cfg()
        #: ★ REAL REGISTERED SEAT NAMES, 2026-11-30. These were `S0`, `S1`, ...
        #: and a NEWER mechanism than this test -- the POLICY PREFLIGHT, which
        #: refuses an unregistered seat -- correctly rejected them:
        #:   seat 'S0' -> model config 'S0': FileNotFoundError:
        #:   bench/cdsfl_registry/models/S0.toml
        #: So `test_an_all_FREE_roster_is_not_gated_even_on_a_red_record` failed
        #: while the suite gate it tests was working perfectly. The guard was
        #: accusing correct code, which is the 9-of-36 pattern this project
        #: measured on 2026-10-28.
        #:
        #: ★ AND 3 SIBLING TESTS WERE PASSING FOR THE WRONG REASON. They assert
        #: `run_preflight is False` on a red record with a paid seat, and the
        #: policy preflight was refusing their synthetic seats BEFORE the suite
        #: gate was consulted -- so they would have passed with the suite gate
        #: deleted entirely. Using registered names restores what they test.
        #:
        #: Each api is paired with a seat that genuinely carries it, so a label
        #: here resolves to `bench/cdsfl_registry/models/<name>.toml`.
        _FOR_API = {"claude_cli": ["Fable", "opus_4_6"],
                    "openrouter": ["codex_5_3", "chatgpt_5_4", "gemini_3_1_pro"],
                    "deepseek": ["deepseek_v3"]}
        _used: dict = {}
        names = []
        for api in apis:
            pool = _FOR_API.get(api)
            assert pool, (
                f"no registered seat is known for api {api!r}; add one to "
                f"_FOR_API rather than fabricating a label the policy preflight "
                f"will refuse")
            i = _used.get(api, 0)
            assert i < len(pool), (
                f"{len(apis)} seats asked for api {api!r} and only {len(pool)} "
                f"registered seat(s) carry it")
            _used[api] = i + 1
            names.append(pool[i])
        exp.models = [_M(n, api) for n, api in zip(names, apis)]
        cfg.models = [m.label for m in exp.models]
        return exp, cfg

    @staticmethod
    def _seat_names(apis):
        """The labels `_configs` will produce, so a test can assert on them."""
        _FOR_API = {"claude_cli": ["Fable", "opus_4_6"],
                    "openrouter": ["codex_5_3", "chatgpt_5_4", "gemini_3_1_pro"],
                    "deepseek": ["deepseek_v3"]}
        used: dict = {}
        out = []
        for api in apis:
            i = used.get(api, 0)
            used[api] = i + 1
            out.append(_FOR_API[api][i])
        return out

    def test_every_seat_this_file_builds_is_actually_registered(self):
        """ANTI-VACUITY, and the reason this whole fixture changed.

        A fabricated seat name makes the POLICY preflight refuse before the
        SUITE gate is reached, so a test expecting a refusal passes without the
        gate under test doing anything at all. Every label this file can build
        must therefore resolve to a real registry entry, checked on disk.
        """
        reg = ROOT / "bench" / "cdsfl_registry" / "models"
        assert reg.is_dir(), f"{reg} is cited here and does not exist"
        for api in ("claude_cli", "openrouter", "deepseek"):
            for name in self._seat_names([api] * 1):
                assert (reg / f"{name}.toml").is_file(), (
                    f"seat {name!r} is in _FOR_API and has no registry entry, so "
                    f"the policy preflight would refuse it and every test using "
                    f"it would pass for the wrong reason")

    def test_a_red_record_makes_preflight_return_False_when_seats_are_paid(self, runner):
        rr, rec = runner
        _write(rec, RED)
        exp, cfg = self._configs(["openrouter", "claude_cli"])
        assert rr.run_preflight(exp, "", cfg) is False, (
            "preflight passed with a red suite record and a paid seat, so the "
            "gate guards nothing")

    def test_a_missing_record_makes_preflight_return_False_when_seats_are_paid(self, runner):
        rr, rec = runner
        assert not rec.RECORD.exists()
        exp, cfg = self._configs(["deepseek"])
        assert rr.run_preflight(exp, "", cfg) is False

    def test_it_returns_False_rather_than_raising(self, runner):
        """main() reads the bool and exits 1 on it. A SystemExit escaping from
        inside preflight would bypass the runner's own abort message."""
        rr, rec = runner
        _write(rec, RED)
        exp, cfg = self._configs(["openrouter"])
        result = rr.run_preflight(exp, "", cfg)
        assert result is False and not isinstance(result, BaseException)

    #: ★ THIS TEST WAS RETARGETED ON 2026-12-09, AND THE REVERSAL IS STATED, NOT
    #: SLIPPED IN. Until then it was 1 test,
    #: `test_an_all_FREE_roster_is_not_gated_even_on_a_red_record`, asserting
    #: `run_preflight(...) is True` for an all-CLI roster on a RED record. The
    #: batch of 2026-12-08 added a VALIDITY refusal to `run_preflight` that does
    #: not depend on the paid-seat count, and from that moment this test was RED
    #: at the dispatch tree -- reported as CRITICAL and deliberately NOT edited
    #: by seat `fable` in round `batch_todays_fixes_2026-12-09_joint`, repaired
    #: by the same seat in joint round 2 when the brief asked for the repair.
    #:
    #: WHAT IT ASSERTED WAS 2 THINGS IN 1, and they have come apart:
    #:   1. the SPEND gate does not refuse a round with 0 paid seats, so the free
    #:      review that clears a red suite is never deadlocked (2026-09-20);
    #:   2. therefore an all-free EXPERIMENT starts on a red record.
    #: (1) is still true and still asserted, on `gate()` where it lives and on
    #: the preflight's own free path under a GREEN record. (2) is what the
    #: validity refusal exists to stop, so it is asserted in the new direction.
    #: IF THE 2026-09-20 RULING WAS MEANT TO COVER EXPERIMENT DRY RUNS, the
    #: repair belongs in `run_preflight` and this retarget must be reverted.
    def test_the_SPEND_gate_does_not_refuse_a_free_round_on_a_red_record(
            self, runner):
        """The deadlock of 2026-09-20: the suite was red BECAUSE task A8 was
        waiting on a Section P review, discharged by a free cc2-and-fable
        round. The spend gate must not refuse that round."""
        rr, rec = runner
        _write(rec, RED)
        rec.gate(spend="a free review round", paid_seats=0,
                 override_env="RUNNER_SUITE_UNCHECKED")   # must not raise

    def test_an_all_FREE_experiment_is_refused_on_VALIDITY_on_a_red_record(
            self, runner):
        """0 paid seats means there is no spend to protect. It does not mean the
        harness is verified, and nothing may be probed before that is known."""
        rr, rec = runner
        _write(rec, RED)
        exp, cfg = self._configs(["claude_cli", "claude_cli"])
        sent = []

        def _fake(mc, prompt, system):
            sent.append(mc.label)
            return "STATUS: OK\nMODEL: stub", 0.1

        import pytest as _pytest  # noqa: PLC0415
        mp = _pytest.MonkeyPatch()
        mp.setattr(rr, "dispatch_to_model", _fake)
        try:
            assert rr.run_preflight(exp, "", cfg) is False, (
                "an all-free experiment started on a RED record")
        finally:
            mp.undo()
        assert sent == [], (
            f"the validity refusal must sit ABOVE the probe; {sent} were probed")

    def test_an_all_FREE_roster_reaches_the_probe_when_the_record_is_valid(
            self, runner, monkeypatch):
        """ANTI-VACUITY for the refusal above, and the surviving half of the old
        test: with validity GREEN the free roster is passed to the probe."""
        rr, rec = runner
        monkeypatch.setattr(rec, "validity_refusal", lambda: None)
        _write(rec, RED)            # the SPEND gate still sees RED, and exempts
        exp, cfg = self._configs(["claude_cli", "claude_cli"])
        sent = []

        def _fake(mc, prompt, system):
            sent.append(mc.label)
            return "STATUS: OK\nMODEL: stub", 0.1

        monkeypatch.setattr(rr, "dispatch_to_model", _fake)
        assert rr.run_preflight(exp, "", cfg) is True, (
            "a round with 0 paid seats was refused by the SPEND gate")
        expected = self._seat_names(["claude_cli", "claude_cli"])
        assert sent == expected, (
            f"the gate should have passed the round to the probe; got {sent}, "
            f"expected the 2 registered free seats {expected}")

    def test_a_green_record_lets_preflight_reach_the_model_loop(self, runner,
                                                                monkeypatch):
        """ANTI-VACUITY: with no models configured the loop is empty and the
        answer is True. If green also returned False the gate would be a block,
        not a gate, and nothing would ever run."""
        import types
        rr, rec = runner
        _write(rec, GREEN)
        #: the slow files kept off the board have their own record and their own tests
        monkeypatch.setattr(rec, "tested_files_changed_since_the_suite", lambda _x: False)
        monkeypatch.setattr(rec, "_board_budget", lambda: types.SimpleNamespace(
            HARNESS_EXCLUDE=(),
            launch_precondition=lambda state_reader: (True, "a stand-in lane"),
            board_and_lane_state=lambda: (False, "no board was recorded")))
        exp, cfg = self._configs([])
        assert rr.run_preflight(exp, "", cfg) is True

    def test_the_gate_precedes_the_connectivity_dispatch(self):
        import ast
        src = (ROOT / "bench" / "reference_runner_v3.py").read_text(encoding="utf-8")
        tree = ast.parse(src)
        fn = next(n for n in ast.walk(tree)
                  if isinstance(n, ast.FunctionDef) and n.name == "run_preflight")
        gate_line = dispatch_line = None
        for n in ast.walk(fn):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) \
                    and n.func.attr == "gate":
                gate_line = n.lineno
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) \
                    and n.func.id == "dispatch_to_model" and dispatch_line is None:
                dispatch_line = n.lineno
        assert gate_line and dispatch_line and gate_line < dispatch_line, (
            f"the suite gate is at line {gate_line} and the paid connectivity "
            f"probe at {dispatch_line}; the gate must come first")


class TestAFreePanelRoundIsNotGated:
    """The same rule on the panel side, where PANEL_ONLY=cc2,fable is the
    ordinary way a free Section P round is dispatched."""

    def test_zero_paid_seats_proceeds_on_a_red_record(self, panel, capsys):
        mod, rec = panel
        _write(rec, RED)
        rec.gate(spend="panel (0 of 2 seats paid)",
                 override_env="PANEL_SUITE_UNCHECKED", paid_seats=0)
        err = capsys.readouterr().err
        assert "0 paid seats" in err and "Proceeding" in err

    def test_one_paid_seat_still_refuses(self, panel):
        mod, rec = panel
        _write(rec, RED)
        with pytest.raises(SystemExit) as e:
            rec.gate(spend="panel (1 of 2 seats paid)",
                     override_env="PANEL_SUITE_UNCHECKED", paid_seats=1)
        assert e.value.code == 2

    def test_the_panel_passes_its_own_count_through(self):
        """Executed wiring: the call site must forward paid_seats, or the
        free-round exemption is unreachable from the dispatcher."""
        import ast
        tree = ast.parse(PANEL.read_text(encoding="utf-8"))
        calls = [n for n in ast.walk(tree)
                 if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                 and n.func.attr == "gate"]
        assert calls, "the panel no longer calls the shared gate"
        assert any(k.arg == "paid_seats" for c in calls for k in c.keywords), (
            "the panel calls the gate without paid_seats, so every free round "
            "is gated as though it spent money")


class TestTheGateIsAnUnconditionalNoOpWithoutSpend:
    """A free round proceeds on a red or missing record, and says why.

    ADDED 2026-09-28, alongside the ruling that made free-only the default. This
    is the path nearly every round now takes, so it is the path most in need of a
    guard: before today it was reached only by remembering `PANEL_ONLY`.

    It is NOT a licence to ignore a red suite. It is the statement that this
    particular gate exists to protect money, and that a round risking none of it
    is not the thing this gate was built to stop.
    """

    @pytest.fixture
    def free_panel(self, monkeypatch, tmp_path):
        sys.path.insert(0, str(ROOT / "bench"))
        sys.path.insert(0, str(ROOT / "scripts"))
        spec = importlib.util.spec_from_file_location("panel_free", PANEL)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        import suite_record
        monkeypatch.setattr(suite_record, "RECORD", tmp_path / "suite_record.json")
        monkeypatch.delenv("PANEL_SUITE_UNCHECKED", raising=False)
        monkeypatch.setattr(mod, "MODELS", [
            ("cc2", "opus", "claude_cli"), ("fable", "fable", "claude_cli"),
        ])
        return mod, suite_record

    def test_the_shipped_default_roster_carries_no_paid_seat(self):
        """The ruling, asserted on the module as shipped rather than on a patch."""
        spec = importlib.util.spec_from_file_location("panel_default", PANEL)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        paid = [m[0] for m in mod.MODELS if m[2] != "claude_cli"]
        assert paid == [], f"the default roster dispatches paid seat(s) {paid}"
        assert {m[0] for m in mod.MODELS} == set(mod.FREE_SEATS)

    def test_red_record_does_not_stop_a_free_round(self, free_panel, capsys):
        mod, rec = free_panel
        _write(rec, RED)
        mod._refuse_if_the_suite_state_is_unknown()
        err = capsys.readouterr().err
        assert "no spend to protect" in err, err

    def test_missing_record_does_not_stop_a_free_round(self, free_panel, capsys):
        mod, rec = free_panel
        assert not rec.RECORD.exists()
        mod._refuse_if_the_suite_state_is_unknown()
        assert "no spend to protect" in capsys.readouterr().err

    def test_but_one_paid_seat_restores_the_refusal(self, free_panel, monkeypatch):
        """ANTI-VACUITY for this class: the no-op is conditional on there being
        no spend, not on the gate having been disabled."""
        mod, rec = free_panel
        _write(rec, RED)
        monkeypatch.setattr(mod, "MODELS", [
            ("cx", "openai/gpt-5.3-codex", "openrouter"),
            ("cc2", "opus", "claude_cli"),
        ])
        with pytest.raises(SystemExit):
            mod._refuse_if_the_suite_state_is_unknown()
