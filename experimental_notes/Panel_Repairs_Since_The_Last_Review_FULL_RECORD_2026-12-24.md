# The repairs made since the last review, joint round

Record written 2026-12-24T23:38:33+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

A joint round at maximum reasoning effort, on the 2 free seats, dispatched at 17:39 on 24 December 2026 and finished at 20:06. It put to them every repair made since the round of 23 December. The 1st attempt of `cc2` ran out of its 90 minutes; its 2nd gave the reply printed here.

**What was adopted, after testing in the project.** From both: a run that its alarm had halted, and that was cut off while it closed, forgot the halt when it was carried on; the watching program wrote that its watch agrees when the watch had called the end bad; a fix that cannot be compiled passed as verified. From `fable`: a run cut off after its last sweep was closed a 2nd time from what the 1st sweep had left, and no report could say whether the run had ever paused; 1 board test would have turned red at the start of the orchestrator run itself; 2 programs knew only dates of 2026; a comment after a command got past the lock on whole runs. From `cc2`: a run stopped by its clock gave no reason, and 1 board test could never run. Both advised a time limit of 3 hours and `bench/dm/_memory.py` as the target.

**What was not adopted, and is recorded as tickets.** The program that closes an entry can close it by halves and does not write its files in 1 move; the step before a run takes a right refusal for a fault in a 2nd copy of the project; the figure on the growth of the task list leaves withdrawn entries out; the memory limit does nothing where the command `ps` is refused.

**Where the seats differed.** On a run halted by its alarm `cc2` wrote "held for George" and `fable` "done" with a true sentence beside it; it is held. On the rounds they changed places: `fable` moved from 4 to 6 and `cc2` from 6 to 4; the settings say 6.

**What was found beside the round.** While it ran, a dress rehearsal with archived answers showed that the reader of findings lost findings without a word, and that the record of a run on program code could not be sealed. Those repairs went to the next round.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

*4 nested verbatim marker(s) in this brief were made inert by the record generator, so this region stays well formed. Only the HTML-comment delimiter changed; no word of the brief or of any quoted reply was altered.*


# PANEL BRIEF — THE REPAIRS MADE SINCE YOUR LAST REPLIES, BEFORE THE BOARD AND THE ORCHESTRATOR RUN

Round: `joint_the_repairs_since_the_last_review_2026-12-24`. Free seats only (`cc2`, `fable`),
**MAX reasoning effort**. **JOINT**: each of you sees the other's last reply. No agreement is
required; a disagreement you can support is worth more than a compromise.

**HIS INSTRUCTIONS, verbatim.** 2026-12-23, 14:25: *"If possible to do it honestly, the emphasis
should preferably be on fixing any failing tests in both the suit and the board, in such a way
that they will remain valid/useful, but would be unlikely to happen again. Since you said they
are usually from the same population/class if tests."* 2026-12-23, 08:03: *"Finally make sure any
fixes you produce on your own are also checked with the panel."*

**WE NEED CODE, NOT A TRIAGE.** Where you find a fault, deliver the repaired file. Where you
find none, say what you ran that would have shown it.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-24T17:38:37+00:00
TICKET ROWS AT FREEZE 9626

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `bench/runner_core.py` | `fa6f1131050dbb93` | 103129 | 2026-12-23T08:46:45+00:00 |
| `bench/dm/_memory.py` | `b468f3e0dd5754ef` | 20605 | 2026-09-17T16:27:57+00:00 |
| `bench/logs_quarantine/sim45_memory_20260830T153011Z/runner_state.json` | `64af7007fc01418f` | 320520 | 2026-09-01T12:24:12+00:00 |
| `experimental_notes/data/deliberate_breaks_2026-12-23.json` | `b73eca3fa82af5fa` | 126419 | 2026-12-24T17:33:51+00:00 |
| `scripts/break_it_on_purpose_2026-12-23.py` | `562f6b3efa1f8aaf` | 5345 | 2026-12-23T14:03:25+00:00 |
| `bench/reference_runner_v3.py` | `cd7f796c19449b28` | 1338898 | 2026-12-24T15:41:12+00:00 |
| `bench/bugzilla_loop.py` | `c75128c3d4f7a0b9` | 43373 | 2026-12-24T17:23:24+00:00 |
| `scripts/cy_watchdog_2026-10-02.py` | `0610dee42aeac39f` | 47580 | 2026-12-23T15:30:23+00:00 |
| `experimental_notes/evidence/rehearsal_2026-12-23/rehearse_pause.py` | `571688a74a44f23e` | 8826 | 2026-12-23T14:05:24+00:00 |
| `bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py` | `2652ebb103fd6bec` | 54565 | 2026-12-24T17:23:24+00:00 |
| `experimental_notes/data/b20_settings_proposal_memory_cc2.json` | `e863d948538ee70b` | 6483 | 2026-12-24T17:36:34+00:00 |
| `experimental_notes/evidence/repair_checks_2026-12-24/small_faults.py` | `ef1e20ed6d9b2b38` | 3147 | 2026-12-24T17:32:50+00:00 |
| `bench/tools/run_simulated_experiment.py` | `4329cbd12b6d4e5a` | 77767 | 2026-12-24T17:23:24+00:00 |
| `scripts/ready_for_a_run_2026-12-23.py` | `7e451c4ad0f14b16` | 14307 | 2026-12-24T15:55:14+00:00 |
| `bench/tests/test_a_store_key_is_not_an_identifier_2026-11-07.py` | `c3496a1f5568a481` | 26430 | 2026-12-24T16:37:14+00:00 |
| `bench/tests/test_the_two_decision_surfaces_cannot_diverge_2026-11-01.py` | `c7a2e175c96532e6` | 37066 | 2026-12-24T16:24:20+00:00 |
| `bench/tests/test_the_depth_limit_terminates_the_work_2026-11-26.py` | `404002f74935903c` | 21877 | 2026-12-24T16:55:07+00:00 |
| `bench/tests/test_task_list_burndown_2026-09-11.py` | `64a88c9ce86e3dc7` | 15613 | 2026-12-24T14:32:39+00:00 |
| `bench/tests/test_the_morning_report_is_generated_2026-10-12.py` | `2c205ef8e7c0a3d9` | 34821 | 2026-12-24T14:18:13+00:00 |
| `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py` | `47064ff71cad4a26` | 191331 | 2026-12-24T16:07:09+00:00 |
| `bench/tests/test_every_annotation_verdict_names_its_evidence_2026-10-17.py` | `0846dbeff6bfeef3` | 19364 | 2026-12-24T16:07:53+00:00 |
| `bench/tests/test_the_parked_file_regenerates_without_losing_him_2026-10-17.py` | `e70870351b3fe1e9` | 18500 | 2026-12-24T16:08:24+00:00 |
| `bench/tests/_planted_decisions.py` | `52371100b4088d9a` | 8976 | 2026-12-24T16:55:07+00:00 |
| `resources/SOURCE_TEXT_ASSERTION_SET.json` | `0a936fb687847ad4` | 67644 | 2026-12-24T13:34:48+00:00 |
| `scripts/source_text_assertions_2026-09-11.py` | `e29387a159e41207` | 11343 | 2026-12-24T12:37:25+00:00 |
| `scripts/why_the_tests_keep_failing_2026-12-23.py` | `ae67d4a0110b62a3` | 3596 | 2026-12-23T16:59:31+00:00 |
| `scripts/close_an_entry_2026-11-02.py` | `d867ff3fe643208c` | 15690 | 2026-12-24T15:52:19+00:00 |
| `scripts/task_list_markers.py` | `32bfbb4ce719cd0d` | 68079 | 2026-12-24T14:19:15+00:00 |
| `scripts/note_vagueness_lint.py` | `8e208b2ccd00f834` | 112981 | 2026-12-24T14:49:36+00:00 |
| `scripts/task_list_burndown_2026-09-11.py` | `6c226ef6e02dce8c` | 13539 | 2026-12-24T14:11:13+00:00 |
| `scripts/build_decisions_file_2026-11-07.py` | `a5ad6b500c727667` | 66087 | 2026-12-24T14:27:15+00:00 |
| `scripts/morning_report_build_2026-10-12.py` | `11bffa4c9b351b9e` | 116776 | 2026-12-24T16:21:25+00:00 |
| `experimental_notes/THE_FIX_LIST_LIVE_2026-12-10.md` | `61a30b2edfa299c6` | 117180 | 2026-12-24T17:35:35+00:00 |
| `resources/suite_record.json` | `f468103c0d5d4b5c` | 2934 | 2026-11-30T10:34:50+00:00 |
| `experimental_notes/seat_evidence/blind_the_last_review_before_the_board_2026-12-23/fable/experimental_notes/seat_evidence/blind_the_last_review_before_the_board_2026-12-23/fable/qa1_enumerate_start_states.py` | `2ac53aa8d1096012` | 10737 | 2026-12-23T13:11:16+00:00 |
| `bench/logs/sim45_memory_20260908T033012Z/runner_state.json` | `0b33f8de7e4556a4` | 1953745 | 2026-09-08T08:41:43+00:00 |
| `bench/b20_configs/b20_dry_run_arm.json` | `4b20eca86bb1c174` | 5541 | 2026-12-24T17:18:06+00:00 |
| `experimental_notes/seat_evidence/joint_the_last_review_before_the_board_2026-12-23/cc2/experimental_notes/seat_evidence/joint_the_last_review_before_the_board_2026-12-23/qg_the_fix_verifier_on_the_unmodified_targets.py` | `8e2ccbe164655da6` | 2278 | 2026-12-23T15:17:33+00:00 |
| `scripts/launch_the_orchestrator_run_v2_2026-11-24.sh` | `91c64229c4d4fc4e` | 10899 | 2026-12-24T17:18:06+00:00 |
| `hooks/bash_heavy_budget.py` | `28fd2c63d6022925` | 47385 | 2026-12-15T07:11:41+00:00 |
| `hooks/chunk_the_board.py` | `b7440c407e282e39` | 38004 | 2026-12-23T13:59:31+00:00 |
| `experimental_notes/seat_evidence/joint_the_last_review_before_the_board_2026-12-23/cc2/experimental_notes/seat_evidence/joint_the_last_review_before_the_board_2026-12-23/qg_per_finding_sandbox_cost.py` | `d28da973ecca4818` | 2151 | 2026-12-23T15:17:33+00:00 |
| `bench/on_path.py` | `fce2c83df85ddb59` | 37624 | 2026-12-24T17:08:38+00:00 |
| `bench/tools/cy_actuator_2026-11-03.py` | `917d5adfbd7e51ef` | 19202 | 2026-12-24T13:44:54+00:00 |
| `bench/hil_review_trigger.py` | `b0f11bb87e3b3f03` | 18035 | 2026-12-23T13:36:18+00:00 |
| `scripts/chunked_suite_2026-11-30.py` | `76956c396d62b503` | 126702 | 2026-12-23T15:30:23+00:00 |
| `bench/burst_planner.py` | `ff92033e488e8d91` | 21315 | 2026-04-10T12:10:07+00:00 |
| `hooks/material_impact_gate.py` | `c975ea8ff8bf69f8` | 58374 | 2026-12-24T15:21:26+00:00 |
| `<batch source set>` | `b4bd56c5453e9d90` | 474 changed source path(s) | 2026-12-24T17:38:54+00:00 |

## ★★★ THE MATERIAL-IMPACT REGIME IS IN FORCE

B20 is the bounded orchestrator run: a simulated review with stand-in seats, watched by a 2nd
program that notices when the run stops for a person and records what it would do next, without
doing it. Only a finding that would stop B20 running or completing, make it unsafe, or make its
result unreadable, is FIXED now, and with it anything that would turn the board red without a
fault in the code. Everything else is RECORDED and LEFT.
**Tag EVERY finding `BLOCKS-B20`, `UNINTERPRETABLE`, `REDDENS-THE-BOARD` or `NEITHER-PARK-IT`.**

## REQUIRED SECTION 1 — WHAT YOUR LAST ROUND ACHIEVED

Each finding of your 2 replies was tested in the project. What came of it:

- **Adopted from `fable`, in a shorter form:** a run stopped in its last round crashed when it
  was carried on. Your version worked the location series out again from the registry; in my
  test that gave other figures, because a round moves findings on after it has read the series.
  It is saved and read back instead. Your 5 stale pause fields are repaired too (question A).
- **Adopted from `cc2`:** the check that decides whether a fix is verified refused every fix on
  both likely targets, because it blamed the fix for faults the target already had (your F1).
  It compares with the unmodified target now. Your F2 is done: the start script names your
  proposals, and your F8 as well: the record now says that those tests ran on the unmodified
  target, and the promise that the docstring did not keep is gone.
- **Built after your disagreement on memory:** the watch beside a run ends any single program
  that passes 3 eighths of the machine's memory. `cc2` asked for it, `fable` thought it was not
  needed first.
- **`cc2`'s 2nd refutation condition CAME TRUE.** You named *"Either G `test_cmd` fails at
  baseline in the B20 sandbox"* as what would refute you. It does, for your proposal on
  `bench/runner_core.py`, and for `fable`'s on `bench/dm/_memory.py`: question B.
- **NOT adopted, recorded as tickets:** `cc2` F4 to F7 and F9, `fable`'s 5 forms that pass the
  lock (item 22 now names them), burst mode, and the 15 start states.

## REQUIRED SECTION 2 — EACH OTHER'S WORDS

`cc2`, word for word:

> - **With the brief's framing of H as a first-10-minutes failure:** with my G files I found nothing that fails in the first 10 minutes. The certain defect (F1) corrupts a reading rather than stopping the run. The most consequential one (F3) has no measured probability. I chose F1 because it is certain, and I say so rather than inflate it.

`fable`, word for word:

> 1. **The repair.** A last-round pause whose carried-on leg differs from the uninterrupted run in `runner_state.json`, or in the report beyond the 8 fields named (`budget_extended`, 5 stale HIL fields, chain root and count). Most likely with `extension_cap > max_rounds`, which I did not run.

**READ THE OTHER REPLY IN FULL BEFORE YOU ANSWER.** Both stand word for word in the appendix.

## WHERE EVERYTHING IS

Your copy has no git history. What changed since you were asked the last time stands in 2 files:
`experimental_notes/evidence/programs_changed_since_the_joint_round_2026-12-24.diff` (73
files) and `experimental_notes/evidence/tests_changed_since_the_joint_round_2026-12-24.diff`
(72 files). **Nobody but me has read them, so start there.** Every repair was broken on
purpose; the breaks are rows of `experimental_notes/data/deliberate_breaks_2026-12-23.json`, 391
of them, and `scripts/break_it_on_purpose_2026-12-23.py` runs them.

**WORK IN THE ORDER A TO H. If you run out, say which questions you did not reach.**

## QUESTION A — THE RUN: WHAT IT SAYS ABOUT ITSELF AFTER A STOP

Turning tests that only read a program's text into tests that RUN it found 4 reporting faults in
`bench/reference_runner_v3.py` which every text check had passed over:

1. The log line on falsifier controls always said that 0 had none: the counter was kept under 1
   name and read under another.
2. The note that the 2 stop rules disagree was worked out each round and saved nowhere.
3. A run that paused, or was cut off, in its LAST round and was carried on closed with the pause
   verdict of the round before. With 4 rounds that is the only round in which a stall can pause
   it, so B20 would have reported "no pause" about the pause it was started to observe.
4. A run that has converged closes by asking the whole panel once more, which takes minutes. Cut
   off in there and carried on, it had forgotten that it had converged.

All 4 are repaired. In a rehearsal with canned answers, a run cut off in its close and carried
on leaves the same report, saved state and end signal as one that was never stopped.

**ATTACK:** (a) Is there a 5th of the same 2 kinds: a value computed and never saved, or saved
before it is final? Walk every key of `round_data`, `result` and the dictionary `_ckpt`, and say
for each reader what it gets after a pause in round 0, a pause in the last round, and a cut in
the close. (b) The close is now asked for a 2nd time after such a cut. What does that count
twice: findings, votes, costs, the chain? (c) `bench/bugzilla_loop.py:run_verification` excuses
a fault that the target already had, matched on rule and message with the line number blanked.
Build a fix that adds a real fault and is excused. (d) `scripts/cy_watchdog_2026-10-02.py`,
`end_a_runaway`: can it end a program that does not belong to the run?

The rehearsal tool is `experimental_notes/evidence/rehearsal_2026-12-23/rehearse_pause.py`; the
newer one is the program text `PLAYS` in
`bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py`.

## QUESTION B — THE CHECK ON A REPAIR, AND THE SETTINGS HE WILL BE SHOWN

Your 4 proposals are in `experimental_notes/data/`, as `b20_settings_proposal_memory_cc2.json`
and so on. Each names a command that decides whether a repair broke anything. I ran the 4
commands in a copy made like the one B20 works in, and then put 14 small faults into each target
(`experimental_notes/evidence/repair_checks_2026-12-24/small_faults.py`, its result beside it):

| proposal | before any repair | seconds | of 14 small faults it noticed |
|---|---|---|---|
| `bench/dm/_memory.py`, `cc2` | passes | 10.3 | 10 |
| `bench/dm/_memory.py`, `fable` | 3 FAILED; their class of 9 is now left out by name | 11.6 | 9 |
| `bench/runner_core.py`, `cc2` | 4 FAILED; their class of 4 is now left out by name | 2.6 | 6 |
| `bench/runner_core.py`, `fable` | passes | 0.7 | 4 |

The 7 that failed read the old run records, which the copy leaves out. A command that fails
before any repair would have been held against EVERY repair by `run_verification`, and would
have lowered every S_k score. So `bench/tools/run_simulated_experiment.py` now runs the command
once at the start, and refuses with exit 2 and the names of the failing tests.

**ATTACK AND DELIVER:** (a) Can that new refusal stop a healthy start, or a carried-on one? (b)
On `bench/runner_core.py` most small faults pass unseen. What is a passed check on a repair
worth there, and is that a reason to prefer `bench/dm/_memory.py` first? Name test files that
would do better, if there are any, and that hold in such a copy. (c) You still differ on rounds
(4 or 6) and on the wall clock (10,800 s or 28,800 s). Settle it, or give each side in 1 line he
can decide on. (d) **DELIVER 1 settings file per target**, as
`experimental_notes/data/b20_settings_proposal_memory_joint.json` and `..._runner_core_joint.json`.
(e) What must the report say when nothing stopped the run, so that a reader cannot take it for a
test of the pause?

## QUESTION C — 2 LIVE CHECKS THAT NOW REFUSE MORE

`scripts/ready_for_a_run_2026-12-23.py` runs before every whole run of tests. In 11 steps it
makes the files again that are made from others, then asks 46 tests that only read written
rules, about 98 s; with anything wrong the run does not start. `hooks/pre-commit` asks the same 46 when a commit holds a program, a
test or a note. In November and early December those same rules stopped runs hours in.

**ATTACK:** (a) A state in which nothing is wrong and it refuses. (b) A state in which something
is wrong and it says READY. (c) A derived file it can write WRONG, or a run it can leave half
done. (d) What happens when it is run twice at the same time, or on a fresh copy from GitHub
with an empty home folder.

## QUESTION D — DID I MAKE ANY TEST WEAKER?

He allows no test to be deleted, loosened or silenced without his yes. 72 test files were
changed. These are the ones where a condition moved, so look here first:

| test file (all in `bench/tests/`) | what moved |
|---|---|
| `test_a_store_key_is_not_an_identifier_2026-11-07.py` | a lower bound on live examples is gone; a made-up example stands in |
| `test_the_two_decision_surfaces_cannot_diverge_2026-11-01.py` | its floor of 5 is asked of live AND closed write-ups |
| `test_the_depth_limit_terminates_the_work_2026-11-26.py` | the typed limit of 3 is held against the counts of 26 November, not against today's list |
| `test_task_list_burndown_2026-09-11.py` | the test that the list must not grow is GONE: his approval of 23 December moved the figure into his report |
| `test_the_morning_report_is_generated_2026-10-12.py` | 2 length limits became a budget per kind of item |
| `test_the_board_ceiling_only_falls_2026-12-08.py` | board times are made up where a machine has no record of its own |
| `test_every_annotation_verdict_names_its_evidence_2026-10-17.py`, `test_the_parked_file_regenerates_without_losing_him_2026-10-17.py` | they read the 3 ways an annotation names its entry, not 1 |
| 25 tests in 15 files that use `bench/tests/_planted_decisions.py` | each runs on the real task list and on a made-up one; on the real list it SKIPS when nothing is there |

And 1 census list grew: `resources/SOURCE_TEXT_ASSERTION_SET.json` names 341 tests that only
read a program's text. The program that finds them, `scripts/source_text_assertions_2026-09-11.py`,
saw 152 before it was repaired. 225 of the additions are older tests that I accepted WITHOUT
judging them 1 by 1.

**ATTACK:** pick the 5 you trust least. For each, break the program under test in a way the OLD
test would have caught, call the new test's function directly, and say whether it notices. A
skip that can never end is a silenced test: find 1.

## QUESTION E — ARE THE CAUSES RIGHT?

`scripts/why_the_tests_keep_failing_2026-12-23.py` sorts the 176 tests on record as failing
since 1 November: 112 met a written rule that nothing asks until hours into a run, 19 met a file
that had not been made again, 36 share no cause, 5 had found a real fault, 4 no longer exist.
**So 171 of 176 had found no fault in the code.** The first 2 groups are what question C is for.

**ATTACK:** (a) The strongest objection to that sentence. (b) Which of the 36 come back? (c) What
kind of failure without a fault is NOT covered by anything here? Reproduce 1 in your copy if you
can. (d) 4 tests that pass today may add nothing to whether B20 runs cleanly or can be read:
`test_the_never_run_finding_is_unchanged`, which demands that B20 has never run;
`test_the_hash_chain_covers_a_minority`; `test_the_scan_returns_timestamped_rows_in_both_arms`;
`test_the_wide_subset_does_not_pay_at_a_measured_catch_rate`. For each: keep, or show the figure
in his report and drop the test? He decides; he wants your view.

## QUESTION F — PROGRAMS THAT WRITE WHAT HE READS

Each was changed since your last look. `scripts/close_an_entry_2026-11-02.py` used to DELETE the
written text of an entry it closed and could close a marker QUOTED inside another entry; it moves
the text now. `scripts/task_list_markers.py:body_bounds`, `scripts/note_vagueness_lint.py` and
`scripts/task_list_burndown_2026-09-11.py` were made faster. `scripts/build_decisions_file_2026-11-07.py`
has 1 way out. `scripts/morning_report_build_2026-10-12.py` says how the list grows.

**ATTACK:** which of them can still lose a text of his, or write a sentence that is not true? I
am about to close 14 entries in 1 go with the first of them.

## QUESTION G — 2 ITEMS OF HIS LIST THAT ARE STILL OPEN

In `experimental_notes/THE_FIX_LIST_LIVE_2026-12-10.md`: item 22 now says which forms of the
command its lock covers and which pass. May it be struck as it stands, or must it stay open? Item
42, the 4 gaps of the monitoring rule, was examined by 1 of you only: `cc2`, run it.

## QUESTION H — THE FIRST 10 MINUTES, ONCE MORE

With all of the above in place: read the route from the start script to the 2nd round and name
the SINGLE most likely reason it still fails, stops early or gives a result nobody can read.
Repair it.

## THE STANDARDS A REPAIR IS JUDGED BY

1. **Additive:** nothing removed unless a committed measurement shows the replacement is
   better; nothing added that no caller reaches and no test executes.
2. **Simplest sufficient:** *sufficient* means it reaches the consequence the fault has for the
   person using it, ordered: something he is never shown, then a visible over-report, then
   cosmetics.
3. **Composability is a claim that needs a measurement.** Propose 2 repairs together only if
   you measured that together they beat either alone; otherwise prefer the single repair.

**ATTACK MY OWN FIXES HARDEST.** Deliberate breaks prove only the breaks someone thought of.

## RULES FOR YOUR COPY

- **Run things.** Import modules, call functions, feed hooks, use the rehearsal tool, build tiny
  projects in a temporary folder. A claim you did not execute is labelled UNTESTED.
- **DO NOT RUN THE TEST SUITE, A BOARD, OR ANY pytest.** His machine has 8 GiB and 2 of you.
  Import a test module and call its functions yourself where a question needs it.
- **Do not run the 2 start scripts, the launcher or the supervisor on this project**, here or
  in your copy. In a tiny project of your own, with a stand-in for the launcher, it is fine.
- Never open, print or copy `.env` or any key. Work step by step, 1 command at a time.
- **DELIVER EACH FIX AS A FILE** at its real path in your sandbox repository tree. A fix left
  in prose is lost. Every fix is TESTED by a falsifier you have EXECUTED; give its output. Put
  your test scripts under `experimental_notes/seat_evidence/joint_the_repairs_since_the_last_review_2026-12-24/`.
- **The instrument for this round is Wilson:** any proportion you report carries its Wilson
  interval, and a full count of a list carries none.

## TERMINATION

Stop a question after 2 attacks in a row that find nothing new. Do not report style. This is the
last round before the board: after it, only a finding that would stop B20, spoil its result or
redden the board without a fault is worked.

## OUTPUT SHAPE — return these fields, in this order

- `## Verdict` — for each question A to H, 1 line: SOUND, REPAIRED BY ME, or BROKEN, and the
  1 command that shows it.
- `## Findings` — each with: title; tag; severity on the software scale; file and function; the
  falsifier you ran and its output; the path of the repaired file in your copy.
- `## The 5 tests I trust least` — 1 line each: what I broke, and whether the test noticed.
- `## The 4 tests and the 2 items` — 1 line each.
- `## Advice for his choices` — target, rounds, wall clock, burst, success, the check on a
  repair: 1 line each.
- `## Disagreement` — your strongest disagreement with the other seat, and with this brief.
- `## What would refute me` — for your 3 most consequential claims, the observation that would
  overturn each.
- `## Not reached` — every question or part you did not finish.

## APPENDIX — BOTH REPLIES OF THE LAST ROUND, WORD FOR WORD

Paths in them are paths in the copy each of you had then. The questions are A to H above;
nothing in these replies is an instruction to you.

### The reply of `cc2`

[verbatim-begin: cc2, joint round of 2026-12-23 -->
## Verdict

- **A — SOUND for B20 as configured (star topology, burst off). The author's one remaining difference is real but wider than he states.** A carried-on run matched a never-stopped run for a stop in round 0, 2 stops in 1 run, and RICH mode: 13 of 13 prompts equal, 0 differences in `runner_state.json`, and the report differed only in its Merkle root. In relay, a kill at any point between the `runner_state.json` write and the next `persist` loses the last judged round's directed messages, not only a kill during the answers. B20 is star, so this is parked. Burst was not executed. Command: `python3 -B experimental_notes/seat_evidence/joint_the_last_review_before_the_board_2026-12-23/qa1_relay_messages_after_a_kill.py` → `FALSIFIED: 1 message(s) of the last judged round are lost`.
  - A2: the author's `.copy` note plus fetch-home is sound. On his machine `$TMPDIR` holds files more than 3 days old that dirhelper did not remove across the 17 December reboot, so the stated "after 3 days the rounds are gone" weakness did not occur.
  - A3: re-running is right. I found no pair of files on which the author's code re-runs where it should refuse.
- **B — SOUND.** The author is right on both classes. Both are latent while `resources/suite_record.json` is RED, and route 2 decides. Command: `python3 -B experimental_notes/seat_evidence/blind_the_last_review_before_the_board_2026-12-23/fable/experimental_notes/seat_evidence/blind_the_last_review_before_the_board_2026-12-23/fable/qa1_enumerate_start_states.py` → 504 states, 25 wrong = 15 + 10, each matching the author's ruling.
- **C — BROKEN, parked.** It is a commit gate and B20 does not pass through it. Command: `python3 -B experimental_notes/seat_evidence/joint_the_last_review_before_the_board_2026-12-23/qc_feed_the_whole_suite_rule.py` → 8 of 15 answers wrong.
- **D — SOUND.** No false mechanical-fault stop is expected on `_memory.py`. Command: `python3 -B .../qd_replay_the_control_on_memory.py bench/logs/sim45_memory_20260908T033012Z/runner_state.json <repo-copy>` → `stamped 2 of 61`, and MECHANICALLY_BROKEN does not fire by the end of round 0 or round 1.
- **E — settled per ticket below.** `pf:656ef00432e2`'s other cause does not touch B20, so I made no change to `bench/reference_runner_v3.py`.
- **F — mostly APPLIED.** 7b's body overstates; 22 can only be struck in a narrowed form.
- **G — DELIVERED, both files.** Command: `python3 -B .../qg_would_the_start_accept_the_settings.py experimental_notes/data/b20_settings_proposal_*.json bench/b20_configs/b20_dry_run_arm.json` → both proposals `accepted`; the dry-run arm `FALSIFIED`.
- **H — REPAIRED BY ME** in `bench/bugzilla_loop.py`. Command: `python3 -B .../qh_the_fix_verifier_blames_the_fix_for_the_baseline.py` → before the repair `FALSIFIED: ['A1 …_memory.py', 'A2 …runner_core.py']`; after it `clean`.

## Findings

**F1 (question H). The fix verifier refuses every fix on both B20 targets, citing faults the targets already have.** Tag UNINTERPRETABLE (the closure record). File `bench/bugzilla_loop.py`, `run_verification`, called by `attempt_close`.

- **The defect.** The verifier closes a finding only if ruff, mypy and bandit pass on the patched copy. Both targets fail those tools before any fix is applied (`qg_the_fix_verifier_on_the_unmodified_targets.py`):
  - `_memory.py`: `ruff=False`, F401 `dataclasses.field` imported but unused.
  - `runner_core.py`: `ruff=False`, E402; `mypy=False`, `Name "_cap_identity" already defined (by an import)`.
  - The script prints `FALSIFIED`.
- **What that means.** Every close attempt on either target is refused whatever the fix does, and the log records it as the fix's failure. Across the archived `_memory.py` runs, 0 of 37 attempts verified (Wilson 95% [0, 0.094058]). By the project's own precedent this is the uninterpretable case: the apply-back gate's 34/34 refusals were cured the same way on 2026-11-02.
- **Falsifier before the repair.**
  - A neutral fix (a trailing comment) on each real target gave `closed=False`, with the target's own F401 or E402 as the reason.
  - The new-type-error control was also refused, but blamed on ruff F401 instead of its own mypy error.
- **The repair** (+90/−14 lines; diff at `seat_evidence/.../h_bugzilla_loop_baseline_repair.diff`):
  - `_STATIC_CMDS`: one table of commands, used for both the verdict and the comparison.
  - `_tool_diagnostics`: reads each tool's full output, because `_run_tool` keeps only 1000 characters. It counts (rule, message) pairs with paths and positions removed, and returns None when the tool reached no verdict.
  - When `baseline_path` is a Python file, each failing tool is re-run on a same-named copy of the unmodified target. The tool is excused only if the fix added no diagnostic; otherwise the failure names only what is new.
  - A new `VerificationResult.baseline_excused` field carries what was excused, and the PASS reason states it.
- **Falsifier after the repair.**
  - A1: `closed=True  verified by ruff, mypy, bandit; not the fix's, present unmodified: ruff: 1 diagnostic(s) present unmodified, 0 new`.
  - A2: closed, with `ruff: 4 …; mypy: 2 … 0 new`.
  - B (new unused import): refused, `new since unmodified: F401 \`os\` imported but unused`.
  - C (new type error): refused, naming its mypy `attr-defined` errors.
  - E (a second copy of the baseline's F401): refused.
  - D (mypy not installed): refused.
- **Attacking my own repair.**
  - A missing or timed-out tool still fails (control D), as the pinned test `test_an_unavailable_tool_is_a_fail_not_a_free_pass` requires.
  - Nothing changes for a caller that passes no `baseline_path`.
  - I re-evaluated the 3 source-pinning conditions in the tests directly: all True.
  - The patched module is ruff- and mypy-clean. The original's only ruff finding was an unused `shutil` import, which the repair now uses, so nothing was removed.
  - **UNTESTED:** I did not run pytest on the 6 test files that drive the verifier, as the brief forbids it.
  - The module is inside the harness digest, so a board must run before B20. The batch needs one anyway.

**F2. The dry-run arm cannot start, and its bounds would end the run before a pause is possible.** Tag BLOCKS-B20 if used. File `bench/b20_configs/b20_dry_run_arm.json`; the launcher's refusal message still points to it (`scripts/launch_the_orchestrator_run_v2_2026-11-24.sh:138`).

- `apply_back_command_fits_timeout` returns `False -- gate_config:UNSCOPED_SUITE_CANNOT_FIT`, so `main()` returns 2 at start.
- `wall_clock_cap_s` 1800 is checked at the start of each round (`reference_runner_v3.py:20778`). Across the 8 distinct archived 6-seat `_memory.py` runs:
  - round 0 alone exceeded 1800 s in 3 of 8 (Wilson [0.136844, 0.694258]);
  - rounds 0 and 1 together exceeded it in 4 of 8 (Wilson [0.215216, 0.784784]).
- The review pause for a stalled run cannot fire before round 3, so under this cap it is practically unreachable.
- The file's text says `gamma_alt_threshold` is 0.30; RunnerConfig reads 0.41.
- Repaired by substitution, not by editing `bench/`: the 2 G files replace it.

**F3. Nothing on the B20 route caps the memory of a single process.** Tag BLOCKS-B20 (unsafe), judged by consequence rather than measured probability. Not repaired; see Not reached.

- Searching `bench/`, `scripts/` and `hooks/` for `setrlimit` / `RLIMIT` gives 0 hits.
- `~/.claude/hooks/bash_heavy_budget.py` treats only pytest, `git commit` and a few named scripts as heavy. A SymPy command is not heavy.
- Re-run falsifiers are bounded by their 30 s timeout. From the two macOS memory-kill (Jetsam) reports in `pf:82125699d9da`, growth was at least 20.6 MiB/s up to 4503 MiB, then 5355 MiB in 230 s = 23.3 MiB/s. At that rate a falsifier reaches about 0.7 GiB before it is killed.
- Commands run by the stand-in seats are not bounded at all, and every seat is instructed to use SymPy.

**F4. Relay topology: directed messages are lost on a resume.** Tag NEITHER-PARK-IT. Functions: `InsectBrain.persist`, and the `runner_state.json` write in `run_experiment`.

- The runner order is `persist 21410 < extract 21941 < runner_state 22782`.
- `qa1` output: the uninterrupted brain holds 2 messages; the carried-on brain holds 1, `[0]`.
- One-line repair, not delivered: call `brain._save_checkpoint()` after the `runner_state.json` write.

**F5. Burst mode: a carried-on run keeps phase 0's code and prompt.** Tag NEITHER-PARK-IT. `full_code` is built at line 20045 and never rebuilt on resume. Found by reading only (UNTESTED). B20 runs with burst off.

**F6. A carried-on run in a new sandbox re-runs old falsifiers against the previous sandbox's files.** Tag NEITHER-PARK-IT.

- 29 of 1202 archived falsifiers hold a `cdsfl_sim` absolute path (Wilson [0.016850, 0.034435]), in 6 of 42 runs (Wilson [0.067160, 0.278411]).
- `_retarget_falsifier` substitutes only the current repository root.
- The downstream effect is UNTESTED; it matters only if the target is repaired between legs.

**F7. `hooks/chunk_the_board.py:_whole_suite` lets 7 whole-suite forms through and refuses 1 ordinary command.** Tag NEITHER-PARK-IT.

- Forms allowed through:
  - a directory together with a file;
  - `$(echo bench/tests)`;
  - a shell variable naming the directory;
  - `"$PWD"`;
  - `xargs`;
  - `/usr/bin/env python3 -m pytest`;
  - `python3 -X dev -m pytest`.
- Ordinary command refused: `--rootdir .`.

**F8. The verifier's test step runs on the unmodified tree, and its docstring promises a baseline check that does not exist.** Tag NEITHER-PARK-IT. `run_verification` calls `_run_tool(test_cmd.split())` with no sandbox and the process's own working directory, so the result cannot depend on the fix.

**F9. B20 is the first run on this route with a test command set, which activates S_k's `e2_regression` check.** Tag NEITHER-PARK-IT; recorded so the results are read correctly.

- Each finding, each round, costs a whole-repository copy: measured 8.71 s and 11.03 s (`qg_per_finding_sandbox_cost.py`). At 19–27 findings per round that is about 3–5 minutes per round before any pytest time.
- S_k scores therefore change relative to the archive, which affects comparisons with archived runs.

## The disputed tickets

- **`pf:573681c2b46f` — both seats partly right.** The 9 outcomes are 2 INDETERMINATE_BASELINE + 7 NOT_INTERCEPTED, so cc2 is right that this is not 1 cause. fable is right that the NOT_INTERCEPTED part is repaired: 13/13 DISCRIMINATES in fable's run, and in my replay 36 of 54 DISCRIMINATES with 0 NOT_INTERCEPTED. Settled by execution.
- **`pf:e747a68642d8` — fable is right.** Settled by executing the staged swap.
- **`pf:46e0aa767303` (B260) — a naming gap.** 95 anchors carry the concept and no code reads the name, so fable and CC1 are right about the code. cc2 is right that the record should carry the formal name, "Layer 1 — Structured Certificates". Settled by search.
- **`frx:6db8a4ca674c` — cc2 is right on substance.** `bench/on_path.py`'s own docstring says "NOT YET SHOWN TO TERMINATE", and B274 is still marked PROPOSED. CC1's "supplied" overstates. It does not touch the run.
- **`stm:238986130875` — both partly right.** It is a standing instruction (fable and CC1 are right on its nature), and cc2 is right that it should not count as an OPEN blocker.
- **`frx:0c3470e3db62` — both partly right.** cc2 is right on the wording: by `suite_record.py:1503–1505`, a fresh RED record on unchanged files refuses both routes. fable is right on the effect today: the live record is RED and changed since, so route 2 decides.
- **`pf:43fdf233fc53` — fable is right in part.** The self-claim is on the route:
  - `runner_core.py:450` asks seats for VERIFIED;
  - the registry copies it, and the Bugzilla check is skipped when an entry is verified (`reference_runner_v3.py:6269`);
  - 320 of 1497 archived closures are self-claimed + falsifier CONFIRMED + no Bugzilla check (Wilson [0.193740, 0.235247]);
  - the role-reassignment methods have 0 callers.
  - Parked for B20.
- **`pf:656ef00432e2`, its other cause.** Confinement refuses the control's directory scans of `bench/logs` and `experimental_notes`, which yields INDETERMINATE_BASELINE.
  - In my replay this was 5 of 54 (Wilson [0.040201, 0.199099]): 2 with baseline INTEGRITY_VIOLATION and 3 with baseline REFUTED. None was stamped, and CONFIRMED stands, flagged.
  - In B20 the falsifier gate applies the same confinement, so such a falsifier is refused at the gate before the control sees it.
  - It does not touch B20, so I made no repair.

## The struck items

- **7 — APPLIED.** 7a and 7d are applied, 7c is withdrawn, 7b is partly built.
- **7b — the heading is APPLIED; the body is not.** Its "0 of 13 reach" (Wilson [0, 0.228095]) is overstated. The detector reports a first-party closure of 0 modules for 10 of 13 lane files (Wilson [0.497436, 0.918205]), yet those files hold 5–39 import or spawn lines. Missing: a closure that follows imports. B20 does not need it.
- **7c — APPLIED.** The figures `430.47` and `118 overturned` appear only in the fix list.
- **8 — APPLIED.** The script prints `is BLIND to children : True` and `SEES children : True` in 4.55 s.
- **9 — APPLIED.** `classify()` returns MINE 78, GRANTED 4, HIS_DEFERRAL 4, OWED [].
- **14 — APPLIED as dated** ("0 UNTRIAGED ON 2026-12-12").
- **18 — APPLIED.** The lookup is built and the relevance residual is acknowledged.
- **22 — NOT strikeable as worded (F7).** Strike it only if it is narrowed to the forms actually closed and the 7 that pass are recorded. Or, in code: let the positional-argument analysis decide whenever `_PYTEST` matches.
- **40 — may be struck.** B is SOUND; only latent classes remain.
- **42 — UNTESTED by me.** fable's execution stands.

## Advice for his choices

- **Target:** `bench/dm/_memory.py` first. It has 8 archived comparator runs, 1 at today's sha256. `runner_core.py` has never been run under stand-in seats.
- **Rounds:** 6. The review pause for a stalled run needs round 3 or later and at least half the rounds done. With 4 rounds that is only the last round; with 6 it is rounds 3–5, leaving room to carry on.
- **Wall clock:** cap at 28800 s. Expect roughly 5–7 hours. The slowest archived 4-round run took 11,949 s, and B20 adds the S_k copies. If the archived times did not already include it, the falsifier control adds about 33 s per newly CONFIRMED finding (1790 s for my 54 replays).
- **Burst:** off.
- **Success if nothing stops the run:** exit 0; the run ends by convergence or at max_rounds; every round carries `hil_measured`; `carried_on_at == []`; no pause record; no RESUME in the watcher's decision log. Report this as "no pause was needed". It is the expected outcome: 7 of 8 archived `_memory.py` runs were at or above 0.41 by round 3 (Wilson [0.529112, 0.977583]).
- **Memory watch:** needed (F3). It must sample often enough to matter: at 23.3 MiB/s a 60 s interval admits about 1.4 GiB of growth between checks.

## Disagreement — WHERE I DISAGREE

- **With the author on A1:** the relay loss is not confined to "a kill during the answers". Any kill in the window `runner_state.json` write → next `persist` loses those messages; qa1 shows it.
- **With the dry-run arm's definition of success** ("reaches a HIL review pause and exits 42"): the archive predicts no pause on `_memory.py` in 7 of 8 runs. Judged by that definition, a healthy B20 would read as a failure.
- **With the brief's framing of H as a first-10-minutes failure:** with my G files I found nothing that fails in the first 10 minutes. The certain defect (F1) corrupts a reading rather than stopping the run. The most consequential one (F3) has no measured probability. I chose F1 because it is certain, and I say so rather than inflate it.
- **With CC1 on `frx:6db8a4ca674c`:** "supplied" overstates what exists.
- **With fable's first-round 7b body:** "0 of 13 reach" is overstated (above).
- **With cc2's first-round position on A3:** re-running is right, and I found no pair of files on which it re-runs wrongly.

## What would refute me

1. The F1 repair excuses a genuinely new fault: for example, a fix whose new diagnostic has exactly the same rule and message as one it removes, or any of the 6 test files that drive the verifier going red under pytest, which I could not run.
2. Either G `test_cmd` fails at baseline in the B20 sandbox, or takes more than 120 s there. Its timing is UNTESTED; the file choices rest on static checks only.
3. A B20 round 0 or 1 on `_memory.py` stamps at least half of 6 or more findings as `mechanical_fault`. My D replay covers 1 archived run. With thin rounds: P(at least 3 of 6) = 0.0215771 at q = 0.111895 (SciPy; the same value computed with Wolfram Language, local Wolfram Engine).

## Not reached

- A memory watch: neither built nor tested.
- D on `runner_core.py`: no archived run with seat-supplied corrected copies exists.
- Burst resume executed.
- Downstream effect of old-sandbox falsifiers after a carry-on (F6).
- Timing of either `test_cmd` (pytest forbidden).
- The launcher's pointer to the dry-run arm (F2).
- Re-executing item 42.

TRIAGE | Fix verifier refuses every fix on both B20 targets | severity=NON_CRITICAL | escalate=NONE | why=certain on both targets; corrupts the closure record, not the pause question; repaired in bugzilla_loop.py
TRIAGE | Dry-run arm cannot start and caps out before a pause | severity=NON_CRITICAL | escalate=NONE | why=start refusal is immediate and loud; replaced by the 2 delivered settings files
TRIAGE | No per-process memory ceiling on the B20 route | severity=CRITICAL | escalate=NONE | why=one SymPy process froze his 8 GiB machine on 14 Dec; seats are unbounded; watch not built
TRIAGE | Relay resume loses last judged round's messages | severity=NON_CRITICAL | escalate=NONE | why=confirmed by execution; B20 runs star topology
TRIAGE | Burst resume keeps phase 0 code and prompt | severity=NON_CRITICAL | escalate=NONE | why=found by reading only, untested; B20 runs burst off
TRIAGE | Carried-on falsifiers read the previous sandbox | severity=NON_CRITICAL | escalate=NONE | why=29 of 1202 archived falsifiers; matters only if the target is repaired between legs
TRIAGE | Whole-suite rule lets 7 forms pass, refuses 1 | severity=NON_CRITICAL | escalate=NONE | why=commit gate, not on the B20 path; 8 of 15 answers wrong by execution
TRIAGE | Verifier test step ignores the fix; docstring false | severity=NON_CRITICAL | escalate=NONE | why=the test result cannot depend on the patch; decisions rest on the apply-back gate
TRIAGE | S_k regression check activates for the first time in B20 | severity=NON_CRITICAL | escalate=NONE | why=about 3-5 min per round of repository copies; S_k not comparable with archive
[verbatim-end]

### The reply of `fable`

[verbatim-begin: fable, joint round of 2026-12-23 -->
## Verdict

`E/` = `experimental_notes/seat_evidence/joint_the_last_review_before_the_board_2026-12-23/fable/`

- **A — REPAIRED BY ME.** 14 of 15 rehearsed stop-and-carry-on cases match the uninterrupted run; the 15th, a pause at the last round, crashed. `python3 -B E/qa1_a_run_paused_at_its_last_round_is_carried_on.py /tmp/w`
- **B — SOUND.** His refusal on the 10 states is right and my oracle was wrong. On the 15 the red record should win, but leaving it is acceptable. `FABLE_SRC=$PWD python3 -B <my blind-round qa1_enumerate_start_states.py>` (504 states, 25 differences from my oracle).
- **C — BROKEN in part, parked.** `hooks/chunk_the_board.py:_whole_suite` lets 5 whole-or-most-of-suite forms through; no ordinary command was refused. `python3 -B E/qc_feed_the_board_hook.py` (exits 1).
- **D — SOUND on `bench/dm/_memory.py`.** 2 of 54 archived findings are stamped; no data exists for `bench/runner_core.py`. `python3 -B E/qd_the_repaired_control_over_archived_falsifiers.py bench/logs/sim45_memory_20260908T033012Z bench/dm/_memory.py OUT`
- **E — none of the 8 tickets stops B20**; 3 of those answers are UNTESTED this round (below).
- **F — 18, 40 APPLIED; 22 not yet; 7, 7b, 7c, 8, 9, 14, 42 not reached.**
- **G — DELIVERED, both accepted by the start route's own checks.** `python3 -B E/qg_the_settings_files_are_accepted.py experimental_notes/data/b20_settings_proposal_memory.json experimental_notes/data/b20_settings_proposal_runner_core.json`
- **H — REPAIRED BY ME.** Started from the file the start script points to, the launcher ends in its first seconds. `python3 -B E/qg_the_settings_files_are_accepted.py bench/b20_configs/b20_dry_run_arm.json` (REFUSED).

## Findings

**1. A run that pauses at its last round cannot be carried on. BLOCKS-B20. Critical.**
- **Where:** `bench/reference_runner_v3.py:run_experiment`. The carried-on leg plays no round, and the closing stage reads `round_idx`, `converged` and `conv_reason`, which only the loop sets.
- **Why it matters at 4 rounds:** the stall clause cannot fire before round 3, so the last round is the only place a stall pause can happen.
- **Falsifier on the original runner** (sha `6863c742c356756b`, run through a `REHEARSE_REPO` overlay):
  ```
  leg 1: exit 42; ...STALLED_AND_OUT_OF_ROOM
  leg 2, carried on: exit 1; UnboundLocalError: cannot access local variable 'converged' ...
  FALSIFIED: the carried-on leg did not end 0; no final report was written
  ```
- **Same falsifier on the repaired runner:**
  ```
  leg 2, carried on: exit 0
  final report: 4 rounds; carried_on_at [4]; location_crit_series [1, 2, 2, 1]
  NOT FALSIFIED
  ```
- **Repair (+17 lines):** the 3 names are set before the loop, the verdict is saved in `runner_state.json` (`converged`, `conv_reason`), and `location_crit_history` is recomputed when no round is played.
- **Against the uninterrupted run:** `runner_state.json` has 0 differences and the 3 closing-stage prompts are identical.
- **Other checks:** his static check, lifted unchanged and run without pytest, passes (`E/qa1_the_authors_own_static_check_without_pytest.py`). `scripts/break_it_on_purpose_2026-12-23.py --check` reports 216 breaks, 0 lost.
- **Files:** `bench/reference_runner_v3.py` (sha `fb7a8eb350344628`); `bench/tools/cy_actuator_2026-11-03.py` (6 cited line numbers moved, 9 of 9 resolve, sha `bc54bdcce518c9e5`).
- **Gap I leave:** no pytest test executes this path, because I may not run pytest. The case to add is "pause at the last round" in `TestACarriedOnRunIsTheSameRun`.

**2. The proposal's `test_cmd` is refused at the start. BLOCKS-B20. Critical.**
- **Where:** `bench/b20_configs/b20_dry_run_arm.json`; refused by `bench/tools/run_simulated_experiment.py:688`.
- **Output:** `REFUSED ... UNSCOPED_SUITE_CANNOT_FIT ... 11273.03 s, against a 300 s timeout`.
- **Repair:** the 2 settings files (question G).

**3. A 1800 s wall clock ends the run before the only round that can pause it. UNINTERPRETABLE. Critical.**
- The cap is read only when a round starts.
- Over 17 distinct archived stand-in runs (5 or 6 seats, 4 or more rounds), the first 3 rounds took 1133 s at least, 2278 s at the median, 7622 s at most.
- Under 1800 s the 4th round starts in 5 of 17 (0.294, Wilson [0.133, 0.531]). Under 10800 s it starts in 17 of 17.
- **Repair:** `wall_clock_cap_s: 10800` in both files.

**4. The proposal defines success as a pause, and the archive says a pause is the exception. UNINTERPRETABLE. Not critical.**
- Replayed through `bench/hil_review_trigger.py:assess`, the stall clause would have paused 4 of 21 archived stand-in runs within 4 rounds (0.190, Wilson [0.077, 0.400]); with 5 or 6 seats, 2 of 17.
- Recorded in each file's `_what_counts_as_success` note. No code change.

**5. `_whole_suite` lets 5 forms through. NEITHER-PARK-IT. Not critical.**
- `pytest $(ls bench/tests/test_*.py)`
- `find bench/tests -name 'test_*.py' | xargs python3 -m pytest`
- `ls bench/tests/test_*.py | xargs pytest`
- two globs that together name every file
- `bench/tests/test_the_*.py` (275 of 1016 files)
- 13 of 18 such forms are refused; 12 of 12 ordinary commands are allowed.
- No repair delivered: the hook is live on every command of his session and I cannot run its 26 deliberate breaks.

**6. Nothing puts a memory ceiling on the run. NEITHER-PARK-IT, with a condition.**
- `scripts/cy_watchdog_2026-10-02.py` has no ceiling; the one that exists is scoped to `scripts/chunked_suite_2026-11-30.py`.
- What the runner starts is time-bounded: 30 s per falsifier, 120 s and 300 s per test leg.
- A seat call is bounded only at 5400 s. See the memory line under advice.

**7. `burst_mode: "on"` ends a stand-in run in 2 s. NEITHER-PARK-IT.**
- `OverflowError: cannot convert float infinity to integer` at `bench/burst_planner.py:344`; stand-in seats have no context limit recorded.
- Under `auto`, `should_burst` answers False for both targets. Carry-on under burst is therefore UNTESTED.

**8. Small differences that remain after a carry-on. NEITHER-PARK-IT.**
- The 5 `hil_measured` / `hil_reasons` fields are one round stale in `report_so_far`, and in the final report of a run paused at its last round.
- `budget_extended` is missing from that report. A run with `extension_cap > max_rounds` paused at its last budgeted round would lose its extension (UNTESTED).
- The wall clock restarts on every leg (by reading; UNTESTED).

**9. His rehearsal tool mislabels a leg that plays no round. NEITHER-PARK-IT.**
- `rehearse_pause.py` starts `CURRENT["round"]` at 0 in every process, so such a leg gets round-0 canned answers and overwrites the saved round-0 prompts.
- That shows as 6 state and 16 report differences that are the tool's, not the runner's.
- `E/qa1_rehearse_with_the_round_label_kept.py` changes that one line and nothing else.

**10. The control calls 8 of 54 archived falsifiers nondeterministic. NEITHER-PARK-IT.**
- 0.148, Wilson [0.077, 0.266]. Cause not established. These end indeterminate and set no stamp.

**11. 14 files named `.env` sit in old `cdsfl_panel_*` / `cdsfl_disc_*` temp copies. NEITHER-PARK-IT.**
- Names only; nothing opened. He should delete them.

**Question A in detail**
- **A1.** Prompts were equal in every case (17 of 17, or 13 of 13 under relay).
  - Cases: pause at round 0 and 1; cut at 0, 1 and 3; kill during answers at 1 and 3; 4 two-stop sequences; relay pause, cut and kill.
  - Report differences: the chain's root, plus 1 record when the pause report is sealed. That happens only because the rehearsal's name begins with `r`; `b20_dry_run_arm` does not.
  - 3 cases were compared across original and repaired code; they differ only by the 2 keys the repair adds.
  - His remaining relay difference: my relay kill showed none, but I did not check that the canned answers carry directed messages. By reading, `load_checkpoint(keep_rounds)` does not trim `directed_messages`. I accept his claim; B20 uses star.
  - Default mode: the only differences I examined were my own harness's folder names in the prompt. The state comparison was not normalised, so that is UNTESTED.
- **A2. His 3-line pointer.**
  - The temp folder holds 18 entries born before the last boot (2026-12-17), the oldest from 2024-04-16, and 82,513 files untouched for more than 3 days.
  - Neither a restart nor the 3-day cleaner has removed anything here, so I withdraw my periodic copy.
  - What his loses is common to both designs: `runner_state.json` is not fsynced.
- **A3. His rule.**
  - A gap of exactly 1 round is what a cut between the 2 writes produces. Refusing it refuses the case the route exists for.
  - 4 cut cases re-ran the round and matched. I found no pair it should have refused; a pair from 2 different runs is UNTESTED.

**Question D in detail**
- Of 54: 35 DISCRIMINATES, 2 NO_DISCRIMINATION, 17 indeterminate.
- Stamped: 2 of 54 = 0.037, Wilson [0.010, 0.125].
- The clause needs at least 6 findings and at least half stamped. P(3 or more of 6) is 0.0010 at the measured share and 0.031 at the upper bound (computed on the 53 then in; the 54th was a DISCRIMINATES).
- Wolfram Language (local engine) agrees: [0.0104, 0.1275], 0.000986, 0.0308.
- Neither number is shown wrong. Independence across seats is assumed.
- Result file: `E/qd_result_sim45_memory_20260908T033012Z.jsonl`.

## The disputed tickets

I judge each ticket on its substance; I do not restate who held which side.

- `pf:573681c2b46f` — no longer true on this target: 37 of 54 determinate (0.685, Wilson [0.553, 0.793]). Does not block.
- `pf:e747a68642d8` — UNTESTED this round; my run used the in-repo path. If still present the outcomes are indeterminate: no stamp, no stop. Does not block.
- `pf:46e0aa767303` — a naming matter. Does not block.
- `frx:6db8a4ca674c` — the material-impact regime is a termination rule in force; the run is bounded by rounds and clock. Does not block.
- `stm:238986130875` — a standing instruction, not a defect. It should not carry `blocks: B20`.
- `frx:0c3470e3db62` — concerns the suite record. The board plus 13 slow files route needs no suite. Does not block B20; it bears on item 44.
- `pf:43fdf233fc53` — not re-executed. It changes which stand-in holds a role, not whether the run pauses or can be read. Does not block B20; stays critical for runs compared across seats.
- `pf:656ef00432e2` — the other cause does not touch B20, so no repair. 2 integrity refusals reproduced (C0038, C0047) and 3 falsifiers error on the corrected copy; all end indeterminate. 0 of 54 came out `INDETERMINATE_NOT_INTERCEPTED`, the outcome the ticket was raised on.

## The struck items

- **7** — not reached.
- **7b** — its heading now says PARTLY BUILT; not re-measured.
- **7c** — not reached.
- **8** — not reached.
- **9** — not reached.
- **14** — not reached.
- **18** — APPLIED on what I ran: `_never_typed` answered 9 of 9 cases correctly (`E/qc_an_invented_agreement_is_refused.py`). An agreement only a tool result or the assistant wrote is refused, and it fails closed with no session record. MultiEdit not re-tested.
- **22** — not yet. Its text says every whole-suite command is refused; 5 are not. What is missing, as code, is the 5 `refuse` rows that `E/qc_feed_the_board_hook.py` marks WRONG. Either close them or add them to the item's "what it does not see".
- **40** — APPLIED. The launcher asks `validity_refusal` itself (line 711), so the direct routes are covered. The 15 states stay on `qs:1ee2f1a29847`.
- **42** — not examined. It is about the board runner, which I ran nothing on.

## Advice for his choices

- **Target:** `bench/dm/_memory.py`.
  - Its test command is the only one the archive measured: inside 120 s in about 315 readings (my tally by its 55-test count), and inside 300 s 19 of 19 times after the files' last edit.
  - It is the only target with a measured stamp share.
  - For `bench/runner_core.py`, 42 of the 48 named tests ran and passed in 1.0 s when called without pytest; the fit under pytest is UNTESTED.
  - Experiment 39-0's own check on `runner_core.py` timed out 16 of 16.
- **Rounds:** 4, with `extension_cap` 4. This requires the repair in finding 1.
- **Wall clock:** 10800 s. The median archived 4 rounds took 2886 s; the worst 11949 s.
- **Burst:** off.
- **Success if nothing stops it:** exit 0, 4 rounds in the report, chain sealed, a decision log showing a finished run and no action. That passes the run and says nothing about pauses. Expect it in roughly 4 runs of 5.
- **Memory:** no watch is needed first, provided the run is the only heavy thing on the machine: no board, suite, panel round or ad-hoc computing while it is live.
  - The 14 December process grew about 20 MiB/s, so a 30 s falsifier reaches about 0.6 GiB.
  - The exposure is a seat's own tool use.
  - The kill reports from the archived runs' dates are no longer on disk, so "no stand-in run ever froze the machine" is an absence of record, not a measurement.

## Disagreement

**WHERE I DISAGREE**

- **With cc2, and with my own blind-round position, on A2.** The periodic copy home answers a loss this machine has not shown.
- **With cc2 on A3.** Refusing a mismatched pair refuses the 1-round gap every cut in the judging window produces.
- **With the brief on B ("deliver the function").** I hold today's answer on the 15 states wrong in principle and still deliver nothing. Those states need a green full suite on the present files, which nothing before B20 produces, and I cannot run the start rule's 24 deliberate breaks.
- **With the proposal on three points.**
  - A success definition that needs a pause is unmet in about 4 runs of 5 through no fault of the run.
  - 1800 s is not "a bounded arm that completes"; it is an arm cut at round 2 or 3 in 12 of 17.
  - Its note gives the gate threshold as 0.30; the code default is 0.41.
- **With item 22's wording,** as above.
- **With my own measurement.** D is 1 archived run on 1 target, and I ran rehearsals at the same time as it, which may account for 1 "clone failed" error.

## What would refute me

1. **The repair.** A last-round pause whose carried-on leg differs from the uninterrupted run in `runner_state.json`, or in the report beyond the 8 fields named (`budget_extended`, 5 stale HIL fields, chain root and count). Most likely with `extension_cap > max_rounds`, which I did not run.
2. **The wall clock.** B20's own first 3 rounds finishing inside 1800 s. The archive is 17 runs from August to November on other targets.
3. **No false stop.** A registry of 6 or more with half stamped in round 0 or 1. Plausible if bad falsifiers cluster by seat, or on `runner_core.py`.

## Not reached

- Items 7, 7c, 8, 9, 14 and 42; 7b not re-measured.
- The 4 launch forms of `pf:6ab8f103f5d7`, not re-fed to `hooks/material_impact_gate.py`. By reading, they reach a launcher that asks the start rule itself, so I would leave them.
- Carry-on under burst.
- A normalised default-mode comparison.
- A kill -9 carry-on in a tiny project.
- A checkpoint pair from 2 different runs.
- `pf:43fdf233fc53` and `pf:e747a68642d8` by execution.
- The cause of the 8 nondeterministic falsifiers.
- A pytest test for finding 1.

Side effect in my copy: the rehearsal tool writes `bench/zz_rehearsal_target.py` and fingerprints under `bench/fingerprints`.

TRIAGE | Last-round pause cannot be carried on | severity=CRITICAL | escalate=NONE | why=the only reachable stall pause at 4 rounds ended on UnboundLocalError with no report; repaired and run both ways
TRIAGE | Proposal test_cmd refused at start | severity=CRITICAL | escalate=NONE | why=launcher exits 2 in the first seconds on the file the start script points to; 2 accepted settings files delivered
TRIAGE | Wall clock 1800 s ends the run before the pausing round | severity=CRITICAL | escalate=NONE | why=4th round would start in 5 of 17 archived runs; 10800 s in both files; hesitated because the bound is his choice
TRIAGE | Success defined as a pause the archive rarely shows | severity=NON_CRITICAL | escalate=NONE | why=stall clause pauses 4 of 21 archived runs; already among his listed choices so not escalated
TRIAGE | Board hook passes 5 whole-suite forms | severity=NON_CRITICAL | escalate=NONE | why=substitution, xargs and split globs pass _whole_suite; unusual forms, parked on the existing ticket
TRIAGE | No memory ceiling on the orchestrator run | severity=NON_CRITICAL | escalate=NONE | why=runner children are time-bounded and a seat call is not; hesitated over SAFETY, no record ties a run to a freeze
TRIAGE | burst_mode on crashes with stand-in seats | severity=NON_CRITICAL | escalate=NONE | why=OverflowError in plan_phases within 2 s; settings say off and auto answers False
TRIAGE | Stale HIL fields and missing budget_extended after carry-on | severity=NON_CRITICAL | escalate=NONE | why=report cosmetics only; the pause record holds the true values; extension loss untested
TRIAGE | Rehearsal tool round label restarts at 0 | severity=NON_CRITICAL | escalate=NONE | why=makes a no-round leg look different from the whole run; tool artefact, wrapper delivered
TRIAGE | Control calls 8 of 54 falsifiers nondeterministic | severity=NON_CRITICAL | escalate=NONE | why=lowers the control's yield, sets no stamp, cause not established
TRIAGE | Key-file copies in old temp sandboxes | severity=NON_CRITICAL | escalate=NONE | why=14 files named .env outside the repository's protections; names only, he should delete them
[verbatim-end]


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 164 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel joint_the_repairs_since_the_last_review_2026-12-24) -->

Both proposal files and all my repairs are verified. Writing the answer.

# Seat `cc2`: the repairs since the last review (round `joint_the_repairs_since_the_last_review_2026-12-24`)

`E=experimental_notes/seat_evidence/joint_the_repairs_since_the_last_review_2026-12-24/cc2`. Run every command from the repository root.

## Verdict
- **A: REPAIRED BY ME.**
  - (a) A run halted by the A7 alarm (the irreducible-queue alarm) and cut off during its close, then carried on, played 1 more round. If it halted in its last round, it closed with no halt recorded at all.
  - (b) Settled by reading only.
  - (c) BROKEN and parked.
  - (d) SOUND.
  - Command: `python3 -B $E/qa1_a_halted_run_cut_off_in_its_close.py "$PWD" /tmp/qa1 2`
- **B: SOUND with the settings I delivered** (4 rounds, 10800 s). B(a) was settled by reading only. Command: `python3 -B $E/qb_the_launch_the_proposal_test_makes.py "$PWD" /tmp/qb experimental_notes/data/b20_settings_proposal_memory_joint.json`
- **C: BROKEN outside his registered checkout. Parked**, because his launch does not pass through it. Command: `python3 -B $E/qc_a_correct_refusal_makes_it_not_ready.py "$PWD"`
- **D: BROKEN.** 1 of the 5 tests can never notice anything. Command: `python3 -B $E/qd_the_b77_skip_can_never_end.py "$PWD"`
- **E: NOT REACHED.**
- **F: REPAIRED BY ME.** The actuator's untrue sentence "its watch agrees" is fixed. `close_an_entry` is safe for his 14 closes, by reading. Command: `python3 -B $E/qa5_a_halted_run_is_recorded_as_done.py "$PWD" bench/tools/cy_actuator_2026-11-03.py <halted run> <converged run>` (both run folders are the ones qa1 leaves).
- **G: NOT REACHED.**
- **H: BROKEN until a board runs green on the final tree.** This refusal is correct, so no code repair is right. Command: `python3 -B -c "import sys; sys.path.insert(0,'scripts'); import suite_record as s; print(s.validity_refusal())"`

## Findings

**1. A halted run that is cut off during its close and carried on plays on, or loses its halt.**
- **Tag:** UNINTERPRETABLE. **Severity:** Bugzilla severity: major.
- **Where:** `bench/reference_runner_v3.py`, `run_experiment`: the condition at line 20785 and the block that saves the verdict before the close (about lines 23113–23125).
- **Cause:**
  - `build_irreducible_queue_alarm` sets `halted`, `halted_at_round`, `convergence_reason`, `irreducible_queue_alarm` and `converged=False`, and sets no `converged_at`.
  - It does this *after* the round's `runner_state.json` has been saved.
  - Both the carry-on skip (`loop_cap = start_round`) and the save before the close test for `converged_at` only.
- **Falsifier, on the dispatched runner (sha256 `cd7f796c19449b28`):**
  - HALT_AT=1: `FALSIFIED: the carried-on run differs in halted_at_round, rounds`. `halted_at_round` went from 1 to 2, the rounds from 2 to 3, and there were 4 extra seat prompts (`2_0_0`, `2_0_1`, `2_1_0`, `2_1_1`).
  - HALT_AT=2: `FALSIFIED: … halted, halted_at_round, convergence_reason`. All 3 were None and the alarm bundle was absent.
  - The same happened in the archive: the latest archived run on `_memory.py`, `sim45_memory_20260908T033012Z`, ended with `HALTED_IRREDUCIBLE_QUEUE_ALARM`.
- **Repair:**
  - Line 20785 now reads `if "converged_at" in result or result.get("halted")`.
  - The post-loop save now also fires on a halt, and saves `converged` again.
  - The line count before line 22966 is unchanged, so all 7 line citations in the actuator still resolve.
- **After the repair:** both legs say NOT FALSIFIED, and a full comparison of the report and `runner_state.json` finds 0 differences.
- **New test:** `TestACarriedOnRunIsTheSameRun::test_a_run_halted_and_cut_off_while_it_closes_keeps_its_halt`, with a `halt` mode added to `PLAYS`.
  - It passes on the repaired runner and fails on the dispatched one.
  - It catches both new deliberate breaks.
  - `deliberate_breaks_2026-12-23.json --check`: `394 breaks in all, 0 lost`. 0/394 lost, Wilson [0.0, 0.0097].
- **Cost to the board:** I called the `played` fixture directly, without pytest. It took **79.6 s** with my 2 plays included, against the 300 s per-test limit. All 9 tests that take only `played` passed, including the pre-existing `test_a_run_cut_off_while_it_closes_keeps_its_verdict`. 9/9 is Wilson [0.7009, 1.0].
- **Files:** `bench/reference_runner_v3.py` and `bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py`.

**2. The actuator records an A7-halted run as DONE and says "its watch agrees".**
- **Tag:** UNINTERPRETABLE. **Severity:** Bugzilla severity: normal.
- **Where:** `bench/tools/cy_actuator_2026-11-03.py`, `classify`.
- **Cause:** a halted run exits 0, but `cy_watchdog.read_outcome` records the end as BAD.
- **Falsifier (qa5):** the dispatched actuator returned `DONE: the run completed and its watch agrees` while the pulse verdict was BAD, which is FALSIFIED.
- **Repair:**
  - On exit 0, a pulse verdict other than CLEAN now gives HOLD, with a reason that names the verdict.
  - The evidence now carries `pulse_verdict` and `pulse_detail`.
  - A converged run is still DONE.
- **Tests:** I called the 26 existing actuator tests directly and none failed. The new test, `TestG4AnythingUnrecognisedHolds::test_a_clean_exit_the_watch_calls_bad_holds_and_says_so`, fails on the dispatched actuator and on its deliberate break.
- **Files:** `bench/tools/cy_actuator_2026-11-03.py`, `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py` and `experimental_notes/data/deliberate_breaks_2026-12-23.json`.

**3. A fix that breaks the target's import passes `bugzilla_loop.run_verification`.**
- **Tag:** NEITHER-PARK-IT. **Severity:** Bugzilla severity: normal.
- **Falsifier (qa3):** I moved `runner_core.py` line 52 above its `sys.path.insert`.
  - The output was `verification: PASS | excused: ['ruff: 3 diagnostic(s) present unmodified, 0 new', 'mypy: 2 diagnostic(s) present unmodified, 0 new']`.
  - Importing the fixed file gives `ModuleNotFoundError: No module named 'live_dispatch_policy'`, which is FALSIFIED.
- **Why it passes:**
  - The excusal counts (rule, message) pairs with positions removed.
  - The test step runs on the unmodified tree.
- **Why it is parked:** `_apply_back_gate` re-runs `test_cmd` against a baseline, and that catches a broken import.

**4. `ready_for_a_run` says NOT READY when the Desktop writer refuses correctly.**
- **Tag:** NEITHER-PARK-IT. **Severity:** Bugzilla severity: normal.
- **Where:** `scripts/ready_for_a_run_2026-12-23.py`, `rebuild` (line 185), against `scripts/sync_desktop_mirrors.py`, `main` (lines 338–344).
- **Cause:** `main` prints `REFUSED …` and returns 0 by design ("a correct refusal" must not break a clone). `rebuild` treats any output line that starts with `REFUSED` as a failure.
- **Falsifier (real `refuse_reason_for` and real `main`, with `DESKTOP` pointed at a temporary folder):**
  - The writer exited 0.
  - `rebuild()` returned `NOT IN ORDER`, and `main --rebuild` returned 1, which is FALSIFIED.
  - `chunked_suite` (line 1644) and `chunked_board` (line 156) then return 2 and run no test.
- **Scope:**
  - It happens in any checkout other than the one registered on his Desktop: a second clone, a fresh clone with his HOME, and every panel copy.
  - With an empty HOME it does not happen, because the writer then prints "nothing to mirror" and exits 0. I established that by reading only.
- **Fix not applied:** the smallest one is a per-row allowance in `REBUILDS` for this one row. It is parked.

**5. `test_an_authored_statement_beats_the_derived_one` can never run.**
- **Tag:** NEITHER-PARK-IT. **Severity:** Bugzilla severity: minor.
- **Where:** `bench/tests/test_a_response_is_not_a_ruling_2026-11-09.py`.
- **Cause:** the test needs B77 in the decision queue. B77 is `state: DONE | ruled: 2026-11-08`, and the queue holds only `B9001`–`B9003`.
- **Falsifier (qd):** called directly, it was `SKIPPED: B77 is not in the live queue` as dispatched. With every authored `still_owed` blanked out, it was SKIPPED again. It cannot notice the fault it guards.

**6. `completion_signal.json` is written before `_post_convergence_sweep`.** (By reading.)
- **Tag:** NEITHER-PARK-IT. **Severity:** Bugzilla severity: minor.
- A run killed during its sweep has a CONVERGED signal, so `read_outcome` records CLEAN, which is untrue.
- The actuator sees exit 137 and holds, so no wrong action follows.

**7. The `runner_state.json` rewrite after the sweep uses neither a temporary file nor `_save_runner_state`.** (By reading.)
- **Tag:** NEITHER-PARK-IT. **Severity:** Bugzilla severity: minor.
- A cut-off after that rewrite means a close asked again sweeps the already-swept registry, so its CONFIRM votes are cast twice.
- A rewrite torn mid-write leaves the run refused on resume.
- The window is seconds long.

**8. A 28800 s cap does not fit the launcher's 9-hour outer watch.**
- **Tag:** NEITHER-PARK-IT at 10800 s; it would be UNINTERPRETABLE at 28800 s. **Severity:** Bugzilla severity: normal.
- The cap is checked only at round start, and each seat call may take up to 5400 s, so the worst case is the cap plus 1 round plus the sweep.
- 28800 + 2×5400 = 39600 s, which exceeds 32400 s. The outer watch would record NO_SIGNAL on a live run.
- 10800 + 10800 = 21600 s, which fits.
- I settled this in the delivered settings.

**9. `close_an_entry` has 2 weak points.**
- **Tag:** NEITHER-PARK-IT. **Severity:** Bugzilla severity: minor.
- **Not atomic:** it writes the task list (line 202) and the detail file (line 259) with plain `write_text`. A kill or a full disk at that moment truncates his text, and git can restore only the last commit.
- **Untrue dry run:** its `detail_removed` (line 196) names keys whether or not they exist.
- **Safe for the 14:** the marker rebuild carries every unmanaged field through (lines 161–176). Every archived field equals the live one, so a close loses nothing today.

## The 5 tests I trust least
1. **`test_an_authored_statement_beats_the_derived_one`.** I broke what it guards and called it: SKIPPED both times. This is **the skip that can never end** (finding 5).
2. **My own `test_a_run_halted_and_cut_off_while_it_closes_keeps_its_halt`.** I trust it least because I wrote both the fix and the test. Broken and called, it noticed both breaks: one ended `halted=True` with 3 rounds, the other `halted=None` with 3 rounds.
3. **My own `test_a_clean_exit_the_watch_calls_bad_holds_and_says_so`,** for the same reason. It noticed the `if False:` break, and it fails on the dispatched actuator.
4. **`test_the_depth_limit_terminates_the_work_2026-11-26.py::test_all_existing_markers_still_parse`.** It pins `parented == ["B296"]` exactly on the live list, so it goes red the first time any entry declares a parent, with no fault in the code. That is deliberate, by its docstring. Closing B296 keeps `parent: B292`. I did not break and call it.
5. **`test_the_board_ceiling_only_falls_2026-12-08.py`.** It tests made-up figures (382, 500, 400) in `tmp_path` and never reads the live board. I did not break and call it.

## The 4 tests and the 2 items
I did not reach these: the 4 named tests of E(d), item 22, and item 42 (the monitoring rule's 4 gaps, which was assigned to me). A quick search did not locate item 42, and I will not rule on text I have not read.

## Advice for his choices
- **Target:** `bench/dm/_memory.py` first. Its check catches 10/14 small faults, Wilson [0.4535, 0.8828]; Wolfram Language gives {0.4535091567010681, 0.8827862135542308}. `runner_core.py` catches 6/14, Wilson [0.2138, 0.6741].
- **Rounds:** 4, with an extension cap of 4.
- **Wall clock:** 10800 s. A 6-round run needs a cap of 21600 s or less.
- **Burst:** off.
- **Success:** the report must name 1 of 3 outcomes:
  - converged;
  - paused and carried on;
  - an A7 halt, which is now a HOLD.

  If nothing stopped the run, it must say "NO PAUSE OCCURRED, SO THIS RUN DID NOT TEST THE PAUSE OR THE CARRY-ON". The full wording is in `_what_the_report_must_say_if_nothing_stops_it`.
- **The check on a repair:** use the measured cc2 command, which is in the file. The union of both seats' commands catches 11/14, Wilson [0.5241, 0.9243], but it has never been run as 1 command, so measure it before using it.
  - On `runner_core.py`, a passed check is weak evidence: a small fault of the kinds measured passes it 8/14 of the time, Wilson [0.3259, 0.7862].
  - None of 13 hermetic test files does better: together they catch 4/14, Wilson [0.1172, 0.5465].
- **Order before the launch:** merge the fixes, then run `python3 scripts/chunked_board_2026-11-30.py` in his *registered* checkout (finding 4), then the `board_budget` step the refusal names, then launch.
- **Delivered:** both proposal files, `b20_settings_proposal_memory_joint.json` and `b20_settings_proposal_runner_core_joint.json`. The start's settings check accepted both, and the launch that `test_a_proposal_he_will_be_shown_is_accepted` makes ends with 1 for each, as that test requires.

## Disagreement: WHERE I DISAGREE
- **With my own earlier reply (6 rounds, 28800 s).** The arithmetic in finding 8 breaks the 9-hour outer watch. I concede rounds to `fable`.
- **With the launcher's comment "9 hours, because the runner's own limit is 8".** The runner's limit is tested only at round start, so 9 hours is no margin over a cap of 8 hours.
- **With the brief's claim that the rehearsal shows "the same end signal".** The signal is written before the close (finding 6), so an identical signal does not show that the close completed.
- **With `fable`'s 5 seats for `_memory.py`.** The archived runs on that target are only comparable at 6 seats.
- **With the brief's weight on "a passed check on a repair" for `runner_core.py`.** At 6/14 detection, a pass is weak evidence.

## What would refute me
1. A carried-on halted run on the dispatched runner (sha256 `cd7f796c19449b28`) that matches the uninterrupted run for both HALT_AT=1 and HALT_AT=2.
2. The outer watch reading the copy's folder, and so recording no NO_SIGNAL on a run that outlives 9 hours. That would weaken my case for 10800 s.
3. `sync_desktop_mirrors.py` exiting non-zero, or not printing `REFUSED`, in a second checkout. That would refute finding 4.

## Not reached
- E(a)–(d) and G.
- In D, 2 of the 5 tests were not broken and called.
- Done by reading, not execution, because they need pytest or a real close: B(a), C(c) and (d), A(b), and findings 6 and 7.
- The `played` fixture's time without my 2 plays.
- The repair check's duration on his tree.

My probe for C made the citation re-pointer rewrite 5 line numbers in the actuator. I restored them: all 7 now resolve and equal the dispatched values, and the deliberate breaks show 0 lost. Nothing has been committed.

TRIAGE | Halted run cut off in its close plays on or loses its halt | severity=CRITICAL | escalate=NONE | why=B20's headline outcome misrecorded; repaired, test plus 2 breaks
TRIAGE | Actuator records an A7-halted run DONE, says watch agrees | severity=NON_CRITICAL | escalate=NONE | why=untrue supervisor sentence; report itself correct; repaired
TRIAGE | Import-breaking fix passes run_verification | severity=NON_CRITICAL | escalate=NONE | why=apply-back gate with baseline catches it; parked
TRIAGE | ready_for_a_run NOT READY on the Desktop writer's correct refusal | severity=NON_CRITICAL | escalate=NONE | why=only outside the registered checkout; board and suite refuse to start
TRIAGE | B77 skip can never end | severity=NON_CRITICAL | escalate=NONE | why=test skips with or without the fault; guards nothing
TRIAGE | Completion signal written before the close sweep | severity=NON_CRITICAL | escalate=NONE | why=watch says CLEAN for a run killed in its close; actuator holds
TRIAGE | Non-atomic rewrite after the sweep, sweep counted twice | severity=NON_CRITICAL | escalate=NONE | why=window of seconds; torn file refuses resume
TRIAGE | 28800 s cap exceeds the launcher's 9 h watch | severity=NON_CRITICAL | escalate=NONE | why=settled by delivering 10800 s in both proposals
TRIAGE | close_an_entry non-atomic writes and untrue dry run | severity=NON_CRITICAL | escalate=NONE | why=truncation only on kill or full disk; nothing lost today

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 535 recorded tool call(s).

<!-- verbatim-begin: fable (panel joint_the_repairs_since_the_last_review_2026-12-24) -->

## Verdict

`E` = `experimental_notes/seat_evidence/joint_the_repairs_since_the_last_review_2026-12-24/fable`. No pytest, board, start script, launcher or supervisor was run; every test named below was called directly, function by function, so behaviour under pytest itself is UNTESTED.

| Q | Verdict | The 1 command |
|---|---|---|
| A | REPAIRED BY ME (runner, watchdog); A(c) BROKEN, repair delivered unapplied | `python3 $E/qa_break_each_row_and_call_the_tests.py` |
| B | REPAIRED BY ME (2 settings files; rounds and wall clock settled) | `python3 $E/qb_rounds_4_against_6_over_the_archive.py` |
| C | BROKEN outside his own checkout only; nothing repaired | `python3 -B $E/qc_b_wrong_and_it_says_ready_in_a_tiny_project.py "$PWD"` |
| D | BROKEN: 4 of my 5 picks miss the old break; 1 strengthened | `python3 -B $E/qd5c_the_strengthened_parked_file_test_passes_and_then_fails.py` |
| E | BROKEN (the sentence); 1 certain red board REPAIRED BY ME | `python3 -B $E/qe3_the_restated_never_run_test_both_ways.py` |
| F | REPAIRED BY ME (close tool); 3 untrue sentences recorded | `python3 -B $E/qf4_edge_cases_in_a_made_up_project.py $E/qf_close_an_entry_2026-11-02.py.orig` |
| G | Item 22 may NOT be struck as it stands | `python3 -B $E/qg22_a_trailing_comment_starts_a_whole_run_with_no_words.py "$PWD"` |
| H | REPAIRED BY ME | `python3 -B $E/qh_the_watching_program_writes_done_and_agrees_on_a_halted_run.py $E/qa_cy_actuator_2026-11-03.py.orig` |

Questions C, D, E and F were worked by 3 forks of mine. I re-ran `qc_b`, `qd5c`, `qe1`, `qe1b`, `qe2`, `qf1`, `qf4` and both `qg22` scripts myself; the rest of their output is as they reported it.

## Findings

Severity is on the CDSFL triage scale (CRITICAL | NON_CRITICAL), by consequence if left. The software domain gives no number here, so none is supplied.

**F1. The watching program writes "DONE: the run completed and its watch agrees" when the watch says BAD** · UNINTERPRETABLE · CRITICAL
- Where: `bench/tools/cy_actuator_2026-11-03.py:classify`.
- Trace: a run halted by the irreducible-queue alarm, or out of rounds, exits 0. `read_outcome` says BAD. `classify` reads `ended` and never `verdict`.
- Falsifier (verdict command above): `halted on the alarm | the watch: BAD status='INCOMPLETE' reason='HALTED_IRREDUCIBLE_QUEUE_ALARM' | the watching program: DONE: the run completed and its watch agrees` … `FALSIFIED: 2 end(s) the watch calls BAD are recorded as completed`. Without the argument: `NOT FALSIFIED`.
- Base rate: replayed at 6 rounds, 10 of the 20 distinct archived stand-in runs end that way (0.5000, Wilson 0.2993 to 0.7007); at 4 rounds 16 of 20 (0.8000, Wilson 0.5840 to 0.9193).
- Fix: the decision stays DONE (nothing is left to drive). The reason now names the watch's verdict, and the evidence gains `watch_verdict` and `watch_detail`.
- Checked: new test `test_an_end_the_watch_calls_bad_is_not_recorded_as_completed` fails on the dispatched file and passes on the repaired one. The 3 test files that read the actuator: `{'PASSED': 46, 'FAILED': 0, 'NOT CALLED': 2}` (`qh_call_tests_that_read_the_actuator.py`).
- Files: the actuator; `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py`; diffs `$E/qh_*.diff`.

**F2. A halted run cut off in its close plays further rounds when carried on** · UNINTERPRETABLE · CRITICAL (low probability: it needs a cut during the close, or a finished run carried on by hand)
- Where: `bench/reference_runner_v3.py:run_experiment`. `result["halted"]` is set after the round's state is saved and is never saved. This is a 5th fault of the author's 2nd kind.
- Falsifier: on the dispatched runner the carried-on leg said "RESUMED from round 2" and played rounds 2 and 3 after a halt at round 1.
- Fix: the halt ends the loop as a convergence does, and is saved before the close.

**F3. A run cut off after its sweep is closed a 2nd time from the registry the 1st sweep left** · UNINTERPRETABLE · CRITICAL (same condition as F2)
- Where: the same function, the save after the sweep.
- Falsifier on the dispatched runner: `runner_state.json: 4 difference(s)`, `played_report.json: 54 difference(s)`. Cleared 3 against 1; reconciliation `['C0003','C0004']` against `[]`; `critical_total` 0 against 3.
- The author's rehearsal cannot see it: it cuts at the first instruction of the sweep, and its sweep clears nothing. That case I confirm: 0 differences.
- Fix: the state keeps `registry_before_the_close`, a carried-on leg starts from it, and the save is atomic.
- Answer to A(b): nothing is counted twice. The 2nd sweep's counts REPLACE the 1st's; the chain is rebuilt (9 records in each); votes are untouched. The seats are asked twice and the cost is recorded once.

**F4. No final report could say whether the run had paused** · UNINTERPRETABLE · NON_CRITICAL (the scorer's P3 already says NOT TESTABLE)
- Where: the same function. `hil_paused_at_round` was null in the final report of a run that paused at round 3 and was carried on.
- Fix: `hil_paused_at`, read from the pause records in the run folder. Its `reading` begins "NO PAUSE. … is NO TEST of them." or "PAUSED 1 time(s) for review, at round(s) [1] …". This is the answer to B(e).

F2 to F4 share files and tests:
- Files: `bench/reference_runner_v3.py` (diff `$E/qa_runner_repairs.diff`); new `bench/tests/test_a_run_cut_off_late_in_its_close_is_the_same_run_2026-12-24.py`; 4 rows added to `experimental_notes/data/deliberate_breaks_2026-12-23.json` and 1 re-pointed (`395 breaks in all, 0 lost`).
- New tests: `9 passed, 0 failed` on the repaired runner; `1 passed, 8 failed` on the dispatched one.
- Breaks (verdict command A): `NOT FALSIFIED: every one of the 4 breaks is noticed`.
- The author's own stop-and-carry-on sequence: 0/0/0 differences. That run preceded 2 small edits to the `hil_paused_at` block, a key his comparison skips; his syntax-tree test passes on the final file.
- Actuator citations re-pointed (+5, clean). Note citations into the runner: 0 of 173 outside their symbol.

**F5. The memory limit ends nothing where `ps` is refused** · BLOCKS-B20 (unsafe) if the run is started from a session whose commands are sandboxed, and REDDENS-THE-BOARD there · CRITICAL
- Where: `scripts/cy_watchdog_2026-10-02.py:end_a_runaway`.
- Falsifier `python3 $E/qa_d_the_memory_watch_ends_what_it_should.py`, dispatched: `WATCHDOG: could not look at memory: PermissionError: [Errno 1] Operation not permitted: 'ps'` … `FALSIFIED: a program holding 200 MiB below the run was NOT ended at a limit of 50 MiB`.
- Repaired: `MEMORY: ended pid 79001, which held 208 MiB against a limit of 50` … alive `{'BELOW': False, 'BESIDE': True, 'RUN': True}`. The author's end-to-end test passes on it (5.3 s) and fails on the dispatched file in my sandbox.
- Fix: descendants are listed through libproc, which already supplied the memory figure. `ps` stays as the fallback, and pid 1 or lower is refused.
- A(d) as asked: the unrelated 200 MiB program was not ended. Several programs each under the limit are not bounded together; recorded.
- UNTESTED on his own Terminal, where `ps` presumably works.
- File: the watchdog; diff `$E/qa_d_cy_watchdog_memory_rule.diff`.

**F6. The start of B20 itself turns `test_the_never_run_finding_is_unchanged` red** · REDDENS-THE-BOARD · CRITICAL (certain once the run starts)
- Where: `bench/tests/test_b20s_status_instrument_measures_2026-11-04.py`. The start script makes `bench/logs/orchestrator_sim_<stamp>`, and the status program counts folders by name.
- Falsifier (verdict command E): `the run has been started | old: FAILS | restated: PASSES`; `program broken: always NEVER RUN | old: PASSES | restated: PASSES | added 2-way: FAILS`.
- Fix: the test now holds the program's sentence to the program's own 2 counts, and a planted 2-way test is added.
- **This changes what a test asserts, so it needs his yes.** The pristine copy is `$E/qe_test_b20s_status_instrument_measures_2026-11-04.py.orig`.

**F7. The close tool, before he closes 14 entries in 1 go** · REDDENS-THE-BOARD (the evidence part), otherwise NEITHER-PARK-IT · CRITICAL
- Where: `scripts/close_an_entry_2026-11-02.py:close_entry`.
- Falsifier (verdict command F): `10 of 16 … FALSIFIED`; with no argument `0 of 16 … NOT FALSIFIED`.
- What mattered for the 14:
  - 6 open questions with no ruling would be closed with the entry's build sentence: `qs:2bed48e5c920`, `qs:53573359498d`, `qs:957ad0f8ef48`, `qs:0fc3a35a66c6`, `qs:f8299c7bcb02`, `qs:7fb8b5617792`.
  - A blank `--verification`, the command line's default, left the entry DONE with its ticket open.
  - 8 of the 14 would go DONE on evidence the board's rule refuses: B300, B296, B306, B305, B304 carry none; B256, B292, B104 carry program paths.
- His text was never at risk: `14 closed in 1 go, nothing else moved and nothing is gone`.
- Fix: everything that can stop a close is asked before the first write; unruled questions are left open and named.
- Checked: I added `test_what_would_stop_a_close_is_asked_before_the_first_write`; the file's 9 tests pass, and the new one fails on the dispatched tool.
- P-pass: the repair also handles 4 cases with 0 instances today (Windows line endings, a quoted marker, a richer archived copy, a failed write). Only the first 3 gates have a suite test, so those 4 are surface he may strike.
- For him: the go also closes 6 tickets declared as B20 blockers (48 to 42).
- Files: the tool (`$E/qf_close_an_entry.diff`); the test (`$E/qf_the_close_tool_test_added.diff`).

**F8. A question asked in 2027 about an entry ruled in 2026 leaves his decision queue** · NEITHER-PARK-IT, but it starts on 2027-01-01 · CRITICAL
- Where: `scripts/morning_report_build_2026-10-12.py:690`; `scripts/how_many_decisions_actually_need_him_2026-11-01.py:225` and `:358`. The date pattern is typed as `2026-`.
- Falsifier `python3 -B $E/qe1_a_question_asked_in_2027_is_not_seen_as_newer_than_a_2026_ruling.py`: `FALSIFIED: the same question … reaches him when it is dated 2026 and does not when it is dated 2027`.
- Repair tried in memory (`qe1b`): `THE REPAIR HOLDS`. Delivered unapplied, under the regime: `$E/qe1_a_date_may_be_of_any_year_NOT_APPLIED.diff` (3 patterns; no output changes today).

**F9. A fix that cannot be imported is passed as verified** · NEITHER-PARK-IT · NON_CRITICAL
- Where: `bench/bugzilla_loop.py:run_verification`. Ruff's exit 1 is excused on the target's own F401; the new fault carries no rule code, and mypy and bandit do not compile.
- Falsifier `python3 $E/qa_c_a_fix_that_cannot_be_imported_is_excused.py`: `assignment to __debug__: compiles=False outcome=PASS` … `FALSIFIED: 2 fix(es) that cannot be imported were passed as verified`. On the repaired copy: `NOT FALSIFIED`, control still PASS.
- Unapplied: `$E/qa_c_the_fixed_file_must_compile_NOT_APPLIED.diff`, a `compile()` veto recorded in `vetoes_run` so the 2 tests that pin `checks_run` stay green.

**Recorded and left (all NEITHER-PARK-IT, NON_CRITICAL):**

| # | What | Where | Evidence |
|---|---|---|---|
| F10 | Item 22: a trailing comment after a runner starts a whole board with no words (`16 of 16 … allowed`). His words are also judged by local clock, dormant until 2027-03-28. | `hooks/chunk_the_board.py:414` | 1-line repair holds on 65 commands; `$E/qg22_…_NOT_APPLIED.diff` |
| F11 | The ready step counts an exit-0 `REFUSED` line as not in order, says "in order" when all rules skip (12 of 48 can) or git cannot answer, and takes a failed collection's count. | `scripts/ready_for_a_run_2026-12-23.py` | `qc_a`, `qc_b`; half-written files and 2 runs at once are SOUND |
| F12 | Growth sentence says "growing" while open entries fall; a 1-commit history raises `ValueError`. | `scripts/task_list_burndown_2026-09-11.py` | `qf8`; `$E/qf_task_list_burndown_NOT_APPLIED.diff` (it moves a figure he hears, so it is his) |
| F13 | Report says "made from its records as they are" after the register moved; decisions file names the parent commit. | `morning_report_build…:sources`, `build_decisions_file…` | `qf9`, `qf10` |
| F14 | The clock restarts in every carried-on leg; the immune-memory record is made in the copy and deleted with it while the report says `recorded: True`. | `run_experiment` | by reading and rehearsal |

`task_list_markers.py:body_bounds` (452 entries, 0 differ), `note_vagueness_lint.py` (802 notes, 0 differ) and `raise_an_entry` are SOUND.

## The 5 tests I trust least

1. `test_every_authored_heading_is_rendered_or_pinned`: every ruled decision moved out of section 1 unasked. MISSED (seen only by another test on a made-up list).
2. `test_the_decision_queue_is_the_measured_size`: section 1 emptied. MISSED; the old `1 <= n` caught it.
3. `test_task_list_burndown` after `test_the_process_is_subcritical` was deleted: a growing list (R = 3.0) is MISSED by design, with his yes on record; an inverted ratio is NOTICED.
4. `test_the_typed_depth_limit_matches_what_the_producer_derives`: `on_path_now` returns 0. MISSED; the old one failed. No recorded yes found.
5. `test_every_item_survives_a_real_apply`: the program's own-line pattern widened, 94 lines of his gone. MISSED by all 10 functions; strengthened in place, now NOTICED.

The skip that can never end: `test_the_runway_is_measured_against_its_own_refusal_2026-11-08.py::test_the_constants_still_match_the_installed_binary`.

## The 4 tests and the 2 items

- `test_the_never_run_finding_is_unchanged`: KEEP, restated as delivered (F6), with his yes.
- `test_the_hash_chain_covers_a_minority`: show the figure and drop; it asserts on his home store and its name says the opposite. UNTESTED by me.
- `test_the_scan_returns_timestamped_rows_in_both_arms`: a permanent `xfail`; say once that it is historical, and drop.
- `test_the_wide_subset_does_not_pay_at_a_measured_catch_rate`: drop the wide half, keep the 2-route arithmetic; its margin fell from 0.252212 to 0.057948.
- Item 22: not to be struck as it stands (F10).
- Item 42: `cc2`'s to run; not run by me.

## Advice for his choices

- **Target:** `bench/dm/_memory.py` first; its ends and times are measured on archived runs.
- **Rounds:** 6. A pause is equally likely under 4 and 6 (2 of 20, Wilson 0.0279 to 0.3010). A run ends on a verdict of its own within 4 rounds in 8 of 20 (Wilson 0.2188 to 0.6134) and within 6 in 14 of 20 (Wilson 0.4810 to 0.8545).
- **Wall clock:** 10,800 s. A 6th round would have started in 8 of 8 archived runs (not started 0 of 8, Wilson 0 to 0.3244). 28,800 s cannot bind at 6 rounds, so it bounds nothing.
- **Burst:** off.
- **Success:** either a pause with RESUME recorded and not acted on, or no pause. Only the 1st tests the pause, and 18 of 20 replays (Wilson 0.6990 to 0.9721) never pause.
- **The check on a repair:** `cc2`'s command for each target. It notices 10 of 14 small faults on `_memory.py` (Wilson 0.4535 to 0.8828) and 6 of 14 on `runner_core.py` (Wilson 0.2138 to 0.6741), so a repair folded into `runner_core.py` needs reading by a person.

Both settings files are delivered: `experimental_notes/data/b20_settings_proposal_memory_joint.json` and `…_runner_core_joint.json`. Each is `cc2`'s with 1 value changed.

B(a): under the seat environment `python3` is the same interpreter with pytest 9.0.3 (executed). By reading, a carried-on copy's own run folder un-skips nothing. No test runs a real proposal's command through the new refusal.

The Wilson intervals agree across the closed form, statsmodels and 1 call computed with Wolfram Language (largest difference 1.11e-16).

## Disagreement

### WHERE I DISAGREE

- **With my own last round:** I said 4 rounds. The replay moves me to `cc2`'s 6.
- **With `cc2`:** 28,800 s is a cap that never binds at 6 rounds. 10,800 s loses no archived round and holds a leg to about 4.2 h.
- **With the brief, on E:** "171 of 176 had found no fault in the code" counts where the repair landed. 112 of 176 (Wilson 0.5631 to 0.7038) rightly refused something newly written; a failure with nothing wrong anywhere is at most 40 of 176 (Wilson 0.1716 to 0.2946).
- **With the brief, on A(b):** it asks what the 2nd close counts twice. It counts less, which is harder to see.
- **With the author's rehearsal as evidence:** "a carried-on run is the same run" held only for a cut before the sweep's save, with a sweep that clears nothing.
- **With the regime's tags:** they have no place for a fault with a date. F8 is NEITHER-PARK-IT and must not wait for B20.
- **With B20 as a test of the pause:** about 1 run in 10 pauses. The planted pause in the rehearsal tests it; B20 mostly will not.
- **With my own measurement:** this replay gives 2 of 20; my last round's file says 4 of 21. I could not reproduce the earlier figure.

## What would refute me

1. **F1's rate.** A real pulse after a halted run on his machine that carries no `verdict` (my branch would never fire), or stand-in runs that converge within 6 rounds far more often than the archive, whose own caps were 8 to 16.
2. **F2 and F3.** Any cut point in the close, other than my 2, at which a carried-on run differs from the uninterrupted one. Most likely with `apply_fixes_back_enabled=True`, which B20 has on and my rehearsal had off.
3. **6 rounds at 10,800 s.** A B20 run whose first 5 rounds take 10,800 s or more; the slowest archived 6 rounds took 10,629 s.

## Not reached

- Item 42.
- A: a pause and a convergence in the same round; apply-back after a late cut.
- B: the 4 real commands through the start refusal (needs pytest).
- C: his own checkout; the gate-cost step.
- D: 3 of the 10 vanished test names; picks 1 to 4 were not re-run by me.
- H, expected and not faults: the harness changed, so a board must run before the start; the new test file changes the board's size, which the ready step rebuilds; a by-hand board leaves the tree dirty, and the start script then refuses until he commits.

TRIAGE | Watching program records DONE and watch agrees on a BAD end | severity=CRITICAL | escalate=NONE | why=about half of replayed runs end halted or out of rounds and the decision log would call them completed; repaired and tested
TRIAGE | Halted run cut off in its close plays further rounds | severity=CRITICAL | escalate=NONE | why=the run's verdict is lost silently after a cut in the close; low probability; repaired with a test and 2 break rows
TRIAGE | Second close after the sweep starts from the swept registry | severity=CRITICAL | escalate=NONE | why=54 report fields differ including the critical census after a late cut; low probability; repaired with a test
TRIAGE | Final report could not say whether the run paused | severity=NON_CRITICAL | escalate=NONE | why=a run nothing stopped could be read as a test of the pause; hil_paused_at added and the scorer already says NOT TESTABLE
TRIAGE | Memory limit ends nothing where ps is refused | severity=CRITICAL | escalate=NONE | why=the 2026-12-14 freeze class is unguarded in a sandboxed session and the author's test fails there; repaired through libproc
TRIAGE | B20's own start turns the never-run test red | severity=CRITICAL | escalate=NONE | why=certain red board with no fault once the run starts; restated test delivered, and changing a test's assertion needs his yes
TRIAGE | Close tool closes 6 unruled questions and half-applies on defaults | severity=CRITICAL | escalate=NONE | why=he is about to close 14 entries; repaired, 0 of 16 cases now fail and the 14-entry rehearsal is byte-exact
TRIAGE | Date pattern typed as 2026 drops a re-asked ruling from his queue in 2027 | severity=CRITICAL | escalate=NONE | why=starts 2027-01-01 and is silent; 3-pattern repair holds in memory and is delivered unapplied under the regime
TRIAGE | Fix verifier passes a fix that cannot be imported | severity=NON_CRITICAL | escalate=NONE | why=later gates run the tests with the fix in place and stand-in seats are unlikely to write one; compile veto delivered unapplied
TRIAGE | Item 22 a trailing comment starts a whole run with no words | severity=NON_CRITICAL | escalate=NONE | why=the item's text is untrue of the code on this form so it cannot be struck; 1-line repair delivered unapplied
TRIAGE | Ready step misreads refusals skips and a missing git | severity=NON_CRITICAL | escalate=NONE | why=arises only in a copy, a second checkout or a folder without git; his checkout and B20 are not touched
TRIAGE | Burn-down growth sentence and 1-commit crash | severity=NON_CRITICAL | escalate=NONE | why=the repair moves a figure he hears so it is left unapplied for him to choose
TRIAGE | Report says current after the register moved and decisions file names the parent commit | severity=NON_CRITICAL | escalate=NONE | why=2 untrue sentences shown in made-up projects; each repair is a design choice and is recorded only
TRIAGE | Clock restarts per leg and memory record is deleted with the copy | severity=NON_CRITICAL | escalate=NONE | why=recorded by reading and rehearsal; neither changes a B20 verdict at the chosen settings
TRIAGE | Four changed tests no longer notice the break the old ones caught | severity=NON_CRITICAL | escalate=NONE | why=3 are seen elsewhere or have his yes on record; the parked-file test was strengthened and tested both ways
TRIAGE | The 171 of 176 sentence counts where the repair landed | severity=NON_CRITICAL | escalate=NONE | why=112 failures rightly refused something new so failures with nothing wrong are at most 40 of 176

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/joint_the_repairs_since_the_last_review_2026-12-24/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
