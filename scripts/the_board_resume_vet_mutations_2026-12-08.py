#!/usr/bin/env python3
"""Break THE BOARD STARTER'S HAND-OFF to the runner and require the guard to go red.

★ WHY A SECOND HARNESS RATHER THAN MORE ROWS IN THE FIRST.
`scripts/the_partial_suite_mutations_2026-11-30.py` runs
`test_a_partial_suite_cannot_be_recorded_2026-11-30.py` as its single oracle,
and that file knows nothing about `scripts/chunked_board_2026-11-30.py`. Adding
rows there would have mutated a file the oracle cannot see, which is the
`a mutation harness must derive its anchors` failure in its purest form: every
mutation would have passed and the harness would have reported 0 holes.

WHAT IS BEING GUARDED. The starter hands the runner a position, a list of files and
an order to pause. Until 2026-12-23 it worked out `auto` itself and handed on a
number, which looked like the operator's own; it now hands on what was asked and the
runner settles it, so there is 1 resolver.

THE TREE IS RESTORED IN A `finally` AND THE RESTORE IS ASSERTED BYTE-FOR-BYTE,
because a harness that dies mid-mutation leaves injected code behind, and this
project has measured 13 chunks -- 0.373486 of a sweep -- running against exactly
that.
"""
from __future__ import annotations

import pathlib
import subprocess
import sys

# ★ ANSWER `--help` BEFORE DOING ANYTHING, 2026-12-14. This script WRITES, and
# until now `--help` ran its ordinary work instead of describing it -- which is
# `test_help_never_acts_2026-09-11.py`'s whole subject. The import is located by
# walking up from this file so the script keeps working from any directory.
for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c))
        break
from _cli_help import answer_help  # noqa: E402

# ★ ONLY WHEN RUN AS A SCRIPT, 2026-12-14. Called unconditionally this
# refused at IMPORT time: a committed guard `exec_module`s this harness to read
# its MUTATIONS, and `answer_help` saw pytest's argv, judged it "not --help",
# and exited 2. The first version of this repair fixed one guard and broke
# another, which is why the condition is here.
if __name__ == "__main__":
    answer_help(__doc__, __file__, sys.argv[1:])

REPO = pathlib.Path(__file__).resolve().parent.parent
BOARD = REPO / "scripts" / "chunked_board_2026-11-30.py"
GUARD = (REPO / "bench" / "tests"
         / "test_the_board_and_suite_are_chunked_2026-11-30.py")

MUTATIONS = [
    ("auto is turned back into a number here", BOARD,
     '        a.resume_from = "auto"\n',
     '        a.resume_from = 1\n',
     "the hand-on, so every automatic resume starts at chunk 1"),

    ("the position never reaches the runner", BOARD,
     '    env["CDSFL_CHUNK_START"] = str(a.resume_from)',
     '    env["CDSFL_CHUNK_START"] = "1"',
     "the wiring: the option is read and ignored"),

    ("--only never reaches the runner", BOARD,
     '        env["CDSFL_CHUNK_ONLY"] = a.only',
     '        pass',
     "the re-check of 1 chunk, which would run the whole board"),

    ("the runner is not told to pause", BOARD,
     '    env["CDSFL_CHUNK_STOP_ON_FAIL"] = "1"',
     '    env["CDSFL_CHUNK_STOP_ON_FAIL"] = "0"',
     "the pause, which is the first half of his instruction"),

    ("the board's list is not handed on", BOARD,
     '    env["CDSFL_CHUNK_FILES"] = str(listfile)',
     '    env["CDSFL_CHUNK_FILES"] = ""',
     "the population, so the runner would take the FULL SUITE"),
]


#: ★ 1 TEST IS DESELECTED, AND LEAVING IT IN WOULD HAVE MADE THIS HARNESS
#: REPORT 5 OF 5 FOR THE WRONG REASON.
#: `test_every_mutation_anchor_still_resolves_exactly_once` reads THIS file's
#: own MUTATIONS and asserts each anchor appears exactly once in its target. It
#: is a genuinely useful board guard -- it makes a stale anchor refuse the
#: commit instead of waiting for somebody to run this harness -- but while a
#: mutation is APPLIED the anchor has been replaced, so it fails for EVERY
#: mutation. A test that fails unconditionally under mutation makes every
#: mutation look caught and destroys attribution, which is the inverse of
#: `a fix can make sibling tests pass vacuously`. Deselected here so redness is
#: attributable to the BEHAVIOURAL tests; it still runs on the board.
DESELECT = (
    "::TestTheResumeCostProducerAndItsHarnessAreReached"
    "::test_every_mutation_anchor_still_resolves_exactly_once")


def run_guard() -> tuple[bool, str]:
    r = subprocess.run(
        [sys.executable, "-m", "pytest", str(GUARD), "-q",
         "-p", "no:cacheprovider", "--deselect", str(GUARD) + DESELECT],
        cwd=str(REPO), capture_output=True, text=True, timeout=600)
    return r.returncode == 0, (r.stdout + r.stderr)[-400:]


def main() -> int:
    if "--help" in sys.argv or "-h" in sys.argv:
        print(__doc__)
        return 0

    baseline_ok, tail = run_guard()
    print("MUTATING THE BOARD STARTER'S HAND-OFF")
    print(f"  baseline (unmutated) guard: {'GREEN' if baseline_ok else 'RED'}")
    if not baseline_ok:
        print("  REFUSING: the guard is red before any mutation, so nothing "
              "below would be attributable.", file=sys.stderr)
        print(tail, file=sys.stderr)
        return 2
    print()

    original = BOARD.read_bytes()
    red = green = unresolved = 0
    try:
        for name, path, anchor, repl, reverts in MUTATIONS:
            src = path.read_text(encoding="utf-8")
            n = src.count(anchor)
            if n != 1:
                print(f"  [UNRESOLVED] {name}")
                print(f"      anchor resolved {n} times, expected exactly 1 "
                      f"-- this mutation tested NOTHING")
                unresolved += 1
                continue
            path.write_text(src.replace(anchor, repl), encoding="utf-8")
            ok, tail = run_guard()
            if ok:
                print(f"  [GREEN -- HOLE] {name}")
                print(f"      reverts {reverts} and NO test noticed")
                print(f"      {tail.strip().splitlines()[-1] if tail.strip() else ''}")
                green += 1
            else:
                print(f"  [RED -- caught] {name}")
                print(f"      reverts {reverts}")
                red += 1
            path.write_bytes(original)
    finally:
        BOARD.write_bytes(original)
        assert BOARD.read_bytes() == original, (
            "THE RESTORE FAILED: the tree still holds injected code")
        print()
        print("  tree restored; the board runner is byte-identical to before")

    final_ok, _ = run_guard()
    total = len(MUTATIONS)
    print()
    print(f"★ {red} of {total} mutations caught, {green} hole(s), "
          f"{unresolved} unresolved")
    print(f"  guard after restoration: {'GREEN' if final_ok else 'RED'}")
    return 0 if (red == total and final_ok) else 1


if __name__ == "__main__":
    raise SystemExit(main())
