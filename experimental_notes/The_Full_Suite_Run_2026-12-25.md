# The Full Suite Run Of 25 December: What It Found, And What Was Found Just Before It

25 December 2026, 08:55 GMT

This note reports the 1 full suite run that George approved on 23 and again on 24 December 2026, and
the 7 test files that had turned red after the green board and were repaired before that run
started. It continues `experimental_notes/The_Batch_Before_The_Orchestrator_Run_2026-12-24.md`.

## The short answer

The full suite is green: 21,047 tests passed, 0 failed, 62 were skipped and 3 failed as expected, over
all 1016 files and all 85 chunks. The run paused once, at chunk 46, because a test had written into
the project. That was repaired, and the run was carried on. The orchestrator run (B20) can start once
its target is chosen. Nothing was launched, nothing was merged into `main`, and nothing was billed.

## What was run

The full suite is all 1016 test files under `bench/tests`, 21,112 tests as collected before the
start. It is not the board, which is the 370 test files that guard every commit. The suite ran in 85
chunks of 12 files, set to pause at the first red chunk. The step before the run made 13 kinds of
derived files again and asked the 46 written rules first. The
run started at 04:18 GMT, paused at 05:46, went on at 05:52 and ended at 08:29. Chunks 46 to 85 came
first, and then chunks 1 to 45 once more, because a test file had changed since they had passed. The
chunks took 239 minutes together, and the largest used 2,396 MiB of memory.

## 7 test files were red before the run started

The board had passed at 03:02 GMT, 7,149 tests without a failure, and the 13 slow test files at
03:11. Then 140 tickets of repaired findings were closed. A lesson of 24 December says to run every
test that reads what has been changed, so 169 of the 1016 test files were run between the landing
and the suite. 7 were red, 0.041 [0.020, 0.083] (Wilson, 95 per cent). None of them had found a
wrong result in a program; 2 had rightly found a mistake of the assistant. 5 of the 7 stand on the
board, so the next commit would have been refused as well.

| what had happened | files | on the board | what was done |
|---|---|---|---|
| a ticket that holds George's own words had been closed while its entry in the task list is still open | 2 | 2 | the closing was taken back; the ticket is open again |
| the list of his verdicts is made from the tickets and had not been made again | 1 | 1 | it is now the 13th kind of file that is made again before every run |
| a test demanded that the tickets marked for the orchestrator run keep piling up, and they had begun to drain | 1 | 0 | the test counts them a 2nd way instead, and a made-up store holds both directions |
| the raw stream of a real reviewer whose time had run out was read as a simulated run | 1 | 0 | such a stream is left out, but only beside a record that proves a real model answered |
| a made-up permission carried the date of 23 December, and the green board had used it up | 2 | 2 | it now carries a date that no run can follow |

The 1st of these was a mistake of the assistant, which the tests caught. The ticket is his
instruction of 25 November to work on blocking and severe items only (entry B269, his 4 triage
words).

**The last of them would have been the dearest.** The gate on whole runs counts a permission as used
once a green run follows it, and that is right. 2 test files handed it a made-up permission with a
fixed date. After the green board 4 of their cases failed over a gate that was right, and after a
green suite it would have been 19. The 1st green suite would so have turned the next board red.

## What that says

The closing note of the batch predicted that a test about today's state of affairs fails on the day
that state changes. 3 of the 7 files failed for that reason in the same night. What had not been
foreseen is what changed the state: not a new day and not new work, but success. A green board and
140 closed tickets turned them red.

So the state after success has to be tried as well. All 18 test files that name the record of a run,
or the gate that reads it, were run in a copy twice: in the state after a green board with its slow
files, and in the state after a green suite. With the repairs in place nothing is red in either
state that is not also red in that copy without any record. [SPECULATIVE] The same should hold wherever a check reads the
result of an earlier check. It is refuted if the next 3 green runs turn a test red that reads such a
result.

## What now asks for something else

George can refuse each of these.

1. `test_the_on_path_partition_binds_2026-11-29.py` no longer asserts that the tickets marked for
   the orchestrator run are not draining. It said of itself that this line was to be changed when
   they are. It is the 4th test of this batch whose assertion changed; the closing note names the
   other 3.
2. `test_sim_naming_and_integrity_directive.py` leaves out 1 more kind of file, the kept stream of a
   real reviewer. The same stream in a simulated round, or in a round without a record, is still
   checked, and a new test tries all 3.

11 deliberate faults were put into the repaired programs and tests in a copy, 4 of them for the fault
named in the next section, and all 11 were noticed. The list now holds 470.

## What the run itself found

**A test that wrote into the project.** The run paused at chunk 46 of 85. No test had failed, but the
runner compares the project's files before and after each chunk, and `docs/CURRENT_STATE.md` had
been rewritten. The cause: 2 tests make the save gate, `hooks/sv_milestone_gate.py`, refuse, and
since 8 November a refusal also saves the local state. They ran it on the real project. So every
full suite since then had rewritten that page and had put a session summary into George's memory
store, at times 2, and nothing had noticed. The store holds 21 summaries that the gate has written
since 8 November; how many of them came from tests, and how many from real refusals, was not worked
out. They were left alone. The comparison is new; it is part of the batch that landed that night.

The repair is in the test: the gate now runs on a small project of its own, with a stand-in for the
memory store, and the test fails if the real page is touched. The gate itself is unchanged. The page
was put back as it was, and the run was carried on from chunk 46.

No other chunk changed a file of the project, and no test failed.

## What releases the orchestrator run (B20) now

The start check was asked after the run, on the present files, and it allows a start. A green record of
the full suite is enough by itself, as long as no program, test or hook has changed since. The records
of the board and of the 13 slow test files are older than the repairs of that morning and no longer
fit; the suite holds those files too. A change to a note, a ticket, a document or a record does not
end the suite's record. What is missing is the target, which George chooses, and his word to start.

## 1 test is red again, and was left as it is

87 test files that read tickets, notes or records were run once more after the suite had been
recorded. 85 passed. 1 had rightly refused a sentence of the new recovery text, and the sentence was
corrected. The other is `test_suite_record_2026-09-20.py`. It wants the old command of the full suite
in the line that cites the record, and this is the 1st record that names the runner with chunks. The
rule it stands for, that a figure names something a reader can run again, is kept.

Its repair was tried in a copy and stands in the ticket `pf:b9f893f2720a` (the test that knows only
the old command). It was not applied, on purpose: a change to any test ends the record that allows
the orchestrator run to start. It belongs right after that run, or before the next board or full
suite, whichever comes first. The rehearsal of 25 December had missed it, because the made-up record
in the copy carried the old command.

## Smaller points George had raised

- **Never back to the 1st chunk, and no 2nd full pass** (23 December, 08:55). Kept: the run was
  carried on from the chunk it had paused at, and at the end only the chunks that had passed before
  the last repair ran once more. In this run that saved nothing: the 46 chunks of the 1st part ran
  twice, as they would have after a fresh start. Carrying on begins to pay with the 2nd pause.
- **Nothing that could alter the progress of a run** (23 December, 09:36). Kept: while a chunk ran,
  nothing in the project was edited. During the pause 3 tests in 1 file were rewritten; no test was
  added.
- **The top of a message that he could not read** (23 December, 08:03). It said that there were 2
  different sets of 19, 19 failing tests and 19 open tickets, and that a panel had looked at only 1
  of them.
- **The material impact rule in the best-practice text** (13 December). It is named in
  `bench/development_standard.py`, in 2 entries of `docs/GLOSSARY.md` (best-practice gate and
  development standard) and in the project's own CLAUDE.md, in the table of the 4 gates.
- **No board or suite without his word** (10 December). The gate asks for his words in the usual
  forms of the command. It does not see a run that is started through a terminal tab or through the
  Desktop Commander tools.

## 2 corrections

- During the night George was told that 9 test files had been red before the board, and that 5 of
  them fail only in a copy of the project. It was 10: 6 that fail only in a copy, 3 with a cause in
  the project, and 1 that was found later.
- He was told that the made-up permission had no date of its own. It carried the date of 23 December,
  and that is why the green board used it up.

## What this does not show

- That the project holds no further fault. The run shows that these tests pass on these files, on 1
  Mac, and no more.
- 62 tests were skipped. The reasons they give: the case they are for does not exist today, they need
  something that this Mac does not hold (a key that is locked away, an old recorded state), or they
  would use the network. They were not made to run. 5 of them belong to the tests that would judge a
  repair of the immune memory in the orchestrator run; the other 73 of those tests ran and passed.
- That no test writes outside the project. The runner compares the project's files only. The write
  into the memory store was found because the same test had also changed a page.

## Where the evidence is

- The record of the run: `resources/suite_record.json`.
- The deliberate faults: `experimental_notes/data/deliberate_breaks_2026-12-23.json`.
- The step before every run: `scripts/ready_for_a_run_2026-12-23.py`.
- The findings: 6 tickets, 5 closed and 1 open, in `bench/tickets/tickets.jsonl`, filed against B271 and B304 (the tests
  that keep failing, and the files made from other files), with "window-2026-12-25" in their anchor.

Written under CDSFL note standard v2.0 (26 November 2026).
