#!/usr/bin/env python3
"""Mutation harness for the disabled-refusal guard. 2026-12-07.

Each mutation reverts one half of the 2026-12-07 repair and asserts the guard
`bench/tests/test_a_disabled_refusal_needs_a_replacement_2026-12-07.py` turns
RED. A guard that stays green under a reverted fix is pinning nothing.

★ THIS HARNESS IS ITSELF A MEMBER OF THE CLASS IT TESTS, which is why it keeps
`answer_help`'s refusal ON (`takes_no_arguments=True`, the default) and restores
every file in a `finally`. The incident this whole repair answers was a harness
in this exact shape whose refusal had been switched off: a bogus flag ran its
mutation suite against the live tree and left 2 files holding injected code.
A harness that cannot be run safely with a wrong flag is the defect, not the
instrument.

M4 IS THE ONE THAT MATTERS MOST. It replaces the guard's AST detector with a
substring scan -- the obvious implementation -- and the guard must go red,
because the repair writes the literal `takes_no_arguments=False` into a
correcting comment. If M4 stays green the detector is a text matcher and the
fixed file will read as defective for ever.
"""
from __future__ import annotations

import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
GUARD = "bench/tests/test_a_disabled_refusal_needs_a_replacement_2026-12-07.py"
#: ★ THE DETECTOR MOVED, 2026-12-07. It lived in the guard; the 2 copies
#: disagreed on 4 of 11 constructed cases, so the definition now lives in
#: the PRODUCER and the guard imports it. M3 and M4 follow it there --
#: a mutation anchored on the old location would go STALE and leave the
#: detector unpinned, which is what this harness exists to prevent.
PRODUCER = "scripts/a_disabled_refusal_needs_a_replacement_2026-12-07.py"

MUTATIONS = [
    ("M1 the offender's refusal is disabled again",
     "scripts/the_ds_vocabulary_mutations_2026-10-30.py",
     "    answer_help(__doc__, __file__, takes_no_arguments=True)",
     "    answer_help(__doc__, __file__, takes_no_arguments=False)"),

    ("M2 the liveness check stops rejecting flag-shaped arguments",
     "scripts/ffafp_liveness_check_2026-09-22.py",
     '    _unknown = [a for a in sys.argv[1:] if a.startswith("-")]',
     "    _unknown = []"),

    ("M3 the detector always answers no",
     PRODUCER,
     "    try:\n        tree = ast.parse(src)\n    except SyntaxError:\n        return False",
     "    try:\n        tree = ast.parse(src)\n    except SyntaxError:\n        return False\n    return False"),

    ("M4 the detector becomes a substring scan",
     PRODUCER,
     "    for node in ast.walk(tree):\n        if not isinstance(node, ast.Call):\n            continue",
     "    if 'takes_no_arguments=False' in src:\n        return True\n    for node in ast.walk(tree):\n        if not isinstance(node, ast.Call):\n            continue"),

    #: ★ THE ALIAS GAP, found by the `fable` seat 2026-12-07: `answer_help` is
    #: imported under an alias at about 39 sites, so a detector keyed on the
    #: bare name is blind to real call sites. 0 live scripts escaped today, so
    #: this pins a closed blind spot rather than a live defect.
    ("M5 the detector stops tracking import aliases", PRODUCER,
     '    names = _answer_help_names(tree)',
     '    names = {"answer_help"}'),

    ("M6 only the literal False disables, so =0 and =None slip past", PRODUCER,
     "                if not (isinstance(kw.value, ast.Constant)\n"
     "                        and kw.value.value is True):",
     "                if (isinstance(kw.value, ast.Constant)\n"
     "                        and kw.value.value is False):"),
]


def main() -> int:
    red = skipped = 0
    for name, rel, live, mutated in MUTATIONS:
        path = REPO / rel
        original = path.read_text(encoding="utf-8")
        if original.count(live) != 1:
            print(f"  {name}: PATTERN NOT UNIQUE ({original.count(live)}) "
                  f"-- the live code has moved; this mutation is STALE")
            skipped += 1
            continue
        try:
            path.write_text(original.replace(live, mutated), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "-m", "pytest", GUARD, "-q",
                 "-p", "no:cacheprovider"],
                capture_output=True, text=True, timeout=600, cwd=str(REPO))
            tail = [ln for ln in (proc.stdout or "").strip().splitlines() if ln]
            if proc.returncode != 0:
                red += 1
                print(f"  {name}: RED  :: {tail[-1] if tail else ''}")
            else:
                print(f"  {name}: GREEN -- MUTATION SURVIVED, the guard is "
                      f"hollow here :: {tail[-1] if tail else ''}")
        finally:
            path.write_text(original, encoding="utf-8")
            assert path.read_text(encoding="utf-8") == original, (
                f"RESTORE FAILED for {rel} -- fix by hand from git before "
                f"trusting any later result")
    live_count = len(MUTATIONS) - skipped
    print(f"\n{red} of {live_count} live mutations turned the guard red "
          f"({skipped} stale)")
    return 0 if red == live_count and live_count else 1


if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from _cli_help import answer_help           # noqa: PLC0415
    #: Refusal ON. This script takes no arguments, so there is nothing for
    #: `takes_no_arguments=False` to make reachable -- and switching it off is
    #: the exact defect this harness exists to pin.
    answer_help(__doc__, __file__, takes_no_arguments=True)
    raise SystemExit(main())
