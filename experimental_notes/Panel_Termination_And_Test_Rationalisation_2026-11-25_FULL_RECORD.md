# PANEL RECORD — THE WORK BECAME INFINITE: TERMINATION AND TEST RATIONALISATION

**Round:** `termination_and_tests_2026-11-25`, blind, star topology.
**Date:** 25 November 2026, Greenwich Mean Time.
**Seats:** cc2 and fable. **0 of 2 paid.** No spend was incurred.
**Brief:** `bench/logs/termination_and_tests_2026-11-25/BRIEF.md`, 14,123 bytes,
passed all 8 required sections of `bench/directives/universal/panel_brief_template.md`.
**Timing:** cc2 257.6 s, 23 tool calls, 8,854 characters. fable 259.3 s, 27 tool
calls, 14,954 characters. Round wall 279.3 s; idle 21.7 s, 0.0389 of available
seat-time.
**Canonical tree:** unchanged, 7,900 tracked files re-hashed. Seats proposed
edits to 3 files in their own copies; none applied.

## WHY THE ROUND WAS RUN

The founder halted the session and asked, in his own words: *"Are you churning on
minor issues that are blocking progress?"*, then *"I think partly what might be
wrong is the script that tells you to keep working. Rather than take us closer to
our intended objective, it might be causing you to churn endlessly?"*, then
*"'Rationalisation' should include a consideration of how many of these tests we
actually need."*

He directed a free panel on 2 questions: how to make the session terminate, and
how to rationalise the test estate.

## THE HEADLINE: BOTH SEATS REFUTED THE BRIEF'S CENTRAL CLAIM

The brief argued that the Stop hooks require `open == 0` to permit a stop, and
that z3 returning `unsat` therefore proved the stop condition unreachable.
**Both seats independently read the hooks' code and found that claim false.** No
hook requires an empty list. Each has a refusal cap, so every turn can end.

What is true is narrower, and fable states it most precisely: *"the only
non-exhaustion permit is unreachable while off-path entries stay OPEN."* cc2
locates the live mechanism: *"each turn makes up to 40 forced continuations aimed
at 'the next movable entry'"*, drawn from 36 movable entries of which 35 are off
the path to the orchestrator run.

The brief's second error was also caught by both seats. It claimed 517 test files
gate every commit. The commit board does not run the test estate; it runs the
`GUARDS` literal in `hooks/pre-commit`, which lists **348** files.

## WHERE THE SEATS AGREE

1. The injected goal text must be corrected to the founder's own words. Both
   name the same edit.
2. The commit board should be tiered: a per-commit tier selected by the staged
   diff, and the full list before a push.
3. **No test should leave the estate.** Both answer 0 to that question.
4. Deferral, not deletion, handles off-path work, through the existing
   `DEFERRED` marker state and `TicketStore.defer`.

## WHERE THE SEATS DISAGREE, PRESERVED RATHER THAN SMOOTHED

**The primary action.** cc2 would patch the live hook: scope `n_open` in
`work_not_narrate.main()` to entries both on-path and movable, which gives a
count of 1 today. fable would change **no hook code at all**, using the existing
`DEFERRED` state on the 64 off-path entries so that both list gates permit a stop
through a route they already honour.

**What the run's import closure is.** cc2 computed 28 files, fable 69, the brief
70. All 3 used different seeds and predicates.

**How many guards are about the run.** cc2 says 88 of 348. fable says 106 of 348,
76 by import and 30 by path. The brief said 460 of 977, and fable's recompute of
that figure gave 478, noting correctly that the brief named no producer for it.

**The first action.** cc2 would apply the hook patch. fable would put the 2
on-path items to the founder for release immediately, on the grounds that all 4
components measure BUILT and the destination is 1 decision away.

## WHAT EACH SEAT COULD NOT DO

fable's writes were refused by the permission layer, so neither of its fixes was
delivered as a file; it said so first, unprompted, and marked both as hypotheses
by the brief's own standard. Its falsifier nonetheless ran from stdin and its
output is recorded below.

cc2 delivered `scripts/goal_scoped_stop_and_board_tiers_2026-11-25.py`, harvested
to `experimental_notes/seat_evidence/termination_and_tests_2026-11-25/cc2`. It
also reported that the sandbox tree changed under it, holding 977 live test files
at first and 609 later.

## CORRECTIONS THE PANEL MADE TO THE BRIEF, AND THEY ARE THE AUTHOR'S ERRORS

1. The `open == 0` reading of the Stop hooks is wrong. The `unsat` result is a
   property of the equation supplied, not of the hooks.
2. The claim that 517 test files gate every commit is wrong. The board runs 348.
3. The brief asked the seats what the severity model and the 2-sided gate should
   say. fable read `docs/GLOSSARY.md` line 572 and found the 2-sided gate is a
   convergence condition on critical findings, not a cost gate, and that no map
   from a test to a severity exists, so the severity model cannot answer "how
   many tests". Both expectations in the brief were unfounded.
4. The linear drift figure of 43/21 open entries per day rests on 2 points and
   should not be quoted as a rate.
5. The 0.863636 instrument share and the guard-path figures share a mechanism,
   path mention, and are therefore not independent corroboration.

## VERBATIM REPLY — SEAT cc2

<!-- verbatim-begin: seat cc2 -->
I've answered both questions, but with two caveats. The brief misreads the Stop hooks and the commit board, so I corrected the framing before building on it. And I could not apply the hook fix itself: `~/.claude/hooks/work_not_narrate.py` is your live hook outside the sandbox, so it is a one-line patch for you to apply.

I ran 2 passes. The first crashed on a test file that had vanished from the sandbox. The second ran clean, and a third pass would only re-describe the same data.

**Delivered:** `scripts/goal_scoped_stop_and_board_tiers_2026-11-25.py`, a read-only script that exits 1 and prints `FALSIFIED` if either proposal's stated property fails.

Command: `python3 scripts/goal_scoped_stop_and_board_tiers_2026-11-25.py`
```
== Q1 ==
   open entries                 : 66
   movable (any)                : 36
   on the path to B20           : 2 ['B237', 'B244']
   on the path AND movable      : 1 ['B237']
   CURRENT verdict(n_open=66) refuses: True
   SCOPED  verdict(n_open=1) refuses: True  (This turn did work (40 tool calls, committed).
== Q2 ==
   live test files                 : 609
   files on the commit board       : 348   <- not 609
   run closure (seeded from B20)   : 28 files
   board files about the run       : 88 of 348
   refusals >=120 s                : 64, 42.54 h
   refusals naming a first-failing file: 38
     of which the file is about the run: 2
     of which it is NOT                 : 36
        5  meta  test_panel_records_are_preserved_2026-09-11.py
        4  meta  test_the_parked_file_regenerates_without_losing_him_2026-10-17.py
        3  meta  test_done_markers_carry_evidence_2026-09-10.py
        3  meta  test_help_is_answered_2026-09-11.py
        3  meta  test_an_unreached_producer_set_cannot_grow_2026-11-08.py
        3  meta  test_the_spoken_copy_is_not_older_than_its_record_2026-11-13.py
EXIT=0
```
In that output, "meta" means a test about the project's own records and hooks rather than about the run. 36 of 38 refusals = 0.947368, Wilson [0.827145, 0.985446], Clopper-Pearson [0.822509, 0.993561] (statsmodels). Wolfram Language (local wolframscript) gave the same `0.9473684`.

## 1. Q1 VERDICT — scope the stop condition to the goal

**What the hooks actually do.** None of the 7 requires `open == 0` to stop:

| Hook | How it refuses |
|---|---|
| `ticket_queue_gate.py` | once per HEAD, then lets the stop through |
| `ffafp_stop_gate.py`, `sv_milestone_gate.py` | at most once per turn |
| `his_responses_freshness_gate.py` | up to `MAX_REFUSALS` per turn |
| `cy_monitor_gate.py` | only while a watched experiment is running |
| `work_not_narrate.py` | up to `refusal_budget()` per turn: 8 × the number of movable entries, capped at 40 |

So every turn can end. What never ends is the session: each turn makes up to 40 forced continuations aimed at "the next movable entry". That draws on all 36 movable entries, 35 of which are off the path to the run. The injected goal then restarts it every turn.

**The fix, in two parts.**
- In `work_not_narrate.main()`, change `n_open, nxt = open_items()` so that `n_open` counts only open entries that are both on the path to B20 and movable. "On the path" is the existing `blocks_the_run` predicate; "movable" is the existing classifier inside `movable_count`. Pass that count, and a `nxt` chosen from the same set, into the unchanged `verdict()`. This adds no new gate; it gives the existing predicate a second caller.
- Correct the `INJECT-BEGIN` block in `THE_STANDING_GOAL.md`. Replace "Do not stop while work remains" with his own words: "strive to not allow the work to become infinite". The current sentence misquotes him, so this edit is needed whatever else is decided. It is not a composition claim.

**Which protections are preserved.** `verdict()` is not touched. The script checks this rather than assuming it: a narrating turn with scoped count 1 still refuses, `d` is still honoured, and a raised blocker is still honoured. The other 6 hooks are not touched.

**Result today.** The scoped count is 1 (B237), so the gate keeps working on B237. Once B237 closes or is classified as yours, the count is 0 and the session stops with your 2 items left: enabling `--act` and the run itself.

**Measurement that would show it dominates.** Wall-clock and turns from here until B20 is ready, under the scoped gate versus the current one, with your interventions as a secondary count. The current gate's target, 66 open entries growing at +43/21 per day, has no finite expectation. Today the scoped target is 1.

**What it does not fix.** The 64 off-path entries stay open and are not worked by the gate.

## 2. Q2 VERDICT — split the board into a per-commit tier and a slower tier

**What the board runs.** The commit board does not run the whole test estate. It runs the `GUARDS` literal in `hooks/pre-commit`: 348 files, giving the 5,851 tests. The brief's "517 gate every commit" is therefore wrong.

**What the refusals were.** Of the 38 refusals that name their first failing file, 36 were caught by meta tests. Only 2 were about the run. The board mostly refuses on the checking machinery checking itself, which is the feedback loop from evidence item 3, now measured directly at the board.

**Cost concentration.** In each of the 11 recent board-duration logs, the 25 slowest tests alone take 27.5–35.5% of the board (median 29.2%). The slowest are the "producer still runs" tests, which execute scripts end to end.

**The fix.** Split the `GUARDS` literal into two lists:
- **Per-commit tier:** the 88 run-path files, plus any test that imports or names a staged file. Fixed part: 88 of 348 = 0.2529, Wilson [0.2101, 0.3011].
- **Slower tier:** the other 260 meta files, plus the 25 slowest tests. This runs on push or nightly. Moving a test to this tier is not removal: nothing is deleted.

**How many tests are needed.** The fixed part of the per-commit tier is about 88 files, and my closure seeding makes that a lower bound. The criterion for membership is that a test imports or names a file the run executes, or a file in the staged diff.

The 36 meta catches are real catches, so moving those tests costs detection latency (caught at push instead of commit), not detection. No test should leave the estate on this evidence.

**Which protection it preserves.** Every guard still runs before a push. B103's rule that new guards go on the board is kept, with "the board" meaning both tiers together.

**Measurement that would show it dominates.** Over the next N batches, compare:
- board-hours per landed batch, against today's 1.2461 h;
- defects that reach a push and were caught only by the slower tier;
- defects in run-path code missed by the per-commit tier, which should be 0.

**What it does not fix.** Meta tests that break because the session edits its own records. That is the feedback loop itself, and the scoped stop in Q1 is what reduces it.

## 3. WHAT I WOULD DO FIRST

Apply the one-line `n_open` change in `work_not_narrate.main()`, together with the correction to the `INJECT` text.

## 4. DISAGREEMENT WITH THE BRIEF'S OWN FRAMING

- **The `open == 0` reading is wrong.** All 7 gates have refusal caps (table above). The z3 unsat result proves something about a condition no hook enforces. The 2-point linear drift makes it trivially unsat for any positive drift, so it carries no information.
- **"517 gate every commit" is false.** 348 board files gate commits; the other live test files never run there.
- **The two existing instruments disagree about B237.** `what_actually_blocks…` says both on-path items are yours; the hook's own classifier calls B237 movable. Until that is settled, the scoped gate's count of 1 may be a classifier miss.
- **Counter-case, as asked:** the board's refusals are mostly self-caused, but the run-path guards found 2 real catches. The checking machinery is not worthless. Its error is placement and scope, not existence.
- **The severity-model and two-sided-gate section is phrased as expected answers.** I did not run either. My membership criterion comes from the refusal history instead, so treat that section as untested.

## 5. WHAT I COULD NOT CHECK

- **The sandbox tree changed while I worked.** It held 977 live test files at first and 609 minutes later, and one `GUARDS` file disappeared. Only the duration and refusal records are stable inputs.
- **The live hook:** I did not edit it, so the patched path has not run end to end.
- **The per-commit tier's per-file cost:** the duration logs keep only the 25 slowest tests, so I could not compute what the 88-file tier would cost per commit.
- **My run closure is smaller than the brief's:** 28 files, seeded only from the `bench/` files named in B20, against the brief's 70. 88 is a lower bound on the per-commit set under my closure.
- **The 26 refusals with no named failing file** were not classified.
<!-- verbatim-end -->

## VERBATIM REPLY — SEAT fable

<!-- verbatim-begin: seat fable -->
**DELIVERY FAILURE, STATED FIRST.** Neither fix is delivered as a file: the permission layer refused both `Write` (the falsifier in `scripts/`) and `Edit` (`experimental_notes/THE_STANDING_GOAL.md`), and I did not route the writes through the shell. The falsifier ran from stdin, so its output below is real; its source and the goal-file diff are given inline for someone with write access to apply. By Section 3's own standard, both fixes are hypotheses until written and re-run.

Passes run: 3 (the brief's harness; the hooks' code against the brief's reading; replay of the existing selector plus an independent closure recompute). The third pass produced no new above-threshold finding on Q1, so I stopped.

## 1. Q1 VERDICT — termination

**The session's stop condition should be "no entry on the path to the orchestrator run is movable by this session", reached through states the gates already honour.** No hook needs a code change.

**The fix, three steps:**

1. **Repair the injected text.** In `experimental_notes/THE_STANDING_GOAL.md`, inside the `INJECT-BEGIN` block (line 88), replace `Do not stop while work remains; do not cut corners to go faster.` with:
   ```
   His own qualification, verbatim: "That does not mean that you need to cut
   corners, but it does mean you should strive to not allow the work to become
   infinite." So: work the entries ON THE PATH to the orchestrator run; an entry
   off that path is DEFERRED with a written reason and presented after the run.
   ```
   The guard `test_the_standing_goal_survives_compaction_2026-11-22.py` requires only `irreducible`, `safety`, `legal`, `fundamental change`, `panel` and `test` in the block, so this edit should not turn it red. I read the assertions; I did not run the guard after the edit, because the edit was refused.

2. **Defer the 64 off-path entries with the existing mechanism.** Use `task_list_markers.set_marker(ident, state="DEFERRED")` and `TicketStore.defer(tid, reason, when)` for their tickets. The reason is his sequencing: "the orchestrator run … and after this, then on to the remaining items on our runway". Deferred items stay live, counted and presented.

3. **Raise the 2 on-path items (B237, B244: the `--act` enablement, and the run itself) to him** through `scripts/blocker_triage.py`. The producer says both are his to release.

**Why this terminates, from the real code:**

- `work_not_narrate.open_items` counts only `state == "OPEN"`; the list today is `DONE 333, OPEN 66, WITHDRAWN 12, DEFERRED 5`.
- The real `verdict()` refuses at `n_open=66`, and allows at `n_open=0`, at `n_open=2, blocker_raised=True`, and under `d`.
- `ticket_queue_gate.py` returns 0 when `workable` is empty and prints the deferred list. The live store has `open 157, workable 152, deferred 6, blockers 0`.

**Protection preserved:** all 7 hooks stay byte-identical. Five never test list emptiness, so they are untouched by this:

| Hook | What it tests |
|---|---|
| `cy_monitor_gate.py` | a run is alive |
| `ffafp_stop_gate.py` | code changed with no test run; one refusal per turn |
| `sv_milestone_gate.py` | commit gap above the historical 75th percentile; one refusal per turn |
| `his_responses_freshness_gate.py` | an annotation of his has no verdict row; capped |
| `compaction_task_boundary.py` | restore at the first commit after a compaction |

The two list gates keep refusing a silent stop with workable on-path work, which is the incident each was built for (2026-09-10 narration; 2026-10-20 03:26, 60 open items and an unread panel round).

**Measurement that would show it dominates:** over the next 7 days, count stops allowed by a permit route (`n_open == 0`, blocker raised, or `not workable`) against stops allowed by budget exhaustion ("Allowing the stop so a finished session cannot be trapped", which fired 219 times in one transcript). Also measure the on-path share of new entries; if deferral works, on-path open reaches 0 or "his".

**What it does not fix:**

- The arrival process: 171 of 198 November arrivals are defects in the checking machinery. Step 1's sentence routes them to DEFERRED on arrival, but that is an instruction, not a mechanism.
- `declare_blocker` refuses while any other ticket is workable, so step 3 on the ticket side depends on step 2 being complete.
- I did not test the register-agreement check in `task_list_markers.py` (lines 408–441), which may refuse a DEFERRED marker the register does not carry.

**Refuted if:** `set_marker(..., state="DEFERRED")` or `TicketStore.defer` refuses an off-path entry; or after deferral `open_items()` still returns more than the on-path count; or an entry deferred as off-path is later shown to block the run.

## 2. Q2 VERDICT — test rationalisation

**The commit board should run only the guards the staged files put at risk; the full `GUARDS` list should run once per batch, before push.** This is the tier split `hooks/pre-commit` already records at lines 303–306 and 336 as awaiting his ruling (B81). The selector exists: `scripts/which_guards_does_this_commit_risk_2026-11-22.py`, set `DECIDING`. Nothing is removed and no new checker is added.

**The fix:** in `hooks/pre-commit`, replace `$GUARDS` in the pytest invocation (line 1254) with the selector's deciding set. Fall back to the full `$GUARDS` if the selector exits non-zero or returns nothing. Run the full list from `scripts/cdsfl_sv.py` at save/push.

**Falsifier, executed** (stdin; intended path `scripts/does_the_diff_tier_refuse_what_the_board_refused_2026-11-25.py`). It replays the selector's `behaviour_changing`, `guards_naming` and `board_guards` over each manifest's `staged_set` and `failing_set` in `experimental_notes/evidence/board_failing_sets/`:

```
python3 - <<'E'
import importlib.util, json, pathlib
REPO = pathlib.Path('.').resolve()
spec = importlib.util.spec_from_file_location("riskmap", REPO/"scripts"/"which_guards_does_this_commit_risk_2026-11-22.py")
sel = importlib.util.module_from_spec(spec); spec.loader.exec_module(sel)
gate = sel.board_guards(REPO)
rows=[]
for f in sorted((REPO/"experimental_notes/evidence/board_failing_sets").glob("board_*.json")):
    m=json.loads(f.read_text())
    staged=list(m["staged_set"])
    deciding=(sel.guards_naming(REPO, sel.behaviour_changing(staged)) & gate) - sel.CONTAINS_THE_BOARD
    failing={x.split(":",1)[1].split("::")[0] for x in m["failing_set"]}
    caught=failing & deciding
    rows.append((len(deciding),len(failing),len(caught)))
    print(f"{f.name}: staged {len(staged)}, deciding {len(deciding)} of {len(gate)} = {len(deciding)/len(gate):.6f}; failing guard files {len(failing)}, inside tier 1 {len(caught)}")
    for x in sorted(failing-deciding): print("      outside tier 1:", x, "" if x in gate else "[not on GUARDS]")
n=sum(1 for d,f,c in rows if c>0)
print(f"boards the tier would ALSO have refused: {n} of {len(rows)}")
print(f"failing guard files inside tier 1: {sum(c for _,_,c in rows)} of {sum(f for _,f,_ in rows)}")
print("FALSIFIED" if n<len(rows) else "NOT FALSIFIED on the recorded manifests")
E
```
```
board_2026-11-24_attempt5.json: staged 126, deciding 111 of 348 = 0.318966; failing guard files 2, inside tier 1 1
      outside tier 1: bench/tests/test_tonights_producers_are_reached_2026-11-08.py
board_2026-11-24_attempt6.json: staged 126, deciding 111 of 348 = 0.318966; failing guard files 17, inside tier 1 12
      outside tier 1: bench/tests/test_a_ruling_after_the_file_is_not_a_divergence_2026-11-06.py
      outside tier 1: bench/tests/test_a_settled_item_is_not_a_decision_2026-11-01.py
      outside tier 1: bench/tests/test_a_store_key_is_not_an_identifier_2026-11-07.py
      outside tier 1: bench/tests/test_help_is_answered_2026-09-11.py
      outside tier 1: bench/tests/test_stated_gate_count_matches_measurement_2026-09-07.py
board_2026-11-25_attempt1.json: staged 161, deciding 122 of 348 = 0.350575; failing guard files 8, inside tier 1 6
      outside tier 1: bench/tests/test_a_settled_item_is_not_a_decision_2026-11-01.py
      outside tier 1: bench/tests/test_the_runway_is_measured_against_its_own_refusal_2026-11-08.py
board_2026-11-25_attempt2.json: staged 180, deciding 123 of 348 = 0.353448; failing guard files 3, inside tier 1 3
boards the tier would ALSO have refused: 4 of 4
failing guard files inside tier 1: 22 of 30
NOT FALSIFIED on the recorded manifests
```

**Reading, with limits:**

- The diff tier would have refused all 4 recorded refused boards (Wilson [0.510109, 1.0], Clopper-Pearson [0.397635, 1.0]) while running about a third of the guard files.
- It caught 22 of 30 failing guard files (0.733333, Wilson [0.555520, 0.858173]). The other 8 would surface only at the batch tier, so the batch tier is necessary and the two tiers are not interchangeable.
- n = 4, and consecutive attempts share a staged set. Guard text is today's tree, not each commit's. Guard-file share is not time share; I have no per-guard durations.

**How many tests are needed:**

| Purpose | Count | Criterion |
|---|---|---|
| Per commit | 111–123 guard files on recent batches, not a fixed list | on `GUARDS` and names a staged behaviour-changing file |
| Per batch / push | 348 files (about 5,851 tests), unchanged | on `GUARDS` |
| Readiness of the orchestrator run | 106 of the 348 | imports (76) or names by path (30) a file in the run's import closure |
| Leaving the estate | 0 | nothing leaves without a committed measurement that its replacement dominates |

The readiness figure is from my own `ast` recompute (closure of 69 files from `bench/experiment_11_orchestrator.py`). The other 242 of 348 gating guards (0.695402, Wilson [0.645131, 0.741406]; lower/upper bounds reproduced with Wolfram Language, local engine) touch no file the run executes, and 233 of the 348 carry a November date. As the brief says of its own figure, 106 is an upper bound on relevance, not a count of necessity.

**Protection preserved:** every guard still gates before push. What changes is when the 8-in-30 class is discovered: at batch end rather than per commit.

**Measurement that would show it dominates:** run both tiers in shadow on the next 10 boards and record, per board, tier-1 seconds, tier-1 verdict and full-board verdict. It dominates if tier 1 agrees on refusal for every refused board and expected gate time per landed batch falls below the current 1.2461 h. This is two tiers composed, so the founder's composability rule requires that measurement before the switch; 4 manifests are not it.

**What it does not fix:**

- The 0.512 refusal rate. Staged sets are 126–180 files; a batch that large trips something about half the time whichever tier runs.
- Board growth of 18.36 s per board; `why_is_the_board_getting_slower_2026-11-23.py` says the cause is not identified.
- B103's rule that every new guard joins `GUARDS`, which is what drives the growth.

**Refuted if:** a refused board is recorded whose failing files all lie outside the deciding set; or the selector's own runtime plus tier 1 is not materially below the board.

## 3. WHAT I WOULD DO FIRST

Put the 2 on-path items (B237/B244 enablement, and the run) to the founder for release now. The producer measures all 4 components BUILT and both remaining items as his, so the destination is one decision away and every other action here is secondary to it.

## 4. DISAGREEMENT WITH THE BRIEF'S OWN FRAMING

1. **"Formally unreachable" is false as stated.** Neither gate requires `open == 0` to stop. `work_not_narrate.py` yields after a budget of 8 to 40 refusals per turn, and also on `d`, a raised blocker, a running board, or the PARKED file. `ticket_queue_gate.py` permits on `not workable`, on a declared blocker, and on a founder pause file. The z3 `unsat` is a property of the equation it was given, not of the hooks. What is true is narrower: the only non-exhaustion permit is unreachable while off-path entries stay OPEN.

2. **"517 … and every one of them gates every commit" is false.** `GUARDS` lists 348 files; 629 of the 977 test files gate no commit. The board's cost comes from 348 guards, 233 of them written in November.

3. **The two-sided gate does not say what the brief expects.** `docs/GLOSSARY.md` line 572 defines it as a convergence condition: `gamma_critical` at or above threshold AND a run of consecutive rounds with no new genuine CRITICAL finding. It is not a gate that refuses in two directions on cost, and it does not describe a tiered board. It bears on Q1, as the project's own precedent for stopping on quiescence of critical findings rather than on an empty list. I read its definition; I did not execute it.

4. **The severity model cannot answer "how many tests".** No map from a test to a severity exists, so "a gating set selected by severity" has no producer. The brief's own figures (a 0.7 cut on [0, 1], a standard deviation of 0.226387) are the forms the core directive of 2026-11-12 marks inadmissible for an ordinal quantity: a fixed-real threshold and a mean-based statistic. I did not run it for that reason.

5. **The linear drift model is 2 points.** It fits any line and cannot show non-stationarity either way. Board-count growth and 233 November guards suggest arrivals are accelerating, so the linear model probably understates drift; the conclusion survives but the 43/21 figure should not be quoted as a rate.

6. **0.863636 is a textual classifier's output**, and its largest listed cases are "evidence names bench/tests/". An entry about the subject that cites a test as evidence would be counted as instrument. The direction is corroborated independently by 242 of 348 gating guards touching no run-path file, but the two figures share a mechanism (path mention) and are not independent.

7. **Is the churn necessary?** Partly. Tier 2 is necessary by my own measurement: 8 of 30 failing files were outside the diff set. What the evidence does not support is paying for it per commit, or treating each instrument defect as blocking the run.

8. **Claim checked hardest:** the `open == 0` reading, by importing the real `verdict()` and the real `TicketStore` and reading the live states.

## 5. WHAT I COULD NOT CHECK

- Any file delivery: both write tools were refused.
- Git history. The sandbox is not a git repository, so the 1,822 / 581 first-commit figures, the staged-set selector's `main()` and `which_guards_does_a_2_hop_dependency_risk_2026-11-24.py` could not run (it aborted on `git diff --cached`).
- The 125-board duration statistics; I read 5 rows of the ledger and did not recompute them.
- Per-guard durations, so the time saved by tier 1 is unmeasured.
- The brief's 460 / 247 / 213 split. My recompute gives 478 either way (397 by import, 81 by path) under a different import predicate; its producer was not named.
- Whether the live `~/.claude/hooks` are the registered ones in `settings.json`; I confirmed only that 3 of them are byte-identical to the repo copies.
- The full suite, and the goal guard after the edit.
<!-- verbatim-end -->

## THE AUTHOR'S OWN POSITION, MARKED SEPARATELY FROM THE SEATS'

The panel's correction is accepted. The formal argument offered in the brief was
wrong in the way both seats describe: a solver was given an equation that no hook
implements, and it returned the answer that equation implies. That is the
project's own recorded failure mode of writing a predicate from memory of a file
rather than from the file, and it occurred here in the instrument built to
diagnose it.

The founder's diagnosis survives the correction intact, and is strengthened by
it. He said the script telling the session to keep working might be causing
endless churn. cc2 found the live mechanism precisely, and it is a continuation budget in
`work_not_narrate.refusal_budget()`: 8 refusals per movable entry, capped at 40
per turn, aimed at a movable set that is 35 of 36 off
the path to the objective. That is a sharper statement of his hypothesis than the
brief's, and it is measured rather than solved for.

On the 2 proposals, the author's position is that fable's is preferable as the
first step, on `simplicity-default` and on `additive-standard`: it changes no
hook code, uses a state the gates already honour, and is reversible by clearing
the markers. cc2's patch is the better long-term shape but edits a live hook, and
a tripwire in `bench/tests/test_the_local_resource_budget_binds_2026-11-11.py`
records that hook edits require the founder's permission on the record. Neither
is adopted here. Both are hypotheses until tested, per his standing rule.

## THE LARGEST CORRECTION OF THE NIGHT, FOUND AFTER THE PANEL CLOSED

The brief told both seats that the 2 entries on the path to the orchestrator run
are the founder's to release, because
`scripts/what_actually_blocks_the_orchestrator_run_2026-11-24.py` says so in its
own output: *"WHAT IS ACTUALLY LEFT, AND BOTH ARE HIS"*. **That is wrong, and
reading the 2 entries settles it.**

**B237, the goal's final item measuring 4 of 4 built while 1 component reaches no
production caller**, declares in its own status line: *"MINE. NO RULING IS
REQUESTED; THE WIRING IS WORK, NOT A DECISION, AND IT IS WHAT STANDS BETWEEN
BUILT AND READY TO RUN."*

**B244, the 2 committed classifiers answering whose move it is differently on 17
of 37 open entries**, declares: *"MINE. NO RULING IS REQUESTED; THE REPAIR IS A
PREDICATE."*

So **neither of the 2 on-path items is a decision owed to the founder.** Both are
work. The producer that said otherwise is the classifier that
B244, the classifier-disagreement entry, exists to document, the one that routes
proposed fixes to him without reading the entry: it disagrees with the other committed classifier on 17
of 37 open entries, **17 of 17 in the single direction of routing the author's own
work to the founder, exact binomial p = 1.525879e-05** against a fair-coin null.
Its cause is recorded in B244, the classifier-disagreement entry, as a fallback at
`scripts/whose_move_is_it_on_each_entry_2026-11-02.py:217` which makes any open
proposed-fix ticket a route to him without ever consulting the entry's own
declaration.

**This matters more than either panel proposal, for 3 reasons.** It explains the
founder's frustration mechanically: he has been waiting on decisions that were
never his. It invalidates fable's recommended first action, which was to put the
2 items to him for release, since that recommendation was formed from the brief's
own wrong premise. And it means the distance to the orchestrator run contains **0
decisions owed to him** and 1 piece of wiring, namely the `--act` actuator that
`monitoring_loop` needs and that 0 production callers currently pass.

## WHAT IS ACTUALLY OWED TO THE FOUNDER, REVISED BY THAT CORRECTION

1. **Whether to correct the injected goal text in
   `experimental_notes/THE_STANDING_GOAL.md`.** The `INJECT-BEGIN` block prints
   "Do not stop while work remains" into every turn. His own words, 3 lines above
   it in the same file, are *"you should strive to not allow the work to become
   infinite."* The block kept his cut-corners clause, dropped the anti-infinity
   clause, and added a sentence he never wrote that means the opposite. Both
   seats recommend the correction independently. It is a misquotation of him, so
   it should be corrected whatever else is decided.
2. **Whether cc2's patch to the live hook may be applied.**
   `~/.claude/hooks/work_not_narrate.py` shares an inode with its repository copy
   and a boundary test records that hook edits need his permission on the record.
   fable's route needs no hook edit at all, which is why it is preferred here as
   the first step.
3. **The tier split.** `hooks/pre-commit` has recorded in its own comments since
   2026-11-08 that the answer to the board's cost is a tier split he has yet to
   rule on, and measured 2026-11-25 that question had never been put to him: 0
   authored decisions and 0 of his 910 annotations concern it. Both seats
   recommend it and fable's falsifier found the diff tier would have refused all
   4 recorded refused boards while running about a third of the guard files.
4. **Nothing else.** B237, the built-is-not-runnable entry, and B244, the
   classifier-disagreement entry, are the author's work by their own status
   declarations, and are not listed here.

## A THIRD MECHANISM, FOUND AFTER THE REPORT WAS FIRST DELIVERED

The founder asked whether the script telling the session to keep working was
causing endless churn. 3 mechanisms now answer that, and this is the 3rd. It was
found by reading the gate that was refusing the session while this report was
being written.

**1. The injected goal misquotes him.** Covered above: the `INJECT-BEGIN` block
drops his anti-infinity clause and adds a sentence meaning the opposite.

**2. The per-turn refusal budget -- how many times a Stop hook may force the
session onward before it must permit a stop.** cc2's finding:
`work_not_narrate.refusal_budget()`
allows 8 refusals per movable entry, capped at 40 per turn, aimed at the next
movable entry, and 35 of the 36 movable entries are off the path to the run.

**3. A LATENT PREDICATE DEFECT IN THE FFAFP AUDIT -- AND THE CLAIM THAT IT IS
WHY THE SESSION WOULD NOT END WAS FALSIFIED HOURS AFTER THIS REPORT WAS FIRST
WRITTEN.** This section originally read that the gate is UNSATISFIABLE BY
CONSTRUCTION on any turn writing through a shell heredoc, and that is wrong as a
cause. Measured 2026-11-25 over every `ffafp-gate` refusal in the session
transcript: **318 of 523 named at least 1 synthetic label, 0.608031, Wilson
[0.565549, 0.648937] -- but 0 of 523 named ONLY synthetic labels, 0.000000,
Wilson [0.000000, 0.007291]**. `classify_path` returns `other` for both labels
rather than `code`, and `ffafp_stop_gate.py:195` exits before the refusal when
no code changed, so a synthetic-only turn never reaches it. In the 318 mixed
cases `any()` lets a real path satisfy FOLLOW, which is correct. **The defect
below is real and its blast radius is 0 live refusals.** The chain is 3 lines of
2 files:

- `~/.claude/hooks/ffafp_audit.py:694` reads
  `out.extend(present or ["<heredoc-write>"])`. When the audit cannot identify
  which real file a heredoc wrote, it emits the literal label
  `<heredoc-write>`. Its own comment at line 656 says this is a FALLBACK, *"exactly
  as `sed -i` falls back to"* the same placeholder. **It is a label, not a path.**
- `ffafp_audit.py:935` reads
  `followed = any(_scanned_before_its_own_edit(m) for m in muts)`. A FOLLOW trace
  is accepted only if a search named THAT mutation's own file before its edit.
- Therefore, for a mutation whose name is `<heredoc-write>`, **no search can ever
  satisfy the predicate**, because there is no such file to name. The gate
  reports FOLLOW missing and refuses, on every such turn, whatever the session
  does.

**AND THE ESCAPE THE GATE OFFERS DOES NOT EXIST IN ITS CODE.** Its refusal text
says to *"state in one line why none is owed (doc-only reasoning,
founder-verified, check deferred to a named next step)"*. Every one of the gate's
7 permit sites was read: they test a malformed payload, a refusal counter,
`stop_hook_active`, a missing transcript, an absent code change, and `not owed`.
**None of them reads a stated reason.** The sentence is a printed string with no
code path behind it, which is the same defect as the misquoted goal block: what
a mechanism tells the reader does not match what it does.

**2 FURTHER CONTRADICTIONS INSIDE THAT ONE FILE, both between its documentation
and its behaviour.** Its docstring states *"FOLLOW and FIND are NOT gated: their
false positives (investigate on turn N, edit on N+1) are legitimate practice, and
blocking on them is how a gate gets parked."* The live constant 24 lines below
reads `GATED = ("FIND", "FOLLOW", "ANALYSE", "FIX", "P-PASS")`, so both are now
gated. The widening is defended in a comment on the grounds that `WINDOW_TURNS =
3` removes the false positive the exclusion existed for, and that same comment
records the measured rate it was meant to cure: **FOLLOW reported missing in 22
of the last 40 turns, 55.0000%, Wilson [39.8291%, 69.2947%]** -- its own words,
*"too high to be all real"*. Separately the docstring says the gate *"interrupts
at most ONE stop per turn"*, while its live message says it refuses up to 3 times
per turn on his ruling of 2026-10-24. The docstring was not updated either time.

**WHAT THIS IS NOT.** It is not an argument for removing the gate. The gate's
ANALYSE and P-PASS halves caught 3 real defects in this very report: an untwinned
spoken file, a stale morning report, and a quotation that needed checking against
its source. Its FOLLOW half caught them too, by forcing a search of the tree that
found 263 readers of `experimental_notes/`. **The defect is the fallback label and
the missing permit, not the discipline.** The minimal repair is for the audit to
exclude a mutation it could not name from the FOLLOW predicate, since a FOLLOW
cannot be demanded for a file the audit itself could not identify. That is a
hypothesis until tested, and no change has been made.

## PROVENANCE

Producer of this record:
`<scratchpad>/render_the_termination_report_2026-11-25.py`, which lifts both
replies from `cc2.json` and `fable.json` so no quotation is retyped. The spoken
companion is re-rendered from the same source rather than copied.

**Lint note.** `scripts/note_vagueness_lint.py` reports 28 findings inside the 2
verbatim seat replies. They are left exactly as the seats wrote them: the rule
that his and others' words are never paraphrased, and the standing instruction
that external findings are presented in full and unfiltered, both outrank the
house style inside a quotation. Findings in the author's own prose were fixed.

Written under CDSFL note standard v1.9.
