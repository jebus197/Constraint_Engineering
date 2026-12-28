# The 6 Decisions Carried Out

28 December 2026, 12:22 GMT

On 28 December at 01:29 GMT the founder was given 6 questions. They concern the paid experiments that come next, 1 gate and 2
rule files. At 07:07 GMT he answered: *"y to all 6 decisions, then pause until January 4th. This looks like basic
housekeeping, so we can do this then pause."* All 6 are carried out as far as they can be without a whole board, except that
1 of them is only half built. No experiment was started and nothing was paid.

## In short

| what he said yes to | what is different | where it stands |
|---|---|---|
| 1. Reviewers file every fault, small ones too | 4 instructions that pushed small faults aside ask for every fault | built, goes in in January |
| 2. The exams 50 and 51 are judged by 3 conditions | a program works out all 3 and reports beside them whether the run converged | in use |
| 3. The 4 variants of experiment 52 are asked in the same way | all 12 planted faults are the main measure; every reviewer gets the whole question | the measure is in use, the switch goes in in January |
| 4. Experiment 56 compares 1 model with the same model with agents | a 4th arm seats the same model 5 times, and all 5 are asked alike | goes in in January; the 5 differently framed questions are still to be built |
| 5. The gate that keeps the assistant beside a running experiment is used again | each session has its own limit | in use |
| 6. The 2 rule files and the standing goal are brought up to date | some 40 places in the 2 files, and the opening of the goal | in use |

What goes in in January is kept as 1 patch, `experimental_notes/evidence/the_lessons_2026-12-27/runner_waiting.patch`,
together with the part that has waited there since 27 December. It changes the main runner, and that needs the whole board,
which needs the founder's word. Nothing is lost by waiting: no paid run may start before that board.

## What changed, 1 by 1

**1. Every fault is filed.** Both stop rules see only what reviewers file. In the orchestrator run of 25 December they filed
13 of 21 known faults and named 6 more in passing. 2 instructions told them to leave small faults out, and 2 more put new
findings last. All 4 change on 1 day, with the patch, so that all reviewers are asked alike; runs before and after that day
are not to be compared. Remarks on style or naming that name no fault stay out. The stop rules are not changed by this. 1 of them
lets a round pass with at most 2 new findings, of any severity, 3 rounds in a row, so runs will probably last longer. Over the
archive 20 of 65 runs hold 3 such rounds. If every round had brought 1 more finding, 13 would, with 2 more 4, and with 3 more 0
(`experimental_notes/evidence/the_6_decisions_2026-12-28/quiet_when_more_is_filed.py`). How many more will be filed is not known.

**2. The exams.** The 4th condition, that the run converges, no longer decides. The ratified sentence stays in the 4 settings
files with a dated amendment behind it. `bench/score_exam.py` works out the other 3: every planted fault is found and credited to a
specialist; no true claim is refuted, and the clean part is left alone; and where false alarms get past the checks, the
specialists stop some of them. How the program reads these 3 is the assistant's reading, looked at by the review panel, and the files
say so. A missing record means *not known*, and that is no pass. Tried on 36 archived runs, the program gives back all 814
decisions that they recorded (`experimental_notes/evidence/the_6_decisions_2026-12-28/scorer_on_the_archive.py`).

**3. Experiment 52.** Until now variant A would have asked all 5 reviewers in parts, variant B only DeepSeek, C and D nobody. So
the way of asking would have changed together with what is compared. And the main measure rested on the 4 hardest faults. If a
directive raises the share of faults found from 0.25 to 0.75, those 4 show it in 0.188 of all cases and all 12 in 0.905. The test is
named now, before the first run (`experimental_notes/evidence/the_6_decisions_2026-12-28/the_test_of_52.py`).

**4. Experiment 56.** Arm D seats the Claude reviewer 5 times, each instance with a name and a folder of its own. With the patch
a start asks only the reviewers that the settings file names, and the Claude reviewer, which checks findings in every run. Where
nobody costs money, a failed call is repeated over the subscription and every paid address is closed. Both arms were played
from start to end with stand-ins and reached no paid address.

**5. The gate.** It keeps the assistant from ending its turn while an experiment, a board or a suite runs. It was
parked on 25 November because 2 open sessions reset each other's limit, so it refused for ever. Now each session has
its own limit: 60 refusals for 1 run, 180 for 1 session, and a fresh start 36 hours after its last refusal. A session is held at most
180 times in 36 hours, a few more if 2 sessions stop in the same instant, and none is let go for good
(`experimental_notes/evidence/the_6_decisions_2026-12-28/the_gate_played.py` plays it before and after). Claude Code itself ends a
turn after 8 refusals in a row, so the gate holds a session only as long as each refusal is answered with work.

**6. The rule files.** Statements that later rulings had made untrue now say what holds: that the orchestrator run is done, that the
board runs at milestones only, that the threshold of gamma is 0.41, which list is the live one, and others. No rule was added,
and the founder's quoted words are unchanged.

## Found on the way, and left for January

**The chain of paid runs still halts when an exam does not converge.** Started again, it would begin with the run that is
already paid for (`pf:8a840ae78a12`, the chain of paid runs halts). And the immune cells call some findings a repeat of a finding
that accuses another claim: 7 of 56 in the 2 exams of July, played again with today's program (0.1250, Wilson [0.0619, 0.2363]). That can turn the
3rd condition of an exam; a small repair is ready (`pf:8d86fb4f2dc7`, the check for repeats). Both are due before the first paid run. Smaller points are in the
ticket store.

## What the review panel said

2 free reviewers read everything in 2 rounds, first each alone, then each with the other's answer
(`experimental_notes/Panel_The_6_Decisions_Blind_FULL_RECORD_2026-12-28.md` and
`experimental_notes/Panel_The_6_Decisions_Joint_FULL_RECORD_2026-12-28.md`). Nothing they found speaks against 1 of the 6. They found faults in how the 6
were carried out, and what held was repaired: the gate would not have held a session again that stops beside runs at least once
in 36 hours; the exam program took a specialist's confirmation for a filter, and failed an exam without any false alarm because
of 1 finding that names no claim; and 4 statements in the rule files were untrue.

**Where they do not agree with the assistant.** Both say that the reading of the 3rd condition of the exams goes beyond the ratified
words. False alarms that the other cells stop ask nothing of the specialists; read literally, the words ask for a change by a
specialist as soon as the panel raises false alarms at all. Both leave the reading in place, and the exam files name it as the
assistant's. With today's program the cells call 62 of the 84 findings of July's 2 exams a repeat, so this condition will rest on few findings.

## What is the founder's to say

1. **Does the autonomy go on?** His last word on it, of 23 December, gave it *"up until the start of the Orchestrator
   experiment. Then we can decide if its something we should keep."* That experiment is done. Until he answers, agreed work is
   carried out and anything else is put to him first.
2. **Is a run that does not converge still a failed run in the experiments 52, 53 and 56?** His yes covered the exams 50 and
   51. The same sentence stands in the files of the other 3 (`qs:641cd1b93191`, an end without convergence). Recommended:
   no; it is reported as a result, and in experiment 53 it is 1 of the 2 main results. This is best settled before the board in January.

2 more are not due yet and stand in the ticket store: how often the arms A and D of experiment 56 run, which cost no money (`qs:35afb92e92de`, recommended: 4 times
each), and whether each exam still needs its 2nd, paid run without specialists (`qs:a05d26424835`, 2 designs that differ from the
approval; recommended: no, because the program now works the 3rd condition out from 1 run).

## The honest limits

- **Condition 1 of the exams is hard to meet.** In the 2 exams of July a specialist had confirmed a finding for 4 of 7 and for 10 of 16
  of the claims that a finding with a fired test accused. That every planted fault is credited to a specialist is what was
  ratified in July, so it stands.
- **The 5 instances of arm D are asked alike.** What the founder approved on 4 September speaks of 1 model
  that is given several differently framed briefs. That half is to be built before experiment 56 runs, which is
  last on the runway (`pf:5f76900533e2`, the differently framed briefs).
- **Experiment 52 has 1 run for each variant.** Where luck moves a run's rate between 0.3 and 0.7, its test shows a difference
  that is not there in 0.185 of all cases.
- **A paid run has still not been tried as a whole.**

## How it was checked

Each change was built in a copy of the project first. 67 faults were put in on purpose, and a test noticed each
(`experimental_notes/data/deliberate_breaks_2026-12-23.json`). The figures were worked out with 2 programs each, and
those on experiment 56 a 3rd time with Wolfram Language (local Wolfram Engine). 2 independent readers checked these texts. The
commit check ran the 64 test files that the change puts at risk (2,869 tests passed), and 42 more test files that name what
changed were run by name, all green. What waits was tried in a copy that has it in. No whole board and no full suite was run;
neither had the founder's word.

Written under CDSFL note standard v2.0 (26 November 2026).
