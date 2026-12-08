# Joint panel round, the chunked board's exit code: FULL RECORD

7 December 2026, 21:12 GMT

This file holds the COMPLETE, UNEDITED replies of both free panel seats to the
joint round `batch_the_partial_exit_code_2026-12-07_joint`, together with the
independent reproduction of their central finding. It exists because this
project's standing rule is that external review findings are recorded in full
and unfiltered, with file and line references intact, and are never summarised
in place of the full output.

## What the round was

A joint round. Its parent, `batch_the_eight_items_2026-12-07`, was blind: each
seat answered without seeing the other, which leaves a verdict nobody has
contradicted. The joint half was owed and this round discharges it. Recorded
topology: kind `joint`, parent `batch_the_eight_items_2026-12-07`, seats `cc2`
and `fable`, 0 paid seats.

The round also carried a new subject: a repair made earlier the same day to
`scripts/chunked_suite_2026-11-30.py`, which wired a run's coverage verdict
into the board's exit code. A change to when a live gate refuses goes to the
panel regardless of size.

Round wall-clock 616.2 s. `cc2` returned 14239 characters over 38 tool calls in
467.0 s; `fable` returned 16695 characters over 40 tool calls in 596.2 s. The
canonical tree was re-hashed across 7900 tracked files and was unchanged.

## The central finding, and it was mine to have caught

Both seats found, independently and in nearly the same words, that the repair
closed 1 of 2 terms. `main` computed `red` from THIS LEG's totals while the
COMPLETE verdict and the printed tail come from `stitched_counts` across legs.
A failure is a KNOWN outcome by `coverage_gap`'s own design, so a red chunk
does not make a run partial. The consequence is a board that prints a failed
test and exits 0.

Both seats also made the same criticism of the verification that preceded it:
the z3 equivalence proof and the 48-combination enumeration are checks over
`run_exit_code`'s own 5 inputs. They establish that the function treats its
arguments correctly. They cannot establish that `red` is the right red, because
the defect is in what is passed rather than in what is done with it.

### Reproduced independently before either proposal was adopted

Driven against the real `coverage_gap`, `stitched_counts` and `run_exit_code`,
with a temporary ledger and no write to the repository:

```
after leg 1 (chunks 1 and 2 banked, chunk 2 RED):
  gap = '1 of 3 chunk(s) have no outcome at source digest deadbeefdeadbeef: 3'
after leg 2 (chunk 3 banked green, SAME digest):
  gap      = ''   <- empty means COMPLETE
  stitched = {'passed': 60, 'failed': 1}   covered = 3 of 3

partial               = False
leg_red (this leg)    = 0
stitched failed/error = 1
run_exit_code(...)    = 0
the tail this leg prints = 1 failed, 60 passed

assignments to `red` in main(): 1
  line 1273: red = totals.get('failed', 0) + totals.get('error', 0) + totals.get('errors', 0)
any of them derived from the stitched totals `_st`? NO
```

### The repair adopted, and the measurement after it

A single pure function `red_for_exit(leg_red, stitched)` returning the maximum,
wired at the one point where `main` adopts the stitched totals, plus `red_of`
for the 3 key spellings pytest has used. `fable` stated that this and
`run_exit_code` are 1 fix in 2 terms rather than a composition, so no
composability claim is made.

```
BEFORE: run_exit_code(red=0) = 0
AFTER : red_for_exit(0, stitched) = 1 -> run_exit_code(red=1) = 1
ACCEPT PATH UNCHANGED: red_for_exit(0, {'passed': 60}) = 0 -> exit 0
A POORER STITCH CANNOT LOWER THE VERDICT: red_for_exit(3, {'passed': 9}) = 3
red_of({'errors': 2, 'error': 1, 'failed': 4}) = 7
```

Both seats also found that the fail-closed default `_partial = True` was read on
no path, and that the mutation covering it was caught only by a text-presence
test. It has been removed, and a test now asserts that it stays removed while
the unconditional assignment it shadowed is still present.

---

## THE SEATS' REPLIES, COMPLETE AND BYTE-EXACT

Both replies are reproduced below in full, unedited, inside verbatim
regions. A FULL RECORD that pointed at its replies instead of carrying
them would satisfy a name check and defeat the directive it serves, and
`test_panel_rounds_have_a_full_record_2026-09-11.py` refuses exactly
that -- it caught an earlier draft of this file which did point rather
than reproduce. The markers are the project's own mechanism:
`scripts/note_vagueness_lint.py` exempts what sits between them,
because the note standard governs what this project WRITES and not a
record of what another model wrote.

### Seat `cc2`, complete reply

Model route as recorded: `cc2`. 38 tool calls, 467.0 s, 14239 characters.

<!-- verbatim-begin: cc2 -->

# `cc2`, joint round: the chunked board's exit code, and the half owed from the blind round

**Bottom line.** The partial-exit repair works for what it was built to fix. It still lets one false green through, and the cause is a different variable from `_partial`. I demonstrated it with the real ledger functions and the real `run_exit_code`, wrote a fix into the tree, and tested it, including a mutation check. The fail-closed default can never be reached.

- **Passes run:** 3 on Part 2: exit-code inputs, resume sequences, reachability of the default. The third found nothing new above threshold, so I stopped there.
- **Not done:** I did not run the full suite.
- **Could not re-check the brief's 56 of 56:** the project's mutation harness refuses in this sandbox. Its baseline is red from 7 environmental failures (`ps` is not permitted and there is no git), so it never starts mutating.

## PART 1: the owed joint half

**Where the 2 blind verdicts disagree, decided by execution.**

*Claim 1.* I said REFUTED. `fable` said UPHELD with 2 holes. `fable` decided "no other caller of `call_codex` is on the runner's path". That search was too narrow: `bench/decomposed_dispatch.py:_decomposed_codex` spawns `codex exec` itself and never goes through `call_codex`. I re-ran my evidence at the current tree, with `subprocess` stubbed so nothing can bill:
```
$ python3 /tmp/fx_cc/claim1_decomposed.py
raised: Stop stubbed spawn
spawned: [['codex', 'exec']]
FALSIFIED: codex exec spawned while the paid tripwire marker was set
```
- The current probe (`scripts/suite_record.py:804`) replaces only `call_codex`, so it cannot see this spawn site.
- My Claim-1 verdict still holds at the current tree, and my repair never landed: it went to `/tmp/s5` scratch, which was destroyed.
- Both of us agree the hole is not live with the default configs, because no config uses `codex_exec` as a primary.
- I did not re-run the path through the runner's `_multiturn_fallback` end to end; that link rests on my parent-round evidence.

*Claim 4.* `fable` found what I missed. I wrote that the root ordering was "not tested, a hypothesis". `fable` executed it: a temporary `CLAUDE_PROJECT_DIR` ran the restore against the real tree in 94.36 s. Its repair is now in the tree (`hooks/compaction_watch.py` digest `a269b3fe`, which matches `fable`'s). `fable` found the same dating gaps I did, plus the ISO-T heading form.

*Claim 2.* No disagreement. We both found that C2 keys on the ticket's first row. My "3 of 28 carry `created`" and `fable`'s "25 of 28 carry none" are the same measurement seen from the two sides.

**Still deciding the same way at the current tree.**
```
$ python3 -m pytest -q -p no:cacheprovider bench/tests/test_c2_reopens_the_batch_2026-12-07.py bench/tests/test_the_compaction_resume_reaches_current_state_2026-12-07.py bench/tests/test_the_codex_exec_refusal_is_probed_2026-12-07.py
FAILED ...::test_the_hook_and_its_repo_copy_are_the_same_file
1 failed, 66 passed in 92.79s
```
- `fable`'s C2 repair (`_ticket_qualifying_since_row_index`, `bench/confer_maths_panel_2026-09-05.py:1963`) and its compaction repair are present and pass.
- The single failure is the inode-identity test, which both seats recorded as environmental.
- `fable`'s orchestrator change did not land: the orchestrator is at the stamped digest `7e23e605`.

**What each of us missed.**
- *I missed:* the compaction-hook regression, `stamp_block`'s ignored `repo` argument, and the stale 2026-12-01 decisions file.
- *`fable` missed:* the decomposed spawn site above, and that the suite is red by construction because `test_a_codex_exec_secondary_route_is_refused` contradicts the loosening.

## PART 2: findings

### F1: a red chunk banked at the same digest can still exit 0

1. **finding:** `scripts/chunked_suite_2026-11-30.py:main` passes this leg's `red` to `run_exit_code`, but a COMPLETE verdict is stitched across legs. A red chunk banked by an earlier leg is therefore declared covered while the exit stays 0.
2. **verdict:** UPHELD
3. **reasoning:**
   - `append_coverage` writes a row for a chunk that finished red, with `unknown=False` (the code's own comment: "a FAILURE IS NOT PARTIAL").
   - `coverage_gap` therefore counts that chunk as covered.
   - `red` is computed only from this leg's `totals`.
   - Sequence: leg 1 at digest D runs chunk 2 red and pauses. Leg 2, at the same D, is started with `CDSFL_CHUNK_START=3`; `hooks/pre-commit` says "an explicit position wins". The gap is empty, `_partial=False`, `red=0`, so the exit is 0. The tail even prints `1 failed`.
   - The brief's z3 equivalence holds, but against a specification whose `red` input is the wrong quantity.
   - Limit: the falsifier mirrors `main`'s 3-line decision, because `main` needs git and a hard-coded REPO path. The AST test closes that gap structurally.
4. **falsifier:** `python3 /tmp/fx_cc/stitched_red.py`
5. **falsifier_output:**
   - Before the fix:
     ```
     gap='' covered=4/4 stitched={'passed': 39, 'failed': 1} partial=False leg_red=0 exit=0
     FALSIFIED: board declares COMPLETE coverage, stitched totals carry a failure, exit 0
     AssertionError: false green
     ```
   - After the fix: `... exit=1` / `OK: stitched red reaches the exit code`
6. **fix:** in the sandbox tree.
   - `scripts/chunked_suite_2026-11-30.py`, sha256 first 16 `5cacfb9f9dce45a6`:
     - new pure function `red_of(totals)`;
     - `red = red_of(totals)`;
     - in the complete branch, `red = max(red, red_of(_st))`.
   - `bench/tests/test_a_partial_suite_cannot_be_recorded_2026-11-30.py`, `f870e12340b36767`: new class `TestAStitchedRedChunkCannotExit0`, 3 tests.
   - Test results:
     - Against the original runner: 10 failed (my 3 plus 7 pre-existing). With the fix: 7 failed, the same 7, all `ps`/git environmental.
     - Mutation check: deleting the `max(...)` line turns `test_main_keys_the_exit_on_the_stitched_red` red (`1 failed, 4 passed`).
   - It is one decision, so there is no composability question.
7. **refutation_condition:** `stitched_counts` excluding red rows, or `coverage_gap` treating a red row as missing. Either would make the gap non-empty in that sequence. Re-run `/tmp/fx_cc/stitched_red.py` against the original file and look for `partial=True`.
8. **severity:** the CDSFL §10 materiality ordering. Category 3, verification-integrity corruption (a false green reaches the commit gate), is at or above its critical level. The repository's `severity` scale gives CRITICAL. It needs an operator-supplied start position, so it is not the default route.
9. **strongest_disagreement_with_this_brief:** "0 of 24 partial cases return 0" proved that partial runs refuse. It did not prove that a non-partial run's `red` is the right red.

### F2: the fail-closed default `_partial = True` is unreachable

1. **finding:** in `main`, the default `_partial = True` cannot be read on any path.
2. **verdict:** UPHELD
3. **reasoning:**
   - The unconditional assignment `_partial = bool(_why)` is a direct statement of the `with` body.
   - There is no `Return` or `Try` between the default and that assignment.
   - The only way to skip the assignment is an exception, and an exception never reaches `return run_exit_code(...)`.
   - Even in the hypothetical where a future path did skip it, Python raises `UnboundLocalError` and exits 1, which is already fail-closed.
4. **falsifier:** an AST scan of `main`, plus `python3 /tmp/fx_cc/unbound.py`
5. **falsifier_output:**
   ```
   assignments to _partial at lines [999, 1380, 1407]
   Return/Try nodes strictly between: []
   with-block lines 1001 1439 ; assignment at depth-1 of with body: True
   exit code of a path skipping the assignment WITHOUT the default: 1 UnboundLocalError: ...
   ```
6. **fix:** NONE. Removal is justified by a measurement (exit 1 either way), but removing it is your call and it is one harmless line. I did not want my diff to carry two subjects.
7. **refutation_condition:** a `return` or `try` inserted inside the `with` block before line 1380. The same AST scan would list it.
8. **severity:** repository `severity` scale, NON_CRITICAL. It is an unwired addition, not a defect.
9. **strongest_disagreement_with_this_brief:** the comment claims the default "exists so that any future path which skips that assignment REFUSES". Python already guarantees that.

### F3: after a code change, every `auto` resume wastes a leg, and per-chunk invalidation exists only for about 12% of chunks

1. **finding:** after a code change, `CDSFL_CHUNK_START=auto` resumes at the failed chunk k even though `coverage_gap` at the new digest already proves the leg will be refused.
2. **verdict:** UPHELD
3. **reasoning:**
   - `coverage_gap` is called only after the chunk loop (line 1362).
   - Sequence:
     - Leg 2 runs chunks k..n, then is refused as partial.
     - Its faillog marker carries no rows, and the gate's ledger row names no guard.
     - So leg 3's `resume_point` returns 1, a full re-run.
   - There is no livelock, but the n−k+1 chunks of leg 2 are pure cost.
   - On Q6, the measurement and the founder's ruling are in tension only after a source change:
     - 149 of 170 chunks hold a guard that derives its subject set at runtime: 0.876471. Wilson [0.818536, 0.917767] (producer and statsmodels agree). Clopper-Pearson [0.817388, 0.921882] (statsmodels, and Wolfram Language local engine: 0.8173882, 0.9218815).
     - So at most 21 of 170 chunks could be cleared by a diff.
     - With the digest unchanged (flaky test, or a re-check), the ruling is fully honoured.
4. **falsifier:** `scripts/can_a_resumed_suite_be_recorded_2026-12-06.py`; the gap before and after leg 2 with the real `suite_record`; `resume_point` with a temporary faillog and ledger.
5. **falsifier_output:**
   ```
   BEFORE leg 2 ... auto resumes at 7 ; gap already says: 10 of 10 chunk(s) have no outcome at source digest D2: 1-10
   AFTER leg 2 ran 4 chunks: 6 of 10 chunk(s) have no outcome at source digest D2: 1-6
   leg 3 auto resume: (1, 'the last board refused but named no guard (cheap-guards-red) ... FULL re-run, not a resume')
   chunks holding >=1 such guard  : 149 = 0.876471   Wilson 95% : [0.818536, 0.917767]  2 routes agree
   ```
6. **fix:** NONE. The candidate is, under `auto` only, `START = min(START, first chunk missing at the current digest)`. That changes when a live gate runs what, so by this project's rule it goes to a panel first, and it interacts with the ruling.
7. **refutation_condition:** a pre-loop gap check somewhere I did not find. `grep -n "coverage_gap(" scripts/chunked_suite_2026-11-30.py` showing a call before line 1200 would overturn this.
8. **severity:** repository `severity` scale, NON_CRITICAL. It costs time and refuses nothing it should accept.
9. **strongest_disagreement_with_this_brief:** two points.
   - The brief's sentence "the repair makes a resume after a code change REFUSE" treats that as new. Before the repair, the same leg exited 0 falsely, so the refusal is correct; the defect is only the wasted leg.
   - `suite_record.coverage_gap`'s message still says "149 of 169 = 0.881657", while the producer now prints 149 of 170 = 0.876471. That is stale text.

### F4 (from Part 1): codex_exec spawn site in `decomposed_dispatch`

1. **finding:** `bench/decomposed_dispatch.py:_decomposed_codex` spawns `codex exec` while the paid tripwire marker is set, and `codex_exec_refusal_is_live` cannot see it.
2. **verdict:** UPHELD
3. **reasoning:** see Part 1, Claim 1.
4. **falsifier:** `python3 /tmp/fx_cc/claim1_decomposed.py`
5. **falsifier_output:** see Part 1 (`spawned: [['codex', 'exec']]`, `FALSIFIED`).
6. **fix:** NONE in this round. It is outside this round's subject, and my parent-round repair needs to be re-landed and reviewed against `fable`'s probe changes, which touch the same function.
7. **refutation_condition:** a tripwire check added in `_decomposed_codex`. The same falsifier would then print `raised: RuntimeError` and `spawned: []`.
8. **severity:** repository `severity` scale, CRITICAL as a latent spend gate (a hard safety constraint on money). It is not live with the default configs.
9. **strongest_disagreement_with_this_brief:** the brief records my repair as "built and tested", which is true, but it was never delivered. The hole is open in the tree.

## WHERE I DISAGREE

- **With `fable`, Claim 1:** "no other caller of `call_codex`" does not establish "no other spawn site". The executed falsifier above decides it.
- **With the brief, Part 2:** the z3 proof "a partial run exiting 0, `unsat`" is correct and incomplete. Its specification takes `red` as given, and the defect in F1 sits in where `red` comes from, so no check of `run_exit_code` alone can see it.
- **With the brief's evidence base:** "56 of 56 caught" cannot be reproduced on a machine without git and `ps`. The harness refuses rather than lies, which is right, but it means the figure carries one route, not two.
- **What would overturn me overall:** a `main` that already folds stitched failures into `red` somewhere I did not read. Running the falsifier against `/tmp/fx_cc/chunked_orig.py` reproduced exit 0, so I do not believe it does.

TRIAGE | Stitched red chunk at same digest exits 0 | severity=CRITICAL | escalate=NONE | why=coverage counts a banked red chunk as covered while exit keys on this leg's red only; fixed with red_of(_st), tested, mutation caught
TRIAGE | codex exec spawned by decomposed_dispatch under tripwire | severity=CRITICAL | escalate=NONE | why=re-executed at current tree, spawn reached; probe stubs call_codex only; not live in default configs; parent repair never landed
TRIAGE | _partial fail-closed default unreachable | severity=NON_CRITICAL | escalate=NONE | why=AST shows no escape before the unconditional assignment and UnboundLocalError already exits 1
TRIAGE | auto resume after code change wastes a guaranteed-refused leg | severity=NON_CRITICAL | escalate=NONE | why=gap at new digest is computable before the loop yet only read after it; leg 3 then restarts at chunk 1 anyway
TRIAGE | coverage_gap message cites stale 149 of 169 figure | severity=NON_CRITICAL | escalate=NONE | why=producer now prints 149 of 170 = 0.876471; hard-coded text drifted from its source

<!-- verbatim-end -->

### Seat `fable`, complete reply

Model route as recorded: `fable`. 40 tool calls, 596.2 s, 16695 characters.

<!-- verbatim-begin: fable -->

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

<!-- verbatim-end -->

## WHERE THE MACHINE-READABLE ORIGINALS LIVE

`bench/logs/batch_the_partial_exit_code_2026-12-07_joint/cc2.json` and
`fable.json`, field `response`. `bench/logs/**` is gitignored, so those are
untracked where they sit -- and an earlier draft of this file claimed the
copies under `seat_evidence/` were therefore the only ones a clone could
reach. THAT WAS WRONG.
`scripts/mirror_panel_records_2026-09-11.py` copies every round's output
into `experimental_notes/evidence/panel_records_<date>/`, which IS tracked,
and `bench/tests/test_panel_records_are_preserved_2026-09-11.py` refuses a
commit while any round is unmirrored. That guard is what caught this round:
the board paused at chunk 9 with 3 failures, all of them the unmirrored
round, and the mirror now reports 214 of 214.

So 3 tracked surfaces carry this round, with different jobs, which is why
none is removed: this file reproduces the replies for a reader,
`experimental_notes/evidence/...` holds the JSON as machine-readable
provenance, and `seat_evidence/.../REPLY.md` holds the readable form beside
the seat's own written files. The seats' proposed edits are preserved as
`seat_proposals.diff`, untested and not applied.

Written under CDSFL note standard v2.0 (26 November 2026).
