# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_the_seven_fixes_2026-12-05_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 224cc0dbac42530f8a330f1ccecbec44354e311373180cfa247981efee370607
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""An override variable set to a falsy-looking value does not override.

Tickets frx:9bd1603ededd (CDSFL_SWEEP_OK) and frx:9c6575cb000e (PANEL_STALE_OK).
Both were `bool(os.environ.get(...).strip())`, True for "0", "false" and "no".

HYPOTHESIS: with the pause disabled, the runner starts an unpaused sweep only
for a CDSFL_SWEEP_OK value outside CY_FALSY; PANEL_STALE_OK likewise.
FALSIFIED BY: the REAL runner process not refusing for any falsy value. The
values are DRIVEN through the process, not compared as tuples -- the earlier
repair of CDSFL_CHUNK_STOP_ON_FAIL compared 2 tuples for equality and left this
sibling variable broken.
"""
import ast
import importlib.util
import os
import pathlib
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
RUNNER = REPO / "scripts" / "chunked_suite_2026-11-30.py"
PANEL = REPO / "bench" / "confer_maths_panel_2026-09-05.py"
FALSY_VALUES = ["0", "00", "false", "False", "no", "off", "none", " 0 "]


def _launch(tmp_path, sweep_ok):
    env = {k: v for k, v in os.environ.items() if not k.startswith("CDSFL_")}
    env.update(CDSFL_CHUNK_STOP_ON_FAIL="0", CDSFL_CHUNK_LOGDIR=str(tmp_path))
    if sweep_ok is not None:
        env["CDSFL_SWEEP_OK"] = sweep_ok
    #: 1 trivial file by ABSOLUTE path, so a launch that is wrongly allowed
    #: costs 1 pytest of 1 test, and CDSFL_CHUNK=1 so the memory-ceiling
    #: refusal, which sits ABOVE the sweep check, is not what answers.
    inner = tmp_path / "test_inner_nothing.py"
    inner.write_text("def test_nothing():\n    assert True\n")
    lst = tmp_path / "files.txt"
    lst.write_text(str(inner) + "\n")
    env["CDSFL_CHUNK_FILES"] = str(lst)
    env["CDSFL_CHUNK"] = "1"
    return subprocess.run([sys.executable, str(RUNNER)], env=env, cwd=str(REPO),
                          capture_output=True, text=True, timeout=120)


@pytest.mark.parametrize("value", FALSY_VALUES + [None, ""])
def test_the_real_runner_refuses_an_unpaused_sweep(tmp_path, value):
    r = _launch(tmp_path, value)
    if "sits BELOW the peak expected" in r.stderr:
        pytest.skip("the memory-ceiling refusal answered first, so the sweep "
                    "check was not reached on this machine: " + r.stderr[:160])
    assert r.returncode == 2 and "this would sweep every chunk" in r.stderr, (
        f"CDSFL_SWEEP_OK={value!r} with the pause disabled was NOT refused: "
        f"rc={r.returncode} {r.stderr[-300:]}")


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_the_sweep_flag_is_read_by_the_function_the_runner_calls():
    m = _load(RUNNER, "_chunked_falsy")
    for v in FALSY_VALUES + [""]:
        assert m.deliberate_sweep({"CDSFL_SWEEP_OK": v}) is False, v
    assert m.deliberate_sweep({}) is False
    for v in ("1", "yes", "true", "deliberate"):
        assert m.deliberate_sweep({"CDSFL_SWEEP_OK": v}) is True, v
    src = RUNNER.read_text(encoding="utf-8")
    assert "_deliberate_sweep = deliberate_sweep()" in src
    assert 'bool(os.environ.get("CDSFL_SWEEP_OK"' not in src.replace(
        '`bool(os.environ.get("CDSFL_SWEEP_OK"', "")


def _panel_stale_ok():
    """Execute ONLY the real function's source: the module dispatches at import."""
    tree = ast.parse(PANEL.read_text(encoding="utf-8"))
    fn = next(n for n in tree.body
              if isinstance(n, ast.FunctionDef) and n.name == "panel_stale_ok")
    ns = {}
    exec(compile(ast.Module([fn], []), str(PANEL), "exec"), ns)    # noqa: S102
    return ns["panel_stale_ok"]


def test_panel_stale_ok_is_falsy_for_falsy_values():
    f = _panel_stale_ok()
    for v in FALSY_VALUES + [""]:
        assert f({"PANEL_STALE_OK": v}) is False, v
    assert f({}) is False and f({"PANEL_STALE_OK": "1"}) is True
    src = PANEL.read_text(encoding="utf-8")
    assert "if _stale and not panel_stale_ok():" in src
    assert '_os.environ.get("PANEL_STALE_OK", "").strip():' not in src
