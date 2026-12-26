# The Pre-B20 Landing Board: Green, and What It Cost

7 December 2026, 16:11 GMT

## Summary

The agreed batch of 8 items landed as commit `4298de2d` on the branch
`sim/shakedown-2026-09-29`, 81 files, pushed and in sync with its remote. The
pre-B20 landing board passed as a full pass: 64 of 64 chunks hold a known
outcome at one source digest, `e46cfc444056bcc2`, with `CDSFL_PARTIAL_RUN=0`,
aggregating 6613 passed, 26 skipped and 3 xfailed across 64 real pytest
invocations. The project is now at the start of the bounded orchestrator run,
entry B20, and that run has NOT been launched.

2 figures pinned in the project's own instruction file are refuted by this
board, and 1 of them is a refutation this session itself published. Both are
ticketed rather than repaired, because the batch's brief was frozen long before
they were found.

## What the board actually did

| quantity | value | source |
|---|---|---|
| total board | 10120 s = 168.666667 min = 2.811111 h, exit 0 | `.cdsfl_tmp/precommit_durations.jsonl` |
| chunked aggregate | 7127.35 s over 64 real pytest runs | the chunker's own summary line |
| ladder plus non-chunk board | 2992.65 s = 49.8775 min, 0.295716 of the board | difference, 2 routes agreeing to 0.00e+00 |
| tests | 6613 passed, 26 skipped, 3 xfailed, 0 failed | chunked aggregate |
| peak memory | 922.9 MiB against a derived ceiling of 1151.2 MiB | chunker |
| chunks bisected for memory | 0 | chunker |
| files memory-bound alone | 0 | chunker |
| files hung alone | 0 | chunker |
| chunks that aborted with no summary | 0 | chunker |
| board population | 382 declared guard files of 1015 in `bench/tests/` | `hooks/pre-commit` |

`CDSFL_CHUNK_START=1` was forced by the landing runner rather than left at
`auto`. That choice is load-bearing and is explained under the critical finding
below.

## The 8 items, as landed

1. **A disabled refusal now needs a replacement.** `takes_no_arguments=False` in
   `scripts/the_ds_vocabulary_mutations_2026-10-30.py` was justified by a `--kind`
   flag that belongs to its subject, not to it: by AST, `sys.argv` 0 occurrences,
   `ArgumentParser` 0 occurrences. The canonical detector
   `scripts/a_disabled_refusal_needs_a_replacement_2026-12-07.py` is correct on
   13 of 13 constructed cases, and finds 6 of 917 call sites disabling the
   refusal with 6 of 6 replacing it. Its guard IMPORTS the detector rather than
   restating it, because the 2 hand-written copies had disagreed on 4 of 11 cases.
   Status: COMMITTED and ENABLED.
2. **An unknown flag is rejected before a positional session id** in
   `scripts/ffafp_liveness_check_2026-09-22.py`, which previously read `--oops` as
   a session name. Status: COMMITTED and ENABLED.
3. **The paid-dispatch refusal in `codex_exec` is probed, not assumed.**
   `codex_exec_refusal_is_live()` substitutes a sentinel for `mod.call_codex`,
   restores it in a `finally` block, and requires both `PAID DISPATCH` and
   `codex_exec` in the raised message. Coverage is opt-in and defaults OFF behind
   `CDSFL_CODEX_EXEC_COVERED=1`. Status: COMMITTED, deliberately NOT ENABLED,
   pending the founder's ruling on `qs:366f5e4d1804`, the question of whether
   B20's dry-run arm needs a green suite record or only a probed `codex_exec`
   refusal.
4. **C2, the rigour guard of the FFAFP work-queue bound, was built; it did not
   previously exist.** C1, the churn bound, was already enforced as a digest;
   C2 existed only as prose. `reopen_required(brief)` and `panel_reopen_ok()` now
   refuse a dispatch with return code 9. 2 wrong versions were built first and
   both were caught by execution: keying on a ticket's `created` field would have
   refused every dispatch, since 25 of 28 B20-blocking tickets carry no `created`
   value, 0.892857; keying on the raw row index would have refused none, since
   the row index is arrival order and 28 of 28 were labelled in a later row than
   they arrived. Status: COMMITTED and ENABLED.
5. **The compaction resume reaches current state.** `hooks/compaction_watch.py`
   took its repository root from a candidate list that a set environment variable
   did not constrain, so a resume could land in the wrong tree. The first guard
   written for this re-typed the hook's candidate list instead of calling it, and
   would have pinned the defect as required behaviour; the committed version
   executes `_resolve_repo_root`. Status: COMMITTED and ENABLED.
6. **The pre-board ladder is wired, before the pre-B20 board, on the founder's
   ruling.** Entry B306, the layered-testing tier split, carried an escalation:
   entry B216, whether the pre-board ladder selects the guards that refuse. The
   recommendation was to defer the wiring until after the board; the ruling was
   the single word "Before." It is wired as the 6th guard of `hooks/pre-commit`
   and the declared board population moved from 378 to 382. Status: COMMITTED and
   ENABLED.
7. **The board now runs chunked.** `scripts/chunked_suite_2026-11-30.py` already
   existed and `CDSFL_CHUNK_FILES` had 12 call sites, all of them tests and 0 of
   them production, which is the additive standard's symmetric failure: an
   addition nothing reached. The monolithic invocation is KEPT, exactly once, at
   column 0, because 4 instruments anchor on that literal, and
   `CDSFL_BOARD_MONOLITHIC=1` restores it. Status: COMMITTED and ENABLED.
8. **3 rulings of 7 December 2026 are recorded on every surface that asks.**
   Entry B235, whether the shakedown branch merges to main: merge AFTER the
   orchestrator run. Entry B289, the free panel's refuted claim. Entry B306, the
   layered-testing tier split. Decisions owed to the founder moved from 28 to 25.
   The amendment to entry B306 had itself stated that the ladder wiring was
   sequenced after the board and that the founder had endorsed that ordering; he
   had ruled the opposite, and the entry now records the refusal of the
   recommendation rather than an endorsement of it. Status: COMMITTED.

Mutation coverage across the batch: 21 of 21 red across 3 harnesses, 6 plus 5
plus 10. Panel records:
`experimental_notes/Panel_The_Eight_Items_FULL_RECORD_2026-12-07.md`, free seats
`cc2` and `fable` only, `PANEL_ONLY` unset, 0 paid dispatch.

## The critical finding, OBSERVED, and deliberately not fixed in this batch

`scripts/chunked_suite_2026-11-30.py:1378` returns

```python
return 0 if (red == 0 and not aborted and not membound
             and not hung) else 1
```

**Partiality is absent from that condition.** `hooks/pre-commit:1628` sets
`CDSFL_CHUNK_START="${CDSFL_CHUNK_START:-auto}"`, and `auto` resolves a resume
point. Composed, a resumed landing board can return 0 having never run chunks 1
to 51 at the digest being committed. Filed as `pf:19c0fc94e3db`, the chunked
board exiting 0 on a partial run, CRITICAL and blocking B20.

It was NOT repaired in this batch, because making the commit gate refuse a
partial green changes WHEN A LIVE GATE REFUSES, and that class goes to the free
panel regardless of size. For this landing the exposure was closed by forcing
`CDSFL_CHUNK_START=1` and reading the chunker's own coverage line, which reported
`COVERAGE COMPLETE: 64 of 64` at a single digest. That is an operator action
under verification, not a fix.

## 2 pinned figures are now refuted, including one of this session's own

`.claude/CLAUDE.md` states that the longest commit board ever recorded is 3313 s
= 55.22 min, that the number reaching 3 hours is 0, and on that basis reports the
central claim of the Layered-Testing advisory REFUTED.

This board ran 10120 s = 2.811111 h. That is 3.054633x the pinned maximum and
0.937037 of 3 hours, short by 11.33 min. The 3-hours claim remains literally
false and is now within 6.3 per cent of true, so the refutation has to be
RESTATED rather than repeated. Filed as `pf:a53503385f98`, 2 pinned board-cost
figures refuted by this board.

Re-measured from the committed producer
`scripts/what_the_commit_gate_actually_costs_over_time_2026-11-08.py` over 162
determinate rows, with 41 rows under 120 s named and excluded as indeterminate:

- mean 2638.962963 s, sd 1622.144669, median 2428.0 s, max 10120 s
- refuses 90 of 162 = 0.555556, Wilson [0.478631, 0.629906], Clopper-Pearson
  [0.475536, 0.633505], the 2 routes of each agreeing to 0.00e+00 and 1.943e-15
- expected boards to land 1 batch = 2.250000, agreeing across a closed form,
  mpmath and `scipy.stats.geom.mean` to 0.00e+00
- expected cost to land 1 batch = 1.649352 h

The ledger is unversioned and grew by 3 rows today, so every figure above goes
stale on the next board and must be re-derived from the producer before being
quoted again.

## The estimate that was wrong, and where

An estimate of about 133 min was given for this board before it ran. The board
took 168.666667 min: 1.268170x the estimate, a miss of 35.666667 min.

The error is localised and is not in the chunk model. The chunked half was
predicted at 7187.00 s against 7127.35 s observed, a relative error of 0.008369.
The ladder and non-chunk portion was predicted at 803 s and measured at
2992.65 s, 3.726837x under. The existing ticket `pf:217da209ecbd`, the pre-board
ladder's green cost of 803 s, has been restated with the measured figure; its
identity was asserted unchanged after the restatement.

## What the day cost, and what chunking bought

3 boards ran on 7 December 2026: 1008 s exit 1, 4872 s exit 1, and 10120 s
exit 0. Total 4.444444 h. 2 refusals followed by 1 green is close to the
2.250000 boards per batch the measured refusal rate predicts.

8 board failures were located and cleared during the day, each named by its
chunk rather than by a board that names nothing. A monolithic board re-pays its
whole cost per retry; the chunker re-pays 1 chunk. On the day's own figures a
monolith facing 8 serial failures would have needed 9 passes.

2 of the day's failures are worth recording because neither was in the subject
code. Chunk 52 failed on a stale spoken copy of the morning report, generated at
08:14 and orphaned by an edit to the task list at 11:17; regenerating it took
0.86 s to verify. Chunk 62 failed on a triage label written at 04:20: a gate
refusal had been labelled FALSE_POSITIVE, which a board guard replays as a
promise that the gate now allows the refused shape, and it does not. The label
was corrected to ACCEPTED_LIMIT, matching the reason already written in the row's
own field. The gate predicate was not touched, 12 of 15 correct refusals still
hold, and 0 are now allowed and unexplained.

## A new finding, OBSERVED on this board, recorded and parked

`scripts/cdsfl_sv.py:1426` appends a completion row to the TRACKED file
`bench/tickets/sv_completions.jsonl` AFTER `sv_postconditions.check_all` has
already certified "working tree clean". The row it writes says `"clean": true`,
which is true when measured and false at the very next statement. Observed live at
16:06:51 GMT: `git status --porcelain` returned exactly 1 path, that file.

Traced by execution rather than by reading: `batch_source_digest()` returns
`(None, 0)` against the dirty tree, because `_BATCH_EXCLUDE` at
`bench/confer_maths_panel_2026-09-05.py:1841` filters `bench/tickets/` by name,
so the C1 panel digest is unaffected; and `_git("add", "-u")` at
`scripts/cdsfl_sv.py:1253` stages the row on the next save, so the condition
self-heals. The window is bounded to 1 tracked path between a finished save and
the next. This is the recorded shape "a guard can write to the live file it
guards". Filed as `pf:778bd4819602`, sv dirtying the tree it has
just certified clean, NON_CRITICAL and not blocking.

A candidate prior instance exists and is explicitly NOT confirmed: the row dated
1 December 2026 records `"clean": false` with `failed: ["working tree clean"]`.
Whether that save failed its own postcondition because of its predecessor's row
has not been established.

## What this decides, and what it recommends

**Decision 1. The branch is pushed and main is untouched.** `origin/sim/shakedown-2026-09-29`
equals local HEAD; the public `main` is 655 commits behind and still shows none
of this work. Entry B235, whether the shakedown branch merges to main, is ruled:
merge AFTER the orchestrator run. Recommendation: hold the merge, which is the
SIMPLEST SUFFICIENT action, since no measurement shows an earlier merge dominates
on any named property and the additive standard's removal clause requires such
a measurement.

**Decision 2. The 2 refuted figures are restated, not re-refuted.**
Recommendation: repair `.claude/CLAUDE.md` in the next batch rather than this
one. This follows the ADDITIVE standard in its symmetric form: the repair is a
documentation change wired to no gate, so landing it behind its own board would
cost an expected 1.649352 h of an 8-core machine to change prose that no
mechanism reads. Stale documentation is a defect of equal standing to stale code,
so it is ticketed and ordered, not dropped.

**Decision 3. The partial-green exit is the next batch's first item.**
Recommendation: a single fix in the chunker's exit condition, in preference to a
composed fix that also changes `hooks/pre-commit`'s default from `auto` to `1`.
COMPOSABILITY requires a committed measurement showing the composed form
dominates either part alone on a named property, and no such measurement exists;
where a single fix performs as well, the single fix is preferred. The composed
form would additionally remove the resume capability the founder asked for across
3 days, which the additive standard forbids without a measurement that something
better renders it redundant.

## Status

The bounded orchestrator run, entry B20, has NOT been launched and is not to be
launched without the founder's explicit instruction. The stated goal of reaching
the start of B20 by the end of the morning was not met; the start of B20 was
reached at 16:06 GMT.

25 decisions remain owed to the founder, the first of them `qs:366f5e4d1804`,
whether B20's dry-run arm needs a green suite record or only a probed
`codex_exec` refusal. The probe for it is built and switched off pending that
ruling.

Written under CDSFL note standard v2.0 (26 November 2026).
