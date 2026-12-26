# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_the_eight_items_2026-12-07', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b635069d16b1169747505a56a0966c2b00f53a639b2a520c204411ca65e8d3d7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""The SECOND `codex exec` spawn site is refused and probed too. 2026-12-07.

`scripts/suite_record.codex_exec_refusal_is_live` probed only
`experiment_11_orchestrator.dispatch`. `bench/decomposed_dispatch._decomposed_codex`
spawns `codex exec` per chunk and is reached from
`reference_runner_v3._multiturn_fallback` with the seat's PRIMARY api, never
through `dispatch`. Measured by the `fable` seat before the repair, with the
REAL tripwire installed: the gate returned "no seat can bill" for
`{codex_exec}` while `decomposed_dispatch(api="codex_exec")` reached
`subprocess.run(["codex", "exec", ...])`.

Constructed doubles only, as the sibling guard does and for its reason.
"""
from __future__ import annotations

import importlib.util
import pathlib
import socket
import sys
import types

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
_NAMES = ("experiment_11_orchestrator", "bench.experiment_11_orchestrator",
          "decomposed_dispatch", "bench.decomposed_dispatch")


@pytest.fixture
def sr():
    spec = importlib.util.spec_from_file_location(
        "_sr_probe_dd", REPO_ROOT / "scripts" / "suite_record.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def modules():
    """Hide the real modules for the test and put back EXACTLY what was there."""
    saved = {n: sys.modules.pop(n) for n in _NAMES if n in sys.modules}

    def install(name, **attrs):
        mod = types.ModuleType(name)
        for k, v in attrs.items():
            setattr(mod, k, v)
        sys.modules[name] = mod
        return mod

    yield install
    for n in _NAMES:
        sys.modules.pop(n, None)
    sys.modules.update(saved)


def _refusing_dispatch(*_a, **_k):
    raise RuntimeError("SIMULATED RUN ATTEMPTED A PAID DISPATCH via codex_exec")


def _orch(install):
    return install("experiment_11_orchestrator", dispatch=_refusing_dispatch,
                   call_codex=lambda **_k: None)


def test_absent_decomposed_module_leaves_the_dispatch_verdict(sr, modules):
    _orch(modules)
    ok, why = sr.codex_exec_refusal_is_live()
    assert ok is True and "not loaded" in why


def test_a_decomposed_route_that_refuses_is_covered(sr, modules):
    _orch(modules)

    def _dd(**k):
        assert k["api"] == "codex_exec" and list(k["chunks"]) == []
        raise RuntimeError("SIMULATED RUN ATTEMPTED A PAID DISPATCH via the "
                           "decomposed codex_exec subprocess route")
    modules("decomposed_dispatch", decomposed_dispatch=_dd)
    ok, why = sr.codex_exec_refusal_is_live()
    assert ok is True and "decomposed codex_exec route was PROBED" in why


@pytest.mark.parametrize("behaviour", ["returns", "other_error", "other_runtime",
                                       "not_callable"])
def test_a_decomposed_route_that_does_not_refuse_is_not_covered(
        sr, modules, behaviour):
    """★ THE HOLE. `dispatch` refuses, the decomposed route does not: the gate
    must NOT call a paid dispatch impossible."""
    _orch(modules)

    def _dd(**_k):
        if behaviour == "other_error":
            raise ValueError("empty")
        if behaviour == "other_runtime":
            raise RuntimeError("something else")
        return object()
    modules("decomposed_dispatch",
            decomposed_dispatch=None if behaviour == "not_callable" else _dd)
    ok, why = sr.codex_exec_refusal_is_live()
    assert ok is False
    assert "decomposed" in why


def test_the_gate_refuses_when_only_the_decomposed_route_is_open(sr, modules,
                                                               monkeypatch):
    _orch(modules)
    modules("decomposed_dispatch", decomposed_dispatch=lambda **_k: object())

    def _gai(host, *a, **k):
        raise RuntimeError("SIMULATED RUN ATTEMPTED A PAID DISPATCH to " + host)
    _gai._cdsfl_paid_tripwire = True
    monkeypatch.setattr(socket, "getaddrinfo", _gai)
    ok, why = sr.paid_dispatch_is_impossible({"openrouter", "codex_exec"})
    assert ok is False and "decomposed" in why


def test_the_real_decomposed_codex_refuses_before_its_spawn_loop():
    """Source-level and cheap: the refusal precedes the only `subprocess.run`
    in `_decomposed_codex`. The behavioural proof is the falsifier in the round
    record; importing the module here would cost the suite seconds for ever."""
    import ast
    src = (REPO_ROOT / "bench" / "decomposed_dispatch.py").read_text("utf-8")
    fn = next(n for n in ast.walk(ast.parse(src))
              if isinstance(n, ast.FunctionDef) and n.name == "_decomposed_codex")
    raises = [n.lineno for n in ast.walk(fn) if isinstance(n, ast.Raise)
              and "PAID DISPATCH" in ast.unparse(n)]
    spawns = [n.lineno for n in ast.walk(fn) if isinstance(n, ast.Call)
              and ast.unparse(n.func) == "subprocess.run"]
    assert raises and spawns and min(raises) < min(spawns)
    guard = next(n for n in fn.body if isinstance(n, ast.If)
                 and any(isinstance(m, ast.Raise) for m in n.body))
    assert "_cdsfl_paid_tripwire" in ast.unparse(guard.test)
