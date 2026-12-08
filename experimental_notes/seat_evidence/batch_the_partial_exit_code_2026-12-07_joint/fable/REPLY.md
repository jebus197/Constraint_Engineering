<!-- VERBATIM SEAT REPLY. Not my prose. Byte-exact as the seat returned it, from bench/logs/batch_the_partial_exit_code_2026-12-07_joint/fable.json field `response`, which is UNTRACKED because bench/logs/** is gitignored, so this file is the only durable copy a clone can reach. It lives under experimental_notes/seat_evidence/ because hooks/pre-commit excludes that path from the note lint: the standard governs MY writing, and editing a seat's words to satisfy it would destroy the thing being recorded. Seat fable, model route fable, 40 tool calls, 596.2 s, 16695 characters. -->

# Joint round reply, `fable` seat: the partial exit code, and the owed half

The repair to `run_exit_code` is sound as a pure function, but the board still exits 0 on a run whose own tail reports a failed test. I reproduced that against the stamped runner and repaired it in the tree. I ran 3 passes; the third produced nothing new above threshold.

How the runs were made: the runner hard-codes `REPO` to the live tree, so every leg below ran the real `main()` against a scratch git repository through `/tmp/fable_jr/driver.py`. Three names were redirected: `REPO`, `OUT_OF_TREE_INPUTS`, and `group_rss_mib` (the sandbox forbids `ps`). I did not run the full suite, the mutation harness, or the existing subprocess tests in the guard file, because those drive the hard-coded live path.

## PART 2

### Finding 1

1. `finding`: `scripts/chunked_suite_2026-11-30.py::main` passes this leg's `red` to `run_exit_code`, while the COMPLETE declaration and tail come from `stitched_counts`, so a green leg that completes coverage over an earlier leg's known-red chunk exits 0.
2. `verdict`: UPHELD
3. `reasoning`:
   - `coverage_gap` counts a failed chunk as a known outcome, so a red row does not make the run partial.
   - `run_exit_code` therefore receives `partial=False` and `red` from this leg only.
   - `hooks/pre-commit` honours an explicit `CDSFL_CHUNK_START` and keys the commit on the exit code.
   - Any `CDSFL_CHUNK_ONLY` re-check of a green chunk after a red sweep at the same digest takes the same route.
4. `falsifier`: `bash /tmp/fable_jr/two_legs.sh` (scratch; the committed form is `python3 -m pytest -q -p no:cacheprovider bench/tests/test_a_banked_red_reaches_the_exit_code_2026-12-07.py`)
5. `falsifier_output`, at the stamped `b972bdf4a14a4c09`:
```
=== LEG 1: start 1, pauses at red chunk 2
chunk   2/3      0.5s  ...  rc=1  1 failed in 0.09s
CDSFL_PARTIAL_RUN=1
EXIT_CODE_OF_MAIN 1
=== LEG 2: SAME tree, operator position CDSFL_CHUNK_START=3
chunk   3/3      0.5s  ...  rc=0  1 passed in 0.08s
COVERAGE COMPLETE: 3 of 3 chunk(s) have a known outcome at source digest 6108ace9d1265a57 (this leg ran 1)
CDSFL_PARTIAL_RUN=0
CHUNKED AGGREGATE of 3 real pytest runs:
1 failed, 2 passed in 1.52s
EXIT_CODE_OF_MAIN 0
```
   After the repair, leg 2 prints the same tail and `EXIT_CODE_OF_MAIN 1`. With the wiring reverted (call kept, result discarded): `2 failed, 11 passed`. Restored: `13 passed`.
6. `fix`: `scripts/chunked_suite_2026-11-30.py` (now `7dfd8154876f6154`): new pure `red_for_exit(leg_red, stitched)`, wired at the one point where `main` adopts the stitched totals. It takes the `max`, so it can only raise the count. New guard file `bench/tests/test_a_banked_red_reaches_the_exit_code_2026-12-07.py`: 13 tests, including a 2-leg run of the real `main()` and a pin that an all-green same-digest stitch still exits 0.
7. `refutation_condition`: the two-leg script printing `EXIT_CODE_OF_MAIN 1` for leg 2 at the stamped digest.
8. `severity`: CRITICAL on this harness's 2-valued scale (CRITICAL / NON_CRITICAL). The domain declares no consequence scale of its own, so it inherits the application's: a commit landing on a known-red chunk is the same consequence class as the defect this round repairs.
9. `strongest_disagreement_with_this_brief`: "0 of 24 partial cases return 0" and the z3 equivalence are checks over the function's own 5 inputs. They cannot show that `red` is the right red. This module's own docstring for `session_ended_early` already records that an enumeration over a predicate's inputs cannot test its sufficiency.

### Finding 2

1. `finding`: the fail-closed default `_partial = True` in `main` is read on no path.
2. `verdict`: UPHELD (it is unreachable)
3. `reasoning`:
   - The only assignment that matters is unconditional and at the top level of the `with` body.
   - No `return` or `try` in `main`'s own frame precedes it, and the file handle's `__exit__` suppresses nothing.
   - Every path to the final `return` therefore passes through the assignment; any other path leaves by exception.
   - Without the default, a future path that skipped the assignment would raise `UnboundLocalError`, which also exits non-zero. So the default buys nothing on the exit code and would turn a programming error into a quiet refusal with no reason.
   - The mutation "default becomes fail-OPEN" is caught only by `test_partial_is_bound_fail_closed_before_the_log_block`, which asserts the text exists.
4. `falsifier`: an inline AST walk over `main` (in my transcript, not saved as a file).
5. `falsifier_output`:
```
unconditional top-level `_partial =` inside the with-body at statement index: [28] of 34
return/try nodes in main's own frame, inside the with-body BEFORE that assignment: 0
statements between the with-block and main's final return: ['Expr', 'Return']
reads of `_partial` between the default and the with-block: 0
```
6. `fix`: NONE. Removal needs a committed measurement under the additive standard, and that is your call; I recommend removing the default and its text-only test together.
7. `refutation_condition`: any execution in which `run_exit_code` receives `partial=True` without the assignment at statement 28 having run.
8. `severity`: NON_CRITICAL, same scale.
9. `strongest_disagreement_with_this_brief`: "56 of 56 caught" counts this mutation as caught, but a text-presence test catching a text mutation is not evidence the line does anything.

### Finding 3

1. `finding`: after a source change, the repaired gate makes the `auto` resume leg a guaranteed refusal, and the next `auto` leg restarts from chunk 1 (`scripts/chunked_suite_2026-11-30.py` with `scripts/cy_resume_2026-12-01.py::resume_point`).
2. `verdict`: UPHELD
3. `reasoning`:
   - After a fix the digest moves, so chunks 1 to k-1 have no outcome at the new digest. The resume leg from k cannot complete coverage and refuses.
   - That leg records no failure, so `auto` then resolves to chunk 1 and re-runs k to N a second time at the same digest.
   - On 4 chunks with a pause at 3: 3 + 2 + 4 = 9 chunk runs and 2 refused commits. The sound minimum is 3 + 4 = 7 and 1 refusal.
   - Question 6: per-chunk invalidation is not derivable. On the board's own population (384 files, 64 chunks of 6), 55 chunks hold a runtime-deriving guard: 0.859375, Wilson [0.753837, 0.924214] (script's formula, statsmodels, and Wolfram Language agree), Clopper-Pearson [0.749763, 0.933626]. The 9 remaining chunks are an upper bound, because a file with no `glob` can still import changed source.
   - So the ruling and the measurement are in real tension for a source change, and in none where the source does not move (a flaky or environmental failure), where the stitch works and still exits 0.
   - What the ruling can still buy after a source change: the failing chunk runs first, and no chunk runs twice at one digest.
4. `falsifier`: `bash /tmp/fable_jr/resume_legs.sh` and `python3 scripts/can_a_resumed_suite_be_recorded_2026-12-06.py`
5. `falsifier_output`:
```
=== LEG 2 (auto) after the FIX to chunk 3's file: digest moved
[cy] CDSFL_CHUNK_START=auto -> chunk 3  (1 failing chunk(s) [3] from the chunked runner's own log)
NOT RECORDABLE at source digest 9807c443e8b8d963: 2 of 4 chunk(s) have no outcome ...: 1-2
EXIT_CODE_OF_MAIN 1
=== LEG 3 (auto), nothing changed
[cy] CDSFL_CHUNK_START=auto -> chunk 1  (... this is a FULL re-run, not a resume)
chunk 1/4 ... chunk 2/4 ... chunk 3/4 ... chunk 4/4
COVERAGE COMPLETE: 4 of 4 chunk(s) ...
EXIT_CODE_OF_MAIN 0
```
```
chunks of 6                    : 170
chunks holding >=1 such guard  : 149 = 0.876471
  Wilson 95%                   : [0.818536, 0.917767]  2 routes agree to 0.000e+00
chunks a diff CAN clear        : 21 = 0.123529
```
6. `fix`: NONE delivered. The proposal is that a resume leg which finishes k to N with no pause continues into the chunks below k that have no outcome at the current digest. I did not build it: it rewrites the loop the mutation harness pins by text, and I could not run that harness here. It needs a board, and its advantage is the 9-against-7 count above.
7. `refutation_condition`: the resume script showing leg 2 exit 0, or leg 3 starting above chunk 1.
8. `severity`: NON_CRITICAL, same scale: it costs time and a refused commit, and produces no false verdict.
9. `strongest_disagreement_with_this_brief`: the script named for question 6 measures the suite population (1015 files), while the gate that now refuses is the board (384). Also, `coverage_gap`'s message hard-codes "149 of 169 = 0.881657" and the producer now prints 149 of 170 = 0.876471.

### Finding 4

1. `finding`: with `partial` wired to the exit code, a board whose every test is green refuses on every run if any guard leaves a non-ignored artefact whose content varies (`suite_record.py::source_digest` uses `git status -uall` and `OUT_OF_TREE_INPUTS`).
2. `verdict`: UNDECIDED
3. `reasoning`:
   - The mechanism is demonstrated in scratch; whether the live board has such a guard is not measured.
   - The staged tree holds no post-repair log of a 64-chunk board reaching `COVERAGE COMPLETE`. The last two exit-0 ledger rows (16:06 and 19:18 UTC) predate the 20:17 repair.
   - A concurrent write to the memory folder during a board lasting hours moves the digest the same way.
   - Before the repair this cost only recordability. Now it costs the commit, and no failing test is named.
4. `falsifier`: `bash /tmp/fable_jr/drift.sh`
5. `falsifier_output` (3 consecutive boards, identical apart from the digest):
```
chunk 1/3 ... 1 passed   chunk 2/3 ... 1 passed   chunk 3/3 ... 1 passed
NOT RECORDABLE at source digest 5276ab6b2ce0c441: 1 chunk(s) have UNKNOWN outcomes ...: 2; 1 of 3 chunk(s) have no outcome ...: 1
EXIT_CODE_OF_MAIN 1
```
6. `fix`: NONE. The deciding step is one clean first-leg board on the live tree through the hook, reading its `COVERAGE COMPLETE` or `NOT RECORDABLE` line. I could not run it.
7. `refutation_condition`: a post-repair board log on the live tree showing `COVERAGE COMPLETE: 64 of 64` on a first leg.
8. `severity`: NON_CRITICAL until that board is run. If it shows `NOT RECORDABLE`, the gate refuses every commit and this becomes CRITICAL.
9. `strongest_disagreement_with_this_brief`: the evidence listed (48 of 48, z3, 56 mutations, 2503 tests) is all at or below the pure function. None of it shows the repaired gate can still say yes on the real board.

## PART 1

**1. Where we disagree, and who is wrong.**

- **Claim 1: I was wrong and `cc2` is right.** I wrote UPHELD and "no other caller of `call_codex` is on the runner's path". That is true and beside the point: `bench/decomposed_dispatch._decomposed_codex` spawns `codex exec` without going through `call_codex`. Re-run at the current tree with `python3 /tmp/fable_jr/f_cc2_claim1.py` (`subprocess.run` stubbed, marker set):
```
AssertionError: FALSIFIED: _decomposed_codex spawned `codex exec` under the tripwire marker
```
  It is still unrepaired. It is contained today only because `CDSFL_CODEX_EXEC_COVERED` defaults off and no shipped config has a codex primary.
- **Claim 4: each of us was half wrong.** `cc2` left the root-ordering regression as an untested hypothesis; I executed it. But `cc2` found that a HISTORICAL heading quotes the superseding block's date. I missed that, and my landed `_state_heading_instant` kept `max(found)`. At the current tree:
```
cc2: historical heading QUOTING a later date     -> picks OLD
fable: same-day tie, newer LAST                  -> picks NEW
fable: ISO-T heading newest                      -> picks NEW
```
  On the real file, 9 of 93 headings carry a later quoted instant: 0.096774, Wilson [0.051752, 0.173787], Clopper-Pearson [0.045214, 0.175773]. I repaired it in `scripts/cdsfl_recover.py` (`return found[0]`) with 3 new tests in `test_the_compaction_resume_reaches_current_state_2026-12-07.py`. Reverted to `max`: `3 failed`. Restored: `18 passed, 2 deselected`. The block chosen on the real file is line 30 under either rule.
- **Claims 2, 3, 5:** no disagreement on verdicts. The C2 repairs are the same rule under two names, and mine is the one in the tree.

**2. What each missed.**

| | `cc2` found, I missed | I found, `cc2` missed |
|---|---|---|
| Claim 1 | second spawn site; the committed test the loosening contradicted | probe accepting any "PAID DISPATCH" message; unmarked wrapper |
| Claim 2 | — | `stamp_block` ignoring `repo`; 402 of 629 tickets with no severity |
| Claim 4 | quoted-date `max` | root-ordering regression (executed); ISO-T headings |
| Claim 5 | stale STATUS lines; B306 "immediately" against deferred wiring | stale spoken file; B289's words |

**3. Does each other's evidence still decide the same way?**

- `cc2`'s second spawn site: yes, still FALSIFIED (above).
- `cc2`'s "suite red by construction": no longer. The spend-gate, codex-probe and C2 files give `70 passed`, because coverage now defaults off.
- My C2 and codex-probe repairs: landed, inside that same `70 passed`.
- My Claim 4 root regression: `_resolve_repo_root` is in the hook. I did not re-run the 94-second falsifier.
- My observed `does_the_paid_tripwire_still_refuse` help-test failure: still `1 failed`.

## WHERE I DISAGREE

- **With the brief:** the repair is presented as closing the exit-code defect. It closed one of two terms; `red` had the same disease as `partial`.
- **With the brief's evidence:** nothing dispatched shows the gate accepting a real board after the change (Finding 4). A gate that now refuses more needs its accept path executed as well as its refuse path.
- **With my own blind-round Claim 1 verdict:** UPHELD was wrong in scope, and `cc2`'s REFUTED stands.
- **With "56 of 56 caught":** one of the 5 new mutations targets a line no execution reads.
- **On the two-sided gate:** I do not think it needs review here. The false green in Finding 1 reaches a commit, not a convergence record.

## Composability

`red_for_exit` and `run_exit_code` are one fix in two terms, not a composition. The Finding 3 proposal is independent of both and should be judged alone on its chunk-run count.

## Changed files (sha256, first 16)

```
7dfd8154876f6154  scripts/chunked_suite_2026-11-30.py
c0bf575055f54c46  scripts/cdsfl_recover.py
a7f6cbc54907140f  bench/tests/test_a_banked_red_reaches_the_exit_code_2026-12-07.py   (new)
f4f17496d6568a52  bench/tests/test_the_compaction_resume_reaches_current_state_2026-12-07.py
```

Targeted run across the touched guards: `35 passed, 5 deselected`.

Limits:
- My new tests are not in the mutation harness's single `GUARD` file, so the harness does not yet see a reversal of `red_for_exit`.
- `scripts/why_board_cost_grows_2026-12-07.py` prints Wilson and Clopper-Pearson with stated route agreement and 0.771487 as claimed; I did not audit it beyond that.
- The scratch scripts under `/tmp/fable_jr` will not survive teardown; the committed tests reproduce Finding 1 and the Claim 4 repair.

TRIAGE | stitched red from an earlier leg does not reach the board exit code | severity=CRITICAL | escalate=NONE | why=a COMPLETE run printing 1 failed, 2 passed exited 0 at the stamped runner; repaired with red_for_exit and a 2-leg test
TRIAGE | fail-closed default _partial = True is unreachable | severity=NON_CRITICAL | escalate=NONE | why=AST walk shows no path reads it and an unbound name would exit non-zero anyway; guarded only by a text-presence test
TRIAGE | resume after a source change is a guaranteed refusal then a restart from chunk 1 | severity=NON_CRITICAL | escalate=NONE | why=9 chunk runs and 2 refusals against a sound minimum of 7 and 1; per-chunk invalidation not derivable, 55 of 64 board chunks derive at runtime
TRIAGE | no executed evidence the repaired gate accepts a real first-leg board | severity=NON_CRITICAL | escalate=NONE | why=a green board with a varying non-ignored artefact refused 3 of 3 runs in scratch; live board not measured, hesitated because it becomes CRITICAL if the live board shows NOT RECORDABLE
TRIAGE | _decomposed_codex still spawns codex exec under the tripwire marker | severity=NON_CRITICAL | escalate=NONE | why=cc2's blind-round finding re-executed and still FALSIFIED; contained only by the coverage switch defaulting off
TRIAGE | _state_heading_instant dated a heading by the latest quoted instant | severity=NON_CRITICAL | escalate=NONE | why=cc2's finding survived my landed repair; 9 of 93 real headings affected, chosen block unchanged today; repaired and tested
TRIAGE | coverage_gap message hard-codes 149 of 169 while the producer prints 149 of 170 | severity=NON_CRITICAL | escalate=NONE | why=a typed figure in a refusal message has drifted from its producer and names the suite population on a board refusal