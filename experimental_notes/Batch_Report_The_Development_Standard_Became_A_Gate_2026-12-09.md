# The development standard became a gate that can refuse, and the board was formally separated from the full suite

**9 December 2026, Greenwich Mean Time.**

Companion to the spoken file `Batch_Report_The_Development_Standard_Became_A_Gate_2026-12-09.txt`
in the project's text-to-speech folder. This is a re-render, not a copy: the spoken
file carries the Rule 35 attribution markers and avoids symbols that a screen reader
would utter, and this one carries tables, paths and code spans that a screen reader
cannot use.

## Summary

This batch closed 14 items. Its centre is that the project's development standard
stopped being 6 principles written in prose and became a contract that refuses work
when a principle stops being mechanised. **5 of the 6 principles are ENFORCED** with
evidence the contract verifies by execution; the 6th is the founder's explicit
deferral and is not outstanding work.

The second result is a distinction the orchestrator model had collapsed and the
founder caught: **the commit board and the full test suite are 2 different
instruments**, and no constant, function, field or sentence may now make a result
from one satisfy a requirement written for the other.

**Status of this batch, in the project's own vocabulary: BUILT, TESTED, not yet
COMMITTED at the time of writing.**

## The board and the suite

| | the board | the full suite |
|---|---|---|
| definition | the test files named in the `GUARDS` string in `hooks/pre-commit` | every `test_*.py` under `bench/tests` |
| files | **373** | **1016** |
| collected tests | **6610** | about **19979** |
| cost | mean **2700.95 s = 45.02 min**, 95 per cent interval [2435.50, 2966.39] s over 172 determinate runs | about **4.77 h** |
| role | the cheap gate before a commit | a milestone measurement, never launched without the founder's express instruction |

The board is **0.367126** of the suite by file count. That is a **census** of 2 fully
enumerated lists, not a sample, so no confidence interval applies and none is quoted.
The board is a strict subset: 0 board files lie outside the suite, which is exactly
why a suite result can be mistaken for a board result when nobody states the scope.

Producer for the cost figures:
`scripts/what_the_commit_gate_actually_costs_over_time_2026-11-08.py`. The ledger it
reads is unversioned and grows by a row per board, so **re-run it before quoting any
figure above**.

**The error that produced the rule was not a measurement error.** The orchestrator
model found that a validity check reads a full-suite record, reported that correctly,
and then silently rewrote the founder's own agreed plan item from "board" to "suite".
His ruling: report the conflict between the code and the plan, never edit the plan to
match the code. That is the fourth clause of the standing constraint
`board-is-not-the-suite`, stated in both `CLAUDE.md` copies.

## The development standard as a hard gate

Canonical module: `bench/development_standard.py`. Reported by execution rather than
described: `status_counts()` returns `{'ENFORCED': 5, 'PARTIAL': 0, 'UNENFORCED': 1}`
and `check()` returns **0 findings**, with **0** advisory rules enforced nowhere.

**ENFORCED now has a definition the contract tests.** An ENFORCED principle must name
a `verified_by` guard that is (a) tracked by git, (b) on the commit board, and
(c) named as a subject by a committed mutation harness. Stripping `verified_by` from
all 6 principles produces **5 findings**, 1 per principle claiming enforcement, so the
label can no longer carry the claim on its own.

| | principle | status | verified by | debt |
|---|---|---|---|---|
| P1 | tiered gate | **ENFORCED** | `test_the_board_ceiling_only_falls_2026-12-08.py` | — |
| P2 | impact analysis on sealed fixtures | **ENFORCED** | `test_the_board_and_suite_are_chunked_2026-11-30.py` | **116** |
| P3 | post-submit for expensive checks | UNENFORCED | — | the founder's deferral |
| P4 | quarantine, never delete | **ENFORCED** | `test_the_board_ceiling_only_falls_2026-12-08.py` | — |
| P5 | bookkeeping is a linter | **ENFORCED** | `test_the_board_ceiling_only_falls_2026-12-08.py` | **62** |
| P6 | cy monitoring | **ENFORCED** | `test_the_cy_gate_refuses_while_a_run_is_live_2026-11-02.py`, `test_cy_is_mechanical_2026-12-01.py` | — |

### The 3 ceilings are derived, not typed

- **P1.** A 600 s budget divided by a measured **7.241147 s** per guard file gives
  **82** files; NumPy and mpmath agree on the division. The bound was then **driven
  live**: the real selection step chose 84 files, about 608 s, and was refused. A
  bound that has never refused anything is not a bound.
- **P2.** **116** guard files derive their subject set at run time via `glob`,
  `rglob`, `iterdir` or `os.walk`. Such a guard holds no literal path, so a
  change-driven filter cannot select it. That count of 116 may fall and may not rise.
- **P5.** **62 of 373 = 0.166220**, Wilson [0.131882, 0.207363], Clopper-Pearson
  [0.129878, 0.207959], read the living record rather than sealed fixtures.

Both counts are reported as **debt**, not claimed as compliance. A standard reporting
5 of 5 clean would be the additive standard's symmetric failure arriving from the
other side.

## The chunk protocol has 3 steps, not 2

**Founder's correction, 9 December 2026, verbatim:** *"it isn't just pausing on a
failing chunk and then restarting from that chunk, it is pausing, then fixing the
issue with that chunk and then resuming from that chunk when fixed. A loser
interpretation might have you endlessly trying to resume a broken chunk."*
(*"loser"* is a typo for *"looser"*; the meaning is unambiguous.)

**This was a documentation defect, not a code defect.**
`scripts/cy_resume_2026-12-01.py` already prints `RE-CHECK ONLY THE CHUNKS YOU FIXED`
followed by `THEN RESUME THE REST`, and `hooks/pre-commit:1947` already says
*"After fixing it"*. Only the orchestrator model's prose had dropped the middle step,
in 2 instruction files, both now corrected.

**Why the omitted step matters, on 2 routes.** z3 returns **sat** for a trace in
which the resume position never advances under the 2-step reading and **unsat** under
the 3-step reading; an exhaustive enumeration of all 32 fix/no-fix sequences over 5
rounds finds **1** stalled trace for 2-step and **0** for 3-step. The 2 routes agree.

**The honest limit.** The 3-step model *defines* advancement, so `unsat` there is
arithmetic rather than insight. The content is the reachable stall in the looser
reading, not the proof that removes it.

**A soundness caveat the resume tool already carries:** chunks that passed *before* a
repair were measured against the pre-repair tree. A full un-chunked board remains
what actually lands a commit.

## The refusal ledger, closed

Both outstanding refusals of `hooks/material_impact_gate.py` were judged **CORRECT**,
and the judgement was reached by **replaying** each recorded command against the live
gate rather than by reading it. 1 carried no declaration; the other carried the
declaration text inside a shell string on a line that did not begin with it, so the
anchored pattern `^[ \t]*(?:#+[ \t]*)?MATERIAL-IMPACT:` did not match. Refusing the
second is right: an unanchored match would let any command that merely *mentions* the
token authorise itself.

The ledger holds **57 rows, 0 untriaged**. The replay producer
`scripts/the_false_positive_class_is_closed_2026-12-04.py` was re-run afterwards and
reported **NO REGRESSION**, with only the predicted +2 moving into its excluded
bucket.

### A finding recorded and deliberately not worked

The ledger's `triage` field carries **4** distinct values in practice — `CORRECT` 29,
`FALSE_POSITIVE` 21, `ACCEPTED_LIMIT` 6, `SYNTHETIC_TEST` 1 — while the replay
producer branches on **2**. So **7 of 57 = 0.122807**, Wilson [0.060781, 0.232464],
Clopper-Pearson [0.050829, 0.236795], are replayed and then counted in no bucket, and
the producer's own "ledger rows replayed: 57" does not reconcile with the buckets
below it. Filed as `pf:21b54d860458`, the ledger's 4-value triage vocabulary against a
2-branch producer. **Not worked**, under clause C1 of the work-queue bound: discovered
after the brief freeze, and it does not make the bounded orchestrator run invalid,
unsafe or uninterpretable.

### 2 errors of the orchestrator model's own, recorded because they are instructive

1. **A task reference is the whole ticket identity.** `tid_of` digests
   `(kind, task_ref)` and *excludes the text* where a reference exists. Filing the
   finding above with `task_ref="B307"` therefore collapsed it into an existing,
   unrelated ticket and its text was never stored.
2. **The follow-up then mislabelled that unrelated ticket.** `set_severity` stamped
   NON_CRITICAL on B307, the best-practice gate reached by 0 committed tests, with a
   reason describing a different subject, on an item nobody had judged — and an empty
   severity means UNTRIAGED, which the project's own rule says is not a verdict.

Both repaired: B307's ticket is restored to untriaged with the withdrawal in its
notes, and the store being append-only, both mistaken rows remain visible for audit.
The finding was re-filed against a stable `anchor` instead of a task reference.

## The 2 guards that were re-run

- `test_the_new_producers_actually_execute_2026-11-26.py` — **84 passed in 30.47 s**,
  0 failures. The 982.97 s figure sometimes quoted for this file belongs to the producers census guard
  named test_tonights_producers_are_reached_2026-11-08.py, exactly as that file's own B283 correction states.
- `test_precommit_gate_cost_2026-09-10.py::TestTheCountIsExactAndCurrent` — **failed
  first**: the collected count had moved 6601 → 6610.

**The cause was established before anything was re-pinned**, because this project has
3 recorded drifts of the same figures and 1 of them proved to be a double-count rather
than growth. The board list returned **373 files, 373 distinct by name, 373 distinct
by resolved path**, no duplicates, none absent — so 6610 is true and the +9 is
ordinary growth from guard files edited after the previous refresh. Refreshed with the
command the guard's own message names; the guard then passed, **2 passed**.

That mattered beyond tidiness: **2 DONE entries name that guard file**, so leaving it
red would have left 2 completion claims with no support.

## What went wrong while building this

- **1 predicate was wrong twice in an hour, in both directions.** A substring scan
  counted **131 of 373**, about 6.2x over, because 110 matches were docstring
  mentions. A read-check confined to the call site counted **21**, which is *under* —
  the direction that admits a violation — and missed the commonest shape in the tree,
  `t = Path(...)` followed by `t.read_text()`. 1 hop of local assignment gives
  **62**. All 3 figures are recorded in the module.
- **Promoting a principle disarmed mutations twice.** 2 mutations exercise clauses
  that fire only for PARTIAL or UNENFORCED, so improving P4 and then P5 silently
  turned them into holes. The lesson is written at the site: a mutation whose victim
  is drawn from the live population dies when the population improves.
- **P6's evidence existed since 2 November 2026 and the search could not see it,**
  because that harness names its subject `TEST` rather than `GUARD`. 2 mutations were
  aimed at a guard holding **0** references to the cy monitor gate, so the holes
  reported were the orchestrator model's own. Removed with the measurement that
  justified removal (11 existing mutations against the 2 proposed); the subject
  predicate is now a union of 2 AST-derived routes, 56 subjects.
- **3 checks refused on a mention rather than a use,** including 1 that refused an
  edit because the comment explaining the removal contained the word being removed.
  All 3 now ask the parser.

## What remains

**1 item: the discussion of the bounded orchestrator run (B20).** Everything else in
this batch is built, tested and recorded.

The deferred item is not outstanding work: a scheduled tier for expensive checks, and
any full-suite run, both wait on the founder's permission and are expected to belong
to a prerelease candidate for the project as a whole.

Written under CDSFL note standard v2.0 (26 November 2026).
