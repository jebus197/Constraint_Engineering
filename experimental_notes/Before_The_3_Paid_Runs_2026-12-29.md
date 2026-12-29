# Before The 3 Paid Runs

Written 29 December 2026, 13:44 GMT.

On 28 December at 15:52 GMT the founder ordered the outstanding experiments of the B-cell stage: *"you might as well finish that
work off too. I am aware this is a paid test. I authorise the spend."* 3 runs belong to it: experiment 53, the control without
planted faults, and then the exams 50 (physics) and 51 (biology). STAGE 0 of the runway, the severity scales of the subjects,
goes with them on his instruction of 26 November. This note says what had to change before the first of them may start.
Nothing has been paid yet.

The project's names come from immunology and are analogies. A B-cell here is a program that checks the calculation in a
finding. Nothing biological is made, tested or carried out.

## In short

| what | before | now |
|---|---|---|
| the specialists on a text | could not tell a faulty sentence from its correction | calculate both, and the harness decides |
| what is critical | 0.7 in every subject | the critical level of a published scale that the run names |
| the instructions of the paid reviewers | 18 of 30 combinations were cut | all whole |
| the reasoning level of the paid reviewers | the service's own default | the highest, with room and time for it |
| tools for DeepSeek | none | the same as for the others |
| answers that nobody could read | 57 findings in 16 stored answers | 0 of these 57 |
| what a reviewer of an exam can reach | the project and the home folder | its text, its own folder and the programs |
| what a run spends | not counted | counted after every round, from the price that each service names |
| a run that is broken off | paid anew | carried on |

## What changed, 1 by 1

**1. The specialists calculate.** July's 2 exams were judged by tools that read a finding's words. Tried again on the findings of July
that carry a faulty sentence and its correction, they told 0 apart from their correction and judged 5 the wrong way round
(`experimental_notes/evidence/the_cells_2026-12-28/old_tools_on_july.txt`). On a text a model now writes 2 comparisons for each
finding, what the text says and what it should say, and decides nothing. The harness works both out: units, constants, chemistry,
sequences, statistics, algebra (`bench/checked_calculation.py`). On 2 made-up texts with 56 findings it judged 52 rightly and 0 wrongly, and left 4 open. Of July's 65 findings
that a test had proven it confirms 53, leaves 11 open and turns 1 down, rightly: that finding calls 13.09 wrong where 13.091 is right
(`comparisons_again.txt` in the same folder). Before it turns a finding down, it looks at its 2 comparisons a 2nd time. Where the
test of a finding and this calculation disagree, the end of the run names the finding for a person.

**2. Severity has a scale.** STAGE 0 asked for a rule that supplies a critical level where a subject has none, and for
something that carries the rule out. A run now names the field that its text serves; that field's published scale is in every question; a
reviewer states a level of it, its test works that level out, and the harness plays the test. For the 3 runs the scale is
the one for engineering failures, on which 7 of 10 is critical. This was fixed before any run, in
`bench/exp40_baseline/CRITICAL_DEFINITION_PREREG_2026-12-29.md`. A finding can now be right and not critical. An unproven severity is taken as
stated, and marked: otherwise an unproven critical finding would hold nothing up. A severity that nobody stated is taken as critical until
the test has worked a level out, and then it has that level. What no test has worked out is named at the end of a run.

**3. The paid call.** Every question, answer and command is kept in the folder of the run, with the price that the service names. An
answer that breaks off is asked for again. A question that a safety filter stops is asked once more with a true explanation of what
CDSFL is, and then left. A calculation that got no answer is *not known*, and can be asked for after the run
(`python3 bench/score_exam.py RUN_FOLDER --ask-again`).

**4. The start and the chain.** The chain runs apart from the session that started it. It looks for traces of the answer keys first, never
pays for an ended run again, carries a broken-off one on, also where the credit was used up and nobody answered any more, and stops after an
end without convergence so that the result is studied. After an alarm there were 2 ways, both dear: to pay for every round again, or to move the run away. A run
stopped so can now be carried on, or left as it is once a person has read what the alarm found, by the name of its folder (`CDSFL_ARC_CARRY_ON`, `CDSFL_ARC_STANDS`). A
paid experiment starts only if the founder's words for it stand in the ledger (`bench/directives/universal/paid_dispatch_authorisations.json`).

**5. The fences.** The reviewers of an exam can open its text and not the project, the home folder or the records of earlier runs. The
test of a finding runs behind a fence of its own. Both are tried at every start, and a start whose fence does not hold is refused.

**6. The reader and the scorer.** Every form in which findings stand in the 3,796 stored answers was looked at. An answer that says it has
nothing to file files nothing, and what takes a finding back is no new finding. A repair in plain words that ends an answer had been lost: 350 stored findings
have theirs again (`experimental_notes/evidence/the_cells_2026-12-28/heads_read_again.txt`), and words behind `fix` in the middle of a sentence no longer pass for a repair. The scorer takes a finding for a hit only where its test is
about the claim that it accuses, and leaves the mark open where it is not.

**7. The settings of the 3 runs.** Each of the 7 switches of the simulated runs is decided in each file, with its reason. Each run
may last 72 hours. It pauses for the founder when it can no longer converge in the rounds that are left, or when it is mechanically broken, once for each reason, and
after each round in which the share of the Claude plan was used up.

**8. What the reviewers are told.** The rules on honest tests held the story of an exam of July, with the number of its planted faults and the layout of its key.
Every reviewer read it before every review, also the one of the control without planted faults. The rules stand word for word; the story is told without its figures.

**9. The texts of the 2 exams.** Claims that could be read in 2 ways were reworded before any dispatch, by checkers who told the
assistant nothing about them. What was changed is told with the results.

## What the rehearsal showed

All 3 runs were played whole on a copy, from the chain to the scoring, with stand-ins for every reviewer and every service, on a made-up physics text with
12 wrong claims (`experimental_notes/evidence/the_cells_2026-12-28/rehearsal/what_it_showed.txt`). Planted were an answer that broke off, a stream that died, a stop by a
safety filter, a reviewer without credit, a used-up plan, and a kill in the middle of a round. Each run converged after 6 rounds; the broken-off one was carried on by itself,
and the meter named the same price as the service. The stand-ins raise 8 of the 12 planted errors and 1 false accusation; exactly these were scored, and the calculation
turned the false one down in all 3 runs. 4 faults of the harness came to light and are repaired. The last was the pause at a used-up plan, which did not see the notice
in the form in which it came; played again, the run paused after that round and went on where it stood when it was started again.

## What 1 round with the 2 free reviewers showed

On 29 December CC2 and Fable reviewed a made-up physics text with 28 claims, 12 of them wrong, in 2 rounds under the settings of the physics exam
(`experimental_notes/evidence/the_cells_2026-12-28/a_round_with_real_reviewers/`). All 12 were found and proven, and none of the 16 true claims was
accused (95 % interval 0 to 0.2059). The calculation confirmed 11 of the 12. The other is a wrong mechanism, which no calculation settles; by its letter
the mark is then not met, and this can happen in the exams too. Both figures are therefore reported, found and confirmed by calculation.

The round also showed faults that no stand-in had shown. All are repaired:

1. **The login of the Claude program ends after 8 hours,** and behind the fence it cannot be renewed. A finished review of 1 hour was lost. A small free question outside
   the fence now renews it while a run or a panel goes on.
2. **The search for looks at the key condemned an honest reviewer** for 1 step up from its own helper program. That would have halted the chain. Its alarm, written into the
   run's own log, then proved itself.
3. **Right sums were called wrong.** Every reviewer states the risk that remains after its finding, and the harness works it out again. Over the 3,796 stored answers 615 of 1,433
   remarks on such sums were false, a share of 0.4292 with a 95 % interval of 0.4038 to 0.4550 (`experimental_notes/evidence/the_cells_2026-12-28/stated_risks.txt`). A sum called
   wrong can keep a run from ending.
4. **The watch took 20 minutes of thinking for a stall.** A reviewer at work now leaves a line in the log every 10 minutes.

## What the review panel said

The 2 free reviewers, CC2 and Fable, read the whole change twice: blind first, then each with the other's answer. Blind, CC2 filed 15 findings
and Fable 8; each was tried, and what a run needs was repaired. In the joint round both said that the batch may land with their own small repairs.
They filed 9 more findings, and 8 of them are repaired. 2 mattered most, both from CC2. A run that an alarm had stopped could not be carried on: it
only closed again, and the test of the chain had not seen it, because its runs are stand-ins. And the rules for the subject of exam 51 name another
severity scale than the question of that run, so a grave grade could have been filed as a mild one. The 9th is left for later: the scorer takes the 1st
claim that a finding names for the accused one, which misreads awkward sentences; a stored run can be scored again. Fable's strongest
disagreement: the search for looks at the key catches naive looks only, so the fence is what protects. The whole answers stand in
`experimental_notes/Panel_Before_The_3_Paid_Runs_Blind_FULL_RECORD_2026-12-29.md` and `experimental_notes/Panel_Before_The_3_Paid_Runs_Joint_FULL_RECORD_2026-12-29.md`.

## What the runs will cost

About 44 to 69 US dollars for a run that settles after 6 rounds, 131 to 206 if it needs all 16, so 131 to 619 for all 3
(`experimental_notes/evidence/the_cells_2026-12-28/what_a_run_will_cost.txt`). The estimate is rough: 3 of the 4 paid reviewers have never run at their
highest level in an experiment here. No run stops at an amount; the founder has ruled that cost is advisory. The meter says after every round what
has been spent, and he is told the real price of the 1st run before the 2nd starts.

## The honest limits

- **None of this has met the paid services in an experiment.** No trial was bought. The founder, on 29 December: *"In general only full experimental runs
  should require a spend."* The 1st round of the control is watched as the trial, and the 2nd run waits until the real price of the 1st has been told.
- **A run may end without converging.** By today's rules 2 of 23 earlier real experiments would have converged within 16 rounds. The founder,
  on 28 December: *"An experiment that doesn't converge is still a result."*
- **Few findings may be critical on a real scale.** The rule that at most 2 new findings a round may come in 3 rounds in a row then decides
  when a run may end.
- **The calculator leaves small numbers open.** Where 2 values lie within the rounding of the printed numbers, it says *not known*.
- **The 2 free reviewers and every calculation live on 1 weekly allowance.** Until 29 December a run went on without them when it was used up. The founder
  ruled that day that the work waits then. So the run pauses after that round and is carried on later. The round itself counts, as he ruled on 7 October.
- **Each exam runs once,** without the 2nd paid run without specialists.
- **Every reviewer still reads that exams with planted faults exist,** in the rules on honest tests, also the reviewers of the control. No count, claim or layout
  of a key is left in them.

## What is left for later

Each of these has a ticket. The programs `bench/launch_exp40.py` and the runner's own `run` command start a run without the checks of the
paid start; no experiment that waits uses them. The experiments 52 and 56 are refused until their settings name a scale. The orchestrator does
not watch beside these 3 runs. Forms in which a finding is still lost: a finding that is only named in a line of a list, and 1 in an answer of
50 characters or fewer. Where a reviewer gives 2 of its findings the same name, only 1 of them is calculated. Mathematics, statistics and information science never had an exam.

## How it was checked

Every change was built in a copy of the project first. Faults were then planted on purpose, to see whether a test catches each:
1,404 stand in the list (`experimental_notes/data/deliberate_breaks_2026-12-23.json`). Those that this batch added or moved were played. 5 of
them slipped past their tests at first; 1 was no fault as it stood, and the tests were sharpened until each of the 5 was caught. The start check
lets the 1st run begin only when the whole board (370 test files) and the 13 slow test files are green on exactly the files that run. Their result
stands in the newest block of `resources/RECOVERY.md`.

Written under CDSFL note standard v2.0 (26 November 2026).
