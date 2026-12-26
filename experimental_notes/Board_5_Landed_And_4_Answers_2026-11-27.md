# Board 5 landed, and the 4 questions answered from the instruments

27 November 2026, 08:10 GMT.

* This note records the state of the Constraint Engineering project after the
5th commit board of 2026-11-27, and answers 4 questions the founder asked before
resting. Every figure below is taken from a committed script or from an entry's
own recorded status, never from recollection.

## The commit

The 5th commit board finished at 07:45:46 with exit code 0, and the batch landed
as commit `981159f2`: 202 files, 35,772 insertions, 1,233 deletions.

The pre-commit hook reported mid-run that it had refreshed
`experimental_notes/CDSFL_MASTER_TASK_LIST.md` because the file had diverged, and
that it had kept the superseded bytes at a sidecar path. **That sidecar does not
exist**, so the hook's own message names a file it did not leave. The content
itself is intact, and that was checked rather than assumed: the version in the
commit is byte-identical to the working tree at 2,654,387 bytes with 430 entry
markers, and the marker and prose of entry B284, the closing board's 4th refusal,
are both present.

## Question 1: have any of the free panel's fixes been tested or applied?

Yes, in every round, and testing before adoption is the purpose of the rounds.
Each line below is that entry's own recorded status.

* Entry B280, the free panel found 7 defects in the batch: all 7 reproduced by
  execution and fixed, 0 escalations.
* Entry B279, the joint round found a dead switch: found by a free seat,
  reproduced by execution before adoption, fixed, 3 of 3 mutations red.
* Entry B251, a free panel refuted a guard written here: both refutations
  reproduced by execution, 3 repairs made, each tested against both attacks, 1
  residual limit stated inside the test itself.
* Entry B266, a free panel seat refuted the identity fix: reproduced by
  execution, correction adopted and verified.
* Entry B247, the free panel round on batch 16 returned wrong findings: every
  finding tested by independent execution before any was adopted.
* Entry B276, the 4 advisories assessed against the live tree: measured, and 2
  builds were abandoned before they landed.

That last entry is the honest counterweight. Not everything a panel proposes
survives testing, and 2 proposals were dropped rather than built.

## Question 2: the queue said 0, and 1 item was said to be genuinely his

The contradiction the founder spotted was real, and it was a contradiction
between 2 surfaces rather than loose wording. The earlier words, read back from
the session transcript, were *"Nothing is in your queue. `his_queue` is 0"*,
followed 1 sentence later by *"One item is genuinely yours."*

Both statements were true when written. `TicketStore.his_queue()` counts only
OPEN tickets stamped with 1 of the founder's escalation categories, and nothing
had been stamped. The item itself was named in the prose of entry B279, the joint
round's dead switch, under its `still_owed` field. **Naming an item for him and
stamping its ticket are 2 different acts, and only 1 had been done.**

That gap is entry B282, his question found a defect in the instrument, and it is
fixed: `set_escalation` has been called for the 1st time from outside its own
test, and `his_queue()` now returns 1, namely ticket `pf:81f44360ff04`, which is
the dead-switch item of entry B279.

So the straight answer is that **1 ticket is stamped for him**. Separately, **26
task-list entries** ask him something according to
`scripts/how_many_decisions_actually_need_him_2026-11-01.py`, which is the figure
printed into every turn as 26 of 79. A 3rd classifier,
`scripts/whose_move_is_it_on_each_entry_2026-11-02.py`, reports 81 of 84 live
entries as his, and that one is wrong: entry B244, 2 committed classifiers answer
whose move is it differently, measured the disagreement at 17 of 37 entries with
all 17 running in the same direction, exact binomial probability 1.525879e-05
against a fair-coin null, and located the cause at a fallback that treats any
open proposed-fix ticket as a route to him.

**3 instruments, 3 populations, 3 numbers: 1, 26 and 81.** They had been quoted as
though they were 1 number, and that is the actual answer to his question.

### 1 related item is genuinely outstanding for him

The escalation categories number 5, not the 4 the standing goal enumerates,
because 2 of his own messages disagree on the 4th. The standing goal says a
fundamental change in how CDSFL works as a whole; his message of 2026-11-26 says
a negative impact on performance and on core objectives and specification. Those
are not the same predicate, so both readings are kept, as `FUNDAMENTAL` and as
`SPEC_OR_PERFORMANCE`, and nothing either reading would send him is withheld. He
may merge them.

## Question 3: have both panel rounds run, and is there work left to do alone?

The joint round on batches 2 to 10 is entry B215, and its recorded status reads:
round complete, findings verified independently, nothing adopted. **Nothing was
adopted because the 2 seats disagree on the repair**, which is stated in that
entry's own title, and disagreement is preserved as information rather than
smoothed into consensus.

That entry also records a compliance failure worth repeating. Measured by
`scripts/was_the_panel_line_ignored_2026-11-23.py`, which imports the commit
gate's own predicate rather than re-implementing it, **7 of 10 commits had landed
with no useful panel round**, Wilson 95 per cent interval [0.396778, 0.892209],
Clopper-Pearson [0.347547, 0.933260], and the lapse was consecutive at 6 in a
row. The gate printed its panel line every time and it was walked past, because
that line had been built advisory.

There is a great deal of work that needs no decision from him, and this morning
is the evidence: 2 new findings, both measured by execution, neither requiring
him.

## Question 4: what now stands between the project and the orchestrator run?

The orchestrator run is entry B20, and it has not been run. **No distance to it is
quoted here**, because the 2 surfaces that should agree on what blocks it still do
not.

15 open tickets declare `blocks=B20`, naming the orchestrator run, and **0 of
those 15 are stamped for him**.
The task-list side names 2 entries by the predicate recorded in ticket
`pf:b2478645c104`, the task list and the ticket store name different on-path
sets, and names 6 entries by the predicate run this morning. The fact that even
the task-list figure of 2 moves depending on which predicate is used strengthens
that ticket rather than weakening it. The 1st job is a single predicate feeding
both surfaces, and it is already an open ticket marked CRITICAL.

1 further fact about entry B20, the orchestrator run: it carries a ruling dated
2026-11-09 with later additions on 2026-11-21, 2026-11-22 and 2026-11-24, and 3
live asks. So questions were raised against it after its last ruling. The
instrument that reports how many decisions he owes calls this the inverse
failure,
a ruling older than the questions it silences, where repetition is visible but
suppression is not.

## This morning's 2 new findings

### Entry B285: a guard on the commit board rewrites 2 live versioned files

`bench/tests/test_the_new_producers_actually_execute_2026-11-26.py:170`
parametrises over its `REPO_ONLY` list and executes each producer through `_run`
at line 131, which calls `subprocess.run` with `cwd=REPO`, no sandbox and no
temporary directory. One of those producers is
`scripts/render_the_task_list_as_one_line_each_2026-11-26.py`, which has **no
argument parser at all** and writes unconditionally at its lines 161 and 207 to
`experimental_notes/CDSFL_TASK_LIST_ONE_LINE.md` and
`experimental_notes/CDSFL_TASK_LIST_SETTLED_ARCHIVE_<today>.md`.

The board therefore rewrites its own working tree while the commit records the
staged snapshot, and both files are left modified after every board. On commit
`981159f2` the staged archive carried a declared collection figure of 6147
against the 6151 in the working tree.

The archive's filename carries `datetime.date.today()`, so the 1st board of each
calendar day creates a new versioned file of 1.904488 MiB rather than updating
the existing one. Both archive files that exist were added in a single commit,
stamped 2026-11-26 and 2026-11-27, which is 1 per day the guard ran. Over the
last 60 days, 47 distinct calendar days carry a commit, a share of 0.783333 with
Wilson 95 per cent interval [0.663800, 0.868770] and Clopper-Pearson [0.658044,
0.879284], each cross-checked on 2 routes agreeing to better than 1e-9. That
projects to about 89.51 MiB of versioned growth every 60 days, and it is a lower
bound, because a refused board still runs the guard and still creates the file,
and the gate refuses about half the boards it runs.

Proved by execution rather than by reading. Running the single parametrised guard
case took 0.49 s and moved both files' modification times from 07:45:27 to
07:50:41. `scripts/a_guard_rewrites_two_live_files_2026-11-27.py` then confirmed
that the producer run with no arguments exits 0, prints its headline, and mutates
2 tracked files, capturing both files' bytes first and rewriting them in a
`finally` clause rather than with `git checkout --`.

**The fix has 2 halves and neither suffices alone.** Give the producer a `--write`
flag defaulting to off and an `--out-dir` flag, so the guard's existing
no-argument call writes nothing and the write becomes testable into a temporary
directory. Then wire a writing call into the hook's stage 0, where the hook's own
header already states that a writing repair belongs, and where nothing can refuse
a commit. Half 1 alone leaves both files stale for ever; half 2 alone leaves the
guard still writing during the board.

### Entry B286: archiving the settled entries deletes a declaration a live guard reads

Entry B256, archive the settled entries, proposes moving every settled entry out
of the live master task list into a dated archive, and names its own remaining
work as an audit of the 110 to 165 surfaces that resolve paths into that list.
**This is the 1st member of that audit identified by name.**

`bench/tests/test_precommit_gate_cost_2026-09-10.py` reads the commit board's own
declared cost from a machine-readable marker carried by entry 1.1, which declares the cost
of the pre-commit board, through a module-global `TASK_LIST`. That entry is marked `DONE`, so
it is inside the set the archive move would take.

Simulated with the boundaries the project's own parser defines, dropping that
entry's block of 16 lines and 7,516 bytes takes the document from 430 entries to
429 with both neighbours intact, leaves 0 markers in the document, and the guard
raises.

**The guard's message is the worse half of the defect.** It says the declaration
was deleted and instructs the reader to restore it. After an archive move that
diagnosis is false and the instruction is harmful, because re-adding the marker to
the live document would put the figure in 2 places at once, which is precisely
the defect that guard's 6th correction of 2026-09-10 cured after 5 prose
corrections to 1 figure had each been made by a reader who noticed only 1 of its
2 copies. A duplicate already exists, because the dated archive copies settled
entries verbatim including the marker, and the live figure is on a treadmill by
design, so the archived copy goes stale the moment the declared figure moves. It
already has.

## 3 wrong boundaries, and not 1 was caught by reading

The entry B286 measurement took 4 attempts, and the 1st 3 were wrong in 3
different ways.

1. A hand-rolled boundary of title plus marker dropped 2 lines and reported the
   archive move harmless. False: the marker sits 11 lines below the entry's own
   marker, inside its body, which that boundary never reached.
2. A scan forward to the next entry's marker dropped 18 lines and 7,713 bytes and
   reported the move fatal. The right answer by the wrong route, having
   over-dropped the following entry's title. **These 2 disagreed with each other,
   and that disagreement is the only reason either was examined.**
3. A reassignment of the parser's module-global path, followed by a call to
   `parse_entries()` with no argument. That function declares
   `def parse_entries(path: Path = LIST)`, and **a default is evaluated once at
   definition time**, so the reassignment did nothing and the probe silently
   re-parsed the real document. A known-answer check inside the same function
   caught it by reporting that 0 entries had been removed. **The seam was the
   parameter all along.**

`scripts/the_shrink_breaks_the_gate_cost_guard_2026-11-27.py` now asserts that
exactly 1 entry disappears, that it is the named one, and that both neighbours
survive, so a 4th wrong boundary cannot reach the verdict.

## What is uncommitted

6 modified files and 2 new scripts. They are not being committed on their own.
Re-measured on 2026-11-27 from
`scripts/what_the_commit_gate_actually_costs_over_time_2026-11-08.py`, which its
own instruction block requires before any of its figures are quoted: a commit
board now costs a **mean of 2283.086957 s, about 38 minutes**, over 138 recorded
boards, median 2165.0 s, 95 per cent t-interval [2115.409710, 2450.764204], with
33 rows under 120 s excluded as indeterminate because a board killed by hand is
shape-identical to a fast refusal. It **refuses 74 of 138 = 0.536232**, Wilson
[0.453177, 0.617324], Clopper-Pearson [0.449411, 0.621464], each agreeing on 2
routes. That interval contains 0.5, so *more than half* may not be claimed, only
*about half*. The expected number of boards per landed batch is
1/(1 - 0.536232) = 2.1563.

The figures pinned in both `CLAUDE.md` files have therefore drifted again, which
is entry B178, every pinned commit-cost figure is stale. That entry recorded 39
boards moving to 63; the producer now reads 138, so the ledger has grown 75 rows
since 2026-11-13. The cause it names is unchanged, the durations ledger being
unversioned, so the remedy stays with that entry and nothing here edits his
instruction files.

These changes join the next agreed batch, which goes to a free panel before it
lands.

Written under CDSFL note standard v2.0.
