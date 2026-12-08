#!/usr/bin/env python3
"""The commit board's ceiling, and it can only ever FALL.

★ HIS INSTRUCTION, 2026-12-08: an unbreakable enforcement of the development
best practices measured that night. This is the mechanism; the findings it
enforces are recorded in `experimental_notes/THE_BOARD_BUDGET_2026-12-08.md`.

WHAT WENT WRONG, MEASURED FROM THE REPOSITORY ITSELF. The board was created on
2026-09-09 with 4 guard files, and all 4 were DOCUMENTATION checks -- 
`test_documentation_drift_guards_2026-08-25.py`,
`test_recovery_memory_doc_repairs.py`,
`test_memory_index_limits_match_the_loader_2026-09-01.py` and
`test_line_citations_resolve_2026-09-01.py`. Not one touched the experiment
harness. It reached 382 files in 89 days, a growth of 4.683514 guards per day,
95 per cent CI [4.122319, 5.244708], p = 1.645600e-29, r2 = 0.735941 on 2
agreeing routes. A documentation linter became the instrument that certifies
experiments, and it kept a linter's semantics -- run everything, every time --
at a test suite's cost.

WHY A RULE WOULD NOT HAVE STOPPED IT, which is why this is code. The per-turn
`[suite]` reminder has stated "a NEW guard adds 16.9s to every later run, for
ever" on every single turn, and the board grew from 128 to 382 THROUGH it --
2.98x, at maximum reminder frequency. His own `no-word-numbers` ruling records
the general form: "The failure was never the absence of a rule or a checker; it
was never running the checker."

THE DESIGN, CHOSEN BY PROOF RATHER THAN BY JUDGEMENT. 3 candidates were put to
z3 over a 10-step horizon:
  1. NO CEILING (today): growth past 10000 is `sat`. Unbounded.
  2. A FIXED ceiling with one-in-one-out: growth past the cap is `unsat`, adding
     is still `sat` -- but nothing ever COMPELS a fall, so the board would sit
     at 382 for ever.
  3. A NON-INCREASING ceiling tracking the low-water mark: a RISE is `unsat`,
     growth past the cap is `unsat`, adding is still `sat`, a 32-file target is
     `sat` so it needs no flag day, and -- the clause that matters -- headroom
     once given up CANNOT return, `unsat`.
Candidate 3 is implemented. SymPy puts the distance to a 32-file commit gate at
`ceiling((n0 - target)/per_batch)`: 14 batches at 25 guards moved per batch, 7
at 50.

THE CEILING IS ON FILE COUNT AND THAT IS A STATED COMPROMISE, not the end state.
Cost is what matters and seconds are the right unit -- half the board's time
sits in about 48 of its 382 files. But per-guard seconds were UNAVAILABLE until
2026-12-08, because the hook's durations retention was built for the monolithic
board and went blind when chunking became the default: `summarise()` kept only
the counted tail, so each chunk's `--durations` table was discarded before the
hook could grep for it. That is repaired in the same batch as this file, so a
SECONDS ceiling becomes derivable from the next board and should replace the
file count then. Until then a file count is monotone, available and honest about
being a proxy.

WHAT THIS DOES NOT DO. It does not decide which guards belong on the board. That
is the tier split -- a commit gate measured in minutes, an experiment gate run
once before a run, and the full suite on a schedule -- and it goes to the free
panel before it lands, per his standing rule that anything changing WHEN A LIVE
GATE REFUSES is reviewed regardless of size.
"""
from __future__ import annotations

import pathlib
import re
import subprocess

#: ★ THE CEILING. NON-INCREASING BY CONSTRUCTION AND BY GUARD.
#: Founder ruling 2026-12-08. It is seeded at the board's size on that date so
#: the mechanism costs nothing to adopt and refuses the very next growth.
#: RAISING THIS NUMBER IS REFUSED by `check()` against the value at HEAD, so a
#: rise cannot land without rewriting history -- and the line names his ruling,
#: so a silent raise is a visible falsification of his words.
#:
#: ★ THE SEED IS 383 AND NOT 382, AND THE 1 EXTRA FILE IS THIS
#: MECHANISM'S OWN GUARD. `test_the_board_ceiling_only_falls_2026-12-08.py`
#: must be ON the board, because a guard the board does not run cannot
#: notice the hook's block being deleted -- `additive-standard`'s
#: symmetric half. So 383 is the LAST number this board will ever rise to;
#: from here it only falls.
BOARD_CEILING = 383

#: ★ THE AUTHORITY, SPLIT INTO ITS 2 HALVES AND CORRECTED 2026-12-08. This read
#: `"founder, 2026-12-08"`, which attributed the NUMBER 383 to him. He did not
#: name a number. What he instructed, verbatim, was "an unbreakable enforcement
#: of your developer best practices findings above" -- the PRINCIPLE. The number
#: is MINE and it is a MEASUREMENT: the board's size when the mechanism was
#: built. Writing his name beside my figure is the shape this project already
#: recorded twice as `rejected advice acquires authority`, where a rule acquired
#: his name without his words behind it, and he struck it both times.
CEILING_PRINCIPLE_RULED_BY = "founder, 2026-12-08: unbreakable enforcement"
CEILING_NUMBER_MEASURED_BY = "CC1, 2026-12-08: the board's size when built"
#: Kept as the old name so no caller breaks, now naming BOTH halves honestly.
CEILING_RULED_BY = (f"{CEILING_PRINCIPLE_RULED_BY}; the number itself by "
                    f"{CEILING_NUMBER_MEASURED_BY}")

#: ★ THE 1 FILE THE BOARD-SIZE RATCHET MAY ADMIT, AND IT RETIRES ITSELF. The
#: ratchet below refuses any growth above the board as committed at HEAD. The
#: mechanism's own guard is the single file whose addition cannot be avoided,
#: because `additive-standard` requires every addition to be executed by a test
#: and without this file the ceiling is untested. The exception applies ONLY
#: while that file is ABSENT at HEAD, so the commit that lands it also ends the
#: exception -- no stale allowance can survive, which is the failure mode
#: `an exemption is real and still needed` exists to catch.
RATCHET_SEED_FILE = "bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py"

_GUARDS = re.compile(r'GUARDS="(.*?)"', re.S)


def repo_root(start: pathlib.Path | None = None) -> pathlib.Path:
    here = (start or pathlib.Path(__file__)).resolve()
    for p in [here] + list(here.parents):
        if (p / "hooks" / "pre-commit").is_file():
            return p
    raise FileNotFoundError("no hooks/pre-commit above " + str(here))


def board_files(repo: pathlib.Path | None = None) -> list[str]:
    """The board's DECLARED list, from the hook that declares it.

    READ FROM THE HOOK, never from a second list. `cy_resume_2026-12-01.py`
    keeps its own derivation and returns 384 against the hook's 382 -- 2 files
    it names that the hook does not -- which is the `do not re-derive a
    population a helper defines` failure, filed as pf:81726586134b.
    """
    r = repo or repo_root()
    t = (r / "hooks" / "pre-commit").read_text(encoding="utf-8")
    m = _GUARDS.search(t)
    if not m:
        return []
    return [x.strip() for x in m.group(1).split() if x.strip()]


def ceiling_at_head(repo: pathlib.Path | None = None) -> tuple:
    """(ceiling, state). state is "read", "absent" or "no-git".

    ★ THE 3-WAY ANSWER IS A P-PASS REPAIR OF THIS FILE'S OWN FIRST VERSION,
    2026-12-08, and the defect is worth keeping on the record because it is the
    classic way a new gate dies. That version returned None for BOTH "the file
    is not committed yet" and "git is unavailable", and `check()` refused on
    None -- so the very first run, before this file had ever landed, REFUSED
    the commit that would have introduced it. A mechanism whose first act is to
    block its own adoption gets an escape set on day 1 and is never unset.
    The 2 cases are now distinguished by asking git whether it works AT ALL
    before concluding anything about this path.
    """
    r = repo or repo_root()
    try:
        subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(r),
                       capture_output=True, text=True, check=True)
    except (subprocess.CalledProcessError, OSError):
        return None, "no-git"
    try:
        out = subprocess.run(
            ["git", "show", "HEAD:bench/board_budget.py"],
            cwd=str(r), capture_output=True, text=True, check=True).stdout
    except (subprocess.CalledProcessError, OSError):
        #: git works and the path is not in HEAD: this is the FIRST landing.
        return None, "absent"
    m = re.search(r"^BOARD_CEILING\s*=\s*(\d+)", out, re.M)
    return (int(m.group(1)), "read") if m else (None, "absent")


def board_at_head(repo: pathlib.Path | None = None) -> int | None:
    """The board's SIZE as committed at HEAD, or None if HEAD has no readable hook.

    ★ ADOPTED FROM THE FREE PANEL, 2026-12-08, round
    `batch_board_ceiling_tier_gate_b215_2026-12-08`. BOTH seats found the same
    defect INDEPENDENTLY and each delivered this function with a falsifier run
    against the real module in a real git repository.

    WHAT WAS WRONG, and it was a defect in this module's own claim. `check()`
    compared the board against `BOARD_CEILING` alone and against the CEILING at
    HEAD -- so the CONSTANT could not rise, but the BOARD could refill any gap
    it had given up: 383 -> 380 -> 383 was admitted. `low_water()` was read by
    NO deciding path, confirmed by walking `check()`'s own AST: it calls
    `board_files`, `ceiling_at_head`, `len` and `repo_root`, and nothing else.
    So the z3 result quoted in this module was a property of the MODEL and not
    of the CODE, and the docstring's claim that headroom once given up cannot
    return was false. `low_water` was an addition nothing reached -- the
    additive standard's symmetric clause, broken here by its own author.

    THAT 2 INDEPENDENT READERS BOTH READ THE CLAIM THE SAME WAY IS THE ARGUMENT
    FOR IMPLEMENTING IT rather than withdrawing it, which seat `fable` named as
    the alternative. A proven design is not discarded for an implementation
    convenience.
    """
    r = repo or repo_root()
    try:
        t = subprocess.run(["git", "show", "HEAD:hooks/pre-commit"],
                           cwd=str(r), capture_output=True, text=True,
                           check=True).stdout
    except (subprocess.CalledProcessError, OSError):
        return None
    m = _GUARDS.search(t)
    if not m:
        return None
    n = len([x for x in m.group(1).split() if x.strip()])
    #: 0 is returned as None: an unparseable board must not read as an empty
    #: one, which would make every growth look like a fall.
    return n or None


def seed_file_is_new_at_head(repo: pathlib.Path | None = None) -> bool:
    """Is `RATCHET_SEED_FILE` absent from the board at HEAD?

    The exception's own precondition, isolated so a test can drive it and a
    mutation can revert it. True only while the mechanism's guard has not yet
    landed; False for ever after, which is what makes the allowance
    self-retiring rather than a standing hole.
    """
    r = repo or repo_root()
    try:
        t = subprocess.run(["git", "show", "HEAD:hooks/pre-commit"],
                           cwd=str(r), capture_output=True, text=True,
                           check=True).stdout
    except (subprocess.CalledProcessError, OSError):
        return False
    m = _GUARDS.search(t)
    if not m:
        return False
    return RATCHET_SEED_FILE not in set(m.group(1).split())


def low_water(repo: pathlib.Path | None = None) -> int:
    """The ceiling THIS board implies: the smaller of the board and the cap.

    This is the ratchet. Once the board is smaller than the ceiling, that size
    becomes the new ceiling and the headroom is gone -- which is the property
    z3 reports as `unsat` for recovery after a dip.
    """
    return min(len(board_files(repo)), BOARD_CEILING)


def check(repo: pathlib.Path | None = None) -> tuple[bool, str]:
    """(may this commit land, why not). The ONLY decision function here.

    2 refusals, and they are separate because they fail for different reasons:
      1. THE BOARD EXCEEDS THE CEILING -- someone added a guard without
         removing one. The remedy is in the message: move one to the suite.
      2. THE CEILING ITSELF ROSE -- someone raised the number instead of
         earning the room. This is the one a rule could never catch, because
         the rule and the number would have been edited in the same commit.
    """
    r = repo or repo_root()
    n = len(board_files(r))
    if n == 0:
        return False, ("the board declares 0 guard files, so either the hook "
                       "has no GUARDS block or it could not be parsed. "
                       "REFUSING rather than reading an unparseable board as "
                       "an empty one, which would pass every ceiling.")
    #: ★ THE BOARD-SIZE RATCHET RUNS FIRST, AND THE PLACEMENT IS THE FIX. Put
    #: after the `state` dispatch below it was UNREACHABLE on the very commit
    #: that lands this module: `ceiling_at_head` reports "absent" because the
    #: constant does not exist at HEAD, the first-landing branch RETURNS, and
    #: the ratchet never runs. Measured at 382 at HEAD against 383 in the tree,
    #: where the clause should have had something to say. The 2 properties are
    #: independent -- this one needs the BOARD at HEAD, the one below needs the
    #: CEILING at HEAD -- so gating one behind the other was a defect, not an
    #: ordering preference. Found by running `check()` and reading which branch
    #: answered, not by reading the code.
    head_n = board_at_head(r)
    if head_n is not None and n > head_n:
        #: THE SELF-RETIRING SEED. See RATCHET_SEED_FILE: while the mechanism's
        #: own guard is absent at HEAD, the single file that lands it is
        #: admitted, because the alternative is a mechanism that forbids its
        #: own test. Growth of MORE than that 1 file is still refused, and the
        #: allowance ends the moment the file is committed.
        seeding = (seed_file_is_new_at_head(r)
                   and n == head_n + 1
                   and RATCHET_SEED_FILE in set(board_files(r)))
        if not seeding:
            return False, (
                f"THE BOARD GREW from {head_n} files at HEAD to {n}. Headroom "
                f"given up is NOT returned -- the bound is the low-water mark, "
                f"not the {BOARD_CEILING} constant, so being under the "
                f"constant is not permission. Move {n - head_n} guard(s) into "
                f"the full suite, which still runs them; one-in-one-out at "
                f"{head_n} is allowed.")
    head, state = ceiling_at_head(r)
    if state == "no-git":
        return False, (
            "git could not be reached, so a RISE in the ceiling cannot be "
            "detected. REFUSING rather than failing open: a ceiling that "
            "evaporates when git is unavailable is not a ceiling. Escape, "
            "deliberately and visibly: CDSFL_BOARD_BUDGET_OK=1.")
    if state == "absent":
        #: THE FIRST LANDING. There is nothing to compare against, so the
        #: ceiling SEEDS itself at the board's current size and the ratchet
        #: begins from the next commit. Allowing this is not a weakening: the
        #: board-size check below still applies, and a seed above the board
        #: would be caught by it.
        if n > BOARD_CEILING:
            return False, (
                f"FIRST LANDING, and the seeded ceiling {BOARD_CEILING} is "
                f"already below the board's {n} files. Seed it at {n} or move "
                f"{n - BOARD_CEILING} guard(s) to the suite.")
        return True, (
            f"FIRST LANDING: no ceiling at HEAD to compare against, so "
            f"{BOARD_CEILING} seeds the ratchet at the board's current {n} "
            f"file(s). Every later commit is checked against it and it can "
            f"only fall.")
    if BOARD_CEILING > head:
        return False, (
            f"THE CEILING WAS RAISED from {head} to {BOARD_CEILING}. It is "
            f"NON-INCREASING by {CEILING_RULED_BY}. Earn the room by moving a "
            f"guard off the board into the full suite -- nothing is deleted "
            f"and nothing stops running; it stops running on EVERY COMMIT.")
    if n > BOARD_CEILING:
        return False, (
            f"THE BOARD IS {n} FILES AGAINST A CEILING OF {BOARD_CEILING}. "
            f"Adding a guard is fine; adding one WITHOUT removing one is not. "
            f"The board was 4 files on 2026-09-09, all 4 of them documentation "
            f"checks, and grew at 4.683514 per day to 382. Move {n - BOARD_CEILING} "
            f"guard(s) into the full suite, which still runs them.")
    if n < BOARD_CEILING:
        return True, (
            f"board {n} of {BOARD_CEILING}: the ceiling should now be lowered "
            f"to {n}, because headroom kept is headroom that will be used.")
    return True, f"board {n} of {BOARD_CEILING}: at the ceiling, one-in-one-out."


def main(argv: list | None = None) -> int:
    import sys
    if argv is None:
        argv = sys.argv[1:]
    if "--help" in argv or "-h" in argv:
        print(__doc__)
        return 0
    ok, why = check()
    print(("board budget OK: " if ok else "board budget REFUSES: ") + why)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
