# The commit board, what it cost, and the ceiling that now binds it

8 December 2026, 07:04 GMT.

## Summary

The project's commit gate grew from 4 test files to 382 in 89 days and consumed
125.45 hours of the founder's machine in 2 months. This note records what was
measured, why a written rule did not stop it, and the non-increasing ceiling in `bench/board_budget.py` that now does.
The mechanism is `bench/board_budget.py` and it refuses from inside
`hooks/pre-commit`. It is guarded by
`bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py` and falsified by
`scripts/the_board_ceiling_mutations_2026-12-08.py`, 9 of 9 mutations caught.

## What the board is

`hooks/pre-commit` declares a list of test files in a shell variable named
GUARDS. Every `git commit` runs all of them, and any single failure refuses the
commit. That list is the board. It is not the full test suite, which is 1015
files and takes about 4.76 hours.

The board's stated purpose is narrow and sound: stop an experiment running on a
broken harness, because a result from a broken harness must be discarded, and
for a paid run the money is not recoverable.

## What was measured

The board was created on 9 September 2026 with 4 guard files. All 4 were
documentation checks: `test_documentation_drift_guards_2026-08-25.py`,
`test_recovery_memory_doc_repairs.py`,
`test_memory_index_limits_match_the_loader_2026-09-01.py` and
`test_line_citations_resolve_2026-09-01.py`. Not one of them touched the
experiment harness.

It reached 382 files in 89 days. Growth of 4.683514 guard files per day, 95 per
cent confidence interval [4.122319, 5.244708], p = 1.645600e-29, r-squared
0.735941, computed on 2 independent routes agreeing to 8.88e-16. The largest
single jump was 2026-11-09, when 1 commit moved it from 128 to 232; that
commit's own message reads "104 guard files brought inside the gate". The jump
from 10 to 64 on 2026-10-17 came from commits guarding process errors of the
orchestrator model, not properties of the harness.

Cumulative cost is quadratic in elapsed days. SymPy gives it as
`D * sec * (D * r + 2 * g0) / 2`, which at the measured rate is 88.66
board-hours over the 89 days. NumPy and Wolfram Language agree to 5 significant
figures. Recorded board time across the gate's own ledger is 125.45 hours over
2 months, with a refusal rate of 94 of 168 determinate boards, Wilson interval
[0.483955, 0.632431], Clopper-Pearson [0.480994, 0.635916].

Of the 2 terms in that growth, adding tests is the smaller: the share of
logarithmic growth attributable to guard count is 0.271923 and to seconds per
guard is 0.733600. The dominant term is existing guards doing more work, because
many of them walk the project's own record, and that record grows every session.

The cost is concentrated rather than spread. Half the board's time sits in about
48 of its 382 files; the single most expensive group of 6 holds 0.135690 of it.

## Why a written rule did not stop it

The per-turn reminder that a new guard adds 16.9 seconds to every later run has
fired on every single turn of every session. The board grew from 128 to 382
through it, a factor of 2.98, at maximum reminder frequency. 3 further written
rules were in force and did not hold: the symmetric half of the additive
standard, the commit-after-a-batch ruling, and the layered-testing tier split
adopted on 7 December 2026.

The founder's own ruling of 4 September 2026 states the general form: the
failure was never the absence of a rule or a checker; it was never running the
checker.

## The mechanism

z3 was asked which of 3 ceiling designs bounds the board without freezing work,
over a 10-step horizon.

1. No ceiling, which is the state before this note. Growth past 10000 files is
   satisfiable. Unbounded.
2. A fixed ceiling admitting 1 addition per removal. Growth past the cap is unsatisfiable and
   adding is still satisfiable, but nothing ever compels a fall, so the board
   would remain at its present size indefinitely.
3. A non-increasing ceiling tracking the low-water mark. A rise is
   unsatisfiable. Growth past the cap is unsatisfiable. Adding is still
   satisfiable, so it is not a freeze. A 32-file target is satisfiable, so it
   needs no flag day. And headroom once given up cannot return, which is also
   unsatisfiable.

Design 3 is implemented. SymPy puts the distance to a target at
`ceiling((n0 - target) / per_batch)`: 14 batches at 25 guards moved per batch,
7 at 50.

Enforcement has 2 locks that compose. The hook refuses a commit whose board
exceeds the ceiling, or whose ceiling rose against the committed value. The
guard refuses a commit that deletes the hook's block, or raises the ceiling, or
exceeds it. Growing the board therefore requires removing a guard, or editing
the module and the hook and the guard together and getting all 3 past a board
that runs the guard.

The ceiling is seeded at 383, which is 382 plus `test_the_board_ceiling_only_falls_2026-12-08.py`, the ceiling's own guard. That
guard must sit on the board, because a guard the board does not run cannot
notice the hook's block being deleted. 383 is therefore the last number this
board will ever rise to.

## The unit is a compromise and the better unit is now available

The ceiling counts files. Cost is what matters and seconds are the right unit,
since half the board's time sits in about an eighth of its files. Per-guard
seconds were unavailable until 8 December 2026 because the hook's durations
retention was built for the monolithic board and went blind when chunking became
the default: the chunked runner's summary function kept only the counted tail,
so each chunk's durations table was discarded before the hook could find it. The
last retained table is dated 6 December 2026 and its header reads
`guards=378 exit=0`, a monolithic run.

That capture is repaired in the same batch as this note. A seconds ceiling
becomes derivable from the next board and should replace the ceiling of 383 files then.

## What is deliberately not mechanised

The policy of verifying with the chunked runner and committing once, rather than
using `git commit` as the verification loop, is recorded as a policy and is not
enforced by code. No predicate distinguishes a verification attempt from a
landing attempt without guessing at intent, and shipping a rule nothing can
reach is the failure the additive standard names. It is stated here so that its
absence is visible rather than assumed.

The tier split is also not decided here. A commit gate measured in minutes, an
experiment gate run once before a run, and the full suite on a schedule is the
established industry shape, and the measured consequence is that scoping alone
does not reach it: the harness-guarding subset is 177 files, which is about 55.75
minutes at the current per-file cost. That decision changes when a live gate
refuses, so it goes to the free panel before it lands.

Written under CDSFL note standard v2.0 (26 November 2026).
