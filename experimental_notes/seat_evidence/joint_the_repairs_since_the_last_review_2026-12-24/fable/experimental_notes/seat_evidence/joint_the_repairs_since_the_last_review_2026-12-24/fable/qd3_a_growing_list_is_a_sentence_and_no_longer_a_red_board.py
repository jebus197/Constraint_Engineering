# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c237c51dddcf65336ca2e76b8179e2e46a5a42185ff7758208adbaffbcb6fe2d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION D, pick 3. Seat `fable`, 2026-12-24. Starts no pytest and no git.

bench/tests/test_task_list_burndown_2026-09-11.py
    OLD, DELETED:  test_the_process_is_subcritical
                       b = mod.branching(mod.snapshots());  assert b["R"] < 1.0
    NEW:           test_a_growing_list_is_told_from_a_shrinking_one   (4 made-up histories)
                   and the figure is a sentence in his report (`list_growth`).

3 states, each with the history handed to the program in place of `git log`:
  1. THE LIST GROWS (120 added, 40 closed) and the program is right.   OLD: red.
  2. THE LIST SHRINKS and `branching` is BROKEN (R worked out as closed over added).  OLD: red.
  3. THE LIST SHRINKS and `in_words` is BROKEN (a growing list is called shrinking).
Prints FALSIFIED where the new function passes on a state the old assertion fails on.
"""
from __future__ import annotations

import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qd_harness as H                                                    # noqa: E402

BURNDOWN = H.REPO / "scripts" / "task_list_burndown_2026-09-11.py"
GROWS = [("day 0", "a", 0, 0, 0), ("day 1", "b", 50, 5, 0), ("day 3", "d", 170, 45, 0)]
SHRINKS = [("day 0", "a", 0, 0, 0), ("day 1", "b", 50, 5, 0), ("day 3", "d", 60, 50, 0)]
CASES = [(10, 45, True, "For every 100 entries closed, 22 new ones have been added to the "
                        "task list, with a 95 per cent interval of 11 to 44. It is "
                        "shrinking, so it will end."),
         (120, 40, False, "For every 100 entries closed, 300 new ones have been added to "
                          "the task list, with a 95 per cent interval of 210 to 428. It "
                          "is growing."),
         (18, 20, False, "For every 100 entries closed, 90 new ones have been added to the "
                         "task list, with a 95 per cent interval of 48 to 168. That does "
                         "not say whether it is growing or shrinking."),
         (20, 18, False, "For every 100 entries closed, 111 new ones have been added to "
                         "the task list, with a 95 per cent interval of 59 to 208. That "
                         "does not say whether it is growing or shrinking.")]   # the test's own 4


def new_function(test, mod) -> str:
    inst = next(getattr(test, n)() for n in dir(test) if n.startswith("Test") and hasattr(
        getattr(test, n), "test_a_growing_list_is_told_from_a_shrinking_one"))
    for case in CASES:
        try:
            inst.test_a_growing_list_is_told_from_a_shrinking_one(mod, *case)
        except AssertionError as e:
            return f"FAILS on {case[:2]} ({' '.join(str(e).split())[:70]})"
    return "PASSES on all 4"


def main() -> int:
    test = H.test_module("test_task_list_burndown_2026-09-11.py")
    invert = lambda s: s.replace("    R = k / n / (1 - k / n)\n", "    R = (1 - k / n) / (k / n)\n")
    mislabel = lambda s: s.replace('"It is growing." if lo > 1 else', '"It is shrinking, so it will end." if lo > 1 else')
    missed = 0
    for label, history, edit in (("1. the list GROWS, the program is right", GROWS, None),
                                 ("2. the list shrinks, `branching` inverts R", SHRINKS, invert),
                                 ("3. the list GROWS, `in_words` calls it shrinking", GROWS, mislabel)):
        mod = H.load(BURNDOWN, "qd_burndown", edit)
        mod.snapshots = lambda ends_only=False, history=history: history
        b = mod.branching(mod.snapshots())
        old = "PASSES" if b["R"] < 1.0 else f"FAILS (R = {b['R']:.4f})"
        new = new_function(test, mod)
        gen = H.load(H.BUILD, "qd_generator")
        gen._load = lambda *_a, mod=mod: mod
        print(f"\n{label}")
        print(f"  OLD assertion R < 1.0 on the history : {old}")
        print(f"  NEW function                         : {new}")
        print(f"  what his report says                 : {gen.list_growth()}")
        if old.startswith("FAILS") and new.startswith("PASSES"):
            missed += 1
            print("  FALSIFIED: the old test went red here and the new function does not")
    #: beside the question: `list_growth` catches 4 kinds of failure, and this is a 5th
    mod = H.load(BURNDOWN, "qd_burndown")
    one = ("day 1", "b", 50, 5, 0)
    mod.snapshots = lambda ends_only=False: [one, one]       # a list that 1 commit has touched
    gen = H.load(H.BUILD, "qd_generator")
    gen._load = lambda *_a: mod
    try:
        print("\na history of 1 commit:", gen.list_growth())
    except Exception as e:                                               # noqa: BLE001
        print(f"\na history of 1 commit: `list_growth` RAISES {type(e).__name__}: {e}")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
