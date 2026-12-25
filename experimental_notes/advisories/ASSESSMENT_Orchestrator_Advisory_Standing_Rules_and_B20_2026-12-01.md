# Assessment — Orchestrator_Advisory_Standing_Rules_and_B20_2026-12-01

Advisory: `Responses/Orchestrator_Advisory_Standing_Rules_and_B20_2026-12-01.md`
Assessed: 1 December 2026
Assessor: CC1 (Claude Opus 5), on the founder's instruction of 2026-12-01

The founder's words: "adopt the advisory, fix the 7 scripts, then narrow the
gate. And mechanise those aspects of this advisory that can be reasonably
mechanised. Don't however 'bodge' a fix just on my say so."

## Section 1 — B20 REQUIRES EXPLICIT FOUNDER INSTRUCTION — ADOPTED, UNCONDITIONALLY

B20 will not be started by me. A clean board does not authorise it. The run
awaits his explicit instruction and nothing in this batch pre-empts that.

**What this batch did instead is clear the path.** The arm was blocked by
`scripts/suite_record.py:gate`, which refuses a dispatch when the last
full-suite record is not green. That record reads exit code 1 with 18 failures
at commit 7e1cbb0b.

**The 41 suite failures were never the real blocker, and this is the measured
part.** B20's transitive import closure from its 5 entry points is 75 source
files. Of the 11 guard files failing tonight, **9 cannot reach B20's code by
import at all** — share inside the closure 0.181818, Wilson
[0.051368, 0.476981] — and the 2 that appear inside are whole-tree sweepers
whose 4 matching hits are a docstring, a string literal, a test-data dictionary
and a path in a lint-target list. **Not 1 of the 41 failures exercises B20
behaviour.** Producer: `scripts/b20_closure_2026-12-01.py`.

## Section 2.1 — MATERIAL-IMPACT RULE — ADOPTED, and it refuted 1 of his own instructions

Applied immediately, and its first act was to stop work he had authorised. He
instructed "fix the 7 scripts". **The premise was mine and it was wrong.** The
original selector required `read_text().splitlines()` AND a transcript mention
anywhere in the same file, and I read that conjunction as "loads a transcript
whole". AST scope analysis of all 8 remaining sites shows **none** reads the
transcript corpus: they read a 2651.6 KiB task list, `MEMORY.md`, a journal and
2 hook sources. Measured directly, the 1 site with no write operations runs in 1.80 s at
a peak memory footprint of 100.3 MiB.

So 7 of the 7 fail the material-impact rule and were **recorded and not worked**.
Doing them would have been the churn this advisory exists to stop.

The 2 that genuinely read the corpus were fixed: peak memory footprint
7566.7 MiB to 399.5 MiB and 7480.6 MiB to 357.5 MiB, on an 8192 MiB machine,
with their reported answers verified unchanged.

## Section 2.2 — CHUNKED / STOP-ON-FAILURE MANDATORY — ADOPTED AND MECHANISED

A `PreToolUse` gate now **refuses** any chunked run that sets
`CDSFL_CHUNK_STOP_ON_FAIL` to a FALSY value without a deliberate-sweep
declaration, so the pause happens whether or not anyone remembers.

**★ THAT SENTENCE USED TO READ "launched WITHOUT `CDSFL_CHUNK_STOP_ON_FAIL`",
and corrected 2026-12-09 after the gate was DRIVEN rather than read.** An
absent variable is not refused and must not be, because
`scripts/chunked_suite_2026-11-30.py:187` defaults it to `"1"` -- stop-on-fail
is ON unless someone switches it off, which is the inversion that removes
forgetting as a failure mode. Driven on 4 payloads: `=0` and `=off` both exit
2; `=0 CDSFL_SWEEP_OK=1` and `=0 CDSFL_CHUNK_ONLY=7` both exit 0 as stated
escapes; unset exits 0 because the default already pauses. **The stop-on-fail default is
intact; the sentence describing it asserted more than the predicate tests** --
the same shape this very file diagnoses in the adoption checker 2 sections
below, and the alarm raised against the gate on 2026-12-09 was therefore MINE
and not the gate's. `scripts/cy_resume_2026-12-01.py` computes the resume point from the
runner's own failure log, so "resume from the nearest practical point" is derived
rather than judged. Stated escapes: `CDSFL_SWEEP_OK=1` for a deliberate sweep,
and any run already scoped by `--only`, `--resume-from`, `CDSFL_CHUNK_ONLY` or
`CDSFL_CHUNK_START`.

Guard: `bench/tests/test_cy_is_mechanical_2026-12-01.py`, 53 tests, which drives
the gate as a subprocess and compares the gate's predicate against the runner's
so the 2 cannot drift.

**Full-board restart after a single failure is additionally forbidden by
mechanism, not only by rule** — B217 single-board exclusion, assessed in the
companion file for the 2026-11-24 advisory.

## Section 2.3 — FFAFP BOUNDS — ADOPTED

The done criterion is applied: gate-relevant guards pass, and the change meets
additive, simplest-sufficient and composability. Further polish became parked
items rather than staying in this batch. 7 scripts, a tier split and a pre-board
ladder were all parked under it.

## Section 2.4 — LAYERED TESTING AND COST CONTROL — ADOPTED IN PART, AND THE REST IS MODERATED BY ANOTHER ADVISORY

The cheap layer exists as `scripts/dev_board_2026-11-26.py` and is used.

**The tier split in `hooks/pre-commit` is DEFERRED, and not on my judgement.**
Section 5 of `Orchestrator_Advisory_Commit_Board_Refusals_2026-11-24.txt` states
that the Major-Milestones recommendation "is therefore moderated by the measured
policy already on the branch: a board before each experiment remains the standing
rule". The practical route it names is removing avoidable refusals, which is what
B217 does and what B216 would do.

There is a second, independent reason: this batch's commit board **is** the
pre-B20 board, so altering how the board tiers itself in that same commit would
place 2 changes behind 1 observation.

## Section 2.5 — DEFINITION OF DONE AND SCOPE DISCIPLINE — ADOPTED

"I can still see a way to make it better" was refused 3 times in this batch: the
tier split, the pre-board ladder, and the 7 scripts.

## Section 3 — PRIORITY ORDER — ADOPTED

1 finished the board work through chunked pause-and-fix. 2 parked every
non-material issue. 3 awaits his explicit instruction. 4 and 5 follow it.

## Section 4 — MECHANICAL ENFORCEMENT REQUIREMENT — ADOPTED, and the checker it exposed is fixed

Its 3 pre-change checks were applied to every item in this batch.

**And assessing this advisory exposed a defect in the project's own adoption
checker.** `scripts/which_advisories_are_unadopted_2026-11-26.py` defines
ADOPTED as "its filename stem is cited somewhere in the tracked repository". So
all 4 earlier advisories reported ADOPTED purely because `.claude/CLAUDE.md`
mentions them. **The word in its output asserted far more than its predicate
tested**, which is exactly the failure the founder suspected when he said he was
not convinced any of this got past a scratch pad. Citation is not adoption, and
the instrument built to catch unadopted advice was itself reporting mentions as
adoption.

## Section 5 — POSSIBLE LIMITED FOLLOW-ON TEST — ADOPTED

Recorded as his sole discretion. No orchestrator change is implied, automatic or
permanent.

## Section 2.1a — A LIMIT ON NEW GUARDS — ADOPTED, as his addition to this advisory

His instruction, 2026-12-01: *"Probably placing a limit directly to the
advisory, on new tests, unless they solve real blockers, or are required to add
meaningfully to our best practice objectives and working methodologies, could be
a an idea too?"* and *"Can you not create some kind of mechanical hook that
periodically points you back (without my promoting) to the best practice
advisory"*.

**THE POINTER HALF IS ALREADY BUILT AND HAS ALREADY FAILED, and that is recorded
here rather than built a second time.** `hooks/task_list_pulse.py` runs
`scripts/which_advisories_are_unadopted_2026-11-26.py --brief` and injects
`[advisories] N of M adopted; unadopted: ...` into **every turn**, so it survives
compaction by construction. It printed throughout 2026-11-30 and 2026-12-01 and
**6 new test files were added in that 24 hours regardless.** His own ruling
explains it: *"The failure was never the absence of a rule or a checker; it was
never running the checker."* A pointer protects against DRIFT and not against
NON-USE.

**THE LIMIT HALF IS THE SOUND ONE, BECAUSE IT BINDS A DECISION RATHER THAN
REMINDING OF ONE. MEASURED before adopting it**, producer
`scripts/what_does_a_new_guard_cost_2026-12-01.py`:

- **508 new guard files across 357 commits in 60 days.** Mean 1.4230 per commit,
  median 1.0, maximum 16 in a single commit.
- **232 of 357 commits add at least 1 guard = 0.649860**, Wilson
  [0.599021, 0.697508], Clopper-Pearson [0.597893, 0.699318].
- At **16.884 s per file** from the 2026-12-01 sweep, those 60 days put
  **143.0 min on every later full-suite run**.
- The whole suite is now **1005 files, 4.71 h**.

**A NUMERIC CAP IS THE WRONG INSTRUMENT, and SymPy says why.** Suite cost is
`files x seconds-per-file`; a cap on files bounds 1 factor and says nothing
about the other, and 1 file may hold any number of tests. B301's 2 producers
cost 7.5 GB each in 1 file apiece. **A cap would be satisfiable while the cost
rose without bound.**

### THE LIMIT IN FORCE, from now

A new file under `bench/tests/` may be added only where it does 1 of these 3:

1. **closes a real blocker** — a defect that would make the bounded orchestrator
   run invalid, unsafe or uninterpretable, or that refuses the pre-run board; or
2. **is required by this advisory or the best-practice set** — for example, a
   guard that makes a mechanism reachable, or that stops a gate's allowance being
   taken on trust; or
3. **replaces** an existing guard, with the replacement named.

Anything else is **recorded and parked**, under the material-impact rule of
section 2.1. The justification is stated in the commit message and in the entry,
naming which of the 3 it is.

**AND IT IS NOW VISIBLE EVERY TURN.** `hooks/task_list_pulse.py` injects
`[suite] <N> guard files x 16.884s = <H> h per full suite. A NEW guard adds
16.9s to every later run, for ever.` That is the AVAILABILITY lever this project
has already measured as effective where resolve was not: making a cost visible
changed behaviour when stating a rule did not.

**WHAT IS NOT YET MECHANISED, AND IS OWED.** A pre-commit refusal requiring that
justification is a **live gate change**, so under the standing goal it goes to a
free panel before it lands. It is the next batch, not this one — this batch's
board is the pre-B20 board, and adding a new commit refusal to it would put 2
changes behind 1 observation.

**THE HONEST COUNTER-ARGUMENT, STATED NOT BURIED.** A gate on new guards can
suppress 1 that would have caught a real defect. On 2026-12-01 3 NEW guards
of mine pinned real defects: a billing hole, an unenforced board lock and an
unpaused sweep. The evidence cuts both ways, which is exactly why the limit
demands a REASON rather than refusing the file.

## Section 6 — PURPOSE — ADOPTED

Written under CDSFL note standard v2.0 (26 November 2026).
