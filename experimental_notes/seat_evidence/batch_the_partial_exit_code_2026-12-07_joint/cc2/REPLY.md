<!-- VERBATIM SEAT REPLY. Not my prose. Byte-exact as the seat returned it, from bench/logs/batch_the_partial_exit_code_2026-12-07_joint/cc2.json field `response`, which is UNTRACKED because bench/logs/** is gitignored, so this file is the only durable copy a clone can reach. It lives under experimental_notes/seat_evidence/ because hooks/pre-commit excludes that path from the note lint: the standard governs MY writing, and editing a seat's words to satisfy it would destroy the thing being recorded. Seat cc2, model route cc2, 38 tool calls, 467.0 s, 14239 characters. -->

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