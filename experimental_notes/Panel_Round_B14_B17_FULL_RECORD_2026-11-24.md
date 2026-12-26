# The panel round on batches 14 to 17: the widened ignore rule, the board cost attribution, the splits, the producer cache and the ticket form

Record written 2026-11-24T02:20:27+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

# Panel round on batches 14 to 17: the full record, 2026-11-24

Round identifier `panel_b14_b17_20261124T003645Z`. Free seats only, 2 of 2
responded, round wall 901.5 s. Both seats' complete replies are preserved at
`experimental_notes/evidence/panel_records_2026-11-24/panel_b14_b17_20261124T003645Z/`
and the files they wrote at
`experimental_notes/seat_evidence/panel_b14_b17_20261124T003645Z/`.

This record exists because a seat's finding that reaches no document outside a
sandbox is a finding the project does not have. That failure is on record: a
seat's result once sat in a sandbox for 10 days and appeared nowhere else.

## Why the round was run

The standing instruction is that every agreed batch of work goes to a free
panel before its fixes are adopted, and that whatever the panel proposes is
TESTED rather than taken. Measured by
`scripts/was_this_batch_reviewed_2026-11-22.py` before dispatch: 0 complete
rounds since batch 13's board began. Batch 14 had landed with 1 of its 3 items
panel-derived and 2 reviewed by nobody.

## The brief was refused first, and the refusal was correct

`bench/confer_maths_panel_2026-09-05.py` validates a brief before spending any
seat time. It refused this one for failing a required check: the brief did not
require a seat to write its fix INTO the sandbox repository tree at its real
path. A fix described in prose is destroyed when the sandbox is torn down, and
rounds 5 and 6 of 2026-09-10 returned 0 source files for exactly that reason
while both seats reported writing and running working code.

The clause was added and the validator re-run in process, returning 0 problems,
before any seat was dispatched. Both seats then delivered working files: 4 from
the seat designated `cc2` and 2 from the seat designated `fable`.

## What the seats were asked

6 questions. Whether a widened repository ignore rule hides anything it should
not; whether a new producer reproduces every figure 2 new task-list entries
quote; whether splitting 13 buried decisions into their own entries is the right
repair; whether a producer cache is the right fix for a growing commit board and
whether it pays; whether anything in the batch should not land; and what the
correct ticket form is for a split entry.

## The 5 findings that reproduced

Each was re-derived independently in the repository before it was adopted. A
panel's figure is a claim about evidence until it has been re-run.

**The dated-producer count is 161, not 160.** Both seats reported it. Executing
`guard_classes` from `scripts/what_the_boards_own_table_says_2026-11-23.py`
against the real 332 board guards returns `dated: 161`. 1 seat identified the cause: the producer registered ITSELF into the set it counts, after the figure
of 160 was taken. 2 of the 161 names do not exist under `scripts/`.

**The board's cost attribution was low by a factor of 2.9981.** The function
`durations()` selects producer rows with a local, NAME-based regular expression
matching 3 spellings, while the same module already carries a CONTENT
instrument in its `INVOKES` and `DATED` patterns. Re-derived against the live
board log of 2026-11-24T00:28:34Z using the producer's own reader: the name
route claims 7 of 25 keys and 310.17 s, a whole-board floor of 0.095438, while
the content route claims 25 of 25 keys and 929.92 s, a floor of 0.286134. The
ratio is 2.9981, where the seat predicted 2.998. The name route misses 18 keys
worth 619.75 s.

That figure was then falsified rather than accepted. The content route's
criterion is that a test file both shells out and names a dated producer, which
is evidence and not proof. The 4 costliest missed rows were read at the call
site: each carries subprocess invocations within 6 lines of a named dated
producer, so each genuinely executes one. Entry B218 was corrected before it
landed, because an entry that understates its own case by a factor of 3 argues
against itself.

**A producer could not run in the environment built to review it.** `_is_root`
required a `.git` directory. A panel sandbox is a staged copy with no `.git`, so
the producer exited with "cannot locate the repository root by marker" in
exactly the place whose purpose is re-deriving its figures, and the docstring's
own stated reason for a working-directory fallback was defeated by that
conjunct. Replaced by a 3rd DIRECTORY marker rather than dropped to 2, so the
marker is no weaker, and verified in 3 directions: it resolves the real
repository, it accepts a directory holding `bench`, `hooks` and `scripts` with
no `.git`, and it refuses both an incomplete directory and an empty one.

**The ticket identity function collides across 2 namespaces.** `tid_of` hashes
the kind and the selected reference with no tag recording WHICH field supplied
it, so an anchor and a task reference carrying the same string produce the same
identity. Reproduced to the digit: `anchor='N1'` and `task_ref='N1'` both give
`79c4c133a05e`, while `task_ref='task:N1'` gives `8bca49e6bd57`. The seat's
further claims also reproduced: where a reference exists it is the whole
identity, so `task_ref='task:B17'` gives `412d22eb109a` whether the text is
identical or completely different.

The seat's REMEDY was then measured and declined for this batch. It advised a
`task:` prefix on new tickets. The live store's convention is a bare code, and
all 3604 existing tickets follow it. Measured: 3 strings are used as both an
anchor and a task reference, and 0 ticket identities are reachable from 2
different origins, so the collision has not yet produced a duplicate identity.
Neither `B218` nor `B219` is used as either, so the 2 new tickets were raised
under the bare convention and the defect was recorded separately. 1 attribution in the seat's reply did not reproduce: the line it cited as emitting
a prefixed reference builds a module label, not an identity.

**A linear trend beats every trailing window on board cost.** Both seats
converged on it and both sets of figures reproduced exactly. Holding out the
final 10 boards and scoring each estimator against them: linear trend mean
absolute error 121.4 s, last-10 window 280.2 s, last-20 window 355.7 s,
lifetime mean 1054.1 s. The trend beats the best window by a factor of 2.31.
Slope 17.366474 s per run, agreeing to 0.00e+00 between scipy and statsmodels,
Theil-Sen 16.319091 with interval 15.000000 to 17.903226, ordinary least squares
p = 1.584149e-30, Kendall p = 2.522752e-33. Next-board forecast 3108.0 s.

## The 1 hold that was adopted

1 seat refused the closure of entry B197, the task list's branching point
estimate, and gave a condition that would withdraw its objection. The objection:
B197's ask is LIVE on the surface the founder reads, so closing it on the
reverted measurement alone would discharge the measurement half while the ruling
half stayed live, manufacturing a further instance of the 2-concerns-1-identity
class this very batch exists to split.

Tested by executing `derived()` in
`scripts/do_the_two_decision_surfaces_agree_2026-11-01.py`: it returned 8
decisions and B197 was among them, carrying the question of whether the
branching ratio reaching 1 as a point estimate changes a ruling of 2026-11-08.
The seat was right.

The repair was to state the disposition rather than leave it silent. The ask's
PREMISE is false, because the ratio no longer reaches 1 at R = 0.940439, so the
question has no subject and is neither answered nor outstanding. The entry was
closed through `scripts/close_an_entry_2026-11-02.py` rather than by editing its
marker, because that route also disposes of the decision row. `derived()` now
returns 7 and B197 is not among them.

## The 1 refutation that was tested and set aside

Both seats refuted the widening of 3 repository ignore rules, and both named the
same file: a 777-byte seat-written fixture under a harvest subtree whose name
matches a negation pattern, so it was visible under the old rules and matched by
the new one. The facts are correct, and `.gitignore:72` does match it.

It does not bite, and 1 seat named the exact condition that settles it: the
file is TRACKED in the repository's committed history, and an ignore rule never
untracks a tracked file. Verified with the real tool rather than a
reimplementation, which neither seat could run because neither sandbox had a
`.git` directory.

The wider concern was tested separately and is already answered by an existing
mechanism. Seat-written files are copied OUTSIDE the harvest subtree by the
round's own preservation step, into `experimental_notes/seat_evidence/`, and
those copies were verified visible under the widened rule. So the class both
seats worried about cannot be lost.

A separate finding from the same question stands and was confirmed: the ignore
rule for 1 harvest kind matches 0 directories, against 17 and 92 for its 2
siblings. A rule that reaches nothing is an addition nothing reaches, and it is
recorded rather than removed, because removing a defensive rule needs a
measurement that something better covers it.

## What the seats delivered and what was not adopted

Both seats independently wrote a guard with the same file name, concerning the
ticket form for a split entry, and both reported it green. 1 seat additionally delivered a producer cache implementation, a guard asserting that such a cache
must key on its inputs and not only on its own bytes, and a cost producer.

None of the cache work was adopted in this batch, and the reason is a standing
one: a change to what a commit board runs is its own batch with its own
measurement. What WAS adopted from it is the refutation. The cache key first
proposed in entry B218 was the hash of a producer's own bytes. Both seats
refuted it by execution, because most producers are measurements OF the
repository tree, so their correct answer changes while their bytes do not. The
2 seats measured the affected share at 138 of 159 and at 116 of 159,
disagreeing on the count and agreeing on the direction, and that disagreement is
preserved here rather than smoothed. The named counterexample is the board's
slowest single row at 97.83 s, whose output depends on the whole test tree.

The arithmetic was never the obstacle. A mandatory pre-check pays when its catch
rate exceeds its cost divided by the cost it avoids, and the seats measured that
break-even at 8.74e-05 and 6.41e-07. The key, not the price, was the defect.

## 2 defects of the orchestrator's own, found by instruments

**A marker flip is not a close.** 4 entries had their task-list markers changed
directly to DONE by a hand-written applier. That orphaned their authored detail
rows, the report generator refused, and the proper closing tool then REFUSED to
act on an already-DONE entry, so the markers had to be restored from committed
history and the entries re-closed through the tool. The tool exists precisely
because an entry has 3 surfaces that must move together.

**A decision heading carrying no entry code is invisible as a code.** Entry
B219's authored title was written as a shouted headline rather than in the
file's own convention, which is the code followed by a lowercase sentence. The
generated report rendered it without its code, and the comparison tool parsed
its identifier as the single letter "A", taken from the first word of the
heading. Both were repaired and the heading now carries B219.

## The bounded pre-board ladder, measured again

13 guards selected for what this batch actually touched, run before the board:
11 failures in 81.04 s, every one repaired before the board was started. Batch
14's own board had spent 3249.95 s to report 1 failure out of 5567 passed. The wall-clock ratio is 40.1030 to 1, for 11 defects found against 1, and that is the ladder's whole argument.

The commit hook then reported the pre-board evidence as STALE, and it was right:
edits were made after the ladder ran, so the snapshot described bytes that were
no longer staged. The lesson is that a pre-board ladder is itself a derived
artefact and must be the LAST thing before the board, with no edit between.

## Figures quoted here, with their producers

Board cost and refusal rate:
`scripts/what_the_commit_gate_actually_costs_over_time_2026-11-08.py`. Board
guard classes and the durations attribution:
`scripts/what_the_boards_own_table_says_2026-11-23.py`. The decisions census:
`scripts/the_decisions_closed_on_both_nets_2026-11-23.py`, guarded by
`bench/tests/test_the_both_nets_census_decides_2026-11-23.py` at 24 tests and
exercised by `scripts/the_both_nets_census_mutations_2026-11-23.py`, which
returns 6 of 6 reversions red with a green baseline and restores its subject
byte-identically. Memory index headroom and its eviction rule:
`scripts/the_index_can_never_stop_filling_2026-11-21.py`.

The last full-suite measurement, cited and not re-run: 18,385 passed and 18
failed at commit `7e1cbb0b` on 2026-11-23, which is 18 of 18,403 decided =
0.000978, Wilson interval 0.000619 to 0.001546, Clopper-Pearson 0.000580 to
0.001545, over 11273.03 s = 3.1314 h. The commit gate's board is a different
instrument: 5567 of 18,454 collected = 0.301669, Wilson 0.295089 to 0.308332,
so about 30 per cent of the suite, and a figure from one may not be quoted of
the other.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# PANEL BRIEF — batches 14, 15 and 16, 2026-11-23

**FREE SEATS ONLY.** `PANEL_ONLY` is unset deliberately; paid dispatch needs his
express authorisation and a committed ledger entry, and neither exists.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `scripts/was_this_batch_reviewed_2026-11-22.py` | `82d12af5b65bfd59` | 6690 | 2026-11-22T01:29:39+00:00 |
| `scripts/what_the_boards_own_table_says_2026-11-23.py` | `07a8c26c0275dbc6` | 10433 | 2026-11-23T23:18:39+00:00 |
| `scripts/close_an_entry_2026-11-02.py` | `1375be10404cecd9` | 15248 | 2026-11-12T03:03:51+00:00 |
| `.cdsfl_tmp/precommit_durations.jsonl` | `416746c54af88e7c` | 15129 | 2026-11-24T00:28:34+00:00 |
| `bench/tests/test_the_spoken_copy_is_not_older_than_its_record_2026-11-13.py` | `84c44c8221a88fe0` | 8314 | 2026-11-14T12:52:24+00:00 |

## Why this round exists, stated against my own record

His standing instruction is that every batch goes to a free panel before its
fixes are adopted. Measured by `scripts/was_this_batch_reviewed_2026-11-22.py`:
**0 complete rounds** since batch 13's board started. Batch 14 landed with 1 of
its 3 items panel-derived -- the durations retention, which both free seats
proposed in `panel_joint_b12_boardpolicy_20261123T201748Z` -- and 2 items
reviewed by nobody. Entry B215 measured this lapse at **7 of 10 commits, 6
consecutively**, and named the cause: the detector is fail-open and I walked
past its line. This round covers the 2 unreviewed items AND batches 15 and 16
before either lands.

## USE THE HARNESS. Answer by RUNNING things.

Every figure below names the instrument that produced it. Re-derive rather than
accept. Where a figure is wrong, say so with the command that shows it.

## Q1. The harvest ignore rule was widened. Does `files/**` hide anything it should not?

`.gitignore` had `bench/logs/*/<kind>_harvest/**/files/bench/logs/**` for 3
harvest kinds. That reaches only harvest copies of files already under
`bench/logs/`, while the 3 negations above it -- `!bench/logs/**/*report*.json`,
`!bench/logs/**/runner_state.json`, `!bench/logs/**/*.PROVENANCE.jsonl` --
match at ANY depth. So a harvest copy of any repo file whose name matches
escaped: `.../files/experimental_notes/data/morning_report_decisions.json` did.
Widened to `files/**`.

**Verified in a throwaway repository:** the 2 leaks vanish and the 3 canonical
artefacts 1 level up stay visible. A seat-written script at
`.../files/scripts/seat_falsifier_2026-11-23.py` was invisible under BOTH rule
sets, so the 2026-09-30 comment's concern -- that a harvest copy of a tracked
artefact is a duplicate while a seat-written script is not -- is untouched.
24 already-tracked harvest paths stay tracked, because `.gitignore` never
untracks the index.

**question** Does the widening hide a harvest artefact that is NOT a duplicate
of something tracked at its canonical path? **what would refute me** Name 1
file under a harvest `files/` subtree that exists nowhere else in the repository
and that the widened rule now ignores.

## Q2. A new producer claims to reproduce every figure 2 new entries quote. Does it?

`scripts/what_the_boards_own_table_says_2026-11-23.py`. It takes board
membership from `which_guards_does_this_commit_risk_2026-11-22.py:board_guards`
and durations rows from
`which_tests_outlive_the_global_timeout_2026-10-18.py:read_durations`, both
imported rather than reimplemented. It reports: 68 of 332 board guards derive
their subject set at runtime, 0.204819, Wilson [0.164902, 0.251489]; 12 of 332
also read an experiment location; 19 of 332 reference the Desktop with 8 walking
a directory; 18 of 18 producer-named board guards invoke a script; 160 distinct
dated producers named between them; and from a captured board log, 8 of 25
durations rows are producer executions totalling 385.68 s = 0.405454 of the rows
read and at least 0.120281 of a 3206.49 s board.

**question** Is any of those figures wrong, and is the LOWER-bound labelling
honest? **what would refute me** Show a board guard whose population is derived at run time and which the
scan misses, or a durations row it misattributes, or an arithmetic error.

## Q3. 8 decisions sit in DONE entries and reach 0 of his surfaces. Is splitting them right?

Measured: 48 of 291 DONE entries carry a `NEEDS HIS RULING` marker, 0.164948,
Wilson [0.126727, 0.211901]. Narrowing to those with no resolution after the
last ask gave 11; READING all 11 gives **8 confirmed live** -- B17, B44, B57,
B141, B182, B185, B194, B204 -- 2 resolved, 1 built with a stale ask, 1 partly
resolved elsewhere. Executing
`do_the_two_decision_surfaces_agree_2026-11-01.py:derived()` returns 8
identifiers and NONE of those 8 is among them. So his real decision queue is 16
while every surface reports 8.

**3 PREDICATES WERE DEFEATED BEFORE I READ**, and 1 of them matched its own
pattern: *"NEEDS HIS RULING"* CONTAINS *"HIS RULING"*. The 3rd predicate was
still right on 5 of 6, erring only on B202, which restates its own ask after
its ruling so the "last ask" anchor is meaningless there.

**my proposal** Split each of the 8 into its own OPEN entry, as B94 was split
from B91, with an amendment on each original naming its split. NOT a re-open,
because each build is complete. NOT 1 entry naming all 8, because the decisions
surface renders per entry. NOT widening `derived()` to read DONE entries,
because that puts all 48 markers in front of him with 36 already answered.

**question** Is there a repair I have not considered that makes these reachable
without either re-opening finished builds or flooding his queue?
**what would refute me** Show a surface that already reports a DONE entry's live
ask where he would read it.

## Q4. The board's cost grows with every measurement. Is the cache the right fix, and does it pay?

Entry B218. 18 of 18 producer-named board guards invoke a producer as a
subprocess; they name 160 dated producers; 8 of the 25 slowest board tests are
producer executions at 385.68 s. Confirmed on 2 further routes: those 18 files cluster LATE in the board's collection order, mean normalised position 0.708795
against 0.5 for uniform, Mann-Whitney p = 1.468508e-03 and KS p = 2.941795e-03;
and the board's tail runs 4.134x slower per percent than its first 60 per cent.

This is structural, not a defect: `measured-rate-travels-with-its-script`
requires a producer per figure and `test_an_unreached_producer_set_cannot_grow`
refuses an unreached one, so every new measurement adds a producer execution.

**my proposed fix shape, NOT built** Cache a producer's execution against the
sha256 of its own bytes: unchanged since its last green board means not re-run,
changed means always re-run, 0 producers removed.

**question** A cache is a MANDATORY PRE-CHECK paid on every attempt. State its
break-even catch rate `q* = L/B` and whether it pays. Then say what the cache
gets WRONG -- a producer whose bytes are unchanged but whose INPUTS moved.
**what would refute me** Show that the hash cost is not negligible against
385.68 s, or name a producer whose output depends on state its own bytes do not
capture.

## Q5. Anything in batches 15 or 16 that should not land?

Batch 15: amendments closing B197 (R = 0.940439, the guard's `R < 1.0` predicate
now passes), B216 (68 of 332), B172 (built and enforced, guard on the board),
B179 (its falsifier now run on 3 arms, the 2 substantive arms disagreeing),
plus amendments refreshing B178's figures as FLOORS and narrowing B170 to 7
unpushed commits, plus an amendment to B215 recording that the `cy` counter
climbing 1 to 18 was NOT evidence because a 60-poll probe found 0 key changes.
2 new entries, B218 and B219. B206 closed through
`scripts/close_an_entry_2026-11-02.py` so its 5 derived artefacts re-derive.

**question** Is any of those closures unjustified on the evidence given?
**what would refute me** Name 1 entry I am closing whose stated condition still
holds.

## Q6. The 8 decisions are closed on BOTH nets. What is the right ticket form for a split?

Measured, reading the append-only store in APPEND order so the LAST row per tid
is its state: all 8 entries carry tickets -- 8 of 8, Wilson [0.675592,
1.000000] -- and **every one of those tickets is terminal**: CLOSED or MERGED,
0 non-terminal, Wilson [0.000000, 0.324408].

  B17 pf:d3e10595=MERGED pf:ad5258e7=CLOSED | B44 wr:2282755f=MERGED
  pf:4ec81034=CLOSED | B57 pf:913318f3=CLOSED | B141 pf:ffddb18b=CLOSED
  qs:813f49dd=CLOSED | B182 pf:9950e21f=CLOSED | B185 pf:3142ce49=CLOSED
  B194 pf:a3b5ccfe=CLOSED | B204 pf:1845e149=CLOSED

So the entry is DONE and the ticket is CLOSED, and NO mechanism returns these to
him. B141's is a `qs` ticket -- a QUESTION -- closed while its question is live,
which inverts the facility his `qs` ruling exists to provide.

ROOT CAUSE, AND MY FIRST ANSWER WAS WRONG. I claimed the closes recorded a
BUILD rather than a RULING. Measured over every verification on every terminal
close attached to the 8: only **5 of 11**, 0.454545, Wilson [0.212713,
0.719908]. Each close is CORRECT about the concern its own resolution names -- B141's resolution
discharges its DESCRIPTOR half truthfully, B182's says the noun side *"was
widened on his ruling"*. **The actual defect is an entry carrying 2 SEPARABLE
CONCERNS under 1 identity**: discharging the built half closes the record of
both, because the unanswered half has no identity to stay open on.

**question** When a split entry is created for a live ask whose original ticket
is CLOSED, what is the correct ticket form? The store is append-only, so the
candidates are (a) a new row re-opening the EXISTING tid, (b) a new tid citing
the closed one as provenance, or (c) something else. Getting it wrong yields
either a duplicate pair -- this project measured 95 of those -- or a provenance
chain a reader cannot follow.

**what would refute my framing** Show that a closed ticket on a live question is
already surfaced somewhere he reads, or that `tid_of` makes (a) and (b)
equivalent so the choice does not matter.

**A SEPARATE QUESTION IS HIS, NOT YOURS, and is named only so you do not answer
it:** whether the CONVENTION should be that an entry carrying 2 separable
concerns is SPLIT when the first is discharged rather than closed. A GATE
refusing build-only closes was my first proposal and the measurement REFUTES it
-- it would refuse 6 of these 11 closes which were correct. Advise on the ticket form of Q6 if you wish; do not rule
on whether a build-only verification may close an entry carrying a live ask.

## ADDENDUM, 2026-11-24 00:36 GMT. 4 facts landed AFTER this brief was drafted.

Read this before answering Q4 and Q5. Nothing above is withdrawn; these are
further observations, and 1 of them is a SECOND observation of a quantity Q2
already quotes rather than a correction of it.

**A1. The durations retention block now has a LIVE pass, which it did not have
when Q4 was written.** It had been exercised only by 3 synthetic boards carrying
`guards=2`. Batch 14's board ran the real 332 and the block fired:
`.cdsfl_tmp/board_durations_20261124T002834Z.log`, 4222 bytes, first line
`# board 20261124T002834Z guards=332 exit=1`. The real reader parses it -- 
`durations(repo, log)` in `scripts/what_the_boards_own_table_says_2026-11-23.py`
returns `rows=25, total_s=929.92, producer_rows=7, producer_s=310.17`. The
hook's own board log at `$TMPDIR/cdsfl_board_24770.log` is gone while leftovers
dated 2026-11-21 and 2026-11-22 remain, so the `rm` below the block still runs
and the block captured the table before deletion. 4 of 4 checks pass.

**What this changes for Q4, and it is NOT a correction.** Q2 quotes 8 of 25 rows
and 385.68 s from an EARLIER captured board. This live board gives 7 of 25 rows,
0.280000, Wilson [0.142839, 0.475766], Clopper-Pearson [0.120717, 0.493877], and
310.17 of 929.92 s = 0.333545 of the time the table accounts for. 2 boards, 2
observations, both in the same direction. **question** Do the 2 boards agree
within sampling error, and does a 25-row table bound the producer share of a
WHOLE board at all, given it reports only the slowest 25 of 5567 tests?

**A2. The commit-cost figures pinned in both CLAUDE.md files are stale on a 3rd
independent route.** From `.cdsfl_tmp/precommit_durations.jsonl`, 145 rows, 116
determinate at the 120 s floor:

| window | n | mean s | 95 per cent t-interval s |
|---|---|---|---|
| all determinate | 116 | 2092.094828 | [1962.501255, 2221.688400] |
| last 20 | 20 | 2915.200000 | [2821.814801, 3008.585199] |
| last 10 | 10 | 3055.300000 | [2930.123647, 3180.476353] |

The last-20 and last-10 intervals are DISJOINT from the all-determinate
interval, so the lifetime mean is not the current cost. numpy and mpmath agree
to 0.000e+00 on every mean and standard deviation. **question** Is a trailing
window the right estimator here, or is the growth better modelled as a trend
whose extrapolation differs from any window mean?

**A3. Batch 14 DID NOT LAND.** Its board failed on exactly 1 guard after
3249.95 s with 5567 passed, 23 skipped, 2 xfailed:
`test_the_spoken_copy_is_not_older_than_its_record_2026-11-13.py`. The cause is
an instance of the class this batch is about -- a derived file left behind a
record that moved. The remedy is the generator the guard itself names, and it is
index-neutral because both generated reports are gitignored.

**A4. Batches 14 and 15 now go to 1 board, not 2.** The reason is A2: a saved
board is 50.92 min, interval [48.84, 53.01], of an 8-core 8-GiB machine that is
a fixed resource under a standing ruling. So Q5 is asking about content that
will land in the SAME commit as batch 14's infrastructure, and a reason to hold
any batch-15 item back is a reason to hold the whole commit.

## OUTPUT SHAPE

Per question: `verdict`, `reasoning`, `evidence` naming what you ran,
`what_would_refute_me`. Disagreement with me and with the other seat is
INFORMATION and must not be smoothed. If a figure reproduces, say so; if it
does not, give the command.

**DELIVER EACH FIX AS A FILE, AT ITS REAL PATH.** Where an answer proposes a
change -- Q4's producer cache, Q6's ticket form, or any repair reached for in
Q1, Q2, Q3 or Q5 -- write it INTO the sandbox repository tree at its real path,
as a file, and run it there. A fix described in prose is not delivered, and a
fix written to scratch space is destroyed when the sandbox is torn down: rounds
5 and 6 of 2026-09-10 returned 0 source files for exactly that reason while
both seats reported writing and running working code. A test belongs under
`bench/tests/` at the name it would really carry; a producer belongs in
`scripts/` with its date suffix. Name every path written in the `evidence`
field so the round's harvest can find it.

## TERMINATION

Stop when every question has a verdict backed by something you executed.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 93 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel panel_b14_b17_20261124T003645Z) -->

Wolfram confirms the break-even independently. All deliverables green. Writing up.

---

# Panel reply — batches 14/15/16, free seat

All 5 dispatch digests recomputed and **match exactly**. Wolfram was available (local Wolfram Engine) and used as second falsifier on Q4's algebra.

---

## Q1. Does `files/**` hide anything it should not?

**verdict: REFUTED.** The widening hides a harvest artefact that exists nowhere else, and 0 of the newly-hidden files are duplicates.

**reasoning.** Your throwaway-repository check found "2 leaks" because the throwaway repo did not contain the real harvest tree. Against the actual tree — 2235 files under the three `files/` subtrees — last-match-wins over `.gitignore` lines 48–74 changes the status of exactly **26 files**, all matching `*report*.json`. Of those 26: **0 byte-identical duplicates**, 25 same-path-different-bytes, 1 with no counterpart anywhere.

The named refutation you asked for:

```
bench/logs/fingerprint_ladder_review_2026-10-05/sandbox_harvest/cc2/attempt-1/
    files/.scratch/ps/synthetic_run/x_report.json        777 bytes
```

`find . -name 'x_report.json' | wc -l` → **1**. There is no `.scratch/ps/synthetic_run/x_report.json` from repo root and no file of that basename anywhere outside the harvest. It is a seat-authored synthetic claim registry — precisely the category the 2026-09-30 comment says it protects ("a seat-written script is not a duplicate"). Your conclusion that the comment's concern is "untouched" holds for *scripts*; it fails for seat-written *JSON fixtures*, which the negation `!**/*report*.json` was reaching and the widening now hides.

The other 25 are snapshots of `experimental_notes/data/morning_report_decisions.json` across 2026-10-12 → 2026-11-23 carrying **14 distinct sha256**, none equal to the canonical file's. Those are historical states of a mutable ledger, not copies. Whether you want them tracked is your call; calling them duplicates is not available on the measurement.

Separately: `bench/logs/*/worktree_harvest/**` matches **0 files** — no such directory exists anywhere. That rule line is an addition nothing reaches.

**evidence.** `sha256sum` on all 5 stamps; `find . -name 'x_report.json'`; a gitignore last-match-wins reimplementation over lines 48–74 (no `git` in the sandbox) walking all three harvest kinds; per-file sha256 against the stripped canonical path.

**what_would_refute_me.** Show `x_report.json` is reachable at a canonical path I missed, or that `.scratch/` is excluded from "the repository" by a rule I did not read.

---

## Q2. Does the new producer reproduce every figure?

**verdict: the guard-class figures reproduce exactly; the dated-producer count and the durations attribution do not.**

Reproduced, running `guard_classes` on the real 332: runtime **68**, runtime∧experiment-location **12**, Desktop **19**, of those walking a directory **8**, producer-named **18**, invoking a script **18 of 18**. All as quoted.

**Defect 1 — the count is 161, not 160.**

```
dated count: 161      # of which 159 exist in scripts/
not in scripts/: ['a_producer_that_nothing_runs_2099-01-01.py',
                  'his_words_arrive_where_nothing_looks_2026-11-03.py']
```

160 reproduces as neither the regex's 161 nor the on-disk 159.

**Defect 2 — the durations attribution misattributes, and this is the material one.** `durations()`'s `PROD` regex is name-based. On the live board it matches 7 rows / 310.17 s and **misses 208.28 s across 7 further rows that name a producer**, including `TestTheProducerRunsAndReportsBothIntervals` (CamelCase defeats the required underscore) and `test_the_producer_ACTUALLY_RUNS` (case). Switching to the content instrument already present in the same file — `INVOKES`, plus "names a non-test dated producer" — gives:

| route | rows | seconds | floor on whole-board share |
|---|---|---|---|
| name (yours) | 7 of 25 | 310.17 | 0.095438 |
| content | **25 of 25** | **929.92** | **0.286134** — 2.998× yours |

Every row in the top-25 is a producer execution. Your floor is sound in direction but understates by a factor of three, which weakens B218's own case against itself.

**Defect 3 — the lower-bound labelling is honest for one figure and not the other.** `producer_s / board_seconds` is a genuine floor. But you also quote `producer_s / total_s` (0.405454, 0.333545) as a share. That quantity carries two opposing biases — the regex undercounts the numerator, the slowest-25 selection overcounts producers — so it is neither a lower nor an upper bound on anything about the board. It is honest only read as "share of the tabulated rows", which is not a fact about the board.

**Defect 4 — the producer cannot run where it is reviewed.** `_is_root` requires `(c/".git").exists()`. A staged panel sandbox has no `.git`, so the script exits with "cannot locate the repository root by marker" — in exactly the environment whose whole purpose is re-deriving it. The docstring's stated reason for the CWD fallback ("so the script can be tested before it is installed") is defeated by the `.git` conjunct.

**evidence.** `guard_classes` and `durations` imported and executed from the stamped file; `read_durations` imported directly; per-row `INVOKES`/`DATED` scan of all 25 tabulated files.

**what_would_refute_me.** Show that any of the 12 unmatched files does *not* execute a producer — each one I checked carries 1–7 subprocess call sites and names a dated script.

---

## Q3. Is splitting the 8 right?

**verdict: SOUND. Your framing survives; I found no surface you missed.**

**reasoning.** Every decisions surface filters to OPEN, transitively from one chokepoint: `morning_report_build_2026-10-12.py:task_items()` does `continue` on `DONE`/`WITHDRAWN`. The spoken builder, the two-surface comparator, the work-remaining block, the ruled-but-open report, the closability triage, the verdict count and the resume pointer all inherit it. The single tool that admits DONE — `does_a_ruled_entry_still_ask_for_a_ruling_2026-10-17.py` — is gated on a `ruled:` date and is a defect detector, not a surface you read; run clean it reports 0 over 361 entries.

The precedent is confirmed empirically: **B94 appears in both live surfaces, B91 in neither** — and B91's own marker carries no `ruled:` field, so it is invisible even to the near-miss detector. B94's header already states your argument in 2026-11-03 prose.

The repair you may not have considered, offered and then withdrawn by its own measurement: widen `task_items()` to admit DONE entries *that a predicate marks as still asking* — 8, not 48. That is strictly cheaper than 8 splits. I do not recommend it, and the reason is your own evidence: three predicates were defeated and the survivor erred on 1 of 6. A predicate that misfires at ~17% is not fit to gate your queue, and a false negative there is silent. The manual split puts the judgement where the measurement says it has to be. Your rejection of all three alternatives stands.

**evidence.** `do_the_two_decision_surfaces_agree_2026-11-01.py` executed (exit 0, 8 decisions, z3 bijection and SymPy FiniteSet both True); `does_a_ruled_entry_still_ask_for_a_ruling_2026-10-17.py` executed; `grep` over 12 surface scripts for their state filters; B91/B94 membership checked in the generated report and spoken file.

**what_would_refute_me.** A surface outside the repo — a hook-rendered pointer — that reads DONE entries. I checked `work_not_narrate.py`'s `open_items()`; it is OPEN-only.

---

## Q4. Is the cache right, and does it pay?

**verdict: it pays by six orders of magnitude, and the PROPOSED KEY IS REFUTED by execution. I have built the corrected form.**

**The break-even, derived.** With L the mandatory pre-check and B the avoided execution:

E[with] = L + (1−q)B,  E[without] = B ⟹ pays ⟺ L < qB ⟺ **q > q\* = L/B**

Wolfram Language (local Wolfram Engine) independently: `Reduce[L+(1-q)B<B, q, Reals]` → `L > 0 && B > 0 && q > L/B`, and at the measured values `q > 6.4126×10⁻⁷`.

**L and B measured, not assumed.** sha256 over all 159 real producers (1,703,034 bytes) = **3.79 ms**, 23.85 µs each. B = 37.1968 s mean tabulated row. **q\* = 6.41×10⁻⁷.** The hash cost is not merely negligible against 385.68 s — it is ~1.6 million times smaller than a single hit. Arithmetically there is no question.

**But the key is wrong, and here is the named producer you asked for.** `a_rule_excluded_from_blocking_still_blocks_2026-11-08.py` — the board's **slowest row, 97.83 s**. Run under an audit hook it **opens 2259 files, lists 2432 directories, and spawns a subprocess**. Its output is a function of the whole `bench/tests` tree; add one test and its correct answer changes while its bytes do not. The cache's single biggest prize is its single clearest unsoundness. Counted over the corpus: **116 of 159, Wilson [0.655707, 0.792582]**, have output that is not a function of their own bytes (58 walk/glob, 76 shell out; 69 on a git-only narrowing).

And the regime matters: the cache pays across *repeated commit attempts*, and attempt N+1 exists **because the tree changed**. A bytes-only key is wrong exactly where it would earn its keep.

**Fix delivered** — key on the observed input closure, not the script. Input sets are *observed* via `sys.addaudithook`, never hand-declared (a hand-declared list is a second definition of one truth with no comparator). Directory listings count as inputs. An opaque subprocess makes a producer **UNCACHEABLE** — refused rather than stored, because caching one wrongly costs a false green board. 0 producers removed; a miss, a refusal or an absent cache all fall through to normal execution.

**evidence / files written:**
- `bench/dm/_producer_cache.py`
- `bench/tests/test_a_producer_cache_must_key_on_inputs_too_2026-11-24.py` — **8 passed**; mutates a globbed directory and shows `bytes_only_key` unchanged while `lookup` correctly misses
- `scripts/what_a_producer_cache_would_cost_2026-11-24.py` — executed with `--durations-log` and `--trace`

**what_would_refute_me.** Show the audit hook misses an input channel I did not enumerate (`mmap`, a C extension reading directly). That would make my closure key unsound too — though it fails safe toward re-running, not toward staleness.

---

## Q5. Anything in batch 15/16 that should not land?

**verdict: I cannot confirm or refute the closures, and the reason is itself a finding. I name no entry whose condition still holds.**

`test_the_spoken_copy_is_not_older_than_its_record_2026-11-13.py` passes here — **5 passed** — but that green is vacuous. The guard prefers a git commit date and its own line 94 degrades to `mtime` when there is "no git, or git refused". This sandbox has no `.git` and staging reset both files' mtimes to the same instant, so the comparison it makes is between two equal staging timestamps. **This guard is untestable in a panel sandbox by construction**, and I will not report A3's blocker as cleared on the strength of it.

What I can say under A4: if 14 and 15 are one commit, then a reason to amend is a reason to hold the commit — and **B218's own figures are wrong by 3× (Q2, defect 2)**. B218 should land with the content-route attribution, not the name-route one, or it ships a measurement that understates its own case.

**what_would_refute_me.** Run that guard in a tree with `.git` intact and real commit dates; that is the only environment where its verdict means anything.

---

## Q6. Correct ticket form for a split?

**verdict: form (b) — a new tid citing the closed one. The code decides it, and your offered refutation is false in the opposite direction.**

**reasoning.** `tid_of` precedence is `task_ref` → `anchor` → content, and where a reference exists **it is the whole identity**:

```
tid_of('pf', 'identical verbatim', task_ref='task:B17')  -> 412d22eb109a
tid_of('pf', 'identical verbatim', task_ref='task:B220') -> b3ab25db195f    differ
tid_of('pf', 'COMPLETELY different text', task_ref='task:B17') -> 412d22eb109a   text ignored
```

A split entry carries its own code as `task_ref`, so it **necessarily** hashes to a new tid. (a) and (b) are not equivalent; (b) is the only form `propose()` can produce. Reaching (a) requires `reopen()`, which raises `ValueError` unless `by == "founder"` — so no seat or script may legally take it — or a raw `_append`, which would be the 11th unguarded terminal→live overwrite, three of which are self-documented as collateral from a mutation test run against the live store.

**And a new CONFIRMED defect that decides the spelling.** `tid_of` hashes `kind + NUL + selected_reference` with **no tag recording which field supplied it**. Therefore:

```
anchor='N1'        -> 79c4c133a05e
task_ref='N1'      -> 79c4c133a05e     COLLIDE
task_ref='task:N1' -> 8bca49e6bd57
```

That collision reproduces exactly the tid the live store shows going CLOSED → OPEN (empty verification) → CLOSED. So form (b) must carry a **`task:`-prefixed** `task_ref` — which is what `register.py:150` already emits — or it can land on an anchor's key and supersede a settled row. The provenance chain is `source_ref = "pf:<closed tid>"`, using fields that already exist; no duplicate pair, because exactly one of the two shows in `live()`.

I do not rule on whether a build-only verification may close an entry carrying a live ask. That is yours.

Smaller note: `_LEGACY_STATUSES` is documented at line 163 as "what refuses it on a write". Nothing on the write path reads it; the only reads are two membership assertions in `test_his_duplicate_taxonomy_2026-10-24.py`. The comment describes a guard that does not exist.

**evidence / file written:** `bench/tests/test_a_split_entrys_ticket_is_a_new_tid_2026-11-24.py` — **9 passed**, on a temporary store, never the live JSONL.

**what_would_refute_me.** Show a caller that legitimately reaches `reopen()` without being the founder, which would make (a) available.

---

## Addendum

**A1 — figures reproduce exactly** (`rows=25, total_s=929.92, producer_rows=7, producer_s=310.17`). The two boards agree, but near-vacuously: 8/25 vs 7/25 is Fisher p = 1.0 at n=25, which would fail to detect even a large shift. More importantly the quoted Wilson/Clopper-Pearson intervals on 7/25 are **inadmissible here** — the slowest-25 is a complete enumeration of order statistics, not a binomial sample from the board, so there is no sampling uncertainty in 7/25 to interval.

**Does a 25-row table bound the whole-board producer share? Below, usefully; above, not at all.** d₂₅ = 22.13 s, untabulated = 3249.95 − 929.92 = 2320.03 s over 5567 items (mean 0.4167 s). The order-statistic upper bound is producer_s + min(N_p·d₂₅, 2320.03), which saturates at the untabulated cap and gives **1.000** — vacuous. So the honest reading is a floor and nothing else, and by the content route that floor is **0.286**, not 0.095.

**A2 — reproduces to 6 dp** (116 determinate; 2092.094828 [1962.501255, 2221.688400]; 2915.200000; 3055.300000). **A trailing window is the wrong estimator, and it is measured, not argued.** Holding out the final 10 runs:

| estimator | MAE (s) | RMSE (s) |
|---|---|---|
| **linear trend** | **121.4** | **144.7** |
| last-10 window | 280.2 | 325.7 |
| last-20 window | 355.7 | 392.5 |
| lifetime mean | 1054.1 | 1067.1 |

The trend dominates every window by >2×. OLS slope **17.366 s/run**, p = 1.58×10⁻³⁰, r² = 0.687; Kendall p = 2.5×10⁻³³; Theil-Sen 16.319 [15.000, 17.903] — three routes agree on a positive slope. Consequence for **A4**: the last-10 mean 3055.3 s *understates* current cost; the trend-fitted value is ≈3091 s, and the next run ≈3108 s. **A4's conclusion to merge the batches is strengthened a fortiori** — the board is more expensive than the figure you used to justify merging.

---

**Files written, all at real paths, all executed here:**

- `bench/dm/_producer_cache.py`
- `bench/tests/test_a_producer_cache_must_key_on_inputs_too_2026-11-24.py` (8 passed)
- `bench/tests/test_a_split_entrys_ticket_is_a_new_tid_2026-11-24.py` (9 passed)
- `scripts/what_a_producer_cache_would_cost_2026-11-24.py`

Q1 refuted with a named file. Q2 reproduces except a count off by one and a 3× attribution error. Q3 sound. Q4 pays, proposed key refuted by execution, corrected key built and green. Q5 untestable in this sandbox and I say so rather than scoring the green. Q6 answered by the code as form (b), plus a confirmed tid-namespace collision that fixes the spelling.

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 42 recorded tool call(s).

<!-- verbatim-begin: fable (panel panel_b14_b17_20261124T003645Z) -->

All execution complete. Panel answer follows.

---

# Seat verdicts — batches 14/15/16, free panel, 2026-11-24

All 5 artefact stamps reproduce byte-for-byte (`sha256sum`, matched against the brief's table). The staged sandbox carries no `.git`; every claim below that needed history says so.

## Q1 — the widened `files/**` rule

**verdict** REFUTED, narrowly, on your own refutation condition — and the widening should still land.

**reasoning** I enumerated every file under harvest `files/` subtrees (2,235 files; 47 match a negation pattern) and compared each against its canonical path by sha256. Then I ran both rule sets through real `git check-ignore` in a throwaway repository. The refuting file is:

`bench/logs/fingerprint_ladder_review_2026-10-05/sandbox_harvest/cc2/attempt-1/files/.scratch/ps/synthetic_run/x_report.json`

Its canonical path does not exist; it exists nowhere else in the repository. Its name matches `!bench/logs/**/*report*.json`, so under the OLD rules it was **visible** (check-ignore: visible) and under the widened rule it is **IGNORED**. It is a seat-*written* artefact — exactly the class the 2026-09-30 comment says is not a duplicate. Your verified claim covered `seat_falsifier_2026-11-23.py`, which matches no negation; the uncovered case is a seat-written file whose *name happens to match a negation pattern*. Materiality is low (a synthetic-run fixture), and if it is among the 24 already-tracked paths it stays tracked — unverifiable here without `.git`. The 14 harvest copies of `morning_report_decisions.json` that differ from the current canonical bytes are point-in-time snapshots of a then-tracked state, recoverable from history: not refutations.

**evidence** Inline enumeration + sha256 comparison; `git check-ignore -q` under both rule sets in a throwaway repo (OLD visible → NEW IGNORED for the named file; the 3 canonical artefact classes stay visible under both).

**what_would_refute_me** Show `x_report.json` is among the 24 tracked harvest paths (then nothing is hidden), or that `.scratch/**` artefacts are categorically non-evidence by a committed ruling.

## Q2 — the producer's figures

**verdict** SOUND, with one figure stale by self-reference: **161, not 160**, distinct dated producers.

**reasoning** I ran `what_the_boards_own_table_says_2026-11-23.py` (with `_is_root` relaxed in-process only, because the sandbox lacks the `.git` marker the script deliberately requires). 68/332 = 0.204819 Wilson [0.164902, 0.251489] ✓; 12/332 ✓; 19/332 with 8 walking ✓; 18/18 invoking ✓. The dated-producer count prints **161**: the delta is the script registering *itself* at `bench/tests/test_todays_producers_run_2026-11-22.py:71` (guard mtime 2026-11-23T23:18:39 — the same second as the script's own stamp). The producer that produced "160" was then added to the set it counts. Not a defect; the brief's number is pre-registration. Arithmetic: 385.68/3206.49 = 0.120281 ✓ (mpmath); 385.68/0.405454 implies a 951.23 s table, consistent. The Wilson interval re-derives from the closed form in mpmath and from Wolfram Language (local kernel): [0.164902, 0.251489]. Lower-bound labelling is honest: the share-of-board line prints "(LOWER bound: top rows only)" and the LIMITS paragraph restates it. One immaterial note: the line "share of the rows read: 0.405454" is a share of *seconds within* the 25 rows; the row-count share (8/25 = 0.32) sits on the adjacent line. Noted under §8; does not block.

**evidence** Producer executed against `.cdsfl_tmp/board_durations_20261124T002834Z.log`; mpmath closed-form Wilson; `wolframscript` (Wolfram Language attribution); contributor trace of the dated set.

**what_would_refute_me** A board guard deriving its population at runtime without matching `RUNTIME`'s five calls (e.g. via `pathlib.Path.walk` or `scandir`) — I did not sweep for those spellings.

## Q3 — the 8 unreachable decisions

**verdict** SOUND; the split is the right repair; no better one found.

**reasoning** `derived()` executed returns exactly your 8 — B94, B143, B154, B160, B170, B186, B190, B197 — none of the live-DONE 8. The structural cause is `morning_report_build_2026-10-12.py:94-98`: the population is "Every task-list entry not DONE or WITHDRAWN", so a DONE entry's ask is unreachable by construction, not by predicate failure. The split mechanism is *demonstrated, not speculative*: B94 — itself a split from B91 — appears in `derived()` today. Widening `derived()` to DONE is refuted by your own measurement (3 predicates defeated; 8-of-11 required reading); per-entry OPEN splits re-enter the surface's existing population with zero new predicate surface. One addition: each split entry must carry a `spoken_heading` in `morning_report_decisions.json`, or the surfaces script's own doc says it "cannot be checked". The ticket form is Q6's.

**evidence** Executed `do_the_two_decision_surfaces_agree_2026-11-01.py:derived()`; read `morning_report_build_2026-10-12.py:94-98`; Wilson 48/291 = [0.126727, 0.211901] re-derived ✓.

**what_would_refute_me** A surface outside `derived()`/spoken that he reads and that lists DONE asks. I found none; both surfaces join on the same generator.

## Q4 — the producer cache

**verdict** The pre-check is free (**q\* = 8.74×10⁻⁵**) — but the bytes-only key is **unsound for 138 of the 159 present producers**, so as proposed it does not pay: its hits are precisely the attempts on which it is wrong.

**reasoning** Delivered and ran `scripts/does_a_bytes_keyed_cache_pay_2026-11-24.py`: L = 0.027112 s (conservative sha256 over all 159 dated producers present under `scripts/`; 2 of the 161 named are not there), B = 310.17 s (live board's table, real reader), q\* = L/B = 8.74e-05, second-routed through mpmath. So your first refutation condition fails — hash cost is negligible. Your second succeeds, massively: **138/159 = 0.867925, Wilson [0.806524, 0.911966]** of dated producers reach state outside their own bytes. Named counterexamples: `what_the_boards_own_table_says_2026-11-23.py` itself (reads every board guard file and the durations log — its 68/332 moves when `bench/tests/` moves while its bytes do not) and `was_this_batch_reviewed_2026-11-22.py` (invokes git). These producers are measurements *of the tree*; per commit, "bytes unchanged" is the common case while "inputs unchanged" is the rare one, so the cache converts the guard property "the figure still reproduces" into "the figure reproduced once" — functionally a removal, which the additive standard refuses. The simplest *sufficient* variant: key on (producer bytes, tree state). That hits only on a re-run of an unchanged tree — exactly A3's failed-board-retry scenario, worth ~310–386 s per retry — and is sound by construction. Per-producer declared input sets would be 161 declarations nothing enforces: not simplest-sufficient.

**evidence** `scripts/does_a_bytes_keyed_cache_pay_2026-11-24.py` (written, executed; output quoted above).

**what_would_refute_me** Show the EXTERNAL regex over-counts materially — a producer matching it whose reads are all of its own file. The scan is conservative in the safe direction; spot-checks found none.

## Q5 — should anything in batches 15/16 not land?

**verdict** Hold **B197's closure** as drafted. The rest: no contrary evidence.

**reasoning** B197's entry carries `[NEEDS YOUR RULING]` and its ask sits on the decision surface *now* — `derived()` lists it ("WHETHER THE BRANCHING RATIO REACHING 1 AS A POINT ESTIMATE … CHANGES YOUR 2026-11-08 RULING"). Closing it on R = 0.940439 discharges the measurement half while the ruling half is live — manufacturing, in the same commit that proposes splitting the other 8, a **ninth instance of the exact two-concerns-one-identity class this round diagnoses**. The stated condition "NEEDS HIS RULING" still holds, which is your own refutation criterion. Additionally R = 0.940439 is unverifiable here: `scripts/task_list_burndown_2026-09-11.py` refuses without git history and the guard SKIPS (both executed). If R < 1 genuinely moots the ask, close it *with* an explicit lapsed-by-premise disposition of its decision row — not silently. Other items: B172's guard is on the board and green (`test_qc_declares_its_cost_2026-11-13.py` passed targeted); the A3 remedy evidently ran — `test_the_spoken_copy_is_not_older_than_its_record_2026-11-13.py` passes in this staged tree (16/16 across both files); B179's 3-state falsification is recorded in the entry and not re-runnable here (live pids); B170's 7-commit narrowing needs git — unverified, not contradicted; B178 floors and the B215 cy amendment are consistent with their stated instruments.

**evidence** Targeted pytest runs named above; `derived()` output; burndown producer refusal.

**what_would_refute_me** Show B197's decision row is removed or marked lapsed by the same amendment that closes it — then the hold is withdrawn.

## Q6 — ticket form for a split

**verdict** **(b), as a `qs`** — a new tid minted through `propose()` under the split entry's own task reference, citing the closed tid in its verbatim; the closed ticket untouched. Decided by execution, not preference.

**reasoning** Delivered `bench/tests/test_a_split_entrys_ticket_is_a_new_tid_2026-11-24.py` — **4/4 green** against the real `bench/ticket_store.py`: (1) (a) via `propose` is impossible — same kind + task_ref returns `settled-already`, which the store's contract forbids treating as new work; (2) (a) via `reopen` is founder-only — any other caller raises, so (a) is not even in the assistant's candidate set, and REOPENED on the old tid would put the live ask back under an identity whose resolution *truthfully* records the build — recreating the diagnosed defect; (3) your invited refutation fails by computation: `tid_of` digests kind‖task_ref and *excludes the text*, so (a) and (b) are provably inequivalent, and the provenance citation inside the verbatim is identity-stable; (4) no duplicate-pair risk — a new task_ref trips `_distinct` at every absorption tier (`created`, tested), and the store's cross-kind subject filter was built so a settled `pf` cannot declare a new `qs` settled — its own comment calls `qs`-blocked-by-`pf` "his exact pair". Kind is `qs` because every live half is a question for him; B141's closed `qs` is the exhibit for why it must be live. The amendment on each original entry (your proposal) is what routes a future harvester of the old entry to `settled-already` + `_note_alias` instead of a 96th duplicate pair. I do not rule on the split-versus-close convention; that is his.

**evidence** `bench/tests/test_a_split_entrys_ticket_is_a_new_tid_2026-11-24.py`, 4 passed, 0.26 s. Wilson 8/8 [0.675592, 1.0] and 0/8 [0, 0.324408] re-derived ✓.

**what_would_refute_me** A committed ruling that split asks must stay under the original reference — then only founder `reopen()` serves, and the test's case 2 documents the refusal he would have to issue.

## Addendum

**A1** — the two boards **agree**: producer rows 8/25 vs 7/25, Fisher exact p = 1.0; time shares 0.4055 vs 0.3335, same direction. A 25-row table bounds the whole-board producer share **from below only**: whole-board producer seconds ≥ top-25 producer seconds, so share ≥ 310.17/3249.95 = 0.0954. It gives no upper bound — each unlisted producer case is bounded only by the smallest listed row, and with ~160 parametrised cases the unobserved tail is material. Both briefs say "at least": honest.

**A2** — reproduced to 6 dp (all three means and t-intervals; numpy/scipy). The answer to your estimator question is **trend, not window**: OLS over the 116 determinate rows gives slope **17.37 s/attempt**, r = 0.829, p = 1.6×10⁻³⁰; next-attempt forecast 3108 s (full-series) to 3192 s (last-20 trend, slope 26.3 s/attempt — the slope itself is growing). Under a linear trend any trailing-window mean is biased low by slope×(w−1)/2 — ≈165 s for last-20, ≈78 s for last-10. Since B218 establishes the growth is structural (every measurement adds a producer), nonstationarity is the model: A4's 50.92 min is the last-10 *mean*, i.e. a **floor** for the next board, whose trend expectation is ~51.8–53.2 min.

**A3/A4** — the spoken-copy guard is green in this staged tree (executed), consistent with the remedy having run before staging. A4's one-board merge strengthens the Q5 hold: B197's closure now rides with infrastructure he is waiting on, so getting its decision-row disposition right costs a sentence now versus a reopened entry later.

## Files delivered (for harvest)

- `bench/tests/test_a_split_entrys_ticket_is_a_new_tid_2026-11-24.py` — 4 passed, executed in place.
- `scripts/does_a_bytes_keyed_cache_pay_2026-11-24.py` — executed in place against the live board log.

Sandbox scaffolding note: the Q2 producer was run with `_is_root` relaxed *in-process only* (no file edited) because this sandbox has no `.git`; its on-disk marker choice is correct for the real repo and my Q4 producer documents why it uses a three-directory marker instead. Wolfram was used once, as second falsifier, and computed (local Wolfram Engine; result attributed to Wolfram Language).

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/panel_b14_b17_20261124T003645Z/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
