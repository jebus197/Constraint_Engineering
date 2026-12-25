#!/usr/bin/env python3
"""`codex_exec` joins the tripwire's covered set only on a PROBED refusal. 2026-12-07.

IT CAN FAIL: `scripts/the_codex_exec_probe_mutations_2026-12-07.py` breaks it 5 ways.

THE QUESTION THIS ANSWERS -- `qs:366f5e4d1804`, raised by the `fable` seat about
its own fix: "ChatGPT and Codex carry a codex_exec secondary, so the dry-run arm
is refused on a red suite record again. I left codex_exec out of the covered set
on purpose: the gate does not probe the new dispatch refusal."

`scripts/suite_record._TRIPWIRE_COVERED_APIS` held `{openrouter, deepseek,
google}`. `codex_exec` was excluded because `codex exec` is a SUBPROCESS the
in-process `getaddrinfo` patch cannot see, and because the tripwire's refusal of
the openrouter PRIMARY was caught by the runner and escalated onto that
unprotected SECONDARY (`frx:844f741ac86e`). **That escalation was closed on
2026-12-06**: `bench/experiment_11_orchestrator.dispatch` raises on the
`codex_exec` branch whenever the marker is set. The reason for the exclusion
stopped being true and the exclusion did not.

WHY A PROBE AND NOT A NAME IN THE FROZENSET. `paid_dispatch_is_impossible`
records its own reason: a marker can be COPIED, because `functools.wraps`
propagates `__dict__`, so any later wrapper of the resolver inherits the
tripwire marker while refusing nothing -- a live billing hole found by a free
seat in round `cy_and_gates_2026-12-01`. Adding `codex_exec` to a frozenset
would be a SECOND COPY of a fact that lives in the orchestrator, and a drifted
gate reads as protection that is not there. `execute-do-not-grep`, applied to
the gate.

THE SAFETY ARGUMENT, which is the part to read twice. If the refusal has been
removed, `dispatch` falls through to `call_codex` and reaches a real vendor
through a subprocess -- a probe that bills is worse than no probe. So the probe
replaces `call_codex` with a sentinel for its own duration and restores it in a
`finally`. The 2 outcomes are then disjoint and NEITHER reaches a vendor: the
orchestrator's own RuntimeError means COVERED, the sentinel firing means NOT
COVERED.

MEASURED END TO END, 2026-12-07, against the REAL orchestrator with a real
marker installed: `codex_exec_refusal_is_live()` returned True, and
`paid_dispatch_is_impossible({openrouter, codex_exec, google, deepseek})` -- the
B20 dry-run arm's exact route set -- returned True with the reason "probed on
all 13 paid hosts ... no seat can bill". With the refusal removed it returned
False with "dispatch fell through to call_codex", and nothing was dispatched.

★ THIS GUARD USES CONSTRUCTED DOUBLES AND NEVER IMPORTS THE ORCHESTRATOR.
Importing it costs seconds and pulls a large module into the suite's namespace,
and the project's own rule is that a new guard adds its cost to every later run
for ever. The doubles exercise every branch of the probe, which the real module
cannot do -- it has only the one behaviour.
"""
from __future__ import annotations

import importlib.util
import pathlib
import socket
import sys
import types

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]


def _suite_record():
    """A FRESH module object per test, so one test's `sys.modules` edits cannot
    leak into another -- the recorded class `scoped state that outlives its
    scope masks what it guards`."""
    spec = importlib.util.spec_from_file_location(
        "_sr_probe", REPO_ROOT / "scripts" / "suite_record.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def sr():
    return _suite_record()


@pytest.fixture
def fake_orchestrator():
    """A stand-in registered under the orchestrator's import name.

    Removed in teardown whatever the test does, so no later guard sees a fake
    module under a real name.
    """
    created: list[str] = []

    def install(dispatch, with_call_codex=True):
        mod = types.ModuleType("experiment_11_orchestrator")
        mod.dispatch = dispatch
        if with_call_codex:
            def _call_codex(**_k):
                raise AssertionError(
                    "call_codex was reached: the probe let a dispatch through")
            mod.call_codex = _call_codex
        sys.modules["experiment_11_orchestrator"] = mod
        created.append("experiment_11_orchestrator")
        return mod

    yield install
    for name in created:
        sys.modules.pop(name, None)


class TestTheProbeFailsClosed:
    """Every unprobeable state must read as NOT covered: that is the direction
    that does not spend."""

    def test_no_orchestrator_loaded_is_not_covered(self, sr):
        sys.modules.pop("experiment_11_orchestrator", None)
        sys.modules.pop("bench.experiment_11_orchestrator", None)
        ok, why = sr.codex_exec_refusal_is_live()
        assert ok is False
        assert "not loaded" in why

    def test_a_module_without_dispatch_is_not_covered(self, sr,
                                                      fake_orchestrator):
        mod = fake_orchestrator(dispatch=lambda *a, **k: None)
        del mod.dispatch
        ok, why = sr.codex_exec_refusal_is_live()
        assert ok is False
        assert "no callable" in why

    def test_a_module_without_call_codex_is_not_covered(self, sr,
                                                        fake_orchestrator):
        """Without something to neutralise, the probe could reach a vendor."""
        fake_orchestrator(dispatch=lambda *a, **k: None, with_call_codex=False)
        ok, why = sr.codex_exec_refusal_is_live()
        assert ok is False
        assert "neutralise" in why

    def test_a_dispatch_that_returns_is_not_covered(self, sr,
                                                    fake_orchestrator):
        fake_orchestrator(dispatch=lambda *a, **k: ("fine", 0.0))
        ok, why = sr.codex_exec_refusal_is_live()
        assert ok is False
        assert "without refusing" in why

    def test_an_unrelated_runtime_error_is_not_covered(self, sr,
                                                       fake_orchestrator):
        def _boom(*a, **k):
            raise RuntimeError("something else went wrong")
        fake_orchestrator(dispatch=_boom)
        ok, why = sr.codex_exec_refusal_is_live()
        assert ok is False
        assert "rather than the tripwire" in why

    def test_an_unrelated_exception_is_not_covered(self, sr,
                                                   fake_orchestrator):
        def _boom(*a, **k):
            raise ValueError("bad config")
        fake_orchestrator(dispatch=_boom)
        ok, why = sr.codex_exec_refusal_is_live()
        assert ok is False
        assert "ValueError" in why


class TestTheProbeRecognisesARealRefusal:

    def test_the_tripwire_refusal_is_covered(self, sr, fake_orchestrator):
        def _refuse(config, *a, **k):
            assert config.api == "codex_exec"
            raise RuntimeError(
                "SIMULATED RUN ATTEMPTED A PAID DISPATCH for x via the "
                "codex_exec subprocess route")
        fake_orchestrator(dispatch=_refuse)
        ok, why = sr.codex_exec_refusal_is_live()
        assert ok is True
        assert "PROBED" in why

    def test_the_probe_never_reaches_call_codex_when_refusal_is_absent(
            self, sr, fake_orchestrator):
        """★ THE SAFETY PROPERTY. A dispatch that falls through must be caught
        by the sentinel, not by the real `call_codex`."""
        def _fall_through(config, *a, **k):
            import experiment_11_orchestrator as m
            return m.call_codex(user_prompt="x", cdsfl_directives="",
                                timeout=1, max_retries=0,
                                use_output_schema=False)
        fake_orchestrator(dispatch=_fall_through)
        ok, why = sr.codex_exec_refusal_is_live()
        assert ok is False
        assert "fell through to call_codex" in why

    def test_call_codex_is_restored_after_the_probe(self, sr,
                                                    fake_orchestrator):
        """The probe must not leave a sentinel behind in a live module."""
        def _refuse(*a, **k):
            raise RuntimeError("PAID DISPATCH refused")
        mod = fake_orchestrator(dispatch=_refuse)
        original = mod.call_codex
        sr.codex_exec_refusal_is_live()
        assert mod.call_codex is original


class TestTheGateUsesTheProbe:

    def test_codex_exec_alone_is_refused_when_unprobeable(self, sr):
        """With no orchestrator loaded, a codex_exec route must still refuse,
        and the reason must NAME the probe's verdict rather than a bare list."""
        sys.modules.pop("experiment_11_orchestrator", None)
        gai = socket.getaddrinfo
        try:
            def _tw(host, *a, **k):
                raise RuntimeError(f"PAID DISPATCH to {host}")
            _tw._cdsfl_paid_tripwire = True
            socket.getaddrinfo = _tw
            ok, why = sr.paid_dispatch_is_impossible({"codex_exec"})
        finally:
            socket.getaddrinfo = gai
        assert ok is False
        assert "not covered" in why and "not loaded" in why

    def test_codex_exec_is_admitted_once_probed_AND_switched_on(
            self, sr, fake_orchestrator, monkeypatch):
        """★ 2 CORRECTIONS TO THIS TEST, BOTH FROM THE 2026-12-07 FREE ROUND.

        1. THE DOUBLE WAS UNREALISTIC. It raised a bare "SIMULATED RUN
           ATTEMPTED A PAID DISPATCH", which the real `codex_exec` branch never
           emits -- the branch's message names the route. The `fable` seat found
           that the probe accepted ANY RuntimeError carrying those 2 words, so
           the TRIPWIRE'S OWN resolver refusal read as the BRANCH's: a
           `dispatch` that touched a paid host before reaching its branch was
           certified as refusing. The probe now requires `codex_exec` in the
           message too, and this double is aligned with its subject. Nothing is
           loosened -- the assertion is strictly harder to satisfy. `a stale
           test double makes a correct repair look broken`.

        2. THE COVERAGE IS OPT-IN NOW. Admitting `codex_exec` is a loosening
           that makes a COMMITTED board guard fail
           (`test_the_spend_gate_sees_every_route_2026-12-06.py`), so it is OFF
           by default pending his ruling on `qs:366f5e4d1804`. This test turns
           it on explicitly, which is what makes the admission path still
           reachable and therefore still tested.
        """
        monkeypatch.setenv("CDSFL_CODEX_EXEC_COVERED", "1")

        def _refuse(config, *a, **k):
            raise RuntimeError(
                f"SIMULATED RUN ATTEMPTED A PAID DISPATCH for {config.label} "
                f"via the codex_exec subprocess route, which the in-process "
                f"tripwire cannot see. Refusing rather than billing.")
        fake_orchestrator(dispatch=_refuse)
        gai = socket.getaddrinfo
        try:
            def _tw(host, *a, **k):
                raise RuntimeError(f"SIMULATED RUN ATTEMPTED A PAID DISPATCH "
                                   f"to {host}")
            _tw._cdsfl_paid_tripwire = True
            socket.getaddrinfo = _tw
            ok, why = sr.paid_dispatch_is_impossible(
                {"openrouter", "codex_exec", "google", "deepseek"})
        finally:
            socket.getaddrinfo = gai
        assert ok is True, why
        assert "no seat can bill" in why

    def test_the_switch_is_off_by_default_so_the_board_guard_holds(
            self, sr, fake_orchestrator, monkeypatch):
        """★ THE DEFAULT IS THE WHOLE POINT. With the switch unset, a probed and
        live refusal must NOT admit the route, and the reason must SAY that it
        was probed and withheld rather than that it failed -- a correct refusal
        recorded for a false reason is the shape `a fail-safe must not be
        recorded as a fact`."""
        monkeypatch.delenv("CDSFL_CODEX_EXEC_COVERED", raising=False)

        def _refuse(config, *a, **k):
            raise RuntimeError(
                f"SIMULATED RUN ATTEMPTED A PAID DISPATCH for {config.label} "
                f"via the codex_exec subprocess route")
        fake_orchestrator(dispatch=_refuse)
        gai = socket.getaddrinfo
        try:
            def _tw(host, *a, **k):
                raise RuntimeError(f"SIMULATED RUN ATTEMPTED A PAID DISPATCH "
                                   f"to {host}")
            _tw._cdsfl_paid_tripwire = True
            socket.getaddrinfo = _tw
            ok, why = sr.paid_dispatch_is_impossible({"openrouter", "codex_exec"})
        finally:
            socket.getaddrinfo = gai
        assert ok is False
        assert "coverage is OFF by default" in why, why
        assert "qs:366f5e4d1804" in why, why

    @pytest.mark.parametrize("value,on", [
        ("", False), ("0", False), ("false", False), ("off", False),
        ("none", False), ("1", True), ("yes", True), ("true", True),
    ])
    def test_a_falsy_switch_value_does_not_admit_the_loosening(self, sr,
                                                               value, on):
        """`PANEL_STALE_OK=0` overrode C1 until 2026-12-06 because the read was
        `bool(strip())`. A switch admitting a loosening must not repeat it."""
        assert sr.codex_exec_coverage_enabled(
            {"CDSFL_CODEX_EXEC_COVERED": value}) is on, value

    def test_no_tripwire_is_still_not_impossible(self, sr):
        """The unchanged base case: no marker means the gate behaves exactly as
        it did before this repair."""
        assert sr.paid_dispatch_is_impossible() == (False, "")
        assert sr.paid_dispatch_is_impossible({"openrouter"}) == (False, "")

    def test_an_unknown_route_is_still_refused(self, sr, fake_orchestrator):
        """Admitting codex_exec must not admit anything else."""
        def _refuse(*a, **k):
            raise RuntimeError("SIMULATED RUN ATTEMPTED A PAID DISPATCH")
        fake_orchestrator(dispatch=_refuse)
        gai = socket.getaddrinfo
        try:
            def _tw(host, *a, **k):
                raise RuntimeError(f"PAID DISPATCH to {host}")
            _tw._cdsfl_paid_tripwire = True
            socket.getaddrinfo = _tw
            ok, why = sr.paid_dispatch_is_impossible(
                {"codex_exec", "some_future_subprocess_route"})
        finally:
            socket.getaddrinfo = gai
        assert ok is False
        assert "some_future_subprocess_route" in why
