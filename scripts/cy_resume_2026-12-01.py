#!/usr/bin/env python3
"""Print the EXACT command that resumes a paused chunked run. The resume half of cy.

★ WHY THIS EXISTS. His instruction, 2026-12-01: *"when an issue is detected,
pause at that chunk, repair the issue, and then resume from that chunk"*, and
*"resume from the nearest practical point before the issue/error was detected"*.
"Nearest practical point" was a JUDGEMENT I made by hand each time, which is
precisely the kind of step that gets skipped. It is now computed.

It reads the runner's own failure log -- names are written there by
scripts/chunked_suite_2026-11-30.py -- so the resume point is DERIVED from what
actually failed, never remembered.

★★★ THE 2nd ROUTE, ADDED 2026-12-05, AND IT IS THE EXPENSIVE CASE THE 1st ROUTE
COULD NOT SEE. Fix 7 of the outstanding-fixes list, on his instruction to take
one fix at a time.

The chunked runners write `suite_chunked_failures.log` and this module reads it.
**The COMMIT GATE writes nothing there.** `hooks/pre-commit` records its first
failing guard in its own cost ledger -- `.cdsfl_tmp/precommit_durations.jsonl`,
field `why`, as `cheap-guards-red:<guard file>` -- and NOTHING read it. Measured
2026-12-05 over 190 ledger rows: **121 refusals, of which 46 name the failing
guard, and 46 of 46 are inside the board's own derived population**, so every one
of them maps to a chunk index and not one of them could be acted upon. That is
`additive-standard`'s symmetric form exactly: the position was recorded and
reached no caller.

**WHAT THAT COST.** A chunked run that fails resumes. A GATE board that
refuses -- the 31-minute instrument, 46 recorded times -- had NO resume point at
all, so `CDSFL_CHUNK_START=auto` found no log, fell back to chunk 1, and re-ran
the whole board to re-check 1 repair.

★ THE POPULATION IS THE CALLER'S, NEVER THIS MODULE'S. A guard NAME is
chunk-size-independent; a chunk INDEX is not, and it also depends on WHICH file
list the resuming run will use. The board declares 366 files and the full suite
globs about 1005, so the same guard sits in different chunks in each. `files=`
is therefore required for the gate route and there is no default -- that is
`a preflight must judge the gate's population`, measured 2026-11-26 at 33 of 351
board files when a check judged a population its gate did not have.

★ IT NEVER FALLS BACK SILENTLY. Every return carries a `why` string naming the
route taken, and a fallback to chunk 1 says it is a full re-run. A fallback that
does not announce itself is a full run reported as a resume.

HYPOTHESIS: after any failure of either instrument -- chunked runner or commit
gate -- a resume point is derivable without a human reading a log.
FALSIFIED BY: a recorded refusal naming a guard for which this returns 1, or a
returned chunk that does not contain the named guard. Both are asserted by
bench/tests/test_the_gate_failure_is_a_resume_point_2026-12-05.py.
WHY NOT ONE CONTEXT: not applicable; this runs in one.
"""
from __future__ import annotations
import argparse
import json
import os
import pathlib
import re

REPO = pathlib.Path(__file__).resolve().parent.parent
FAILLOG = pathlib.Path(os.environ.get("CDSFL_CHUNK_LOGDIR") or REPO / ".cdsfl_tmp") \
    / "suite_chunked_failures.log"
#: The commit gate's OWN ledger. Unversioned by design (.gitignore) and it grows
#: by a row per board, so anything measured over it is re-derived, never quoted.
LEDGER = REPO / ".cdsfl_tmp" / "precommit_durations.jsonl"
ROW = re.compile(r"^chunk\s+(\d+)\s+(FAILED|ERROR)\s+(\S+)")
#: The gate writes `cheap-guards-red:<basename>` after `sed 's#.*/##'`, so the
#: recorded value is a BASENAME and is matched as one. A date in a guard name
#: carries hyphens, which is why the class admits `-` -- a first version used
#: [A-Za-z0-9_]+ and matched 2 of 46, stopping at the first hyphen.
GATE_WHY = re.compile(r"^cheap-guards-red:(test_[A-Za-z0-9_.\-]+\.py)$")


#: The writer stamps this at the first failure of each run. The log is opened
#: "a" and never truncated, so without scoping to the last marker the resume
#: point is `min()` over every failure EVER recorded -- which can never advance
#: past a chunk already repaired. Found live by his 25 per cent board test on
#: 2026-12-05: the log held {1, 9} after chunk 1 had been fixed, and the answer
#: was 1.
RUN_MARKER = re.compile(r"^===\s*RUN\b")


def failures(path: pathlib.Path) -> dict[int, list[str]]:
    """Failing chunk -> test identities, FOR THE LAST RUN ONLY.

    A log carrying no marker is read whole, so a log written before 2026-12-05
    behaves exactly as it did. That is the additive direction: nothing is
    dropped and nothing is truncated.
    """
    out: dict[int, list[str]] = {}
    if not path.is_file():
        return out
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    last = -1
    for i, line in enumerate(lines):
        if RUN_MARKER.match(line.strip()):
            last = i
    for line in lines[last + 1:]:
        m = ROW.match(line.strip())
        if m:
            out.setdefault(int(m.group(1)), []).append(m.group(3))
    return out


#: ★ A CHUNK INDEX IS ONLY MEANINGFUL AT THE SIZE IT WAS RECORDED AT. The run
#: marker has carried `chunk=<size>` since 2026-12-05 and nothing read it, so a
#: log written at size 6 and resumed at size 12 answered the RECORDED index:
#: chunk 9 at 6 starts at file 49, chunk 9 at 12 starts at file 97, and 48
#: files were never re-run. Tickets frx:5869d6f5e92e and frx:809e22a76aca.
RUN_SIZE = re.compile(r"^===\s*RUN\b.*?\bchunk=(\d+)\b")


def last_run_chunk_size(path: pathlib.Path) -> int | None:
    """The chunk size the LAST run recorded, or None when the log does not say.

    None is "cannot tell", never "the same": a log with no marker, or a marker
    written before the size was stamped, carries no size and callers say so.
    """
    if not path.is_file():
        return None
    size = None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if RUN_MARKER.match(line):
            m = RUN_SIZE.match(line)
            size = int(m.group(1)) if m and int(m.group(1)) >= 1 else None
    return size


def translate_chunk(idx: int, recorded: int | None, chunk: int) -> int:
    """The chunk at size `chunk` holding the FIRST file of chunk `idx` at size
    `recorded`. Both 1-based.

    Chunk idx at size s starts at 0-based file (idx-1)*s, and that file sits in
    chunk floor((idx-1)*s / c) + 1 at size c. The result's first file is never
    after the recorded chunk's first file, so nothing unverified is skipped; it
    may re-run up to c-1 already-verified files, which is the safe direction.
    """
    if chunk < 1:
        raise ValueError("chunk size must be >= 1, got " + str(chunk))
    if idx < 1:
        raise ValueError("chunk index is 1-based, got " + str(idx))
    if recorded is None or recorded == chunk:
        return idx
    return ((idx - 1) * recorded) // chunk + 1


def translate_span(idx: int, recorded: int | None, chunk: int) -> list[int]:
    """EVERY chunk at size `chunk` that overlaps chunk `idx` at size `recorded`.

    For re-checking a failed chunk: its files are 0-based [(idx-1)*s, idx*s).
    """
    lo = translate_chunk(idx, recorded, chunk)
    if recorded is None or recorded == chunk:
        return [lo]
    hi = (idx * recorded - 1) // chunk + 1
    return list(range(lo, hi + 1))


HOOK = REPO / "hooks" / "pre-commit"
#: A refusal label assigned BEFORE the board's pytest line means the board never
#: ran, so that row carries NO board verdict and must not supersede an earlier
#: one. The split is DERIVED from the hook's own line order, never typed: a typed
#: list of labels drifts the moment a stage is added, and the drift's symptom is
#: exactly the defect this function exists to prevent -- a stale board position
#: read as current. Same argument `chunked_board.board_files()` makes for the
#: file list.
_LABEL = re.compile(r'^\s*CDSFL_REFUSAL="?([A-Za-z0-9_$:{}+.\-]*)"?')
_BOARD_RUN = re.compile(r'^\s*python3\b.*-m pytest\b.*\$GUARDS')


def stage_split(hook: pathlib.Path | None = None) -> tuple[frozenset, str]:
    """(labels assigned before the board runs, the board's own label prefix).

    Derived by line number from the hook. An empty pre-board set means the hook
    could not be read, and callers treat that as "cannot tell", never as "none".
    """
    src = hook or HOOK
    if not src.is_file():
        return frozenset(), ""
    lines = src.read_text(encoding="utf-8", errors="replace").splitlines()
    board_line = None
    for i, ln in enumerate(lines, 1):
        if _BOARD_RUN.match(ln):
            board_line = i
            break
    if board_line is None:
        return frozenset(), ""
    pre, board = set(), ""
    for i, ln in enumerate(lines, 1):
        if ln.lstrip().startswith("#"):
            continue                      # a commented-out label is not a label
        m = _LABEL.match(ln)
        if not m:
            continue
        lit = m.group(1).split("${")[0]   # keep the static prefix only
        if not lit:
            continue
        if i < board_line:
            pre.add(lit)
        else:
            board = board or lit
    return frozenset(pre), board


def gate_guard(ledger: pathlib.Path | None = None,
               hook: pathlib.Path | None = None) -> tuple[str | None, str]:
    """The guard the COMMIT GATE last refused on, from its own cost ledger.

    Returns (basename or None, why). STAGE-AWARE, and the first version of this
    was not: it took the last guard-naming row anywhere in the ledger and
    answered chunk 5 from a refusal of 2026-09-11 while the live ledger's last
    board had EXITED 0 on 2026-12-01. A stale position read as current is the
    recorded failure `a stored verdict can outvote a live one`, and it would have
    resumed a board past a guard nothing had re-checked.

    The rule: only the LAST BOARD-BEARING row counts. A row refusing at a stage
    before the board (note lint, mirror drift, concurrent board) is skipped; an
    exit 0 means the board PASSED and there is nothing to resume.
    """
    src = ledger or LEDGER
    if not src.is_file():
        return None, "no gate ledger at " + str(src)
    pre, _board_label = stage_split(hook)
    last: tuple[str, str] | None = None     # (kind, guard-or-reason)
    rows = 0
    for line in src.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except (ValueError, TypeError):
            #: A corrupt row is SKIPPED and not fatal: the ledger is appended to
            #: by a shell printf and a half-written row must not take the
            #: resume point down with it.
            continue
        rows += 1
        why = (r.get("why") or "").strip()
        if r.get("exit") in (0, None):
            last = ("passed", "")
            continue
        if why in pre:
            continue                        # the board never ran on this row
        m = GATE_WHY.match(why)
        last = ("failed", m.group(1)) if m else ("failed-unnamed", why or "(no reason recorded)")
    if last is None:
        return None, "0 board verdicts in " + str(rows) + " ledger row(s)"
    if last[0] == "passed":
        return None, ("the last board in " + str(rows) + " ledger row(s) EXITED 0, "
                      "so there is nothing to resume")
    if last[0] == "failed-unnamed":
        return None, ("the last board refused but named no guard (" + last[1]
                      + "), so it records no position")
    return last[1], "the last board refused on " + last[1]


def chunk_of(guard: str, files, chunk: int) -> int | None:
    """1-based chunk index of `guard` inside THIS run's own population.

    `guard` may be a basename or a repository-relative path; `files` is the
    ordered list the resuming run will chunk. None when the guard is not in it,
    which is a true answer and not an error: a guard outside the population
    cannot name a position inside it.
    """
    if chunk < 1:
        raise ValueError("chunk size must be >= 1, got " + str(chunk))
    want = pathlib.PurePosixPath(str(guard)).name
    for i, f in enumerate(files):
        if pathlib.PurePosixPath(str(f)).name == want:
            return i // chunk + 1
    return None


def resume_point(files=None, chunk: int = 12,
                 faillog: pathlib.Path | None = None,
                 ledger: pathlib.Path | None = None) -> tuple[int, str]:
    """(1-based chunk to resume at, why). Chunked faillog first, then the gate.

    The faillog wins when it has rows because it is the resuming runner's OWN
    record and is both more recent and more specific than a gate refusal. The
    gate ledger is the fallback that did not exist before 2026-12-05.
    """
    f = failures(faillog or FAILLOG)
    if f:
        chunks = sorted(f)
        rec = last_run_chunk_size(faillog or FAILLOG)
        idx = translate_chunk(min(chunks), rec, chunk)
        why = (str(len(chunks)) + " failing chunk(s) " + str(chunks)
               + " from the chunked runner's own log")
        if rec is None:
            why += ("; the log records NO chunk size, so the index is used "
                    "UNTRANSLATED and is right only if this run's --chunk "
                    + str(chunk) + " equals the recording run's")
        elif rec != chunk:
            why += ("; recorded at chunk size " + str(rec) + ", translated to chunk "
                    + str(idx) + " at size " + str(chunk) + " (first unverified file "
                    "is number " + str((min(chunks) - 1) * rec + 1) + ")")
        return idx, why
    guard, why = gate_guard(ledger)
    if guard is None:
        return 1, why + "; and no chunked failure log -- this is a FULL re-run, not a resume"
    if files is None:
        return 1, (why + ", but no population was supplied so a chunk index cannot be "
                   "derived -- this is a FULL re-run, not a resume")
    idx = chunk_of(guard, files, chunk)
    if idx is None:
        return 1, (why + ", but it is NOT in the supplied population of "
                   + str(len(list(files))) + " file(s) -- this is a FULL re-run, not a resume")
    return idx, ("gate refused on " + guard + ", which is chunk " + str(idx)
                 + " of this run's " + str(len(list(files))) + " file(s) at --chunk " + str(chunk))


def _board_population():
    """The board's declared list, from the module that already derives it."""
    import importlib.util
    src = REPO / "scripts" / "chunked_board_2026-11-30.py"
    if not src.is_file():
        return None
    spec = importlib.util.spec_from_file_location("_cb_pop", src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.board_files()[0]


def full_prefix_streak(logdir: pathlib.Path | None = None,
                       *, glob: str = "*.log") -> tuple[int, int, list[str]]:
    """How many of the MOST RECENT board attempts re-ran the whole prefix?

    ★ WHY THIS EXISTS, and it is the defect this file could not see. On
    2026-12-09, 9 boards ran from chunk 1 and 8 of them refused, because
    `git commit` was used as the ITERATION loop instead of
    `--only` / `--resume-from`. Measured over those logs: 0.690855 of all board
    time bought nothing -- 318.8 of 461.5 min -- and by chunk executions 203 of
    287 were re-runs, 0.707317, Wilson [0.652216, 0.756941], Clopper-Pearson
    [0.650980, 0.759315]. Chunk 13, at 932 s, was paid 6 times.

    EVERY PIECE OF ADVICE WAS ALREADY PRESENT and none of it fired: this script
    prints the 2 commands, `hooks/pre-commit:1944` prints "RESUME RATHER THAN
    RE-RUN", and `hooks/chunk_the_board.py` names both flags. His own
    `no-word-numbers` ruling is the lesson -- "The failure was never the absence
    of a rule or a checker; it was never running the checker." So this does not
    add advice. It COUNTS, so the omission is visible as a number.

    A "full-prefix attempt" is a log whose lowest recorded chunk is 1. The streak
    is the run of such attempts at the END of the ordered list, because only the
    trailing run says anything about what is happening NOW.
    """
    d = logdir if logdir is not None else pathlib.Path(".cdsfl_tmp")
    if not d.is_dir():
        return 0, 0, []
    rows = []
    for f in sorted(d.glob(glob), key=lambda q: q.stat().st_mtime):
        try:
            t = f.read_text(errors="replace")
        except OSError:                      # unreadable is "cannot tell"
            continue
        seen = re.findall(r"^chunk +(\d+)/(\d+)", t, re.M)
        if not seen:                         # ran no chunks: not a board attempt
            continue
        #: ★ THE DENOMINATOR IS THE POPULATION KEY. A board prints `/63` and a
        #: full suite a different total, so counting both would be
        #: `two rates may be two populations`: a suite legitimately runs from
        #: chunk 1 every time, being a MILESTONE run, and folding those in would
        #: inflate the streak with runs that are not misuse at all. Only
        #: attempts over the SAME total as the newest attempt are compared.
        rows.append((f.name, min(int(a) for a, _ in seen), seen[0][1]))
    if not rows:
        return 0, 0, []
    total = rows[-1][2]
    same = [(n, lo) for n, lo, d in rows if d == total]
    streak = 0
    for _name, lo in reversed(same):
        if lo != 1:
            break
        streak += 1
    return streak, len(same), [n for n, _ in same[len(same) - streak:]]


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--faillog", default=str(FAILLOG),
                    help="the runner's failure log (default: the project's own copy)")
    ap.add_argument("--board", action="store_true",
                    help="emit chunked_board_2026-11-30.py commands instead of suite ones")
    ap.add_argument("--ledger", default=str(LEDGER),
                    help="the commit gate's cost ledger, used when no chunked "
                         "failure log exists (default: the repository copy)")
    ap.add_argument("--chunk", type=int, default=0,
                    help="files per chunk, which is what turns a guard NAME into "
                         "a chunk INDEX (default: the size the run was recorded at, "
                         "because at any other size nothing is known to have "
                         "passed; 12 when no run is recorded)")
    a = ap.parse_args(argv)
    a.chunk = a.chunk or last_run_chunk_size(pathlib.Path(a.faillog)) or 12
    #: ★ REPORTED BEFORE ANYTHING ELSE, because an advisory printed after the
    #: thing it warns about is advice nobody acts on. 2 or more consecutive
    #: full-prefix attempts means `git commit` is being used as the iteration
    #: loop, which is what cost 8.54 h on 2026-12-09.
    _streak, _seen, _which = full_prefix_streak()
    if _streak >= 2:
        print(f"★ {_streak} of the last {_seen} board attempts re-ran the WHOLE "
              f"prefix from chunk 1.")
        print("  That is `git commit` used as the ITERATION loop. Use --only to "
              "re-check a fixed")
        print("  chunk, then --resume-from auto to carry on from it.")
        print(f"  attempts: {', '.join(_which[-4:])}")
        print()
    f = failures(pathlib.Path(a.faillog))
    if not f:
        print(f"no recorded failures in {a.faillog}")
        #: ★ THE GATE ROUTE. Before 2026-12-05 this printed "nothing to resume"
        #: and returned, which was false whenever the GATE had refused: its
        #: position was in the ledger the whole time and nothing read it.
        pop = _board_population() if a.board else None
        idx, why = resume_point(files=pop, chunk=a.chunk,
                                faillog=pathlib.Path(a.faillog),
                                ledger=pathlib.Path(a.ledger))
        if idx == 1:
            print(f"no resume point available: {why}")
            return 0
        print(f"\nRESUME POINT FROM THE COMMIT GATE: chunk {idx}")
        print(f"  {why}")
        print("\nRE-CHECK ONLY THE CHUNK THAT FAILED:")
        print(f"  python3 scripts/chunked_board_2026-11-30.py --chunk {a.chunk} --only {idx}")
        print("THEN CARRY ON FROM THERE:")
        print(f"  python3 scripts/chunked_board_2026-11-30.py --chunk {a.chunk} --resume-from auto")
        print("\nIt never goes back to chunk 1. The earlier chunks are re-checked "
              "once, at the\nend, because the fix changed the files they passed on.")
        return 0
    chunks = sorted(f)
    print(f"FAILURE LOG {a.faillog}")
    print(f"{sum(len(v) for v in f.values())} failing test(s) across {len(chunks)} "
          f"chunk(s): {chunks}\n")
    for c in chunks:
        print(f"  chunk {c}:")
        for t in f[c]:
            print(f"    {t}")
    #: ★ THE CLI USES THE SAME TRANSLATION AS `resume_point`, and prints the
    #: chunk size INSIDE the command. Until 2026-12-06 it recomputed
    #: `first = chunks[0]` and printed that recorded index bare, so the
    #: operator-facing command skipped files the auto-resume callers did not:
    #: recorded at size 6, resumed at 12, it advised 9 where 5 holds file 49.
    rec = last_run_chunk_size(pathlib.Path(a.faillog))
    first = translate_chunk(chunks[0], rec, a.chunk)
    only = sorted({c for i in chunks for c in translate_span(i, rec, a.chunk)})
    if rec is None:
        print(f"\n★ THIS LOG RECORDS NO CHUNK SIZE. The indices below are the "
              f"RECORDED ones and are right only if the recording run used "
              f"chunk size {a.chunk}.")
    elif rec != a.chunk:
        print(f"\n★ RECORDED AT CHUNK SIZE {rec}, RESUMING AT {a.chunk}: recorded "
              f"chunk(s) {chunks} are chunk(s) {only} at size {a.chunk}.")
    print(f"\nNEAREST PRACTICAL RESUME POINT: chunk {first} at chunk size {a.chunk}, "
          f"holding the first file of the FIRST failing chunk.")
    print("Everything before it passed on the files as they were BEFORE the fix, so it is")
    print("re-checked once, at the end; everything")
    print("from it onward may have been measured against a tree a repair has changed,")
    print("or -- as on 2026-12-01 -- against code a dead mutation harness had patched.\n")
    if a.board:
        print("RE-CHECK ONLY THE CHUNKS YOU FIXED:")
        print(f"  python3 scripts/chunked_board_2026-11-30.py --chunk {a.chunk} "
              f"--only {','.join(map(str, only))}")
        print("THEN CARRY ON FROM THERE:")
        print(f"  python3 scripts/chunked_board_2026-11-30.py --chunk {a.chunk} "
              f"--resume-from auto")
    else:
        print("RE-CHECK ONLY THE CHUNKS YOU FIXED:")
        print(f"  CDSFL_CHUNK={a.chunk} CDSFL_CHUNK_STOP_ON_FAIL=1 "
              f"CDSFL_CHUNK_ONLY={','.join(map(str, only))} \\")
        print("      python3 scripts/chunked_suite_2026-11-30.py")
        print("THEN CARRY ON FROM THERE:")
        print(f"  CDSFL_CHUNK={a.chunk} CDSFL_CHUNK_STOP_ON_FAIL=1 "
              f"CDSFL_CHUNK_START=auto \\")
        print("      python3 scripts/chunked_suite_2026-11-30.py")
    print("\nBOTH carry CDSFL_CHUNK_STOP_ON_FAIL=1, so the next failure PAUSES rather")
    print("than being swept past. That is the half of cy that was missing.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
