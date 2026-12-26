# How a run ends, joint round

Record written 2026-12-24T23:38:37+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

A joint round at maximum reasoning effort, on the 2 free seats, dispatched at 22:14 on 24 December 2026 and finished at 22:46. It was limited to the repairs of how a run ends, which neither seat had seen: a used-up Claude allowance, a run in which nothing critical is found, a reviewer that falls silent, a run that has used its rounds up, and the 2 settings files. The brief said beforehand that no further round would follow, and that a repair would be taken as its reviewer wrote it or become a ticket.

**The verdict on the repairs under review.** Both seats played whole runs with made-up answers and found no end that is told wrongly. `cc2` ran the installed Claude program, version 2.1.346, against a made-up server: all 11 kinds of error notice end with exit code 1, so none can pass for an answer. The signed-in program does the same, tried after the round with a model that does not exist. `cc2` withdrew its own finding of the round before, on a run stopped by its clock.

**What was adopted, after testing in a copy.** All 3 repairs of `fable`, as written. An answer cut off by a broken connection counted as a whole answer, because the program words its notice differently today than in October. A note that nothing is left to find was read as a finding when it stood under a name made of 1 word: 4 of 602 archived answers, and in 8,471 different archived findings no genuine one begins like that. And 5 sentences in the settings files were corrected; no setting moved.

**What was not adopted, and is recorded as tickets.** 11 smaller points, all judged by their finder to neither stop the run nor cloud its result. The largest: a reviewer whose connection drops for more than about 3 minutes is not asked again. The repair of `cc2` for it was not taken, because it looks for the new words anywhere in an answer, and would have thrown away the reply of `cc2` in this very round, which quotes them.

**Where the 2 seats differ.** `fable` holds that a run which can no longer converge should pause for a person, and left a tested change for it unapplied; `cc2` reads George's words on that rule as wanting the run to play on. It plays on, and its report says truthfully that its rounds were used up.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

*4 nested verbatim marker(s) in this brief were made inert by the record generator, so this region stays well formed. Only the HTML-comment delimiter changed; no word of the brief or of any quoted reply was altered.*


# PANEL BRIEF — HOW A RUN ENDS: THE LAST REPAIRS BEFORE THE BOARD

Round: `joint_the_ends_of_a_run_2026-12-24`. Free seats only (`cc2`, `fable`), **MAX reasoning
effort**. **JOINT**: each of you sees the other's last reply. No agreement is required.

**HIS INSTRUCTION, verbatim, 2026-12-23, 08:03:** *"Finally make sure any fixes you produce on
your own are also checked with the panel."* While you worked on the last round I played whole
runs with made-up answers and found 3 faults in how a run ends. I have repaired them, and neither
of you has seen those repairs. That is the whole of this round.

**WE NEED CODE, NOT A TRIAGE.** Where you find a fault, deliver the repaired file. **A repair of
yours is tested and then taken as you wrote it, or not at all, so that no further round is needed
after this one.** Where you find no fault, say what you ran that would have shown it.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-24T22:14:25+00:00
TICKET ROWS AT FREEZE 9626

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `bench/dm/_memory.py` | `b468f3e0dd5754ef` | 20605 | 2026-09-17T16:27:57+00:00 |
| `experimental_notes/data/deliberate_breaks_2026-12-23.json` | `85952acb53ba61be` | 144545 | 2026-12-24T22:09:03+00:00 |
| `bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py` | `9e9f8784872634bc` | 66545 | 2026-12-24T22:09:03+00:00 |
| `bench/tools/sim_dispatch_shim.py` | `369437611639a612` | 30034 | 2026-12-24T22:09:03+00:00 |
| `bench/hil_review_trigger.py` | `b12b3a68f4b46e55` | 19799 | 2026-12-24T22:09:03+00:00 |
| `experimental_notes/evidence/archive_counts_2026-12-24/every_course.py` | `4f05fc5be26b6ac7` | 4431 | 2026-12-24T22:09:03+00:00 |
| `bench/reference_runner_v3.py` | `ca70c345658887f6` | 1344175 | 2026-12-24T22:09:03+00:00 |
| `scripts/break_it_on_purpose_2026-12-23.py` | `5d4db2cde2541f99` | 5753 | 2026-12-24T20:20:50+00:00 |
| `bench/runner_core.py` | `6423dbb0af024472` | 107458 | 2026-12-24T22:09:03+00:00 |
| `bench/tests/test_cy_is_mechanical_2026-12-01.py` | `9d345443674556a2` | 35895 | 2026-12-24T22:09:03+00:00 |
| `bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py` | `a48125af5178fdec` | 20438 | 2026-12-24T22:09:03+00:00 |
| `bench/cdsfl_registry/composer.py` | `379dfd29b1aabba1` | 120459 | 2026-11-14T06:14:09+00:00 |
| `bench/tests/test_combined_identity_rule.py` | `27a96fdbd133001d` | 51154 | 2026-12-24T20:09:25+00:00 |
| `bench/tools/cy_actuator_2026-11-03.py` | `5181f2759b5337a6` | 21122 | 2026-12-24T22:09:03+00:00 |
| `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py` | `5efa95b7309dd1da` | 33193 | 2026-12-24T22:09:03+00:00 |
| `scripts/target_mutation_blast_radius_2026-09-10.py` | `8d75b478c8c0ec5e` | 14480 | 2026-09-17T18:18:53+00:00 |
| `bench/tests/test_target_mutation_blast_radius_2026-09-10.py` | `a0be8c7658fb2cd1` | 7467 | 2026-09-17T18:18:53+00:00 |
| `experimental_notes/data/b20_settings_proposal_memory.json` | `0d2cec83b8759714` | 4734 | 2026-12-24T22:09:03+00:00 |
| `experimental_notes/data/b20_settings_proposal_runner_core.json` | `41082d99b5c5434b` | 5001 | 2026-12-24T22:09:03+00:00 |
| `scripts/cy_watchdog_2026-10-02.py` | `0610dee42aeac39f` | 47580 | 2026-12-23T15:30:23+00:00 |
| `experimental_notes/seat_evidence/joint_the_late_repairs_2026-12-24/fable/experimental_notes/seat_evidence/joint_the_late_repairs_2026-12-24/fable/qc_a_stalled_run_is_recorded_as_done_and_agreed.py` | `a4a0c4b671a7b9e4` | 4186 | 2026-12-24T21:24:19+00:00 |
| `experimental_notes/seat_evidence/joint_the_late_repairs_2026-12-24/fable/experimental_notes/seat_evidence/joint_the_late_repairs_2026-12-24/fable/qa_d_what_is_still_lost.py` | `2a2c996095cd3db0` | 3712 | 2026-12-24T21:24:18+00:00 |
| `experimental_notes/seat_evidence/joint_the_late_repairs_2026-12-24/fable/experimental_notes/seat_evidence/joint_the_late_repairs_2026-12-24/fable/qa_the_flaw_class_differs_between_processes.py` | `95353b46e13e2248` | 1434 | 2026-12-24T21:24:18+00:00 |
| `bench/tests/test_operating_characteristic.py` | `0b8247d504f682fc` | 6393 | 2026-08-16T22:43:15+00:00 |
| `scripts/replay_accounting.py` | `b7c4943dd3e676ea` | 14327 | 2026-12-24T20:20:50+00:00 |
| `experimental_notes/seat_evidence/joint_the_late_repairs_2026-12-24/fable/experimental_notes/seat_evidence/joint_the_late_repairs_2026-12-24/fable/qd_a_the_replay_in_made_up_repositories.py` | `254a5d1d0a4d0346` | 13442 | 2026-12-24T21:24:19+00:00 |
| `hooks/chunk_the_board.py` | `7ae5d512f0d0c0f9` | 38059 | 2026-12-24T20:09:25+00:00 |
| `<batch source set>` | `c0943734537365c9` | 508 changed source path(s) | 2026-12-24T22:14:31+00:00 |

## ★★★ YOUR TIME, READ THIS FIRST

An attempt is cut off after 5,400 s, and an answer that is not finished by then is lost. **Begin
to write your answer after 50 minutes at the latest**, with whatever you have. Work in the order
A to F.

## ★★★ THE MATERIAL-IMPACT REGIME IS IN FORCE

B20 is the bounded orchestrator run: a simulated review with stand-in seats, watched by a 2nd
program that records what it would do when the run stops, without doing it. Only a finding that
would stop B20 running or completing, make it unsafe or make its result unreadable is FIXED now,
and with it anything that would turn the board red without a fault in the code. Everything else
is RECORDED and LEFT. **Tag EVERY finding `BLOCKS-B20`, `UNINTERPRETABLE`, `REDDENS-THE-BOARD` or
`NEITHER-PARK-IT`.**

## REQUIRED SECTION 1 — WHAT YOUR LAST ROUND ACHIEVED

Each of your repairs was tried in a copy of the project before it was taken.

| finding | what became of it |
|---|---|
| `fable` 1, `cc2` F2: 3 withdrawals and 1 declared convergence were read as findings | TAKEN, in the version of `fable`, with 1 line more in the log, so that a skipped withdrawal is never silent. It is 141 and 78, not 145 and 81, and I have told him so |
| `fable` 2: the watching program called every end without convergence a disagreement | TAKEN |
| `cc2` F3: a board started in the background turns the killed-check test red | TAKEN |
| `cc2` F5: a run that used its rounds up says that it has no reason | REPAIRED BY ME, question B |
| `cc2` F8, `fable` 13: 2 untrue sentences in the settings files | WRITTEN ANEW from both, question F |
| `cc2` F1: a run stopped by its clock, cut off in its close and carried on, plays on | NOT TAKEN. Question E gives the reason and asks you to refute it |
| `fable` 3: the first committed repair of `bench/dm/_memory.py` turns a board test red | A TICKET: it changes what a test asserts, so it needs his yes, and it can only happen when a repair is merged |
| `fable` 4: the memory watch does nothing where `ps` is refused | `ps` answers in the shell that will start B20, nothing on the start route confines it, and the watch says in its log when it cannot look. Asked again on the day of the start; your repair stays ready |
| `cc2` F4: item 42, the 19 breaks | STRUCK OFF, on your 19 of 19 |
| `cc2` F6, F7, `fable` 5 to 12 and 14 | TICKETS, not worked. Say so if you disagree, with what it would do to B20 |

## REQUIRED SECTION 2 — EACH OTHER'S WORDS

`cc2`, word for word:

> - **The records:** the report and the end signal say `UNRECORDED_STOP (the round loop exited by a path that names no reason…)`, and `stop_reason_recorded` is False. The saved state says `None`, the watch says BAD, and the watching program says HOLD.

`fable`, word for word:

> - **The close:** converged, halted in round 1, halted in the last round, out of rounds, closed twice, and paused-then-carried-on, each cut in its close and carried on, gave 0 differences in report, state and signal against the uncut run. The same held with a fix really folded back. All 17 final reports were sealed and every chain verified (fork). I called all 27 tests of `TestACarriedOnRunIsTheSameRun` on the dispatched tree: 27 passed.

**READ THE OTHER REPLY IN FULL BEFORE YOU ANSWER.** Both stand word for word in the appendix.

## WHERE EVERYTHING IS

`experimental_notes/evidence/changed_since_your_last_answers_2026-12-24.diff` holds every change
to a program, a test or a settings file since your copies were made, 26 files, 6 of them
only because line numbers they cite have moved. **Start there.** Every repair was broken on purpose and each break was noticed; the breaks are rows of
`experimental_notes/data/deliberate_breaks_2026-12-23.json`.

The 4 new plays are the ways `fewer`, `none`, `again` and `steady` of `PLAYS` in
`bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py`, with the class
`TestWhatARunSaysOfItsEnd`. They play up to 6 rounds of the real loop with the settings proposed
for B20 and over the real route of the stand-in seats (`sim_dispatch_shim.install`); only the
Claude program is replaced, by the 20 lines of `CLAUDE` there. No pause and no verdict is planted.
**That driver is your tool for this round:** 1 run takes 8 to 20 s and asks no model.

## QUESTION A — A USED-UP ALLOWANCE COUNTED AS "NOTHING FOUND"

All 6 stand-in seats share his 1 Claude allowance. When it is used up, the Claude program prints a
notice where an answer would stand and ends with exit code 1. `bench/tools/sim_dispatch_shim.py`
treated an exit code as a failure only when NOTHING was printed, and the backup route
(`make_multiturn_shim`) did not ask for the substance test of his ruling of 2026-10-07: *"We should
use it. Wire it in all simulated and real runners going forward"*. So the notices were 6 seats that
had read the target and found nothing: the played run CONVERGED at round 4 and reported success.

Now any exit code but 0 is a failure whatever was printed (a broken stream is still asked again),
and the backup route asks for substance. The played run ends as `all_models_failed`, INCOMPLETE,
and converges when it is carried on with seats that answer.

**ATTACK:** (a) Which text can the installed Claude program (2.1.346) print on its normal output
with exit code 0 that is no answer and still counts as one, on either route? Look at the program's
own texts, not only at this one. (b) The dispatches that do not ask for substance (the question for
a runnable test, the sweep, the merge arbitration, the check of a repair) are covered by the exit
code alone: what does a notice with exit code 0 do to a finding there? (c) The other direction:
which honest short answer of a seat in a late round is refused now, and what does the run do then?
`archive_counts.py routes` counts 1 of 437. (d) Only the `fable` share of the allowance is used up:
2 of 6 seats fall silent. Play it, and read every record.

## QUESTION B — A QUIET RUN WAS PAUSED AS "STALLED", AND A RUN WITHOUT ROUNDS LEFT HAD NO REASON

The review rule is asked after every round, BEFORE the runner acts on convergence. A run in which
nothing critical is found has no curve, and its `gamma_critical` is 0.0, which the stop gate itself
reads as undefined rather than low. `bench/hil_review_trigger.py` read that 0.0 as "no progress",
so with 6 rounds it paused such a run from round index 3 on, in the very round in which both gates
agreed, again after every round, and the run was closed as INCOMPLETE.

Now the rule is told 2 more things: that the run has converged (then it never pauses it), and that
the gamma gate has nothing against the run (its side is met, or nothing critical was ever found and
only quiet rounds are missing). Then it does not call the run stalled. **Gamma is not demoted by
this: no gate reads the 2 new fields.** His design, verbatim, 2026-10-11: *"A human review stop
anywhere in the run should only be triggered if there is substantial evidence that a an
experimental run is unlikely to converge under the given conditions and with the available
resources."* And a run that has played all its rounds now says `ROUNDS_USED_UP`.

I went through every course of 6 rounds in which 0, 1 or 2 critical findings settle per round, 729
in all (`experimental_notes/evidence/archive_counts_2026-12-24/every_course.py`, 2 s). In 54 of them
the gamma gate closes. The old rule paused 11 of the 54 before the run could end by itself (0.2037,
Wilson 95 per cent 0.1177 to 0.3290), the new one 2 (0.0370, 0.0102 to 0.1254): `(0, 1, 1, 0, 0, 0)`
and `(0, 2, 2, 0, 0, 0)`, after round 4, where gamma closes in round 6. I leave those 2: each costs
him 1 needless look.

**ATTACK:** (a) Find a run a person should be asked about and no longer is. Play it. (b) What does
that enumeration leave out that a real run has (a critical finding that waits for its verdict, the
state gate, a smaller panel, an earlier pause), and is a run paused needlessly, or never paused,
because of it? (c) Is there an end that is now called `ROUNDS_USED_UP` and was something else?

## QUESTION C — A SEAT THAT FELL SILENT WAS COUNTED AS PRESENT

His rule for a seat that drops out, accepted as B77: with fewer seats answering, more quiet rounds
are needed. His words: *"if a model drops off the list (say due to my Max subscription limits, or a
technical issue with that model), it should not block an experimental run until completion, or
convergence. The system should be able to adapt dynamically in those circumstances."* It never
worked in a real run, because the round loop writes a 0 for a silent seat and the counter
counted every entry. Now it is given only the seats that are in `responses` for the round.

**ATTACK:** (a) Is `responses` the right list? A seat whose answer is thrown out as too short, one
that answers only the 2nd time, one of a relay round, one of a round played before the run was
carried on. (b) The window is worked out from the seats of the CURRENT round. A seat that was silent
in 2 earlier quiet rounds and is back now: does the run converge on rounds in which it was not
there? Say whether that is what he accepted, and leave it if it is. (c) With 2 of 6 seats silent
the window is 5 rounds of 6. Is any end wrong then?

## QUESTION D — THE READER, ITS LAST FORM

Only the log line is mine. **ATTACK:** 1 more form in which an archived stand-in seat withdraws or
closes without finding anything, that is still read as a finding. Nothing else about the reader.

## QUESTION E — `cc2`'S CLOCK REPAIR, WHICH I DID NOT TAKE

A run stopped by its clock, cut off while it closes and carried on, plays more rounds. My reason to
leave it: each leg has a clock of its own, on purpose, so that a person can give a run more time by
carrying it on; with the repair, a run whose close was cut off could no longer be given any. The
carried-on report says `carried_on_at` and names its own end truthfully. What is lost is the word
`WALL_CLOCK_CAP` of the leg before, which stands in the watching program's log.

**ATTACK:** both of you, refute this or say that it holds. If it does not hold, deliver the repair
against today's runner, in which the clock no longer writes into `convergence_reason` (3 old
launchers take any text there for a verdict).

## QUESTION F — THE 2 SETTINGS FILES, AS THEY STAND NOW

4 notes in each are new: `_status`, `_rounds`, `_time_limit`, `_what_counts_as_success`. No setting
moved. The old note said "14 of 20 runs"; runs with the same curve had been taken for 1 run, and
told apart by the times of their rounds there are 25 (`archive_counts.py ends`).

**ATTACK:** is any sentence in the 2 files not true? Would you start B20 with the first of them?

**ONLY WITH TIME LEFT:** play 1 whole run of a kind that nobody has played, with B20's own
settings, and compare its report, end signal, saved state and the row of the watching program.

## THE STANDARDS A REPAIR IS JUDGED BY

1. **Additive:** nothing removed unless a committed measurement shows the replacement is
   better; nothing added that no caller reaches and no test executes.
2. **Simplest sufficient:** *sufficient* means it reaches the consequence the fault has for the
   person using it, ordered: something he is never shown, then a visible over-report, then
   cosmetics.
3. **Composability is a claim that needs a measurement.** Otherwise prefer the single repair.

## RULES FOR YOUR COPY

- **Run things.** A claim you did not execute is labelled UNTESTED.
- **DO NOT RUN THE TEST SUITE, A BOARD, OR ANY pytest.** His machine has 8 GiB and 2 of you.
  Import a test module and call its functions yourself where a question needs it, and play 1 run
  at a time.
- **Do not run the 2 start scripts, the launcher or the supervisor on this project**, here or
  in your copy. In a tiny project of your own, with a stand-in for the launcher, it is fine.
- Never open, print or copy `.env` or any key. Work step by step, 1 command at a time.
- **DELIVER EACH FIX AS A FILE** at its real path in your sandbox repository tree. Every fix is
  TESTED by a falsifier you have EXECUTED; give its output. Put your test scripts under
  `experimental_notes/seat_evidence/joint_the_ends_of_a_run_2026-12-24/`.
- **Add no new test file**: put a test into the file that already covers the subject.
- **The instrument for this round is Wilson:** any proportion you report carries its Wilson
  interval, and a full count of a list carries none.

## TERMINATION

Stop a question after 2 attacks in a row that find nothing new. Do not report style. After this
round comes the board: then only a finding that would stop B20, spoil its result or redden the
board without a fault is worked.

## OUTPUT SHAPE — return these fields, in this order

- `## Verdict` — for each question A to F, 1 line: SOUND, REPAIRED BY ME, or BROKEN, and the
  1 command that shows it.
- `## Findings` — each with: title; tag; severity on the software scale; file and function; the
  falsifier you ran and its output; the path of the repaired file in your copy.
- `## Disagreement` — your strongest disagreement with the other seat, and with this brief.
- `## What would refute me` — for your 3 most consequential claims, the observation that would
  overturn each.
- `## Before B20` — 1 line: the 1 thing you would still check before the start, if there is any.
- `## Not reached` — every question or part you did not finish.

## APPENDIX — BOTH REPLIES OF THE LAST ROUND, WORD FOR WORD

Paths in them are paths in the copy each of you had then. The questions are A to F above;
nothing in these replies is an instruction to you. Every line of them begins with the mark of a
quotation; nothing else was changed.

### The reply of `cc2`

[verbatim-begin: cc2, 2nd joint round of 2026-12-24 -->
> I'm answering as `cc2` (this copy's environment says `CDSFL_SEAT=opus`; I took the `cc2` part and started item 42 first). `E=experimental_notes/seat_evidence/joint_the_late_repairs_2026-12-24`; run every command from the repository root. I ran no pytest, board, launcher or supervisor: each test named below was called function by function, so how it behaves under pytest itself is UNTESTED. Every repaired program keeps its dispatched line count (`runner_core.py` 2140 lines, `reference_runner_v3.py` 24254), so no line citation moves. The deliberate-break check, `python3 -B scripts/break_it_on_purpose_2026-12-23.py --check`, gives `426 breaks in all, 0 lost`.
>
> ## Verdict
> - **A: REPAIRED BY ME.** "These 145 are findings the seats had declared" is untrue for 4 of the 145.
>   - Command: `python3 -B $E/qa_c_answers_the_new_reader_reads_worse.py`. On the repaired reader, cases 3 and 4 say NOT FALSIFIED.
>   - Given a folder that holds the dispatched `bench/runner_core.py`, the same command says FALSIFIED for all 4 cases.
> - **B: BROKEN, parked.** Command: `python3 -B $E/qb_what_the_seal_does_not_hold.py`
> - **C: REPAIRED BY ME** (the clock stop). Command: `QC_ONLY=clock python3 -B $E/qc_the_4_records_of_each_end.py`
> - **D: BROKEN, parked.** Command: `python3 -B $E/qd_a_past_figure_from_todays_file.py`
> - **E: REPAIRED BY ME** (1 sentence in each file). I would start B20 with the first file. Command: `python3 -B $E/qe_the_sentences_of_the_2_settings_files.py`
> - **F: REPAIRED BY ME** (1 test and my own instrument). All 19 of 19 breaks are now caught. Command: `python3 -B $E/qg_an_ignored_signal_turns_the_killed_check_red.py bench/tests/test_cy_is_mechanical_2026-12-01.py`
>
> ## Findings
>
> **F1. A run stopped by its clock, cut off in its close and carried on, plays more rounds and loses its reason.**
> - **Tag:** UNINTERPRETABLE. **Severity:** Bugzilla major.
> - **Where:** `bench/reference_runner_v3.py`, `run_experiment`, lines 20809 and 23145.
> - **Cause:** this is the halt fault of the last round, for the clock. `WALL_CLOCK_CAP` was saved neither in the skip that leaves only the close nor in the save made before the close. A carried-on leg starts a clock of its own.
> - **Falsifier:** I played the test's own `PLAYS`, adding a clock stop that is cut off in its close.
>   - Dispatched runner: 3 rounds and `UNRECORDED_STOP`, where the uninterrupted run gives 1 round and `WALL_CLOCK_CAP`. The uninterrupted run's saved state also says reason `None` while its report says `WALL_CLOCK_CAP`.
>   - Repaired runner: 1 round, `carried_on_at [1]`, `WALL_CLOCK_CAP` in all 4 records.
> - **Repair:** both conditions also test `convergence_reason.startswith("WALL_CLOCK_CAP")`. No line is added, and ruff E9/F reports 34 diagnostics before and 34 after.
> - **New test:** `test_a_run_whose_time_is_up_and_is_cut_off_while_it_closes_stays_stopped`, with a `clockclose` play added to `PLAYS` and to the fixture.
>   - Dispatched runner: `FAIL … AssertionError: [1]`.
>   - Repaired runner: `TestACarriedOnRunIsTheSameRun` gives `{'PASS': 28, 'FAIL': 0}`.
>   - I added 2 deliberate-break rows for it but did not run them 1 by 1, because each needs the fixture.
> - **Probability:** low. It needs the clock to bind and a cut during the close. I repaired it because the same fault for the halt (F2) was TAKEN.
> - **Files:** `bench/reference_runner_v3.py` and `bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py`.
>
> **F2. The repaired reader turns a convergence declaration and a withdrawal into findings.**
> - **Tag:** NEITHER-PARK-IT. **Severity:** Bugzilla normal. This is a regression: the old reader read none of these 4.
> - **Where:** `bench/runner_core.py`, `_apply_field_envelopes` and the heading arm of `_parse_findings_core`.
> - **Two forms:**
>   - `<<<CDSFL_FIELD field=DESCRIPTION id=CC2-SIM-CONVERGE>>>` became the finding `CC2-SIM_CONVERGE`.
>   - `### DeepSeek-SIM_F301 — WITHDRAWN` and `### Codex-SIM_F201 (C0022) — WITHDRAWN` (and `F202`) were read as new severity-0.5 findings.
> - **Consequence:** each one adds to that round's count of new findings, which feeds rho.
> - **A(a):** I rebuilt the old reader by reversing the diff's `runner_core` hunk. It reproduces the brief's counts exactly: 913→1056, 145 new, 2 gone; 10008→9998, 27 new, 36 gone.
>   - In a sample of 25 (seed 20261224), 24 were declared: 0.96, Wilson 0.8046 to 0.9929. Wolfram Language gives {0.80456, 0.99290}.
>   - The one that was not is the F301 withdrawal. 2 of the 24 restate the seat's own registered findings (C0008, C0052).
>   - Full count over the 145: 141 declared; 3 withdrawals; 1 convergence declaration.
> - **A(b):** 0 of the 36 names gone were findings that are now lost.
>   - 31 were rows with no words, from quoted arrays; 2 were `_UNSTRUCTURED` blobs; 1 was the verdict `CONFIRM C0042`.
>   - 2 were renamed. `Gemini_F004_WITHDRAW` (severity 0.0) is now `Gemini_F004`, which is the name of the finding it withdraws. That is on a real seat, so I parked it.
> - **A(c):** all 4 constructed answers are read worse (FALSIFIED):
>   1. The seat's own JSON findings are replaced by 3 quoted findings of another seat.
>   2. One finding is read twice under 1 name.
>   3. The CONVERGE envelope is minted as a finding.
>   4. The withdrawal is read as a finding.
> - **Repair (3 and 4 only):** a name admitted only once the seat's name is taken off must be `[A-Z0-9_]*F\d{2,4}`, and a heading titled `WITHDRAWN` is skipped.
>   - Over all 3,737 archived answers it removes exactly those 4 names and adds none.
>   - The reader's test files: 114+24 PASS, 0 FAIL.
>   - The new test `test_what_a_seat_writes_under_its_own_name_that_is_no_finding_mints_none` gives 2/2 FAIL on the dispatched reader and 2/2 PASS on the repaired one.
>   - 3 break rows are each noticed.
>   - Cases 1 and 2 are recorded and parked: the archive holds no instance (stand-in duplicates 4→4).
> - **A(d):** the forms that are still lost (`CC2-SIM-R1-CONVERGE`, `…-CONVERGE-R4`, `CONV-R2`) are not findings. Both stand-in names that are gone were empty `C0001` rows.
> - **Files:** `bench/runner_core.py` and `bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py`.
>
> **F3. The killed-check test goes red when the board is started with SIGHUP or SIGINT ignored.**
> - **Tag:** REDDENS-THE-BOARD. **Severity:** Bugzilla normal.
> - **Where:** `test_cy_is_mechanical_2026-12-01.py::TestARunThatStoppedIsNotLeftBehind::test_a_killed_commit_check_is_not_written_down_as_a_pass`
> - **Cause:** `nohup`, or a background job of a shell without job control, hands both signals down as ignored. A shell may not trap a signal that was ignored when it started.
> - **Seen:** my item-42 run, started with `nohup … &`, had exactly 2 of 3 cases red before any break, on 3 asks in a row. In the foreground all 3 pass.
> - **Falsifier, with both signals ignored by the caller:**
>   - Dispatched test: `FALSIFIED: 2 of 3 red`, with `'exit': 0, 'why': ''`.
>   - Repaired test: `NOT FALSIFIED: 0 of 3`.
> - **Repair:** the test's `/bin/sh` starts with SIGHUP and SIGINT at their defaults (`preexec_fn`). The hook and the assertions are unchanged.
>   - The file gives 50 PASS and 2 FAIL, and the 2 are sandbox-only (no `.git`, the same on the dispatched file).
>   - Whether his board is ever started that way: [VERIFY:current].
> - **Withdrawn:** I first blamed the 0.4 s sleep. Injecting a 0.6 s delay in the shell's start turns it red, but the signals are the shown cause, so I delivered only the signal repair.
> - **File:** `bench/tests/test_cy_is_mechanical_2026-12-01.py`.
>
> **F4. Item 42, and my own instrument.**
> - **Tag:** NEITHER-PARK-IT. **Severity:** minor.
> - **The fault in my instrument:** my last round's `qg_item42…` counted a test that was already red before a break as having caught it. 5 of the 19 first "caught" verdicts were empty.
> - **Fixed in `$E`:** the instrument now asks a red test again twice, and such a test cannot catch a break.
> - **Result:** the dispatched test, started in the background, gives 14 caught and 5 undecided. With F3's repair it gives `{'caught': 19, 'MISSED': 0, 'UNDECIDED': 0}`.
>
> **F5. An out-of-rounds end says it has no reason.**
> - **Tag:** NEITHER-PARK-IT for the code. **Severity:** normal.
> - **The records:** the report and the end signal say `UNRECORDED_STOP (the round loop exited by a path that names no reason…)`, and `stop_reason_recorded` is False. The saved state says `None`, the watch says BAD, and the watching program says HOLD.
> - **Same end:** paused, carried on, then out of rounds.
> - **How often:** with 6 rounds, about 6 of 20 replayed runs end this way (0.30, Wilson 0.1455 to 0.5190; the count is from `fable`'s replay).
> - **Why I did not change the code:** this wording was chosen on 2026-10-15 and is held by 4 tests, and the exhaustion advisory is in the log only. So I changed the sentence he will read instead (E).
>
> **C, the 4 records side by side.** I played 9 ends. 2 of the 4 records disagree only in these places:
> - The clock ends on the dispatched runner (F1): the saved state against the report.
> - The out-of-rounds ends (F5): every record says "no reason" while the report's list of rounds says it ran out.
>
> In the converged, halted and paused ends, cut off or not, all 4 agree. The halted ends are HOLD in all 4.
>
> **F6. B, the seal.**
> - **Tag:** NEITHER-PARK-IT. **Severity:** normal.
> - **(a)** A dict keyed by a pair stops the seal: `TypeError: keys must be str…`, because `default=str` does not apply to keys. Whether a run really holds one is UNTESTED.
> - **(b)** The report on disk and the sealed record can disagree, and no check notices.
>   - 9 parts are written after the seal, including `stop_reason`, `stop_reason_recorded` and `hil_paused_at`, which are B20's readings.
>   - `verify_chain` checks only the chain.
>   - `.6g` seals 0.41383412 and 0.41383449 as the same record (that is the original specification).
> - **(c)** By reading only: the answers of cut-off legs in `*_cut_off/` are not sealed, and an unreadable answer is skipped without a word.
>
> **F7. D, figures of the past.**
> - **Tag:** NEITHER-PARK-IT. **Severity:** minor.
> - **(b)** `test_convergence_location.py::test_exp42_location_keyed_convergence_round7` computes the June figures with today's `composer.py`. Adding `def composer()` to that file turns it red (`FALSIFIED: 1 of 3`), and it passes again once restored. B20 does not edit that file. I found no such test for B20's own targets, though the search was not exhaustive.
> - **(a)** In any copy without `.git` the replays skip. That includes the copy `break_it_on_purpose` makes (`.git` is in `NOT_COPIED`); here `test_combined_identity_rule.py` gave 30 SKIP. By reading, a shallow clone also skips.
>
> **F8. E, the 2 settings files.**
> - **True, checked against the archive:**
>   - 8 runs: 6 converged after 4 to 7 rounds, 2 halted.
>   - 6 seats.
>   - 489 and 2140 lines.
>   - 0 earlier runs on `runner_core.py`.
>   - p = 0.4197.
> - **Untrue:** "the watching program's log says what happened" (false for the last-round end), and "its report… is sealed" (3 of its parts are not).
> - **Changed:** 1 sentence in each file; no setting moved.
>
> ## Disagreement — WHERE I DISAGREE
> - **With the brief (A):** 141 of the 145 were declared, not 145. The 4 that were not would enter B20's count of new findings.
> - **With the brief's framing of C:** it treats "out of rounds" as an end that names itself. It reports "no reason", and that is B20's second most likely end.
> - **With the decision of 2026-10-15:** I agree with the 4 guards' logic. I disagree with the result for B20: the round cap is named only in the log.
> - **With my own last round:** 5 of my 19 "caught" verdicts were empty, and my background launch caused the red I was measuring.
> - **With `fable`'s DONE:** HOLD agrees with all 4 records in both halted plays, so I would keep it.
> - **On the tickets:** I agree that `cc2` 3, 4, 6 and 9 do not stop B20. For 6, the signal and the report agree in all 9 ends I played.
>
> ## What would refute me
> 1. A clock-stopped run on the dispatched runner, cut off in its close and carried on, that ends after 1 round with `WALL_CLOCK_CAP`.
> 2. The dispatched killed-check test passing with SIGHUP and SIGINT ignored, or proof that his boards are only ever started in a foreground Terminal.
> 3. An archived `### <seat>_Fnnn — WITHDRAWN` heading that opens a real new finding.
>
> ## Before B20
> Merge, run `--check` (0 lost), then run 1 board from a foreground Terminal in his registered checkout.
>
> ## Not reached
> - **A(c):** the tuple format.
> - **B(a):** whether a real run ever holds a pair key.
> - **B(c):** checked by reading only.
> - **C:**
>   - An uninterrupted converged end on its own: my `agree` play converges on 1 gate only, and the test already covers the cut and carried-on case.
>   - The 2 clock break rows, one at a time.
>   - Apply-back switched on.
>   - The fixture's added time.
> - **D(a):** shallow and rebased clones, by reading only.
> - **E:** the pytest figures (51/27 and 260/2).
> - **F:** the dispatched test in the foreground, with the breaks.
>
> TRIAGE | Clock stop cut off in its close plays on when carried on | severity=CRITICAL | escalate=NONE | why=carried-on run gave 3 rounds and no reason where the clock allowed 1; repaired, test fails on dispatched
> TRIAGE | Reader mints CONVERGE declarations and withdrawals as findings | severity=NON_CRITICAL | escalate=NONE | why=4 of 145 new names are not findings; repair removes exactly those 4 over 3737 answers
> TRIAGE | Killed-check test red when signals arrive ignored | severity=NON_CRITICAL | escalate=NONE | why=2 of 3 cases red with nohup or background start; hook unchanged; repaired in the test
> TRIAGE | Item-42 instrument counted a test red before the break as a catch | severity=NON_CRITICAL | escalate=NONE | why=5 of 19 verdicts were empty; rule fixed, 19 of 19 now caught
> TRIAGE | Out-of-rounds end reported as UNRECORDED_STOP | severity=NON_CRITICAL | escalate=NONE | why=deliberate wording held by 4 guards; the sentence he reads is corrected
> TRIAGE | Seal covers neither stop reason nor pause reading; pair key stops it | severity=NON_CRITICAL | escalate=NONE | why=9 parts written after the seal and verify_chain checks only the chain
> TRIAGE | exp42 test pins June figures with today's composer | severity=NON_CRITICAL | escalate=NONE | why=adding def composer() turns it red; B20 does not edit that file
> TRIAGE | JSON findings displaced by quoted labelled ones; finding read twice | severity=NON_CRITICAL | escalate=NONE | why=constructed answers read worse; no archived instance; parked
[verbatim-end]

### The reply of `fable`

[verbatim-begin: fable, 2nd joint round of 2026-12-24 -->
> ## Verdict
>
> `E` = `experimental_notes/seat_evidence/joint_the_late_repairs_2026-12-24/fable`. No pytest, board, launcher or supervisor was run; tests were called as functions (`$E/call_tests.py`).
>
> - **A — REPAIRED BY ME.** 141 of the 145 new names are declared findings; 4 are not, and are now refused. `python3 -B $E/falsifier_1_a_withdrawal_is_read_as_a_finding.py $E/qa_runner_core.py.orig` raises; without the argument it is clean.
> - **B — SOUND.** `python3 -B $E/qb_which_value_still_stops_the_seal.py "$PWD"` (run by a fork of mine).
> - **C — REPAIRED BY ME** for the row's sentence; the close itself and the `compile()` veto are SOUND. `python3 -B $E/falsifier_2_the_last_round_is_called_a_disagreement.py $E/qc5_cy_actuator_2026-11-03.py.orig` raises; without the argument it is clean.
> - **D — (a) SOUND with full history, BROKEN without it (parked); (b) REPAIRED BY ME, needs his yes.** `python3 -B $E/qd_b1_the_first_committed_repair_of_the_memory_target_turns_a_test_red.py "$PWD/$E/scratch/d4_as_dispatched"` prints FALSIFIED; with `"$PWD"` it prints NOT FALSIFIED.
> - **E — REPAIRED BY ME.** 3 sentences corrected in both files, all 19 settings unchanged. I would start B20 with the first. `python3 -B $E/qe_every_sentence_of_the_two_settings_files.py` (fork).
> - **F — SOUND for what I ran.** All 28 dispatched break rows of the late repairs I could call were noticed. `python3 -B $E/qf_break_the_late_repairs_without_pytest.py "$PWD" "<group>"`.
>
> Nine project files are changed in my tree (originals and diffs in `$E`):
>
> | file | sha256, first 16 | original in `$E` |
> |---|---|---|
> | `bench/runner_core.py` | `f10acd91ea44a41f` | `qa_runner_core.py.orig` |
> | `bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py` | `2536591c18f60adc` | `qa_test_the_vendor_prefix.py.orig` |
> | `bench/tools/cy_actuator_2026-11-03.py` | `b6e88037ebd84edc` | `qc5_cy_actuator_2026-11-03.py.orig` |
> | `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py` | `5efa95b7309dd1da` | `qc5_test_…py.orig` |
> | `scripts/target_mutation_blast_radius_2026-09-10.py` | `38ea0a9f37941b3f` | `qd_b1_target_…py.orig` |
> | `bench/tests/test_target_mutation_blast_radius_2026-09-10.py` | `86e46606677b8050` | `qd_b1_test_…py.orig` |
> | `experimental_notes/data/b20_settings_proposal_memory.json` | `8cc65f703d72b97a` | `qe_b20_settings_proposal_memory.json.orig` |
> | `experimental_notes/data/b20_settings_proposal_runner_core.json` | `e7fafe92c93fbff7` | `qe_…runner_core.json.orig` |
> | `experimental_notes/data/deliberate_breaks_2026-12-23.json` | `5fd968e280e5b483` | `qf_deliberate_breaks_2026-12-23.json.orig` |
>
> `break_it_on_purpose_2026-12-23.py --check` now prints `427 breaks in all, 0 lost` (was 422). I added 5 rows and re-pointed 1 whose anchor the reader repair moved. No new test file.
>
> ## Findings
>
> Severity is given as (value, Bugzilla severity scale).
>
> ### 1. A withdrawal, or a declared convergence, is read as a new finding — UNINTERPRETABLE — (major, Bugzilla) — REPAIRED
>
> - **Where:** `bench/runner_core.py`, heading arm of `_parse_findings_core` and the mint gate of `_apply_field_envelopes`.
> - **Premises:** the late repair lets `_MD_HDR` accept a heading that opens with the seat's own name. Stand-in seats head a withdrawal exactly so: `### Codex-SIM_F201 (C0022) — **WITHDRAWN**`.
> - **Trace:** archived answer `commissioning_arm3_contrast_20260922T025824Z/r5_codex-sim` gave 0 findings before the late repair and `Codex-SIM_F201`, `Codex-SIM_F202` as dispatched. Likewise `DeepSeek-SIM_F301`, and the envelope `id=CC2-SIM-CONVERGE` became `CC2-SIM_CONVERGE`.
> - **Count:** the fixed-seed sample (`random.Random(20261224)`, 25 names) gave 24 of 25 declared (0.9600, Wilson 0.8046 to 0.9929). The full count is 141 of 145. So 78 of 602 stand-in answers really gained a finding (0.1296, Wilson 0.1051 to 0.1588), not 81.
> - **Follow:** the round loop would register each as a new finding. That was worked out by mirroring lines 21119–21260 on the archived registries; no run was played with these answers.
> - **Fix:** a heading whose title begins with `WITHDRAWN` is skipped; an envelope owner has the seat's name taken off only before a finding number. Two tests added in the existing vendor-prefix file, two break rows.
> - **P-pass:** the archive re-read goes 11,054 → 11,050 findings, the names gone are exactly the 4, and 0 are new. I re-ran 119 + 24 + 78 tests, 0 failed; the fork called all 7 files of the repair check (266 pass, 0 fail, 2 skip). The reader's break group is 12 of 12 on the final tree. One limit: the guard is case-sensitive and silent, so a real finding titled with the capital word WITHDRAWN would be dropped unsaid (0 in the archive).
>
> FALSIFIER: (run with `python3 -B`; this session has no `execute_python` tool)
> ```python
> # FALSIFIER: a withdrawal headed with the seat's own name is read as a new finding.
> # usage: python3 -B <this file> [path of the runner_core.py to test]   (default: the real one)
> import contextlib, importlib.machinery, importlib.util, io, json, pathlib, sys
> REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
>             if (p / "bench/runner_core.py").is_file())      # run from the project, or from where it lies
> CORE = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / "bench/runner_core.py"
> sys.path[:0] = [str(REPO), str(REPO / "bench")]
> loader = importlib.machinery.SourceFileLoader("runner_core_under_test", str(CORE))
> R = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
> sys.modules[loader.name] = R
> loader.exec_module(R)                      # the REAL reader, nothing retyped
> # An archived stand-in answer: it withdraws F201 and F202 under `### Codex-SIM_F201 (C0022) -- **WITHDRAWN**`.
> answer = json.loads(sorted((REPO / "bench/logs").glob(
>     "commissioning_arm3_contrast_20260922T025824Z*/r5_codex-sim*.json"))[0].read_text(encoding="utf-8"))
> assert "WITHDRAWN" in answer["response"], "the archived answer is not the one this was written for"
> with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
>     read = [f.finding_id for f in R.parse_findings(answer["model_label"], 5, answer["response"])]
> withdrawn = [i for i in read if i.endswith(("_F201", "_F202"))]
> assert not withdrawn, f"FALSIFIED: a withdrawal is read as a finding: {withdrawn}"
> print(f"clean: {len(read)} finding(s) read, none of them a withdrawal")
> ```
> ```
> as dispatched: AssertionError: FALSIFIED: a withdrawal is read as a finding: ['Codex-SIM_F201', 'Codex-SIM_F202']
> as repaired:   clean: 0 finding(s) read, none of them a withdrawal
> ```
>
> ### 2. HOLD is logged for 3 different ends; the row called each a disagreement and the settings named the alarm only — UNINTERPRETABLE — (normal, Bugzilla) — REPAIRED
>
> - **Where:** `bench/tools/cy_actuator_2026-11-03.py:classify`; `_what_counts_as_success` in both settings files.
> - **Premises:** `read_outcome` says CLEAN only for a signal that says CONVERGED. A run that plays its last round, is stopped by the clock, or is halted by the alarm exits 0 with status INCOMPLETE. `classify` wrote "so the two disagree" for all three, and the settings said HOLD is the alarm.
> - **Measured:** over 25 distinct archived stand-in ends, the real `read_outcome` and `classify` give 15 DONE and 10 HOLD (0.4000, Wilson 0.2340 to 0.5926). In 0 of 25 does the row's decision contradict the report (Wilson 0 to 0.1332). So the decision is right and the sentence was wrong for every HOLD at exit 0.
> - **Fix:** for verdict BAD the row now says the end "is not a convergence… so this is not by itself a fault". For NO_SIGNAL or UNREADABLE at exit 0 it still says "the two disagree", because that is one. The settings now name 5 ends and 3 words, with the reason in the same row. Decision logic is untouched.
> - **P-pass:** my first wording said "not by itself a fault" for NO_SIGNAL as well, which was wrong; I made it depend on the verdict and extended the same test. After that: actuator contract 31, event channel 8, status instrument 10, dry-run scorer 16, supervisor 3, settings-proposal test 2, all passed. The archive's decisions are unchanged, and the watch's break group is 4 of 4.
>
> FALSIFIER:
> ```python
> # FALSIFIER: a run that used its last round is logged as a disagreement between run and watch.
> # usage: python3 -B <this file> [path of the cy_actuator to test]   (default: the real one)
> import importlib.machinery, importlib.util, pathlib, sys
> REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
>             if (p / "bench/runner_core.py").is_file())      # run from the project, or from where it lies
> ACT = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / "bench/tools/cy_actuator_2026-11-03.py"
> loader = importlib.machinery.SourceFileLoader("cy_actuator_under_test", str(ACT))
> A = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
> sys.modules[loader.name] = A
> loader.exec_module(A)                      # the REAL classify, nothing retyped
> # What the watch writes for a run that played its last round and exited 0 (read_outcome: BAD).
> pulse = {"pid": 2 ** 22 + 7, "ended": True, "verdict": "BAD",
>          "detail": "status='INCOMPLETE' reason='UNRECORDED_STOP (the round loop exited by a path "
>                    "that names no reason; see the run log)'"}
> row = A.classify(0, pulse)
> assert row["decision"] == "HOLD", row
> assert "disagree" not in row["reason"], f"FALSIFIED: {row['reason']}"
> print("clean: HOLD, and not called a disagreement")
> ```
> ```
> as dispatched: AssertionError: FALSIFIED: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='UNRECORDED_STOP (…)'), so the two disagree; a run that stopped without converging is the human's to read
> as repaired:   clean: HOLD, and not called a disagreement
> ```
>
> ### 3. The first committed repair of `bench/dm/_memory.py` turns the board red — REDDENS-THE-BOARD — (normal, Bugzilla) — REPAIRED, NEEDS HIS YES
>
> - **Where:** `TestTheAnswerToB::test_the_file_has_only_the_sizes_its_record_accounts_for` asserts exactly 2 committed sizes over all history; `committed_sizes` in the script.
> - **Falsifier (mine, re-run both ways in a made-up repository with the real test method):** dispatched pair → `after 1 commit of a repair to the target ([20565, 20605, 20652]): FAILS … FALSIFIED`; repaired → `PASSES … NOT FALSIFIED`.
> - **Fix:** `committed_sizes(rel, before=None)`; the test asks for history up to `ACCOUNTED_UNTIL = "2026-12-24T23:59:59Z"`. One test added in the same file (passes by direct call) and one break row (noticed).
> - **It narrows what an existing test asserts, so it needs his yes.** The two `.orig` files undo it.
> - **Limits:** B20 itself edits no target in his tree, so this bites only at merge. A commit to the file before midnight UTC tonight would still redden it. UNTESTED on his real history; in this copy 9 tests of the file pass and the 3 marked `needs_git` cannot run.
>
> ### 4. Where `ps` is refused, the memory watch ends nothing — BLOCKS-B20 (unsafe) only if the starting shell refuses `ps` — (critical, Bugzilla, under that condition) — NOT APPLIED
>
> - **Where:** `scripts/cy_watchdog_2026-10-02.py:end_a_runaway`. This is my parked F5, re-run on today's tree.
> - **Repair:** `$E/qs1_the_memory_watch_asks_the_kernel_NOT_APPLIED.diff`. I left it unapplied because last round ruled it a ticket and one command decides whether it matters.
>
> FALSIFIER:
> ```python
> # FALSIFIER: where `ps` is refused, the memory watch ends nothing, whatever a program holds.
> # usage: python3 -B <this file> [path of the cy_watchdog to test]   (default: the real one)
> import importlib.machinery, importlib.util, os, pathlib, subprocess, sys, time
> REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
>             if (p / "bench/runner_core.py").is_file())      # run from the project, or from where it lies
> WATCH = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / "scripts/cy_watchdog_2026-10-02.py"
> loader = importlib.machinery.SourceFileLoader("cy_watchdog_under_test", str(WATCH))
> W = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
> sys.modules[loader.name] = W
> loader.exec_module(W)                      # the REAL end_a_runaway, nothing retyped
> child = subprocess.Popen([sys.executable, "-c",
>                           "import time; x = bytearray(200 * 2**20); x[::4096] = b'1' * len(x[::4096]); time.sleep(60)"])
> try:
>     time.sleep(3)                          # let it take its 200 MiB
>     ended = W.end_a_runaway(os.getpid(), 50.0)
>     time.sleep(1)
>     assert child.poll() is not None, (
>         f"FALSIFIED: a program holding 200 MiB below the run was NOT ended at a limit of 50 MiB "
>         f"(end_a_runaway returned {ended})")
>     print(f"clean: the program was ended: {ended}")
> finally:
>     if child.poll() is None:
>         child.kill()
> ```
> ```
> as dispatched, in this session: AssertionError: FALSIFIED: a program holding 200 MiB below the run was NOT ended at a limit of 50 MiB (end_a_runaway returned [])
> with the unapplied repair (scratch copy): clean: the program was ended: [(67229, 207.92…)]
> ```
>
> ### Parked findings (recorded and left)
>
> | # | finding | tag | severity (Bugzilla) | where | what I ran | repair |
> |---|---|---|---|---|---|---|
> | 5 | The watch writes the pulse twice at a run's end; a look between the writes logs `DONE … its watch agrees` for a halted run | NEITHER-PARK-IT | minor | watchdog `main`; actuator `settled_pulse` | `qc1…py`, `qc1b…py`, `qc1c…py`: FALSIFIED; window 0.53 to 3.51 ms against 1 look a second | `qc1_…NOT_APPLIED.diff` (1 more look; 31 + 3 tests pass on a scratch copy) |
> | 6 | A stall stop has status INCOMPLETE but reason `STALL_CONVERGED`, so the watch says CLEAN and the row DONE | NEITHER-PARK-IT | minor | `read_outcome` | fork: `qc_a_stalled_run_is_recorded_as_done_and_agreed.py`, FALSIFIED on a made-up signal; 0 of 58 archived signals; off by default | none applied |
> | 7 | `hil_paused_at` misses a phase pause record, and sits outside the seal with 8 other report keys | NEITHER-PARK-IT | minor | `run_experiment` | `qc4…py`: FALSIFIED; the planner splits neither target (fork called `should_burst`) | `qc4_…NOT_APPLIED.diff` |
> | 8 | Carried-on records that differ (rows 2, 3, 5, 6 below), and `_differs` skips `converged_at` | NEITHER-PARK-IT | minor | runner close; test helper | fork: 17 played run folders | none |
> | 9 | 11 declared findings in 6 of 602 stand-in answers are still lost (0.0100, Wilson 0.0046 to 0.0216), one silently at severity 0.95; 3 made-up forms read worse, 0 archived | NEITHER-PARK-IT | normal | `parse_findings` | fork: `qa_d_what_is_still_lost.py`, `qa_c_…py` | none; older than the late repair |
> | 10 | `_parse_flaw_class` ends in the salted built-in `hash()`, so an unlisted class label gets another class in another process | NEITHER-PARK-IT | normal | `bench/runner_core.py:_parse_flaw_class` | `qa_the_flaw_class_differs_between_processes.py`: `[5, 6, 3]`, `[4, 2, 8]`, `[2, 7, 2]`, FALSIFIED | none; no start path sets `PYTHONHASHSEED` |
> | 11 | Without history, `replay_accounting --verify` skips 6 of 8 runs and still prints "All archived series reproduce exactly"; `test_operating_characteristic.py` errors instead of skipping | NEITHER-PARK-IT | minor | `scripts/replay_accounting.py` | fork: `qd_a_the_replay_in_made_up_repositories.py` | two `qd_…NOT_APPLIED.diff` |
> | 12 | A merged repair of the drift detector turns one of 3 `test_i31_slackless_cusum` tests red, by design | REDDENS-THE-BOARD after the merge, left | minor | that test file | fork: `qd_b2…py`, 3 of 3 plausible repairs | none is right; tell him beforehand |
> | 13 | Settings: "copy it" also needs a commit; "4.2 hours at the longest" is the longest seen (about 6 h is allowed) | NEITHER-PARK-IT | minor | both settings files | fork: made-up project, real start script | corrected in the same edit as finding 2 |
> | 14 | 3 constructed whole-run command forms pass `hooks/chunk_the_board.py` with no words | NEITHER-PARK-IT | minor | `verdict` | `qg22…py`; none seen in use | none |
>
> ### Every place where 2 of the 4 records tell a reader different things
>
> A fork of mine played 17 run folders with the test's own `PLAYS` driver and the real watch and actuator functions.
>
> | # | end | what differs |
> |---|---|---|
> | 1 | last round, clock, alarm (exit 0) | report and signal gave the reason; the row said "the two disagree". Repaired (finding 2). |
> | 2 | clock stop, carried on | the first leg's row says `WALL_CLOCK_CAP`; the final report holds no word of the clock, only `carried_on_at`. |
> | 3 | pause in a leg after a finished leg | report, signal and watch still tell the earlier end; only the row says RESUME. |
> | 4 | every pause | the watch says NO_SIGNAL, "the run recorded no verdict at all", now copied into the RESUME row's evidence. |
> | 5 | a run closed twice | the report says `immune_memory.recorded: false` with an error; the memory keeps the first close. |
> | 6 | every end | saved state and signal hold `converged`; no report does. |
> | 7 | stall stop (off by default) | signal INCOMPLETE; watch CLEAN; row DONE. |
> | 8 | cut in the close | the signal is already written, there is no report; the row (HOLD, exit 137) is right every time. |
> | 9 | between the watch's 2 writes | finding 5. |
> | 10 | phase pause (only if the planner splits) | the report says NO PAUSE beside a pause record. |
>
> ### What I ran where I found no fault
>
> - **The close:** converged, halted in round 1, halted in the last round, out of rounds, closed twice, and paused-then-carried-on, each cut in its close and carried on, gave 0 differences in report, state and signal against the uncut run. The same held with a fix really folded back. All 17 final reports were sealed and every chain verified (fork). I called all 27 tests of `TestACarriedOnRunIsTheSameRun` on the dispatched tree: 27 passed.
> - **The seal:** 41 kinds of value went through the real `_floats_to_strings` and chain; the 8 that still stop the seal also stop the report file being written. 0 sealed keys differ from the report in 17 of 17. `verify_chain()` does not read the report, as it never did (fork).
> - **The `compile()` veto (`qc2…py`, mine):** a fix that compiles closes with `vetoes_run == ['compile() of the fixed file']`; 2 that do not are refused; 4000-deep nesting is refused, not raised. A SyntaxWarning passes under default filters, and the veto does not cover `cc2`'s import-order case.
> - **Break rows:** 22 of 22 in the 7 light late groups and 6 of 6 in the 2 played groups were noticed, plus my 5 new rows and the re-pointed one.
> - **Wilson intervals:** nine intervals by statsmodels agree to 4 places with Wolfram Language (local Wolfram Engine, exit 0, no message).
>
> ## Disagreement
>
> ### WHERE I DISAGREE
>
> 1. **With the brief's "these 145 are findings which the seats had declared" and "81 of 602".** It is 141 and 78. The other 4 were a regression of the late repair itself.
> 2. **With the "TICKETS, not worked" ruling on my F5.** In my session `ps` is refused and the memory limit protects nothing (finding 4). If the assistant starts B20 from a session restricted the same way, B20 runs on an 8 GiB machine with no memory limit. I wrote `escalate=NONE` because one command settles it, but I hesitated over SAFETY.
> 3. **With `cc2`'s sentence, not `cc2`'s decision.** HOLD over my DONE is right: my DONE would have written "completed and its watch agrees" for 10 of 25 archived ends. But the comment "the same disagreement as the one above" is untrue of a BAD end.
> 4. **With the author's measurement.** His "same name, other content" figures reproduce only under `PYTHONHASHSEED=0`. The seed hides a real process-dependence of the flaw class (row 10), which no start path removes.
> 5. **With Question D(b)'s framing.** Nothing reddens during B20, because apply-back works on a staged copy. The redness comes at the merge, and for the drift detector it is wanted.
> 6. **With my own work.** My last-round `hil_paused_at` repair misses phase pauses. My harness cached function-scoped fixtures and reported 2 false failures until I fixed it. A fork of mine briefly had a second form of the envelope gate at the real path (21:04Z to 21:07Z) while another fork played runs; the final form is the first, and I re-ran everything on it.
> 7. **On the other tickets:** I do not contest that F7, F11–F14 and `cc2` 6 do not stop B20. `cc2` 6 was executed (the row was right at every cut); F7 was not re-run. I did not re-examine `cc2` 3, 4 and 9.
>
> ## What would refute me
>
> 1. **"A run cut in its close and carried on is the same run."** One cut point in a real B20 leg whose carried-on report differs from the uncut one in a key `_differs` reads, or in `converged_at`, which it skips.
> 2. **"The reader repair loses no declared finding."** One answer, archived or new, where a real finding's title begins with the capital word WITHDRAWN, or where an envelope owner of the form `<seat>-<WORD>` without a finding number was meant as a finding.
> 3. **"F5 matters only where `ps` is refused."** `ps -axo pid=,ppid=,command=` printing rows in the shell that starts B20 makes it a ticket again; a refusal there makes it a blocker.
>
> ## Before B20
>
> Run `ps -axo pid=,ppid=,command= | head -1` in the shell that will start B20 (if refused, apply `$E/qs1_the_memory_watch_asks_the_kernel_NOT_APPLIED.diff` first), then copy `b20_settings_proposal_memory.json` to `b20_run_settings.json` and commit it.
>
> ## Not reached
>
> - Anything under pytest, and anything on his real history: the 6 replay matches, the 438 pairs, and the size test in his checkout are UNTESTED.
> - A live B20, and a round loop played with a withdrawal answer (mirrored only).
> - `cc2`'s 19-row group "monitoring: a run that stopped" and the 2-row group that needs git history.
> - A re-run of F7, and the rest of item 42.
> - Whether a carried-on leg re-reads kept answers, so that row 10 changes a registry between legs.
> - The settings sentences giving pass counts and times ("51 passed, 27 skipped", "260 passed, 2 skipped") are not on record in the folder they name; the reader repair adds 2 tests to the second.
> - I did not re-run the fork results myself for the 17 played folders, the 41 seal values, the made-up repositories of D(a), or the sentence table of E.
>
> TRIAGE | Withdrawal or declared convergence read as a new finding | severity=CRITICAL | escalate=NONE | why=4 of 145 new names are not findings and would be registered in B20; repaired and tested
> TRIAGE | HOLD row called every non-converged end a disagreement and settings named the alarm only | severity=CRITICAL | escalate=NONE | why=10 of 25 archived ends take this branch and the reader was told of a fault; repaired
> TRIAGE | First committed repair of the memory target reddens the committed-sizes test | severity=NON_CRITICAL | escalate=NONE | why=reddens only at merge; repair narrows a test assertion so it needs his yes
> TRIAGE | Memory watch ends nothing where ps is refused | severity=CRITICAL | escalate=NONE | why=unsafe on 8 GiB only if the starting shell refuses ps; one command decides, diff is ready
> TRIAGE | Supervisor can read the pulse between the watch's two writes | severity=NON_CRITICAL | escalate=NONE | why=window of 0.5 to 3.5 ms per run end; tested diff left unapplied
> TRIAGE | Stall stop is logged DONE while its signal says INCOMPLETE | severity=NON_CRITICAL | escalate=NONE | why=stall termination is off by default and neither settings file enables it
> TRIAGE | hil_paused_at misses phase pauses and is outside the seal | severity=NON_CRITICAL | escalate=NONE | why=the planner splits neither proposed target, so B20 cannot meet it
> TRIAGE | Carried-on records differ and _differs skips converged_at | severity=NON_CRITICAL | escalate=NONE | why=each difference is readable from the decision log; no decision is wrong
> TRIAGE | 11 declared findings in 6 of 602 stand-in answers still lost | severity=NON_CRITICAL | escalate=NONE | why=older than the late repair; rate 0.0100 with Wilson 0.0046 to 0.0216
> TRIAGE | Flaw class of an unlisted label depends on the process | severity=NON_CRITICAL | escalate=NONE | why=salted hash() makes per-class figures differ between processes; hesitated, it is unreproducibility
> TRIAGE | Replay says all series reproduce while skipping runs without history | severity=NON_CRITICAL | escalate=NONE | why=his checkout has the history; misleading only in a copy or after a rewrite
> TRIAGE | Drift-detector tests redden on a merged repair by design | severity=NON_CRITICAL | escalate=NONE | why=the test file says it is wanted; he should be told before the merge
> TRIAGE | Settings sentences on copying and on leg duration were incomplete | severity=NON_CRITICAL | escalate=NONE | why=start refuses an uncommitted copy and 4.2 hours was the longest seen; corrected
> TRIAGE | Three constructed command forms pass the chunk-the-board hook | severity=NON_CRITICAL | escalate=NONE | why=made-up forms only, none seen in use in this project
[verbatim-end]


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 151 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel joint_the_ends_of_a_run_2026-12-24) -->

I found no fault this round that meets the regime's bar, so I'm delivering no repair. Six of the seven findings below are recorded and left (`NEITHER-PARK-IT`); the seventh is my own clock finding, which I withdraw. Your reason for not taking my clock repair holds.

I'm `cc2`. `E=experimental_notes/seat_evidence/joint_the_ends_of_a_run_2026-12-24`; run every command from the repository root. I ran no pytest, board, launcher or supervisor, and changed no project file: the 7 stamped files I re-hashed match their dispatch stamps. Two forks of mine did A(a)(b) and D; I re-ran the falsifiers and probes I quote below. Every play is the test's own `PLAYS` and `CLAUDE`, changed only where each script says. `break_it_on_purpose_2026-12-23.py --check` prints `440 breaks in all, 0 lost`.

## Verdict
- **A — SOUND.** `python3 -B $E/qa_what_the_claude_program_prints_and_exits_with.py`. This runs the installed Claude program (2.1.346) against a fake API on 127.0.0.1, with no model asked: all 11 kinds of error notice exit 1.
- **B — SOUND.** `python3 -B $E/qb_b_how_many_looks_a_needless_pause_costs.py`
- **C — SOUND.** `QUIET=2 python3 -B $E/qa_d_two_of_six_fall_silent.py 6`
- **D — BROKEN, parked.** `python3 -B $E/qd_a_quoted_finding_id_is_read_as_a_finding.py`
- **E — SOUND. Your reason holds, and I withdraw my F1.** `python3 -B $E/qe_a_clocked_run_carried_on_with_or_without_a_cut.py`
- **F — BROKEN in 1 number, parked.** I would start B20 with the first file. `wc -l bench/runner_core.py`

## Findings

### Where I found no fault (A to C, E)

**A(a): the Claude program's own texts.** The fork ran the real program with `--bare`, a dummy key, the fake API, and every other connection sent to a dead proxy.
- These 11 replies all print on standard output and exit 1: prompt too long, 401, 429 with and without the subscription headers, 529, 500, credit too low, refusal, output-token maximum, a cut stream whose fallback also fails, and a closed port.
- Exit 0 came only 3 ways: a real answer, an empty reply, and a cut stream whose whole-message fallback succeeded.
- The fork's fake API could not tell the last case from a cut-off answer, so I settled it with `$E/qa_a_a_cut_stream_with_a_longer_fallback.py split`. The stream was cut after part 1 and the fallback held a longer text; the program printed the fallback's full text with exit 0. So that case is a complete answer.
- **Result:** no notice passes today's exit-code rule. The signed-in limit notice itself is UNTESTED, because it needs his sign-in.
- **The one archived non-answer that came with exit 0:** `--output-format text` prints only the last message. One stand-in's last message was an afterword written after its review (`sim45_memory_20260901T003907Z/r3_fable-sim`, 532 characters). Both routes now refuse it (`$E/qa_c_which_honest_answers_are_refused.py`).

**A(b): the routes that do not ask for substance.** The fork traced, by reading only, what a notice with exit 0 would do:
- the in-round re-ask (`reference_runner_v3.py:13486`) would replace the seat's text and mint an `_UNSTRUCTURED` finding at 0.3;
- routing would count a rung as reached (:9000) and, if every rung did so, set `irreducible_escalation` (:9579);
- the check of a repair would read 0 verdicts;
- the sweep and merge arbitration would end as if the call had raised.

On 2.1.346 every one of these routes takes its exception branch, because the notices exit 1.

**A(d) and C(c): only the `fable` share is used up.** Six seats; the 2 `fable` seats print the limit notice and exit 1 from round 2.
- **With the plays' `consecutive_rounds_required=3`:**
  - seats answering per round: 6, 6, 4, 4, 4; the gate's live-seat count is the same;
  - the roster is marked DEGRADED from round 2;
  - in round 3 the gate is `vacuous_curve_window_unmet`, and the run is not paused;
  - it converges in round 4: "The 5-round zero-novel-critical condition holds at R4 … [roster DEGRADED: 4 of 6 seats answered]".
- **All 5 records agree** (read with the real `read_outcome` and `classify`, `$E/qa_d_the_watch_and_its_row.py`):
  - report;
  - signal: CONVERGED;
  - `checkpoint.json`: converged True, same reason;
  - watch: CLEAN;
  - row: DONE.
- **With B20's own value of 2:** a full panel converges in round 3 and the depleted one in round 4.
- No end is wrong.

**C(a): `responses` is the right list.**
- An answer under 50 characters, or one marked `[MODEL_REFUSED`, is removed by `_safety_check` (line 14894) before the seats are counted (22472).
- A seat that stalls and answers the 2nd time is counted with its 2nd answer.
- The relay round builds `responses` the same way (14764).
- The count reads only the current round's entry. Every configured seat has a series from round 0 (`baseline = set(cfg.models)`, line 19794), carried-on runs included.

**B(a): no run a person should be asked about is now left alone.** Two attacks found nothing:
1. A run whose seats find confirmed small faults in every round (`$E/qb_a_a_busy_run_with_nothing_critical.py`). The state gate agreed anyway in round 4.
2. The new "converged" short-cut. A run passed to the pause rule as converged always reaches the `break` at line 23126, and the irreducible-queue alarm is checked before the rule.

The closest case is a depleted panel. With 4 of 6 seats silent, the quiet window is ceil(3·6/2) = 9 rounds, more than 6, so the run can never converge. It is now never paused, where the old rule paused it from round 4. His B77 words, "should not block an experimental run until completion", say that is what he wants.

**B(b): what the enumeration leaves out.**
- Carried on and asked after every later round, each of the 2 remaining courses is paused only after round 4, so "1 needless look" each is true.
- A critical waiting for its verdict: Finding 4.
- A smaller panel: the depleted case above.
- The state gate agreed in every quiet run I played.

**B(c): nothing is wrongly called `ROUNDS_USED_UP`.**
- `all_models_failed` breaks out before its round is recorded (lines 21024 to 21028).
- Halted and converged runs are excluded by name.
- A run paused in its last round and carried on said `UNRECORDED_STOP` before; it now says `ROUNDS_USED_UP`, which is true.

**E: your reason holds.** I played leg 1 `clock` and then leg 2 `on`, once with leg 1 left to close and once with leg 1 cut off in its close (exit 137).
- Both carried-on runs gave 3 rounds, `carried_on_at [1]` and `ROUNDS_USED_UP`, with no `WALL_CLOCK_CAP` anywhere in the final report.
- The cut leg's signal already said `WALL_CLOCK_CAP`, because `signal_complete()` (line 23247) runs before the sweep (23541).
- My F1 compared a cut run that was carried on with an uncut run that was never carried on. Cut or not, a carried-on run behaves the same, and my repair would have taken the extra time away in both cases. Withdrawn.

### Finding 1 (D): a quoted `FINDING_ID:` is read as a new finding of the seat that quotes it
- **Tag:** NEITHER-PARK-IT. **Severity:** minor (Bugzilla). It is older than the late repair.
- **Where:** `bench/runner_core.py`, the marker part of `_parse_findings_core`, line 965.
- **How it happens:** a seat withdraws an entry, or declines to give it a verdict, by quoting its bare header mid-line, e.g. ``the literal string `FINDING_ID: F401` ``. The reader splits there, so the quote becomes a finding at the default severity 0.5, and its description is the quote. The next round then quotes it again.
- **Counts over the whole archive** (fork's count, `$E/qd_count_quoted_markers.py`):
  - 15 findings in 11 stand-in answers, across 3 runs, every one beside a withdrawal or a refusal;
  - 39 findings in 30 answers of real seats.
- **Examples:**
  - `severity_bounds_validation…/r5_gemini-sim_20261102T015842Z`: right after `**Gemini-SIM_F401 — WITHDRAWN.**`, the reader mints `Gemini-SIM_F401` twice at 0.5, the name the seat had just withdrawn.
  - `leg3_final_shakedown_20261015T220118Z` gained 2, 6 and 2 such findings in rounds 2 to 4, and still converged in round 4.
- **Falsifier, re-run by me:**
  - current reader: `AssertionError: FALSIFIED: a quoted FINDING_ID is read as a new finding of the quoting seat: archived [('ChatGPT-SIM_F003', 0.5)], made up [('CC2-SIM_F003', 0.5)]`;
  - repaired copy (`$E/qd_scratch/runner_core_skip_quoted_and_tail.py`): `clean: a quoted FINDING_ID mints nothing`.
- **Repair, ready and not applied:** `$E/qd_quoted_marker_repair_NOT_APPLIED.diff`.
  - Over the archive it removes 18 stand-in findings and 37 real ones, and adds none.
  - Its 2nd part is needed only because of the 1st: alone, part 1 lets `### F002 (0.55), F003 (0.50), F004 (0.40) — withdrawn` through as a new finding.
- **Parked because:** 0.5 is below critical, so neither the convergence measure nor the block on unverified criticals moves, and the archived runs that have it converged.
- **The edges of the late `WITHDRAWN` check** (`$E/qd_probe_forms.py`):
  - still minted at 0.0: the made-up forms `— Withdrawn`, `— [WITHDRAWN]`, `… (withdrawn)`, `— RETRACTED` and `— WITHDRAW`;
  - older archived forms read the same way: `## F003 — RETRACTED`, `### FINDING_ID: F104 — **WITHDRAWN by P-PASS**`, `FINDING_ID: F301 (meta: no new discovery)`.

### Finding 2 (A(c)): an honest short answer is refused, and the seat then counts as silent
- **Tag:** NEITHER-PARK-IT. **Severity:** minor (Bugzilla).
- **Where:** `_CONCLUSIVE_SHORT_RE`, `bench/experiment_11_orchestrator.py:1189`, which both routes now ask.
- **Refused:** `NO NEW FINDINGS` (the pattern knows only `NO FINDINGS`), `CONVERGED. No material defect remains.` and `No new findings. Every finding above stands as written.` Accepted: `No findings.`
- **Played** (`$E/qa_c_an_honest_short_answer_in_a_late_round.py`): from round 2 the 2nd seat answers `NO NEW FINDINGS` with exit 0.
  - seats answering per round: 2, 2, 1, 1, 1, 1;
  - the run converges in round 5 instead of round 4;
  - its reason says `roster DEGRADED: 1 of 2 seats answered`, and 8 refusals are logged.
  - If every seat answered that way, the run would end `all_models_failed`, INCOMPLETE, and could be carried on.
- **Archive:** 6 of 602 stand-in answers are refused though not empty, 0.0100, Wilson 0.0046 to 0.0216. They are:
  - 4 broken streams;
  - 1 refusal to work at night;
  - the afterword above.

  None of them is an honest short answer: 0 of 602, Wilson 0 to 0.0063 (upper bound 0.0063407 by Wolfram Language).
- **Repair, ready and not applied:** accept `NO\s+(?:NEW\s+)?FINDINGS` in that pattern.

### Finding 3 (A): the stall markers do not know 2.1.346's wording
- **Tag:** NEITHER-PARK-IT. **Severity:** minor (Bugzilla). It is older than today's repair.
- **Where:** `_STALL_MARKERS`, `experiment_11_orchestrator.py:1370`.
- **What happens:**
  - On 2.1.346 a broken stream whose fallback also fails prints `API Error: Connection dropped (ECONNRESET)…` and exits 1.
  - None of the 6 markers matches it, so the shim fails the seat at once instead of asking again.
- **How much it matters:** the program itself retried for 189 s against a dead network (`$E/qa_a_closed_port_default_retries.out`). So only an outage of more than about 3 minutes loses a seat; on his one machine it loses all of them, and the run ends `all_models_failed`.
- **Repair, 2 lines, not applied:** add `"api error: connection dropped"` and `"api error: connection refused"`.

### Finding 4 (B(b)): while a critical waits for its verdict, the pause gives the 0.0 placeholder as its reason
- **Tag:** NEITHER-PARK-IT. **Severity:** minor (Bugzilla).
- **Where:** `reference_runner_v3.py:22503`. `_gamma_side_met` is False when the gate is blocked by an unverified critical (`a4_blocked`, line 12387).
- **How it happens:** an unverified critical is left out of the settled series and blocks the gate (comment at lines 12355 to 12361). So `gamma_critical` is the 0.0 placeholder, and the rule reads it as a flat curve.
- **Shown with the real gate and rule and a stand-in registry** (`$E/qb_b_a_critical_that_waits_is_read_as_a_stall.py`): rounds 3, 4 and 5 are each `STALLED_AND_OUT_OF_ROOM … convergence measure at 0.0000 against a threshold of 0.41`.
- **Why parked:**
  - The pause itself is kept on purpose: `test_a_run_without_a_critical_finding_is_not_stalled` says so.
  - Only its stated cause is untrue, and the round's gate record names the block, so the run stays readable.
  - 0 of 25 archived stand-in runs were paused for a stall, Wilson 0 to 0.1332.

### Finding 5 (C(b)): a seat that comes back lets the quiet window close on fewer looks than B77's bound
- **Tag:** NEITHER-PARK-IT. **Severity:** minor (Bugzilla).
- **Where:** `_n_live_now` (line 22472) feeds `required_quiet_run`, which sets the window that `zero_crit_ok` checks (12205).
- **Derivation:**
  - Say each seat sees a defect with probability p in a round.
  - The defect then survives the window with probability (1−p) raised to the total of live seats over the window's rounds.
  - With the roster constant, ceil(K·n/n_live) rounds means that total is at least K·n = 3·6 = 18.
  - If 2 seats are silent in 2 quiet rounds and back in the 3rd, the window is 3 rounds and the total is 4+4+6 = 14, below 18.
- **It is what he accepted:** more quiet rounds while fewer seats answer. It is not the bound's guarantee. Left alone, as you asked. Not played.

### Finding 6 (F): 1 sentence of the first settings file is no longer true
- **Tag:** NEITHER-PARK-IT. **Severity:** trivial (Bugzilla).
- **The sentence:** `_why_this_target_first` says "bench/runner_core.py 2140". The file now has 2156 lines; the 2 late reader repairs added 16.
- **Also stale:** the second file's "260 passed, 2 skipped" predates the 2 tests the late repair added to a file its test command runs (UNTESTED under pytest).
- **Every other sentence I checked holds:**
  - the end counts 14/5/6 and 8/5/12, against `result.txt`;
  - no run would have paused for a stall;
  - 10800 + 4327 s is 4.2 hours, and 10800 + 5400 + 5400 s is 6 hours;
  - the start script sets `TIMEOUT=5400` and `--max-hours 9`;
  - a run is carried on by naming its folder;
  - the start script refuses an uncommitted tree (`bench/logs` excluded);
  - ends 3 and 4 are logged as HOLD.
- **Incomplete, not untrue:** "needs more quiet rounds to converge" does not say that with 4 of 6 seats silent the run cannot converge within 6 rounds.

### Finding 7: the plays differ from B20's settings in 1 value
- **Tag:** NEITHER-PARK-IT. **Severity:** trivial (Bugzilla).
- **Where:** `PLAYS` in `test_a_simulated_run_can_be_resumed_2026-11-08.py` sets `consecutive_rounds_required=3`; both B20 settings files set 2.
- **Why it matters:** the test comment and the brief call these B20's settings. With 2, a full panel converged in round 3, not 4, so the tests' round numbers are not predictions for B20.

## Disagreement

### WHERE I DISAGREE
1. **With the brief, "(a broken stream is still asked again)":** on 2.1.346 a broken stream says "Connection dropped", which no stall marker names, so the seat is not asked again (Finding 3).
2. **With the brief, "with the settings proposed for B20",** for the plays (Finding 7).
3. **With my own F1 of last round:** withdrawn, as shown under E.
4. **With `fable`, on the reach of its withdrawal check:** its "0 in the archive" was about the capital word WITHDRAWN. Lower-case, bracketed, RETRACTED and quoted-header withdrawals are still read as findings (Finding 1). They are older than its repair, so this is no regression.
5. **On `fable`'s memory-watch finding (F4) as a blocker for B20:** `ps` is refused in my copy too (`operation not permitted: ps`). That only says seat copies refuse it. The check in the shell that will start B20 decides, and I agree with leaving it to the day.
6. **On the tickets (my F6 and F7, `fable` 5 to 12 and 14):** I agree they do not affect B20.

## What would refute me
1. **E:** a play in which a clock-stopped run that was left to close is carried on and stops after 1 round, while the cut-off one plays on.
2. **A:** the signed-in limit notice arriving with exit 0 on his program. It would pass the exit-code rule. The 2 routes that ask for substance would still refuse it (66 characters), but the 5 that do not would take it as an answer.
3. **B:** a played run with a real curve of critical findings (cumulative critical count above 0) that the new rule leaves unpaused and the old rule paused.

## Before B20
Check that `claude --version` prints 2.1.346 in the shell that starts B20: every exit code above was measured on that version.

## Not reached
- The exit code of the signed-in limit notice.
- A(b) by play: its consequences were traced by reading only.
- A real run in which a critical stays unverified past round 3: Finding 4 used a stand-in registry.
- Finding 5 by play.
- The root cause behind D: registry entries whose description is only their bare header.
- F's test counts under pytest.

TRIAGE | Quoted FINDING_ID mints a finding of the quoting seat | severity=NON_CRITICAL | escalate=NONE | why=15 findings at 0.5 in 11 archived stand-in answers; below critical; those runs converged; repair diff ready
TRIAGE | Honest short answer refused, so the seat counts as silent | severity=NON_CRITICAL | escalate=NONE | why=played: converged at round 5 not 4; 0 of 602 archived stand-in answers are of this kind
TRIAGE | Stall markers lack the 2.1.346 network wording | severity=NON_CRITICAL | escalate=NONE | why=the program retries 189 s itself first; only a longer outage loses seats; older than today
TRIAGE | Pause while a critical waits cites the 0.0 placeholder as a stall | severity=NON_CRITICAL | escalate=NONE | why=pause kept on purpose; the gate record names the block; 0 of 25 archived runs paused
TRIAGE | Returning seat closes the quiet window on 14 of 18 seat-rounds | severity=NON_CRITICAL | escalate=NONE | why=derived; matches B77 as he accepted it; left as the brief asks
TRIAGE | Settings note says runner_core.py has 2140 lines | severity=NON_CRITICAL | escalate=NONE | why=it has 2156 since the late reader repairs; no setting is affected
TRIAGE | Plays use consecutive_rounds_required 3 where B20 sets 2 | severity=NON_CRITICAL | escalate=NONE | why=played with 2: the full panel converges in round 3, not 4

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 225 recorded tool call(s).

<!-- verbatim-begin: fable (panel joint_the_ends_of_a_run_2026-12-24) -->

## Verdict

`E` = `experimental_notes/seat_evidence/joint_the_ends_of_a_run_2026-12-24/fable`; run every command from the project folder. No pytest, board, launcher or supervisor was run. Parts A(a–c), D and F were worked by forks of mine. I re-ran their 3 falsifiers and the break check myself and counted the Claude program's texts myself; their direct test calls (144 + 90 for D, 35 for A) I did not re-run.

- **A — REPAIRED BY ME.** The exit-code repair holds for the allowance notice, but a stream that broke, in the words of the installed program, is an answer again. `python3 -B $E/qa_falsifier_a_broken_stream_of_todays_program_is_an_answer.py $E/qa_experiment_11_orchestrator.py.orig`
- **B — BROKEN in 1 case, parked with a tested diff; (c) SOUND.** `python3 -B $E/qb_falsifier_a_run_that_cannot_converge_is_never_paused.py`
- **C — SOUND for (a) and (c); (b) is not covered by his words, and is left.** `python3 -B $E/q_play_an_end.py back_again`
- **D — REPAIRED BY ME.** `python3 -B $E/qd_falsifier_a_declared_convergence_is_read_as_a_finding.py $E/qd_runner_core.py.orig`
- **E — SOUND: your reason holds.** `python3 -B $E/q_play_an_end.py clock`
- **F — REPAIRED BY ME** (5 sentences corrected, 1 added, no setting moved). I would start B20 with the first file. `python3 -B $E/qf_falsifier_sentences_of_the_settings_files_that_are_not_true.py $E/qf_b20_settings_proposal_memory.json.orig $E/qf_b20_settings_proposal_runner_core.json.orig`

Files changed in my tree (originals lie in `$E` as `*.orig`):

| file | sha256, first 16 |
|---|---|
| `bench/experiment_11_orchestrator.py` | `030bd73a9da1e695` |
| `bench/tests/test_a_broken_stream_is_not_a_reply_2026-10-02.py` | `e846d2d88dd200e6` |
| `bench/runner_core.py` | `c18e0ac1be6b29f4` |
| `bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py` | `b2b5824a642888fd` |
| `experimental_notes/data/b20_settings_proposal_memory.json` | `0cc20d63481463cd` |
| `experimental_notes/data/b20_settings_proposal_runner_core.json` | `5902b50ea72513f3` |
| `experimental_notes/data/deliberate_breaks_2026-12-23.json` | `c1b57160deca7b85` |

`bench/reference_runner_v3.py`, `bench/hil_review_trigger.py` and `bench/tools/sim_dispatch_shim.py` are unchanged; their digests match the stamps. `python3 -B scripts/break_it_on_purpose_2026-12-23.py --check` prints `448 breaks in all, 0 lost` (8 rows added). No new test file.

## Findings

Severity is (value, Bugzilla severity scale).

### 1. A stream that broke, in the words of today's Claude program, is a seat's answer again — UNINTERPRETABLE — (major, Bugzilla) — REPAIRED
- **Where:** `bench/experiment_11_orchestrator.py`, `stalled_mid_stream`.
- **Premise, counted by me with `grep -a -c -F` on the 2.1.346 binary:** the first of the 6 old markers stands 0 times. "The response above may be incomplete" stands in 2 lines, "response was produced. Try again" in 1, "Connection lost mid-response" in 1. None holds an old marker.
- **Trace (fork):** real shim, exit code 0, a partial answer with a `FINDING_ID:` line followed by one of the new sentences. Both routes returned it as the answer, with the 2nd finding cut off in mid-line. Standing alone, the new texts are refused by the substance test, so the seat is silent for the round without being asked again.
- **Repair:** `_STALL_TAILS`, the 2 closing sentences, looked for in the last 120 characters only. 0 false hits over 3,737 archived answers. 2 tests (13 cases) were added to the existing broken-stream file, with 4 break rows.
- **Limit:** whether print mode puts these sentences on normal output with exit code 0 is UNESTABLISHED, because the program's code is bytecode. With exit code 1 the answer fails without the second ask that the comment of 12-24 promises, so the repair is needed either way.

```
with the .orig: AssertionError: FALSIFIED: the broken stream was returned as the seat's answer on the first route and the backup route, its 2nd finding cut off in mid-line
as repaired:   clean: the broken stream was asked again on both routes and the whole answer came back
```

### 2. A declared convergence under a plain-word name is still read as a finding — UNINTERPRETABLE by last round's precedent — (normal, Bugzilla) — REPAIRED
- **Where:** `bench/runner_core.py`, mint path of `_apply_field_envelopes`.
- **The form:** a DESCRIPTION envelope whose id is 1 plain word (`R1_CONVERGED`, `CODEXSIM_CONVERGENCE`, `CC_CONVERGED`, `C_round4_convergence`) and whose text begins `CONVERGED`. It is minted at severity 0.5.
- **Count:** 4 of 602 archived stand-in answers (0.0066, Wilson 0.0026 to 0.0170), in 3 of 30 runs (0.1000, Wilson 0.0346 to 0.2562).
- **Consequence in the archive:** all 4 became registry entries; 2 ended CONFIRMED and 2 CORROBORATED. `novel_this_round` was 0 in 3 of the 4 rounds, so "counted as new" is not shown for this form.
- **Repair:** an envelope whose description begins with the word `CONVERGED` mints nothing and is logged. Over the archive 150 envelope findings become 146: exactly the 4 are gone and 0 are new. 1 test and 1 assertion were added to the existing vendor-prefix file, with 4 break rows.
- **Limit:** a real finding whose description begins with the capital word CONVERGED is dropped, with the log line (0 archived).

```
with the .orig: AssertionError: FALSIFIED: a declared convergence is read as a finding: [('ChatGPT-SIM_R1_CONVERGED', 0.5, …), ('Codex-SIM_CODEXSIM_CONVERGENCE', 0.5, …), ('CC2-SIM_CC_CONVERGED', …), ('Codex-SIM_C_round4_convergence', …)]
as repaired:   clean: 0 finding(s) read in the 4 answers, none of them a declaration of convergence
```

Recorded and left (NEITHER-PARK-IT, all older than the late repair): 7 withdrawals on labelled lines at severity 0.0, 1 "nothing new" filed under a finding number, and 6 withdrawals that quote `FINDING_ID: Fnnn` in prose. `python3 -B $E/qd_the_forms_left_and_the_made_up_ones.py` lists them.

### 3. A run that can no longer converge in its rounds is never paused, where nothing critical was found — NEITHER-PARK-IT — (normal, Bugzilla) — DIFF NOT APPLIED
- **Where:** `bench/reference_runner_v3.py`, `_gamma_side_met` in `run_experiment`.
- **Premises:** `required_quiet_run(3, 6, n)` gives 3, 4, 5, 6, 9, 18 for 6 to 1 seats. With `vacuous_curve_window_unmet` the pause rule is told that the gamma gate has nothing against the run, however many quiet rounds are still owed.
- **Played (B(a)):** 6 seats, 6 rounds; the allowance of 4 seats is used up after round 1.
  - Rule as it stands: 6 rounds played, the last 3 by 2 seats; no pause; `ROUNDS_USED_UP`. The rule's own line says "the gamma gate has nothing against this run", while the gate's telemetry of the same round says the 9-round criterion cannot be met.
  - Rule as it was until today: paused after round index 3 (`STALLED_AND_OUT_OF_ROOM`, in the words of a stall).
- **Why parked:** the end is readable and true. The cost is 3 rounds played for nothing and a run with no rounds left to carry on into; a pause would have kept 2. By his words on B77 the run "should not block… until completion", so asking here is his design to choose.
- **Repair, tested and not applied:** `$E/qb_a_run_that_cannot_converge_is_paused_NOT_APPLIED.diff`. 2 hunks, line count unchanged (24277): the gate writes `quiet_rounds_missing`, and the side counts as met only while those rounds fit into the rounds left.
  - Played in an overlay tree: 4 silent pauses after round index 3; 2 silent still converges at 4 without a pause; 3 silent still converges at 5 without a pause.
  - If applied: the pause speaks in the stall's words, and the break row anchored on the 2 old lines must be re-pointed.

```
as dispatched: AssertionError: FALSIFIED: the run needed 9 quiet rounds and had 6, so it could not converge from round 2 on; it played 6 rounds, was never paused, and ended 'ROUNDS_USED_UP: all 6 rounds allowed were played and the 2 stop gates never agreed'
overlay:       clean: the run was paused after round index 03: STALLED_AND_OUT_OF_ROOM
```

### 4. A returned seat restores the short window at once (C(b)) — NEITHER-PARK-IT — (normal, Bugzilla) — LEFT
- **Played:** a critical fault in round 1; seats 5 and 6 silent in rounds 2 and 3, back in round 4. The run converged at round 4 on "3 consecutive settled zero-novel-critical rounds", and the reason has no word of the 2 thin rounds. All 4 records agree (DONE).
- **Derivation:** the bound behind B77 is proven for a window whose rounds all have `n_live` seats. Here the window is 4, 4 and 6 seats: 14 seat-rounds where the bound covers 18. With independent seats the chance of a quiet window by luck is (1 − q)^−4 times the design's, 1.5242 times at q = 0.1 (0.2288 against 0.1501). SymPy: `$E/qc_b_quiet_rounds_played_by_fewer_seats.py`. Wolfram Language (local Wolfram Engine, exit 0, no message) gives the same: (−1 + q)^−4, 0.228768, 0.150095.
- **Is it what he accepted?** His words cover a seat that drops off. The wiring of 2026-11-12 always took the current round. The proof does not cover a seat that comes back. I leave it, as told; a minimum over the window's rounds would only make the gate stricter.

### 5. The settings files: 5 sentences corrected, 1 added — #4 UNINTERPRETABLE (mild), the rest NEITHER-PARK-IT — (minor, Bugzilla) — REPAIRED
1. `_status`: the reviewers' own proposals lie below `bench/logs/…/sandbox_harvest/`, not below `seat_evidence/` (0 files there).
2. `_status`: the start is refused for an uncommitted file outside `bench/logs`, not for any file.
3. `_why_this_target_first`: "2140" lines is now "more than 2100" (2156 as dispatched, 2171 with finding 2).
4. `_what_counts_as_success`: a paused run has only a part report, `<experiment_name>_hil_rNN.json`, which is not sealed.
5. The same note: the round in which no seat answered is not in the report.
6. `_check_on_a_repair` (runner_core file): the pass count is dated, since tests were added.
7. Added by me: "With 2 or fewer of the 6 answering it needs 9 quiet rounds or more, which a run of 6 does not have: unless seats come back it cannot converge." (played, finding 3).

As dispatched the falsifier prints 9 FALSIFIED lines; as corrected it prints `clean`. Every other sentence was checked and holds; the table is in `$E/qf_every_sentence_of_the_two_settings_files.py`. All 19 settings are fields of `RunnerConfig`.

### Parked, recorded and left (all NEITHER-PARK-IT)

| # | finding | what I ran |
|---|---|---|
| 6 | After a pause the rule asks again after every further round on the same evidence: 3 pauses (round indices 3, 4, 5), 4 legs, then `ROUNDS_USED_UP` | `q_play_an_end.py steady` |
| 7 | Gamma gate met, state gate dissenting in every round on 1 open critical finding: never paused, under the old rule and the new; `ROUNDS_USED_UP` | `q_play_an_end.py crit_waits` |
| 8 | The advisory `human_review_requested` says "cannot be met even by a flawless run" in the very round a run converges (quiet run, round 4; 2 silent, round 3). It gives no credit for quiet rounds already played. Telemetry only, older than today | read from the played reports |
| 9 | A notice with exit code 0 where no substance is asked: on the falsifier ladder 3 critical findings are deferred as "never assessed" and the alarm is built. With exit code 1, 18 of 18 calls are recorded as failed and nothing is deferred. Whether the program ever ends 0 on a notice alone is UNESTABLISHED | fork: `qa_b_a_notice_on_the_falsifier_ladder.py 0` and `1` |
| 10 | `declare(CONVERGED, …)` under 800 characters, the form the directive itself names, is refused by the substance test, as are "No new findings." and "CONVERGED." | fork: `qa_c_honest_short_answers.py` |
| 11 | A seat's reply that quotes one of the 6 old markers anywhere is thrown away as a stalled dispatch by `call_claude_cli` | fork, by reading line 1775 |
| 12 | The end signal's `active_models` lists all 6 seats when 2 were silent from round 2 on | A(d) play |

### What I ran where I found no fault
- **A(d), C(c):** 2 of 6 silent after round 1 converges at round index 4, and the reason ends "roster DEGRADED: 4 of 6 seats answered". Report, signal, saved state and row (DONE) agree. The log names each silent seat with the notice and exit code 1.
- **A(c):** 6 of 602 stand-in answers are refused today (0.0100, Wilson 0.0046 to 0.0216); none is an honest "nothing new". Of late answers without a finding, 1 of 96 is refused (0.0104, Wilson 0.0018 to 0.0567). Played: 2 seats saying "nothing new" in 118 characters are refused on both routes (12 refusals in 3 rounds), count as silent, and the run converges at 4.
- **B(c):** a pause in the last round, carried on, ends `ROUNDS_USED_UP`. A clock stop carried on into a leg where no seat answers says `all_models_failed`, not a stale reason. I found no end mislabelled.
- **C(a):** a seat is in `responses` only after answers under 50 characters and refusals are thrown out, so a too-short answer counts as silent and a 2nd-route answer as present. The relay route builds the list the same way (by reading, not played).
- **E:** a clock-stopped run left to close and one cut off in its close, each carried on: 9 order-free parts compared, 0 differ (both converge at 4, 5 rounds, `carried_on_at [1]`, 12 entries).
- **The 4th record:** the real `read_outcome` and `classify` on 8 played folders: `python3 -B $E/q_the_row_of_the_watching_program.py <folder>=<exit code>`. No row contradicts its report.

## Disagreement

### WHERE I DISAGREE
1. **With the brief, "with the settings proposed for B20".** `PLAYS` and `every_course.py` set `consecutive_rounds_required=3`; both settings files say 2. Played with 2: a quiet run converges at round index 3, and with 2 seats silent at 4. So 2 silent seats cost B20 1 round, which the plays (4 and 4) do not show.
2. **With the enumeration.** Its 6 seats always answer, so `vacuous_curve_window_unmet` never arises after round index 2. The one case where the new field changes a real run's outcome (finding 3) lies outside all 729 courses.
3. **With "I leave those 2: each costs him 1 needless look".** Once he carries on, the rule asks again after every further round (finding 6), so it is up to 3 looks.
4. **With `cc2`'s clock repair.** By its own description the save before the close keeps the clock stop too. So even a clock-stopped run that closed normally could only be closed again when carried on, and the sentence "The clock starts again in every carried-on leg" would stop being true. I did not execute `cc2`'s tree.
5. **With the tag I gave finding 2.** On the measured consequence alone it is closer to parked. I applied it because the same class was taken last round.
6. **With my own instrument.** The test's `_differs` gave 315 differences between 2 runs that ended alike, because 6 seats answering side by side register in a different order. I replaced it with an order-free comparison of 9 parts; the registry is compared by description, severity and status only.

## What would refute me
1. **E holds:** a clock-stopped run, cut off in its close and carried on, that differs in one of the 9 parts from one left to close and carried on; or his word that a carried-on clock stop should stay stopped.
2. **Finding 1:** the installed program never putting those closing sentences on its normal output in print mode. The repair is then inert, and the next broken stream's output and exit code decide.
3. **Finding 3:** a run with 2 of 6 seats answering from round 2 on that converges within 6 rounds without a seat coming back; or his word that such a run should play on unasked.

## Before B20
Run `claude -p x --model no-such-model; echo $?` once: an exit code of 0 beside a notice turns finding 9 from parked into UNINTERPRETABLE.

## Not reached
- **A(b):** merge arbitration and the check of a repair were not traced; sweep, re-ask, verification step and preflight by reading only.
- **B(b):** a run in which a small new finding breaks the state gate (my try converged at 4); the clock clause of the pause rule.
- **C(a):** a relay round and a round re-read after a cut were not played.
- **E:** `cc2`'s repair itself was not executed.
- **F:** the pass counts in `_check_on_a_repair` (pytest); an `all_models_failed` in the very first round.
- **The whole run with B20's own settings:** only the state-gate value was set to B20's, on 2 plays; the row of the watching program was worked out from played folders, not by a running watch.
- Anything under pytest, and the unapplied diff of finding 3 against the review-stop and gamma-gate test files.

TRIAGE | Broken stream in the words of today's Claude program is an answer again | severity=CRITICAL | escalate=NONE | why=old marker stands 0 times in the 2.1.346 binary; a cut-off answer was accepted on both routes; repaired and tested
TRIAGE | Declared convergence under a plain-word name read as a finding | severity=NON_CRITICAL | escalate=NONE | why=4 of 602 archived answers became registry entries that are no defect; repair removes exactly those 4
TRIAGE | Run that cannot converge in its rounds is never paused when nothing critical was found | severity=NON_CRITICAL | escalate=NONE | why=4 of 6 seats silent gives a 9-round window in a 6-round run; end stays readable; tested diff left unapplied
TRIAGE | Returned seat restores the short window and the run converges on thin rounds | severity=NON_CRITICAL | escalate=NONE | why=14 seat-rounds where the proven bound covers 18; hesitated over SPEC_OR_PERFORMANCE, but a stricter minimum is within B77
TRIAGE | Five untrue or incomplete sentences in the 2 settings files | severity=NON_CRITICAL | escalate=NONE | why=a paused run has only an unsealed part report and the proposals lie elsewhere; corrected, no setting moved
TRIAGE | Pause rule asks again after every round once carried on | severity=NON_CRITICAL | escalate=NONE | why=steady run paused at round indices 3, 4 and 5 on the same evidence; costs looks, no wrong end
TRIAGE | State gate dissent on an open critical finding never pauses a run | severity=NON_CRITICAL | escalate=NONE | why=same under the old rule and the new; the run ends ROUNDS_USED_UP truthfully
TRIAGE | Advisory review signal says convergence is impossible in the round a run converges | severity=NON_CRITICAL | escalate=NONE | why=telemetry only and older than today; gives no credit for quiet rounds already played
TRIAGE | Notice with exit code 0 defers critical findings on the falsifier ladder | severity=NON_CRITICAL | escalate=NONE | why=3 deferred findings build the alarm; whether the program ever ends 0 on a notice is unestablished
TRIAGE | Short convergence declaration in the directive's own form is refused | severity=NON_CRITICAL | escalate=NONE | why=1 of 96 late archived answers refused and none an honest nothing-new; seat counts as silent for that round
TRIAGE | Seat reply quoting an old stall marker is thrown away | severity=NON_CRITICAL | escalate=NONE | why=call_claude_cli searches the whole reply for the 6 markers; old fault, not touched
TRIAGE | End signal lists silent seats as active | severity=NON_CRITICAL | escalate=NONE | why=active_models named all 6 when 2 were silent from round 2; the report reason names the degraded roster

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/joint_the_ends_of_a_run_2026-12-24/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
