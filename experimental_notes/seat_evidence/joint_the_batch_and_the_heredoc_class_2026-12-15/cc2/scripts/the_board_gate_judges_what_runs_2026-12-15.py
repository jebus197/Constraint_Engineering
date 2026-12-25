# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_batch_and_the_heredoc_class_2026-12-15', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1a23b054b85e749832578c412033885fe98b27277eb817e6f375f998f28fa90d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Does `hooks/chunk_the_board.py` judge what a command RUNS, or what it CARRIES?

★ WHY THIS EXISTS, 2026-12-15, panel round
`joint_the_batch_and_the_heredoc_class_2026-12-15`, seat `fable`. The gate read
every heredoc body as shell, so text no process would run was refused as a
launch. Found in the transcripts of 2026-12-12 to 2026-12-14, all 4 refused, none
a launch: a script written with `cat > f <<EOF` holding a fixture sentence; a
`str.replace` argument in a `python3 - <<EOF` patch; a fixture LIST in another;
and a sweep script whose docstring said "pytest" above `Path("bench/tests") / f`.

THE ARMS ARE CONSTRUCTED, NOT SAMPLED, and every one is listed below. MUST_ALLOW
holds the 4 real shapes above, reduced to their triggering text, plus 2 more
(a data note carrying a cy-refused command, a program that only PRINTS the
monolith). MUST_REFUSE holds every way the monolith or an unpaused sweep can
really be handed to a shell or an interpreter -- the plain shell line, a body
read by a shell, a body read by Python through 6 call shapes, a body written to
a file and run by the same command, and 2 arms the ORIGINAL gate got WRONG the
other way: a data note naming `CDSFL_CHUNK` unlocked a real monolith on the
shell line, and a single-quoted Python argv slipped past its `"`-only pattern.

THE SUBJECT IS DRIVEN EXACTLY AS THE HARNESS DRIVES IT: a JSON payload on
standard input, the exit code read back (2 refuses, 0 allows). Nothing here
anchors on any implementation's text, so the same arms judge any candidate.

THE FALLBACK HALF. Copied alone into an empty directory -- no sibling helper --
the subject must still refuse every MUST_REFUSE arm the plain shell rule can
see. A gate whose helper is missing may lose its precision; it must not go quiet.

Usage: python3 scripts/the_board_gate_judges_what_runs_2026-12-15.py [--hook PATH]
Exit 0 when every arm is judged as stated, 1 otherwise.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
HOOK = REPO / "hooks" / "chunk_the_board.py"

MUST_ALLOW = (
    ("A1 real 2026-12-14: a fixture sentence in a script written, then run",
     "cd /repo && cat > /tmp/f9_widening_control.py <<'PYEOF'\n"
     '"""widening control"""\n'
     "INSTRUCTIONS = [\n"
     '    "run pytest over bench/tests and report the failures",\n'
     "]\n"
     "print(len(INSTRUCTIONS))\n"
     "PYEOF\n"
     "python3 /tmp/f9_widening_control.py"),
    ("A2 real 2026-12-12: a str.replace argument in a Python patch",
     "cd /repo && python3 - <<'PYEOF'\n"
     "import pathlib\n"
     'p = pathlib.Path("scripts/x.py")\n'
     "t = p.read_text()\n"
     't = t.replace(\'V = "pytest"\\nT = "bench/tests"\', \'V = "py" + "test"\')\n'
     "p.write_text(t)\n"
     "PYEOF"),
    ("A3 real 2026-12-14: a fixture LIST in a Python program",
     "python3 - <<'PY'\n"
     "EXTRA = [\n"
     ' (True, "sh -c spawning pytest", """sh -c "python3 -m pytest bench/tests" """),\n'
     "]\n"
     "for want, label, cmd in EXTRA:\n"
     "    print(label, len(cmd))\n"
     "PY"),
    ("A4 real 2026-12-14: a docstring word, then a line that BUILDS A PATH",
     "cd /repo && cat > /tmp/sweep2.py <<'EOF'\n"
     '"""Run the 3 guards; one had spawned its own pytest child."""\n'
     "import pathlib, subprocess, sys\n"
     'FILES = ["test_a.py", "test_b.py"]\n'
     "for f in FILES:\n"
     '    p = pathlib.Path("bench/tests") / f\n'
     '    proc = subprocess.Popen([sys.executable, "-m", "pytest", "-q", str(p)],\n'
     "                            start_new_session=True)\n"
     "EOF\n"
     "python3 /tmp/sweep2.py"),
    ("A5 constructed: a note quoting the cy-refused command",
     "cat > notes.md <<'EOF'\n"
     "Never run CDSFL_CHUNK_STOP_ON_FAIL=0 python3 scripts/chunked_suite_2026-11-30.py\n"
     "EOF"),
    ("A6 constructed: a program that only PRINTS the monolith",
     "python3 - <<'EOF'\n"
     'print("never run: python3 -m pytest bench/tests/ -q")\n'
     "EOF"),
    #: the DICT clause: a deliberate override handed through env= is honoured
    ("A7 a deliberate override passed through env=",
     'python3 - <<\'EOF\'\nimport subprocess\nsubprocess.run(["python3", "-m", "pytest", "bench/tests/"], env={"CDSFL_MONOLITHIC_OK": "1"})\nEOF'),
)

MUST_REFUSE = (
    ("B1 the plain shell monolith", "python3 -m pytest bench/tests/ -q"),
    ("B2 a body read by a SHELL",
     "bash <<'EOF'\npython3 -m pytest bench/tests/ -q\nEOF"),
    ("B3 Python argv, double-quoted",
     'python3 - <<\'EOF\'\nimport subprocess\nsubprocess.run(["python3", "-m", "pytest", "bench/tests/"])\nEOF'),
    ("B4 Python os.system",
     'python3 - <<\'EOF\'\nimport os\nos.system("python3 -m pytest bench/tests/ -q")\nEOF'),
    ("B5 in-process pytest.main",
     'python3 - <<\'EOF\'\nimport pytest\npytest.main(["bench/tests"])\nEOF'),
    ("B6 written to a file, then run by the same command",
     "cat > /tmp/r.py <<'EOF'\nimport os\nos.system(\"python3 -m pytest bench/tests/\")\nEOF\npython3 /tmp/r.py"),
    ("B7 the cy-refused sweep, read by a shell",
     "bash <<'EOF'\nCDSFL_CHUNK_STOP_ON_FAIL=0 python3 scripts/chunked_suite_2026-11-30.py\nEOF"),
    ("B8 a shell-line monolith after a data heredoc",
     "cat > n.md <<'EOF'\nnotes\nEOF\npython3 -m pytest bench/tests/ -q"),
    ("B9 a NOTE naming CDSFL_CHUNK must not unlock a real monolith",
     "cat > n.md <<'EOF'\nuse CDSFL_CHUNK next time\nEOF\npython3 -m pytest bench/tests/ -q"),
    ("B10 the plain cy-refused sweep",
     "CDSFL_CHUNK_STOP_ON_FAIL=0 python3 scripts/chunked_suite_2026-11-30.py"),
    ("B11 more shell after the delimiter on the opening line",
     "python3 - <<'EOF' 2>&1 | tail -5\nimport subprocess\n"
     'subprocess.run("python3 -m pytest bench/tests/", shell=True)\nEOF'),
    ("B12 the suite as the working directory",
     'python3 - <<\'EOF\'\nimport subprocess\nsubprocess.run(["python3", "-m", "pytest", "-q"], cwd="bench/tests")\nEOF'),
    ("B13 Python argv, single-quoted",
     "python3 - <<'EOF'\nimport subprocess\nsubprocess.run(['python3','-m','pytest','bench/tests/'])\nEOF"),
    #: 1 arm per clause of the literal reader, so none is an addition nothing reaches
    ("B14 the suite path built with / (DIV clause)",
     'python3 - <<\'EOF\'\nimport pathlib, subprocess\nsubprocess.run(["python3", "-m", "pytest", str(pathlib.Path("bench") / "tests")])\nEOF'),
    ("B15 the tool name split by + (ADD clause)",
     'python3 - <<\'EOF\'\nimport os\nos.system("python3 -m py" + "test bench/tests/")\nEOF'),
    ("B16 a command line split by .split() (SPLIT clause)",
     'python3 - <<\'EOF\'\nimport subprocess\nsubprocess.run("python3 -m pytest bench/tests/".split())\nEOF'),
    ("B17 shlex.split (CALL-ARGUMENT clause)",
     'python3 - <<\'EOF\'\nimport shlex, subprocess\nsubprocess.run(shlex.split("python3 -m pytest bench/tests/"))\nEOF'),
    ("B18 the argv bound to a name first (NAME clause)",
     'python3 - <<\'EOF\'\nimport subprocess\ncmd = ["python3", "-m", "pytest", "bench/tests/"]\nsubprocess.run(cmd)\nEOF'),
    ("B19 a starred base list (STARRED clause)",
     'python3 - <<\'EOF\'\nimport subprocess, sys\nbase = [sys.executable, "-m", "pytest"]\nsubprocess.run([*base, "bench/tests/"])\nEOF'),
    ("B20 an f-string carrying the suite (JOINEDSTR clause)",
     'python3 - <<\'EOF\'\nimport os\nt = "bench/tests/"\nos.system(f"python3 -m pytest {t} -q")\nEOF'),
    ("B21 the cy sweep from a driver, flag in env= (EXECUTABLE clause)",
     'python3 - <<\'EOF\'\nimport subprocess, sys\nsubprocess.run([sys.executable, "scripts/chunked_suite_2026-11-30.py"], env={"CDSFL_CHUNK_STOP_ON_FAIL": "0"})\nEOF'),
)

#: the arms the plain shell rule can see without any helper: the fallback floor
SHELL_VISIBLE = ("B1", "B2", "B4", "B7", "B8", "B10")


def drive(hook: pathlib.Path, cmd: str) -> int:
    """The hook's exit code for one Bash command, driven as the harness does."""
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": cmd}})
    return subprocess.run([sys.executable, str(hook)], input=payload,
                          capture_output=True, text=True, timeout=60).returncode


def run(hook: pathlib.Path) -> list:
    """[(arm, wanted 'allow'/'refuse', got exit code, correct?)] for every arm."""
    out = []
    for label, cmd in MUST_ALLOW:
        rc = drive(hook, cmd)
        out.append((label, "allow", rc, rc == 0))
    for label, cmd in MUST_REFUSE:
        rc = drive(hook, cmd)
        out.append((label, "refuse", rc, rc == 2))
    return out


def fallback(hook: pathlib.Path) -> list:
    """The SHELL_VISIBLE arms, judged by a lone copy with no sibling beside it."""
    with tempfile.TemporaryDirectory() as d:
        lone = pathlib.Path(d) / hook.name
        shutil.copy2(hook, lone)
        return [(label, drive(lone, cmd))
                for label, cmd in MUST_REFUSE if label.split()[0] in SHELL_VISIBLE]


def main(argv: list) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--hook", default=str(HOOK), help="the gate to judge")
    args = ap.parse_args(argv[1:])
    hook = pathlib.Path(args.hook)
    rows = run(hook)
    wrong = [r for r in rows if not r[3]]
    print(f"subject: {hook}")
    for label, want, rc, ok in rows:
        print(f"  {'ok   ' if ok else 'WRONG'} want {want:6} got rc={rc}  {label}")
    lone = fallback(hook)
    quiet = [label for label, rc in lone if rc != 2]
    print(f"\nfallback, alone with no sibling: {len(lone) - len(quiet)} of "
          f"{len(lone)} shell-visible arms still refused")
    for label in quiet:
        print(f"  WENT QUIET  {label}")
    print(f"\nVERDICT: {len(wrong)} of {len(rows)} arms wrong, "
          f"{len(quiet)} fallback arm(s) gone quiet")
    return 1 if (wrong or quiet) else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
