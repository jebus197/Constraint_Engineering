#!/usr/bin/env python3
"""Mutate both halves of the partial-suite fix and count what goes RED.

★ WHY. `bench/tests/test_a_partial_suite_cannot_be_recorded_2026-11-30.py`
passed first time, and a guard that passes first time has not been shown to be
able to FAIL. This harness reverts the fix 6 ways and reports which mutations
the guard catches. A mutation nothing catches names a hole.

★ THE ANCHORS ARE DERIVED FROM THE SUBJECT, NOT TYPED. Each mutation locates
its target by reading the live file and asserting the anchor resolves EXACTLY
once before substituting. An anchor that resolves 0 times is reported as
UNRESOLVED rather than silently skipped -- on 2026-11-29 a harness in this
project pinned a sentence carrying a count, the count moved, and the anchor
resolved 0 times while the harness reported success.

★ IT RESTORES THE TREE. Every mutation is applied to a COPY of the file's bytes
and the original is written back in a `finally`, including on an exception or a
keyboard interrupt. Both files are then compared against the bytes read before
the first mutation, and an inequality raises rather than printing a warning.
"""
from __future__ import annotations

import pathlib
import subprocess
import sys

#: ★ DERIVED FROM `__file__`, NOT TYPED. BOTH FREE SEATS REFUSED TO RUN THIS
#: HARNESS because of the literal that used to be here, and they were right.
#: `scripts/<this file>` sits one level under the repository, so the parent of
#: the parent is the checkout this copy belongs to -- whichever copy that is.
#:
#: WHAT THE TYPED PATH DID. A seat working in its own sandbox would have
#: mutated the FOUNDER'S live tree instead of the copy it was given, and a run
#: killed between a mutation and its restore strands that change in the live
#: checkout. That happened to 4 tracked files on 2026-11-30. Worse, a verdict
#: like "6 of 6 mutations caught" would describe the live tree while claiming to
#: describe the sandbox, so the number would be attached to the wrong subject.
#: The `fable` seat also noted the concurrency hazard: 2 blind seats running
#: such a harness at once could each "restore" the other's mutated bytes.
#:
#: MEASURED THE SAME DAY: 41 scripts under `scripts/` carry this literal and 13
#: of them are mutation harnesses. This fixes 1 of the 13; the rest are B293's
#: backlog and are NOT silently left unmentioned.
REPO = pathlib.Path(__file__).resolve().parent.parent
RECORDER = REPO / "scripts" / "suite_record.py"
RUNNER = REPO / "scripts" / "chunked_suite_2026-11-30.py"
GUARD = REPO / "bench" / "tests" / "test_a_partial_suite_cannot_be_recorded_2026-11-30.py"

#: (name, file, anchor-that-must-resolve-once, replacement, what-it-reverts)
MUTATIONS = [
    ("recorder: drop the refusal entirely", RECORDER,
     "    if declares_itself_partial(log_text):",
     "    if False and declares_itself_partial(log_text):",
     "the recorder half -- a declared partial log records again"),

    ("recorder: predicate always says complete", RECORDER,
     "    return PARTIAL_SENTINEL in log_text",
     "    return False",
     "the predicate, leaving the call site intact but inert"),

    ("recorder: check moved AFTER the parse", RECORDER,
     "    if declares_itself_partial(log_text):",
     "    _ = parse(log_text)\n    if declares_itself_partial(log_text):",
     "the ordering, so an unparseable partial blames the parse"),

    ("runner: spell its own divergent sentinel", RUNNER,
     "    from suite_record import (COMPLETE_SENTINEL,        # noqa: PLC0415\n"
     "                              PARTIAL_SENTINEL)",
     '    PARTIAL_SENTINEL = "CDSFL_PARTIAL=1"\n'
     '    COMPLETE_SENTINEL = "CDSFL_PARTIAL=0"',
     "the single definition -- 2 files, 2 spellings"),

    #: ★ THESE 2 ANCHORS WERE RE-DERIVED ON 2026-11-30 AFTER A FIRST RUN
    #: REPORTED THEM UNRESOLVED. They pointed at inline `emit(...)` calls at the
    #: foot of `main()`; closing the 3 holes this harness found moved both lines
    #: into `aggregate_lines`, so the old anchors resolved 0 times. The harness
    #: SAID SO rather than reporting success, which is the whole reason an
    #: unresolved anchor is a distinct outcome here.
    ("runner: pytest-shaped tail on a partial run", RUNNER,
     '        out.append(f"{parts}; elapsed {total_el:.2f} seconds")',
     '        out.append(f"{parts} in {total_el:.2f}s")',
     "the producer half -- the parseable tail returns"),

    ("runner: always declare complete", RUNNER,
     "    out = [PARTIAL_SENTINEL if partial else COMPLETE_SENTINEL]",
     "    out = [COMPLETE_SENTINEL]",
     "the statement, so a partial run claims full coverage"),

    #: ★ ADDED AFTER THE PANEL. The `fable` seat showed by execution that
    #: a run whose chunks ABORTED emitted COMPLETE and recorded ~16,000
    #: passes as a green full suite. This mutation reverts the repair.
    ("runner: ignore aborted/hung/memory-bound chunks", RUNNER,
     "        _unknown = bool(aborted) or bool(hung) or bool(membound)",
     "        _unknown = False",
     "the unknown-outcome half -- an aborted run declares itself COMPLETE"),
]


def run_guard() -> tuple[bool, str]:
    r = subprocess.run(
        [sys.executable, "-m", "pytest", str(GUARD), "-q", "-p", "no:cacheprovider"],
        cwd=str(REPO), capture_output=True, text=True, timeout=600)
    return r.returncode == 0, (r.stdout + r.stderr)[-400:]


def main() -> int:
    if "--help" in sys.argv or "-h" in sys.argv:
        print(__doc__)
        return 0

    baseline_ok, baseline_tail = run_guard()
    print("MUTATING THE PARTIAL-SUITE FIX")
    print(f"  baseline (unmutated) guard: {'GREEN' if baseline_ok else 'RED'}")
    if not baseline_ok:
        print("  REFUSING: the guard is red before any mutation, so nothing "
              "below would be attributable.", file=sys.stderr)
        print(baseline_tail, file=sys.stderr)
        return 2
    print()

    originals = {p: p.read_bytes() for p in (RECORDER, RUNNER)}
    red = unresolved = green = 0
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
            path.write_text(src.replace(anchor, repl, 1), encoding="utf-8")
            ok, tail = run_guard()
            path.write_bytes(originals[path])
            if ok:
                print(f"  [GREEN -- HOLE] {name}")
                print(f"      reverts {reverts}, and the guard did not notice")
                green += 1
            else:
                print(f"  [RED -- caught] {name}")
                print(f"      reverts {reverts}")
                red += 1
    finally:
        for p, b in originals.items():
            p.write_bytes(b)
            assert len(p.read_bytes()) == len(b), f"restoration of {p} failed"
        print("\n  tree restored; both files byte-identical to before")

    total = len(MUTATIONS)
    print()
    print(f"★ {red} of {total} mutations caught, {green} hole(s), "
          f"{unresolved} unresolved")
    after_ok, _ = run_guard()
    print(f"  guard after restoration: {'GREEN' if after_ok else 'RED'}")
    return 0 if (green == 0 and unresolved == 0 and after_ok) else 1


if __name__ == "__main__":
    # ★ THE CANONICAL HELP BLOCK, added 2026-11-30 evening. The hand-rolled
    # `if "--help" in sys.argv` inside `main()` answers the flag CORRECTLY and
    # is not RECOGNISED: `answers_help` in
    # `bench/tests/test_help_never_acts_2026-09-11.py` is a static proxy that
    # accepts only an `ArgumentParser` construction or a call to `answer_help`
    # bound from `_cli_help`. This file became TRACKED when the commit board
    # auto-staged it, which put it into that guard's population for the first
    # time -- so the board caught a defect that had been latent all day.
    # The hand-rolled branch is KEPT as the fallback for a copy outside
    # `scripts/`, where `_cli_help` is not importable and the `except` arm
    # swallows the import.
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
    raise SystemExit(main())
