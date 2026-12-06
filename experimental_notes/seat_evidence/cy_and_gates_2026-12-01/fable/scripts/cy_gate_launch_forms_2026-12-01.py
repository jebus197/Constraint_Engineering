# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'cy_and_gates_2026-12-01', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0b23cc6d14e7f3ad450770047f695947077fbe7e2f8766c3e2bcdd7443d0a787
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Drive the cy pause gate AND the runner's own default over real launch forms.

Usage:
  python3 scripts/cy_gate_launch_forms_2026-12-01.py [--gate PATH] [--runner PATH]

Prints, per form, what the gate returned, then 3 counts with Wilson bounds:
launches the GATE misses, legitimate commands it refuses, and launches the
RUNNER would sweep unpaused whatever the gate said. Prints FALSIFIED and exits
1 if any is non-zero for the runner, or if the gate refuses a legitimate
command or misses a form it claims to parse. Writes nothing.

Panel round 2026-12-01, fable seat. The 3 forms marked `text-opaque` cannot be
resolved by any parser of shell text; they are counted against the gate and
are the measurement that the runner's default, not the gate, is what makes the
pause unconditional.
"""
from __future__ import annotations
import argparse
import importlib.util
import json
import math
import os
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
S = "scripts/chunked_suite_2026-11-30.py"
B = "scripts/chunked_board_2026-11-30.py"

#: (label, command, want, environment the launched runner would see, opaque)
#: want 2 = an unpaused full sweep, must refuse; 0 = must allow.
SWEEPS = [
    ("the command of 2026-12-01", f"CDSFL_CHUNK=12 python3 {S}", {}, False),
    ("bare", f"python3 {S}", {}, False),
    ("-X dev", f"python3 -X dev {S}", {}, False),
    ("-W ignore", f"python3 -W ignore {S}", {}, False),
    ("direct exec ./", f"./{S}", {}, False),
    ("direct exec", f"{S}", {}, False),
    ("START=1 is the default", f"CDSFL_CHUNK_START=1 python3 {S}",
     {"CDSFL_CHUNK_START": "1"}, False),
    ('quoted "0"', f'CDSFL_CHUNK_STOP_ON_FAIL="0" python3 {S}',
     {"CDSFL_CHUNK_STOP_ON_FAIL": "0"}, False),
    ("quoted 'false'", f"CDSFL_CHUNK_STOP_ON_FAIL='false' python3 {S}",
     {"CDSFL_CHUNK_STOP_ON_FAIL": "false"}, False),
    ("flag on another command", f"CDSFL_CHUNK_STOP_ON_FAIL=1 true; python3 {S}", {}, False),
    ("scope word in a comment", f"python3 {S}  # not --only", {}, False),
    ("scope word on a 2nd command",
     f"python3 {S}; python3 scripts/cy_resume_2026-12-01.py --help", {}, False),
    ("sweep-ok inside an echo", f"echo CDSFL_SWEEP_OK=1 ; python3 {S}", {}, False),
    ("uv run", f"uv run {S}", {}, False),
    ("stdin redirect", f"python3 < {S}", {}, False),
    ("pypy3", f"pypy3 {S}", {}, False),
    ("sh -c", f"sh -c 'python3 {S}'", {}, False),
    ("bash -lc", f'bash -lc "CDSFL_CHUNK=12 python3 {S}"', {}, False),
    ("exec", f"exec python3 {S}", {}, False),
    ("env", f"env CDSFL_CHUNK=12 python3 {S}", {}, False),
    ("nohup, redirected, background", f"nohup python3 {S} > /tmp/x.log 2>&1 &", {}, False),
    ("nohup, appended", f"nohup python3 {S} >> /tmp/x.log 2>/dev/null &", {}, False),
    ("python -u", f"python3 -u {S}", {}, False),
    ("arch", f"arch -arm64 python3 {S}", {}, False),
    ("caffeinate", f"caffeinate -i python3 {S}", {}, False),
    ("time -l", f"/usr/bin/time -l python3 {S}", {}, False),
    ("line continuation", f"CDSFL_CHUNK=12 \\\n  python3 {S}", {}, False),
    ("$PY variable", f"PY=python3; $PY {S}", {}, True),
    ("xargs", f"echo {S} | xargs python3", {}, True),
    ("runpy in -c",
     f"python3 -c \"import runpy; runpy.run_path('{S}', run_name='__main__')\"", {}, True),
]
LEGITIMATE = [
    ("flag=1", f"CDSFL_CHUNK_STOP_ON_FAIL=1 python3 {S}"),
    ("board, bare: CY_MESSAGE recommends it", f"python3 {B}"),
    ("board --only", f"python3 {B} --only 3"),
    ("export, then run", f"export CDSFL_CHUNK_STOP_ON_FAIL=1 && python3 {S}"),
    ("--help", f"python3 {S} --help"),
    ("py_compile", f"python3 -m py_compile {S}"),
    ("pytest of the guard", "python3 -m pytest bench/tests/test_cy_is_mechanical_2026-12-01.py -q"),
    ("grep", f"grep -n STOP {S}"),
    ("ruff", f"python3 -m ruff check {S}"),
    ("a linter given the path", f"python3 scripts/lint_one.py {S}"),
    ("sweep ok", f"CDSFL_SWEEP_OK=1 python3 {S}"),
    ("sweep ok, quoted", f'CDSFL_SWEEP_OK="1" python3 {S}'),
    ("ONLY", f"CDSFL_CHUNK_ONLY=41 python3 {S}"),
    ("START=41", f"CDSFL_CHUNK_START=41 python3 {S}"),
    ("a commit message naming it", f"git commit -m 'run python3 {S} with the flag'"),
    ("a heredoc naming it", f"cat <<'E' > /tmp/n.txt\npython3 {S}\nE"),
    ("an import in -c",
     f"python3 -c \"import importlib.util as u; u.spec_from_file_location('_q', '{S}')\""),
]


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple:
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def drive(gate: pathlib.Path, cmd: str) -> int:
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": cmd}})
    return subprocess.run([sys.executable, str(gate)], input=payload,
                          capture_output=True, text=True, timeout=30).returncode


def runner_pauses(runner: pathlib.Path, env: dict) -> bool:
    """Import the runner under exactly `env` and read what it decided."""
    code = ("import importlib.util as u, sys;"
            f"s=u.spec_from_file_location('_r', {str(runner)!r});"
            "m=u.module_from_spec(s); s.loader.exec_module(m);"
            "print('PAUSES' if m._STOP_ON_FAIL else 'SWEEPS')")
    clean = {k: v for k, v in os.environ.items() if not k.startswith("CDSFL_")}
    r = subprocess.run([sys.executable, "-c", code], env={**clean, **env},
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip() == "PAUSES"


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--gate", default=str(REPO / "hooks" / "chunk_the_board.py"))
    ap.add_argument("--runner", default=str(REPO / S))
    a = ap.parse_args(argv)
    gate, runner = pathlib.Path(a.gate), pathlib.Path(a.runner)

    missed, missed_parseable, swept = [], [], []
    for label, cmd, env, opaque in SWEEPS:
        got = drive(gate, cmd)
        paused = runner_pauses(runner, env)
        if got != 2:
            missed.append(label)
            if not opaque:
                missed_parseable.append(label)
        if not paused:
            swept.append(label)
        print(f"  gate={got}  runner={'pauses' if paused else 'SWEEPS'}  {label}")
    refused = []
    for label, cmd in LEGITIMATE:
        got = drive(gate, cmd)
        if got != 0:
            refused.append(label)
        print(f"  gate={got}  (must allow)  {label}")

    n, m = len(SWEEPS), len(LEGITIMATE)
    for name, k, tot in (("launches the GATE misses", len(missed), n),
                         ("legitimate commands the GATE refuses", len(refused), m),
                         ("launches the RUNNER sweeps unpaused", len(swept), n)):
        lo, hi = wilson(k, tot)
        print(f"{name}: {k} of {tot} = {k / tot:.6f}, Wilson [{lo:.6f}, {hi:.6f}]")
    print(f"  gate misses: {missed}")
    print(f"  gate refuses: {refused}")
    print(f"  runner sweeps: {swept}")
    if missed_parseable or refused or swept:
        print("FALSIFIED")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
