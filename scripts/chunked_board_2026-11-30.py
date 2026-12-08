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

★ WHAT THIS IS AND IS NOT. It runs the board's OWN declared file list, in
chunks, as the VERIFICATION before a commit. It does NOT replace
`hooks/pre-commit`: that hook still runs its monolithic board and it is what
LANDS a commit. Chunking the hook itself changes when a live gate refuses, so
it goes to a free panel first. What this removes is the re-running of 366 files
to re-check a fix that touched 1 of them.

★ THE FILE LIST IS DERIVED FROM THE HOOK, NEVER TYPED. A typed copy drifts from
the gate the moment a guard is added, and a verification run over the wrong
population is worse than none -- that is `a preflight must judge the gate's
population`, measured on 2026-11-26 at 33 of 351 board files = 0.094017.

★ PAUSE-AND-RESUME IS THE POINT, and it is `cy` applied to a board. On the
first failing chunk the run STOPS and names the chunk index and the failing
test identities. Fix, then `--resume-from <index>` re-runs from there. Chunks
before it were green against a very slightly older tree, which is why a single
monolithic board is still required to LAND the commit: this bounds the
iterate-and-fix loop, it does not replace the final verification.

★ WHAT IS NOT CLAIMED. Per-process isolation resets module state, import order
and fixture scope at every chunk boundary, so a chunked result is not identical
to a monolithic one for an order-dependent test. **No measurement exists of how
many of this suite's tests are order-dependent** -- that is the open question
B292 records as owed to the panel. A chunk that passes here is evidence, not
proof, and the monolithic board remains the arbiter.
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


def vet_resume_position(start: int, files: list, chunk: int) -> tuple:
    """(position to use, why it was lowered). THE SAME VET THE RUNNER APPLIES.

    ★ THE SECOND ROUTE INTO AN UNVETTED RESUME, FOUND AND CLOSED 2026-12-08.
    `--resume-from auto` RESOLVES the position here and then hands the runner a
    NUMBER at `env["CDSFL_CHUNK_START"]`. The runner exempts an explicit number
    from its own recordability downgrade BY DESIGN, because an explicit position
    is the operator's decision. So a position THIS SCRIPT DERIVED arrived
    looking like one the operator CHOSE, and the downgrade was bypassed on this
    route alone. That is the same 1-of-2-routes shape the free panel found in
    the partial-exit repair on 2026-12-07 -- `partial` closed and `red` left
    open -- and it is closed here rather than left for a panel to find again.

    NEITHER THE PREDICATE NOR THE POPULATION IS RE-DERIVED, which is the whole
    point: the predicate is the runner's own `resume_is_recordable` and the
    uncovered set is `suite_record.coverage_missing`, both reached through the
    runner's own import so a fail-closed stub applies here too.

    THE IMPORT IS NEUTRALISED AND THAT IS NOT COSMETIC.
    `chunked_suite_2026-11-30.py` resolves `CDSFL_CHUNK_START` AT IMPORT TIME,
    so importing it while that variable reads `auto` would resolve a resume as a
    SIDE EFFECT OF AN IMPORT and print a second, contradictory `[cy]` line. The
    variable is forced to "1" -- its own default, which resolves nothing --
    across the import and restored afterwards in a `finally`.
    """
    import importlib.util
    _saved = os.environ.get("CDSFL_CHUNK_START")
    os.environ["CDSFL_CHUNK_START"] = "1"
    try:
        _spec = importlib.util.spec_from_file_location(
            "_chunked_suite_vet", REPO / "scripts" / "chunked_suite_2026-11-30.py")
        _mod = importlib.util.module_from_spec(_spec)
        _spec.loader.exec_module(_mod)
    finally:
        if _saved is None:
            os.environ.pop("CDSFL_CHUNK_START", None)
        else:
            os.environ["CDSFL_CHUNK_START"] = _saved
    if int(start) <= 1:
        return int(start), ""
    _dig = _mod.current_digest()
    if _dig is None:
        return 1, ("the source digest cannot be determined, so no banked "
                   "outcome can be matched to this tree")
    _n = math.ceil(len(files) / chunk)
    _miss, _unk, _ = _mod.coverage_missing(
        n_chunks=_n, chunk_size=chunk,
        population=_mod.population_digest(files), digest=_dig)
    _ok, _why = _mod.resume_is_recordable(start=int(start), missing=_miss,
                                          unknown=_unk)
    return (int(start), "") if _ok else (1, _why)


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--chunk", type=int, default=12,
                    help="test files per chunk (default 12)")
    ap.add_argument("--resume-from", default="1", metavar="N",
                    help="1-based chunk index to start at, after fixing a "
                         "failure, or `auto` to take it from the last failure "
                         "of either instrument -- the chunked runner's own log "
                         "first, then the COMMIT GATE's cost ledger, which "
                         "records its first failing guard (default 1)")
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

    #: ★ `--resume-from auto` RESOLVES THE POSITION, added 2026-12-05 as fix 7.
    #: The board's OWN population is passed, because a guard name indexes to a
    #: different chunk in a different list, and this is the list about to be
    #: chunked. Resolution happens AFTER `board_files()` for exactly that
    #: reason -- resolving first would have had nothing to index into.
    if str(a.resume_from).strip().lower() == "auto":
        import importlib.util
        _src = REPO / "scripts" / "cy_resume_2026-12-01.py"
        if not _src.is_file():
            print(f"REFUSING: --resume-from auto needs {_src}, which is absent. "
                  f"Give an explicit chunk index instead of resuming from a "
                  f"position nothing derived.", file=sys.stderr)
            return 2
        _spec = importlib.util.spec_from_file_location("_cy_resume", _src)
        _mod = importlib.util.module_from_spec(_spec)
        _spec.loader.exec_module(_mod)
        _idx, _why = _mod.resume_point(files=files, chunk=a.chunk)
        #: ★ VET WHAT WAS DERIVED BEFORE HANDING IT OVER AS A NUMBER, 2026-12-08.
        #: See `vet_resume_position` for why this route needs its own call: the
        #: runner cannot tell a derived position from an operator's choice once
        #: it arrives as an integer. Vetting HERE also keeps the message below
        #: truthful -- printing a resume position the runner then lowers would be
        #: a declaration disagreeing with a behaviour, which this project
        #: already records as a defect in this very file's seam.
        _vetted, _vwhy = vet_resume_position(_idx, files, a.chunk)
        if _vetted != _idx:
            print(f"[cy] resume DISCARDED -> chunk {_vetted}: {_vwhy}",
                  file=sys.stderr)
            _idx, _why = _vetted, ("the derived position could not yield a "
                                   "recordable sweep: " + _vwhy)
        #: NEVER SILENT: a fallback to 1 is a FULL re-run and says so, because a
        #: full run reported as a resume is the silent-wrong-answer class.
        print(f"[cy] --resume-from auto -> chunk {_idx}  ({_why})", file=sys.stderr)
        a.resume_from = _idx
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
    if a.resume_from > 1:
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
        print(f"\n★ every chunk from {a.resume_from} to {n_chunks} passed. "
              f"A monolithic board is still required to LAND the commit, "
              f"because chunk boundaries reset import order and no measurement "
              f"of order-dependence exists.")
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
        print(f"\n★ a chunk failed (exit {r.returncode}). Fix it, then re-run "
              f"ONLY that chunk with --only <index>, or resume the rest with "
              f"--resume-from <index>. Do NOT re-run the whole board to "
              f"re-check 1 fix.", file=sys.stderr)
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
