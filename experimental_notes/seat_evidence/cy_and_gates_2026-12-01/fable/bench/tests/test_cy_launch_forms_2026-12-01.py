# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'cy_and_gates_2026-12-01', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 7025a77d4d2bd0257f328eb36989423fc266287637acac3b103078294d9d4b87
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The cy pause holds for every launch FORM, and the runner enforces it itself.

Panel round 2026-12-01, fable seat. The gate in hooks/chunk_the_board.py parses
shell text; 3 launch forms are opaque to any such parser. So the pause is ALSO
the runner's own default, and this guard drives both through the producer
`scripts/cy_gate_launch_forms_2026-12-01.py` -- on the REPOSITORY copy of the
gate, so it holds in a fresh clone.
"""
from __future__ import annotations

import importlib.util
import pathlib

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]


def _load(rel: str, name: str):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def forms():
    return _load("scripts/cy_gate_launch_forms_2026-12-01.py", "_cy_forms")


def test_no_launch_form_sweeps_and_no_legitimate_command_is_refused(forms, capsys):
    rc = forms.main([])
    out = capsys.readouterr().out
    assert rc == 0 and "FALSIFIED" not in out, out[-1500:]
    assert "launches the RUNNER sweeps unpaused: 0 of" in out


def test_every_command_the_gate_recommends_passes_the_gate(forms):
    """A refusal message that names a command the gate refuses is a dead end."""
    gate = _load("hooks/chunk_the_board.py", "_cy_gate")
    for text in (gate.CY_MESSAGE, gate.MESSAGE):
        for line in text.splitlines():
            cmd = line.split("#")[0].strip()
            if "python3 scripts/chunked_" in cmd and "<index>" not in cmd:
                assert forms.drive(REPO / "hooks" / "chunk_the_board.py", cmd) == 0, cmd


@pytest.mark.parametrize("flag,sweep,only,start,want", [
    (False, False, (), 1, True),      # the command of 2026-12-01: now pauses
    (True, False, (), 1, True),
    (False, True, (), 1, False),      # a deliberate sweep
    (False, False, (41,), 1, False),  # a repair re-check
    (False, False, (), 41, False),    # a resume
    (True, True, (41,), 41, True),    # the flag always wins
])
def test_the_runner_pauses_unless_a_sweep_is_asked_for(flag, sweep, only, start, want):
    runner = _load("scripts/chunked_suite_2026-11-30.py", "_cy_runner")
    assert runner.pauses_on_first_failure(flag, sweep, only, start) is want


def test_the_quota_and_the_peak_rule_have_a_caller():
    """Both were defined and tested with NO CALLER in main()."""
    import ast
    src = (REPO / "scripts/chunked_suite_2026-11-30.py").read_text(encoding="utf-8")
    main = next(n for n in ast.parse(src).body
                if isinstance(n, ast.FunctionDef) and n.name == "main")
    called = {n.func.id for n in ast.walk(main)
              if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    assert {"founder_quota_ceiling", "chunk_size_for_peak"} <= called, called
