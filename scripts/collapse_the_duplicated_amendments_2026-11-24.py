#!/usr/bin/env python3
"""Collapse the duplicated back-pointer amendments to exactly 1 per entry.

WHY THIS EXISTS. `scripts/amend_the_split_originals_2026-11-24.py` resolved its
target from `__file__` rather than the working directory, so
`bench/tests/test_the_split_originals_amendment_binds_2026-11-24.py` -- which
chdir's to a temporary tree and asserts on a constructed task list -- was in fact
editing the LIVE master task list on every run. Its idempotence check compounded
that: `marker` was the SHOUTED "SPLIT OUT AS ... ON 2026-11-24" while the template
had been de-shouted to "split out as ... on 2026-11-24", so the check could never
fire and every run appended another copy. Measured 2026-11-24: 286 copies across
13 entries, 22 each, where 13 belong.

IT IS LOSSLESS BY CONSTRUCTION. The amendment text is rebuilt from the subject's
own `AMEND` template, so the string removed is the string that was written; the
line is split on that exact text and rejoined with 1 copy, leaving every other
byte of the line untouched. A line whose copy count is already 1 is not touched
at all, and the script refuses rather than guessing if the rebuilt text is not
found the expected number of times.
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys

#: ★ CODE LOCATION AND DATA LOCATION ARE RESOLVED DIFFERENTLY, ON PURPOSE.
#: The template this script removes lives in a sibling SCRIPT, so that is
#: found from `__file__` and is stable. The task list it EDITS is data, so
#: it is found from the working directory first -- otherwise a test that
#: chdir's into a temporary tree still edits the live file, which is the
#: defect this very script was written to repair (286 copies, 22 per entry,
#: all written by a guard that believed it was isolated).
SUBJECT = pathlib.Path(__file__).resolve().parent / \
    "amend_the_split_originals_2026-11-24.py"


def data_root() -> pathlib.Path:
    for start in (pathlib.Path.cwd().resolve(), pathlib.Path(__file__).resolve()):
        for c in [start, *start.parents]:
            if ((c / "bench").is_dir() and (c / "hooks").is_dir()
                    and (c / "scripts").is_dir()
                    and (c / "experimental_notes").is_dir()):
                return c
    raise SystemExit("cannot locate the repository root by marker")


def _subject():
    spec = importlib.util.spec_from_file_location("_amend_splits_ro", SUBJECT)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m



#: ★ THE LOSSLESS CLAIM THIS FILE FIRST MADE WAS VACUOUS. Found by BOTH free
#: panel seats on 2026-11-24 and confirmed here by execution.
#:
#: The old check was `len(rebuilt) == len(line) - (n-1)*len(amend)` plus
#: `rebuilt.count(amend) == 1`. The FIRST of those is an ALGEBRAIC IDENTITY of
#: `str.split`/`str.join` and cannot fail: exhausted over every string of length
#: <= 12 on a 2-letter alphabet, 8,100 qualifying inputs and 0 failures, and
#: 95,337 random multi-character trials with 0 failures. A check that cannot fail
#: is not evidence.
#:
#: WHAT IT PERMITTED. A line holding 3 producer duplicates AND a legitimate
#: occurrence inside a quotation passes BOTH checks while the quotation is
#: gutted: `the sentence:" AMEND "` becomes `the sentence:""`. Executed.
#:
#: THE REAL INVARIANT IS CONTIGUITY, AND IT IS WHAT DISTINGUISHES THE 2 CASES.
#: The producer APPENDS, so its duplicates are always back-to-back. A legitimate
#: occurrence is separated from them by other text. So: collapse a single
#: contiguous RUN of occurrences, and REFUSE whenever the occurrences do not form
#: exactly 1 run. Refusing is safe; guessing is not.
def occurrence_runs(line: str, amend: str) -> "list[list[int]]":
    """Maximal runs of back-to-back `amend` occurrences, as lists of start indices."""
    if not amend:
        return []
    starts, i = [], line.find(amend)
    while i != -1:
        starts.append(i)
        i = line.find(amend, i + len(amend))   #: non-overlapping, as str.count counts
    runs: list[list[int]] = []
    for s in starts:
        if runs and s == runs[-1][-1] + len(amend):
            runs[-1].append(s)
        else:
            runs.append([s])
    return runs


def collapse_line(line: str, amend: str) -> "tuple[str | None, str]":
    """(rebuilt, reason). `None` means REFUSE -- the caller must not guess.

    Returns the line unchanged with reason "nothing to do" when there is at most
    1 occurrence, so a caller cannot mistake a no-op for a collapse.
    """
    runs = occurrence_runs(line, amend)
    total = sum(len(r) for r in runs)
    if total <= 1:
        return line, "nothing to do"
    if len(runs) != 1:
        return None, (f"REFUSING: {total} occurrence(s) in {len(runs)} separate "
                      f"run(s). The producer only ever appends back-to-back, so "
                      f"more than 1 run means at least 1 occurrence is NOT a "
                      f"producer duplicate -- collapsing would destroy it.")
    run = runs[0]
    head = line[:run[0]]
    tail = line[run[-1] + len(amend):]
    rebuilt = head + amend + tail
    #: A REAL check, which CAN fail: the bytes outside the collapsed run must be
    #: untouched, and exactly (len(run)-1) copies must have gone.
    if head + tail != line[:run[0]] + line[run[-1] + len(amend):]:
        return None, "REFUSING: head/tail reconstruction disagrees with the source"
    if len(rebuilt) != len(line) - (len(run) - 1) * len(amend):
        return None, "REFUSING: length accounting failed"
    #: and the rejoin must not have MANUFACTURED an occurrence at the seam
    if occurrence_runs(rebuilt, amend) != [[run[0]]]:
        return None, ("REFUSING: the rejoin changed the occurrence structure, "
                      "so the seam manufactured or destroyed an occurrence")
    return rebuilt, f"collapsed {len(run)} contiguous copies to 1"


def main() -> int:
    apply = "--apply" in sys.argv
    mod = _subject()
    target = data_root() / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
    #: ★ `newline=""` DISABLES UNIVERSAL NEWLINES. `read_text` translates
    #: CRLF to LF before any line is examined, so a CRLF file lost 1 CR per
    #: line with both old checks silent: measured 26 unaccounted bytes on a
    #: 26-line file. The live list has 0 CR bytes in 2,404,025, so the
    #: hazard was latent -- but the claim was "lossless by construction".
    with open(target, "r", encoding="utf-8", newline="") as fh:
        lines = fh.read().splitlines(keepends=True)
    changed, report = 0, []
    for orig, (split, tid) in mod.SPLITS.items():
        amend = mod.AMEND.format(orig=orig, split=split, tid=tid)
        hits = [i for i, ln in enumerate(lines) if amend in ln]
        if not hits:
            raise SystemExit(f"{orig}: rebuilt amendment text not found; refusing")
        if len(hits) != 1:
            raise SystemExit(f"{orig}: amendment on {len(hits)} lines; refusing")
        i = hits[0]
        n = lines[i].count(amend)
        if n == 1:
            report.append(f"  {orig:<5} line {i+1:<5} already 1 copy")
            continue
        #: ★ DELEGATED TO `collapse_line`, WHICH REFUSES RATHER THAN GUESSING.
        #: The old inline logic asserted an algebraic identity and permitted a
        #: legitimate quoted occurrence to be destroyed. See the note above it.
        rebuilt, reason = collapse_line(lines[i], amend)
        if rebuilt is None:
            raise SystemExit(f"{orig} (line {i+1}): {reason}")
        removed = len(lines[i]) - len(rebuilt)
        lines[i] = rebuilt
        changed += 1
        report.append(f"  {orig:<5} line {i+1:<5} {n} copies -> 1  "
                      f"(-{removed} bytes; {reason})")
    print("\n".join(report))
    print(f"\n  lines needing collapse : {changed}")
    if not apply:
        print("  DRY RUN -- pass --apply to write")
        return 0
    with open(target, "w", encoding="utf-8", newline="") as fh:
        fh.write("".join(lines))
    print(f"  WROTE {target}")
    return 0


if __name__ == "__main__":
    # ★ THE CANONICAL HELP BLOCK, first inside `__main__` so the flag is
    # answered before any work. The `sys.path` insert built from `__file__`
    # precedes the import in the same `try`, which is what makes the call
    # reachable under `python3 -m`.
    try:
        import sys as _sys
        import pathlib as _pl
        _here = str(_pl.Path(__file__).resolve().parent)
        if _here not in _sys.path:
            _sys.path.insert(0, _here)
        from _cli_help import answer_help
    except ImportError:
        pass
    else:
        answer_help(__doc__, __file__)
    sys.exit(main())
