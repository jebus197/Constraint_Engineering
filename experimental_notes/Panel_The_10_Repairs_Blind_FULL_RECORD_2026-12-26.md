# The 10 repairs of the harness, blind round

Record written 2026-12-26T22:14:18+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

A blind round at maximum reasoning effort, on the 2 free seats, dispatched at 16:43 GMT on 26 December 2026 and finished at 17:24. Neither seat saw the answer of the other. It covered the whole batch of the 10 repairs of the harness, as it stood uncommitted in the working tree, with every change and the programs behind every figure. `cc2` worked through the 8 questions from the first to the last, `fable` from the last to the first, so that all of them were reached. What was wrong before each repair and how it is now stands in the note *The 10 Repairs Of The Harness*, 26 December 2026.

**The verdict on the work under review.** `fable`, asked whether the next experiment may be judged by this code, answered: *"By the tree as dispatched, no."* Both seats refuted the brief's sentence that a model's vote now ends as support and nothing more: where the repair of such a finding passed the code checkers ruff, mypy and bandit, the finding was still closed in the name of a tool.

**What was adopted, after running each finding again.** From both seats: only a finding that a run test has proven is closed by the checks on its repair, and a repair lowers the remaining risk of its class of fault 1 time, not in every round. From `cc2`: a repair block without a file name is stored so that it applies, 121 findings of 14 old runs that rest on a test which can only say yes are marked as not proven, a damaged row in the orchestrator's record no longer costs the report, 1 more form of a test that can only say yes is recognised, and the words written with the status CLOSED no longer promise a repair where there is none. From `fable`: the end of a run no longer waits 70 minutes for a word on a round that was never played, the person is told the true reason when a test was sent back, 10 repairs are tried in a round instead of 5, and the list for a person begins with the gravest finding.

**What was completed or not adopted.** `cc2`'s new form for a block without a file name would have been read wrongly by `bench/bugzilla_loop.py`, the step that closes findings by their repair; both files were changed together. `fable` names 3 runs of April 2026 that `scripts/score_the_orchestrator_arm_2026-11-03.py`, the program that scores such runs, counts as converged although they had used up their rounds; run on them, it calls all 3 not scorable, before the batch and after it. The search brought up 1 run that was counted wrongly, `exp35_pe_20260406T152126Z`, which had stalled. `fable` counts 16 repairs of the orchestrator run that never came to a trial; the close after the last round lifts the limit and had tried them, so what the limit cost was that 20 of 48 trials came too late for the gate on repairs. The smaller points that were left stand in the ticket store with a low mark.

**Where the 2 seats differ.** On the order of the list for a person: `cc2` wants the findings that a tool handed over to stand first, `fable` the gravest. The order of `fable` was built, and the question goes to the joint round. On the limit of trials: `cc2` shows that a higher limit alone moves nothing, because a repair and its finding are closed in the same pass; `fable` shows that the limit leaves repairs untried in time. Both are right, so both parts were built.

**What the round does not cover.** The figures of both seats count the archive's run folders; 5 runs of September stand in 2 folders each. Counted once, 94 of 1,356 closures rest on the checks alone, and 121 marked findings stand in 14 runs. 7 repairs were made after this round; no seat had seen them when this record was written, and the joint round is asked about them.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# PANEL BRIEF — THE 10 REPAIRS OF THE HARNESS, BEFORE THE BOARD

Round: `blind_the_10_repairs_2026-12-26`. Free seats only (`cc2`, `fable`), **MAX reasoning
effort**. **BLIND**: answer alone. 1 joint round follows.

**HIS INSTRUCTIONS, verbatim.** 2026-12-26, 12:51: *"y, build the 10 repairs as 1 batch and continue
as you have suggested."* 2026-12-23: *"Finally make sure any fixes you produce on your own are also
checked with the panel."* 2026-12-25, 16:02: *"You shouldn't be looking to create any substantially
new methodology. Any meaningful divergence should be justified."*

**THE QUESTION.** The bounded orchestrator run of 25 December showed 10 faults of the harness itself.
All 10 are repaired in the tree you have, nothing is committed. Does each repair do in a real run what
it says, does it loosen or break anything, and may the next experiment be judged by this code? **WE NEED CODE, NOT A TRIAGE.** Where you find a fault, deliver the repaired file. A repair of
yours is tested and then taken as you wrote it, or it becomes a ticket. Where you find no fault, say
what you ran that would have shown it.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-26T16:42:03+00:00
TICKET ROWS AT FREEZE 10538

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `bench/falsifier_verify.py` | `1653b845f0a07246` | 100829 | 2026-12-26T14:53:03+00:00 |
| `experimental_notes/data/deliberate_breaks_2026-12-23.json` | `351476eb16887a1b` | 212085 | 2026-12-26T15:47:36+00:00 |
| `scripts/register.py` | `11323e2a58405b59` | 11878 | 2026-10-31T01:52:08+00:00 |
| `experimental_notes/The_Orchestrator_Run_Analysis_2026-12-26.md` | `656888eeb45c1136` | 24543 | 2026-12-26T08:47:41+00:00 |
| `bench/reference_runner_v3.py` | `e35f52cefb3dfb00` | 1353287 | 2026-12-26T15:40:10+00:00 |
| `bench/directives/universal/archived_run_confounds.json` | `ccf13f396b2a4ea0` | 9460 | 2026-12-26T15:28:13+00:00 |
| `bench/dm/_feedback.py` | `0928b8d62c21fc83` | 32176 | 2026-12-26T15:26:48+00:00 |
| `bench/immune_agents.py` | `ddc2858d550f8f18` | 286536 | 2026-12-26T13:12:42+00:00 |
| `bench/directives/universal/cdsfl_operational.md` | `2b5014d5ee548382` | 49644 | 2026-12-26T16:32:50+00:00 |
| `bench/runner_core.py` | `38a74108134f9485` | 120388 | 2026-12-26T16:10:55+00:00 |
| `bench/fix_efficacy.py` | `820ff83e92a879d6` | 20357 | 2026-12-26T15:19:04+00:00 |
| `bench/tools/orchestrator_sim.py` | `c5bead75f81ff74f` | 17325 | 2026-12-26T15:10:20+00:00 |
| `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py` | `c0f3b472f23795db` | 60869 | 2026-12-26T15:47:36+00:00 |
| `bench/tests/test_stated_gate_count_matches_measurement_2026-09-07.py` | `c6e93b7da4502f72` | 15197 | 2026-12-26T14:51:45+00:00 |
| `bench/tests/test_a_declared_mode_is_reconciled_2026-10-18.py` | `1844643fd3ef4092` | 34891 | 2026-12-26T14:49:14+00:00 |
| `bench/tests/test_this_batchs_producers_execute_2026-11-29.py` | `c05c648808bdad62` | 20217 | 2026-12-26T14:58:11+00:00 |
| `bench/tests/test_simulated_runs_are_excluded_per_run_2026-09-29.py` | `5f3c3a082efe0f61` | 16461 | 2026-12-26T15:06:55+00:00 |
| `bench/tests/test_the_on_path_partition_binds_2026-11-29.py` | `7438d0ec8c844abd` | 24210 | 2026-12-26T15:06:55+00:00 |
| `bench/tests/test_sim_naming_and_integrity_directive.py` | `f4b5527e0d460259` | 72867 | 2026-12-26T15:12:30+00:00 |
| `bench/tests/test_the_staleness_check_runs_before_the_save_2026-10-29.py` | `50b21cb3e953deb6` | 8178 | 2026-12-26T10:22:55+00:00 |
| `bench/tests/test_the_two_decision_surfaces_cannot_diverge_2026-11-01.py` | `d1e3f4c91a5695f2` | 37018 | 2026-12-26T09:46:50+00:00 |
| `<batch source set>` | `f05025c5ba402769` | 82 changed source path(s) | 2026-12-26T16:42:05+00:00 |

## ★★★ YOUR TIME, READ THIS FIRST

An attempt is cut off after 5,400 s, and an answer that is not finished by then is lost. **Begin to
write your answer after 50 minutes at the latest**, with whatever you have. So that the 2 of you reach
everything: **`cc2` works from A to H, `fable` from H to A.** Say what you did not reach.

## ★★★ THE MATERIAL-IMPACT REGIME IS IN FORCE

What counts: a run that stops, hangs or never ends; a result that is wrong or that nobody can read;
something the person in the loop is never shown; a board that turns red without a fault in the code; a
test made weaker. Everything else is RECORDED and LEFT. **Tag EVERY finding `BREAKS-A-RUN`,
`WRONG-RESULT`, `NOT-SHOWN-TO-HIM`, `REDDENS-THE-BOARD`, `WEAKER-TEST` or `NEITHER-PARK-IT`.**

## REQUIRED SECTION 1 — WHAT YOUR LAST ROUND ACHIEVED

From `joint_the_gate_on_repairs_2026-12-26`: your 2 agreed rules are built as you agreed them. A test
that can only say yes is sent back after its verdict (`cannot_say_no` in `bench/falsifier_verify.py`,
form b strict). A repair without an answer from its trial is held, 1 known not to cure is refused, at the
call site and not in `compute_sk`. The analysis was corrected as you asked, and the merge to `main` is
done.

## WHERE EVERYTHING IS

- **Start here:** `experimental_notes/evidence/the_10_repairs_2026-12-26/changed.diff` holds every change
  since the last commit (`13831b8f`), code first, then tests, and at its end the changes that 3 older test
  files had after your last look. Your copy has no git history.
- The programs behind every figure below stand in the same folder; each says in its first lines what it
  counts and how to start it.
- Every repair was broken on purpose and each break was noticed by a test: the last 10 groups of
  `experimental_notes/data/deliberate_breaks_2026-12-23.json` and 4 more rows in the group about what a
  seat declares. That check found 2 tests of mine that were too weak to notice it; they are repaired.
- The tickets: `python3 scripts/register.py --id` with the 12 characters after `pf:`.
- The orchestrator run: `bench/logs/orchestrator_sim_20261225T234012Z/`, its analysis
  `experimental_notes/The_Orchestrator_Run_Analysis_2026-12-26.md`.

"RR" below is `bench/reference_runner_v3.py`.

## QUESTION A — WHAT COUNTS AS PROOF

`pf:97547ecf3edd`, a test that can only say yes: 122 of 1,138 archived tests are built so; such a yes is
an ERROR now, and its author and the next writer are told why. `pf:271d3c78b6c2`, the vote of 1 model with
the authority of a tool: a CONFIRM vote of `_verification_step` in RR is recorded as a model's and ends as
CORROBORATED; where the finding's own test never ran it goes to a person, as before. The 12 archived
findings that stood on such a vote are marked in
`bench/directives/universal/archived_run_confounds.json`. `pf:8b7ffa597439`: a closure after the last
round says its reason. `pf:93ec621daba0`: a test whose message names a guard, a setup or a precondition is
no longer read as an error where the same line says FALSIFIED.

**ATTACK:** (a) A test that is sent back and could have said no, or a common form that cannot and still
counts. (b) An author whose 2nd test has the same form: follow `_apply_routing`, the re-ask and the stop
for critical findings without a test. Does it end, and where? (c) **A 2nd door for a vote:** a CORROBORATED
finding whose repair passes ruff, mypy and bandit gets `bugzilla_verified` and is CLOSED. 96 archived
closures are of that kind, all in experiments 40 to 47, none since September. Can it still happen? If so,
deliver the smallest rule that shuts it; if not, show why not.

## QUESTION B — THE GATE ON REPAIRS

`pf:7eea9948805b`. In the orchestrator run 8 of 45 repairs are judged now, 36 are held, 1 is refused; in
the 592 decisions since September 120 pass, 454 are held, 18 refused.

**ATTACK:** (a) A round tries 5 repairs at most (`pf:43e87097b795`); 21 of the 45 were closed before
theirs. Held for ever, they never move the risk. Should the limit rise, and to what? Measure what a trial
costs. (b) The same unchanged repair is credited again in every round while its finding stays open: in a
played run the risk of 1 class fell 0.500, 0.367, 0.263, 0.194 by 1 repair. In the real runs since October
it happened once, at a risk that no longer moved. Is that what the model means (section 1 of
`resources/MATHEMATICAL_APPENDIX.md`), or a fault? (c) Which stop rule reads the risk that is now held
higher, and can that keep a run from ending?

## QUESTION C — WHAT THE REVIEWERS ARE TOLD AND ASKED

`pf:c0ab7bed65c7`: in 11 archived runs the harness 517 times offered a withdrawal to the author of a finding
whose own test stands confirmed at the end. Now `build_feedback_records` in `bench/dm/_feedback.py` knows
what is proven: neither a likeness of wording nor a tool's reading of the text asks for such a finding. The
number check of `bench/immune_agents.py` compares only a comparison that the text writes out: of 2,798
texts it now speaks on 2, before on 69. `pf:698bbf1e45ca`, texts that were untrue: which findings hold the
run open is asked of the gate's own rule; 2 texts, 1 of them in the system prompt
(`bench/directives/universal/cdsfl_operational.md`, section 7.1), said that agreeing verdicts confirm a
finding, which they have not done since August; a request quotes the finding it is about and the one it
resembles, because a reviewer remembers nothing.

**ATTACK:** (a) Build the whole question of a reviewer for a later round with the functions of RR and read
it as the reviewer: what in it is untrue, contradicts itself, asks for something the reviewer cannot give,
or invites it to agree or to take back something true? (b) Among the 67 texts on which the number check
fell silent, find 1 it had rightly refuted.

## QUESTION D — REPAIRS THAT WERE LOST

`pf:e6d2c7da85dd`: of a repair in several blocks only the 1st was kept, for 1,292 of 5,965 archived findings
with a block. Now `repair_of` in `bench/runner_core.py` keeps every block that follows with at most 1 line
of words and no label between. Since September repairs stored by halves failed their own test in 57 of 82
trials, whole ones in 31 of 271; tried again on files that still stand unchanged, 9 of 12 cure once they are
whole, and none that cured before stops curing. The corrected copy and the closing step take the whole
repair too. `pf:b2c47c855efe`: a repair that the harness asked for again is stored
(`repair_sent_for`, `take_repairs_sent_again` in RR), and it is not asked for where its author says there is
none (123 of 502 unreadable texts).

**ATTACK:** (a) The worst case is a block of another finding, of an alternative or of a quotation taken as
part of a repair. Find 1, in the archive or in a realistic reply of your own making; and find a part that is
still lost. (b) A repair without a file name is stored as `<<<< OLD`, and `parse_search_replace_blocks` does
not read that form (200 archived texts, none since September). Does it matter for a run now? (c) Should the
harness ask for a repair although the author says that there is none, and why?

## QUESTION E — 2 FAULTS THAT READ ALIKE

`pf:cc082a478547`: the later of 2 findings alike in wording left the count of new faults. The state gate
reads that count against a limit of 2, and rho is taken from it; the critical side has its own series and is
not touched. Now `try_the_links` in RR puts each one's repair under the other's test (`probe_pair` in
`bench/fix_efficacy.py`), once per link, as soon as both are proven and can be repaired; where each repair
leaves the other's test saying that the fault is there, both count. Archive: 153 links with both proven, 27
are 2 faults, 15 are 1, 111 without an answer; the orchestrator run would have counted 9, 6, 3, 1, 0, 1 new
faults per round instead of 8, 1, 0, 0, 0, 1. It can only raise that number, so it can delay an end and never
hasten it. Found on the way: the trial of a repair showed a test the ORIGINAL text when it opened the file by
a short name. On text files 124 of 207 trials answer now, 65 before, none lost; on code 82 of 93, 81 before.

**ATTACK:** (a) 1 fault that is counted as 2, and the new rule for what shows that a test reads the file at
all (`probe`: another content changes its verdict): a repair declared to cure although the test never read
it. (b) A link without an answer can still join 2 faults through a 3rd finding. How often, and does it
matter? (c) The cost: up to 12 links in a round with 4 trials each, a trial copies the whole project (about
8 s) and may run 20 s. Is a limit per round needed? Deliver it if so, without a link being lost for good.

## QUESTION F — THE ORCHESTRATOR, AND WHAT REACHES A PERSON

`pf:98dc075490e4`: its word on the last round came 18.6 minutes after that round had closed. Now
`wait_for_the_orchestrator` in RR holds the close back until it has spoken on that round, at most 70 minutes,
and only where its loop started this very process. `pf:b35ede781613`, its brief: the harness prints the
longest time each reviewer may take (`longest_wait`), keeps the whole question each reviewer was sent
(`metadata.question`), and 5 passages of `JOB` in `bench/tools/orchestrator_sim.py` are corrected. Its
records name the seat and beside it who played it. `pf:d5775a536ed9`: 7 findings were logged as waiting for a
person and the report's list was empty; now `findings_for_a_person` in RR fills it from the state at the end.

**ATTACK:** (a) Every order in which the end of a round, HOLD, `--stop`, a crash of its loop, a pause for a
person, a carried-on run and the wait can come: a run that waits for nothing, closes against a HOLD, or loses
a word; and what the watch makes of a run that waits. Use a made-up orchestrator, as in
`bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py`. (b) A paused run's partial report has no
such list. Does its reader need it there? (c) Over the archive 844 of 2,878 findings would have been listed,
in 51 of 55 runs; 37 of these runs had an empty list. Would a person read such a list? What must stand first in it? (d) Is every sentence of
`JOB` true, and does any of them tell the orchestrator what we hope to see?

## QUESTION G — THE TESTS THAT WERE CHANGED

His rule for them, 2026-12-23: failing tests are to be repaired "in such a way that they will remain
valid/useful, but would be unlikely to happen again". Changed since your last look, beside the new tests:
`test_stated_gate_count_matches_measurement_2026-09-07.py` (counts the runs begun by a named day),
`test_a_declared_mode_is_reconciled_2026-10-18.py` (a rule that stood by for its finer form is SUPERSEDED, no
disagreement), `test_the_orchestrator_scorer_rule_2026-11-03.py` (a run that stalled is not scored as
converged), `test_this_batchs_producers_execute_2026-11-29.py` (December's scripts look at the archive as it
was on their own day), `test_simulated_runs_are_excluded_per_run_2026-09-29.py`,
`test_the_on_path_partition_binds_2026-11-29.py` (made-up lists), and
`test_sim_naming_and_integrity_directive.py`: the raw stream of the orchestrator's own program is left out by
a rule on the path, 1 finding name and 2 sealed records of the run are pinned by name. And after your last
round: `test_the_unattended_loop_producer_2026-11-04.py`,
`test_the_staleness_check_runs_before_the_save_2026-10-29.py` and
`test_the_two_decision_surfaces_cannot_diverge_2026-11-01.py`, for the merge had changed the shape of the history.

**ATTACK:** Put each fault back that the old form was written for and call the test function yourself. Name an
input that the old form caught and the new one lets through.

## QUESTION H — ALL OF IT TOGETHER

**ATTACK:** (a) Where do 2 of these repairs meet in 1 function or on the same fields of an entry and undo or
starve one another? For example: what is held (B) against what is now whole (D) and tried again; a test sent
back (A) against the list for a person (F) and the links (E); a finding closed before its link is tried.
(b) A run is carried on from a checkpoint written by the OLD code: which new field is missing, and what does
that do? (c) What does the whole do to the length of a run? Take the stored registers of 2 runs since
October and say what each of the 2 stop gates would have read. (d) An 11th fault of the same kind as the 10
that I have not named: something the harness says or counts that its own tools contradict.

## THE STANDARDS A REPAIR IS JUDGED BY

1. **Additive:** nothing removed unless a committed measurement shows the replacement is better; nothing
   added that no caller reaches and no test executes.
2. **Simplest sufficient:** *sufficient* means it reaches the consequence the fault has for the person
   using it, ordered: something he is never shown, then a visible over-report, then cosmetics.
3. **Composability is a claim that needs a measurement.** Compose 2 repairs only where a measurement shows
   that together they do better than either alone. Otherwise prefer the single repair.

## RULES FOR YOUR COPY

- **Run things.** A claim you did not execute is labelled UNTESTED.
- **DO NOT RUN THE TEST SUITE, A BOARD, OR ANY pytest.** His machine has 8 GiB and 2 of you. Import a
  test module and call its functions yourself where a question needs it. Give a trial a small root of its
  own (`repo_root=`): a trial copies its root.
- **Do not start a run, the wrapper, the start script or the supervisor on this project**, here or in
  your copy, and start no Claude program that would use his allowance.
- Do not change the run's folder. Never open, print or copy `.env` or any key. Work step by step, 1
  command at a time. Before a trial import of RR or of `bench/immune_agents.py`, set
  `CDSFL_SHADOW_LOG_DIR` to a scratch folder.
- **DELIVER EACH FIX AS A FILE** at its real path in your sandbox repository tree. Every fix is TESTED by a
  runnable falsifier that you have EXECUTED; give its output. Put your scripts under
  `experimental_notes/seat_evidence/blind_the_10_repairs_2026-12-26/`.
- **Add no new test file**: put a test into the file that already covers the subject.
- **The instruments for this round are Wilson, S_k and rho:** any proportion you report carries its Wilson
  interval, unless it was counted over a complete list; S_k and its threshold are what the gate decides by;
  rho is taken from the same count of new faults as the state gate.
- Digits only, never spelled numbers. Refer to models as "it".

## TERMINATION

Stop a question after 2 attacks in a row that find nothing new (diminishing returns). Do not report style.
After the joint round only a finding that breaks a run, makes a result wrong, hides something from him or
turns the board red is worked before the board.

## OUTPUT SHAPE — return these fields, in this order

- `## Verdict` — for each question A to H, 1 line: SOUND, REPAIRED BY ME, or BROKEN, and the 1 command
  that shows it.
- `## Findings` — each with: title; tag; file and line; what happens in a run; the falsifier you ran and
  its output; the path of the repaired file in your copy.
- `## Statements I could not break` — what you attacked and with what, at most 10.
- `## Disagreement` — your strongest disagreement with this brief.
- `## What would refute me` — for your 3 most consequential claims, the observation that would overturn
  each.
- `## Not reached` — every question or part you did not finish.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 147 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel blind_the_10_repairs_2026-12-26) -->

I'm the cc2 seat and worked A→H. I made 5 repairs; each was tested by running a falsifier and by calling the affected test functions directly (no pytest). I also found 1 more fault of the same kind as the 10, which I did not repair.

- **Writing method:** the Edit tool was not granted in this one-shot sandbox. I wrote every repair with an exact-replacement script that asserts the old text occurs exactly once.
- **Evidence:** all scripts are in `experimental_notes/seat_evidence/blind_the_10_repairs_2026-12-26/`, called `<ev>/` below.
- **Deliberate breaks:** all 160 break rows that touch files I changed still find their text.

## Verdict
- **A — REPAIRED BY ME.** A model's vote still reached CLOSED as a tool's, and 1 common test shape that can only say yes still counted as proof. `python3 <ev>/a_vote_closes_through_bugzilla.py`
- **B — SOUND** for whether a run can end: no stop gate reads the risk. 2 accounting faults are recorded and left. `python3 <ev>/b_no_stop_gate_reads_the_risk.py`
- **C — SOUND** on C(b). The directive's untrue sentence about CLOSED is finding 6. `python3 <ev>/c_b_silenced_right_refutations.py`
- **D — REPAIRED BY ME.** A repair whose block names no file never applied. `python3 <ev>/d_file_less_repair_applies.py`
- **E — SOUND** on E(b) and E(c) (E(b) is counted; its mechanism and E(a)'s interception part are UNTESTED). `python3 <ev>/e_b_links_through_a_third.py`
- **F — REPAIRED BY ME.** A damaged row in the orchestrator's record lost the close. `python3 <ev>/f_the_wait_and_its_record.py`
- **G — SOUND** for the 2 files I checked; the rest are not reached. The declared-mode rows were run by calling the test file's functions directly.
- **H — REPAIRED BY ME (part).** 121 archived findings are now marked. 1 unrepaired fault: CLOSED is written where nothing was repaired. `python3 <ev>/h_closed_means_what.py`

## Findings

**1. A model's vote still ends CLOSED with a tool's authority.** WRONG-RESULT. `bench/reference_runner_v3.py:6509-6521` (`_update_finding_statuses`, `_exec_backed`).
- **In a run:** a CONFIRM vote from `_verification_step` now lands as CORROBORATED. The Bugzilla close-the-loop then runs ruff, mypy and bandit on its repair. If they pass, `bugzilla_verified` is set and the finding is CLOSED with adjudicator `tool`. No test of the finding ever ran. That is the same end as before pf:271d3c78b6c2; only the label in between changed.
- **Also through this door:** a finding whose test tried to read the answer key (INTEGRITY_VIOLATION) still lands CORROBORATED after a vote, so it too could close this way.
- **Falsifier, before:** `after vote: CORROBORATED | after update: CLOSED | adjudicator: tool | mechanism: bugzilla_close_loop | falsifier_verdict: None` and `FALSIFIED`.
- **After:** `CORROBORATED | adjudicator: runner`, clean exit.
- **Rule:** the close-the-loop counts as backing only on a CONFIRMED entry, which is a tool's status. A CORROBORATED one closes once its own test confirms it.
- **Test:** `test_a_vote_does_not_close_through_the_checks_on_its_repair`, added to `test_a_models_word_does_not_close_a_finding_2026-11-03.py`. All 31 functions of that file pass.
- **Cost:** a critical finding supported only by a vote now stays an open critical (`open_crit_high_count` counts CORROBORATED). It holds the state gate until the exhaustion pre-pass releases it (8 rounds, clamped to max_rounds−1). That is the rule of 2026-08-22, and it is bounded. Status-path test files: 24, 7 and 31 functions pass.

**2. The "1 branch says yes, the other fails" form inside `main()` or under the main guard still counts as proof.** WRONG-RESULT. `bench/falsifier_verify.py:1744`.
- **Cause:** the branch rule read only top-level `if` statements.
- **Falsifier, before:** `branch form inside main(): with defect=CONFIRMED, without=CONFIRMED; sent back: False` and `FALSIFIED`. The same for the form under the main guard. After: `sent back: True`.
- **Archive:** 1 of 1,138 tests, Wilson [0.0002, 0.0050] (statsmodels; Wolfram Language gives the same interval). It was C0006 of `sim45_memory_20260901T003906Z`, which stood CLOSED.
- **Fix:** the loop reads `_always_run(tree.body, functions)` instead of `tree.body`. 2 rows added to `ONLY_YES`; all 11 rows pass.

**3. A repair block that names no file is stored so that it never applies.** WRONG-RESULT, latent. `bench/runner_core.py:656` (`_REPAIR_BLOCK`) and `:714`.
- **Cause:** `\s` in the opening line crosses the line end. A bare `<<<< SEARCH` takes the word SEARCH as the file; `<<<< OLD` (the form the parser's own comment names) takes OLD. 2 bare blocks merge into 1 block whose "file" is the first old line.
- **In a run:** the stored text then searches for a line that is not in the file. It passes `check_sk_format_admissible`, so it is never asked for again: the repair is lost silently.
- **Falsifier:** `3 of 4 forms are stored so that the repair does not apply` (`search_not_found`). After the fix, all 4 apply as written.
- **Archive:** before 2026-09-01, 599 of 1,554 replies with a block used such a header (0.3855, Wilson [0.3616, 0.4099]) and 519 lost the repair (0.3340, Wilson [0.3110, 0.3578]). Since 2026-09-01: 0 of 493, Wilson [0, 0.0077]. 2 blocks were merged into 1 in 14 of 2,047 replies, in 7 runs, the newest of 2026-07-29.
- **Not introduced by the batch:** the old parser started the same way, but it is the "part still lost" that D asks about.
- **D(b):** a block with no file is now stored as `<<<< SEARCH`, which every reader parses, so the `<<<< OLD` storage form can no longer arise.
- **Test:** a new test in `test_fix_application_contract.py`, whose helper now writes the new form. All 30 functions pass (5 of them need `_log` captured, which I checked separately).

**4. A damaged row in the orchestrator's record loses the close, and a HOLD nobody carried out is logged as silence.** BREAKS-A-RUN and NOT-SHOWN-TO-HIM. `bench/reference_runner_v3.py:264-322`.
- **Cause 1:** a row cut off by a writer that died makes `json.loads` raise out of the wait. The wait is called unguarded before Finalise, so the close and the report are lost, and lost again on every leg carried on.
- **Cause 2:** if the conducting loop is dead, a HOLD ends in "has said nothing… goes on".
- **Falsifier, before:** `1 damaged line: RAISED JSONDecodeError` and `FALSIFIED`.
- **After:** the wait returns, and the log reads `last word is HOLD and nothing has ended the run in … minutes, so the run goes on against it`.
- **Fix:** a tolerant row reader `_words_of_the_orchestrator`. The 2 lines that break rows pin are byte-identical.
- **Test:** a new test plus the existing no-wait test pass.

**5. 121 archived findings stand on a test that could only say yes, and they were not marked.** WRONG-RESULT for any count of proven findings read from the archive.
- **What:** 121 findings in 14 runs (115 CLOSED, 6 CONFIRMED). Only the 12 vote-only findings were marked.
- **Fix:** a confound entry `proven-by-a-test-that-could-only-say-yes` in `bench/directives/universal/archived_run_confounds.json`, written in the file's own format and citing his standing ruling of 2026-10-11. Producer: `<ev>/h_only_yes_confound.py`.
- **Test:** a new guard test in `test_archived_runs_are_marked_not_edited_2026-10-11.py`; all 7 functions pass.

**6. (The 11th fault, not repaired.) CLOSED is written where nothing was repaired.** WRONG-RESULT.
- **What the harness says:** the status vocabulary defines CLOSED as "a proposed fix was applied … and the falsifier stopped firing". §7.1 item 2 of the directive tells reviewers that a CLOSED finding's fix "has been applied … and the verification pipeline has confirmed correctness".
- **What its tools show:** a finding with a confirmed test and no repair at all is CLOSED with the evidence "verified fix" (`verified_flag`): `1. … no repair at all -> CLOSED | evidence: verified fix, no unresolved challenges`.
- **Archive:** 232 of 1,614 CLOSED entries had no repair (Wilson [0.1275, 0.1617]). Only 347 had a measured cure (Wilson [0.1956, 0.2357]).
- **Why not repaired:** the evidence text in `_settle_confirmed_findings` is pinned by a break row, and the vocabulary text has its own catalogue test. This becomes a ticket: correct the wording in 3 places. Changing when a finding closes would be FUNDAMENTAL, and I do not propose it.

**7. B(a): raising the trial limit cannot make the held repairs move the risk.** NEITHER-PARK-IT.
- **Mechanism:** `_update_finding_statuses` (line 21518) tries a repair and closes its finding in the same pass. `_evaluate_sk_for_findings` (22092) runs after it and skips CLOSED entries. So a repair whose finding closes on its own test is never scored with its trial's answer, whatever the limit.
- **Cost of a trial (estimated, not timed):** 3 copies of the project (8,127 files, 295 MB each) plus 3 test runs of at most 20 s, about 24–84 s at the brief's 8 s per copy. I did not time a full-project copy, per the rules.
- The risk reaches no gate (see verdict B).

**8. B(b): the same unchanged repair is credited again every round.** NEITHER-PARK-IT. Under §1.1 a repair is a single event at the pass in which its flaw is found, so crediting it every round overstates how far the risk falls. No gate reads the risk.

**9. F(c): the list for a person comes in register order.** NEITHER-PARK-IT. First should stand the findings handed to a person (`hil_escalated`, or escalated without a confirmed test), highest severity first; after them the unsettled ones.

**10. C(b) residual.** NEITHER-PARK-IT. A comparison written after an `=`, such as `R_k = 0.62 >= 0.7`, is no longer read. No archived text has that form.

**11. H(b): a run carried on from an old checkpoint.** NEITHER-PARK-IT, UNTESTED.
- The `tried` field on its links is absent, so the links are simply tried.
- Repairs stored by halves stay halves; their trials fail and the gate refuses them.
- The restored `rk_carry` holds risk that the old rule lowered for untried repairs, so the reported risk mixes the 2 rules.

**H(c), derived from the brief's own series, not measured by me.** With `max_novel_findings`=2, the state gate's novelty condition first passes at round 1 under the old count (8,1,0,0,0,1) and at round 3 under the new (9,6,3,1,0,1). The critical side is unchanged, so that run would end up to 2 rounds later.

## Statements I could not break
1. Last round's 2 rules are built as agreed. The form-b rows of `cannot_say_no` pass, and the hold/refuse rule sits at the call site, not in `compute_sk`.
2. A(b): the re-ask ends. A critical is re-asked every round (8 dispatches in 4 rounds) and stands `routing_deferred`; a sub-critical is asked once. Every prompt said why its test was sent back (8/8, 2/2).
3. B(c): no stop gate reads R_k (0 names in 4 functions).
4. C(b): of the 67 silenced texts, 0 had been rightly refuted. The 22 old "does not hold" readings compared unrelated numbers, e.g. `count("\n") >= 5` read as `2.0 >= 5.0`.
5. E(b): 0 of 218 archived links have both ends linked to a 3rd finding (Wilson [0, 0.0173]).
6. E: when `cwd` is given, `reverify_falsifier` does not lay the original file over the repaired one.
7. F: the wait does engage in real runs, because the launcher calls `run_experiment` in-process. `round_idx` is pre-assigned (`start_round - 1`), so a carried-on run with no round left does not crash. The real `decisions.jsonl` rows carry both keys.
8. F: `findings_for_a_person` appends to a copy of the list; the checkpoint's `itc_hil_flags` is untouched.
9. G: SUPERSEDED. The finer rule records every round as substituted or fell back, so "both fell-back lists empty" means every round. A fallback in either rule is still reported as a disagreement.
10. E(c): no per-round limit is needed for a run to end. Each link is tried once, and the watch reads a busy silence by the CPU time of the run's child processes, not as a stall.

## Disagreement — WHERE I DISAGREE
The brief says that under pf:271d3c78b6c2 such a vote "ends as CORROBORATED". It did not wherever its repair passed ruff, mypy and bandit: it ended CLOSED with a tool's authority, exactly as before. "None since September" describes the targets of those runs, not the code. Likewise, "`repair_of` keeps every block" is untrue for blocks that name no file.

## What would refute me
1. **Finding 1:** a real run log in which a vote-only finding with a fix that passes the checks stays CORROBORATED without my rule, i.e. a guard upstream that I missed.
2. **Finding 3:** a reader that depends on the runner writing `<<<< OLD`. And if seats keep naming the file, as 0 of 493 replies since September failed to do, my fix changes nothing in a run.
3. **Finding 5:** any of the 121 tests exiting cleanly on its repaired target. That would mean `cannot_say_no` flags a test that can say no, and the confound list over-marks.

## Not reached
- C(a): building the whole prompt with RR's functions (I read the directive and the registry summary only).
- E(a): interception with real copies of the project (UNTESTED; I argued it from the code).
- E(b): the mechanism through `_corroborated_discounts` (inconclusive).
- F(b): the pause file.
- F(d): `JOB` sentence by sentence.
- G: the 5 remaining files plus the 3 changed after the last round.
- H(c): a 2nd run since October.

TRIAGE | vote closes as tool via bugzilla | severity=CRITICAL | escalate=NONE | why=CORROBORATED vote plus passing linters reached CLOSED with adjudicator tool; repaired and tested
TRIAGE | nested only-yes branch form counts | severity=CRITICAL | escalate=NONE | why=branch rule read only top-level if; 1 archived CLOSED; repaired, 11 rows pass
TRIAGE | file-less repair header never applies | severity=NON_CRITICAL | escalate=NONE | why=519 lost before September, 0 of 493 since; latent; repaired and tested
TRIAGE | damaged orchestrator row loses close | severity=CRITICAL | escalate=NONE | why=JSONDecodeError out of unguarded wait loses report on every leg; repaired
TRIAGE | 121 only-yes findings unmarked | severity=CRITICAL | escalate=NONE | why=archive proven counts too high by 121; confound entry and guard test added
TRIAGE | CLOSED written without any repair | severity=CRITICAL | escalate=NONE | why=232 of 1614 CLOSED had no repair yet say verified fix; wording ticket, not repaired
TRIAGE | trial limit cannot move closed risk | severity=NON_CRITICAL | escalate=NONE | why=S_k skips CLOSED after same-pass trial; risk is report-only
TRIAGE | unchanged repair credited each round | severity=NON_CRITICAL | escalate=NONE | why=double counts one repair in R_k; no gate reads R_k
TRIAGE | person list in register order | severity=NON_CRITICAL | escalate=NONE | why=escalated criticals should stand first; all are shown
TRIAGE | equals-prefixed comparison unread | severity=NON_CRITICAL | escalate=NONE | why=R_k = 0.62 >= 0.7 skipped; 0 archived instances
TRIAGE | old checkpoint mixes risk rules | severity=NON_CRITICAL | escalate=NONE | why=restored rk_carry holds old-rule credit; reported only, untested

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 125 recorded tool call(s).

<!-- verbatim-begin: fable (panel blind_the_10_repairs_2026-12-26) -->

Checks are finished; this is the answer.

`E` below stands for `experimental_notes/seat_evidence/blind_the_10_repairs_2026-12-26`. Every command needs `CDSFL_SHADOW_LOG_DIR=/tmp/fable_shadow` in front.

**May the next experiment be judged by this code?** By the tree as dispatched, no. A vote plus a repair that passes ruff, mypy and bandit closes a finding under the name of a tool, and every run that uses up its rounds waits 70 minutes for a round that was never played. By my copy, yes, on condition that the board is run on it first. I ran no pytest: 29 test functions called by hand passed, and 1 could not run because the sandbox refuses `ps`.

## Verdict

- **A — REPAIRED BY ME.** CORROBORATED + `bugzilla_verified` closed a finding; it no longer does. `python3 $E/a_the_2nd_door_for_a_vote.py`
- **B — REPAIRED BY ME (the limit of trials); the repeated credit is a fault I derived and did not repair.** `python3 $E/b_limit_of_trials.py`
- **C — SOUND on (b); (a) not reached.** `python3 $E/c_silent_refutations.py`
- **D — SOUND for a run; 3 forms still read wrongly, recorded and left.** `python3 $E/d_blocks.py`
- **E — SOUND.** `python3 $E/e_pairs_on_a_small_root.py`
- **F — REPAIRED BY ME (the wait, and the order of the list).** `python3 $E/f_wait_for_a_round_never_played.py`
- **G — SOUND on the 1 subject I executed; 5 changed tests were read only (UNTESTED).** `python3 $E/g_scorer_reasons.py`
- **H — REPAIRED BY ME (an 11th fault of the same kind).** `python3 $E/h_sent_back_then_voted.py`

## Findings

### 1. The close waits 70 minutes for a round that was never played — BREAKS-A-RUN
- **Where:** `bench/reference_runner_v3.py:264` (`wait_for_the_orchestrator`), called at `:23386` with the index the round loop leaves (`:21013`).
- **In a run:** when a run uses up `max_rounds`, or the wall clock cap stops it at the top of the loop, `round_idx` names a round with no `round_NN.json`. The orchestrator only speaks on files that exist, so the close waits to its limit of 4,200 s before the report is written. The 25 December run converged in its last played round, so it did not show.
- **Falsifier, before:** "the defaults (max_rounds=21, extension_cap=24), all rounds used up … loop leaves round_idx=21; the close waited 1.54 s of at most 1.5"; wall clock cap case 1.53 s; control 0.00 s; `FALSIFIED: the close waits to its limit (70 minutes in a run) for a round that was never played`.
- **After (17:17 UTC):** all 3 cases "waited 0.00 s of at most 1.5", no FALSIFIED line.
- **Fix:** step `round_idx` down to the last round that has its file; return if none has. A last played round that the orchestrator has not yet answered is still waited for (case `(3,2,3,True)`).
- **Followed downstream:** the 7 RR line numbers in `CITATIONS` of `bench/tools/cy_actuator_2026-11-03.py` moved and were re-resolved; `test_every_citation_points_at_a_line_holding_its_substring` passes. `test_a_run_without_a_waking_orchestrator_does_not_wait` needed a round file in its setup; its meaning is kept.
- **Test added:** `test_a_round_that_never_came_to_its_file_is_not_waited_for`, `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py:507`, 4 cases.
- **Not shown:** the HOLD part of `test_the_close_waits_for_its_word_on_the_last_round` could not run here (`PermissionError: 'ps'`); its GO ON part ran through.
- **Repaired file:** `bench/reference_runner_v3.py`.

### 2. A vote and a repair that passes the style checks close a finding — WRONG-RESULT
- **Where:** `bench/reference_runner_v3.py:6524` (`_update_finding_statuses`, `_exec_backed`).
- **In a run:** the batch makes a CC2v vote give CORROBORATED. `_update_finding_statuses` then accepted `bugzilla_verified` as backing whatever the status, so the finding closed with `status_adjudicator: tool` although no test ever showed the fault.
- **Falsifier, before:** "CLOSED C0001 … status CLOSED | falsifier_verdict | bugzilla_verified True | status_adjudicator tool | mechanism bugzilla_close_loop"; `FALSIFIED: 1 model's vote and a repair that passes the style checks closed a finding that no test ever showed`.
- **After:** "status CORROBORATED | falsifier_verdict | bugzilla_attempted True | bugzilla_verified True | status_adjudicator runner | mechanism cc2v_vote", no FALSIFIED line.
- **Fix (1 conjunct):** `bugzilla_verified` counts as backing only where the status is CONFIRMED; a CONFIRMED falsifier verdict counts as before. The flag stays on the entry.
- **Tried against the fix:** `_settle_confirmed_findings` handles CONFIRMED only and is unchanged. Of the 13 test files that call `_update_finding_statuses`, none but the one I extended combines CORROBORATED with the close loop. 7 tests of that file pass by hand.
- **Archive:** closures on a verified repair alone are 94 of 1,614 (86 in 2026-05, 8 in 2026-07, complete list). The brief says 96.
- **Test added:** `test_a_vote_and_a_verified_repair_do_not_close_either`, `bench/tests/test_a_models_word_does_not_close_a_finding_2026-11-03.py:131`.
- **Repaired file:** `bench/reference_runner_v3.py`.

### 3. A test that was sent back is reported to the person as one that never ran — WRONG-RESULT
- **Where:** `bench/reference_runner_v3.py:3991` (`FindingRegistry.resolve`, the equipment-failure guard).
- **In a run:** since pf:97547ecf3edd a test that can only say yes gets verdict ERROR. The author is told "FALSIFIER SENT BACK: your test ran, but…". The list for a person said "falsifier ERROR: the instrument never ran … equipment failure", so he would look for a fault of the equipment that does not exist. This is the 11th fault of the same kind: the harness says 1 thing to the reviewer and another in the report.
- **Falsifier, before:** hil_reason and list message read "the instrument never ran"; FALSIFIED.
- **After:** "falsifier ERROR: the test ran and was sent back, because it asserts something and then prints FALSIFIED under no condition, so it reads as proof whether its assertion holds or fails. It shows nothing, so 'CONFIRMED' would record a result nothing produced — UNRESOLVED (HIL + re-routing)".
- **Fix:** the reason quotes `cannot_say_no` when the verdict is ERROR and that function names a cause; otherwise the old sentence stands word for word. Only `test_status_vocabulary_catalogue.py` mentions the old sentence, and the 12 tests of its class pass.
- **Test added:** `test_a_test_that_was_sent_back_is_not_called_one_that_never_ran`, `bench/tests/test_status_vocabulary_catalogue.py:436`.
- **Repaired file:** `bench/reference_runner_v3.py`.

### 4. Under the limit of 5 trials per round, 16 repairs of the run never came to their trial — WRONG-RESULT
- **Where:** `bench/reference_runner_v3.py:905` (`FIX_EFFICACY_PER_ROUND_LIMIT`).
- **In a run:** the new call-site rule holds an untried repair, so a repair the limit never lets through stays held to the end.
- **Measured from the run's console log:** 28 trials, each at most 5 to 17 s (median 12.5, 345 s in all). Repairs that can be tried, by round filed: [16, 11, 12, 2, 3, 2].
  - Limit 5: 16 untried after round 5; 85 s per full round.
  - Limit 10: 0 untried; 170 s per full round.
- **Falsifier, before:** `FALSIFIED: under the limit in force (5) 16 repairs of this run never come to their trial`. After: no FALSIFIED line.
- **Fix:** 5 → 10. Worst case is 10 × 3 runs × 20 s timeout = 600 s per round. `test_the_cap_exists_and_is_small` (`1 <= LIMIT <= 10`) passes; 10 is its upper edge, so a further raise needs that test changed.
- **Repaired file:** `bench/reference_runner_v3.py`.

### 5. The gravest finding does not stand first in the list for a person — NOT-SHOWN-TO-HIM
- **Where:** `bench/reference_runner_v3.py:5902` (`findings_for_a_person`); its only caller is `:24306`.
- **In a run:** the list came in register order. Over the archive: 56 runs with a list, the longest 124 rows; in 35 the gravest finding was not 1st, at worst at place 69 of 124 (`exp37_evidence_20260409T050932Z`).
- **Falsifier (`$E/f_list_order.py`):** before FALSIFIED; after "runs whose gravest finding does not stand first: 0".
- **Fix:** a stable sort, gravest first, then the ones a tool handed over. Nothing is removed.
- **Test added:** `test_the_gravest_stands_first_and_then_the_one_a_tool_handed_over`, `bench/tests/test_status_vocabulary_catalogue.py:450`.
- **Repaired file:** `bench/reference_runner_v3.py`.

### 6. The same repair is credited again every round — WRONG-RESULT, derived, NO CODE
- **Where:** `_evaluate_sk_for_findings` / `compute_rk`. Every round it evaluates every entry that is OPEN, CONFIRMED or CONTESTED and has a block repair.
- **Reproduced:** `compute_rk` with S_k=1, q=0.5, ν_b=0.05, ν_f=0.20 gives 0.5, 0.367, 0.263, 0.194 (SymPy and the runner; Wolfram Language computed {0.5, 0.3667, 0.2633, 0.1940}). The fixed points of repeated credit are 0.1 and 1.0 (SymPy and Wolfram Language agree).
- **Ruling: a fault, not the model.** The update R(1−q)/(1−qR) is the posterior after 1 independent pass that found nothing. Applied per entry per round to an unchanged repair, it counts 1 observation N times.
- **Consequence:** the break-even S* for every later repair of the class rises: 0.505, 0.620, 0.735, 0.832, and 1.0 at R=0.1. No stop rule reads the risk, so no run's end changes.
- **Why no code:** the single-credit rule touches how R is carried under the founder's instruction, and I could not run the tests that pin it. Proposed rule for the joint round: credit a repair 1 time, and in later rounds read the carried R without updating `rk_carry`.

### 7. Recorded and left — NEITHER-PARK-IT unless marked
- **Scorer (`g_scorer_reasons.py`, prints FALSIFIED):** `score_o2` scores 3 April runs that used up their rounds as HOLDS (exp30, exp31, exp32). Neither the old nor the new test form catches it. The current RR no longer writes those reasons with `converged_at`, so only the archive is affected. The place is the `stalled` words at `scripts/score_the_orchestrator_arm_2026-11-03.py:250`.
- **Repair blocks (`d_blocks.py`, `d_archive_cuts.py`):**
  - a bare `<<<< SEARCH` is stored as `<<<< SEARCH SEARCH` (6 archived repairs);
  - an alternative introduced by "Or, if…" is joined into the repair;
  - a 2nd place under "### 2. the caller" or "Extend the same guard…" is cut.
  - Over 6,409 archived repairs: 29 cuts at 1 line, 70 at 2 to 3 unlabelled lines, and 52 only because a fence names a language (none since August). I did not sort the cuts into rightful and lost.
- **Reformat request (`d_request_form.py`):** the format is shown indented by 4 spaces; sent back as shown it is not read. Archive: 4,955 openers flush left, 32 indented. The text also says "The four markers" and lists 3.
- **`JOB`:** "The HIL reads what you write under FOR THE HIL within minutes" is not guaranteed by the loop (`hil_s` is 6 h). "After its last round the run waits for your word" omits the 70-minute limit.
- **Pair trial (`e_pairs_on_a_small_root.py`):** 2 faults in 1 sentence whose tests each quote the whole sentence are ruled SAME. That counts as before the batch, so it is no worse.
- **If `conduct` itself dies,** the child still waits its 70 minutes (read, not executed).
- **Changed tests, read only — WEAKER-TEST, UNTESTED:**
  - `test_simulated_runs_are_excluded_per_run`: a control key seen only in a simulated run's state dump and that same run's report now passes.
  - `test_the_on_path_partition_binds`: made-up lists replaced the live list, so a parse break of the live list is no longer seen.

## Statements I could not break

1. "`try_the_links` can only raise a count." Executed 17:19: each test on its own words gives DIFFERENT; a test that never reads the file gives `INDETERMINATE_NOT_INTERCEPTED` alone and `INCONCLUSIVE_EQUIPMENT` in a pair. Only DIFFERENT changes the count.
2. The number check refuted nothing rightly that it now passes: of the 22 texts formerly refuted and now silent, 0 writes out a false comparison of 2 plain numbers (`c_silent_refutations.py`).
3. `cannot_say_no` leaves no common always-yes form standing: 1,112 distinct archived tests, 119 sent back; of the 27 left alone, 0 lacks any assertion, branch, loop, try or raise (`a_tests_left_alone.py`).
4. "Do not ask where the author says there is none": 57 of 396 unreadable repair texts read as none; the 21 longer ones all truly say none (`d_says_no_fix.py`).
5. No foreign block is joined through `_parse_findings_core` on the 4 replies my scan pointed at (`d_foreign_block.py`).
6. An old checkpoint carries on: on the 25 December register, 42 links with 0 `tried`, `_corroborated_discounts` gives 42, `findings_for_a_person` gives 7, no crash.
7. No stop rule reads `rk_carry` (its only reader is `_evaluate_sk_for_findings`), and a risk held higher lowers the break-even.
8. `SUPERSEDED` in `runner_mode_detection.py`: every round appends to exactly 1 of `substituted` and `fell_back` (read at RR ≈22395, not executed).
9. The watch does not take the wait or a stretch of trials for a stall: the wait logs every 300 s against a 900 s threshold, and `_cpu_seconds_tree` reads the whole process tree (read).
10. Run length: with the brief's new series 9, 6, 3, 1, 0, 1 and the rule `novel > 2`, the 25 December run ends at round 5 as before, with no margin (derived, links not re-tried).

## Disagreement

My strongest disagreement is with "all 10 are repaired". For question A the repair moved the vote to another status, and that status reached CLOSED through the same style checks. The diff of the batch is not the boundary of its effect: 3 of my 5 repairs (the closure rule, the reason text in `resolve`, the limit of trials) are in code the batch did not touch but now leans on.

## What would refute me

1. **The 70-minute wait.** A run on the dispatched tree, under `conduct`, that uses up its rounds and writes its report within seconds; or a `decisions.jsonl` row that names the index the loop leaves.
2. **The closure rule loses no rightful closure.** A board test going red because it expects CORROBORATED + `bugzilla_verified` to close, or an archived closure of that form that a tool had in fact shown.
3. **The repeated credit is a fault.** The appendix or the founder's instruction defining the pass index of R_k(i) as "every round an entry stays open", or a measurement that the per-entry R tracks the residual flaw rate of a class better than a single credit.

## Not reached

- **A:** attack (b). A finding that reached CONFIRMED without a tool verdict (CONTESTED → CONFIRMED) and has a verified repair still closes; not examined.
- **B(b):** no code.
- **C(a):** the whole question for a round was not built.
- **D:** the 99 cuts not sorted; what the applier does with `<<<< SEARCH SEARCH`.
- **E:** no limit of link trials per round delivered; the triable links among the 42 not counted.
- **F:** the HOLD order after my change (blocked by `ps`); a crash of `conduct`.
- **G:** no fault was put back for 5 of the changed tests; the tests that need git would skip in this copy.
- **H:** whether old CONFIRMED verdicts from tests that can only say yes are re-verified on carry-on; the 2nd run since October.
- **The board:** no pytest and no played simulated run, so the 5 repairs are UNTESTED against the suite.

## WHERE I DISAGREE

- **With the brief's framing of A:** see Disagreement above.
- **With the new `JOB` sentences as a measurement:** they name the fault classes the 1st orchestrator found. If the next experiment counts what an orchestrator notices by itself, findings of those 2 classes must be scored apart.
- **With the brief's count:** 94 closures on a verified repair alone, not 96.
- **With the brief's wording of B(b):** "a risk that no longer moved" understates it; the re-credit raises the break-even for every later repair of the class.
- **With "code, and no pytest" taken together:** the board must be run on my copy before the joint round rules on it.
- **With the brief's path:** `resources/MATHEMATICAL_APPENDIX.md` does not exist; the appendix is `docs/MATHEMATICAL_APPENDIX.md`.
- **With `cc2`:** the round is blind, so I have seen nothing of it to disagree with.

On triage: I hesitated between NONE and SPEC_OR_PERFORMANCE for the repeated credit, because it touches how R is carried under the founder's instruction. I chose NONE because a derivation settles it and the joint round can rule.

**Files changed that I did not create (sha256, first 16):**
- `bench/reference_runner_v3.py` — `e6dbf224f3a4404f`
- `bench/tools/cy_actuator_2026-11-03.py` — `ceb306a5ef1d92a3`
- `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py` — `d2ce89e3645905ef`
- `bench/tests/test_status_vocabulary_catalogue.py` — `31483616e66c9375`
- `bench/tests/test_a_models_word_does_not_close_a_finding_2026-11-03.py` — `32cd679710998e6a`

All scripts are under `$E`.

TRIAGE | Close waits 70 minutes for a round never played | severity=CRITICAL | escalate=NONE | why=every run that uses up its rounds idles 4,200 s before its report; repaired and tested
TRIAGE | Vote plus verified repair closes a finding | severity=CRITICAL | escalate=NONE | why=a CLOSED result under the name of a tool with no test having shown the fault; repaired and tested
TRIAGE | Sent-back test reported as instrument never ran | severity=NON_CRITICAL | escalate=NONE | why=the status is right but the reason shown to the person is untrue; repaired and tested
TRIAGE | Limit of 5 trials leaves 16 repairs untried | severity=NON_CRITICAL | escalate=NONE | why=untried repairs stay held to the end of the run; limit raised to 10 at a measured 170 s per round
TRIAGE | Gravest finding not first in the list for a person | severity=NON_CRITICAL | escalate=NONE | why=in 35 of 56 archived runs the gravest row was not 1st, at worst place 69 of 124; repaired
TRIAGE | Same repair credited again every round | severity=NON_CRITICAL | escalate=NONE | why=1 observation counted N times raises the break-even for later repairs; derived, no code delivered
TRIAGE | score_o2 scores used-up rounds as HOLDS | severity=NON_CRITICAL | escalate=NONE | why=3 April runs only; the current runner no longer writes those end reasons
TRIAGE | Repair block forms still read wrongly | severity=NON_CRITICAL | escalate=NONE | why=bare SEARCH, unlabelled alternative joined, 2nd place cut; rare in the archive and left
TRIAGE | Reformat request shown indented | severity=NON_CRITICAL | escalate=NONE | why=a block sent back as shown is not read; 32 indented openers against 4,955 flush left
TRIAGE | JOB sentences not guaranteed by the loop | severity=NON_CRITICAL | escalate=NONE | why=HIL within minutes and the unbounded wait are not what the loop does
TRIAGE | Pair trial rules SAME for 2 faults in 1 sentence | severity=NON_CRITICAL | escalate=NONE | why=counts as before the batch, so it can only fail to raise a count
TRIAGE | Child waits 70 minutes if conduct dies | severity=NON_CRITICAL | escalate=NONE | why=bounded wait after a crash of the loop; read only, not executed
TRIAGE | 2 changed tests let through what the old form caught | severity=NON_CRITICAL | escalate=NONE | why=read only and UNTESTED; named inputs are given for the joint round to execute

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/blind_the_10_repairs_2026-12-26/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
