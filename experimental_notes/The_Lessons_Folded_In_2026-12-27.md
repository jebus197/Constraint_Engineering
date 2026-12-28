# The Lessons Folded In: What The Runners Had Taken Over, What They Had Not, And What Changed

28 December 2026, 00:54 GMT

On 27 December 2026 at 16:57 GMT the founder asked whether the lessons learned from the orchestrator run (B20), and all
others that are known, have been folded back into the runners and the project as a whole. If not, that was to be done
before the pause. This note gives the answer, says what was changed, and names what waits.

## The answer in short

1. **For the 10 repairs that came out of the orchestrator run: yes.** They are in the runner, tested and published
   since noon of that day.
2. **For the working lessons: mostly.** The assistant has written down 286. When they were checked, 191 had been built
   into a program or a test and 74 written into the instructions. 15 stood only in a note, 4 were out of date, and 2
   were private.
3. **In 3 places the answer was no, and each of them concerns the paid experiments that come next.** Their settings
   files overruled 5 of the founder's rulings: 3 on the stop rules, 1 on the time limit and 1 on votes. 1 of the 2 stop
   rules had lost a lesson of June. And of the 54 protections that the simulated runs have, a paid run lacked 20 and had
   16 in another form only.
4. **The 1st of the 3 is repaired, and so are the gaps of the 3rd that weigh most.** The 2nd and some pieces of the 3rd
   sit inside the main runner. They are built, tested and reviewed, and go in first thing after the pause, before the
   first paid run. The other gaps of the 3rd stand in the ticket store.
5. **The project's own copy of the lessons was 4 months old.** Beside it stands a list of 273 lines now, 1 for each
   lesson, for all but 11 with the file that carries it: `resources/WORKING_LESSONS.md`. 17 notes are left out there:
   the 2 private ones, 11 that an older list keeps private, 3 that are out of date, and 1 about a habit of typing. 4 lessons
   of this check are new in it.
6. **54 rulings of the founder are not obeyed by a paid run yet.** All that he has written since July was read for
   that. The ones that weigh most stand in the ticket store as due before the first paid run, among them the cost meter
   of 2 September and Fable as the 6th reviewer, of 7 October. The smaller ones stand on 1 ticket together or on older ones.

## How it was checked

7 independent readers did the checking. 3 shared the 286 lessons. 1 took every protection of the simulated runs and its
counterpart in a paid run. 1 took the 263 open tickets raised since 8 December, 136 of them by title alone. 1 took the
documents, and 1 tried to refute the others. Most gaps were shown by running the code before they were repaired, with a
stand-in in the place of each paid service. Nothing was asked of a paid service. At the end 4 more readers checked this
note, the tickets and the corrected documents against the code, and 6 went through all that the founder has written since
July, to see whether a paid run obeys each of his standing rulings.

## What had not been folded in

**1. The settings of the experiments that wait.** The experiments 50, 51, 52 and 56 have not run. All 12 of their files
typed older values for the stop rules by hand, and a typed value beats the default, which is all that these 3 rulings
of October had changed. Asked over 45 earlier runs, the typed values would have ended none of them. The ruled values
end 4, and 6 once the waiting part is in. The exams 50 and 51 count as passed only if the run converges, so with the
typed values they could hardly have been passed.

These files and the restart of experiment 53 also ended a run after 6 hours. By his rulings of 21 September and 17
October only convergence, the last round or a major fault ends it. The 6 hours had cut off experiment 43 after 14 of 16
rounds. And 6 of the files put a disputed merge of 2 findings to a vote of the reviewers, although he ruled on 16
October that there are no votes.

**2. The stop rule that watches serious findings.** Since June such a finding is taken as new only when it names a place
in the reviewed text that no earlier one named. Otherwise the same fault in other words keeps a run open for ever. The
stricter form of this rule, the default since October, took a rewording as new again.

**3. The start of a paid run.** 54 protections of the simulated runs were compared with a paid run: 20 were missing
there, 16 were different. The record of the 2nd review round still says 22 and 16; later readers corrected 2 of those
rows. Played with stand-ins, a paid run showed this:

- The Claude reviewer worked in the live project folder without the write protection, while the report said the
  opposite.
- An answer of more than 65,536 bytes was lost. The longest of 1,027 kept answers to a whole question has 49,046;
  a lost one would not be among them.
- When a question was sent in several parts, an error text or half an answer counted as a review.
- The records of earlier runs lay open to that reviewer, and the project's history to all 5.
- Nobody watched the run. Its report named 29 of 103 settings and no commit, and its console text was kept only where
  the one who started it had seen to that.

Apart from the 54, a rule of 30 August refuses every text outside the project, and the exam texts are kept outside it on
purpose. So 10 of the 14 settings files of the experiments 50 to 56 could not have started at all. Nobody had noticed,
because no such run was started since.

**4. Rulings that no paid run obeys yet.** 5 readers went through all that the founder has written since July, and a 6th
tried to refute them: 4 of their points fell away. 54 rulings are left;
`rulings_not_yet_obeyed.md` lists each one with its ticket. These weigh most:

- A paid run counts what it costs (2 September). The counter was built in August and has its test
  (`bench/cost_ledger.py`), but no run uses it.
- Fable joins the reviewers (7 October). It stands in the list of possible reviewers, but a run asks only those that its
  settings file names, and no waiting file names Fable.
- Nothing paid starts without his express word (29 October). No program holds a paid run to that.
- Every failure is recorded (6 October). When the call to a reviewer fails, only a line of the output and a list in
  memory say so; a run that breaks off loses the list.
- A severity counts only after it has been worked out with a tool and checked (10 November). A paid run takes the number
  that the reviewer states, and both stop rules go by that number.
- The useful lessons of the simulated runs are applied (12 October). 7 settings that every simulated run types stand in
  no waiting file.
- Every reviewer has tools (30 August) and works on the highest reasoning level (31 July). In a paid run DeepSeek gets
  no tool, and only Gemini is asked with a level.
- A run outlives the session that started it (29 July), shows its output in a window (21 September), begins with an
  empty memory (16 October) and after a health check (1 November).

## What was changed

| what | where |
|---|---|
| The rulings on the stop rules stand in the 12 waiting files, a run may last 24 hours, and the vote is off in every file that will be used. Each file says so in a dated note, and a test holds them to it | `bench/exp50_configs/` to `bench/exp56_configs/` |
| The restart of the control without planted faults (experiment 53) has a file of its own; the file of July stays as it was | `bench/exp53_configs/` |
| Before the first round a paid start makes a folder and a fence for the reviewer with a shell, closes the records of earlier runs, writes down settings, commit and reviewers, keeps the console text, and starts the 60-second watch | `bench/paid_start.py`, `bench/launcher_core.py` |
| Very long answers arrive; a reviewer's folder reaches the program that asks it; both ways to the Claude reviewer are fenced | `bench/runner_core.py`, `bench/decomposed_dispatch.py`, `bench/panel_sandbox.py`, `bench/experiment_11_orchestrator.py` |
| What a paid run closes is refused to the Python tests that all 5 reviewers write, and so is the git program, which would read the history by itself | `bench/falsifier_verify.py` |
| The 60-second watch lasts 36 hours; with its 12 it would have left a long run alone | `bench/tools/run_simulated_experiment.py` |
| A reviewer's process that is killed while it writes its answer ends as a failed call; before, the run would have waited for ever | `bench/runner_core.py` |
| The launcher asks for a settings file, shows the values in force in its dry run, and reports success only when the run converged | `bench/launch_exp42.py`, `bench/arc_sequencer.sh` |
| The gate that keeps the assistant beside a running experiment knows the start of a paid run too. It is parked since 25 November on the founder's word, so this counts only once he lifts that | `hooks/cy_monitor_gate.py` |
| 1 untrue sentence in the advice for the last rounds, and the medical severity scale named by its present version | `bench/dm/_round_context.py`, `bench/directives/biology/` |
| Statements in 8 documents corrected, most of them made untrue by rulings since October, and 1 block of corrections in the runway file | `docs/`, `resources/`, `README.md`, `experimental_notes/` |

**The 12 settings files are frozen before a run, and any change to them is the founder's call.** They were changed on his
rulings of September and October and on his question of 27 December, before any of these experiments was started, in the same way in
every arm of each. The 2 files of experiment 50 also got the burst setting he ruled on 5 October, "auto" instead of
"off". The old values stand in the history.

## What waits until the pause is over

The changes inside the main runner are kept as a patch: `runner_waiting.patch` in
`experimental_notes/evidence/the_lessons_2026-12-27/`. It does 5 things:

1. It makes the stop rule go by place again.
2. It lets the closing line of a run name every serious finding that the last quiet rounds brought and the count passed
   over: 1 filed at a place already named, and an older 1 that a reviewer extended.
3. It accepts a text that stands outside the project.
4. It refuses an error text as a review when a question was sent in parts.
5. It puts a disputed merge only to the reviewers that the settings file names. Before, a 6th reviewer would have been asked.

A change of that file needs the whole board, and that needs the founder's word. Nothing is lost by waiting: the start
check refuses every run until a whole board and the 13 slow test files have passed on the changed files. Whatever else
has to change before the paid runs is best done in the same batch; otherwise another whole board is owed. The ticket `wr:4bf955e22f94` (the runner's part of
the lessons) marks the patch as due before the paid experiments.

With the rule that goes by place, both stop rules together would have ended 6 of 45 earlier runs instead of 4. The 2 more are the
experiments 44 and 49, and both did end at that round. The other 4 end in the same round as by the present
rule. By either of them 2 runs would have ended before a serious finding at a new place came in.

## What the review panel said

2 free reviewers went through the change in 2 rounds: first each alone, then each with the other's findings in hand.
Nothing was paid. Both let both parts go in, in part on condition of repairs. All of these were put in except 1 rule and
their 2 repairs of the gate that keeps the assistant beside a running experiment. So 1 condition for the part that lands now
is not met, which has no effect while that gate is parked. Every finding was run again before it was taken over. The ones that matter most:

- A reviewer's process that is killed while it writes its answer would have left the run waiting for ever.
- During a paid run the project's history and 1 folder of results were still open to the code of 4 of the 5 reviewers.
  Old answer keys stand in that history, and in July a reviewer's own test had read an exam's key.
- Both stop rules can agree although a serious finding has just come in, at a place already named or as an extension of an
  older one. The closing line will name it.
- 13 settings files had got a sentence that contradicted another field of the same file.

The 2 repairs of the gate are the 5th question below, and the rule would have refused honest tests. The smaller findings
stand in the ticket store. The time limit, the end of the vote, the longer
watch and the entry in the list of confounds came after both rounds; the tests for the first 3 were red before the change. Both rounds stand word for word in `experimental_notes/`: `Panel_The_Waiting_Files_Blind_FULL_RECORD_2026-12-27.md`
and `Panel_The_Waiting_Files_Joint_FULL_RECORD_2026-12-27.md`.

## What was found and left

33 tickets were filed. 16 of them must be settled before the paid experiment they concern, and so must 2 older
tickets, the 11th and the 12th here:

1. The runner's part above.
2. When a planted fault is taken as found. Today any test that reports a failure is enough, even a test that has nothing
   to do with the fault.
3. Experiment 52, the 3rd question below.
4. The pass mark of the exams 50 and 51, the 2nd question below.
5. A fence of the operating system around the test of a finding, named under the limits below.
6. The cost meter that the founder ruled on 2 September.
7. Fable as the 6th reviewer in the waiting settings files, his ruling of 7 October.
8. The orchestrator beside a paid run, or his word to leave it out there; see the limits below.
9. The advice for the last 3 rounds, the 1st question below.
10. A question that goes over in several parts. When 1 part fails, the review goes on and counts as a review of the whole.
    That is rare: 1 of 1,281 kept records, in April.
11. The lock that holds a paid start to his express word.
12. A severity that is worked out and checked, which belongs to STAGE 0.
13. The settings of the simulated runs.
14. A start that outlives the session, opens a window, empties the memory and checks its health first.
15. Tools and the highest reasoning level for every reviewer.
16. A pause for a person when a run is unlikely to converge or its machinery is at fault, as he ruled on 11 and 17
    October.
17. A lasting record of every failed call.
18. The design of experiment 56, the 4th question below, and the 2nd run of each exam without the specialist cells,
    which no switch allows yet.

None of the others is known to have made a result invalid. 1 of them is a ruling as well: repairs are folded in at the
close of an experiment, after a look at them (11 October and 10 November). The waiting files switch that off, but the
repairs stay on record. 7 older tickets were closed because their fault is gone.

**The final benchmark (BR2) has none of these lessons yet.** It still stands on 2 older programs. Moving it to the present
runner is a planned step of the runway, right before that benchmark.

## What only the founder can decide

**Answered on 28 December 2026 at 07:07 GMT: yes to all 6.** What was done and what waits stands in
`experimental_notes/The_6_Decisions_Carried_Out_2026-12-28.md`. The list stands as it was put to him.

1. **Should reviewers go on being told to leave small findings out, and to file new ones last in the last 3 rounds?**
   The stop rules see only what is filed. Recommended: they file everything with its severity. It has to be settled
   before the first paid run, so that every arm of an experiment gets the same instruction.
2. **Should the exams 50 and 51 still count as passed only if the run converges?** That is 1 of the 4 conditions he
   ratified in July. The stop rules have become stricter on his rulings since. How often an exam would converge is
   not known. With the waiting part in, 2 of 23 earlier real experiments would have done so within 16 rounds, but 16 of
   the 23 were over before that by the rules of their day. Of the 2 earlier exams, experiment 49 would have converged in round 7, and experiment
   48 was over after round 6. An exam that uses up its rounds fails on this condition alone, whatever its reviewers find.
   Recommended: judge the exam by the other 3 conditions and report beside it whether the run converged. No program
   works out 2 of these 3 yet (`pf:fb6a92b948c2`, 2 of the 4 pass conditions computed by no program); that has to be
   built with it. A pass mark can be changed before the exam, not after it.
3. **Should experiment 52 be changed before it starts?** Its 4 variants are asked in different ways: only 1 of them would
   send its questions to all reviewers in several parts. And its main measure rests on 4 planted faults, too few to
   show a difference between 2 variants. Recommended: ask all 4 variants in the same way, and take all 12 planted
   faults as the main measure. Even then only a large difference would show.
4. **Should experiment 56 get the comparison that he approved?** On 6 September he called it 1 model against the same model
   with agents. Its 3 files compare 1 model with tools, the panel of 5, and 2 reviewers of 1 vendor; none has the same
   model as several agents. Recommended: add that arm. It runs over a subscription and costs no money.
5. **Should the gate that keeps the assistant beside a running experiment be used again?** It is parked since 25
   November, because with 2 open sessions it refused for ever. The reviewers have repaired that; the repair is kept
   and not put in, because the assistant does not loosen its own gate. The 60-second watch and its alarm work without
   it. Recommended: put the repair in and lift the parking before the first paid run.
6. **May the 2 rule files of the assistant and the standing goal be brought up to date?** At least 4 statements in the
   rule files no longer hold: that the orchestrator run comes before everything else, that the threshold of gamma is 0.30, that 7
   frozen severity cuts stand in live code, and that an older list is the live one. The standing goal was written up to the
   orchestrator run, which is done. It then sends the assistant on to the remaining runway, without saying that paid runs
   need his word. A new rule enters the 2 rule files only with his agreement, and the standing goal carries his words, so
   both are put to him. Recommended: yes, right after the pause, because every
   new session reads them first.

1 smaller question stands in the ticket store with a recommendation: whether the calls beside the review carry the whole
CDSFL text in a paid run too, as they do in a simulated one since 25 December (`qs:bfaffda99075`, the CDSFL text beside
the review). His words of 22 September on paid reviews lean to yes.

2 points that a draft of this list had as questions are ruled already. Nothing paid starts without his express word (29
October), so the lock for it is work and no question. And a run halts only for a major fault (17 October), so it does not
stop at an amount of money: the start prints an estimate, as he described it on 8 October, and the run adds
up what it spends.

## The honest limits

- **A new serious fault at a place that is already named will no longer hold a run open** once the waiting part is in.
  That was accepted in June. The other stop rule lets up to 2 new findings a round pass, so both rules can agree over
  such a fault. A reviewer showed it by running it. The same holds for a serious finding that comes in as an extension of
  an older one: 7 of 24 earlier runs that converged had 1 in their last 3 rounds (Wilson interval 0.1491 to 0.4917).
  That is why the closing line will name each one, so that it is read before the end is trusted.
- **Both stop rules have seldom agreed.** 2 of 23 earlier real experiments would have converged within 16 rounds under
  the rules as they will be (Wilson interval 0.0242 to 0.2680), and 1 of 23 within 8. That is a lower bound, because
  16 of the 23 were over before round 16 by the rules of their day. By the
  settings files an end without convergence is a failure with a mechanical cause; the figures do not show such a cause. For the
  exams that is the 2nd question above.
- **Arms that are compared can end at different rounds**, because an arm that converges stops early. The files of the
  experiments 52 and 56 say that such arms are to be compared at the same number of rounds as well.
- **No whole paid run has been tried.** The fence, the record and the 60-second watch of the new start were tried for
  real, with 3 short questions to the real Claude reviewer, which runs over a subscription. It read the project from its own
  folder and was refused the closed records and the history. Everything else rests on the code and on stand-ins.
- **No orchestrator stands beside a paid run yet.** The plan is that it watches there and proposes, as in the orchestrator
  run. The program that wakes it knows only the simulated start, so for now the 60-second watch and the assistant are
  alone with a paid run. It is to be built before the first one, or left out of that one on the founder's word
  (`pf:4ae4a642a586`, no orchestrator beside a paid run).
- **In 2 older paid runs, too, the Claude reviewer very probably worked in the live project folder**, although the
  runner reported another folder. The folder outside the project was
  built on 29 July because a reviewer had read the answer key of experiment 48. By the code stored on 15 August it never
  reached a reviewer: a stand-in, asked by that code, started in the project's folder. That holds very probably for the 2
  starts of experiment 53, on 29 July and 1 August. No stored finding of theirs names the
  project's folder or a key, which is no proof that nothing was read; both broke off without a report. The settings files of
  the experiments 48 and 49 name the folder as well, but both ran hours before it was built, as the record of July says. All
  4 runs now stand in the list of confounds, `bench/directives/universal/archived_run_confounds.json`, because the founder
  ruled on 11 October that every confound that is found is marked and corrected going forward.
- **A reviewer with a shell can still reach the published project and the rest of this disk.** The fence closes only the
  run records and the history in the project folder. And what the project says about an exam stays readable: tickets, the
  runway, the settings files and 2 tests say that the control text of experiment 53 has no planted faults.
- **A reviewer's test can still reach the closed records in roundabout ways**, for example with a search program that goes
  through the whole project folder, or with a helper that is started in Python's isolated mode. 0 of 1,553 earlier tests
  did either (Wilson interval 0 to 0.0025). The cure is measured: with a fence of macOS itself around each test none of
  42 ways that were played reads anything, and 12 of 15 honest calls pass. Today 16 of the 42 read something, and 4 of
  the 15 pass. It is to be built before the exams. For the restart of experiment 53, which comes before them, the kept
  tests are searched for such ways.
- **The control without planted faults was started twice with the old values and broke off after 3 and 4 rounds.** Its
  restart uses the new values.

## The programs behind the figures

`stop_rules_on_the_archive.py` counts the earlier runs that each form of the stop rules would have ended.
`fence_around_a_test.py` plays the 42 ways and the 15 honest calls. `counts.py` counts the 54 protections, the refused
settings files, the settings that a report names, the kept answers, the runs that reached their last rounds, the runs
that a time limit ended, the open tickets, and the figures on experiment 52 again. How the 286 lessons, the tickets and the
founder's rulings were sorted is the readers' own work, which no program repeats. The figures on extended findings and on the 1,553 earlier tests come from the reviewers' own programs in
`experimental_notes/seat_evidence/joint_the_waiting_files_2026-12-27/`.
`lessons_table.py` makes the list of lessons from `lessons.json`, and `folder_in_august.py` asks the stored code of August
where a reviewer of a paid run worked. `paid_against_simulated.md` holds the comparison of the
54 protections, `out_of_date_statements.md` the statements in the documents, and `rulings_not_yet_obeyed.md` the
rulings. All stand in
`experimental_notes/evidence/the_lessons_2026-12-27/`.

Written under CDSFL note standard v2.0 (26 November 2026).
