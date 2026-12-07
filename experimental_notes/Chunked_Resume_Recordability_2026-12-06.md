# A resumed chunked run is recordable, and the fix for it had to be falsified twice

6 December 2026, Europe/London

## Summary

A chunked run of the test suite, or of the pre-commit board, decided whether it
could be recorded by asking the wrong question. It asked whether the invocation
had been narrowed. It should have asked whether coverage was incomplete. The 2
differ exactly when a run is resumed: a resume from chunk 21 was stamped partial
even when chunks 1 to 20 had just finished green, so a single failing chunk cost
a sweep of 169 chunks.

The decision now comes from a coverage ledger holding 1 row per finished chunk. Every chunk that finishes writes
1 row carrying its index, files, outcome counts, elapsed time, whether its
outcome is unknown, and a digest of the source state it ran against. A run is
complete when every chunk of its population has a known outcome at 1 source
state, however many separate processes produced the rows.

**The fix was wrong twice, and both errors were found by trying to break it
rather than by reading it.** That is the part of this worth reading.

## What was wrong originally

`scripts/chunked_suite_2026-11-30.py` computed partiality as
`bool(_ONLY) or START > 1 or bool(_LIMIT) or _unknown or _stopped_at is not
None`. 3 of those 5 terms describe the invocation rather than the
coverage: a chunk selection, a resume offset, and a pause on first failure.

Nothing could have answered the right question. The only state carried between
legs was the *failure* log. A chunk that passed left no trace, so there was no
coverage to stitch.

## Why there is no per-chunk staleness rule

When the source changes between legs, a stitched record describes a tree that
never existed as a whole. The obvious refinement is to re-run only the chunks a
change could affect. It was measured before it was declined.

`scripts/can_a_resumed_suite_be_recorded_2026-12-06.py` parses every test file
with the abstract syntax tree, not a text search, because a name can appear in a
comment without anything calling it. 312 of 1011 test files call `glob`,
`rglob`, `iterdir`, `walk`, `scandir` or `listdir`, so they build their own
subject set at run time and hold no literal path a diff could match. Chunked at
6, **149 of 169 chunks = 0.881657** hold at least 1, Wilson 95 per cent
[0.824278, 0.922071] on 2 routes agreeing to 0.000e+00. A diff-derived rule
could therefore clear only **20 of 169 = 0.118343**. It buys almost nothing and
adds a judgement surface the bounded party controls.

## The first falsification: 2 row selectors disagreed

The ledger is append-only, so 1 chunk may hold several rows at 1 digest — a
chunk that aborted and was re-run clean is the ordinary case, and it is the case
the fix exists to serve. `coverage_gap` selected with a dict comprehension, so
the **last** row won. `stitched_counts` skipped indices already seen, so the
**first** row won.

`scripts/the_two_row_selectors_disagree_2026-12-06.py`: z3 returns **sat** for a
run the gap calls complete whose 2 selectors give different totals, witness
`gap_total 3` against `stitch_total 5`; exhaustive enumeration over the same
bounded domain finds **815 of 1296 = 0.628858** gap-empty states disagreeing,
and the 2 routes agree. The record would have been declared complete with counts
from superseded rows. Not a false green — it undercounts — but a false record,
and `resources/suite_record.json` is read downstream as the size of the suite.
The last row is now authoritative in both readers, because a later row at 1
source state is a re-run and supersedes what it replaces.

## The second falsification: 1 line caused 6 false greens

An isolated adversarial pass ran 5 lenses in contexts that had not seen the
author's reasoning, under this project's own extended-P-pass rule. It returned
43 findings, more than 30 confirmed by execution. **48 tests had passed over the
defective code.**

The dominant root cause was 1 line. `_git()` returned `.stdout.strip()`, and
`git status --porcelain` puts a **space** in the first status column for an
unstaged-only change. So the first line of ` M path` lost its leading space and
`line[3:]` chopped 1 character too many: the path became `ench/tests/...`,
resolved to nothing, and was hashed as ABSENT — its content never read. Measured
on the live tree: **1 of 9** paths mis-derived, and it was the 48-test guard file
for this very mechanism. **7 of 9** porcelain rows carried a leading space,
0.777778, Wilson [0.452589, 0.936775] on 2 agreeing routes, so the blind first
row was the common case, not a corner.

5 further defects rode on the same naive parse: the strip also defeated the
generated-path exclusion for that first path on 5 of 5 prefixes; a staged rename
reported `R  new -> old` and hashed as ABSENT; an untracked directory collapsed
to 1 `?? dir/` row, hiding any number of files inside it; a path containing a
space or a non-ASCII byte was quoted by git and misread; and a failed git call
was swallowed, collapsing the digest to a fixed constant identical on every
machine and every tree, which is fail-open.

The parse is now NUL-separated with untracked directories expanded, renames
contribute both paths, and a git failure raises. 12 of 12 adversarial cases pass
against a real scratch repository.

**What I wrote about the panel's sibling was WRONG, and the free panel refuted
it.** This said the sibling was correct where this was not, because
`batch_source_digest` reads `r.stdout.splitlines()` with no strip and so never
had the strip defect. That much is true; the conclusion was not. Driving both
functions over 1 scratch repository, on **second** changes to each subject — a
path hashed ABSENT gives a content-independent row, so only its second change
exposes the blindness — the panel's digest is blind on **4 of 5** cases: a path
containing a space, the content of a file inside an untracked directory, a
further file added to that directory, and the content of a staged-renamed file.
Only the plain tracked path is visible to it. The FFAFP work-queue bound
inherits that blindness; it is ticketed rather than repaired here, because its
consumers are not traced and widening a digest that gates every panel dispatch
is not this batch's subject. The guard here compared the 2 exclusion *tuples*
and found them equal, never comparing the 2 *derived decisions*. Equal inputs
are not equal decisions.

**Why 48 tests missed it.** The guard's own fixtures monkeypatched `_git` with a
lambda that does **not** strip, and tested exclusion with `'?? '` only — the 1
status prefix with no leading space, and therefore the 1 prefix immune to the
defect. The fixture confirmed its own format assumption. When `source_digest`
stopped calling `_git` at all, 1 double failed loudly and **the other kept
passing while patching a function nothing called**. Both are deleted, not
repaired; what replaces them drives the real code against a real repository.

## The third falsification: the free panel refuted the batch

Both free seats, `cc2` and `fable`, were given the finished work and both
refuted it. No paid seat ran. Every finding below was reproduced independently
before any of it was adopted, because a panel proposal is a hypothesis.

**fable F1, CRITICAL, and the one route the brief asked the seats to find.** The chunked runner decided a
chunk's outcome from its summary line alone. `res["rc"]` was printed on the next
line and read by no decision at all. A test calling `pytest.exit()`, or a SIGINT
to the child, ends the session early: the runner exits 2 while printing a
**green** summary, and every test after that point never runs. Reproduced on an
independent route — a file holding a pass, a `pytest.exit` and an
`assert False` prints `1 passed` at rc 2 — and end to end the chunk recorded
`unknown: false`, the stitch completed, and the recorder derived exit code 0.

**The seat's own fix was incomplete, and that is why a proposal is tested rather
than adopted.** It proposed `rc != 0 and red == 0`. Enumerated over pytest's 6
documented exit codes against red counts 0, 1 and 7, that disagrees with the
truth on **10 of 18** pairs, every one in the under-refusing direction: a session
interrupted *after* a failure has red above 0, so their form calls the outcome
known although the tests after the interrupt never ran. The form adopted — a
known verdict is rc 0 with no reds, or rc 1 with at least 1 red, and nothing
else — disagrees on 0 of 18. It was then checked in the other direction too: an
ordinary red chunk exits 1 with reds, stays a **known** red, still counts toward
coverage, and still records as red with a derived exit code of 1. Trading a
false green for a permanent refusal would have hidden the failure instead of
reporting it.

**fable F2, CRITICAL.** `suite_record.COMMAND` declares `--netguard-strict`, and
the runner launched `pytest -q --no-header` with nothing equivalent, so a
chunked sweep could be green where the suite the record stands for is red. Fixed
by setting `CDSFL_NETGUARD_STRICT=1` in the child's environment — a route
`bench/tests/conftest.py` already reads, checked in that source rather than
taken on the seat's word. Expect some chunks to turn red on the next sweep;
those are reds the monolithic command already reports.

**cc2, CRITICAL.** `bench/logs/` was excluded from the digest wholesale, but
`.gitignore` *negates* the ignore for `*report*.json`, `runner_state.json` and
`*.PROVENANCE.jsonl`, and `test_a_declared_mode_is_reconciled_2026-10-18.py`
rglobs exactly those and asserts on every report it finds. So a panel round
writing a report between 2 legs left the stitch completable while that guard's
population had changed. Reproduced: git reports the file and the digest moves on
neither its creation nor an edit to it. The prefix is gone from the suite's
exclusion list, which costs nothing measurable — git reports 0 dirty paths under
`bench/logs` against 6536 tracked files there, because `.gitignore` already
hides the bulk.

**cc2 declined to deliver that fix, and was right to.** 2 of this work's own
guards pinned the defect: 1 asserted the suite's exclusion list equals the
panel's, the other asserted that an edit under `bench/logs` leaves the digest
unchanged. Changing a test so a fix passes is barred to a seat. Both were
amended, and the parity assertion was the wrong invariant in the first place:
the 2 lists exist for different reasons, so what is asserted now is a
relationship — the suite may see more than the panel, never less.

**What the panel said about the verification itself, and it is the most useful
thing in the round.** 37 of 37 mutations caught with 0 holes was never evidence
of coverage. A mutation harness mutates lines that **exist**, and both critical
findings were absent lines, so no mutation could have reached either. The
harness now holds 46 mutations, 46 caught, 0 holes, 0 unresolved, and that
figure carries the same caveat.

**3 of this work's tests could not detect what they were named for**, found by
both seats. The worst retyped the panel's parse inline instead of importing it,
so a regression in the real sibling would leave it green — the "compared the
tuples, not the decisions" pattern 1 step further along. It now imports and
calls the sibling. The other 2 pin an argument that no longer decides anything
and are ticketed rather than repaired, because a vacuity is not a false green.

## The other confirmed findings, and what was done with each

Fixed in this batch, because each is a false green or false record in the
mechanism that gates the orchestrator run: the digest was sampled only *after*
each chunk, so a chunk straddling an edit read as consistent — it is now sampled
before and after and a straddle marks the outcome unknown; guard inputs outside
the repository could not move the digest at all, which is the 2026-11-23 board
failure verbatim, and the persistent-memory folder is now digested, exactly as
this project's board policy already required; `population_digest` sorted its
input while the chunker slices in the order given, so 2 orderings shared 1
identity while chunk 7 meant different files; its newline delimiter could occur
inside a path, which collides on 24 of 155 legal-path lists; `coverage_gap`
guarded the index range and `stitched_counts` did not, so an out-of-range row
inflated the counts while the gap still reported complete; the complete branch
fell back to the final leg's own counts whenever the stitched read returned
nothing; and the log path was 1 fixed file, so a guard driving the runner
as a subprocess clobbered a live sweep's log.

Recorded and ticketed rather than worked, under the churn bound: the record
loses failure identities on a chunked sweep; `record()` has no positive
requirement of the complete sentinel, which is a live-gate question; gitignored
paths are invisible to the digest; the resume resolver's population filter
disagrees with the runner's; `Timeout` as a substring misclassifies a known-red
chunk as unknown; and stop-on-fail does not pause on a hung or memory-bound
chunk, which is the 1 case it most needs to catch.

## The fourth falsification: the joint round refuted the fix for the third one

The blind round owed a joint round, and the chunked sweep found that debt in 71
seconds by failing a guard that reports it. The joint brief carried each seat's
actual words, so for the first time each saw the other's reasoning.

**Both seats refuted the adopted exit-code fix, independently, by the same
route.** `pytest.exit()` takes a `returncode` argument, so the exit code is
CALLER-CHOSEN and is not pytest's verdict on whether the session completed.
Reproduced on an independent route: a file holding a pass, then
`pytest.exit("stopping", returncode=0)`, then `assert False` exits **0** with
the summary `1 passed` while the failing test never runs — and the adopted
predicate called that a known green.

**The justification given for that fix was a category error, and that is the
part worth keeping.** It was defended with "it disagrees with the truth on 0 of
18 pairs". The figure was true. The domain was exit code against red count —
**the predicate's own inputs** — so a counterexample lying outside those inputs
could not appear in it. An enumeration over a predicate's inputs tests its
consistency and never its sufficiency.

**The replacement is composed, and the composition is measured.**
`scripts/neither_the_exit_code_nor_the_notice_alone_2026-12-06.py` runs 8 real
pytest sessions and takes truth from an independent oracle — a separate
`--collect-only` pass, sharing no input with either predicate. The exit code
alone is wrong on **3 of 8**, every one under-refusing; pytest's own stop notice
alone on **1 of 8**; the 2 together on **0 of 8**. Each part misses what the
other catches: the code misses `returncode=0`, `returncode=1` after a failure,
and `-x` stopping early, while the notice misses a session that collected
nothing. That is the project's composability standard met by measurement rather
than asserted — a composed fix recommended only where it dominates either part
alone on a named property.

**The second seat finding was the same hole in a second place.**
`experimental_notes/seat_evidence/` was excluded from the digest wholesale, but
it is not gitignored, it holds 489 Python files, and
`test_a_foldback_credits_the_origin_not_the_copy_2026-11-02.py` walks them and
asserts on their contents — while a panel round HARVESTS seat files into it. So
a round between 2 legs changed that guard's subject set while the stitch still
accepted the earlier chunks. Reproduced in isolation: the guard's population
went 489 to 490 and the digest moved on neither creation nor a content edit. The
prefix is gone.

**And the first seat had argued for 3 prefixes while only 1 was adopted.** Its
blind reply named `bench/logs/`, `bench/tickets/` and `seat_evidence/` together
from consistency. The one carrying a falsifier was taken and the others were
ticketed; the one the seat could then test had the identical hole. Adopting part
of an argument from consistency is not adopting it.

**A test of this work could not fail for its own name.**
`test_main_CONSULTS_the_exit_code` asks only whether the name is called inside
`main`, so a mutant that keeps the call and discards the answer leaves it green.
Reproduced. It is kept, because catching the outright removal of the call is
still worth a cheap structural check, and what covers the discarded-answer case
is behaviour.

**Closing that mutant failed twice, and measuring instead of guessing a third
time explained why.** In the live 4-term abort condition the exit-code term is
the unique catcher in **0 of 10** constructible sessions: the no-summary term
catches a chunk that collects nothing and a conftest hook that raises, and the
stop notice catches every early exit. So no input distinguishes the term and a
test for it cannot fail. The mutation was retired as unreachable.

**The term itself stays, and the difference from the retired length prefix is
the point.** The prefix was removed because NUL-joining is provably injective,
so no future input could distinguish it. This redundancy is empirical, over 10
cases in 1 pytest version, and the term it is redundant against matches pytest's
terminal text, which is separately recorded as format-dependent. If that format
changes, the notice goes inert and the exit code becomes the only catcher for 3
of those cases. A measured redundancy in one version is not a proof, so the
defence stays and only the unreachable mutation goes.

**1 claim of this work was overstated and is corrected.** Removing
`bench/logs/` from the suite exclusion was described as costing nothing
measurable, citing 0 dirty paths there against 6536 tracked files. That was a
snapshot of an idle tree, not a measurement across a sweep. If any test leaves a
git-visible report there during a sweep, every multi-leg stitch refuses. That is
fail-closed rather than a false green, and it is unmeasured.

## What the fix reaches, and what it does not

It reaches every case where the source did not change between legs: a chunk that
aborted, hung, exceeded its memory ceiling, was terminated by monitoring, or
failed for a reason outside the tree. Those are re-run alone and the sweep
completes.

It does not let a record span 2 source states, deliberately. After a repair, a
full green suite record still requires a sweep at the final source state. The
consequence is a sequencing one: repair everything, then sweep once — and that
sweep is now resumable whenever it is interrupted for anything other than a
source change.

## Verification

The guard holds 80 tests and 46 of 46 mutations of the 2 producers turn it
red, with 0 holes and 0 unresolved anchors — a figure that carries the panel's
own caveat, since a mutation harness reaches only lines that exist. The 14
dependent guard files run 382 tests green; the 1 remaining red is a
pre-existing producer whose default input points into a dead session
scratchpad, which `hooks/pre-commit` already excludes from the board by name
and for that reason.

A census of the predicate's logic over all 6561 states
of a bounded domain: before the 3 structural fixes, 400 states were declared
complete and **300 of them were unsound**; after, 196 are declared complete and
**0** are unsound. z3 returns `sat` before and `unsat` after, and the
enumeration agrees with the solver on both. The result is not vacuous in the
flattering direction: 196 sound complete states are still admitted, so the fixes
are not merely refusing everything.

3 defects were introduced into the mutation harness by this work and
repaired: 1 anchor stopped matching when the import block gained names, and
the harness said so itself — "this mutation tested NOTHING"; 1 still matched
but reverted a term the fix no longer depends on, which would have reported a
hole where the protection had merely moved; and 1 reverted a length prefix
that **no legal input can distinguish**, measured at 0 collisions with and
without it over 155 lists, so the prefix was removed rather than given a test
that cannot fail.

A count pin of `len(PRODUCERS) == 8` was converted to a floor of 8 plus a check
derived from the filesystem over the 3 dated producers. That pinned total of 8 was
weak in both directions: it failed on a correct change and could not detect a
producer written and left unexecuted,
which is what its own message asked for.

Written under CDSFL note standard v2.0 (26 November 2026).
