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
import json, os, pathlib, re, shlex, shutil, signal, subprocess, sys, tempfile, time, uuid

#: ★ --help MUST BE ANSWERED, NOT RUN. Added 2026-11-29 after the founder
#: caught `chunked_suite_v2.py --help` LAUNCHING A REAL RUN FROM CHUNK 1,
#: because a script with no parser reaches main() on any argument. The
#: project already solved this: `scripts/_cli_help.answer_help` returns
#: silently on an EMPTY argv, so a plain run is unchanged, and exits 2 on an
#: unrecognised argument rather than ignoring it. Its own docstring names the
#: rule: "a script that accepts `--fix-timestamps` and does nothing with it
#: is the 118-day no-op again".
#: ★ THE FOLDER IS THIS FILE'S OWN, 2026-12-23. Both this line and `REPO` below named
#: 1 machine's absolute path, so nobody else could run the board at all, and a board
#: started in a copy or a clone tested the original instead of itself.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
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

REPO = pathlib.Path(__file__).resolve().parents[1]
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
#: ★ THE NAME SAYS SUITE AND THE FILE SERVES BOTH POPULATIONS -- noted
#: 2026-12-09. `scripts/chunked_board_2026-11-30.py` delegates here, so a
#: 373-file BOARD run writes this same log; its first line read
#: "CHUNKED SUITE RUN v2 -- 373 files", which is the board/suite conflation
#: his ruling of that day forbids. The BANNER no longer claims a population
#: it cannot know. The FILENAME is left alone deliberately: it is pinned by
#: `test_a_partial_suite_cannot_be_recorded_2026-11-30.py:1474` and shared by
#: both runners, so renaming it is a 3-site change with readers to repoint
#: ★ AND THE BANNER IS A SENTINEL, NOT JUST A LABEL -- learned 2026-12-09 the
#: hard way. `test_the_chunked_runner_is_reached_2026-11-30.py` asserts it is
#: ABSENT from `--help` and from an unrecognised flag, guarding the defect
#: where `--help` launched a run from chunk 1. Changing the banner here made
#: both assertions match NOTHING, so they passed VACUOUSLY and the test suite
#: stayed green. Running the tests did not catch it; asking who DEPENDS on the
#: string did. CHANGE THE 2 TOGETHER.
#: rather than a 1-word correction. Tracked as pf:92ad7efe2f5d, A BOARD RUN
#: WRITES A LOG NAMED FOR THE SUITE.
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
#: ★ CHOSEN OR DERIVED. An explicit `CDSFL_CHUNK_START=<n>` is the operator's own
#: decision and runs exactly `n` to the end. `auto` is settled in `main`, by
#: `chunks_to_run`, once the list of files is known. Until 2026-12-23 it was
#: settled here, at import, before the results of earlier legs could be read.
_START_WAS_AUTO = (_START_RAW == "auto")
START = 1 if _START_WAS_AUTO else int(_START_RAW)      # 1-based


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


#: ★ THE CEILING HAS A FLOOR THAT DOES NOT MOVE, 2026-12-10. `free + inactive`
#: is a snapshot of pages the OS has not YET reclaimed: sampled every 2 s for
#: 90 s on the founder's machine it ranged 1136.4 to 1853.5 MiB, a factor of
#: 1.631, so a ceiling derived from it alone is a different number each pass
#: and pass 12 refused a commit with 0 test failures. A kill cannot LOWER a
#: lone file's demand -- the file must still run for the commit to land -- so
#: below the demand of known-healthy work the ceiling protects nobody.
#: THE FLOOR is 2.0 x 1037.5 MiB, the summed `ri_phys_footprint` this seat
#: measured on the heaviest known gate file
#: (`test_the_two_decision_surfaces_cannot_diverge_2026-11-01.py`, 5 processes,
#: 17 passed). The snapshot can now only RAISE the ceiling above the floor.
#: HIS NEED IS STILL PROTECTED, on a base that is stable: `main` refuses to
#: start unless floor + FOUNDER_RESERVE_MIB + wired fits in hw.memsize.
MEASURED_HEAVIEST_GROUP_FOOTPRINT_MIB = 1037.5
#: ★ THE ENVIRONMENT MAY LOWER THIS FLOOR AND MAY NEVER RAISE IT — 2026-12-11,
#: on `cc2`'s finding in the blind round `batch_the_25_and_the_gate_2026-12-11_blind`,
#: REPRODUCED before adoption: `CDSFL_GATE_CEILING_FLOOR=5500.0` set the floor
#: to 5500.0, and since `gate_ceiling` takes `max(derived, floor)` a RAISED
#: floor overrides his memory quota harder, not less.
#:
#: ★★★ AND I HAD THE DIRECTION BACKWARDS WHEN I RAISED THIS WITH HIM.
#: `qs:9f8b48e0a31f` as first filed said the risk was that an environment
#: variable could LOWER a figure whose whole purpose is not to fall. BOTH free
#: seats corrected it independently: LOWERING is the SAFE direction, because the
#: floor falls back toward the DERIVED ceiling, which is stricter on his quota.
#: RAISING is what bypasses his reserve. The clamp below is therefore the half
#: that is mine -- it only ever tightens -- and it is a `min`, not a `max`.
#:
#: WHAT IS STILL HIS, AND IS NOT DECIDED HERE: whether a 2075.0 MiB floor may
#: override `founder_quota_ceiling` AT ALL. `fable` declined to write that fix
#: and was right to: it is his own stated constraint and nobody else may pick
#: it. Its own guard is near-vacuous, which is the measurement he needs --
#: `floor_fits_machine` compares against TOTAL RAM, so at hw 8192.0 and reserve
#: 430.1 it refuses only when wired pages exceed 5686.9 MiB, and across the
#: whole measured headroom range the floor ALONE exceeds available headroom. So
#: the comment below claiming HIS NEED IS STILL PROTECTED is FALSE by this
#: module's own numbers, and it is left standing with this correction beside it
#: rather than quietly deleted.
#: HIS AUTHORISED FLOOR, 2026-12-10, APPLIED 2026-12-13 as fix list item 16.
#: His guidance, verbatim: *"you can set it at above the largest peak the board
#: would need (maybe 3GB), plus some sensible headroom in the event you might
#: need it. You can test this when we get to that fix."*
#:
#: WHY 4096.0 AND NOT HIS 3072.0 FLOOR. 4096.0 clears all 3 bars at once, each
#: computed rather than asserted: his own 3 GB minimum; the largest peak in 80
#: board logs, 1846.8 MiB, at 2.2179x it; and the project's own 2.0x rule
#: applied to that record maximum, 3693.6 MiB. It was tested at this item rather
#: than asserted at the one that proposed it, which is what he asked for.
#:
#: MEASURED LIVE ON HIS MACHINE, 2026-12-13: hw 8192.0 MiB, wired 1940.0 MiB,
#: so 4096.0 + 430.1 + 1940.0 = 6466.1 <= 8192.0 and `floor_fits_machine`
#: returns True with 1725.9 MiB of slack beyond his 430.1 MiB reserve -- 4.01x
#: the most he has ever been measured to need. The refusal threshold is wired
#: pages above 3665.9 MiB, against 1940.0 measured.
#:
#: ★ THE TRAP, STATED SO IT IS NOT RE-DISCOVERED: his reserve must STAY at
#: 430.1 MiB. Raising BOTH to 4096.0 gives 4096.0 + 4096.0 + 1940.0 = 10132.0 >
#: 8192.0 and `main` REFUSES TO START. "4 GiB each" means 4 GiB for the work and
#: the remainder for him, never 2 reservations of 4 GiB.
FOUNDER_AUTHORISED_FLOOR_MIB = 4096.0

#: ★ THE 2.0x DERIVATION IS KEPT RATHER THAN REPLACED, which `additive-standard`
#: requires: a removal needs a committed measurement showing the replacement
#: dominates, and while 4096.0 does dominate TODAY (2075.0 clears the record
#: peak by 1.1236x against 2.2179x), the derived rule must still be able to
#: RAISE the floor if the measured footprint ever grows past 2048.0 MiB. So the
#: default is the MAXIMUM of the 2, and the environment clamp below is unchanged
#: and still a `min`: the environment may LOWER this floor and may never raise
#: it, because a raised floor overrides his memory quota harder, not less.
_DEFAULT_GATE_CEILING_FLOOR_MIB = max(
    2.0 * MEASURED_HEAVIEST_GROUP_FOOTPRINT_MIB, FOUNDER_AUTHORISED_FLOOR_MIB)

GATE_CEILING_FLOOR_MIB = min(
    float(os.environ.get("CDSFL_GATE_CEILING_FLOOR",
                         str(_DEFAULT_GATE_CEILING_FLOOR_MIB))),
    _DEFAULT_GATE_CEILING_FLOOR_MIB)


def gate_ceiling(derived_mib: float, floor_mib: float = None) -> float:
    """The ceiling the watchdog enforces: the derived one, never below the floor."""
    return max(derived_mib, GATE_CEILING_FLOOR_MIB if floor_mib is None else floor_mib)


def floor_fits_machine(hw_mib: float, wired_mib: float, floor_mib: float = None) -> bool:
    """True when the floor, his reserve and the kernel's wired pages fit in RAM."""
    f = GATE_CEILING_FLOOR_MIB if floor_mib is None else floor_mib
    return f + FOUNDER_RESERVE_MIB + wired_mib <= hw_mib


def machine_mib() -> tuple:
    """(hw.memsize, wired) in MiB. wired moved by a factor of 1.056 over the
    same 90 s in which free + inactive moved by 1.631."""
    hw = int(subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True,
                            text=True).stdout) / 1048576.0
    out = subprocess.run(["vm_stat"], capture_output=True, text=True).stdout
    psz = int(re.search(r"page size of (\d+) bytes", out).group(1))
    wired = int(re.search(r"Pages wired down:\s+(\d+)", out).group(1))
    return hw, wired * psz / 1048576.0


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
#: ★ `peak memory footprint` IS THE PARENT'S OWN HIGH-WATER AND IS BLIND TO
#: CHILDREN. Measured 2026-12-10 by
#: `scripts/which_peak_field_sees_the_children_2026-12-10.py`, 4 runs: a child
#: holding 600 MiB moved this field by -0.14, +0.06, +0.14 and +0.19 MiB, a
#: share of the child's allocation between -0.000234 and +0.000313. It matters
#: because 151 of 373 board files spawn subprocesses, 0.404826, Wilson
#: [0.356227, 0.455365], so on about 2 files in 5 the field that drives the
#: chunk shrink cannot see where the memory went.
PEAK  = re.compile(r"(\d+)\s+peak memory footprint")
#: ★ AND THE FIELD THAT DOES SEE THEM IS PRINTED IN THE SAME OUTPUT, UNUSED
#: UNTIL NOW. `/usr/bin/time` accumulates `RUSAGE_CHILDREN` over waited-for
#: descendants, so this moved by +197.3 to +490.3 MiB for the same 600 MiB
#: child across those runs. It UNDER-reads, variably -- 0.329 to 0.817 of the
#: allocation -- because the macOS compressor takes the child's pages out of
#: its resident set, so it is not a substitute for the footprint either.
#:
#: ★ AND NEITHER FIELD IS "THE PEAK", which the `fable` seat corrected on
#: 2026-12-11: max rss is a PER-PROCESS high-water accumulated over
#: waited-for children, so it over-counts clean mapped pages shared
#: between them and under-counts compressed ones. `max` of the 2 remains
#: admissible because the only consumer is ADVISORY -- a breach warning
#: and a suggested chunk size, never a kill -- but the result must be
#: called the DEMAND figure and not the peak.
#: NEITHER FIELD DOMINATES THE OTHER, which is what decides the repair. This
#: repository holds a committed case running the other way:
#: `scripts/which_of_his_routing_clauses_are_unbuilt_2026-11-10.py:118-119`
#: records footprint 7566.7 MiB against max rss 1992.6 MiB, a factor of 3.7974,
#: because the footprint counts compressed and swapped pages that a resident
#: set does not. So `max` of the 2 is taken: it is >= either, so the shrink can
#: only shrink MORE and the breach warning can only fire MORE OFTEN. It cannot
#: weaken the gate, which is what makes it admissible without a second
#: measurement under `additive-standard`.
MAXRSS = re.compile(r"(\d+)\s+maximum resident set size")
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
#: ★ AND THE DEFAULT IS `.cdsfl_tmp`, NOT THE WORKING DIRECTORY, where an earlier
#: version left an untracked file in the tree: git ignores `.cdsfl_tmp`. It was the
#: system temporary folder until 2026-12-23, and a restart empties that one, so a power
#: cut in a run of hours lost its place. The same folder as `suite_record.progress_dir`;
#: `CDSFL_CHUNK_LOGDIR` moves all of it.
FAILLOG_DIR = pathlib.Path(
    os.environ.get("CDSFL_CHUNK_LOGDIR") or REPO / ".cdsfl_tmp")
FAILLOG_PATH = FAILLOG_DIR / "suite_chunked_failures.log"
_FAILLOG = None


_STATE: dict = {}


def say_where(state: str = "", **more) -> None:
    """Write down where this run is, for the Stop hook `hooks/cy_monitor_gate.py`, which
    keeps the session from going idle until the run says `finished`.

    WHY, 2026-12-23. The runner exits when it pauses at a failing chunk, so the hook saw
    nothing running and let the session stop with the repair still to do: 2 of 2 tried.
    A killed run cannot say so itself, and is known by a state that is not `finished`
    under a process that is gone. With no `state` this only repeats the last one, at most
    once a minute, so a run that has stopped speaking can be told from a working one.
    Re-checking a chunk by number says nothing: the run it belongs to is still paused.
    """
    now = time.time()
    if _ONLY or not (state or _STATE) or (
            not state and now - _STATE["written_at"] < 60):
        return
    _STATE.update(more, state=state or _STATE["state"], written_at=now,
                  pid=os.getpid(), log=str(OUT))
    p = FAILLOG_DIR / "cy_run" / "cy_pulse.json"
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.with_suffix(".new").write_text(json.dumps(_STATE), encoding="utf-8")
        p.with_suffix(".new").replace(p)
    except OSError as exc:
        print(f"[cy] could not write down where this run is: {exc}", file=sys.stderr)


def same_run(how: str, listfile="") -> str:
    """The command for this same run again: its own list and chunk size, and `how`.

    The advice at a pause left both out until 2026-12-23, so copied from a board at 6
    files a chunk it started the full suite at the default size, where nothing is known
    to have passed.
    """
    keep = {k: v for k, v in os.environ.items() if k.startswith("CDSFL_CHUNK")
            and k not in ("CDSFL_CHUNK_ONLY", "CDSFL_CHUNK_START")}
    keep.update(CDSFL_CHUNK=CHUNK, CDSFL_CHUNK_STOP_ON_FAIL=1)
    if listfile:
        keep["CDSFL_CHUNK_FILES"] = listfile
    return " ".join([*(f"{k}={shlex.quote(str(v))}" for k, v in sorted(keep.items())),
                     how, "python3 scripts/chunked_suite_2026-11-30.py"])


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
                              chunks_to_run, coverage_gap,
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

    def chunks_to_run(*, start, n_chunks, **_kw):       # noqa: ARG001
        #: FAIL CLOSED LIKE ITS SIBLING: with no ledger reader nothing is known
        #: to have passed, so every chunk is run.
        start = start if 1 <= start <= n_chunks else 1
        return [*range(start, n_chunks + 1), *range(1, start)]

    def population_digest(_paths):
        return "unknown"

    class GitUnavailable(RuntimeError):
        pass

    def source_digest():
        raise GitUnavailable("suite_record could not be imported")

    def stitched_counts(**_kw):                         # noqa: ARG001
        return {}, 0, 0.0


def _in_order(nums) -> str:
    """`10-64, 1-9`: the running order as a reader would say it."""
    out: list = []
    for n in nums:
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in out)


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


def leave_board_record(files, *, partial: bool, red: int, unknown: bool,
                       passed: int, seconds: float) -> str:
    """Leave the BOARD's own record behind, and say in 1 line what was done.

    Before 2026-12-23 a green board left nothing a start check could read. This writes
    `bench/board_budget.BOARD_RECORD` and NEVER the suite's record; a full-suite run
    does not come here at all (his ruling of 2026-12-09: neither stands in for the
    other). A red or unfinished chunk writes a RED record at once, so an earlier green
    on the same files cannot outlive it. A clean leg that covered only part of the
    board says nothing either way and leaves the record alone.
    """
    if partial and not (red or unknown):
        return "board record: left as it was, because only part of the board ran"
    try:
        import importlib.util                                      # noqa: PLC0415
        spec = importlib.util.spec_from_file_location(
            "_board_budget_for_record", REPO / "bench" / "board_budget.py")
        bb = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bb)
        if set(bb.board_files()) - set(files):
            return "board record: none, because these files are not the whole board"
        bad = bool(red or unknown)
        bb.record_board(files, passed=passed, failed=red, exit_code=int(bad),
                        seconds=round(seconds, 2))
        return (f"board record: {'RED' if bad else 'GREEN'} over {len(files)} "
                f"file(s) -> {bb.BOARD_RECORD}")
    except Exception as exc:                                       # noqa: BLE001
        #: The record is evidence for a LATER decision. Failing to leave it must not
        #: change this run's own verdict, and a missing record refuses a start.
        return f"board record: NOT written ({type(exc).__name__}: {exc})"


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


#: ★ THE COMMITMENT INSTRUMENT, 2026-12-10 (`fable` seat, round
#: `batch_the_gate_is_the_blocker_2026-12-10`). Summed `ps rss` is wrong in BOTH
#: directions and that is measured against a CONSTRUCTED answer, not against a
#: third instrument: `scripts/memory_instrument_known_answer_2026-12-10.py` has
#: each child hold a known 120 MiB. For private anonymous memory, on a machine
#: at vm pressure level 2, summed rss reported 13.6 MiB per child (error
#: -114.5 MiB: the pages were compressed or swapped, and rss counts neither).
#: For ONE file mapped read-only by every child it reported 136.6 MiB per child
#: (error +128.6 MiB: a shared page is charged to every mapper). Summed
#: `ri_phys_footprint` read 130.4 and 7.9 against truths of 127.8 and 7.8.
#: So rss goes BLIND exactly when the machine is loaded, which is when the
#: watchdog is needed. `ri_phys_footprint` is the kernel ledger jetsam and
#: Activity Monitor's "Memory" column use: private dirty + compressed + swapped.
#: It is read through libproc, so it also removes 1 `ps` fork per poll, and `ps`
#: is setuid and refused inside a sandbox, where the rss watchdog reads 0.0.
_RUSAGE_INFO_V4 = 4
_RI_PHYS_FOOTPRINT_WORD = 2 + 7   # 16-byte ri_uuid, then the 8th uint64
#: ★ THE KERNEL HIGH-WATER, fix-list item 19, added 2026-12-15. Word 30 of
#: rusage_info_v4 is `ri_lifetime_max_phys_footprint`. VERIFIED ON 2 ROUTES
#: before it was used, because a wrong offset reads a neighbouring field and
#: silently returns a plausible number:
#:   1. LAYOUT. Parsing `struct rusage_info_v4` out of the SDK header and
#:      counting uint64 words puts ri_phys_footprint at 9 -- which reproduces
#:      the constant above -- ri_lifetime_max_phys_footprint at 30 and
#:      ri_interval_max_phys_footprint at 35, in a 37-word struct. The buffer
#:      below is already 64 words, so nothing needs resizing.
#:   2. BEHAVIOUR. mmap 260 MiB, touch every page, then munmap: the CURRENT
#:      footprint fell 260.2 MiB back to 8.095 MiB while word 30 RETAINED
#:      268.252 MiB. A poll landing after the release sees 8.1 MiB and misses
#:      a 268.3 MiB peak -- this defect, reproduced in miniature.
#: A first behavioural attempt using bytearray/del showed no fall at all,
#: because the Python allocator holds freed pages; it discriminated nothing and
#: is recorded so the weaker test is not repeated.
_RI_LIFETIME_MAX_FOOTPRINT_WORD = 30


def _libproc():
    """libproc handle, or None off Darwin. Cached on the function object."""
    if not hasattr(_libproc, "h"):
        try:
            import ctypes
            _libproc.h = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
        except OSError:
            _libproc.h = None
    return _libproc.h


def _group_pids(pgid: int):
    """Pids in the process group, or None where libproc or the group is absent."""
    lib = _libproc()
    if lib is None:
        return None
    import ctypes
    pids = (ctypes.c_int * 4096)()
    n = lib.proc_listpgrppids(int(pgid), ctypes.byref(pids), ctypes.sizeof(pids))
    return [p for p in pids[:n] if p > 0] if n > 0 else None


def _pids_footprint_mib(pids, lifetime: bool = False):
    """Summed footprint of `pids` in MiB, or None when none could be read.

    `lifetime` sums each process's own kernel high-water instead; it takes the
    max of the 2 fields so it can never read BELOW the current footprint.
    """
    lib = _libproc()
    if lib is None:
        return None
    import ctypes
    tot, seen, buf = 0, 0, (ctypes.c_uint64 * 64)()
    for pid in pids:
        if lib.proc_pid_rusage(int(pid), _RUSAGE_INFO_V4, ctypes.byref(buf)) == 0:
            tot += max(buf[_RI_PHYS_FOOTPRINT_WORD],
                       buf[_RI_LIFETIME_MAX_FOOTPRINT_WORD] if lifetime else 0)
            seen += 1
    return tot / 1048576.0 if seen else None


def group_footprint_mib(pgid: int):
    """Summed ri_phys_footprint of every process in the group, in MiB.

    Returns None -- NOT 0.0 -- when libproc is absent or the group cannot be
    listed, so a caller can tell "no instrument" from "no memory" and fall back
    to `group_rss_mib` instead of watching a constant zero.
    """
    pids = _group_pids(pgid)
    return None if pids is None else _pids_footprint_mib(pids)


def group_lifetime_max_mib(pgid: int):
    """Summed per-process kernel high-water of the group, in MiB, or None.

    ★ IT IS AN UPPER BOUND, NOT THE PEAK, AND THAT IS WHY IT ONLY DETECTS.
    Each member reports the maximum IT ever reached; the maxima need not have
    been simultaneous, so the sum can exceed any moment that actually occurred.
    An upper bound cannot produce a FALSE NEGATIVE, which makes it sound for a
    breach RECORD and unsound for a kill.

    ★ AND IT IS NOT TOTALLY SPIKE-PROOF EITHER, stated rather than overclaimed:
    the group is re-listed on every call, so a member that has already EXITED is
    absent from the sum and its high-water leaves with it. A spike inside a
    short-lived child is still invisible. What this closes is the spike in a
    process that is still alive at the next poll, which is the case the 14
    recorded breaches came from.

    Separate from `group_footprint_mib` deliberately: that function's float
    return is pinned by a board guard that monkeypatches it to a lambda and
    asserts an exact equality, so widening it to a tuple would redden a guard
    that is right about what it was written for.
    """
    pids = _group_pids(pgid)
    return None if pids is None else _pids_footprint_mib(pids, lifetime=True)


def group_demand_mib(pgid: int) -> tuple:
    """(MiB, instrument name): footprint where it can be read, else summed rss.

    THE FALLBACK KEEPS `group_rss_mib` REACHED: nothing is removed, and a host
    without libproc is watched exactly as it was before.
    """
    fp = group_footprint_mib(pgid)
    if fp is not None:
        return fp, "ri_phys_footprint"
    return group_rss_mib(pgid), "ps rss"


def peak_demand(res: dict) -> float:
    """The peak figure a post-hoc check should use: max(parent, children).

    ★ A DEFENSIVE READ ON PURPOSE. Committed test doubles supply only
    `peak_mib` -- see
    `bench/tests/test_a_partial_suite_cannot_be_recorded_2026-11-30.py:2122` --
    so demanding the new key would break a correct repair on a stale fixture,
    which this project records as
    `a stale test double makes a correct repair look broken`. Falling back to
    `peak_mib` reproduces the OLD behaviour exactly, so an old caller is never
    made worse.
    """
    if "peak_demand_mib" in res:
        return float(res["peak_demand_mib"])
    return max(float(res.get("peak_mib", 0.0)),
               float(res.get("peak_children_mib", 0.0)))


def breach_report(res: dict, cap_mib: float, n_files: int) -> tuple:
    """(exceeded, demand_mib, suggested_chunk, source) for the post-hoc check.

    ★ A SEAM, ADDED 2026-12-10 BECAUSE 2 STRUCTURAL GUARDS LOST TO 1 TRIVIAL
    REVERSION. The decision lived inline in `main`'s chunk loop, so the only
    available checks were AST ones, and both were satisfied by the reversion
    that put the parent-only field back:
      * a membership check on main()'s called names passed, because
        `peak_demand` is also called at `peaks.append(peak_demand(res))` -- a
        DIFFERENT call site than the one the test protected;
      * a check that no `ast.Compare` names `res["peak_mib"]` passed, because
        the reversion assigns it to a local first and compares the local.
    Extracting the decision makes it DRIVABLE, which is this project's own
    `a seam makes an unrunnable test runnable`. Behaviour is unchanged.
    """
    demand = peak_demand(res)
    if demand <= cap_mib:
        return False, demand, n_files, ""
    source = ("the parent footprint"
              if demand == float(res.get("peak_mib", 0.0))
              else "max rss including children")
    return True, demand, chunk_size_for_peak(n_files, demand, cap_mib), source


#: ★ A PROGRAM THAT LEAVES THE CHUNK'S GROUP, fix-list item 19, 2026-12-23.
#: Everything above reads 1 process group and the kill reaches 1 process group.
#: A test that starts a program with `start_new_session=True` puts it in a group
#: of its own, so its memory was in NEITHER sum and it outlived the kill. The
#: `fable` seat measured 207.9 MiB held by such a program and read as 8.8 MiB
#: (round `joint_the_class_and_the_sanity_question_2026-12-15`). That is the
#: failure this watchdog exists to prevent, invisible at the only surface that
#: could show it: the machine fills up and the log says nothing is wrong.
#:
#: 3 ROUTES, COMPOSED ON A MEASUREMENT. The seat's `--self-check`, re-run here
#: before adoption, builds 7 real process trees. What each route sees BY
#: CONSTRUCTION: group 3, parent 4, token 3, all together 6; dropping any 1
#: leaves 5. The 7th, a daemon started with a scrubbed environment, is seen only
#: if a poll lands before its parent exits. Darwin has no subreaper, so nothing
#: in user space closes that one, and it is stated rather than hidden.
CHUNK_TOKEN_VAR = "CDSFL_CHUNK_TOKEN"


def process_table():
    """{pid: (ppid, pgid, start)} for every readable process, or None.

    None means NO INSTRUMENT and must not be read as an empty table. `start` is
    in microseconds; with the pid it is the identity, because pids are reused.
    """
    lib = _libproc()
    if lib is None:
        return None
    import ctypes
    n = lib.proc_listallpids(None, 0)
    if n <= 0:
        return None
    pids = (ctypes.c_int * (n + 256))()
    n = lib.proc_listallpids(pids, ctypes.sizeof(pids))
    #: `struct proc_bsdinfo`, 136 bytes: pid, ppid and pgid are uint32 words 3,
    #: 4 and 25; start seconds and microseconds are uint64 words 15 and 16.
    out, w = {}, (ctypes.c_uint32 * 34)()
    for pid in pids[:max(n, 0)]:
        if pid > 0 and lib.proc_pidinfo(pid, 3, ctypes.c_uint64(0),
                                        ctypes.byref(w), 136) == 136:
            q = ctypes.cast(w, ctypes.POINTER(ctypes.c_uint64))
            out[pid] = (w[4], w[25], q[15] * 1_000_000 + q[16])
    return out or None


def carries_token(pid: int, token: str):
    """True/False if `pid` was started with this chunk's token, None if unreadable."""
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    mib = (ctypes.c_int * 3)(1, 49, pid)            # CTL_KERN, KERN_PROCARGS2
    size = ctypes.c_size_t(1 << 20)
    buf = ctypes.create_string_buffer(size.value)
    if libc.sysctl(mib, 3, buf, ctypes.byref(size), None, ctypes.c_size_t(0)) != 0:
        return None
    return token.encode() in buf.raw[:size.value]


class Lineage:
    """Every process a chunk started, remembered after it leaves the group."""

    def __init__(self, root: int, token: str):
        self.root, self.token = root, token
        self.known: dict = {}        # (pid, start) -> True
        self._judged: set = set()    # identities whose token has been read
        self._floor = int(time.time() * 1_000_000) - 2_000_000

    def alive(self) -> dict:
        """{pid: pgid} of every remembered process still running."""
        t = process_table()
        if t is None:
            return {}
        now = {(pid, st): (ppid, pgid) for pid, (ppid, pgid, st) in t.items()}
        for idn, (_, pgid) in now.items():
            if pgid == self.root:
                self.known[idn] = True
            elif idn[1] >= self._floor and idn not in self._judged:
                self._judged.add(idn)
                if carries_token(idn[0], self.token):
                    self.known[idn] = True
        grew = True
        while grew:
            parents = {pid for pid, st in self.known if (pid, st) in now}
            new = [i for i, (ppid, _) in now.items()
                   if ppid in parents and i not in self.known]
            self.known.update(dict.fromkeys(new, True))
            grew = bool(new)
        return {pid: now[(pid, st)][1] for pid, st in self.known if (pid, st) in now}

    def escaped(self) -> list:
        """Remembered, running, and outside the chunk's own group."""
        return [pid for pid, pgid in self.alive().items() if pgid != self.root]

    def reap(self) -> list:
        """Stop everything this chunk started; return what had to be stopped.

        Only ever signals an identity this chunk is known to have started, so a
        recycled pid or somebody else's program cannot be hit.
        """
        stopped = []
        for _ in range(3):           # a process may start another while dying
            left = sorted(self.alive())
            if not left:
                break
            for pid in left:
                try:
                    os.kill(pid, signal.SIGKILL)
                    stopped.append(pid)
                except (ProcessLookupError, PermissionError):
                    pass
            time.sleep(0.1)
        return sorted(set(stopped))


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
    token = uuid.uuid4().hex
    #: CHAINED, not replaced: a board test that calls this function starts a
    #: chunk inside a chunk, and the outer one must still recognise its own.
    chained = ":".join(filter(None, [os.environ.get(CHUNK_TOKEN_VAR), token]))
    with out_path.open("w", encoding="utf-8", errors="replace") as fh:
        p = subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT,
                             env={**child_env(), CHUNK_TOKEN_VAR: chained},
                             cwd=str(REPO), start_new_session=True)
        pgid = os.getpgid(p.pid)
        lineage, escaped_max = Lineage(pgid, token), 0.0
        watched, breached, timed_out = 0.0, False, False
        #: fix-list item 19: the kernel high-water, tracked beside the poll so a
        #: spike BETWEEN polls is recorded even though it fires no kill.
        lifetime_max = 0.0
        instrument = "none (exited before the first poll)"
        started = time.time()
        while p.poll() is None:
            r, instrument = group_demand_mib(pgid)
            out_of_group = lineage.escaped()
            esc = _pids_footprint_mib(out_of_group) or 0.0
            escaped_max = max(escaped_max, esc)
            r += esc
            if r > watched:
                watched = r
            hw = group_lifetime_max_mib(pgid)
            if hw is not None:
                hw += _pids_footprint_mib(out_of_group, lifetime=True) or 0.0
                if hw > lifetime_max:
                    lifetime_max = hw
            if r > cap_mib or (time.time() - started) > cap_s:
                breached = r > cap_mib
                timed_out = not breached
                try:
                    os.killpg(pgid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                break
            say_where()
            time.sleep(POLL_S)
        p.wait()
        #: AFTER EVERY CHUNK, passed or not: a program left running by a green
        #: chunk holds its memory through every later one.
        left_behind = lineage.reap()
    out = out_path.read_text(encoding="utf-8", errors="replace")
    try:
        shutil.rmtree(out_path.parent)
    except OSError:
        pass
    pm = PEAK.search(out)
    rm = MAXRSS.search(out)
    _parent = int(pm.group(1)) / 1048576.0 if pm else 0.0
    _group = int(rm.group(1)) / 1048576.0 if rm else 0.0
    return {"rc": p.returncode, "out": out, "breached": breached,
            "timed_out": timed_out,
            #: RETAINED with its original meaning: the PARENT's own footprint.
            "peak_mib": _parent,
            #: NEW: max rss as /usr/bin/time accumulates it over waited-for
            #: children. Named for what it is, not for what it is hoped to be.
            "peak_children_mib": _group,
            #: NEW: what the post-hoc check should compare against. max of the 2,
            #: so it is never below either and can never weaken a decision.
            "peak_demand_mib": max(_parent, _group),
            "watched_max_mib": watched, "instrument": instrument,
            #: fix-list item 19: the most held at once by programs that left the
            #: chunk's group, and the ones still running when it ended.
            "escaped_max_mib": escaped_max, "left_behind": left_behind,
            #: fix-list item 19. An UPPER BOUND on the group's peak, so it can
            #: never miss a breach; it can over-report one, which is why it
            #: records and does not kill.
            "lifetime_max_mib": lifetime_max,
            #: the ceiling this chunk was judged against, carried so a
            #: caller can report it. Added after ruff caught F821: the
            #: first version of the missed-breach report read `cap_mib`
            #: from an enclosing scope that does not have it, so it
            #: would have raised NameError at the exact moment it had
            #: something to say.
            "cap_mib": cap_mib,
            #: ★ THE WHOLE POINT: a ceiling crossing the POLL never saw. Before
            #: this, 14 such crossings were found weeks later by reading board
            #: logs -- peaks to 1846.8 MiB against ceilings from 806.9 MiB --
            #: and every kill count in the record was therefore an accurate
            #: count of KILLS and a LOWER BOUND on BREACHES. It now says so at
            #: the moment it happens.
            "missed_breach": bool(lifetime_max > cap_mib and not breached)}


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
    """Where the per-guard table lands: with the run. 2 scripts read the newest
    `.cdsfl_tmp/board_durations_*` as a WHOLE board, and 1 re-checked chunk is not one."""
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    return FAILLOG_DIR / "cy_run" / f"board_durations_{stamp}.log"


def summarise(out: str) -> str:
    tail = [l for l in out.splitlines() if TOKEN.search(l) and " in " in l]
    return tail[-1] if tail else "(no summary -- ABORTED)"


def main() -> int:
    #: `START` is reassigned below when an `auto` position is settled, before any
    #: chunk runs. The `global` is the pattern `faillog()` already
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
    _derived_cap = cap
    cap = gate_ceiling(_derived_cap)
    _hw, _wired = machine_mib()
    if not floor_fits_machine(_hw, _wired):
        print(f"REFUSING TO START: the ceiling floor {GATE_CEILING_FLOOR_MIB:.1f} MiB plus his "
              f"reserve {FOUNDER_RESERVE_MIB:.1f} MiB plus wired {_wired:.1f} MiB exceeds "
              f"hw.memsize {_hw:.1f} MiB. Lower CDSFL_GATE_CEILING_FLOOR or free the machine.",
              file=sys.stderr)
        return 2
    if cap > _derived_cap:
        print(f"CEILING RAISED TO ITS FLOOR {cap:.1f} MiB: the snapshot-derived "
              f"{_derived_cap:.1f} MiB is below 2.0 x the heaviest healthy group "
              f"footprint ({MEASURED_HEAVIEST_GROUP_FOOTPRINT_MIB:.1f} MiB)", flush=True)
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
    #: `hooks/pre-commit` calls this same runner for its own checks.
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
              "  CARRY ON:       CDSFL_CHUNK_STOP_ON_FAIL=1 CDSFL_CHUNK_START=auto ...\n"
              "  DELIBERATE SWEEP, if you truly want one:\n"
              "                  CDSFL_SWEEP_OK=1 ...", file=sys.stderr)
        return 2
    #: ★ IN ORDER BEFORE THE 1ST CHUNK, 2026-12-23. Most tests on record as failing
    #: said that a file made from other files had not been made again, or that a new
    #: file broke a written rule, and a run could be hours in when it reached them.
    #: THE FULL SUITE ONLY: a list of files comes from the commit check or from the
    #: board's starter, and each of them does this itself. Not for a re-check of
    #: named chunks, and never between 2 chunks: this is the start of a leg, and the
    #: position it carries on from is worked out below, on the files as they then are.
    if not _listfile and not _ONLY and subprocess.run(
            [sys.executable, str(REPO / "scripts" / "ready_for_a_run_2026-12-23.py")],
            cwd=REPO).returncode:
        print("REFUSING TO START: the lines above name what has to be put right "
              "first. No test has run.", file=sys.stderr)
        return 2
    if _LIMIT:
        files = files[:_LIMIT]
    chunks = [files[i:i + CHUNK] for i in range(0, len(files), CHUNK)]
    #: ★ WHICH FILES THIS RUN SPEAKS FOR. Coverage of chunk 7 of a 169-chunk
    #: suite says nothing about chunk 7 of a 48-chunk board, and without this
    #: identity the 2 populations would stitch into one another.
    _POP = population_digest(files)

    #: ★ WHICH CHUNKS THIS LEG RUNS, IN ORDER, SETTLED BEFORE ANY OF THEM RUNS.
    #: Settled HERE because only here is the list of files final: it has been
    #: through the existence checks, the sweep refusal and `_LIMIT`.
    if _ONLY:
        _order = [i for i in range(1, len(chunks) + 1) if i in _ONLY]
    elif _START_WAS_AUTO:
        _from, _fwhy = _resume_chunk()
        _order = chunks_to_run(start=_from, n_chunks=len(chunks),
                               chunk_size=CHUNK, population=_POP,
                               digest=current_digest())
        START = _order[0] if _order else 1
        #: NEVER SILENT, so a full run can never be reported as a resume.
        print(f"[cy] carrying on: {len(_order)} of {len(chunks)} chunk(s) have not "
              f"passed on the files as they are now"
              + (f". Order: {_in_order(_order)}" if _order else "")
              + f"  (last recorded failure: {_fwhy})", file=sys.stderr)
    else:
        _order = list(range(START, len(chunks) + 1))

    totals: dict[str, int] = {}
    dur_rows: list[str] = []
    peaks: list[float] = []
    aborted: list[int] = []
    membound: list[str] = []
    hung: list[str] = []
    bisected: list[int] = []
    t0 = time.time()
    OUT.parent.mkdir(parents=True, exist_ok=True)     # a fresh clone has no `.cdsfl_tmp`
    with OUT.open("w") as log:
        def emit(line: str) -> None:
            print(line, flush=True)
            log.write(line + "\n")
            log.flush()

        emit(f"CHUNKED RUN v2 -- {len(files)} files in {len(chunks)} chunks of {CHUNK}")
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
            emit(f"running {len(_order)} of {len(chunks)} chunk(s)"
                 + (f": {_in_order(_order)}" if _order else
                    ": every one has already passed on these exact files"))
        emit("programs that leave a chunk's group: "
             + ("counted against the ceiling and stopped with it" if process_table()
                else "NOT COUNTED, the process table cannot be read here"))
        emit("Each block below is ONE real pytest invocation's own tail.")
        emit("")

        def attempt(idx: int, group: list[str], depth: int) -> None:
            s = time.time()
            res = run_files(group, cap, tcap)
            el = time.time() - s
            if res.get("escaped_max_mib") or res.get("left_behind"):
                emit(f"chunk {idx:3d}/{len(chunks)}{'.' * depth}  programs that left "
                     f"the chunk's own group held up to "
                     f"{res.get('escaped_max_mib', 0.0):.1f} MiB (counted above the "
                     f"group's own); {len(res.get('left_behind', []))} still running "
                     f"at its end, now stopped")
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
            if res.get("missed_breach"):
                emit(f"chunk {idx:3d}/{len(chunks)}{'.' * depth}  "
                     f"MISSED BREACH: the kernel high-water reached "
                     f"{res['lifetime_max_mib']:7.1f} MiB against a "
                     f"{res['cap_mib']:.1f} MiB ceiling while the poll only ever saw "
                     f"{res['watched_max_mib']:7.1f} MiB, so NO KILL fired. "
                     f"The figure is an UPPER BOUND over all it started.")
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
            peaks.append(peak_demand(res))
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
                 f"peak(parent) {res['peak_mib']:7.1f} MiB  "
                 f"peak(+children) {res.get('peak_children_mib', 0.0):7.1f} MiB  "
                 f"watched {res['watched_max_mib']:7.1f} MiB  "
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
            _over, _demand, _smaller, _src = breach_report(res, cap, len(ch))
            if _over:
                emit(f"  ★ PEAK {_demand:.1f} MiB EXCEEDED THE CEILING "
                     f"{cap:.1f} MiB by {_demand - cap:.1f} MiB, from the "
                     f"{_src}. The live check reads a SAMPLED figure "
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
        say_where("running", of=len(chunks))
        #: the commit check deletes its list when it ends, so a copy is kept
        if _listfile and not _ONLY:
            _listfile = FAILLOG_DIR / "cy_run" / "files.txt"
            _listfile.parent.mkdir(parents=True, exist_ok=True)
            _listfile.write_text("\n".join(files) + "\n", encoding="utf-8")
        _stopped_at = None
        #: ★ CHUNKS THIS LEG RAN, counted at the TOP LEVEL. `len(peaks)` was
        #: used for this and is inflated by bisection -- `attempt()` recurses
        #: and appends a peak per sub-call -- so a leg that bisected 1 chunk
        #: reported having run more chunks than it did. CONFIRMED by the
        #: 2026-12-06 adversarial pass.
        _legs_ran = 0
        for i in _order:
            ch = chunks[i - 1]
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
            say_where("running", chunk=i)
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
            _stuck = len(hung) > _snap[1] or len(membound) > _snap[2]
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
            #: ★ AND A HANG, A MEMORY KILL OR A CHANGED FILE PAUSES IT TOO, since
            #: 2026-12-23. All 3 used to be written down and run past. A changed file
            #: is the dearest: every chunk that passed before it has to run again, so
            #: the run stops at the 1st instead of finding out at the end.
            _changed = _straddled and None not in (_dig_before, _dig_after)
            if _STOP_ON_FAIL and (_after > _before or _stuck or _changed):
                _stopped_at = i
                _next = [same_run(f"CDSFL_CHUNK_ONLY={i}", _listfile),
                         same_run("CDSFL_CHUNK_START=auto", _listfile)]
                say_where("paused", chunk=i, next=_next)
                emit("")
                emit(f"★ PAUSED AT CHUNK {i} of {len(chunks)}: it added "
                     f"{_after - _before} failure(s)/abort(s)"
                     + (", hung or ran out of memory" if _stuck else "")
                     + (", and the project's files CHANGED while it ran: put them "
                        "back, or every chunk that passed before has to run again"
                        if _changed else "") + ". "
                     f"{len(_order) - _order.index(i) - 1} more chunk(s) were "
                     f"still to come and were not run.")
                emit("  the failing identities are in the fail log; fix them, "
                     "then re-check THIS chunk alone, then CARRY ON FROM HERE. It "
                     "never goes back to chunk 1: the earlier chunks are re-checked "
                     "once, at the end.")
                for _cmd in _next:
                    emit(f"    {_cmd}")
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
        _passed = totals.get("passed", 0)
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
                _passed = _st.get("passed", 0)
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
        if _listfile:
            emit(leave_board_record(files, partial=_partial, red=red,
                                    unknown=_unknown, passed=_passed,
                                    seconds=_el))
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
    if _stopped_at is None:
        say_where("finished")
    print(f"log: {OUT}")
    return run_exit_code(red=red, aborted=aborted, membound=membound,
                         hung=hung, partial=_partial)


if __name__ == "__main__":
    answer_help(__doc__, __file__, takes_no_arguments=True)
    raise SystemExit(main())
