# THE REVISED PLAN TO THE ORCHESTRATOR RUN, FOR APPROVAL

23 December 2026, 06:44 GMT

## SUMMARY

This is a plan waiting for the founder's approval. None of the work in it has been
started. It covers the work that remains before the orchestrator run, experiment
B20, and it is laid out for a 12 hour window. It stops before that run, because
the founder has said the target of the run must be discussed first.

## THE 2 DIFFERENT SETS OF 19

The founder doubted that 19 items were still blocking the run, and remembered a
free panel being asked to clear them. He was right to doubt it. There are 2
different sets of 19, and a panel has looked at only 1 of them.

The first set is 19 failing tests, from the full suite run of 23 November. The
free panel looked at these on 15 December and both models answered. Their answers
were never tested or applied. These tests are items 24 to 39 on the task list.

The second set is 19 open tickets marked as blocking the run. No panel has looked
at these as a set. Most look finished, but none will be closed until its test has
run.

## WHAT WAS FOUND TO BE HALF DONE

There are 9 unfinished pieces, and 8 of them sit inside items already marked done.
The worst is a commit check that treats a broken file as a missing file and then
skips itself. Both models reported this on 15 December, and it has now been
reproduced. The next is the memory limit, which ignores any program that a test
starts for itself.

The master task list has the same problem. Of its 80 open entries, 71 are marked
built or tested, but were never closed.

## WHAT THE PANEL HAS AND HAS NOT SEEN

The start check had 4 panel rounds between 10 and 12 December, and the fixes from
those rounds were applied. They made the check stricter. No panel was asked
whether a clean board is enough to allow the run. The target of the run was never
put to a panel. Items 18 to 21 have had no panel review at all.

## WHETHER CY IS FULLY MECHANISED

It is not. Checking it found 4 gaps. When a chunk fails, the check allows the
assistant to stop, at exactly the moment a repair is due. The 1 minute watcher
does not start by itself for a board. A board that is killed is recorded as
passed, which happened at least 2 times in December, and the resume tool then
reports that there is nothing to resume. Finally, the record of which chunks
passed is kept in a temporary folder that a restart wipes.

## CHUNKED OR UNBROKEN

The founder is right that it makes no difference whether a board runs in chunks or
in a single unbroken run. The wording in the tools that says otherwise is out of
date. What matters is that every chunk passes on the same final version of the
files. So the chunks are used to find the failures, and 1 last clean pass, also in
chunks, is the commit itself.

## WHETHER BOARD FAILURES REPEAT

They do. Where the record names the test that failed, 33 of 48 refusals came from
the same 9 test files. That is 69 per cent, with a likely range from 55 to 80 per
cent. By their own descriptions, all 9 check records, notes or helper scripts
rather than the experiment's code. Of the 9, 2 have already been moved off the
board. In this plan the other 7 run first. If the pattern holds, that should catch
about 6 in 10 failures near the start of a run, with a likely range from 45 to 74
per cent. Of those 7, 1 takes about 9 minutes, and the other 6 do not appear on
the recorded lists of slow tests.

## THE POWER CUT

It did no lasting damage. The full repository check was clean, and every ticket
and every changed file is intact. The only thing lost was the temporary record of
which chunks had passed.

## THE PLAN, IN ORDER

1. Protect the work. A dated copy is made outside the repository, the recovery
notes are updated, and the findings above are recorded as tickets.

2. Finish the 9 half done pieces, worst first. These are the commit check, the
memory limit, the test file that turns the board red, the test that every live
check is written down, a shorter test command for the orchestrator run, and 4
smaller leftovers.

3. Close the 4 gaps in cy, and prove each repair by making it fail on purpose.

4. Build the new start check, and connect the run to its target file. The target
itself is not chosen here.

5. Repair items 24 to 39, 1 file at a time, testing the models' advice of 15
December before using it. Item 22, no board without the founder's word, comes
last.

6. Run the free panel, 2 rounds, with both models at maximum effort. They are
given the 19 tickets, every new repair, items 18 to 22, and the check the founder
asked for on 13 December, that every item marked done was really applied. Their
answers are tested before any is applied.

7. Run the board, which is the 370 test files listed in the commit check, and is
not the full suite. It is looked at every minute. On a failure the run is paused,
the fault is fixed, that chunk is tested again, and the run resumes from there.
The last clean pass is the commit, which is pushed to the working branch.

8. Run the 13 slow test files that the board leaves out, then close the tickets
whose tests passed.

9. Stop before the orchestrator run. The morning report will be ready, and the
target is then chosen together with the founder.

## TIME

Building stops at hour 5 and the panel starts, whatever is left. Anything
unfinished stays on the list and is not marked done. A panel round has taken about
36 minutes. A clean board has averaged about 2 hours in December, and 2.8 hours at
worst, and the plan needs 2 passes. If both are slow, the work would run about an
hour over the 12. The other times are estimates.

## NEW FINDINGS DURING THE RUN

Anything new is recorded as a ticket marked low, moderate, high or critical. It is
only repaired in this window if it would stop the orchestrator run or make its
results unreadable. The same rule applies to the 71 unclosed entries.

## THE APPROVAL THAT IS NEEDED

1 decision is needed: whether to start this plan. Approving it also settles the
condition for allowing the orchestrator run, which would become a clean board plus
the 13 slow test files, in place of a full suite. That is recommended as the
simplest sufficient condition, because it is what the founder described on 9
December, and the full suite stays a separate decision for him.

Written under CDSFL note standard v2.0 (26 November 2026).
