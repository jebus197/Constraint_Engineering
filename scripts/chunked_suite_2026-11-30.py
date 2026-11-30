#!/usr/bin/env python3
"""Run the full suite in CHUNKS, with a DERIVED RSS ceiling and a resume offset.

★ WHY v2 EXISTS, MEASURED 2026-11-29 DURING THE v1 RUN. v1 bounded memory only
by trusting that a chunk of 12 files would stay small. It did not. Across the
first 11 chunks the peaks were 251.6 234.1 488.4 628.8 229.2 535.4 449.3 867.4
477.0 971.9 MiB -- mean 513.310000, sd 254.452674 -- against live headroom of
1720.3 MiB. A lognormal tail on those 10 observations put
P(at least 1 of the remaining 73 chunks exceeds headroom) at 0.311709, and the
climb across chunk index was statistically established: 59.670909 MiB/chunk,
95 per cent CI [11.419457, 107.922361], p = 0.021421. Earlier the same day two
concurrent heavy trees took the founder's WindowServer down, so a 0.311709
chance of repeating that was not acceptable and the run was stopped at chunk 11.

★ WHY AN RSS WATCHDOG AND NOT `ulimit -v`, MEASURED THE SAME DAY. `ulimit -v`
DOES bind on this Darwin -- a 195 MiB cap refused a 300 MiB allocation -- but it
caps VIRTUAL address space, and a python3 with numpy, scipy and sympy imported
measures VSZ 425098.5 MiB against RSS 64.3 MiB, a ratio of 6611.4950x. A 2 GiB
`-v` cap already refuses those imports. So `-v` cannot express an RSS budget on
this platform and the instrument has to poll.

★ THE CEILING IS DERIVED, NEVER TYPED. CAP = RSS_FRACTION x (free + inactive)
read at start, so it falls with the machine instead of pinning a constant that
goes stale. AND IT REFUSES TO START rather than killing healthy work: if CAP
would sit below the largest peak already observed to be healthy, the run exits 2
and says so, because a ceiling that kills passing chunks is worse than no
ceiling -- that is the shape of `an instruments remedy can destroy work`.

★ ON A BREACH THE CHUNK IS BISECTED, NOT DISCARDED. A chunk over the ceiling is
killed and its two halves are retried, recursively, down to a single file. A
lone file over the ceiling is recorded MEMORY-BOUND and named. Nothing is
silently dropped, which is the `no silent caps` rule.

★ THE AGGREGATE STAYS HONEST because `scripts/suite_record.py` parses it: real
per-chunk pytest tails first, then 1 line carrying the word CHUNKED.
"""
from __future__ import annotations
import os, pathlib, re, shutil, signal, subprocess, sys, tempfile, time

#: ★ --help MUST BE ANSWERED, NOT RUN. Added 2026-11-29 after the founder
#: caught `chunked_suite_v2.py --help` LAUNCHING A REAL RUN FROM CHUNK 1,
#: because a script with no parser reaches main() on any argument. The
#: project already solved this: `scripts/_cli_help.answer_help` returns
#: silently on an EMPTY argv, so a plain run is unchanged, and exits 2 on an
#: unrecognised argument rather than ignoring it. Its own docstring names the
#: rule: "a script that accepts `--fix-timestamps` and does nothing with it
#: is the 118-day no-op again".
sys.path.insert(0, "/Users/georgejackson/Developer_Projects/Constraint_Engineering/scripts")
from _cli_help import answer_help  # noqa: E402
answer_help(__doc__, __file__, takes_no_arguments=True)

REPO = pathlib.Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering")
OUT  = pathlib.Path(__file__).resolve().parent / "suite_chunked_v2.log"

CHUNK        = int(os.environ.get("CDSFL_CHUNK", "12"))
START        = int(os.environ.get("CDSFL_CHUNK_START", "1"))   # 1-based, resume here
_LIMIT       = int(os.environ.get("CDSFL_CHUNK_LIMIT", "0"))   # smoke-test seam
#: ★ RUN ONLY NAMED CHUNKS. Added 2026-11-30 because the first 2 legs banked
#: 23 failed tests across 11 chunks and NOT ONE NAME: `summarise()` kept only the
#: counted tail, so the run reported how MANY failures there were and never
#: WHICH. The names are now captured to a side file, but recovering the 23
#: already banked needs exactly those 11 chunks re-run -- not another full pass,
#: which would spend hours re-discovering what the first run already knew.
#: A measurement that cannot be acted on is not a measurement.
_ONLY = tuple(int(x) for x in os.environ.get("CDSFL_CHUNK_ONLY", "").replace(",", " ").split() if x.strip())
#: ★ PAUSE ON THE FIRST FAILING CHUNK, 2026-11-30, and it is the half of his
#: instruction that makes chunking worth anything. His words: *"chunking,
#: pausing on a failure and then resuming the failing chunk (similar to cy
#: protocol) would save us a huge amount of time."* Without it a chunked run is
#: just a slower board: it still visits all 31 chunks before telling you the
#: 3rd one broke. Default OFF, so the full-suite enumeration pass -- which
#: WANTS every failure in one sweep -- is unchanged.
_STOP_ON_FAIL = bool(os.environ.get("CDSFL_CHUNK_STOP_ON_FAIL", "").strip())
#: 0.60, NOT 0.70. At the headroom measured on resume (2261.0 MiB) 0.70 gives
#: a 1582.7 MiB ceiling leaving 678.3 MiB, which is uncomfortable on a machine
#: whose WindowServer died earlier the same day. 0.60 gives 1356.6 MiB, still
#: 1.3959x the largest peak observed to PASS (971.9 MiB), so it cannot kill
#: healthy work while leaving 904.4 MiB for everything else.
RSS_FRACTION = float(os.environ.get("CDSFL_RSS_FRACTION", "0.60"))
POLL_S       = float(os.environ.get("CDSFL_POLL_S", "0.5"))
#: The largest peak ALREADY OBSERVED TO PASS, from the v1 run of 2026-11-29.
#: The ceiling may not fall below this, or the watchdog would kill healthy work.
OBSERVED_HEALTHY_MAX_MIB = float(os.environ.get("CDSFL_HEALTHY_MAX", "971.9"))
#: The chunk size that 971.9 MiB was observed AT. Without it the pin is a
#: bare number with no scale, which is what made the check unusable.
OBSERVED_AT_CHUNK = float(os.environ.get("CDSFL_HEALTHY_AT_CHUNK", "12"))

TOKEN = re.compile(r"(\d[\d,]*)\s+(failed|passed|skipped|xfailed|xpassed|error|errors|deselected)")
PEAK  = re.compile(r"(\d+)\s+peak memory footprint")
#: A short-summary line naming ONE failing item. `-q` prints these above the
#: counted tail, so they are available and were simply being discarded.
_FAILNAME = re.compile(r"^(FAILED|ERROR)\s+\S")
#: Side-channel for the names, kept out of OUT so no other file's parser can
#: trip over them. Opened in append mode so a resumed leg adds to the record
#: instead of erasing the previous leg's findings.
#: ★ THE FAILURE LOG IS OPENED LAZILY AND NOT BESIDE THE SOURCE, fixed
#: 2026-11-30 before this runner was first committed. It read
#: `pathlib.Path(__file__).resolve().parent / "..."` followed by a module-level
#: `.open("a")`, so it created the file IN THE REPOSITORY the moment the module
#: was imported -- which happened at 02:50 while inspecting the module's names,
#: leaving an untracked 0-byte log in `scripts/`. That is the same import-time
#: write hazard this night measured in 9 other scripts, in the runner built to
#: measure it.
#:
#: AND THE PROJECT'S OWN DETECTOR CANNOT SEE THIS FORM.
#: `bench/tests/test_help_never_acts_2026-09-11.py:module_level_writes` checks
#: call NAMES against `_WRITE_CALLS`, which holds 11 names -- write_text,
#: write_bytes, unlink, mkdir, makedirs, remove, rename, copy, copy2, move,
#: rmtree -- and `open` is NOT among them. Measured over all 893 swept scripts,
#: exactly 1 file fell through that hole, and it was this one.
#: ★ AND THE DEFAULT IS THE SYSTEM TEMP DIRECTORY, NOT THE WORKING DIRECTORY.
#: A first version of this repair defaulted to `pathlib.Path.cwd()`, which is
#: the repository root in ordinary use, and `suite_chunked_failures.log` matches
#: no rule in `.gitignore` -- so a plain run would still have left an untracked
#: file in the tree. The same defect in a milder form, caught by asking
#: `git check-ignore` rather than by assuming. `CDSFL_CHUNK_LOGDIR` overrides it
#: when the log should sit beside a run's other output.
FAILLOG_DIR = pathlib.Path(
    os.environ.get("CDSFL_CHUNK_LOGDIR") or tempfile.gettempdir())
FAILLOG_PATH = FAILLOG_DIR / "suite_chunked_failures.log"
_FAILLOG = None


def faillog():
    """Opened on FIRST WRITE, so an import creates nothing."""
    global _FAILLOG
    if _FAILLOG is None:
        FAILLOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        _FAILLOG = FAILLOG_PATH.open("a", encoding="utf-8")
    return _FAILLOG


#: The single source for the wall-clock multiple. Both `time_cap_s()` and the
#: run banner read it, so the announced figure cannot drift from the enforced
#: one -- which it already had once.
_TIME_CAP_MULTIPLE = 3.0

#: ★ THE PARTIAL/COMPLETE SENTINELS ARE IMPORTED, NOT RESTATED. They are defined
#: once in `scripts/suite_record.py`, the file that acts on them, so this
#: producer and that recorder cannot drift apart. Spelling a second copy here is
#: how 2 files come to describe the same contract differently and each remain
#: individually correct.
#:
#: WHY THEY EXIST, measured 2026-11-30 before either half was written. A run of
#: chunks 80 to 83 under `CDSFL_CHUNK_ONLY` emitted the summed, pytest-shaped
#: tail `48 passed in 45.00s`, and `suite_record.parse()` read it as failed=0
#: and derived exit code 0 -- 48 tests of about 18,400 recorded as a GREEN FULL
#: SUITE. The `★ PARTIAL RUN` banner below was already printed and was prose
#: addressed to a human while the machine recorded the opposite.
#:
#: 2 HALVES, EACH SUFFICIENT ON ITS OWN FOR THIS PRODUCER. This file suppresses
#: the pytest-shaped aggregate on a partial run, and the recorder refuses any log
#: carrying the partial sentinel. Reverting either half leaves the other
#: refusing, which is the property
#: `bench/tests/test_a_partial_suite_cannot_be_recorded_2026-11-30.py` measures
#: rather than asserts.
try:                                                    # pragma: no cover
    sys.path.insert(0, str(REPO / "scripts"))
    from suite_record import (COMPLETE_SENTINEL,        # noqa: PLC0415
                              PARTIAL_SENTINEL)
except ImportError:                                     # pragma: no cover
    #: FAIL CLOSED. Without the recorder's definitions this runner cannot state
    #: whether its result is recordable, so it declares every run PARTIAL rather
    #: than risk declaring an unverified one complete.
    PARTIAL_SENTINEL = "CDSFL_PARTIAL_RUN=1"
    COMPLETE_SENTINEL = PARTIAL_SENTINEL


def aggregate_lines(parts: str, total_el: float, n_runs: int, *,
                    partial: bool, only: tuple = (), start: int = 1,
                    unknown: bool = False) -> list:
    """The tail lines a finished run emits, as a PURE function.

    ★ WHY THIS IS A SEPARATE FUNCTION. These lines used to be emitted inline at
    the foot of `main()`, after the chunk loop, so the only way to exercise the
    partial/complete branch was to run 83 pytest processes. A mutation harness
    showed the cost of that on 2026-11-30: of 6 reversions of the partial-suite
    fix, the guard caught 3 and MISSED ALL 3 ON THIS SIDE, because the guard
    could only assert on log text written by hand. Hand-written log text is a
    description of this function, not this function, and both can be
    individually correct while disagreeing -- `execute-do-not-grep`.

    THE CONTRACT, which is the whole point: when `partial` is true, NO line
    returned here may match `suite_record.parse`'s duration-and-token shape.
    That recorder takes the LAST such line as the suite's verdict, so one
    pytest-shaped line is the difference between a refusal and 48 tests being
    recorded as a green run of about 18,400.
    """
    out = [PARTIAL_SENTINEL if partial else COMPLETE_SENTINEL]
    if partial:
        #: WHY it is partial, so a reader is not left to infer it. A chunk
        #: selection and a resume are DELIBERATE; an abort, a hang or a memory
        #: bound is a run that did not finish, and the 2 read very differently
        #: to whoever has to decide what to re-run.
        out.append("PARTIAL BECAUSE: " + (
            "chunks aborted, hung or were memory-bound, so some outcomes are "
            "UNKNOWN" if unknown else
            "only part of the chunk range was selected or resumed"))
        out.append(f"PARTIAL AGGREGATE of {n_runs} real pytest runs "
                   f"-- NOT a full-suite result and not recordable as one:")
        #: "elapsed <N> seconds" carries no ` in <N>s`, so no tail parser
        #: matches it. The counts are still REPORTED, because a human needs
        #: them to choose which chunks to re-run.
        out.append(f"{parts}; elapsed {total_el:.2f} seconds")
        out.append(f"chunks executed: "
                   f"{sorted(only) if only else f'{start} onwards'}")
    else:
        #: ★ DECLARED so `suite_record.record()` stamps what ACTUALLY
        #: ran rather than the monolithic constant. Only a COMPLETE
        #: run reaches this branch, so a partial one can never
        #: declare a command and be mistaken for a full suite.
        #: ★ THE DECLARATION NAMES THE FILE SET, not a fixed phrase. A
        #: first version said "# full suite in chunks" unconditionally,
        #: so a 4-file run declared itself the full suite -- the exact
        #: misdescription this declaration exists to remove, committed
        #: inside the fix for it. Caught by running it.
        _set = os.environ.get("CDSFL_CHUNK_FILES", "").strip()
        out.append("CDSFL_RUN_COMMAND: python3 "
                   "scripts/chunked_suite_2026-11-30.py"
                   + (f"  # CDSFL_CHUNK_FILES={_set} "
                      f"({n_runs} chunk(s), NOT the full suite)"
                      if _set else f"  # full suite in {n_runs} chunk(s)"))
        out.append(f"CHUNKED AGGREGATE of {n_runs} real pytest runs:")
        out.append(f"{parts} in {total_el:.2f}s")
    return out


def time_cap_s() -> float:
    """Wall-clock ceiling for 1 chunk, DERIVED from the banked legs.

    ★ NOT A TYPED CONSTANT, for the reason `commit-after-a-batch-not-after-a-fix`
    gives about the commit timeout: a figure chosen by hand goes stale and a
    figure derived from the record scales with the thing it bounds. The shape is
    the project's own -- `scripts/cdsfl_sv.py:commit_timeout` uses
    `max(floor, 4 x the max of the last 10)`.

    The floor matters as much as the multiple. At 4x the longest banked chunk
    (742.9 s) the cap is about 2972 s = 49.5 min, which is comfortably above
    every chunk ever observed and far below the 69.86 min stall it exists to
    catch. With no banked history the floor of 1800 s applies.
    """
    #: 3.0, NOT 4.0. At 4x the longest banked chunk (957.0 s) the cap is 3828 s
    #: = 63.80 min, which is only 0.9133x the 69.86 min stall it exists to catch
    #: -- a 9 per cent margin on the one case it was built for. 3.0 gives 2871 s
    #: = 47.85 min, still 3.0x the longest chunk that ever completed, and it
    #: catches that stall with 0.6849x. The remaining chunks hold the expensive
    #: guards (the census producer alone is priced at about 306 to 313 s
    #: standalone), so the multiple cannot go lower without risking a kill on
    #: legitimately slow work.
    FLOOR, MULTIPLE = 1800.0, _TIME_CAP_MULTIPLE
    seen: list[float] = []
    for log in sorted(pathlib.Path(__file__).resolve().parent.glob("chunked_run_PART*.log")):
        for m in re.finditer(r"chunk\s+\d+/\d+\.*\s+([\d.]+)s", log.read_text(errors="replace")):
            seen.append(float(m.group(1)))
    return max(FLOOR, MULTIPLE * max(seen)) if seen else FLOOR


def headroom_mib() -> float:
    """free + inactive pages, in MiB, from vm_stat. Executed, not assumed."""
    out = subprocess.run(["vm_stat"], capture_output=True, text=True).stdout
    psz = int(re.search(r"page size of (\d+) bytes", out).group(1))
    free = int(re.search(r"Pages free:\s+(\d+)", out).group(1))
    inact = int(re.search(r"Pages inactive:\s+(\d+)", out).group(1))
    return (free + inact) * psz / 1048576.0


def group_rss_mib(pgid: int) -> float:
    """Summed RSS of every process in the group, in MiB."""
    out = subprocess.run(["ps", "-ax", "-o", "rss=,pgid="], capture_output=True, text=True).stdout
    tot = 0
    for ln in out.splitlines():
        p = ln.split()
        if len(p) == 2:
            try:
                if int(p[1]) == pgid:
                    tot += int(p[0])
            except ValueError:
                pass
    return tot / 1024.0


def run_files(files: list[str], cap_mib: float, cap_s: float) -> dict:
    """One real pytest invocation under an RSS watchdog AND a wall-clock cap.

    Returns rc, out, peak_mib, watched_max_mib, breached and timed_out.

    ★ THE CHILD WRITES TO A FILE, NOT A PIPE, AND THAT IS A DEADLOCK FIX RATHER
    THAN A STYLE CHOICE. Defect found 2026-11-30 after this runner wedged for
    69.86 min on chunk 39 -- 5.6421x the longest chunk that ever completed.
    The first version held `stdout=subprocess.PIPE` and read it only AFTER
    `p.poll()` returned non-None. Once the OS pipe buffer fills (64 KiB on
    Darwin) the child BLOCKS on write, so `poll()` never returns and the reader
    never runs: a textbook deadlock, introduced by the watchdog loop itself.
    `subprocess.run(capture_output=True)` in the previous runner never had it,
    because it reads concurrently.

    REPRODUCED BEFORE FIXING, so the diagnosis is not a story: a synthetic child
    emitting 820000 bytes = 800.8 KiB HUNG under the pipe shape and was killed
    at 8.05 s having read 0 bytes, while the file shape completed the same child
    in 0.50 s and read all 820000 bytes. A 21-byte child completed either way --
    which is exactly why 27 chunks passed and the 28th did not.

    ★ AND THE TIME CAP EXISTS BECAUSE NOTHING WATCHED WALL-CLOCK. The memory
    watchdog could not see a stall: a wedged chunk uses almost no memory and
    emits no new log line, so every monitor keyed on output or RSS was silent by
    construction. The observed stall ran at 1.6 per cent CPU -- 65 s over 4191 s
    -- with no children and no sockets.
    """
    out_path = pathlib.Path(tempfile.mkdtemp(prefix="cdsfl_chunk_")) / "out.txt"
    cmd = ["/usr/bin/time", "-l", sys.executable, "-m", "pytest", "-q", "--no-header", *files]
    with out_path.open("w", encoding="utf-8", errors="replace") as fh:
        p = subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT,
                             cwd=str(REPO), start_new_session=True)
        pgid = os.getpgid(p.pid)
        watched, breached, timed_out = 0.0, False, False
        started = time.time()
        while p.poll() is None:
            r = group_rss_mib(pgid)
            if r > watched:
                watched = r
            if r > cap_mib or (time.time() - started) > cap_s:
                breached = r > cap_mib
                timed_out = not breached
                try:
                    os.killpg(pgid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                break
            time.sleep(POLL_S)
        p.wait()
    out = out_path.read_text(encoding="utf-8", errors="replace")
    try:
        shutil.rmtree(out_path.parent)
    except OSError:
        pass
    pm = PEAK.search(out)
    return {"rc": p.returncode, "out": out, "breached": breached,
            "timed_out": timed_out,
            "peak_mib": int(pm.group(1)) / 1048576.0 if pm else 0.0,
            "watched_max_mib": watched}


def summarise(out: str) -> str:
    tail = [l for l in out.splitlines() if TOKEN.search(l) and " in " in l]
    return tail[-1] if tail else "(no summary -- ABORTED)"


def main() -> int:
    if not shutil.which("vm_stat"):
        print("REFUSING: vm_stat absent, so the ceiling cannot be derived.", file=sys.stderr)
        return 2
    head = headroom_mib()
    cap = RSS_FRACTION * head
    tcap = time_cap_s()
    #: ★ THE HEALTHY MAX IS SCALED TO THE CHUNK SIZE IN USE, 2026-11-30, AND
    #: WITHOUT THIS THE RUNNER REFUSED TO START AT ALL. 971.9 MiB was observed
    #: at CDSFL_CHUNK=12; the check compared it against the ceiling whatever
    #: chunk size was asked for, so at 1410.4 MiB free the derived ceiling of
    #: 846.2 MiB sat below it and the run was refused -- including a run of 4
    #: files per chunk, which cannot approach a 12-file peak. The refusal's own
    #: remedy says "lower CDSFL_CHUNK", and lowering it changed nothing.
    #:
    #: THE SCALING IS A MODEL AND IS LABELLED ONE. Memory is NOT linear in file
    #: count -- a python3 with numpy, scipy and sympy imported carries fixed
    #: overhead before any test runs -- so linear scaling UNDERSTATES the peak
    #: at small chunk sizes. It is therefore FLOORED at 364.7 MiB, which is the
    #: measured peak of 1 pytest process tree on this repository
    #: (`scripts/local_resource_budget_2026-10-11.py`, 42 RSS samples,
    #: 2026-10-11), so the floor is an observation and only the slope is a
    #: model. Nothing here measures the peak at any chunk size other than 12.
    _one_tree_mib = 364.7
    _expected_max = max(_one_tree_mib,
                        OBSERVED_HEALTHY_MAX_MIB * (CHUNK / OBSERVED_AT_CHUNK))
    if cap < _expected_max:
        print(f"REFUSING TO START: ceiling {cap:.1f} MiB (= {RSS_FRACTION} x {head:.1f} MiB free) "
              f"sits BELOW the peak expected at {CHUNK} file(s) per chunk "
              f"({_expected_max:.1f} MiB = max of the measured 1-tree peak "
              f"{_one_tree_mib} and {OBSERVED_HEALTHY_MAX_MIB} scaled from "
              f"{OBSERVED_AT_CHUNK} files). A ceiling that kills healthy chunks is worse "
              f"than none. Free memory on the machine, or lower CDSFL_CHUNK, then retry.",
              file=sys.stderr)
        return 2

    #: ★ THE FILE SET IS A SEAM, 2026-11-30, ON HIS THIRD ASKING. He asked
    #: "Are you still using 'chunking' on the board, so not every board failure
    #: requires a full rerun?" and twice before that. The answer was no: the
    #: glob below could only ever run the WHOLE suite, so the commit board --
    #: a DIFFERENT 366-file population declared in `hooks/pre-commit` -- could
    #: not be chunked at all. `CDSFL_CHUNK_FILES` names a file holding one test
    #: path per line; unset, the glob runs and behaviour is unchanged.
    #:
    #: WHY IT IS WORTH IT, MEASURED ON THE PROJECT'S OWN LEDGER rather than
    #: argued: the gate refuses 82 of 148 determinate boards = 0.554054, Wilson
    #: [0.473612, 0.631761], so landing 1 batch costs 2.242424 boards in
    #: expectation and 93.43 min at the live mean of 2499.817568 s. A re-check
    #: of 1 failing chunk is 1 of 31 of the files instead.
    #:
    #: IT DOES NOT TOUCH THE GATE. `hooks/pre-commit` still runs its own
    #: monolithic board, which is what LANDS a commit; this chunks the
    #: VERIFICATION run before it. Chunking the gate itself changes when a live
    #: gate refuses and goes to a free panel first.
    _listfile = os.environ.get("CDSFL_CHUNK_FILES", "").strip()
    if _listfile:
        _lp = pathlib.Path(_listfile)
        if not _lp.is_file():
            print(f"REFUSING TO START: CDSFL_CHUNK_FILES names {_lp}, which does "
                  f"not exist. A missing list would silently fall back to the "
                  f"whole suite and report a board run as a suite run.",
                  file=sys.stderr)
            return 2
        files = [ln.strip() for ln in _lp.read_text(encoding="utf-8").splitlines()
                 if ln.strip() and not ln.strip().startswith("#")]
        _absent = [f for f in files if not (REPO / f).is_file()]
        if _absent:
            print(f"REFUSING TO START: {len(_absent)} path(s) in {_lp} do not "
                  f"exist: {_absent[:5]}", file=sys.stderr)
            return 2
        if not files:
            print(f"REFUSING TO START: {_lp} names 0 test files", file=sys.stderr)
            return 2
        print(f"FILE SET: {len(files)} path(s) from {_lp} "
              f"(NOT the full-suite glob -- this run speaks only for them)")
    else:
        files = sorted(str(p.relative_to(REPO))
                       for p in (REPO / "bench" / "tests").glob("test_*.py"))
    if _LIMIT:
        files = files[:_LIMIT]
    chunks = [files[i:i + CHUNK] for i in range(0, len(files), CHUNK)]

    totals: dict[str, int] = {}
    peaks: list[float] = []
    aborted: list[int] = []
    membound: list[str] = []
    hung: list[str] = []
    bisected: list[int] = []
    t0 = time.time()

    with OUT.open("w") as log:
        def emit(line: str) -> None:
            print(line, flush=True)
            log.write(line + "\n")
            log.flush()

        emit(f"CHUNKED SUITE RUN v2 -- {len(files)} files in {len(chunks)} chunks of {CHUNK}")
        emit(f"RSS ceiling {cap:.1f} MiB = {RSS_FRACTION} x {head:.1f} MiB (free+inactive at start)")
        #: ★ THE MULTIPLE IS NAMED FROM THE CODE, NOT TYPED INTO THE MESSAGE.
        #: This line said "4 x" after the multiple had been lowered to 3.0, so a
        #: log the founder reads carried a false statement about its own cap --
        #: `docs-defect-parity`, a stale description being a defect of equal
        #: standing to stale code. Reading it from the function removes the only
        #: place the 2 could disagree.
        emit(f"wall-clock cap {tcap:.0f} s per chunk = {_TIME_CAP_MULTIPLE:.0f} x "
             f"the longest banked chunk (derived, not typed)")
        if _ONLY:
            emit(f"★ PARTIAL RUN -- only chunks {list(_ONLY)} of {len(chunks)}. "
                 f"This is NOT a full-suite record and must never be recorded as one.")
        else:
            emit(f"resuming at chunk {START} of {len(chunks)}")
        emit("Each block below is ONE real pytest invocation's own tail.")
        emit("")

        def attempt(idx: int, group: list[str], depth: int) -> None:
            s = time.time()
            res = run_files(group, cap, tcap)
            el = time.time() - s
            #: ★ 2 BREACH KINDS, 1 RESPONSE. Memory and wall-clock are different
            #: faults with the same remedy: kill, halve, retry, and name the
            #: single file if it still breaches alone. Keeping them as separate
            #: labels matters because a MEMORY-BOUND file and a HUNG file need
            #: different repairs, and a shared label would hide which one it is.
            #: ★ A TIMEOUT IS RECORDED AND SKIPPED; A MEMORY BREACH IS BISECTED.
            #: The 2 faults share a remedy only in appearance. A memory breach
            #: plausibly clears when the group halves, because the peak is the
            #: sum of what the group loads. A HANG DOES NOT: the hung file hangs
            #: at every level, so recursive bisection pays the cap once per
            #: level -- up to 4 caps, about 3.2 h at the derived 2871 s, to learn
            #: one filename. Recording the group and moving on costs 1 cap, and
            #: the file is identified far more cheaply by a separate targeted
            #: pass over those 12 files with a short cap. `simplicity-default`,
            #: and the bound is the point.
            if res["timed_out"]:
                hung.extend(group)
                emit(f"chunk {idx:3d}/{len(chunks)}{'.' * depth}  {el:7.1f}s  "
                     f"watched {res['watched_max_mib']:7.1f} MiB  OVER TIME CAP "
                     f"({tcap:.0f}s) -> killed, NOT bisected")
                emit(f"    HUNG GROUP, {len(group)} file(s), identify with a "
                     f"targeted pass: {' '.join(pathlib.Path(g).name for g in group)}")
                return
            if res["breached"]:
                emit(f"chunk {idx:3d}/{len(chunks)}{'.' * depth}  {el:7.1f}s  "
                     f"watched {res['watched_max_mib']:7.1f} MiB  OVER MEMORY "
                     f"CEILING -> killed")
                if len(group) == 1:
                    membound.append(group[0])
                    emit(f"    MEMORY-BOUND, cannot split further: {group[0]}")
                    return
                #: ★ STRAIGHT TO SINGLES, NOT RECURSIVE HALVING, AND THE CHANGE
                #: IS MEASURED. A memory breach here arrives LATE -- chunk 39
                #: crossed at 612.0 s with 12 files and its 6-file second half
                #: crossed at 599.5 s -- so every halving pays the full
                #: time-to-breach again, while 1-file runs pay it once per
                #: genuinely heavy file and 0.6 s for each clean one.
                #:
                #: Measured over the observed figures: for this 6-file group
                #: recursive bisection costs 2401.00 s against 602.50 s, a factor
                #: of 3.9851; across group sizes 4, 6, 8 and 12 with 1 heavy file
                #: the ratio runs 2.9940 to 4.9564. Halving would only win if the
                #: breach were EARLY relative to the per-file cost, which is the
                #: opposite of what was measured.
                #:
                #: THE LIMIT, STATED: if the peak is an ACCUMULATION across files
                #: rather than 1 heavy file, every single passes and the group is
                #: verified file-by-file instead of together. That is still a
                #: genuine run of every test, which is this runner's whole
                #: premise, and the file is named either way.
                bisected.append(idx)
                emit(f"    splitting to 1 file per run ({len(group)} runs); "
                     f"halving would cost about {3.99:.2f}x more on a late breach")
                for one in group:
                    attempt(idx, [one], depth + 1)
                return
            peaks.append(res["peak_mib"])
            summary = summarise(res["out"])
            #: ★ CAPTURE THE FAILURE NAMES, added 2026-11-29 mid-run after the
            #: first 2 legs produced 11 chunks carrying about 23 failures and NOT
            #: ONE NAME. `summarise()` keeps only the counted tail, so a run that
            #: found real defects reported how MANY and never WHICH, and the only
            #: recovery was to re-run all 11 chunks blind -- about 28 minutes of
            #: his machine spent re-discovering what the first run already knew.
            #: A measurement that cannot be acted on is not a measurement.
            #:
            #: THEY GO IN A SEPARATE FILE ON PURPOSE. `scripts/suite_record.py`
            #: parses OUT for the LAST line matching its duration-and-token
            #: pattern, so putting `FAILED ...` lines in OUT risks the recorder
            #: reading one. A FAILED line carries no duration and no " in ", so it
            #: would not match today -- but relying on that is relying on another
            #: file's regex not changing, and this project records
            #: `a stored verdict can outvote a live predicate` for exactly that.
            for ln in res["out"].splitlines():
                if _FAILNAME.match(ln.strip()):
                    fl = faillog()
                    fl.write(f"chunk {idx:3d}  {ln.strip()}\n")
                    fl.flush()
            if "(no summary" in summary or "Timeout" in res["out"]:
                aborted.append(idx)
            for m in TOKEN.finditer(summary):
                totals[m.group(2)] = totals.get(m.group(2), 0) + int(m.group(1).replace(",", ""))
            emit(f"chunk {idx:3d}/{len(chunks)}{'.' * depth}  {el:7.1f}s  "
                 f"peak {res['peak_mib']:7.1f} MiB  watched {res['watched_max_mib']:7.1f} MiB  "
                 f"rc={res['rc']}  {summary}")

        _stopped_at = None
        for i, ch in enumerate(chunks, 1):
            if _ONLY:
                if i not in _ONLY:
                    continue
            elif i < START:
                continue
            _before = (totals.get("failed", 0) + totals.get("error", 0)
                       + totals.get("errors", 0) + len(aborted))
            attempt(i, ch, 0)
            _after = (totals.get("failed", 0) + totals.get("error", 0)
                      + totals.get("errors", 0) + len(aborted))
            #: ★ THE PAUSE. Compared BEFORE and AFTER this chunk rather than
            #: against 0, so a resume that starts after an earlier failure does
            #: not stop immediately on a count it inherited.
            if _STOP_ON_FAIL and _after > _before:
                _stopped_at = i
                emit("")
                emit(f"★ PAUSED AT CHUNK {i} of {len(chunks)}: it added "
                     f"{_after - _before} failure(s)/abort(s). Chunks {i+1} to "
                     f"{len(chunks)} were NOT run, so this run speaks for "
                     f"chunks {START if not _ONLY else min(_ONLY)} to {i} only.")
                emit(f"  the failing identities are in the fail log; fix them, "
                     f"then re-check THIS chunk alone with "
                     f"CDSFL_CHUNK_ONLY={i}, or resume the rest with "
                     f"CDSFL_CHUNK_START={i}.")
                emit("  DO NOT re-run every chunk to re-check 1 fix: the gate "
                     "refuses 82 of 148 recorded boards = 0.554054, so a full "
                     "re-board costs 2499.817568 s on average.")
                break

        total_el = time.time() - t0
        red = totals.get("failed", 0) + totals.get("error", 0) + totals.get("errors", 0)
        parts = ", ".join(f"{v} {k}" for k, v in sorted(totals.items()))
        emit("")
        emit(f"MAX peak across chunks: {max(peaks) if peaks else 0:.1f} MiB   ceiling was {cap:.1f} MiB")
        emit(f"chunks BISECTED for memory: {sorted(set(bisected)) or 'none'}")
        emit(f"files MEMORY-BOUND alone:   {membound or 'none'}")
        emit(f"files HUNG alone:          {hung or 'none'}")
        emit(f"chunks that ABORTED (no summary): {aborted or 'none'}")
        emit("")
        #: ★ THE TAIL COMES FROM `aggregate_lines`, NOT FROM INLINE f-strings,
        #: so the branch a guard executes is the branch a run emits.
        #:
        #: ★ PARTIAL MEANS "SOME OUTCOMES ARE UNKNOWN", NOT "SOME TESTS FAILED",
        #: and the first version of this line got that wrong. It read
        #: `partial=bool(_ONLY) or START > 1`, counting only the 2 DELIBERATE
        #: ways to skip chunks -- an explicit `CDSFL_CHUNK_ONLY` selection and a
        #: resume. The `fable` seat of
        #: `bench/logs/batch_the_chunked_suite_2026-11-30` refuted it BY
        #: EXECUTION: a run whose chunks ABORTED with no summary emitted the
        #: COMPLETE sentinel and `record()` derived exit code 0 from the counts
        #: it did have, recording about 16,000 passes as a green full suite.
        #: The exit code 3 lines below already accounted for `aborted`,
        #: `membound` and `hung`; the sentinel did not, so the 2 surfaces
        #: disagreed about the same run.
        #:
        #: A FAILURE IS NOT PARTIAL. A failed test is a KNOWN outcome and
        #: belongs in the record as red, which is why `red` is absent here. An
        #: aborted, hung or memory-bound file has an UNKNOWN outcome, and an
        #: unknown outcome is exactly what must not be recorded as green.
        #: A bisected chunk is NOT partial either: every one of its files ran,
        #: one at a time.
        _unknown = bool(aborted) or bool(hung) or bool(membound)
        for _line in aggregate_lines(parts, total_el, len(peaks),
                                     #: ★ `_LIMIT` ADDED 2026-11-30. It is
                                     #: described as a smoke-test seam and
                                     #: TRUNCATES the file list, yet it was
                                     #: absent from this condition -- so a
                                     #: `CDSFL_CHUNK_LIMIT=2` run declared
                                     #: itself COMPLETE and 'full suite' and
                                     #: was recordable as one. That is the
                                     #: same false-green route closed this
                                     #: morning, still open through a 3rd
                                     #: flag, and it was found by RUNNING the
                                     #: seam rather than by reading it.
                                     partial=bool(_ONLY) or START > 1
                                             or bool(_LIMIT) or _unknown
                                             or _stopped_at is not None,
                                     only=_ONLY, start=START,
                                     unknown=_unknown):
            emit(_line)
    print(f"log: {OUT}")
    return 0 if (red == 0 and not aborted and not membound
                 and not hung) else 1


if __name__ == "__main__":
    raise SystemExit(main())
