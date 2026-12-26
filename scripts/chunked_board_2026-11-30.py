#!/usr/bin/env python3
"""Run the COMMIT BOARD in chunks, pause on the first failing chunk, resume there.

★ WHY, AND IT IS HIS INSTRUCTION ASKED 4 TIMES. His words, 2026-11-30:
*"We are wasting months rerunning both the board and the suite on each small
failure, when chunking, pausing on a failure and then resuming the failing
chunk (similar to cy protocol) would save us a huge amount of time."* And
earlier the same evening: *"Also have you chunked the board(for the same
reasons) as we previously agreed?"*, and before that *"Are you still using
'chunking' on the board, so not every board failure requires a full rerun?"*
and *"You only fix the chunk that fails, rather than run through a fresh board
run on every failure?"*

The answer each time was no. `scripts/chunked_suite_2026-11-30.py` could only
run the FULL-SUITE glob, so the board -- a different population of 366 files
declared in `hooks/pre-commit` -- could not be chunked at all.

★ WHAT IT COSTS TO NOT HAVE THIS, from the project's own ledger rather than
from argument. Producer:
`scripts/what_the_commit_gate_actually_costs_over_time_2026-11-08.py` over
`.cdsfl_tmp/precommit_durations.jsonl`, 148 determinate rows with 37 excluded
under 120 s as indeterminate. The gate REFUSES 82 of 148 = 0.554054, Wilson
[0.473612, 0.631761], Clopper-Pearson [0.470203, 0.635698] on 2 routes agreeing
to 0.00e+00. So landing 1 batch costs 1/(1-p) = 2.242424 boards in expectation
-- SymPy exact 74/33, NumPy and mpmath agreeing to 4.44e-16 -- at a mean board
of 2499.817568 s, which is 93.43 min per landed batch and 79.15 to 113.14 min
across the Wilson interval. **Every pinned figure in the instruction files has
drifted: they say 92 boards, a mean of 1876.858696 s and a refusal rate of
0.478261, which understates the real cost by 1.5583x.**

★ WHAT THIS IS. It runs the board's OWN declared file list, in chunks. A green
finish leaves a record of the board (`bench/board_budget.py:record_board`) that
names the exact files it passed on.

★ THE FILE LIST IS DERIVED FROM THE HOOK, NEVER TYPED. A typed copy drifts from
the gate the moment a guard is added, and a verification run over the wrong
population is worse than none -- that is `a preflight must judge the gate's
population`, measured on 2026-11-26 at 33 of 351 board files = 0.094017.

★ PAUSE-AND-RESUME IS THE POINT, and it is `cy` applied to a board. On the
first failing chunk the run STOPS and names the chunk index and the failing
test identities. Fix it, re-check it with `--only <index>`, then carry on with
`--resume-from auto`: on from that chunk to the end, then once round the earlier
chunks, whose passes describe the files as they were before the fix. When every
chunk has passed on the files as they now are, the board is green. His words,
2026-12-23: "A green board is a green board, surely?" A second full pass adds
nothing, and none is asked for.

★ WHAT IS NOT CLAIMED. Per-process isolation resets module state, import order
and fixture scope at every chunk boundary, so a chunked result is not identical
to a monolithic one for an order-dependent test. **No measurement exists of how
many of this suite's tests are order-dependent**, which is the open question
B292 records.
"""
from __future__ import annotations

import argparse
import math
import os
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
HOOK = REPO / "hooks" / "pre-commit"
CHUNKED = REPO / "scripts" / "chunked_suite_2026-11-30.py"
STATE = REPO / ".cdsfl_tmp" / "chunked_board_state.json"
READY = REPO / "scripts" / "ready_for_a_run_2026-12-23.py"

#: The board's declared population, read out of the hook. A path is counted
#: once, in the order the hook names it, so a chunk index is stable between
#: runs and `--resume-from` means the same thing twice.
_TESTPATH = re.compile(r"(bench/tests/test_[A-Za-z0-9_.\-]+\.py)")


def board_files() -> tuple[list[str], list[str]]:
    """(files that exist, declared-but-absent), in the hook's own order."""
    if not HOOK.is_file():
        raise SystemExit(f"REFUSING: {HOOK} does not exist, so the board's "
                         f"population cannot be derived and a typed copy would "
                         f"describe a different gate")
    seen: set[str] = set()
    order: list[str] = []
    for m in _TESTPATH.finditer(HOOK.read_text(encoding="utf-8")):
        f = m.group(1)
        if f not in seen:
            seen.add(f)
            order.append(f)
    exists = [f for f in order if (REPO / f).is_file()]
    absent = [f for f in order if not (REPO / f).is_file()]
    return exists, absent


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--chunk", type=int, default=12,
                    help="test files per chunk (default 12)")
    ap.add_argument("--resume-from", default="1", metavar="N",
                    help="`auto` carries on after a fix: from where the last leg "
                         "stopped to the end, then the earlier chunks that have "
                         "not passed on the files as they are now. A number runs "
                         "from that chunk to the end and nothing else (default 1)")
    ap.add_argument("--only", default="",
                    help="comma-separated chunk indices to run and nothing "
                         "else, for re-checking exactly 1 fixed chunk")
    ap.add_argument("--list", action="store_true",
                    help="print the derived population and the chunk map, run "
                         "nothing")
    a = ap.parse_args(argv)

    files, absent = board_files()
    if not files:
        print("REFUSING: the hook declares 0 test files", file=sys.stderr)
        return 2

    #: ★ `auto` IS HANDED ON, NOT WORKED OUT HERE, since 2026-12-23. This script
    #: used to resolve it and pass the runner a NUMBER, so a position nothing but
    #: this script had chosen arrived looking like the operator's own, and a second
    #: check was needed here to undo that. The runner settles it, in 1 place, from
    #: the results of the earlier legs.
    if str(a.resume_from).strip().lower() == "auto":
        a.resume_from = "auto"
        print("[cy] --resume-from auto -> the runner carries on from where the last "
              "leg stopped, then goes round to the earlier chunks", file=sys.stderr)
    else:
        try:
            a.resume_from = int(str(a.resume_from).strip())
        except ValueError:
            print(f"REFUSING: --resume-from takes a 1-based chunk index or "
                  f"`auto`, not {a.resume_from!r}", file=sys.stderr)
            return 2
        if a.resume_from < 1:
            print(f"REFUSING: --resume-from is 1-based, got {a.resume_from}",
                  file=sys.stderr)
            return 2
    n_chunks = math.ceil(len(files) / a.chunk)
    print(f"BOARD POPULATION, derived from {HOOK.relative_to(REPO)}: "
          f"{len(files)} file(s)"
          + (f"  ({len(absent)} declared but ABSENT: {absent[:3]})" if absent else ""))
    print(f"  {n_chunks} chunk(s) of up to {a.chunk}")
    if a.resume_from != "auto" and a.resume_from > 1:
        print(f"  RESUMING AT CHUNK {a.resume_from}: chunks 1 to "
              f"{a.resume_from - 1} are NOT re-run and this run speaks only for "
              f"{a.resume_from} onwards")
    if a.only:
        print(f"  ONLY chunks {a.only}: this run speaks for nothing else")
    if a.list:
        for i in range(n_chunks):
            part = files[i * a.chunk:(i + 1) * a.chunk]
            print(f"  chunk {i+1:3d}: {len(part)} file(s)  {part[0]} ...")
        return 0

    #: ★ IN ORDER BEFORE THE 1ST CHUNK, as `hooks/pre-commit` does it for the board
    #: that a commit starts. Not for `--only`, which re-checks 1 repaired chunk.
    if not a.only and subprocess.run([sys.executable, str(READY)],
                                     cwd=str(REPO), env=dict(os.environ)).returncode:
        print("REFUSING: the lines above name what has to be put right first. "
              "No test has run.", file=sys.stderr)
        return 2

    STATE.parent.mkdir(parents=True, exist_ok=True)
    listfile = STATE.parent / "chunked_board_files.txt"
    listfile.write_text("\n".join(files) + "\n", encoding="utf-8")

    env = dict(os.environ)
    env["CDSFL_CHUNK_FILES"] = str(listfile)
    env["CDSFL_CHUNK"] = str(a.chunk)
    env["CDSFL_CHUNK_START"] = str(a.resume_from)
    if a.only:
        env["CDSFL_CHUNK_ONLY"] = a.only
    #: ★ STOP ON THE FIRST FAILING CHUNK. That is the pause half of his
    #: instruction: without it a chunked run is merely a slower board.
    env["CDSFL_CHUNK_STOP_ON_FAIL"] = "1"

    print(f"\n  handing off to {CHUNKED.relative_to(REPO)} with the board's own "
          f"list, stopping on the first failing chunk\n", flush=True)
    r = subprocess.run([sys.executable, str(CHUNKED)], cwd=str(REPO), env=env)
    if r.returncode == 0:
        print(f"\n★ THE BOARD IS GREEN: all {n_chunks} chunk(s) have passed on the "
              f"files as they are now.")
    elif r.returncode == 2:
        #: ★ EXIT 2 IS A REFUSAL TO START, NOT A CHUNK FAILURE, and reporting it
        #: as one sends the reader hunting for a broken test that does not
        #: exist. Seen on this script's first run: the memory ceiling refused
        #: the whole run and the message said "a chunk failed".
        print(f"\n★ the chunked runner REFUSED TO START (exit 2) -- no chunk "
              f"ran, so nothing here is a test failure. Its own message above "
              f"says why; the usual cause is the derived memory ceiling sitting "
              f"below the peak expected at {a.chunk} file(s) per chunk, and the "
              f"remedy is a SMALLER --chunk rather than a raised ceiling.",
              file=sys.stderr)
    else:
        print(f"\n★ NOT GREEN YET (exit {r.returncode}). Either a chunk failed or "
              f"some have not passed on the files as they are now; the lines above "
              f"say which. Fix a failure, re-check it alone with --only <index>, "
              f"then carry on with --resume-from auto.", file=sys.stderr)
    return r.returncode


if __name__ == "__main__":
    #: ★ NO `answer_help` HERE, AND THE REASON IS MEASURED NOT STYLISTIC. Its
    #: `takes_no_arguments` defaults to True, and with that it REFUSES every
    #: flag with exit 2 BEFORE this script's own parser is reached -- so
    #: `--list`, `--only`, `--resume-from` and `--chunk` would every one be
    #: unreachable, which is the additive standard's symmetric form. My first
    #: version of this file did exactly that and its own guard caught it on the
    #: first run: `chunked_board_2026-11-30.py: unrecognised argument(s):
    #: --list`. The identical trap is recorded verbatim in
    #: `scripts/was_the_panel_line_ignored_2026-11-23.py` as entry B214.
    #:
    #: argparse answers `--help` itself, with the real flag list, which is also
    #: what `test_no_script_uses_both` in
    #: `bench/tests/test_fresh_clone_is_actually_run_2026-09-11.py` requires:
    #: a script carrying BOTH forms hides its own flags from the reader.
    raise SystemExit(main())
