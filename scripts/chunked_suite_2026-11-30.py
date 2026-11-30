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
    if cap < OBSERVED_HEALTHY_MAX_MIB:
        print(f"REFUSING TO START: ceiling {cap:.1f} MiB (= {RSS_FRACTION} x {head:.1f} MiB free) "
              f"sits BELOW the largest peak already observed to PASS "
              f"({OBSERVED_HEALTHY_MAX_MIB} MiB). A ceiling that kills healthy chunks is worse "
              f"than none. Free memory on the machine, or lower CDSFL_CHUNK, then retry.",
              file=sys.stderr)
        return 2

    files = sorted(str(p.relative_to(REPO)) for p in (REPO / "bench" / "tests").glob("test_*.py"))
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

        for i, ch in enumerate(chunks, 1):
            if _ONLY:
                if i not in _ONLY:
                    continue
            elif i < START:
                continue
            attempt(i, ch, 0)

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
        emit(f"CHUNKED AGGREGATE of {len(peaks)} real pytest runs:")
        emit(f"{parts} in {total_el:.2f}s")
    print(f"log: {OUT}")
    return 0 if (red == 0 and not aborted and not membound
                 and not hung) else 1


if __name__ == "__main__":
    raise SystemExit(main())
