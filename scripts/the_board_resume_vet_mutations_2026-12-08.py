#!/usr/bin/env python3
"""Revert each half of the SECOND-ROUTE resume vet and require the guard to go red.

★ WHY A SECOND HARNESS RATHER THAN MORE ROWS IN THE FIRST.
`scripts/the_partial_suite_mutations_2026-11-30.py` runs
`test_a_partial_suite_cannot_be_recorded_2026-11-30.py` as its single oracle,
and that file knows nothing about `scripts/chunked_board_2026-11-30.py`. Adding
rows there would have mutated a file the oracle cannot see, which is the
`a mutation harness must derive its anchors` failure in its purest form: every
mutation would have passed and the harness would have reported 0 holes.

WHAT IS BEING GUARDED. `--resume-from auto` resolves a position HERE and then
hands the runner a NUMBER. The runner exempts an explicit number from its own
recordability downgrade by design, because an explicit position is the
operator's decision -- so a position this script DERIVED arrived wearing the
operator's clothes and the downgrade was bypassed on this route alone. That is
the same 1-of-2-routes shape the free panel found in the partial-exit repair on
2026-12-07.

THE TREE IS RESTORED IN A `finally` AND THE RESTORE IS ASSERTED BYTE-FOR-BYTE,
because a harness that dies mid-mutation leaves injected code behind, and this
project has measured 13 chunks -- 0.373486 of a sweep -- running against exactly
that.
"""
from __future__ import annotations

import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
BOARD = REPO / "scripts" / "chunked_board_2026-11-30.py"
GUARD = (REPO / "bench" / "tests"
         / "test_the_board_and_suite_are_chunked_2026-11-30.py")

MUTATIONS = [
    ("vet: always keep the derived position", BOARD,
     '    if int(start) <= 1:\n        return int(start), ""',
     '    if True:\n        return int(start), ""',
     "the vet's body, leaving the call site intact but inert"),

    ("vet: always discard the derived position", BOARD,
     '    return (int(start), "") if _ok else (1, _why)',
     '    return 1, "lowered unconditionally"',
     "the predicate, so the saving is destroyed rather than narrowed"),

    ("vet: always trust the derived position", BOARD,
     '    return (int(start), "") if _ok else (1, _why)',
     '    return int(start), ""',
     "the refusal -- the only direction that loses a sweep"),

    ("vet: the import is no longer neutralised", BOARD,
     '    os.environ["CDSFL_CHUNK_START"] = "1"',
     '    os.environ["CDSFL_CHUNK_START"] = os.environ.get(\n'
     '        "CDSFL_CHUNK_START", "1")',
     "the neutralisation, so importing the runner resolves a resume as a "
     "side effect and prints a contradictory line"),

    ("call site: the vetted position is discarded", BOARD,
     '        _vetted, _vwhy = vet_resume_position(_idx, files, a.chunk)',
     '        _vetted, _vwhy = _idx, ""',
     "the wiring -- the vet is computed and never consulted"),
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
    print("MUTATING THE SECOND-ROUTE RESUME VET")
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
