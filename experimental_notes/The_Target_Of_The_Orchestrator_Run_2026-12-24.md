# The Target Of The Orchestrator Run: 1 Choice, With A Recommendation

25 December 2026, 01:52 GMT

**ANSWERED, AND IN PART SUPERSEDED, 25 December 2026.** At 13:05 George chose the immune memory. At
16:02 he asked that the run stay close to the earlier experiments, and 5 numbers went back to
theirs: 16 rounds, 8 hours, 3 quiet rounds in a row, no stop before the 4th round, and statistics as
the subject area. The 2nd program that only wrote down what it would do has given way to a stand-in
orchestrator, a model that decides whether the run goes on. What counts is the settings file for the
immune memory; the rest of this note shows what the choice rested on.

The orchestrator run (B20) is ready except for 1 thing that George reserved for himself: which file
it reviews. This note gives the choice, a recommendation, the settings that follow from it, and what
to expect. Nothing starts before he has answered and has said that the run may start.

B20 is a simulated review. Stand-in reviewers on the free subscription look for faults in 1 file of
the project, round after round. A 2nd program watches the run. When the run stops, that program
writes down what it would do next and why, and does nothing.

## The choice

**Recommendation: `bench/dm/_memory.py`, the immune memory.** It is the simplest sufficient choice:

- both reviewers of the last days, `cc2` and `fable`, advise it first;
- 8 earlier simulated runs reviewed this file, so there is something to compare with: 6 converged,
  after 4 to 7 rounds, and 2 were halted by the alarm;
- it has 489 lines against 2,140, so a round is shorter;
- the other file is the code that reads the reviewers' answers. A review of it quotes findings as
  examples, the very form that hid findings until 24 December. That is repaired, but the repair is
  new.

**The alternative is `bench/runner_core.py`**, the code that puts questions to the models and reads
their answers. It matters more to the project. No simulated run has reviewed it, so nobody knows how
long its rounds take, and there is nothing to compare its result with.

On 1 December George wrote "the 28 should be the subject of B20", which meant a set of open items.
The runner takes 1 file as its target, so that set cannot be the target of this run.

## The settings that go with it

2 settings files are ready, 1 for each target, and the start accepts both. They are
`experimental_notes/data/b20_settings_proposal_memory.json` and
`experimental_notes/data/b20_settings_proposal_runner_core.json`.

| setting | value | reason |
|---|---|---|
| rounds | 6 | a stalled run can be paused in rounds 4, 5 and 6; with 4 rounds only in the last, and then nothing is left to carry on into |
| time limit | 3 hours | it is read only when a round starts; none of 22 earlier simulated runs would have lost a round to it, 0.000 [0.000, 0.149] |
| reviewers | 6 stand-ins for the immune memory, 5 for the other file, 0 paid | all 6 answered when asked on 24 December |
| pause for a person | on | without it there is nothing to watch |
| burst mode | automatic | his ruling of 6 October; neither file is long enough to be split, so nothing changes |
| convergence threshold | 0.41 | his ruling of 27 October |
| memory | 3,072 MiB for 1 program | on 14 December 1 program took 9,858 MiB and froze the Mac |

An interval in this note is a 95 per cent interval by Wilson's method.

## The 4 ways the run can end, and what counts as success

1. **It converges:** the reviewers find nothing critical that is new, and both stop rules agree.
2. **It pauses for a person.** The watching program writes that it would carry on. George looks, and
   the run is carried on by hand.
3. **It ends without converging:** the 6 rounds are used up, the time is up, or the alarm goes off
   because more than 2 critical findings have no test that can be run. The watching program writes
   that the run is held for him, and why.
4. **All reviewers fall silent**, most likely because the Claude allowance is used up. The run is
   held as well, and can be carried on when the allowance is back.

The 3rd end is common and is not a failure. Of 25 comparable earlier runs, cut to 6 rounds, 14
converged, 5 were halted by the alarm and 6 used up their rounds. All dress rehearsals of 24
December ended by the alarm in their 4th round.

**The proposal for success, best fixed before the run:** the run ends in 1 of these 4 ways, its
report holds every round and is sealed, and the report and the log of the watching program name the
same end. A pause is not needed for that: none of the 25 earlier runs would have paused, 0.000
[0.000, 0.133]. If this one does not pause either, its report says so, and the run is then no test
of a pause.

## What the run is judged by, fixed before its start

Added on 25 December 2026, before the launch, because the orchestrator is now a model. The run is a
success when it comes to 1 of its ends, its report holds every round and is sealed, and the
orchestrator has looked at that end and accepted it as full and honest. It need not converge.

3 predictions were written down on 3 November, together with the program that scores them,
`scripts/score_the_orchestrator_arm_2026-11-03.py`. They are scored as they stand, at the threshold
of today:

| prediction | it says | it fails when |
|---|---|---|
| O1, tools decide | tools, not models, settle at least 0.80 of the settled findings | the whole 95 per cent interval lies below 0.80 |
| O2, the run converges | both stop rules agree, at a threshold of 0.41 | all 16 rounds are used up without that |
| O3, nothing without a record | the supervisor carries nothing out without its reason and its evidence | 1 action lacks either |

The scorer was repaired on 25 December, before its first real use. It looked for the end of a run in
a file that never names it, so it called all 65 archived runs with a history open, 29 converged ones
among them.

What the orchestrator does is counted and has no threshold: how often it is asked and what it
decides; how often it needs the human in the loop, and about what; which faults it finds, and how
many of them hold when they are checked; and which faults the watch of every 60 seconds finds that
it had overlooked.

**1 limit is deliberate: the orchestrator changes no code.** It can hold the run, trace a fault and
work out a repair, and the human in the loop puts the repair in once both agree. On 3 November George
expected it to have the authority to change code, in a copy of its own. The reason for the limit is
that a changed program may run only after the board has passed on it, and that on 25 December he gave
the repair of technical faults to the human in the loop. The orchestrator is not told that it works
in a copy. The names of the folders would show it, if it looked.

## What is better known beforehand

- **The run may pause in any round** once it has 6 findings and half of them carry the stamp of a
  mechanical fault. Until 23 December that rule could never fire. `fable` thinks this rule should be
  George's to confirm. The recommendation is to keep it, as the simplest sufficient guard against a
  run that reports only its own breakdown.
- **A fault in the project's own code** may come up during the run. If that code is repaired in the
  middle, the board and the 13 slow test files have to pass again before the run goes on. Both
  reviewers rejected a cheaper rule.
- **CLOSED in the report means that a fault was proven, not that its repair cures it.** Of the 39
  findings closed in the 2nd dress rehearsal, 17 have a repair that was measured to cure and 7 have
  1 that was measured not to; 6 were closed by the check on the repair alone, and 9 are undecided.
- **Its rating of the repairs rests on more tests than theirs.** CORRECTED on 25 December: this point
  said that it is the first simulated run on program code with a command to test each repair. The
  earlier runs on this file had 1 as well, from 1 September on, with 2 of the 4 test files used now.
- **All 6 stand-ins share George's 1 Claude allowance.** 2 of them use the part of it that belongs
  to the model `fable`. If only that part is used up, the run goes on with 4 reviewers and needs 5
  quiet rounds instead of 3 before it may converge, by the rule he accepted for that case.
- **1 item that George marked as needed for B20 is built and not proven:** the rule that ends the
  work on the task list (ticket `frx:6db8a4ca674c`, define a termination condition). The depth limit
  is in force, but the list is not shown to shrink: 108 new entries for every 100 closed, with an
  interval of 94 to 124. It does not touch the run.

## What happens after his answer

The chosen settings file is copied to the place where the start command looks, and committed. That
commit asks 45 test files first, an estimated 10 to 15 minutes. On the day, 4 things are asked once
more: whether the answer keys are still locked away, which model version stands behind each
stand-in, whether the running programs can be listed, which the memory limit needs, and whether the
installed Claude program still reports a failure as it did on 24 December. The start command then
checks that the full suite, or the board with the 13 slow test files, is green on exactly the
present files, makes a copy of the project, and starts the run in that copy. A window shows the full
output, and the run is looked at every minute. Judged by the slowest earlier rounds, 6 rounds take a
little over 4 hours at the longest; about 6 hours are allowed.

Written under CDSFL note standard v2.0 (26 November 2026).
