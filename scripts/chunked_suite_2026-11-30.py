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
#: ★ THE CALL MOVED INTO `__main__`, 2026-12-01, and the cause is measured.
#: At module level `answer_help` reads sys.argv AT IMPORT, so importing
#: this module from anywhere whose argv carries extra tokens exits 2
#: before a single line of the importer runs. Under pytest that is
#: ALWAYS: the argv holds the test node id and -q, and
#: bench/tests/test_cy_is_mechanical_2026-12-01.py hit it 23 times with
#:   chunked_suite_2026-11-30.py: unrecognised argument(s):
#:   bench/tests/test_cy_is_mechanical_2026-12-01.py::... -q
#: So the module was UNIMPORTABLE and therefore UNTESTABLE, which is the
#: B214 trap -- `answer_help` with takes_no_arguments=True refusing every
#: argument before the real parser is reached -- in a new costume.
#: Behaviour when RUN as a script is unchanged; only the import is freed.
#: STILL OPEN, and NOT fixed here: `takes_no_arguments=True` is FALSE of
#: this script, which takes CDSFL_CHUNK, CDSFL_CHUNK_ONLY, CDSFL_CHUNK_START,
#: CDSFL_CHUNK_FILES, CDSFL_CHUNK_LIMIT, CDSFL_CHUNK_STOP_ON_FAIL,
#: CDSFL_HEALTHY_AT_CHUNK and CDSFL_CHUNK_LOGDIR. That is why it fails
#: test_operational_scripts.py::test_help_builds_and_lists_every_advertised_flag
#: and it needs the docstring to advertise them, which is a separate item.

REPO = pathlib.Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering")
#: .cdsfl_tmp/ is ignored (.gitignore:83, 0 tracked files). This log used to
#: live in scripts/ AS A TRACKED FILE, so every chunked run dirtied the tree
#: it was measuring, and tree_clean_at_record_time was then false at the
#: moment of recording -- weakening the artefact the B20 gate reads.
#: ★ THE LOG PATH HONOURS `CDSFL_CHUNK_LOGDIR`, added 2026-12-06 after an
#: isolated adversarial pass CONFIRMED that this was a single fixed path: every
#: invocation overwrote it, so a GUARD that drives this runner as a subprocess
#: would clobber a real sweep's log mid-sweep. The behavioural stitch test added
#: the same day does exactly that. The DEFAULT is unchanged, so no existing
#: reader of `.cdsfl_tmp/suite_chunked_v2.log` moves.
_OUT_DIR = os.environ.get("CDSFL_CHUNK_LOGDIR", "").strip()
OUT  = ((pathlib.Path(_OUT_DIR) if _OUT_DIR
         else pathlib.Path(__file__).resolve().parent.parent / ".cdsfl_tmp")
        / "suite_chunked_v2.log")

CHUNK        = int(os.environ.get("CDSFL_CHUNK", "12"))
#: CDSFL_CHUNK_START=auto RESOLVES THE RESUME POINT ITSELF, added 2026-12-01.
#: Until then resuming meant running scripts/cy_resume_2026-12-01.py, reading
#: its output and hand-copying a chunk number into a second command: 2 tools
#: and a transcription step, which left the "fix and resume from the fixed
#: chunk" half of his ruling manual.
#:
#: IT USES THE PRODUCER'S OWN FAILLOG AND ROW, never a second copy of either.
#: The first draft re-derived both and got both wrong -- it matched an
#: uppercase CHUNK where the log writes lowercase "chunk  23  FAILED ...", and
#: read $TMPDIR where the producer honours CDSFL_CHUNK_LOGDIR first. It would
#: have matched 0 rows, returned 1, and silently re-run all 1005 files WHILE
#: REPORTING A RESUME. That is the recorded lesson "never re-derive a
#: population a helper defines"; it cost nothing only because the real log was
#: read before shipping.
_START_RAW = os.environ.get("CDSFL_CHUNK_START", "1").strip().lower()
#: ★ WHETHER THE POSITION WAS CHOSEN OR DERIVED, 2026-12-08, and the difference
#: decides who may overrule it. An EXPLICIT `CDSFL_CHUNK_START=<n>` is the
#: operator's own decision and is honoured untouched -- `hooks/pre-commit`
#: relies on that. `auto` is this script's own INFERENCE from a previous leg's
#: failure log, and an inference that can be shown worthless before any chunk
#: runs must not be acted on. Only the derived position is subject to the
#: recordability downgrade in `main`.
_START_WAS_AUTO = (_START_RAW == "auto")
if _START_RAW == "auto":
    def _resume_chunk() -> tuple:
        """Delegate to the resume producer. 2 routes, and the 2nd was added
        2026-12-05 as fix 7: the chunked runner's own failure log FIRST, then
        the COMMIT GATE's cost ledger, which records its first failing guard and
        which nothing read -- 46 of 121 recorded refusals name a guard and 46 of
        46 are inside the board's own population, so every one of them mapped to
        a chunk and not one could be acted upon.

        THE PARSE IS NO LONGER DUPLICATED HERE, and that is this block's own
        earlier warning applied to itself: the first draft re-derived the row
        pattern and the log location and got BOTH wrong, and would have re-run
        all 1005 files while reporting a resume.

        THE POPULATION COMES FROM `CDSFL_CHUNK_FILES`, which is the board's own
        handoff rather than a second derivation. A guard NAME is chunk-size
        independent; a chunk INDEX depends on both the size and WHICH list is
        being chunked, so the gate's board position is only meaningful when the
        board's list is the one in play. Without that list the gate route
        declines and says so, instead of indexing into the wrong population.
        """
        import importlib.util
        src = pathlib.Path(__file__).resolve().parent / "cy_resume_2026-12-01.py"
        if not src.is_file():
            return 1, "resume producer missing at " + str(src)
        spec = importlib.util.spec_from_file_location("_cy_resume", src)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        pop = None
        _lf = os.environ.get("CDSFL_CHUNK_FILES", "").strip()
        if _lf and pathlib.Path(_lf).is_file():
            pop = [ln.strip() for ln
                   in pathlib.Path(_lf).read_text(encoding="utf-8").splitlines()
                   if ln.strip()]
        return mod.resume_point(files=pop, chunk=CHUNK)
    START, _why = _resume_chunk()
    #: NEVER SILENT. A resume that cannot find its log falls back to 1, and a
    #: fallback that does not announce itself is a full re-run reported as a
    #: resume -- the silent-wrong-answer class.
    print("[cy] CDSFL_CHUNK_START=auto -> chunk " + str(START) + "  (" + _why + ")",
          file=sys.stderr)
else:
    START = int(_START_RAW)                       # 1-based, resume here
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
#: ★ A FALSY-LOOKING VALUE MUST BE FALSY. Measured by execution 2026-12-01:
#: `bool(os.environ.get(...).strip())` returns True for "0", "00", "false",
#: "no" and "off", so writing CDSFL_CHUNK_STOP_ON_FAIL=0 to DISABLE the
#: pause ENABLED it, and only an empty value disabled it. The gate in
#: hooks/chunk_the_board.py shares this exact set, and
#: bench/tests/test_cy_is_mechanical_2026-12-01.py drives BOTH and compares
#: them, so they cannot drift (`a preflight must match its gate`).
CY_FALSY = ("", "0", "00", "false", "no", "off", "none")
#: DEFAULT ON since 2026-12-01, on his ruling: "cy and chunking/pause on
#: error and fix and resume from the fixed chunk should also be fully
#: automated. It should not be considered an optional choice."
#: It read "" until then, so a bare launch SWEPT and the pause was something to
#: remember -- and on 2026-12-01 it was not remembered, sweeping 84 chunks. A
#: DEFAULT binds every caller; the gate in hooks/chunk_the_board.py binds only
#: those passing through a Bash call, which excludes
#: scripts/the_partial_suite_mutations_2026-11-30.py and the 5 guards that
#: invoke this runner directly. An explicit falsy value still disables it,
#: because a visible opt-out on the command line is a RECORDED decision rather
#: than a forgetting, and forgetting is the failure this inversion removes.
_STOP_ON_FAIL = (os.environ.get("CDSFL_CHUNK_STOP_ON_FAIL", "1")
                 .strip().lower() not in CY_FALSY)


def deliberate_sweep(environ=None) -> bool:
    """True only when CDSFL_SWEEP_OK carries a value that is not falsy.

    Unset is "" and "" is in CY_FALSY, so the default is NOT a sweep.
    """
    env = os.environ if environ is None else environ
    return env.get("CDSFL_SWEEP_OK", "").strip().lower() not in CY_FALSY
#: 0.60, NOT 0.70. At the headroom measured on resume (2261.0 MiB) 0.70 gives
#: a 1582.7 MiB ceiling leaving 678.3 MiB, which is uncomfortable on a machine
#: whose WindowServer died earlier the same day. 0.60 gives 1356.6 MiB, still
#: 1.3959x the largest peak observed to PASS (971.9 MiB), so it cannot kill
#: healthy work while leaving 904.4 MiB for everything else.
RSS_FRACTION = float(os.environ.get("CDSFL_RSS_FRACTION", "0.60"))
POLL_S       = float(os.environ.get("CDSFL_POLL_S", "0.5"))
#: ★ HIS QUOTA, 2026-12-01, and it is DERIVED not typed. His words: "leave
#: enough cores and enough memory to allow me to do basic web browsing and to
#: watch YouTube while you work. That's sufficient for my needs."
#: MEASURED on his machine the same night: a Firefox content process (a video
#: tab) is 174.1 MiB; 256 MiB of slack keeps the memory compressor from being
#: driven harder, and it was ALREADY holding 2370.4 MiB. Total 430.1 MiB.
#: CORES ARE NOT THE CONSTRAINT: he needs 0.49 of 8 by measurement while this
#: work uses 1.81 of 8, so no core quota is imposed.
#: THE FIRST VERSION OF THIS FIGURE WAS WRONG AND THE ARITHMETIC CAUGHT IT: the
#: reserve was taken as his TOTAL footprint (2170.5 MiB) and subtracted from
#: headroom (1503.0 MiB), giving a NEGATIVE budget and a share of 1.601819 -- a
#: proportion above 1. Resident memory is not in free+inactive, so headroom
#: already excludes it; the reserve is ADDITIONAL room only.
FOUNDER_VIDEO_TAB_MIB = 174.1
FOUNDER_SLACK_MIB = 256.0
FOUNDER_RESERVE_MIB = FOUNDER_VIDEO_TAB_MIB + FOUNDER_SLACK_MIB


def founder_quota_ceiling(headroom_mib: float) -> float:
    """What this run may peak at, leaving his quota intact.

    z3 returned UNSAT for tonight's observed 1536.0 MiB peak against this
    constraint, so the quota was genuinely being violated and this is not a
    precaution against a hypothetical.
    """
    return max(0.0, headroom_mib - FOUNDER_RESERVE_MIB)


def chunk_size_for_peak(n_files: int, observed_peak_mib: float,
                        cap_mib: float) -> int:
    """Shrink the NEXT chunk from the peak the LAST one actually reached.

    ★ NO SCALING LAW IS ASSUMED, and that is deliberate: only one chunk size
    (12) has ever been observed on this repository, so any peak-versus-size
    model would be a guess. Feeding the measured peak back is self-correcting.
    SymPy form: floor(cap * n / peak). At peak 1536.0 and cap 1238.0 this
    returns 9 from 12.
    ★ AND IT USES `peak`, THE FIGURE THE LIVE CHECK CANNOT USE. The in-run
    check compares a SAMPLED rss and so missed 3 crossings on 2026-12-01 --
    1536.0, 1500.6 and 1231.5 MiB against a 1231.1 MiB ceiling -- because
    `peak` comes from /usr/bin/time -l and exists only after the process exits.
    Post-hoc is exactly when it CAN be used, and it was being discarded.
    """
    #: ★ A ZERO OR NEGATIVE CAP MEANS NO ROOM AT ALL, so the answer is the
    #: SMALLEST chunk, not the one asked for. This returned `n_files`, so
    #: `chunk_size_for_peak(12, 5000, 0.0)` answered 12: at the very tightest
    #: headroom -- exactly when his quota leaves nothing -- it did not shrink at
    #: all. Found by the `cc2` seat, round cy_and_gates_2026-12-01, CLAIM 5.
    #: A MISSING PEAK still shrinks nothing, because an absent measurement is
    #: not evidence of a breach; the 2 cases are separated here.
    if cap_mib <= 0:
        return 1
    if observed_peak_mib <= 0:
        return max(1, n_files)
    if observed_peak_mib <= cap_mib:
        return max(1, n_files)
    return max(1, int(n_files * cap_mib / observed_peak_mib))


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
        #: ★ A RUN MARKER, added 2026-12-05, and it closes a defect his own 25
        #: per cent board test surfaced. This log is opened "a" and is NEVER
        #: truncated, so rows accumulate across runs -- and the resume point was
        #: `min(failing chunks)` over the WHOLE file. Measured live: after a real
        #: chunk-1 failure was repaired and a chunk-9 failure followed, the log
        #: held {1, 9} and the resume point answered 1. A resume pinned to the
        #: oldest failure ever recorded can never advance past a chunk it has
        #: already fixed, which is a full re-run wearing a resume's name.
        #:
        #: THE LOG IS NOT TRUNCATED, because the names it holds were lost once
        #: already and recovering them cost 11 chunks of re-running. The marker
        #: is ADDITIVE: history is kept and the reader scopes to the last run.
        #: A log with NO marker reads exactly as before, so old logs still work.
        _FAILLOG.write("=== RUN " + time.strftime("%Y-%m-%dT%H:%M:%S%z")
                       + " chunk=" + str(CHUNK) + " start=" + str(START) + " ===\n")
        #: ★ FLUSHED AT ONCE, and the reason is operational rather than tidy.
        #: MEASURED 2026-12-05 during the live leg-2e run that was testing this
        #: very mechanism: with the handle still open the log held 0 bytes, and
        #: 54 bytes after an explicit flush. So the resume position could not be
        #: read WHILE a run was in flight, and a run killed before exit lost the
        #: stamp entirely.
        #:
        #: THAT MATTERS HERE RATHER THAN IN PRINCIPLE: `cy` pauses and kills runs
        #: by design, and a lost marker leaves `CDSFL_CHUNK_START=auto` answering
        #: a STALE chunk -- which SKIPS the chunks before it, the under-verifying
        #: direction this whole mechanism exists to close.
        #:
        #: WHY IT STAYED INVISIBLE: the failure rows below already flush, so on
        #: any FAILING run the first failure's flush pushed the buffered marker
        #: out ahead of itself, in the right order. Only a CLEAN run exposed it,
        #: and a clean run is exactly the case the marker was added for.
        _FAILLOG.flush()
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
                              PARTIAL_SENTINEL,
                              GitUnavailable, append_coverage,
                              coverage_gap, coverage_missing,
                              population_digest,
                              source_digest, stitched_counts)
except ImportError:                                     # pragma: no cover
    #: FAIL CLOSED. Without the recorder's definitions this runner cannot state
    #: whether its result is recordable, so it declares every run PARTIAL rather
    #: than risk declaring an unverified one complete.
    PARTIAL_SENTINEL = "CDSFL_PARTIAL_RUN=1"
    COMPLETE_SENTINEL = PARTIAL_SENTINEL

    #: The COVERAGE half fails closed the same way: with no ledger reader this
    #: runner cannot know what earlier legs covered, so it states a gap rather
    #: than assume one does not exist. `append_coverage` becomes a no-op, which
    #: is correct -- a row nothing can read is worse than no row.
    def append_coverage(**_kw):                         # noqa: ARG001
        return None

    def coverage_gap(**_kw):                            # noqa: ARG001
        return ("suite_record could not be imported, so no coverage ledger "
                "could be read: this run speaks only for the chunks it ran")

    def coverage_missing(**_kw):                        # noqa: ARG001
        #: FAIL CLOSED LIKE ITS SIBLING: with no ledger reader NOTHING is known
        #: to be covered, so every chunk is reported missing. The consequence is
        #: that an `auto` resume downgrades to a full sweep, which is the honest
        #: answer -- a resume cannot be recordable when no record can be read.
        return list(range(1, int(_kw.get("n_chunks", 0) or 0) + 1)), [], []

    def population_digest(_paths):
        return "unknown"

    class GitUnavailable(RuntimeError):
        pass

    def source_digest():
        raise GitUnavailable("suite_record could not be imported")

    def stitched_counts(**_kw):                         # noqa: ARG001
        return {}, 0, 0.0


def aggregate_lines(parts: str, total_el: float, n_runs: int, *,
                    partial: bool, only: tuple = (), start: int = 1,
                    unknown: bool = False, why: str = "",
                    covered: int = 0) -> list:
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
        #: ★ THE REASON IS NOW THE COVERAGE GAP ITSELF, not a guess from the
        #: invocation's shape. `why` names the missing chunks and, when the
        #: source changed between legs, says which ran against a tree that no
        #: longer exists -- so a reader knows exactly what to re-run instead of
        #: being told "part of the range was selected" and restarting from 1.
        out.append("PARTIAL BECAUSE: " + (
            why if why else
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
        #: ★ THE DECLARATION NAMES THE COVERED TOTAL, NOT THIS LEG'S COUNT.
        #: `n_runs` is how many chunks THIS process ran; `covered` is how many
        #: chunks of the population have a known outcome at this one source
        #: state, across every leg. A stitched run whose last leg ran 2 chunks
        #: must not declare itself "full suite in 2 chunk(s)".
        _tot = covered or n_runs
        _how = (f"  # full suite in {_tot} chunk(s)"
                + (f", STITCHED across legs at 1 source state "
                   f"(this leg ran {n_runs})" if covered and covered != n_runs
                   else ""))
        out.append("CDSFL_RUN_COMMAND: python3 "
                   "scripts/chunked_suite_2026-11-30.py"
                   + (f"  # CDSFL_CHUNK_FILES={_set} "
                      f"({_tot} chunk(s), NOT the full suite)"
                      if _set else _how))
        out.append(f"CHUNKED AGGREGATE of {_tot} real pytest runs:")
        out.append(f"{parts} in {total_el:.2f}s")
    return out


def red_of(totals: dict) -> int:
    """Failures and errors in a pytest totals mapping.

    Both key spellings are counted because pytest has used both: `error` and
    `errors`. The original inline expression counted all 3 keys and this keeps
    that behaviour rather than tidying it, since a missed spelling here reads a
    red run as green.
    """
    return (int(totals.get("failed", 0) or 0)
            + int(totals.get("error", 0) or 0)
            + int(totals.get("errors", 0) or 0))


def red_for_exit(leg_red: int, stitched: dict | None) -> int:
    """The red count the EXIT CODE must key on: this leg's, or the stitch's.

    ★★★ FOUND BY BOTH FREE PANEL SEATS INDEPENDENTLY, 2026-12-07, AND
    REPRODUCED IN THIS TREE BEFORE ADOPTION. The partial-run repair earlier the
    same day closed 1 of 2 terms. `main` computed `red` from THIS LEG's totals
    while the COMPLETE verdict and the printed tail come from
    `stitched_counts` across legs -- so a leg that completes coverage over an
    earlier leg's KNOWN-RED chunk printed its own tail as `1 failed, 60 passed`
    and exited 0.

    THE SEQUENCE, executed against the real ledger functions:
      leg 1 at digest D runs chunk 1 green and chunk 2 RED, then pauses.
      leg 2 at the SAME D is started at chunk 3; `hooks/pre-commit` honours an
      explicit position. `coverage_gap` returns '' -- a failure is a KNOWN
      outcome, by that module's own design and its own comment -- so
      `_partial` is False. This leg ran only chunk 3, which passed, so
      `red` is 0. Exit 0, and the commit lands on a known-red chunk.

    WHY THE EARLIER z3 PROOF COULD NOT SEE IT, which is the lesson and both
    seats said it in nearly the same words: that proof and the 48-combination
    enumeration are checks over `run_exit_code`'s own 5 inputs. They establish
    that the function treats its arguments correctly. They cannot establish
    that `red` is the RIGHT red, because the defect is in what is passed, not
    in what is done with it. A specification that takes an input as given
    cannot test the provenance of that input.

    IT CAN ONLY EVER RAISE THE COUNT. `max` is deliberate: a stitch that knows
    of fewer failures than this leg saw must not lower the verdict, and a
    same-digest all-green stitch still returns this leg's 0 and still exits 0,
    so the accept path is unchanged.
    """
    leg = int(leg_red or 0)
    if not stitched:
        return leg
    return max(leg, red_of(stitched))


def run_exit_code(*, red: int, aborted, membound, hung, partial: bool) -> int:
    """This leg's exit code. 0 ONLY for a COMPLETE, all-green sweep.

    ★ `partial` WAS ABSENT FROM THIS DECISION UNTIL 2026-12-07, AND THAT ABSENCE
    WAS THE WHOLE DEFECT (`pf:19c0fc94e3db`, the chunked board exiting 0 on a
    partial run). The coverage verdict was COMPUTED in `main` as `_partial`,
    printed as `CDSFL_PARTIAL_RUN` and as `NOT RECORDABLE at source digest ...`,
    and then NOT CONSULTED: the return expression named only `red`, `aborted`,
    `membound` and `hung`. `hooks/pre-commit` keys the commit on the exit code
    and never reads the sentinel, so a run the chunker itself declared
    unrecordable still let the commit through.

    THE REACHABLE ROUTE IS THE ORDINARY ONE, which is why this is not a corner
    case. `CDSFL_CHUNK_START` defaults to `auto`, so a board that refuses is
    RESUMED. Fixing the failure changes the source, and `coverage_gap` keys a
    chunk's banked outcome to the source digest it ran at -- so the earlier
    chunks' outcomes no longer apply, coverage is incomplete, and `_partial` is
    true while this leg's own chunks are all green. `red == 0`, nothing aborted,
    nothing hung: exit 0, commit allowed, chunks 1..k-1 never run at the
    committed tree.

    WHY A SEPARATE PURE FUNCTION rather than another clause inline. The
    condition was previously reachable ONLY by running 64 pytest processes, so
    no test could exercise its branches and no mutation could reach it -- the
    same shape this module's own `TestAnEarlyEndedSessionCannotBeRecorded`
    records for an ABSENT line. As a pure function of 5 arguments every branch
    is reachable in milliseconds.

    PARTIAL DOMINATES, deliberately. An unknown coverage state must never agree
    with a known one, so no combination of green counts can overturn it.
    """
    if partial:
        #: NOT `and red == 0`: a partial run is unrecordable whatever its
        #: counts say, because the counts describe only the chunks that ran.
        return 1
    return 0 if (red == 0 and not aborted and not membound
                 and not hung) else 1


def resume_is_recordable(*, start: int, missing, unknown) -> tuple:
    """(can a leg starting at `start` yield a RECORDABLE sweep, why not).

    ★ THE 4TH PRE-B20 BOARD SPENT 6743.78 s = 1.87 h ESTABLISHING THAT IT
    CANNOT, 2026-12-08. `auto` resolved to chunk 10 from the 3rd board's
    failure log, ran chunks 10 to 64 and every one was green -- 4532 passed,
    19 skipped, 1 xfailed, 0 failed -- and the recorder then refused the whole
    thing, correctly: chunks 1 to 9 were banked at the PREVIOUS source digest,
    and the repair that unblocked chunk 10 is itself a source change.

    `run_exit_code`'s docstring NAMED THIS EXACT ROUTE already and treats it as
    a reason the exit code must be 1, which it was. So the exit code was right
    and the hour was still spent: nothing consulted the coverage ledger BEFORE
    the sweep, where the same verdict is available for the cost of 1 read.

    A LEG CANNOT COVER WHAT IT WILL NOT RUN, which is the whole predicate. Any
    chunk below `start` that has no known outcome AT THE CURRENT DIGEST stays
    uncovered when this leg finishes, so the sweep is unrecordable from the
    outset. Where the digest has NOT moved, those chunks are covered and the
    resume is kept -- so this narrows `auto` rather than removing it.

    PER-CHUNK INVALIDATION IS NOT THE ALTERNATIVE, and that was measured rather
    than assumed: `scripts/can_a_resumed_suite_be_recorded_2026-12-06.py`
    reports it would spare 21 of 170 chunks, because 149 of 170 = 0.876471,
    Wilson [0.818536, 0.917767], hold a guard that builds its subject set at
    runtime, so no diff can say which are unaffected.

    THE SAFE DIRECTION IS DOWNWARD. A wrong True spends a sweep that cannot be
    recorded, which is today's behaviour. A wrong False spends a full sweep that
    CAN be recorded. Only the first loses the result, so the predicate is
    allowed to be conservative and is not allowed to be optimistic.
    """
    stale = sorted({int(i) for i in list(missing) + list(unknown)
                    if int(i) < int(start)})
    if not stale:
        return True, ""
    return False, (
        f"{len(stale)} chunk(s) below the resume point have no known outcome "
        f"at the CURRENT source digest: {stale[0]}"
        + (f"-{stale[-1]}" if len(stale) > 1 else "")
        + f". A leg starting at {start} will not run them, so the sweep could "
          f"not be recorded however green it came back. Sweeping from 1 "
          f"instead.")


def current_digest() -> str | None:
    """The source state now, or None when it cannot be determined.

    ★ None IS NOT A DIGEST AND MUST NEVER BE USED AS ONE. `_git` used to
    discard git's exit code, so a failed call returned "" and the digest
    collapsed to the fixed sha256 of a single newline -- identical on every
    machine and every tree, which is fail-OPEN: a sweep on an unknown tree would
    stitch into a sweep on a known one. CONFIRMED by an isolated adversarial
    pass, 2026-12-06. `source_digest` now RAISES, and every caller here treats
    None as a reason to declare the sweep PARTIAL.
    """
    try:
        return source_digest()
    except (GitUnavailable, OSError):
        return None


def child_env() -> dict:
    """The environment a chunk's test runner must inherit.

    ★ FOUND BY THE FREE PANEL, SEAT `fable`, 2026-12-06, AND IT IS A REAL GAP
    BETWEEN THE 2 ROUTES. `suite_record.COMMAND` is
    `python3 -m pytest bench/tests/ -q --netguard-strict`, and this runner
    launched `pytest -q --no-header` with nothing equivalent. The seat probed it
    with 1 test that attempts an outbound call and swallows the error: as this
    runner invoked it, `1 passed`; as the recorded command invokes it,
    `1 passed, 1 error`. So a chunked sweep could be GREEN where the suite the
    record stands for is RED.

    THE ENV VARIABLE IS THE EXISTING ROUTE, NOT AN INVENTED ONE, and that was
    checked in the source rather than taken on the seat's word:
    `bench/tests/conftest.py` computes
    `_STRICT = os.environ.get("CDSFL_NETGUARD_STRICT") == "1" or
    "--netguard-strict" in sys.argv`. The variable is used rather than the flag
    because the flag exits 4 on a `CDSFL_CHUNK_FILES` population outside
    `bench/tests/`, which the board's own handoff uses.

    EXPECT THIS TO TURN SOME CHUNKS RED, and that is the point: they are reds
    the monolithic command already reports and the chunked route was silently
    missing.
    """
    env = dict(os.environ)
    env["CDSFL_NETGUARD_STRICT"] = "1"
    return env


#: pytest's own stop banner, LINE-SCOPED. The seats proposed a DOTALL pattern
#: spanning `!!!...Exit...!!!`; over a chunk's whole output that can match across
#: unrelated regions, so the form here anchors to a single line and requires one
#: of pytest's OWN stop words rather than any banner at all. A test that happens
#: to print exclamation marks must not make its chunk permanently unknown --
#: that is the over-refusal shape already ticketed for the `Timeout` substring.
_STOP_NOTICE = re.compile(
    r"^!{3,}.*(?:Exit|Interrupted|stopping after|KeyboardInterrupt"
    r"|NO TESTS RAN).*!{3,}\s*$", re.M | re.IGNORECASE)


def session_ended_early(out: str) -> bool:
    """Did pytest print its own notice that it STOPPED rather than finished?

    ★ BOTH FREE SEATS REFUTED MY PREVIOUS FIX BY THE SAME ROUTE, 2026-12-06,
    joint round `chunked_recordability_2026-12-06_joint`. `pytest.exit()` takes
    a `returncode`, so the exit code is CALLER-CHOSEN and is NOT pytest's
    verdict on whether the session completed. Reproduced here: a file holding a
    pass, `pytest.exit("stopping", returncode=0)` and an `assert False` exits
    **0** with the summary `1 passed` while the failing test never runs --
    `chunk_outcome_is_unknown(0, 0)` called that a KNOWN GREEN.

    ★ AND MY JUSTIFICATION FOR THAT FIX WAS A CATEGORY ERROR, WHICH IS THE PART
    WORTH REMEMBERING. I wrote that the predicate "disagrees with the truth on 0
    of 18 pairs". The figure was true. The domain was (exit code x red count) --
    THE PREDICATE'S OWN INPUTS -- so a counterexample outside those inputs could
    not appear in it. An enumeration over a predicate's inputs cannot test the
    predicate's SUFFICIENCY.

    ★ WHY THIS IS COMPOSED WITH THE EXIT CODE AND NOT A REPLACEMENT FOR IT, and
    this is `composability-requires-a-measurement` met rather than asserted.
    Producer: `scripts/neither_the_exit_code_nor_the_notice_alone_2026-12-06.py`,
    over 8 REAL pytest sessions with truth taken from an independent oracle --
    a separate `--collect-only` pass, so the oracle shares no input with either
    predicate. Measured: **the exit code alone is wrong on 3 of 8, all
    UNDER-refusing; this notice alone is wrong on 1 of 8; the 2 together are
    wrong on 0 of 8.** Each part alone misses something the other catches: the
    code misses `returncode=0`, `returncode=1` after a failure and `-x` stopping
    early, while the notice misses a session that collected no tests at all.
    """
    return bool(_STOP_NOTICE.search(out or ""))


def chunk_outcome_is_unknown(rc: int, red: int) -> bool:
    """Did this chunk's test runner fail to deliver a VERDICT on every test?

    ★ FOUND BY THE FREE PANEL, SEAT `fable`, 2026-12-06, AND IT IS THE BATCH
    FALSIFIER THE BRIEF ASKED FOR. The abort test was
    `"(no summary" in summary or "Timeout" in res["out"]` and nothing else.
    `res["rc"]` was PRINTED on the next line and read by no decision at all.

    THE ROUTE, reproduced independently before the fix was adopted: a test that
    calls `pytest.exit()` -- or a SIGINT to the child -- ends the session early.
    The runner then exits **2** while printing a GREEN summary, and every test
    after that point never runs. Executed: a file holding a pass, a
    `pytest.exit`, and an `assert False` prints `1 passed in 0.26s` at rc=2. The
    chunk was recorded `unknown=False`, the stitch completed, and `record()`
    derived exit code 0 -- a green full-suite record whose red test never ran.

    ★ AND THE SEAT'S OWN PREDICATE WAS INCOMPLETE, which is why a panel proposal
    is tested before adoption. It proposed `rc != 0 and red == 0`. Enumerated
    over pytest's 6 documented exit codes against red counts 0, 1 and 7, that
    disagrees with the truth on **10 of 18** pairs, every one UNDER-refusing: a
    session interrupted AFTER a failure has red > 0, so their form calls it a
    KNOWN outcome although the tests after the interrupt never ran.

    THE RULE HERE: pytest 0 and 1 are its only verdicts about a COMPLETED
    session. 2 interrupted, 3 internal error, 4 usage error and 5 no-tests-
    collected all mean the session did not complete, so a collected test may not
    have run. A known outcome is therefore rc 0 with no reds, or rc 1 with at
    least 1 red. Everything else is UNKNOWN. That form disagrees with the truth
    on 0 of 18.

    IT DOES NOT OVER-REFUSE: an ordinary red chunk is rc 1 with reds and stays a
    KNOWN red, so it still counts toward coverage and still records as red.
    """
    if rc == 0:
        return red != 0          # a contradiction: green exit, red counts
    if rc == 1:
        return red == 0          # failed, but the summary shows nothing
    return True                  # 2, 3, 4, 5: the session did not complete


def unknown_outcome(before: tuple, after: tuple) -> bool:
    """Did THIS chunk end with an outcome nobody knows?

    ★ EXTRACTED 2026-12-06 SO THE CALL SITE CAN BE GUARDED AT ALL, and the
    reason is a measurement rather than taste. The derivation lived inline as
    `unknown=(len(aborted), len(hung), len(membound)) != _snap`, and
    `scripts/the_partial_suite_mutations_2026-11-30.py` showed by execution that
    replacing it with `unknown=False` was caught by 0 tests -- 1 hole in 20
    mutations, and the one that matters most, because an aborted chunk counted
    as covered is the 2026-11-30 defect verbatim: about 16,000 passes recorded
    as a green full suite. No guard could catch a call-site mutation while the
    expression had no name to assert against.

    THE BODY IS NEARLY A TAUTOLOGY AND THAT IS SAID PLAINLY RATHER THAN DRESSED
    UP. The value here is the SEAM, not the arithmetic: a named function can be
    required at the call site structurally, so the mutation becomes catchable.

    WHY A SNAPSHOT COMPARISON AND NOT TRUTHINESS. `aborted`, `hung` and
    `membound` accumulate across the whole leg, so `bool(aborted)` would mark
    every chunk AFTER the first abort as unknown. That under-reports coverage,
    which is the safe direction, but it would make a stitch permanently
    unreachable once any chunk aborted -- so the mechanism his order asks for
    would be switched off by its own caution.
    """
    return tuple(before) != tuple(after)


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
                             env=child_env(),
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


#: ★ A pytest `--durations` ROW, and the pattern is the READER'S, not a second
#: one: `scripts/which_tests_outlive_the_global_timeout_2026-10-18.py:170` owns
#: `_DURATION_ROW` and this must match it or the capture feeds nothing.
#:
#: WHY THIS EXISTS, FOUND 2026-12-08. The hook retains a durations table
#: (`>>> CDSFL durations retention`) and it WORKED -- the newest retained file is
#: `board_durations_20261206T142658Z.log`, header `guards=378 exit=0`, a
#: MONOLITHIC board emitting 1 table. When the chunked runner became the
#: default the retention went silently blind, because `summarise()` below keeps
#: ONLY the counted tail, so each chunk's table is discarded before it can reach
#: the board log the hook greps. Boards 4, 5 and 6 of 2026-12-07/08 retained
#: NOTHING.
#:
#: WHAT THAT COST: every decision about which guards the board should carry had
#: to be made on FILE COUNTS instead of SECONDS. The board is 382 files and half
#: its time is in about 48 of them, so counts are the wrong unit by a wide
#: margin.
_DURATION_ROW = re.compile(r"^\s*([\d.]+)s\s+(setup|call|teardown)\s+(\S+)\s*$")


def durations_path() -> pathlib.Path:
    """Where the per-guard table lands. Same directory as the failure log, and
    `CDSFL_CHUNK_LOGDIR` moves all 3 together -- a 4th convention would be a 4th
    thing to keep in step."""
    d = os.environ.get("CDSFL_CHUNK_LOGDIR") or tempfile.gettempdir()
    return pathlib.Path(d) / ("board_durations_"
                              + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
                              + ".log")


def summarise(out: str) -> str:
    tail = [l for l in out.splitlines() if TOKEN.search(l) and " in " in l]
    return tail[-1] if tail else "(no summary -- ABORTED)"


def main() -> int:
    #: `START` is reassigned below when an `auto` resume is shown unrecordable
    #: before any chunk runs. The `global` is the pattern `faillog()` already
    #: uses in this module; the alternative was threading an effective start
    #: through the 4 later sites that read it.
    global START
    if not shutil.which("vm_stat"):
        print("REFUSING: vm_stat absent, so the ceiling cannot be derived.", file=sys.stderr)
        return 2

    head = headroom_mib()
    #: ★ HIS QUOTA IS NOW WIRED, AND IT WAS NOT UNTIL A FREE PANEL SAID SO.
    #: `founder_quota_ceiling` and `chunk_size_for_peak` were defined, tested,
    #: and reached by NO CALLER: this line read `cap = RSS_FRACTION * head` while
    #: the entry and the advisory assessment both claimed the quota was wired
    #: into the runner. That is the additive standard's symmetric form -- an
    #: addition nothing reaches -- which this project has confirmed 11 times,
    #: and it was committed in the same batch that cited the standard. Found by
    #: the `fable` seat in round `cy_and_gates_2026-12-01` (D3) and confirmed by
    #: grep showing both names only at their definitions and in the test.
    #:
    #: THE STRICTER OF THE 2 BINDS, and that ordering is measured rather than
    #: chosen: the same seat showed the quota used ALONE would RAISE the cap
    #: (1830.9 against 1356.6 MiB at 2261 MiB of headroom), because the 2 cross
    #: at headroom = 430.1 / 0.4 = 1075.25 MiB and the fraction is tighter above
    #: it. So `min` keeps the existing protection and adds his only where his is
    #: tighter -- nothing is loosened, which is what `additive-standard` requires.
    _quota_cap = founder_quota_ceiling(head)
    cap = min(RSS_FRACTION * head, _quota_cap)
    _cap_source = ("his quota (headroom - reserve)" if _quota_cap < RSS_FRACTION * head
                   else f"the {RSS_FRACTION} fraction")
    print(f"CEILING {cap:.1f} MiB, set by {_cap_source}; "
          f"fraction would give {RSS_FRACTION * head:.1f}, "
          f"his quota {_quota_cap:.1f} (reserve {FOUNDER_RESERVE_MIB:.1f} MiB "
          f"for browsing and video)", flush=True)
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
    #: ★ PLACED AFTER THE WHOLE if/else, AND MY FIRST 2 PLACEMENTS WERE BOTH
    #: WRONG. Sited BEFORE the file-list block it MASKED the file-list errors,
    #: so a missing CDSFL_CHUNK_FILES reported "this would sweep" instead of
    #: its own reason. Moved to sit between the `if _listfile:` body and its
    #: `else:`, it was far worse: the `else` then bound to THIS `if`, so every
    #: run that passed the sweep check fell through and OVERWROTE the file list
    #: with the full-suite glob. The run printed `FILE SET: 1 path(s)` and then
    #: `1005 files in 1005 chunks` in the next line -- a declaration and a
    #: behaviour that disagreed, in the seam whose whole purpose is to stop a
    #: board run being reported as a suite run. A FOLLOW failure: I moved a
    #: block into the middle of an if/else without reading the structure.
    #: Sited here, after `files` is final, it can mask nothing and bind nothing.
    #: (the earlier note, kept because the first placement was wrong too) Sited
    #: before it, this refusal MASKED the file-list errors: a missing
    #: CDSFL_CHUNK_FILES or a list naming an absent path reported "this would
    #: sweep" instead of its own reason, and 2 guards in
    #: bench/tests/test_the_board_and_suite_are_chunked_2026-11-30.py went red
    #: for exactly that -- a right refusal with a false reason, which this
    #: project records as `a fail-safe must not be recorded as a fact`.
    #: ★ THE RUNNER IS NOW AUTHORITATIVE, AND THE GATE IS ONLY AN EARLY WARNING.
    #: `~/.claude/hooks/chunk_the_board.py` refuses an unpaused launch, but a
    #: free panel measured that gate MISSING 17 of 30 adversarial launch forms,
    #: Wilson [0.392, 0.726] -- `python3 -X dev <runner>`, `./scripts/<runner>`,
    #: `uv run`, `pypy3`, `python3 < <runner>`, a quoted "0", the flag attached
    #: to a different command, `--only` inside a trailing comment, and
    #: `CDSFL_CHUNK_START=1` which is the DEFAULT and scopes nothing. The same
    #: round measured that with this check in place **0 of 30 sweeps actually
    #: proceed**, because no parser of shell text can resolve forms like
    #: `$PY <runner>` or `xargs python3` and it should not have to.
    #: So the decision moved to where the facts are: the process that is about
    #: to do the sweeping. Round `cy_and_gates_2026-12-01`, seat `fable`, D1.
    #:
    #: HIS INSTRUCTION, 2026-12-01, asked 4 times before it was mechanised:
    #: "when an issue is detected, pause at that chunk, repair the issue, and
    #:  then resume from that chunk".
    #: ★ A FALSY-LOOKING VALUE MUST BE FALSY HERE TOO. This read
    #: `bool(os.environ.get("CDSFL_SWEEP_OK", "").strip())` until 2026-12-06,
    #: so `=0`, `=false` and `=no` each AUTHORISED an unpaused sweep -- the
    #: class already repaired in CDSFL_CHUNK_STOP_ON_FAIL above, left in its
    #: sibling. Ticket frx:9bd1603ededd. It is now the same expression over the
    #: same tuple, so the 2 flags cannot disagree about what "off" means.
    _deliberate_sweep = deliberate_sweep()
    #: ★ `CDSFL_CHUNK_START` IS NOT A SCOPE, IT IS A SWEEP FROM N, and treating
    #: it as an exemption was a hole BOTH free seats would have walked through.
    #: `cc2` found it: START runs from N to the LAST chunk, so a resume exempted
    #: on that basis never pauses at the next failure -- and the runner's own
    #: pause message told the reader to resume with a BARE `CDSFL_CHUNK_START=`,
    #: so the advice created the very unpaused sweep this check exists to stop.
    #: Round `cy_and_gates_2026-12-01`, seat cc2, CLAIM 1.
    #: ONLY `CDSFL_CHUNK_ONLY` exempts, because it runs exactly the chunks named
    #: and cannot continue past them.
    _scoped = bool(_ONLY)
    if not (_STOP_ON_FAIL or _deliberate_sweep or _scoped):
        print("REFUSING TO START: this would sweep every chunk recording "
              "failures instead of PAUSING at the first one.\n"
              "  A sweep that continues past a failure can measure every later "
              "chunk against a tree the failure has already corrupted: on "
              "2026-12-01 a mutation harness patched bench/ticket_store.py in "
              "place and died before restoring it, so 13 chunks -- 0.373486 of "
              "all chunk time -- were measured against INJECTED CODE.\n"
              "  Total compute is IDENTICAL either way (SymPy: C*(R + 84) for "
              "both protocols), so this is about CORRECTNESS, not speed.\n\n"
              "  DO THIS:        CDSFL_CHUNK_STOP_ON_FAIL=1 python3 "
              + str(pathlib.Path(__file__).name) + "\n"
              "  RE-CHECK 1:     CDSFL_CHUNK_STOP_ON_FAIL=1 CDSFL_CHUNK_ONLY=<n> ...\n"
              "  RESUME:         CDSFL_CHUNK_STOP_ON_FAIL=1 CDSFL_CHUNK_START=<n> ...\n"
              "  DELIBERATE SWEEP, if you truly want one:\n"
              "                  CDSFL_SWEEP_OK=1 ...", file=sys.stderr)
        return 2
    if _LIMIT:
        files = files[:_LIMIT]
    chunks = [files[i:i + CHUNK] for i in range(0, len(files), CHUNK)]
    #: ★ WHICH FILES THIS RUN SPEAKS FOR. Coverage of chunk 7 of a 169-chunk
    #: suite says nothing about chunk 7 of a 48-chunk board, and without this
    #: identity the 2 populations would stitch into one another.
    _POP = population_digest(files)

    #: ★ DECIDE THE RESUME BEFORE SPENDING THE SWEEP, 2026-12-08. See
    #: `resume_is_recordable` for the board that paid 1.87 h to find this out.
    #: It runs HERE and not in the `auto` block at import, because only here is
    #: the population AUTHORITATIVE: the `auto` block reads `CDSFL_CHUNK_FILES`
    #: to translate a chunk index, while `files` above has been through the
    #: existence checks, the sweep refusal and `_LIMIT`. Deriving the digest
    #: against a different population than the chunks are cut from is exactly
    #: the mismatch `population_digest` exists to make impossible.
    #: `_ONLY` IS EXCLUDED DELIBERATELY. With named chunks the run is already
    #: declared partial and the operator chose the selection, and the 2 controls
    #: compose badly: `CDSFL_CHUNK_ONLY=3` under an `auto` of 10 currently runs
    #: NOTHING, because `elif i < START` skips chunk 3. Lowering START would
    #: quietly start running it. That is arguably an improvement and it is NOT
    #: this fix, so the selection path is left exactly as it was.
    if _START_WAS_AUTO and START > 1 and not _ONLY:
        _dig = current_digest()
        if _dig is None:
            print("[cy] resume DISCARDED -> chunk 1: the source digest cannot "
                  "be determined, so no banked outcome can be matched to this "
                  "tree.", file=sys.stderr)
            START = 1
        else:
            _miss, _unk, _ = coverage_missing(
                n_chunks=len(chunks), chunk_size=CHUNK, population=_POP,
                digest=_dig)
            _ok, _rwhy = resume_is_recordable(start=START, missing=_miss,
                                              unknown=_unk)
            if not _ok:
                print("[cy] resume DISCARDED -> chunk 1: " + _rwhy,
                      file=sys.stderr)
                START = 1

    totals: dict[str, int] = {}
    dur_rows: list[str] = []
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
            #: ★ CAPTURE THE PER-GUARD DURATIONS on the SAME seam the failure
            #: names use, and for the same reason: `summarise()` keeps only the
            #: counted tail, so anything not lifted here is lost when the chunk's
            #: output is dropped. See `_DURATION_ROW` for what regressed.
            for _dl in res["out"].splitlines():
                if _DURATION_ROW.match(_dl):
                    dur_rows.append(_dl.rstrip())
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
            #: ★ THE RED COUNT IS DERIVED BEFORE THE ABORT TEST, because the
            #: exit code can only be judged against what the summary claims.
            _red_here = sum(
                int(m.group(1).replace(",", "")) for m in TOKEN.finditer(summary)
                if m.group(2) in ("failed", "error", "errors"))
            #: ★ `"Timeout" in res["out"]` WAS REMOVED HERE, 2026-12-06, AND IT
            #: WAS BLOCKING A FULL-SUITE RECORD. Ticket pf:5e6e39696353.
            #:
            #: IT WAS UNREACHABLE FOR ITS OWN PURPOSE. A genuine wall-clock
            #: timeout is handled by `res["timed_out"]` at the TOP of
            #: `attempt()`, which extends `hung` and RETURNS before this test is
            #: ever evaluated. So the substring could only ever fire on a TEST's
            #: output containing the word -- pure false-positive surface.
            #:
            #: AND IT FIRED FOR REAL, which is how it was found rather than
            #: argued. Chunk 35 of the 2026-12-06 sweep ran cleanly to
            #: `rc=1  1 failed, 117 passed, 4 skipped in 77.26s` -- a parseable
            #: summary and a perfectly KNOWN outcome -- and was marked UNKNOWN
            #: because the FAILING test's own traceback carried 3 occurrences of
            #: `subprocess.TimeoutExpired`. A chunk marked unknown on every run
            #: can never be covered, so the suite could never be recorded no
            #: matter how often it was swept. That is the over-refusal failure
            #: seat `fable` predicted in the joint round, observed.
            #:
            #: REMOVAL UNDER `additive-standard`: the named property is that a
            #: chunk with a KNOWN outcome is never marked unknown, and the
            #: replacement -- `res["timed_out"]`, which already existed and
            #: already returns early -- dominates on it, because it reports the
            #: runner's own decision instead of guessing from a test's prose.
            if ("(no summary" in summary
                    or chunk_outcome_is_unknown(res["rc"], _red_here)
                    or session_ended_early(res["out"])):
                aborted.append(idx)
            for m in TOKEN.finditer(summary):
                totals[m.group(2)] = totals.get(m.group(2), 0) + int(m.group(1).replace(",", ""))
            emit(f"chunk {idx:3d}/{len(chunks)}{'.' * depth}  {el:7.1f}s  "
                 f"peak {res['peak_mib']:7.1f} MiB  watched {res['watched_max_mib']:7.1f} MiB  "
                 f"rc={res['rc']}  {summary}")
            #: ★ THE POST-HOC PEAK IS NOW REPORTED AGAINST THE CEILING, AND
            #: `chunk_size_for_peak` FINALLY HAS A CALLER. On 2026-12-01 three
            #: chunks crossed the ceiling with NONE flagged -- peaks of 1536.0,
            #: 1500.6 and 1231.5 MiB against 1231.1 -- because the live check
            #: compares a SAMPLED rss while `peak` comes from /usr/bin/time -l
            #: and exists only after the process exits. 1 of 4 crossings was
            #: detected, and only because the sampler happened to catch it.
            #:
            #: IT REPORTS RATHER THAN RE-CHUNKS, deliberately. The chunk list is
            #: computed before the loop, so shrinking mid-sweep would restructure
            #: a running measurement. A free panel also showed the rule UNDER-
            #: shrinks under an affine peak law and can need up to 3 breaches to
            #: settle, so silently re-chunking would hide that. Reporting makes
            #: the breach and the remedy visible, which is the gap that mattered.
            if res["peak_mib"] > cap:
                _smaller = chunk_size_for_peak(len(ch), res["peak_mib"], cap)
                emit(f"  ★ PEAK {res['peak_mib']:.1f} MiB EXCEEDED THE CEILING "
                     f"{cap:.1f} MiB by {res['peak_mib'] - cap:.1f} MiB. "
                     f"The live check reads a SAMPLED rss "
                     f"({res['watched_max_mib']:.1f} MiB here) and cannot see "
                     f"this. For a run of this shape use CDSFL_CHUNK={_smaller} "
                     f"instead of {len(ch)}.")

        #: ★ STAMP THE RUN MARKER HERE, NOT ON THE FIRST FAILURE. Added
        #: 2026-12-05 after P-passing the resume work against itself.
        #: `faillog()` opens lazily and writes the marker on first open, and
        #: it was only ever called when a chunk FAILED. Composed with the
        #: reader's last-marker scoping (added the same day to kill the
        #: cumulative-log defect) that is wrong in the UNSAFE direction: a
        #: run that passes cleanly appends NOTHING, so the previously PAUSED
        #: run's marker stays the last one and its failing chunk stays the
        #: answer. Measured on a temporary log: with a stale marker at chunk
        #: 9 and a fresh break at chunk 3, `CDSFL_CHUNK_START=auto` answered
        #: 9 and SKIPPED chunks 1 through 8, so the chunk-3 break was never
        #: executed. A resume that silently covers less than it reports is
        #: worse than no resume. Ticket pf:758fcc2d7daf, the chunked run
        #: marker stamped on first failure rather than at run start.
        #:
        #: PLACEMENT IS LOAD-BEARING, 3 WAYS.
        #: 1. AFTER every refusal above (the last returns at the sweep
        #:    guard), because a run that never sweeps must not clear a
        #:    genuine pending resume point by stamping an empty run.
        #: 2. AFTER `CDSFL_CHUNK_START=auto` has resolved, which it does at
        #:    module import, so the resolver still reads the PREVIOUS run's
        #:    marker and rows and answers the paused chunk.
        #: 3. NOT at import time. `test_cy_is_mechanical_2026-12-01.py`
        #:    imports this module for CY_FALSY; an import-time stamp would
        #:    make a guard write to the log it guards. Verified 2026-12-05:
        #:    of the 6 guards naming this producer, 0 exec it, 0 call main()
        #:    and 0 run it as a subprocess, so main() is unreachable from a
        #:    guard and this line cannot fire during a board.
        faillog()
        _stopped_at = None
        #: ★ CHUNKS THIS LEG RAN, counted at the TOP LEVEL. `len(peaks)` was
        #: used for this and is inflated by bisection -- `attempt()` recurses
        #: and appends a peak per sub-call -- so a leg that bisected 1 chunk
        #: reported having run more chunks than it did. CONFIRMED by the
        #: 2026-12-06 adversarial pass.
        _legs_ran = 0
        for i, ch in enumerate(chunks, 1):
            if _ONLY:
                if i not in _ONLY:
                    continue
            elif i < START:
                continue
            _before = (totals.get("failed", 0) + totals.get("error", 0)
                       + totals.get("errors", 0) + len(aborted))
            #: ★ SNAPSHOT THE UNKNOWN LISTS TOO. `aborted`, `hung` and
            #: `membound` are CUMULATIVE across the whole leg, so a length
            #: comparison is the only way to attribute an unknown outcome to
            #: THIS chunk. Testing truthiness instead would mark every chunk
            #: after the first abort as unknown -- under-reporting coverage,
            #: which is the safe direction but would make a stitch unreachable.
            _snap = (len(aborted), len(hung), len(membound))
            _counts_before = dict(totals)
            #: ★ THE DIGEST IS SAMPLED BEFORE **AND** AFTER THE CHUNK, and
            #: sampling only afterwards was a CONFIRMED false green found
            #: independently by 3 of the 5 lenses of the 2026-12-06 adversarial
            #: pass. An edit landing WHILE a chunk's tests were executing was
            #: stamped with the POST-edit digest, so the row agreed with every
            #: later chunk and the straddling chunk's own outcome -- measured
            #: partly against one tree and partly against another -- read as
            #: consistent. A chunk that straddles an edit has an outcome
            #: attributable to NEITHER state, which is exactly what `unknown`
            #: means.
            _dig_before = current_digest()
            _t_chunk = time.time()
            attempt(i, ch, 0)
            _el_chunk = time.time() - _t_chunk
            _dig_after = current_digest()
            _straddled = (_dig_after is None or _dig_before is None
                          or _dig_before != _dig_after)
            _legs_ran += 1
            _after = (totals.get("failed", 0) + totals.get("error", 0)
                      + totals.get("errors", 0) + len(aborted))
            #: ★ THE COVERAGE ROW. Written for a chunk that FINISHED, pass or
            #: fail -- `a FAILURE IS NOT PARTIAL`, because a failed test is a
            #: KNOWN outcome and belongs in the record as red. Only an aborted,
            #: hung or memory-bound chunk carries `unknown`.
            #:
            #: ★ THE DIGEST IS TAKEN PER CHUNK, NOT ONCE PER RUN, and that is
            #: the whole safety property. Taken once at the start, an edit made
            #: while the sweep ran would be invisible and the stitch would
            #: silently span 2 trees. Taken here, the rows DISAGREE and
            #: completeness fails -- which is entry B217 and the recorded lesson
            #: `never edit the tree while a board runs`, enforced rather than
            #: merely stated.
            append_coverage(
                index=i, n_chunks=len(chunks), chunk_size=CHUNK,
                population=_POP, digest=_dig_after or "SOURCE-STATE-UNKNOWN",
                unknown=unknown_outcome(
                    _snap, (len(aborted), len(hung), len(membound)))
                or _straddled,
                files=ch, elapsed=_el_chunk,
                counts={k: v - _counts_before.get(k, 0)
                        for k, v in totals.items()
                        if v - _counts_before.get(k, 0) > 0})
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
                     f"CDSFL_CHUNK_STOP_ON_FAIL=1 CDSFL_CHUNK_ONLY={i}, or "
                     f"resume the rest with CDSFL_CHUNK_STOP_ON_FAIL=1 "
                     f"CDSFL_CHUNK_START={i}.")
                #: ★ BOTH COMMANDS CARRY THE FLAG, and this message used to omit
                #: it: it advised a BARE `CDSFL_CHUNK_START={i}`, which runs from
                #: i to the LAST chunk without pausing. So the advice recreated
                #: the unpaused sweep it was printed to end. Found by the `cc2`
                #: seat, round cy_and_gates_2026-12-01, CLAIM 1.
                emit("  DO NOT re-run every chunk to re-check 1 fix: the gate "
                     "refuses 82 of 150 determinate recorded boards, so a full "
                     "re-board costs 2499.817568 s on average.")
                break

        total_el = time.time() - t0
        red = red_of(totals)
        parts = ", ".join(f"{v} {k}" for k, v in sorted(totals.items()))
        emit("")
        #: ★ WRITE THE PER-GUARD TABLE. Header matches the hook's retention
        #: block so a reader cannot tell the 2 producers apart, and the rows are
        #: sorted descending because the question asked of this file is always
        #: "what is expensive".
        if dur_rows:
            _dp = durations_path()
            try:
                _dp.parent.mkdir(parents=True, exist_ok=True)
                _sorted = sorted(
                    dur_rows,
                    key=lambda r: -float(_DURATION_ROW.match(r).group(1)))
                _dp.write_text(
                    f"# board {_dp.stem.replace('board_durations_', '')} "
                    f"guards={len(files)} exit=chunked\n"
                    + "============================= slowest "
                    + f"{len(_sorted)} durations "
                    + "=============================\n"
                    + "\n".join(_sorted) + "\n", encoding="utf-8")
                emit(f"per-guard durations: {len(_sorted)} row(s) -> {_dp}")
            except OSError as _e:
                #: NEVER FATAL. This is a measurement, not a verdict; a
                #: read-only log directory must not refuse a green board.
                emit(f"per-guard durations: NOT written ({_e})")
        else:
            emit("per-guard durations: 0 rows captured -- was PYTEST_ADDOPTS "
                 "given a --durations option?")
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
        #: ★★★ COVERAGE DECIDES, NOT THE INVOCATION'S SHAPE -- HIS ORDER OF
        #: 2026-12-06. This condition read
        #: `partial=bool(_ONLY) or START > 1 or bool(_LIMIT) or _unknown
        #:  or _stopped_at is not None`,
        #: and the first 2 terms and the last ask WAS THE INVOCATION NARROWED
        #: rather than WAS COVERAGE INCOMPLETE. His words: "No we don't resume
        #: from chunk 1. That is clearly nonsensical! It defeats the purpose of
        #: chunking to begin with, which is that we shouldn't have to keep
        #: resuming the full board, or the suite from the start after every
        #: failed chunk."
        #:
        #: `_ONLY`, `START` and `_stopped_at` ARE GONE from the condition. A
        #: selection, a resume and a pause are now answered by the LEDGER: if
        #: every chunk of this population has a known outcome at this one source
        #: state, the stitched result is what a single monolithic run would have
        #: produced, and `suite_record.py`'s own comment already said chunking
        #: was never unsound -- only mis-provenanced.
        #:
        #: ★ `_LIMIT` STILL FORCES PARTIAL ON ITS OWN, AND IT IS THE ONE TERM
        #: THAT SURVIVES. It truncates the population while the declaration
        #: still claims the full-suite glob, so a `CDSFL_CHUNK_LIMIT=2` run
        #: achieves complete coverage OF ITS 2 CHUNKS and would otherwise
        #: declare itself a green full suite -- the same false green this whole
        #: mechanism exists to stop, now reachable through the new route that
        #: makes stitching possible. Coverage completeness answers "did every
        #: chunk run"; it cannot answer "is this population the suite".
        #:
        #: `_unknown` is no longer needed here and is kept out deliberately: an
        #: aborted, hung or memory-bound chunk writes its row with `unknown`
        #: set, so the gap reports it BY INDEX rather than as a whole-run flag.
        #: It is still passed to `aggregate_lines` for the fallback reason text.
        _digest = current_digest()
        #: ★ AN UNKNOWN SOURCE STATE REFUSES. It must not be allowed to agree
        #: with a known one, and the first version let it: `_git` discarded
        #: git's exit code, so a failed call collapsed the digest to a fixed
        #: constant that every tree on every machine shares.
        _nodigest = ("" if _digest is not None else
                     "the source state could not be determined, because git "
                     "did not answer. An unknown tree must never agree with a "
                     "known one, so this sweep cannot be stitched with any "
                     "other and cannot be recorded.")
        _gap = ("" if _digest is None else
                coverage_gap(n_chunks=len(chunks), chunk_size=CHUNK,
                             population=_POP, digest=_digest))
        #: ★ 2 DIFFERENT REASONS TO BE PARTIAL, AND THEY MUST NOT BORROW EACH
        #: OTHER'S WORDS. Found by P-PASSING THIS VERY FIX on 2026-12-06: with
        #: `CDSFL_CHUNK_LIMIT=2` the run printed "COVERAGE INCOMPLETE at source
        #: digest ...:" followed by NOTHING, because coverage over the truncated
        #: population genuinely WAS complete -- it is the POPULATION that is
        #: short, not the coverage. A right refusal carrying a false reason is
        #: the shape this project records as `a fail-safe must not be recorded
        #: as a fact`, and the fallback text then told the reader "part of the
        #: chunk range was selected or resumed", which is the sentence his order
        #: of 2026-12-06 exists to delete.
        _trunc = (f"CDSFL_CHUNK_LIMIT={_LIMIT} truncated the population to "
                  f"{len(files)} file(s) in {len(chunks)} chunk(s). Coverage of "
                  f"THOSE chunks is complete, but they are not the suite, so "
                  f"this result may not be recorded as one."
                  if _LIMIT else "")
        _why = _nodigest or _gap or _trunc
        _partial = bool(_why)
        _parts, _el, _covered = parts, total_el, 0
        if not _partial:
            #: ★ THE DECLARED COUNTS AND DURATION BECOME THE STITCHED ONES.
            #: Without this a final leg of 2 chunks would emit its own
            #: pytest-shaped tail and `record()` would stamp about 200 tests as
            #: a green full suite -- which is the 2026-11-30 defect verbatim,
            #: re-opened by the fix for it. Measured then: 48 passed of about
            #: 18,400 recorded as GREEN.
            _st, _covered, _st_el = stitched_counts(
                n_chunks=len(chunks), chunk_size=CHUNK,
                population=_POP, digest=_digest)
            #: ★ A COMPLETE DECLARATION *REQUIRES* THE STITCHED TOTALS, and the
            #: first version fell back to this leg's own counts whenever
            #: `stitched_counts` returned nothing. That silently emitted a
            #: 2-chunk leg's tail as the whole suite -- the 2026-11-30 false
            #: green, re-opened by the fix for it, and CONFIRMED by 2 of the 5
            #: lenses of the 2026-12-06 adversarial pass. `coverage_gap` and
            #: `stitched_counts` are 2 SEPARATE reads of the ledger: if they
            #: disagree about what is covered, the safe answer is PARTIAL, not
            #: whichever read happens to be optimistic.
            if not _st or _covered != len(chunks):
                _why = (f"the gap reported complete, but the stitched read "
                        f"matched {_covered} of {len(chunks)} chunk(s) and "
                        f"{'no' if not _st else 'partial'} counts at source "
                        f"digest {_digest}. The 2 ledger reads disagree, so "
                        f"this result is not recordable.")
                _partial = True
            else:
                _parts = ", ".join(f"{v} {k}" for k, v in sorted(_st.items()))
                _el = _st_el
                #: ★ THE EXIT CODE FOLLOWS THE TAIL IT PRINTS. The 2 lines
                #: above make the declared counts the STITCHED ones; without
                #: this line the exit code stayed this leg's, so the board
                #: printed `1 failed` and exited 0.
                red = red_for_exit(red, _st)
        if not _partial:
            emit(f"COVERAGE COMPLETE: {_covered} of {len(chunks)} chunk(s) have "
                 f"a known outcome at source digest {_digest}"
                 + (f" (this leg ran {_legs_ran})"
                    if _covered != _legs_ran else ""))
        else:
            emit(f"NOT RECORDABLE at source digest {_digest}: {_why}")
        emit("")
        for _line in aggregate_lines(_parts, _el, _legs_ran,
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
                                     partial=_partial,
                                     only=_ONLY, start=START,
                                     unknown=_unknown, why=_why,
                                     covered=_covered):
            emit(_line)
    print(f"log: {OUT}")
    return run_exit_code(red=red, aborted=aborted, membound=membound,
                         hung=hung, partial=_partial)


if __name__ == "__main__":
    answer_help(__doc__, __file__, takes_no_arguments=True)
    raise SystemExit(main())
