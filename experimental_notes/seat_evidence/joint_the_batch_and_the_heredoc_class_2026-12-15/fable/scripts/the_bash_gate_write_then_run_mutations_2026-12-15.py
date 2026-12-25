# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_batch_and_the_heredoc_class_2026-12-15', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8c962b7cfa74e042cb1e39e92f46b2b36b4eb31aaedd7478c6ca15d5439d7ef8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED -- panel brief `joint_the_batch_and_the_heredoc_class_2026-12-15`,
# seat `fable`: every fix carries a falsifier that fails on the unrepaired subject.
"""Is defect (9)'s repair in `hooks/bash_heavy_budget.py` reached, and does it fail without it?

2 HALVES, AND NEITHER ANCHORS ON SOURCE TEXT.

  1. BEFORE AND AFTER. The arms the repair added to the hook's own matrix are
     read OUT OF THE REPAIRED HOOK and driven through ANY candidate named on
     the command line. The dispatched hook must miss every must-gate arm; the
     repaired one must miss none. The arms are derived from the subject: they
     are whatever the subject's matrix holds beyond the candidate's own.
  2. MUTANTS ON THE LOADED MODULE. Each mutant replaces 1 named attribute of
     the loaded module object and runs its `_self_check()`. An attribute that
     is absent REFUSES LOUDLY (exit 3) rather than passing as a mutant that
     changed nothing -- the round of 2026-12-14 anchored a harness on 1
     implementation's text and so could not test the other candidate at all.

Starts no process and no test runner. Usage, from the repository root:
    python3 scripts/the_bash_gate_write_then_run_mutations_2026-12-15.py [candidate.py]
Exit 0: the candidate gates every added arm and every mutant turns the matrix red.
Exit 1: an added arm is missed, or a mutant survived. Exit 3: an anchor is absent.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
SUBJECT = REPO / "hooks" / "bash_heavy_budget.py"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def matrix_bad(m) -> int:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        m._self_check()
    return buf.getvalue().count("MISSED") + buf.getvalue().count("FALSE POSITIVE")


def main(argv: list) -> int:
    subject = load(SUBJECT, "bhb_subject")
    candidate_path = pathlib.Path(argv[1]) if len(argv) > 1 else SUBJECT
    candidate = load(candidate_path, "bhb_candidate")

    print(f"candidate: {candidate_path}")
    added_gate = [c for c in subject._MATRIX_GATE if c not in candidate._MATRIX_GATE] \
        if candidate_path != SUBJECT else \
        [c for c in subject._MATRIX_GATE if "_written_then_run" and re.search(
            r"(?:>|tee\s)[^\n]*<<", c.split("\n")[0]) and not subject._executor(
                *subject._split_heredocs(c)[1][0][:2])]
    added_pass = [c for c in subject._MATRIX_PASS if c not in candidate._MATRIX_PASS] \
        if candidate_path != SUBJECT else []
    if not added_gate:
        print("REFUSED -- no written-then-run arm could be derived from the subject's "
              "matrix, so there is nothing to drive and a pass would be vacuous")
        return 3
    missed = [c for c in added_gate if not candidate._is_heavy_command(c)]
    wrong = [c for c in added_pass if candidate._is_heavy_command(c)]
    print(f"  written-then-run must-gate arms derived from the subject: {len(added_gate)}; "
          f"missed by the candidate: {len(missed)}")
    print(f"  must-pass arms the candidate lacks: {len(added_pass)}; "
          f"wrongly gated by the candidate: {len(wrong)}")
    for c in missed:
        print(f"    FALSIFIED  not gated: {c.splitlines()[0]!r} ...")
    if candidate_path != SUBJECT:
        return 1 if (missed or wrong) else 0

    needed = ("_written_then_run", "_WRITE_TARGET", "_executor", "_self_check")
    absent = [a for a in needed if not hasattr(subject, a)]
    if absent:
        print(f"REFUSED -- the subject has no attribute {absent}; a mutant of a name "
              f"that is not there would change nothing and read as red by accident")
        return 3
    if matrix_bad(subject) != 0:
        print("REFUSED -- the subject's own matrix is not green, so a red mutant proves nothing")
        return 3

    def m_never(m):
        m._written_then_run = lambda consumer, rest, line: ""

    def m_any_path(m):
        m._written_then_run = lambda consumer, rest, line: (
            "python" if m._WRITE_TARGET.search(consumer + " " + rest)
            and re.search(r"python3?\s+\S+", line) else "")

    def m_no_writer(m):
        m._WRITE_TARGET = re.compile(r"(?!x)x")

    def m_always_python(m):
        real = m._written_then_run
        m._written_then_run = lambda consumer, rest, line: (
            "python" if real(consumer, rest, line) else "")

    mutants = {
        "W1 a written file is never a program": m_never,
        "W2 any later interpreter run counts, whatever file it names": m_any_path,
        "W3 no writer is recognised": m_no_writer,
        "W4 a written shell script is read as Python": m_always_python,
    }
    red = 0
    for name, apply in mutants.items():
        m = load(SUBJECT, "bhb_mutant")
        apply(m)
        bad = matrix_bad(m)
        red += bad > 0
        print(f"  {'RED     ' if bad else 'SURVIVED'} ({bad:>2} arm(s)) {name}")
    print(f"\n{red} of {len(mutants)} mutants turn the matrix red")
    return 0 if (red == len(mutants) and not missed) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
