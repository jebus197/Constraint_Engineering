# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_item12_and_the_bash_gate_2026-12-14', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5b128162d20efac85b599d492d7858856e690f6c12e19f87ad25d9bfb2a4c2a8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: BLOCKS-B20 -- panel `joint_item12_and_the_bash_gate_2026-12-14`,
# seat `cc2`. The first committed test over `hooks/bash_heavy_budget.py`.
"""THE BASH GATE MUST NEVER REFUSE A LIGHT COMMAND, AND A HEREDOC PROGRAM IS A PROGRAM.

WHY THIS FILE EXISTS, AND WHY IT WAS WRITTEN BEFORE THE EDIT. `hooks/bash_heavy_budget.py`
is the PreToolUse gate on `Bash`, and in the founder's tree it SHARES AN INODE WITH THE
INSTALLED GATE (785259173, link count 2): an edit to it IS the deployment. Until this
file, 0 committed tests reached it -- `grep -rln bash_heavy_budget bench/tests/` returned
nothing -- so an edit that made it refuse `ls` would have been found by the next Bash
call, not by a test.

WHAT IT ASSERTS, in the order a broken edit would hurt:
  1. a light command, a stop, and a malformed payload all exit 0 END TO END -- the hook
     run the way the harness runs it, a subprocess fed JSON on stdin. Losing this is
     what bricks every later Bash call.
  2. the hook's own recorded matrix still holds (`_self_check() == 0`), so none of its
     recorded defects (1)-(7) can silently return.
  3. the refusal path still refuses, with the running-process lookup REPLACED, so the
     test neither depends on nor creates a real heavy process.
  4. a heredoc fed to an interpreter is classified as the program it is, while a
     heredoc fed to `cat`, or to an interpreter that was given a script, stays data.
     Red on the hook as dispatched (0 of 6 programs caught), green after the
     2026-12-14 edit.

WHY IT CANNOT HANG THE MACHINE. It never starts pytest, a board, or any process but
the hook itself. Every subprocess carries a 30 s timeout. Payloads are small
constants. The in-process calls never reach `ps` or `vm_stat`, because `_running_heavy`
and `_derived` are replaced before `main` runs. It needs no pytest fixture, so it also
runs as a plain script: `python3 bench/tests/<this file>`.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[2]
HOOK = REPO / "hooks" / "bash_heavy_budget.py"


def _load():
    """A FRESH module per call, so a replaced function never leaks between tests."""
    spec = importlib.util.spec_from_file_location("bash_heavy_budget_under_test", HOOK)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _run(stdin: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", "-B", str(HOOK)], input=stdin,
                          capture_output=True, text=True, timeout=30)


def _payload(cmd: str) -> str:
    return json.dumps({"tool_name": "Bash", "tool_input": {"command": cmd}})


#: Light commands and stops. `_is_heavy_command` is False for every one, so `main`
#: returns before it lists any process: the verdict cannot depend on what is running.
_LIGHT = (
    "ls -la",
    "git status",
    "python3 -c \"print(1)\"",
    "pkill -f pytest",
    "kill -KILL 123",
    'pgrep -fl "m pytest"',
    "cat > brief.txt <<'EOF'\nNever run pytest or a git commit.\nEOF",
)
_MALFORMED = ("", "not json at all", "{}", '{"tool_input": null}',
              '{"tool_input": {"command": null}}')


def test_a_light_command_a_stop_and_a_malformed_payload_are_never_refused():
    for cmd in _LIGHT:
        r = _run(_payload(cmd))
        assert r.returncode == 0, (f"REFUSED a light command or a stop: {cmd!r} -> "
                                   f"exit {r.returncode}, stderr {r.stderr[-300:]!r}")
    for raw in _MALFORMED:
        r = _run(raw)
        assert r.returncode == 0, (f"a malformed payload must never fell a session: "
                                   f"{raw!r} -> exit {r.returncode}")


def test_the_recorded_matrix_still_holds():
    m = _load()
    with contextlib.redirect_stdout(io.StringIO()), \
            contextlib.redirect_stderr(io.StringIO()) as err:
        rc = m._self_check()
    assert rc == 0, f"the hook's own matrix disagrees:\n{err.getvalue()}"


def _main_with(m, cmd: str, running: list) -> tuple:
    m._running_heavy = lambda: running
    m._derived = lambda: "derived budget not sampled under test"
    old = sys.stdin
    sys.stdin = io.StringIO(_payload(cmd))
    try:
        with contextlib.redirect_stderr(io.StringIO()) as err:
            rc = m.main()
    finally:
        sys.stdin = old
    return rc, err.getvalue()


def test_the_refusal_path_refuses_without_a_real_heavy_process():
    m = _load()
    running = [("99999", "01:00", "/usr/bin/python3 -m pytest -q bench/tests")]
    rc, err = _main_with(m, "python3 -m pytest -q bench/tests", running)
    assert rc == 2 and "REFUSED by bash_heavy_budget" in err, (rc, err[:300])
    rc, _ = _main_with(m, "python3 -m pytest -q bench/tests", [])
    assert rc == 0, "nothing heavy running: a heavy command must be allowed"
    rc, _ = _main_with(m, "ls -la", running)
    assert rc == 0, "a light command must be allowed while a heavy process runs"


#: ★ DEFECT (8), 2026-12-14. `_strip_heredocs` erases EVERY heredoc body before
#: classification, so a heredoc fed to an interpreter -- a program -- was read as the
#: bare line `bash ` or `python3 - `. These 6 are constructed, 1 per receiver shape,
#: and the first is the shape the panel brief names.
_HEREDOC_PROGRAMS = (
    "bash <<'EOF'\npython3 -m pytest bench/tests\nEOF",
    "sh -s <<EOF\ncd repo && pytest -q\nEOF",
    "zsh <<'X'\ngit commit -m wip\nX",
    "python3 - <<'EOF'\nimport subprocess, sys\n"
    "subprocess.run([sys.executable, '-m', 'pytest', 'bench/tests'])\nEOF",
    "python3 -B - <<'EOF'\nimport pytest\nraise SystemExit(pytest.main(['-q', 'bench/tests']))\nEOF",
    "python3 - <<'EOF'\nimport os\nos.system('python3 -m pytest -q bench/tests')\nEOF",
)
#: The false positive the strip exists to prevent must stay closed: a body that is
#: DATA, or a program that only NAMES the tool, is not a run.
_HEREDOC_NOT_A_RUN = (
    "cat > brief.txt <<'EOF'\nNever run pytest or a git commit.\nEOF",
    "python3 - <<'EOF'\nopen('b.md', 'w').write('Do NOT run python3 -m pytest or git commit.')\nEOF",
    "bash <<'EOF'\necho 'never run pytest'\ngrep -rn pytest .\nEOF",
    "python3 scripts/reader.py <<'EOF'\npython3 -m pytest bench/tests\nEOF",
)


def test_a_heredoc_fed_to_an_interpreter_is_classified_as_the_program_it_is():
    m = _load()
    missed = [c for c in _HEREDOC_PROGRAMS if not m._is_heavy_command(c)]
    assert not missed, (f"{len(missed)} of {len(_HEREDOC_PROGRAMS)} heredoc PROGRAMS "
                        f"that run the heavy tool passed as light: {missed}")
    refused = [c for c in _HEREDOC_NOT_A_RUN if m._is_heavy_command(c)]
    assert not refused, f"heredoc DATA, or a program that only names the tool, read as heavy: {refused}"


if __name__ == "__main__":
    failed = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS {name}")
            except AssertionError as e:
                failed += 1
                print(f"FAIL {name}: {str(e)[:240]}")
    raise SystemExit(1 if failed else 0)
