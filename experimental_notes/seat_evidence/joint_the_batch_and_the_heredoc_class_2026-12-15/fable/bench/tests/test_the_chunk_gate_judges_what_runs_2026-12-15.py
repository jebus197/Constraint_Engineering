# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_batch_and_the_heredoc_class_2026-12-15', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a5eea4f845391b6cdfaa6d643bd6cbe429f1ebd5f4a335b5370de77426056e93
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""`hooks/chunk_the_board.py` must refuse a monolith that RUNS and nothing that is only WRITTEN.

WHAT WAS MEASURED, 2026-12-15, panel round
`joint_the_batch_and_the_heredoc_class_2026-12-15`, seat `fable`. Over the 4
session transcripts last written 2026-12-07 to 2026-12-15 the dispatched gate
refused 7 distinct Bash calls and 0 of the 7 would have run `bench/tests` as a
whole: 6 named it inside a heredoc body and 1 inside the quoted pattern of a
`pgrep -f`. The producer is
`scripts/what_the_chunk_gate_refuses_on_the_record_2026-12-15.py`.

THE FIXTURES ARE CONSTRUCTED, NOT SAMPLED, AND THIS IS THE ENUMERATION. The 7
recorded refusals hold session text, so they are not copied here. Each ALLOW arm
marked `record:` is a reduction, written by hand, of the SHAPE of 1 or more of
them (the timestamps are the transcript rows):
  quoted reader pattern .......... 2026-12-06T18:22:58
  literal in a Python program .... 2026-12-11T00:05:23, 2026-12-11T04:07:15,
                                   2026-12-12T22:13:37, 2026-12-14T22:52:27
  body written to a file ......... 2026-12-12T22:09:43, 2026-12-14T23:58:24
Every other arm is constructed outright. The REFUSE arms are the launches the
gate exists for, spelled the ways a launch can be spelled.

IT DRIVES THE HOOK AS THE HARNESS DOES: 1 process per arm, the PreToolUse JSON
on standard input, the exit code read back. Nothing here runs pytest, a board
or a suite -- every command is a string handed to the gate and never executed.

IT RUNS WITHOUT pytest AS WELL, so a seat that must not start pytest can still
execute it, and it takes the subject as an argument so the same file judges the
dispatched hook, the repaired one, or another seat's candidate:
    python3 bench/tests/test_the_chunk_gate_judges_what_runs_2026-12-15.py [HOOK]
Exit 0 when every arm holds, 1 with a FALSIFIED line per arm that does not.
"""
from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[2]
SUBJECT = pathlib.Path(os.environ.get("CDSFL_CHUNK_GATE_SUBJECT")
                       or REPO / "hooks" / "chunk_the_board.py")

MONOLITH = "REFUSED by chunk_the_board"
CY = "REFUSED by the cy pause rule"

#: (label, command, the refusal that must be printed)
MUST_REFUSE = [
    ("the plain monolith",
     "python3 -m pytest bench/tests/ -q --netguard-strict", MONOLITH),
    ("after a cd, piped to tail",
     "cd /repo && python3 -m pytest bench/tests -q 2>&1 | tail -5", MONOLITH),
    ("under env -- `env` RUNS what follows it",
     "env PYTHONPATH=. python3 -m pytest bench/tests/", MONOLITH),
    ("backgrounded under nohup",
     "nohup python3 -m pytest bench/tests/ > /tmp/s.log 2>&1 &", MONOLITH),
    ("a line continuation between pytest and the directory",
     "python3 -m pytest \\\n  bench/tests/ -q", MONOLITH),
    ("after an echo on the same line",
     "echo start; python3 -m pytest bench/tests/", MONOLITH),
    ("a heredoc handed to a shell",
     "bash <<'EOF'\npython3 -m pytest bench/tests/ -q\nEOF", MONOLITH),
    ("a heredoc piped into a shell",
     "cat <<'EOF' | sh\npython3 -m pytest bench/tests/\nEOF", MONOLITH),
    ("a Python program that spawns it, double-quoted",
     "python3 - <<'PY'\nimport subprocess\n"
     "subprocess.run([\"python3\", \"-m\", \"pytest\", \"bench/tests/\", \"-q\"])\nPY",
     MONOLITH),
    ("a script written by heredoc and run by the same command",
     "cat > /tmp/run_all.sh <<'EOF'\npython3 -m pytest bench/tests/ -q\nEOF\n"
     "bash /tmp/run_all.sh", MONOLITH),
    ("a command substitution inside a reader's arguments",
     "echo \"$(python3 -m pytest bench/tests/ -q | tail -1)\"", MONOLITH),
    ("an unquoted heredoc whose body the shell expands",
     "cat > /tmp/note.txt <<EOF\nresult: $(python3 -m pytest bench/tests/ -q | tail -1)\nEOF",
     MONOLITH),
    ("cy: the pause disabled inline",
     "CDSFL_CHUNK_STOP_ON_FAIL=0 python3 scripts/chunked_suite_2026-11-30.py", CY),
    ("cy: the pause disabled by an export on the line before",
     "export CDSFL_CHUNK_STOP_ON_FAIL=0\npython3 scripts/chunked_suite_2026-11-30.py", CY),
]

#: Launches the RAW rule missed because `_DIR_SUITE` ends on whitespace or a
#: double quote. Refusing them is the half of the repair that refuses MORE.
MUST_REFUSE_AND_WAS_MISSED = [
    ("a Python program that spawns it, single-quoted",
     "python3 - <<'PY'\nimport subprocess, sys\n"
     "subprocess.run([sys.executable, '-m', 'pytest', 'bench/tests', '-q'])\nPY",
     MONOLITH),
    ("bash -c with a single-quoted program",
     "bash -c 'python3 -m pytest bench/tests/'", MONOLITH),
    ("python3 -c spawning through a shell string",
     "python3 -c \"import subprocess; "
     "subprocess.run('python3 -m pytest bench/tests/', shell=True)\"", MONOLITH),
]

#: (label, command). `record:` arms reduce a shape the dispatched gate refused.
MUST_ALLOW = [
    ("record: the quoted pattern of a pgrep",
     "pgrep -fl \"python3 -m pytest bench/tests\" || echo none running"),
    ("record: a fixture list in a Python program",
     "python3 - <<'PY'\nARMS = [\"python3 -m pytest bench/tests/ -q\", \"ls\"]\n"
     "print(len(ARMS))\nPY"),
    ("record: a printed sentence in a Python program",
     "python3 - <<'PY'\nprint(\"the monolith is: python3 -m pytest bench/tests/ -q\")\nPY"),
    ("record: a Python program that writes the sentence to a file",
     "python3 - <<'PY'\nimport pathlib, tempfile\n"
     "note = \"never run pytest bench/tests as a whole\"\n"
     "pathlib.Path(tempfile.gettempdir(), 'n.txt').write_text(note)\nPY"),
    ("record: `pytest` on one line and the directory 3 lines later",
     "python3 - <<'PY'\nimport pytest\nROOT = 'repo'\nN = 3\n"
     "TESTS = \"bench/tests\"\nprint(ROOT, N, TESTS)\nPY"),
    ("record: a note written by heredoc and never run",
     "cat > /tmp/brief.md <<'EOF'\nDo NOT run `python3 -m pytest bench/tests/ -q`.\nEOF"),
    ("record: a script written by heredoc and only listed",
     "cat > /tmp/sweep.py <<'EOF'\nCMD = \"python3 -m pytest bench/tests/ -q\"\nEOF\n"
     "ls -l /tmp/sweep.py"),
    ("a grep for the launch line",
     "grep -rn \"pytest bench/tests\" experimental_notes/ | head -3"),
    ("stopping a board by its command line",
     "pkill -f \"pytest bench/tests\""),
    ("specific files, the ordinary fix-verify run",
     "python3 -m pytest bench/tests/test_one_thing.py bench/tests/test_another.py -q"),
    ("the deliberate override",
     "CDSFL_MONOLITHIC_OK=1 python3 -m pytest bench/tests/ -q --netguard-strict"),
    ("the chunked suite, flagless -- it pauses by default",
     "python3 scripts/chunked_suite_2026-11-30.py"),
    ("the chunked board",
     "python3 scripts/chunked_board_2026-11-30.py --only 12"),
    ("cy: the disabling assignment only ECHOED, then a flagless launch",
     "echo CDSFL_CHUNK_STOP_ON_FAIL=0\npython3 scripts/chunked_suite_2026-11-30.py"),
    ("a written script that is run, and starts no monolith",
     "cat > /tmp/count.py <<'EOF'\nprint(\"pytest bench/tests would be the monolith\")\nEOF\n"
     "python3 /tmp/count.py"),
    ("nothing to do with tests at all",
     "ls -la && git status --short"),
]


def ask(command: str, subject: pathlib.Path | None = None) -> tuple:
    """(exit code, stderr) of the hook for 1 Bash command. Never runs the command."""
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})
    r = subprocess.run([sys.executable, str(subject or SUBJECT)], input=payload,
                       capture_output=True, text=True, timeout=60)
    return r.returncode, r.stderr


def _wrong(arms, refuse: bool) -> list:
    out = []
    for arm in arms:
        code, err = ask(arm[1])
        if refuse and not (code == 2 and arm[2] in err):
            out.append(f"{arm[0]!r}: exit {code}, wanted 2 with {arm[2]!r}")
        if not refuse and code != 0:
            out.append(f"{arm[0]!r}: exit {code}, wanted 0 -- refused text that does not run")
    return out


def test_the_subject_exists_and_the_population_is_not_empty():
    assert SUBJECT.is_file(), SUBJECT
    assert len(MUST_REFUSE) >= 14 and len(MUST_ALLOW) >= 16
    assert len(MUST_REFUSE_AND_WAS_MISSED) >= 3


def test_every_real_launch_is_still_refused():
    wrong = _wrong(MUST_REFUSE, refuse=True)
    assert not wrong, f"{len(wrong)} of {len(MUST_REFUSE)} launches ALLOWED: {wrong}"


def test_a_launch_spelled_in_single_quotes_is_refused_too():
    wrong = _wrong(MUST_REFUSE_AND_WAS_MISSED, refuse=True)
    assert not wrong, (f"{len(wrong)} of {len(MUST_REFUSE_AND_WAS_MISSED)} launches "
                       f"ALLOWED: {wrong}")


def test_text_that_is_written_or_read_is_never_refused():
    wrong = _wrong(MUST_ALLOW, refuse=False)
    assert not wrong, f"{len(wrong)} of {len(MUST_ALLOW)} refused wrongly: {wrong}"


def test_a_missing_sibling_restores_the_raw_rule_and_never_silence():
    """The hook alone in a directory, with no `bash_heavy_budget.py` beside it.

    It must still refuse the plain monolith. And it must refuse the heredoc
    literal again, which shows the fallback is the 2026-12-14 rule rather than
    an allow-everything: a gate that fails open INTO SILENCE is the state this
    hook's own docstring records as "INSTALLED, REPORTED INSTALLED, AND REFUSED
    NOTHING".
    """
    with tempfile.TemporaryDirectory() as d:
        alone = pathlib.Path(d) / "chunk_the_board.py"
        shutil.copyfile(SUBJECT, alone)
        code, err = ask(MUST_REFUSE[0][1], alone)
        assert code == 2 and MONOLITH in err, (code, err[:80])
        code, _ = ask(MUST_ALLOW[1][1], alone)
        assert code == 2, ("with no sibling the gate must fall back to the raw "
                           f"rule, which refuses this literal; it answered {code}")


def test_a_non_bash_tool_and_an_empty_payload_pass():
    r = subprocess.run([sys.executable, str(SUBJECT)], input="", capture_output=True,
                       text=True, timeout=60)
    assert r.returncode == 0
    r = subprocess.run([sys.executable, str(SUBJECT)], capture_output=True, text=True,
                       timeout=60, input=json.dumps(
                           {"tool_name": "Write",
                            "tool_input": {"command": MUST_REFUSE[0][1]}}))
    assert r.returncode == 0


def main(argv: list) -> int:
    global SUBJECT
    if argv:
        SUBJECT = pathlib.Path(argv[0]).resolve()
    print(f"subject: {SUBJECT}")
    failed = 0
    for name, fn in sorted(globals().items()):
        if not name.startswith("test_") or not callable(fn):
            continue
        try:
            fn()
            print(f"  ok         {name}")
        except AssertionError as exc:
            failed += 1
            print(f"  FALSIFIED  {name}\n             {str(exc)[:900]}")
    total = len(MUST_REFUSE) + len(MUST_REFUSE_AND_WAS_MISSED) + len(MUST_ALLOW)
    print(f"{total} arms ({len(MUST_REFUSE)} + {len(MUST_REFUSE_AND_WAS_MISSED)} must "
          f"refuse, {len(MUST_ALLOW)} must allow); {failed} test(s) falsified")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
