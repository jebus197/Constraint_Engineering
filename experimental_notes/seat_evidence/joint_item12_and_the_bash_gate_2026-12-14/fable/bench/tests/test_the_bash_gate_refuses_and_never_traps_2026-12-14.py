# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_item12_and_the_bash_gate_2026-12-14', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 85c3d05d86fb5d2e0024902eea792f35fbf2ea9fce43aec4c4df3399c9e2ea5e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# MATERIAL-IMPACT: DIRECTED -- his instruction of 2026-12-14, "the guard comes
# first", and panel brief `joint_item12_and_the_bash_gate_2026-12-14`, question
# 2.3: the first committed test over `hooks/bash_heavy_budget.py`.
"""The Bash budget gate must still REFUSE what it refuses, and must never trap a session.

WHY THIS FILE EXISTS BEFORE ANY EDIT TO THE GATE. `hooks/bash_heavy_budget.py`
shares an inode with the installed PreToolUse hook, so an edit IS the
deployment, and until 2026-12-14 no committed test named the file at all. A
broken edit has 2 outcomes and this file is aimed at both:

  * SILENTLY OFF. The hook's last line turns every exception into exit 0, and
    a file that does not parse exits 1, which the harness treats as a
    non-blocking error. Either way every later command is permitted and
    nothing says so. So the POSITIVE CONTROL below asserts a refusal: exit 2,
    for a command the gate must refuse, with a heavy process already running.
    A gate that has stopped refusing cannot pass it.
  * EVERYTHING REFUSED. A gate that returns 2 too readily blocks the command
    that would stop a wedged run -- recorded in the hook as defect (7). So a
    stop, a diagnosis and an ordinary command must each come back 0 while a
    heavy process is running.

IT IS GREEN ON THE GATE AS IT STOOD BEFORE THE REPAIR, deliberately. It pins
what an edit must NOT change. What the repair of 2026-12-14 ADDS is pinned by
the hook's own matrix, which `test_the_hooks_own_matrix_holds` runs.

★ IT CANNOT HANG THE MACHINE, BY CONSTRUCTION AND NOT BY CARE. Every decision
is made in this process with the process table and the derived budget replaced
by constants, and the module's own `subprocess` replaced by an object whose
`run` raises -- so a test that reached `ps` would fail rather than spawn. The
1 real process this file starts is the hook itself, on a command that is not
heavy, under a 30 s timeout. It never imports the project and never starts a
test runner.

Deliberately free of any test-framework import, so that each function can also
be called from a plain interpreter when running a test runner is itself the
hazard -- which, on 2026-12-14, it was.
"""
from __future__ import annotations

import ast
import contextlib
import importlib.util
import io
import json
import pathlib
import subprocess
import sys
import types

REPO = pathlib.Path(__file__).resolve().parents[2]
HOOK = REPO / "hooks" / "bash_heavy_budget.py"

#: 1 heavy process, as `_running_heavy()` would report it: (pid, elapsed, command).
RUNNING = [("4242", "01:00", "python3 -m pytest -q bench/tests")]

#: The dispatched matrix held 16 must-gate and 27 must-pass arms. An edit may
#: add arms and may never fall below these, or the matrix check passes on nothing.
FLOOR_GATE, FLOOR_PASS = 16, 27

MUST_REFUSE = (
    "python3 -m pytest -q bench/tests/",
    "git commit -m 'x'",
    "python3 scripts/dev_board_2026-11-26.py",
    "python3 -m pytest -q bench/tests/ | grep FAILED",
)
NEVER_REFUSE = (
    "pkill -f pytest",
    "kill -9 4242",
    'pgrep -fl "m pytest"',
    "ps aux | grep pytest",
    "vm_stat",
    "for p in $(pgrep -f pytest); do kill -9 $p; done",
)
ORDINARY = (
    "ls -la",
    "git status",
    "cat bench/logs/pytest.log",
    "python3 - <<'EOF'\nprint(1)\nEOF",
)


def _load():
    spec = importlib.util.spec_from_file_location("bash_heavy_budget_under_test", HOOK)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _decide(stdin_text: str, running=()) -> tuple:
    """(exit code, stderr) of the hook's `main()`, with NOTHING spawned."""
    mod = _load()

    def _no_process(*_a, **_k):
        raise AssertionError("the gate tried to start a process under test")

    mod._running_heavy = lambda: list(running)
    mod._derived = lambda: "derived budget replaced by a constant"
    mod.subprocess = types.SimpleNamespace(run=_no_process)
    err = io.StringIO()
    saved = sys.stdin
    sys.stdin = io.StringIO(stdin_text)
    try:
        with contextlib.redirect_stderr(err):
            code = mod.main()
    finally:
        sys.stdin = saved
    return code, err.getvalue()


def _payload(command: str) -> str:
    return json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})


def test_the_hook_source_parses():
    """A file that does not parse exits 1, and exit 1 does not block: gate off."""
    ast.parse(HOOK.read_text(encoding="utf-8"), filename=str(HOOK))


def test_the_hooks_own_matrix_holds():
    """`--self-check` was run by nothing. This is its first caller on the board."""
    mod = _load()
    assert len(mod._MATRIX_GATE) >= FLOOR_GATE, (
        f"{len(mod._MATRIX_GATE)} must-gate arms, below the {FLOOR_GATE} dispatched")
    assert len(mod._MATRIX_PASS) >= FLOOR_PASS, (
        f"{len(mod._MATRIX_PASS)} must-pass arms, below the {FLOOR_PASS} dispatched")
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = mod._self_check()
    assert code == 0, f"the gate's own matrix disagrees with it:\n{err.getvalue()}"


def test_a_second_heavy_command_is_refused():
    """★ THE POSITIVE CONTROL. A gate that has silently stopped refusing fails here."""
    for command in MUST_REFUSE:
        code, err = _decide(_payload(command), RUNNING)
        assert code == 2, (
            f"a heavy process is running and {command!r} came back {code}, not 2: "
            f"the gate is not refusing")
        assert "REFUSED by bash_heavy_budget" in err, err[:200]
        assert "pid 4242" in err, "the refusal must name what is already running"


def test_the_first_heavy_command_is_allowed():
    """It refuses the SECOND. With nothing running, the same commands pass."""
    for command in MUST_REFUSE:
        code, err = _decide(_payload(command), ())
        assert code == 0, f"{command!r} refused with nothing running: {err[:200]}"


def test_a_stop_or_a_diagnosis_is_never_refused():
    """Defect (7): the gate once refused the command that would have killed the run."""
    for command in NEVER_REFUSE:
        code, err = _decide(_payload(command), RUNNING)
        assert code == 0, (
            f"{command!r} was refused while a heavy process runs; a gate that "
            f"blocks its own remedy is worse than no gate: {err[:200]}")


def test_an_ordinary_command_passes_while_a_heavy_one_runs():
    for command in ORDINARY:
        code, err = _decide(_payload(command), RUNNING)
        assert code == 0, f"{command!r} refused: {err[:200]}"


def test_garbage_on_stdin_never_blocks():
    for text in ("not json at all", "", "{}", '{"tool_input": null}',
                 '{"tool_input": {"command": ""}}'):
        code, err = _decide(text, RUNNING)
        assert code == 0, f"stdin {text!r} came back {code}: {err[:200]}"


def test_a_launch_that_masks_its_exit_code_is_still_refused():
    """The 2026-12-06 arm, which needs no heavy process to be running."""
    masked = "nohup python3 x.py > log 2>&1 &\nsleep 1; echo ok"
    code, err = _decide(_payload(masked), ())
    assert code == 2 and "EXIT CODE CANNOT BE" in err, (code, err[:200])
    code, err = _decide(_payload("python3 x.py > log 2>&1 &"), ())
    assert code == 0, f"a bare backgrounded launch was refused: {err[:200]}"


def test_run_as_the_harness_runs_it():
    """End to end, on a command that is not heavy, so `ps` is never reached."""
    for text in (_payload("ls -la"), "not json at all"):
        r = subprocess.run([sys.executable, str(HOOK)], input=text,
                           capture_output=True, text=True, timeout=30)
        assert r.returncode == 0, (
            f"the hook exited {r.returncode} on {text[:40]!r}: {r.stderr[-300:]}")
