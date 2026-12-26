# Killing a board, and 6 self-matching detectors

30 November 2026, 06:35 GMT

This note records 2 findings from the night of 29 to 30 November 2026 that are
about the session's own instruments rather than about the project's subject. They
are written here, in the repository, because they were found during a batch whose
task-list entries were already closed and verified, and adding further entries
would have restarted the surface-satisfaction cycle that batch had just
completed. A scratchpad file would not survive a reboot.

## FINDING 1. KILLING THE WRAPPER DOES NOT STOP A BOARD, AND 3 RAN AT ONCE

The commit chain is `cdsfl_sv.py`, then `git commit`, then `hooks/pre-commit`,
then pytest. A board was twice reported as PAUSED when it had not been paused at
all, for 3 compounding reasons.

First, `git commit` is REPARENTED TO INIT when its parent dies, and it carries
the pre-commit hook and the board with it. Killing the Python wrapper leaves the
board running.

Second, the pattern used to find the board matched nothing. The board's pytest
runs as `Python -...` with arguments that do not contain the literal string that
was searched for, so the search succeeded, found 0 processes, and read as a clean
kill. A pattern that matches nothing fails silently.

Third, under the Z shell an unquoted command substitution does NOT word-split, so
a kill loop received the single token "35086 35229" and killed neither process.

The measured consequence: 3 boards ran concurrently on an 8-core machine with 8
gibibytes of memory for about 30 minutes. The oldest had 44 minutes elapsed and 9
minutes 29 seconds of processor time at 98.4 per cent of a core. The board that
was meant to be running received about 12.5 per cent of a core, which is 4
minutes 5 seconds of processor time over 32 minutes 44 seconds of wall clock, and
that is why it appeared slow rather than stuck. With the machine to itself it
went straight to 100 per cent.

This is the condition that preceded a display-server watchdog kill on 29 November
2026, 40 seconds unresponsive, after which the founder lost every open
application. The heavy-work budget on this machine is 1 concurrent process.

0 mutations were stranded by any of the kills. The working-tree fingerprint was
identical at 4 checkpoints.

THE CORRECT PROCEDURE, and the operative part is the last step. Walk the actual
descendant tree by process identifier, deepest first; send a termination signal,
wait, then force-kill survivors; and then ASSERT that 0 processes matching the
hook or a pytest invocation remain, comparing the tree fingerprint before and
after. Every failure above was a kill that reported success while the board
lived, so the assertion is the whole mechanism and the kill is incidental.

## FINDING 2. SIX SELF-MATCHING DETECTORS IN ONE NIGHT

A detector that writes out its own pattern matches itself. This happened 6 times
in a single session, which makes it a class rather than an accident.

1. A docstring explaining that a refuted claim must not return QUOTED the refuted
   sentence, so the guard forbidding it fired on the explanation.
2. The replacement sentence then described the refusal pattern in words that the
   pattern itself matched.
3. `~/.claude/hooks/bash_heavy_budget.py`, which refuses a second concurrent
   test run, itself refused a command that only ASKS whether a board is
   running. Its exclusion list forgives `pkill`, `killall` and `kill` and not `pgrep`, while its heavy-command pattern matches the word pytest
   anywhere in a line. The one thing a session must be able to do while a board
   runs is ask whether a board is running.
4. A process scan for the board matched 2 of the session's own tool shells,
   because their command lines quoted the words being searched for. Applied as a
   kill, it would have killed the shell doing the killing.
5. A background watcher waiting for a test run to finish never fired, because its
   exit condition searched the output of `ps` for a string that its own command
   line contained, so it always matched itself.
6. An entry describing which spelled numbers a linting rule still catches WROTE
   those numbers, and the rule caught them.

THE RULE THAT FOLLOWS. A detector's pattern belongs in the detector, and the
subject it guards should NAME the detector rather than restate the pattern. Where
a running program must be matched, test the first argument of its command line
rather than the whole of it.

## WHAT CAUGHT EVERY ONE OF THESE

Not reading. All 6 self-matching detectors, all 3 word-splitting errors and all 5
faulty checks of the night were caught by executing something and comparing the
result against a control. That is consistent with
`scripts/what_caught_my_errors_2026-10-29.py`, which measured 0 of 7 errors
noticed unaided, with a Wilson 95 per cent interval of 0.000000 to 0.354330 and
an exact binomial probability of 0.0078.

Written under CDSFL note standard v2.0 (26 November 2026).
