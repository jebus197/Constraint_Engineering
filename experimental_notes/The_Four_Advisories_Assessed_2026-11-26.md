# The 4 advisories, assessed against the live tree

**Date:** 26 November 2026. Companion to the spoken delivery
`~/Desktop/CDSFL_tts/The_Four_Advisories_Assessed_2026-11-26.txt`,
re-rendered rather than copied.

## WHAT WAS ASKED

The founder asked for the work in the external advisories to be implemented as agreed, with a specific warning attached: that some parts may require modification, or may already have been discounted or disproved, and that care should be taken not to miss this and do something detrimental as a result.

That care is the subject of this record. It stopped 2 builds that were already drafted.

## THE STARTING MEASUREMENT

Before anything was built, a checker was written to ask which advisories the repository actually answers. The answer was 0 of 4, across 26 numbered sections in total. 1 of the 4 had been assessed in substance but never named, so nothing in the record could distinguish an advisory that had been weighed from an advisory that had been missed.

All 4 are now answered and the checker reports 4 of 4. It is wired into the turn hook, where it stays silent while every advisory is answered and prints a line naming the offender when any is not. It was tested in both directions: hiding a single citation made the line appear, and the file was restored byte for byte afterwards.

## 3 OF THE 4 RECOMMENDATIONS NEEDED NOTHING

The first was single-board mutual exclusion, meaning a rule that 2 commit boards may never run at the same time. The task-list entry for that work is marked done and committed, completed on 23 November, which is the day before the advisory that recommends it. Its evidence is a guard that refuses a write while a board runs, and that guard is declared in the commit hook. A lock of just over 7,000 characters and an 8-test guard for it had already been drafted. Both were abandoned.

The advisory's stated mechanism for the collision also did not reproduce. It attributed the problem to a parking interlock, but that function belongs to hooks/cy_monitor_gate.py, the stop gate that refuses while a monitored experiment is still live, rather than to the commit board. The guards covering that gate plant their own state in a temporary directory with environment overrides, so a real board cannot make them fail.

The second was running cheap checks before the expensive board. That was built on 9 November, is declared, and is guarded. The guard records that the commit hook has 9 refusal points, that the cheap ones together are bounded at 27.66 seconds, which is 0.022485 of a refused board, and that this ratio of 44.4749 agrees across 3 separate numerical tools to 0. A tier-1 runner of about 7,700 characters had been drafted for exactly this purpose. It too was abandoned, because it would have been a 10th redundant surface on a mechanism that already works.

The third was handling guards that discover their own subject set at run time, which a path-based selector cannot see. That had already been measured at 68 of 332 guards. Re-measured now it is 71 of 360, which is 0.197222, with a Wilson interval from 0.159409 to 0.241429 and a Clopper-Pearson interval from 0.157368 to 0.242139, the 2 routes agreeing exactly. An earlier version of this paragraph gave 72 of 359 and that denominator was wrong: it came from searching the whole commit hook for guard paths, which also finds guard names quoted inside other comments. The declared population is the guard list assignment alone, which holds exactly 360 paths with no duplicates and no stray entries, verified by executing the shell parse rather than by reading it. The conclusion does not change, which is why the correction is recorded rather than the number quietly swapped.162405 to 0.245050 and a Clopper-Pearson interval from 0.160362 to 0.245771, the 2 routes agreeing exactly. The population grew and the share did not move, so the earlier reading holds.

## WHAT IS GENUINELY OPEN, AND WHY IT CANNOT BE IMPLEMENTED AS RECORDED

The commit hook never executes scripts/which_guards_does_this_commit_risk_2026-11-22.py, the script that picks which guards a given change puts at risk, at all. Not once. The decision about what to do instead was already taken on 24 November and recorded: a bounded set of 6 guards costs 2.59017 minutes and pays for itself at a break-even catch rate of 0.075337 against a catch rate measured at 0.20, a margin of plus 0.124663. Selecting every guard the difference names instead costs 12.255 minutes at a break-even of 0.356449 and does not pay, failing by minus 0.156449. The wider selection's break-even is 4.731394 times the bounded one's. Every one of those figures was re-checked here on exact rational arithmetic, on floating point, and on arbitrary precision, all in agreement.

So the decision exists and the implementation cannot follow it. Neither the cost figure nor the break-even figure appears in any committed script, and which 6 guards the bounded set contains is recorded nowhere at all. That violates the project's own standing rule, named measured-rate-travels-with-its-script, which permits a measured figure to be cited only when the script that produced it is committed alongside it, and it occurs inside the project's own record rather than in the advisory.

A set that is not named cannot be wired, and guessing at 6 guards would be the kind of flattering reconstruction this project has already paid for. So the ladder stays unwired, which is the existing state and costs nothing new, and what is owed is a producer: a script that derives a bounded pre-filter and its break-even from the live duration ledger, so that the figure travels with its script and the set is named by execution rather than by memory.

## A DEFECT IN THE CURRENT BATCH THAT THE BOARD CANNOT CATCH

3 of the 12 guards this batch adds are not declared in the commit hook, which is 0.250000 with a Wilson interval from 0.088942 to 0.532305. One of the 3 is the 26-test guard with 7 of 7 reversions red that is the centrepiece of the batch. A guard the board does not declare is a guard the board never runs, so no board result could ever have revealed this. It is an addition that nothing reaches, which the project's additive standard forbids in exactly those words.

The wider figure, 631 of 990 guards on disk undeclared, is pre-existing and belongs to a different entry. It is named here only so the 2 are not confused.

## A THIRD DEFECT, IN THE LEDGER THE ADVISORY'S OWN FIGURES COME FROM

A commit board killed by hand is recorded as a genuine refusal. The duration ledger already excludes rows under 120 seconds as indeterminate, precisely because a killed board records a short duration and a failure code in a shape identical to a fast refusal. That threshold cannot see a kill during a slow board. The board stopped at 10:34 today recorded 358 seconds and the one stopped at 08:01 recorded 2463 seconds, and both are counted as verdicts the gate never actually reached.

The measured effect on the figure that governs planning is small but real. The determinate refusal rate reads 68 of 131, which is 0.519084, with a Wilson interval from 0.434207 to 0.602874. Removing 1 interrupted row brings it to 67 of 130, which is 0.515385, a shift of 0.003699 agreeing on 2 independent numerical routes. Small, but it is the number every board-cost decision is divided by.

The first predicate tried for separating interruptions from verdicts was refuted by the ledger, and the refutation is the useful part. The proposal was that a refusal naming no specific guard is an interruption. That is false: of 100 refusal rows, 60 carry no guard name, which is 0.600000 with a Wilson interval from 0.502003 to 0.690599, and those include 25 note-lint refusals and 15 desktop-mirror refusals that are entirely genuine, because those families are not guard-specific and legitimately name nothing.

The predicate that survives is scoped to a single family. Within the cheap-guards family, which does name its failing guard whenever it reaches a verdict, a bare family name means the phase was interrupted. That is 2 rows of 42, which is 0.047619, with a Wilson interval from 0.013158 to 0.157899, and both are today's 2 hand-kills. A narrow predicate that holds is worth more than a wide one that misreads 60 genuine refusals as interruptions.

## 2 BUILDS ABANDONED, AND WHY THAT IS THE RESULT RATHER THAN A SETBACK

A lock preventing 2 boards from running at once, and a runner putting cheap checks ahead of the expensive board, were both drafted in full before the record was read. Both already existed. Reading the record rather than the advisory saved 2 redundant mechanisms from landing, each of which would have duplicated working machinery and created a second surface answering a question that already had one. The founder's warning asked for exactly this check, and it is the reason the drafts were discarded instead of committed.

## THE BOARD THEN REFUSED, AND THE CAUSE WAS A REPAIR MADE EARLIER THE SAME DAY

The commit board refused after about 44 minutes on a guard whose time budget had been raised from 300 seconds to 600 seconds a few hours earlier, on the reasoning that 600 leaves 1.92 times headroom over a measured 313.2 seconds. That reasoning was wrong, and the guard's own comment had already recorded the outcome it then repeated: the previous occurrence killed the test runner at 41 per cent, so its summary never printed and 6 unrelated failures went unnamed. This time it died at about 42 per cent with the summary unprinted and the other failures unnamed again.

The real defect was not the budget. 2 guards on the board executed the same producer with a byte-identical command, the first through a shared fixture and the second written inline, and both read only the exit code and the output. Measured standalone today that producer takes 306.47 seconds and exits cleanly. So every board paid for it twice and the second payment bought nothing. A budget sized by a standalone measurement cannot cover a subprocess competing with 2500 other tests on 8 processor cores, and raising it again would be the treadmill an existing entry already names.

The fix reduces the work rather than extending the allowance. The producer now runs once per test session through a single shared fixture that both guards consume. Neither guard contains a subprocess call any more, no assertion changed, and 673 bytes left unreachable were removed after checking that nothing called them.

## A PREDICTION THAT WAS WRONG BEFORE IT WAS RIGHT

The prediction was that running both guard files would take about 306 seconds if the producer ran once and about 613 seconds if it ran twice. It took 982.97 seconds, which is neither. The reason is that one of the guards also computes the same census in process, by a separate route, and that cost was left out of the prediction. That route is legitimate and stays: the subprocess proves the producer works as a script, and the in-process route checks its numbers.

So the total could not settle the question and was not used to. The test runner's own setup plan reports the shared fixture being set up exactly 1 time across both files, with 7 consumers. That is exact, it is direct, and it took seconds rather than the 16 minutes a second full run would have cost. What is removed from every board is 0.147835 of its mean duration, agreeing across 3 independent numerical routes, and the 600 second budget is now paid once instead of twice, so the same number buys twice the headroom. What is not claimed is that the next board is measurably faster. That figure moves with machine load and the next board will say.

## A SECOND GUARD REFUSED FOR COUNTING ROWS IN A STORE THAT ONLY APPENDS

The guard protecting the forward-only fix-request ruling refused, reporting that 88 rows carried the new kind against a limit of 8, and calling that a bulk re-kinding of the historical record. Nothing had been re-kinded. Those 88 rows are 13 distinct tickets at an average of 6.77 appended updates each, because the ticket store only ever appends: every severity, blocking and escalation stamp writes a fresh row carrying the same identifier and the same kind.

All 13 trace to a dated source in the founder's own files. 1 to the file where his annotation says, in his words, that this is his first use of the fix request classification. 8 to the status report of 25 November, 3 to the morning report of 26 November, and 1 to a panel round. So the guard was reading ordinary re-triage as historical rewriting, and its limit of 8 was simply the count on the day it was written. It went red because he had used the marker as he intended.

The predicate now tests the ruling rather than a proxy for it. Forward-only is a statement about where a ticket came from, not about how many there are, so it counts distinct tickets and refuses any that trace to a source older than his first use. It is immune both to the store appending and to him writing more. 5 of 5 constructed cases behave correctly, including the one the old predicate got wrong, and the guard's own reversion harness still catches 5 of 5 with the restored files verified identical by digest.

---

*Written under CDSFL note standard v2.0.*
