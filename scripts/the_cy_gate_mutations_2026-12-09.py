#!/usr/bin/env python3
"""Does `test_cy_is_mechanical_2026-12-01.py` go RED when cy's gates stop gating?

★ WHY THIS EXISTS, 2026-12-09, and it is DIRECTED WORK. P6 of the development
standard -- a running experiment is WATCHED, not launched and left -- was the
last principle whose guard had never been shown to fail.
`bench/development_standard.py:check()` now requires an ENFORCED principle to
name a `verified_by` guard that is tracked, ON the commit board, AND named by a
committed mutation harness. P6's guard satisfied the first 2 and not the 3rd. A
guard that cannot fail is not a guard, which is this project's own sentence
about its first 4 hooks.

THE SUBJECTS ARE LIVE HOOKS AND THEY SHARE AN INODE WITH `~/.claude/hooks/`, so
a mutation here edits the gate that is actually running. Every mutation is
restored in a `finally` and the restoration is ASSERTED byte-identical, exactly
as `the_board_ceiling_mutations_2026-12-08.py` already does with
`hooks/pre-commit`. Nothing here commits, pushes or launches anything.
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

REPO = pathlib.Path(__file__).resolve().parents[1]
#: ★ THE GUARD, NAMED AS A `GUARD` CONSTANT. `development_standard.
#: _mutation_harness_subjects()` reads harnesses by AST and takes string
#: constants assigned to a GUARD-named variable, so this spelling is what makes
#: P6's evidence visible to the contract. A mention elsewhere would not count --
#: that predicate's first version counted mentions, and a negative fixture
#: satisfied it.
GUARD = REPO / "bench" / "tests" / "test_cy_is_mechanical_2026-12-01.py"
CHUNK = REPO / "hooks" / "chunk_the_board.py"

MUTATIONS = [
    #: ★ 2 MONITOR-GATE MUTATIONS WERE REMOVED HERE, 2026-12-09, AND THE
    #: MEASUREMENT THAT LICENSES THE REMOVAL IS NAMED, because the additive
    #: standard admits a removal only when something better makes it redundant.
    #: `scripts/the_cy_gate_mutations_2026-11-02.py` already carries 11
    #: mutations on `hooks/cy_monitor_gate.py` -- INCLUDING both of the 2 that
    #: stood here, the PULSE_STALE_SECONDS widening and the refusal's
    #: exit 2 -> exit 0 -- plus 9 this file never had. It dominates 11 to 2 on
    #: that subject and it runs the guard that actually tests it,
    #: `test_the_cy_gate_refuses_while_a_run_is_live_2026-11-02.py`.
    #:
    #: ★ AND THEY REPORTED 2 HOLES THAT WERE MINE, NOT THE PROJECT'S. Run
    #: against `test_cy_is_mechanical_2026-12-01.py` they came back GREEN, and
    #: the reason is that this guard contains 0 references to the monitor gate:
    #: it tests the CHUNK gate. A mutation aimed at a subject its guard does not
    #: cover measures the pairing, not the project -- `validate an instrument
    #: against a known answer`. The pairing was wrong; the coverage was there.
    ("cy: an explicit pause-disable is admitted", CHUNK,
     "    if _flag_disabled(cmd):\n        return 2",
     "    if _flag_disabled(cmd):\n        return 0",
     "the pause half of cy -- `CDSFL_CHUNK_STOP_ON_FAIL=0` would sweep every "
     "chunk instead of pausing on the first failure, which is the 84-chunk "
     "sweep of 2026-12-01"),

    ("cy: the falsy-value test stops recognising falsy spellings", CHUNK,
     "    return m.group(1).strip().lower() in FALSY",
     '    return m.group(1).strip() == "\\x00never"',
     "recognition of `=0`, `=off`, `=no` and the empty value, so every spelling "
     "of the disable passes"),
]


def run_guard() -> tuple[bool, str]:
    r = subprocess.run(
        [sys.executable, "-m", "pytest", str(GUARD), "-q", "-p", "no:cacheprovider"],
        cwd=str(REPO), capture_output=True, text=True, timeout=900)
    return r.returncode == 0, (r.stdout + r.stderr)[-400:]


def main() -> int:
    if "--help" in sys.argv or "-h" in sys.argv:
        print(__doc__)
        return 0
    print(f"MUTATING cy's CHUNK GATE against {GUARD.name}")
    ok, tail = run_guard()
    print(f"  baseline: {'GREEN' if ok else 'RED'}")
    if not ok:
        print("  REFUSING: the guard is red before any mutation, so nothing "
              "below would be attributable.", file=sys.stderr)
        print(tail, file=sys.stderr)
        return 2
    originals = {p: p.read_bytes() for p in {CHUNK}}
    red = green = unresolved = 0
    try:
        for name, path, anchor, repl, reverts in MUTATIONS:
            src = path.read_text(encoding="utf-8")
            n = src.count(anchor)
            if n != 1:
                print(f"  [UNRESOLVED] {name}: anchor resolved {n} times, "
                      f"expected 1 -- this mutation tested NOTHING")
                unresolved += 1
                continue
            path.write_text(src.replace(anchor, repl), encoding="utf-8")
            g_ok, g_tail = run_guard()
            if g_ok:
                print(f"  [GREEN -- HOLE] {name}\n      reverts {reverts} and NO "
                      f"test noticed")
                green += 1
            else:
                print(f"  [RED -- caught] {name}\n      reverts {reverts}")
                red += 1
            path.write_bytes(originals[path])
    finally:
        for p, b in originals.items():
            p.write_bytes(b)
            assert p.read_bytes() == b, f"RESTORE FAILED for {p}"
        print("  tree restored; the live chunk gate byte-identical to before")
    final_ok, _ = run_guard()
    print(f"\n★ {red} of {len(MUTATIONS)} mutations caught, {green} hole(s), "
          f"{unresolved} unresolved")
    print(f"  guard after restoration: {'GREEN' if final_ok else 'RED'}")
    return 0 if (red == len(MUTATIONS) and final_ok) else 1


if __name__ == "__main__":
    raise SystemExit(main())
