# Where The Project Stands At The End Of 2026: B20, The 10 Repairs, And What Comes Next

27 December 2026, 15:57 GMT

This is the discussion George asked for on 27 December at 08:44 GMT, to be given once the batch of the 10 repairs was
committed and pushed. It answers 5 questions. Did the orchestrator run (B20) complete satisfactorily? Did it converge,
which George asked at 15:23 GMT because the first version of this note did not say it? What did it not show? What do the
10 repairs change? And what does the pause mean? The figures come from 2 longer notes, "The Orchestrator Run: What
Happened, And How The Orchestrator Did" of 26 December and "The 10 Repairs Of The Harness" of 27 December, which name
the programs behind them, and from `did_it_converge.py`, which stands beside the programs of the first.

## The answer in short

1. **The orchestrator run (B20) converged, and it completed satisfactorily.** It met everything that had been written
   down as success before it began. Its end is solid for serious faults. For small ones it holds with nothing to spare.
2. **It did not show that the orchestrator would stop a bad run in time.** Nothing broke while it ran, so it never had
   to. For the next run it should watch and propose, and carry nothing out.
3. **The 10 repairs are committed and published** (commit `2ff92359`, on `main` and on `sim/shakedown-2026-09-29`). The
   board and the 13 slow test files are green.
4. **The work rests until the week of 4 January 2027**, as George decided. Everything is committed, published and
   copied, no program is running and nothing costs money.
5. **After the pause STAGE 0 comes first**, the severity rules of the other subject domains, then the paid experiments.

## Did B20 complete satisfactorily

Yes. What would count as success had been written down before the start: the run ends by its own stop rules, its record
is complete and sealed, and the orchestrator accepts that end as full and honest. All of it happened. The run reviewed
the immune memory in 6 rounds and 96 minutes, both stop rules agreed on the end, and it was never paused.

**The orchestrator worked alone.** It had 8 turns and decided 8 times that the run should go on. By what it had read,
7 of these decisions were right, and the last can be argued about. It never needed the person in the loop in order to
go on, and it changed nothing outside its own folder.

**What it says can mostly be trusted.** 169 of its statements were checked: 137 are true, 20 partly true, 11 false, and
1 cannot be checked. None of the 11 changed a decision.

**It found real faults of the harness**, the program that runs the experiments: 17, of which 13 had escaped the
assistant, which watched the same run from outside. That is the strongest sign that the role is worth having.

**The review itself was good.** It reported 20 separate faults in the immune memory, 14 of them real, the 2nd best of 9
runs on this file. 8 of the 21 known real faults were not among them.

## Did B20 converge

Yes. Its sealed record says CONVERGED. After the 6th round both stop rules agreed, as George has required since 8
November 2026, and no limit, alarm or person ended the run. No other archived run has ended in that way so far. The 6th
round is also the earliest at which the 2 rules allow an end.

**For serious faults the end is solid.** The 2 critical findings came in the 1st round, and both describe the same
fault. No critical one was filed after them, and on 27 December 2 readers, blind to each other, found none held back in
the last 18 answers. 1 fault known from earlier runs that no answer names would be critical if a program switched on
the check of the source hash: the memory then throws away the first experiment it stored. No program does.

**For small faults it holds, with nothing to spare.** The instructions of a run tell the reviewers to ignore small
faults, so they had seen a little more than they filed. The same 2 readers looked for that, and a 3rd tried to refute
them. With every real fault counted in that an answer names, the last 3 rounds bring 2, 0 and 2 new ones, and the rule
allows 2 in each. With the debatable points as well the last round brings 4, and the run would have gone on. None of
them touches a result of the project today: those of the last 3 rounds need a damaged memory file or a check that no
program switches on.

**So converged means** that these 6 reviewers had nothing more that they found worth reporting. It does not mean a file
without faults. Of the 21 known real ones 13 were filed, 6 stand in the answers as remarks and 2 nowhere; none of these
8 is critical as the project uses the file today. That the stop rules cannot see such remarks stands as a ticket
(`pf:a51e3edee50a`, faults that are named and not filed).

## What B20 did not show

**Whether the orchestrator would stop a bad run in time.** Its decisions came 8 to 19 minutes after the round they were
about, while the run went on. In a trial afterwards it refused all 4 damaged copies of the run and accepted both
undamaged ones. So it can refuse. But 4 trials are few: an orchestrator that misses every 3rd bad run would still pass
all 4 about 1 time in 5. And whether it would refuse in time, while a run goes on, is open.

**Whether it could repair the harness by itself.** It was only allowed to propose. Of its 9 proposals only 1 holds as
written in every case that was tried, although it had named the cause rightly in 8 and partly in 1. So somebody else has
to check and carry out.

**How it does with reviewers from other companies.** All 6 reviewers were Claude models in the roles of the others.

## What the 10 repairs change

**The gravest fault was in the harness's own reader of the answers.** It had changed or lost part of what the reviewers
wrote. In the 2 paid exam runs of July it caused 53 of the 54 refusals of a repair, and of the verdicts that reviewers
gave on each other's findings since September 360 of 1,180 were never read. A paid experiment before this repair would
have paid for answers that were thrown away in part.

**The end of B20 stands.** Played again on its stored answers with the repairs in place, the run ends at the same round
by both stop rules. It now counts 22 different faults where it had counted 10, and 43 of its repairs cure their fault
instead of 38.

**Old runs are marked, not changed.** 133 old findings count as not proven from now on: 12 rested on the vote of a
model, 121 on a test that could only say yes.

**1 repair is still owed before a paid run.** 57 findings in 16 old answers are read by no version of the program, and
for 12 of these answers nobody was told. It was found after the last round of the free panel, so it is not in this
batch; it goes with STAGE 0 (`pf:6b1cff0b7520`, the 57 findings that no reader sees). It was built on 28 and 29 December.

## What was said wrongly, or too late

- **The batch had grown and George was not told.** He had approved 10 repairs; 45 more were made beside them, through
  the night, before he asked why it took so long. From now on such finds go into the ticket store, as he asked on 27
  December, and he is told when a batch has to grow.
- **STAGE 0 was missing from an earlier list of next steps**, although George had put it before the paid experiments on
  26 November.

## What stays open, and does not stop anything

- **41 smaller faults** from this batch stand in the ticket store. None of them stops a run or makes its result
  unreadable.
- **No test is known to be red.** The 1 outside the board that was, the slowed search for stray keys, is green again
  since the 14 older safety copies were deleted on George's word of 27 December. What only they held was set aside
  first, and the newest 3 copies stay.
- **What the made-up trials cannot show:** no whole experiment with live reviewers has been run with these repairs.

## What the pause until the week of 4 January 2027 means

Nothing is lost by it. The work is committed and published on both branches, and everything outside the project folder
has a copy beside it. The place to pick up is the newest block of `resources/RECOVERY.md`; the command `rs` reads it.

## What comes first afterwards

**Added in the night of 27 to 28 December.** George asked whether the lessons had been folded back into the runners. 3 gaps
were found, and each concerns the paid experiments. What weighs most is repaired. The part inside the main runner waits as a patch
and goes in first, in the same batch as STAGE 0 (`wr:4bf955e22f94`, the runner's part of the lessons). The orchestrator that
is to watch the paid experiments (point 2 below) has no place in a paid run yet and must be built for it first
(`pf:4ae4a642a586`, no orchestrator beside a paid run). 54 rulings are not obeyed by a paid run yet; those that weigh most go in
with that batch, among them the cost meter of 2 September and Fable as the 6th reviewer, of 7 October. The whole story:
`experimental_notes/The_Lessons_Folded_In_2026-12-27.md`.

**Added on 28 December.** The founder said yes to all 6 decisions that this check had raised. They are carried out as far as
they can be without a whole board; what touches the main runner joined the waiting patch, and the 4th is half built. The
account: `experimental_notes/The_6_Decisions_Carried_Out_2026-12-28.md`.

1. **STAGE 0** (`fr:a3882e39c6b1`, the severity measurements of the other domains), together with the remaining work on
   the B-cell stage and the repair for the 57 unread findings. It costs nothing but time.
2. **The paid experiments**, each on George's word, with the orchestrator watching and proposing beside the assistant.

Written under CDSFL note standard v2.0 (26 November 2026).
