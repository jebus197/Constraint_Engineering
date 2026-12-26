# FREE PANEL ROUND: A RESUMED CHUNKED SWEEP IS RECORDABLE, AND 1 LINE CAUSED 6 FALSE GREENS

Record written 2026-12-07T10:57:20+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

PROVENANCE OF THIS CONTEXT. This record was built on 2026-12-07, the day after
the round ran, by a session that did not dispatch it. The context below is drawn
from the round's OWN artefacts -- its brief and the 2 seat replies preserved in
this note -- and not from session memory, which had been compacted. Where the
brief states a figure it is quoted; nothing is reconstructed from recollection.

WHAT WAS REVIEWED, in the brief's own words: whether a RESUMED chunked sweep can
be recorded as a suite result, and 1 line in the chunked runner that the brief
reports caused 6 false greens. Seats cc2 and fable, 0 paid.

WHY IT MATTERED. `scripts/chunked_suite_2026-11-30.py` is what replaced the monolithic 4.76-hour full-suite run. A resumed run that cannot be RECORDED is a
run whose result cannot be used, so the question decides whether chunking is
usable at all rather than merely faster. The false-green class is the more
serious half: a partial run reported as complete is the silent-wrong-answer
shape this project exists to catch.

WHAT WAS DONE WITH THE FINDINGS. The blind round was followed the same day by a
JOINT round, recorded separately as Panel_Chunked_Recordability_Joint_FULL_RECORD_2026-12-06.md,
in which each seat saw the other's reply. That joint round's own title records
the outcome: 3 critical false greens confirmed, all 3 fixed, and the seats
disagreeing about one of the fixes. The fixes landed in
scripts/chunked_suite_2026-11-30.py and scripts/suite_record.py and are carried
in the 2026-12-07 batch.

WHY THIS RECORD IS LATE, stated rather than hidden. The round was dispatched
and its findings acted upon, but no full-record note was written, so
test_panel_rounds_have_a_full_record_2026-09-11.py named it as missing and
refused chunk 10 of the 2026-12-07 commit board. The record obligation is not
discharged by acting on a round's findings; it is discharged by writing the
round down where a reader who was not there can reach it.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# FREE PANEL ROUND: A RESUMED CHUNKED SWEEP IS NOW RECORDABLE, AND 1 LINE IN IT CAUSED 6 FALSE GREENS


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `scripts/can_a_resumed_suite_be_recorded_2026-12-06.py` | `9c1b60a7b253cf19` | 4062 | 2026-12-06T17:08:06+00:00 |
| `scripts/the_two_row_selectors_disagree_2026-12-06.py` | `4c1034121fb8e44f` | 6563 | 2026-12-06T17:08:06+00:00 |
| `scripts/is_the_population_length_prefix_reachable_2026-12-06.py` | `8bf8039bb2cdb3d9` | 4572 | 2026-12-06T17:07:31+00:00 |
| `scripts/chunked_suite_2026-11-30.py` | `ed2053e803064955` | 73955 | 2026-12-06T17:14:48+00:00 |
| `scripts/suite_record.py` | `b650ffec14e71c0c` | 48187 | 2026-12-06T17:14:48+00:00 |
| `bench/tests/test_a_partial_suite_cannot_be_recorded_2026-11-30.py` | `d5a19b2f0160eb67` | 71214 | 2026-12-06T17:15:57+00:00 |
| `scripts/the_partial_suite_mutations_2026-11-30.py` | `90b0e8875a8b8e4d` | 18048 | 2026-12-06T17:08:06+00:00 |
| `bench/confer_maths_panel_2026-09-05.py` | `5307de9ab489ab6c` | 132233 | 2026-12-06T00:41:56+00:00 |

## THE REVISION BOUNDARY

HEAD is `7642735c Adopt the joint round's fix set: 7 B20 blockers closed, measured not judged`; the working tree carries 13 modified or untracked
paths. **Everything below is WORKING-TREE state.** The 3 producers named here are
UNTRACKED, so they do not exist at HEAD and a bare run of them at HEAD is
impossible: every figure attributed to them is a figure of the TREE, and is
labelled so. Nothing here has been committed, and no commit can be said to have
been verified by the 66 tests named below.

## DECLARED FIGURES, RE-EXECUTED BY THE VALIDATOR

These 3 are produced by committed scripts and are re-run when this brief is
validated. All 3 producers are UNTRACKED, so they are figures of the TREE.

<!-- figure: chunks holding a runtime-deriving guard | scripts/can_a_resumed_suite_be_recorded_2026-12-06.py | 0.881657 -->
<!-- figure: gap-empty states where the 2 row selectors disagree | scripts/the_two_row_selectors_disagree_2026-12-06.py | 0.628858 -->
<!-- figure: newline-delimiter collisions over legal paths | scripts/is_the_population_length_prefix_reachable_2026-12-06.py | collisions=24 -->

**NOT DECLARED, DELIBERATELY.** The proportion of this tree's porcelain rows
carrying a leading space is a figure over `git status` output, which changes with
every edit, so it is not reproducible tomorrow and is stated qualitatively below
instead of being dressed as a measurement.

## THE 3 FORMAL STANDARDS THIS ROUND IS JUDGED AGAINST

- **ADDITIVE.** Work adds to reliability, functionality, accuracy and
  robustness. A feature is never disabled or removed; removal only where a
  COMMITTED MEASUREMENT shows the replacement dominates on a NAMED property.
  Symmetrically, an addition nothing reaches is not additive either.
- **SIMPLEST SUFFICIENT.** The smallest change addressing the root cause AND the
  downstream consequences traced in FOLLOW.
- **COMPOSABILITY.** Compose 2 fixes ONLY on a demonstrated advantage over each
  fix ALONE, where the demonstration is a MEASUREMENT and not a judgement. Where
  a single fix performs as well, the SINGLE FIX IS PREFERRED. Saying 2 repairs do
  not conflict is NOT this standard.

## WHEN TO STOP

Stop at diminishing returns, which is this project's own criterion: when a
further pass produces no new above-threshold finding. A finding is above
threshold if missing it could let a partly verified harness be recorded as a
verified one. Do not nitpick, do not generate findings for their own sake, and
do not police style.

## HOW A FIX MUST BE DELIVERED

- **TESTED, BY EXECUTION.** Any fix you propose must come with a RUNNABLE
  FALSIFIER THAT YOU HAVE EXECUTED, and its actual output pasted in. A fix whose
  falsifier you did not run is a hypothesis, not a fix.
- **DELIVERED AS A FILE.** Write the fix INTO your sandbox repository tree at the
  real path it belongs at. A fix left in prose, or in scratch space, is destroyed
  at teardown and has not been delivered.

## WHAT HE ORDERED, VERBATIM

> "No we don't resume from chunk 1. That is clearly nonsensical! It defeats the
> purpose of chunking to begin with, which is that we shouldn't have to keep
> resuming the full board, or the suite from the start after every failed chunk.
> You need to fix it all. Now please."

## THE DEFECT, AND IT WAS 1 LINE

`scripts/chunked_suite_2026-11-30.py` decided whether its result could be
recorded with `partial = bool(_ONLY) or START > 1 or bool(_LIMIT) or _unknown or
_stopped_at is not None`. 3 of those 5 terms ask WAS THE INVOCATION NARROWED
rather than WAS COVERAGE INCOMPLETE. A resume from chunk 21 was stamped partial
although chunks 1 to 20 had just run green, and `scripts/suite_record.py`'s
`record()` then refused it.

Nothing could have answered the right question. The only state carried between
legs was the FAILURE log: a chunk that PASSED left no trace, so there was no
coverage to stitch.

## WHAT WAS BUILT

A coverage ledger in `scripts/suite_record.py`: 1 append-only row per finished
chunk carrying index, files, counts, elapsed, an unknown flag, and a digest of
the SOURCE STATE it ran against. `coverage_gap()` returns '' only when every
chunk of the population has a known outcome at 1 source state;
`stitched_counts()` sums the counts and elapsed of the LAST row per index at
that state. Guard:
`bench/tests/test_a_partial_suite_cannot_be_recorded_2026-11-30.py`, 66 tests.
Mutations: `scripts/the_partial_suite_mutations_2026-11-30.py`, 37 of 37 caught,
0 holes, 0 unresolved.

## WHAT AN ISOLATED ADVERSARIAL PASS FOUND, ALREADY FIXED — ATTACK THE FIXES

5 lenses in contexts that had not seen my reasoning returned 43 findings, over
30 CONFIRMED by execution, over code 48 tests had already passed.

**THE ROOT CAUSE, 1 LINE, 6 DEFECTS.** `_git()` returned `.stdout.strip()`.
`git status --porcelain` puts a SPACE in the first status column for an
unstaged-only change, so the first line of ` M path` lost its leading space and
`line[3:]` chopped 1 character too many: the path resolved to nothing and was
hashed ABSENT, its content never read. **Of the tree's 9 changed paths, 1 was
mis-derived, and it was the 48-test guard file for this very mechanism. MOST of
those rows carried a leading space, so the blind first row was the COMMON case
and not a corner; the exact proportion is a figure over live `git status` output
and is deliberately not declared.** Riding on the same parse: the exclusion list was defeated on 5 of 5
prefixes for that path; a staged rename hashed ABSENT; an untracked DIRECTORY
collapsed to 1 row hiding every file in it; a quoted path was misread; and a
failed git call collapsed the digest to a constant shared by every tree on every
machine, which is fail-OPEN.

Now: `git status --porcelain=v1 -z -uall`, renames contribute both paths, git
failure RAISES. 12 of 12 adversarial cases pass against a scratch repository.

**THE SIBLING WAS RIGHT WHERE THIS WAS WRONG.**
`bench/confer_maths_panel_2026-09-05.py:batch_source_digest` reads
`r.stdout.splitlines()` with NO strip. My guard compared the 2 exclusion TUPLES
and they were equal; it never compared the 2 DERIVED DECISIONS, which differed
on exactly 1 path.

**WHY 48 TESTS MISSED IT.** The fixtures monkeypatched `_git` with a lambda that
does NOT strip, and tested exclusion with `'?? '` only — the 1 status prefix
with no leading space, hence the 1 prefix immune to the defect. When
`source_digest` stopped calling `_git`, 1 double failed loudly and the OTHER
KEPT PASSING while patching a function nothing called. Both deleted.

**ALSO FIXED:** the digest was sampled only AFTER each chunk, so a chunk
straddling an edit read consistent (now sampled before and after, straddle marks
UNKNOWN); out-of-tree guard inputs could not move the digest at all, so the
founder's persistent-memory folder is now digested; `population_digest` SORTED
its input while the chunker slices in the order GIVEN; its newline delimiter can
occur inside a path; `coverage_gap` guarded the index range and
`stitched_counts` did not; the complete branch fell back to the final leg's own
counts when the stitched read was empty; and the log path was 1 fixed file that
a guard driving the runner would clobber mid-sweep.

**AND AN EARLIER FALSIFICATION, BY z3.** The 2 readers selected different rows —
last versus first — and over a bounded domain an exhaustive enumeration found
**815 of 1296 gap-empty states disagreeing, 0.628858** (declared above), z3
`sat` with witness gap_total 3 against stitch_total 5, the 2 routes agreeing. Both now take the
LAST row.

## THE 5 QUESTIONS I WANT ATTACKED

**Q1. IS SAME-DIGEST STITCHING SOUND?** A sweep is recordable when every chunk
has a known outcome at 1 source digest, across any number of processes. Find a
reachable route to a record that reports a suite nobody ran. Env vars this
project forbids do not count; hand-editing the ledger does not count.

**Q2. IS DIGESTING THE OUT-OF-TREE MEMORY FOLDER RIGHT?** It closes a CONFIRMED
hole — a live guard decides by counting files there, outside the repository — but
it means writing a memory file during a sweep of several hours now REFUSES the
stitch. Is that the right trade, or is there a scoping that sees what the guard
sees without refusing on every unrelated write? The cost is well under 1 second
per call and about 40 seconds across the 169 chunks, measured in the tree and
deliberately not declared as a figure: a wall-clock timing is not reproducible
across machines or load.

**Q3. HAVE I MIS-TRIAGED ANY PARKED ITEM?** 8 findings were RECORDED and
TICKETED rather than worked, under the churn bound: a chunked record carries
`failed_tests` EMPTY whatever failed; `record()` has no POSITIVE requirement of
the complete sentinel (correct for the monolithic route, which carries no
sentinel); gitignored paths are absent from porcelain; the resume resolver's
population filter disagrees with the runner's; `'Timeout' in res['out']` marks a
KNOWN red chunk UNKNOWN; `CDSFL_CHUNK_STOP_ON_FAIL` does NOT pause on a hung or
memory-bound chunk; and `gate()`'s remediation names only the monolithic
command. **Is any of these actually a blocker for the bounded-orchestrator run
that I have wrongly called parkable?**

**Q4. IS THE LENGTH-PREFIX REMOVAL JUSTIFIED?** `population_digest` mixed
`len(paths)` in; the mutation harness reported reverting it as a permanent GREEN
HOLE. Measured over 155 lists of LEGAL paths by
`scripts/is_the_population_length_prefix_reachable_2026-12-06.py` (working tree):
NUL-joining gives **0 collisions WITH and WITHOUT** the prefix, so no legal input
distinguishes it, and it was REMOVED under `additive-standard`'s symmetric form
rather than given a test that cannot fail. The same corpus collides on **24** pairs
under a newline delimiter even WITH the prefix (declared above). **Is the injectivity
argument sound, and is removal the right call over retention?**

**Q5. WHICH OF THE 66 TESTS IS VACUOUS?** 1 of this file's own doubles passed
while patching a function nothing called, and 1 of its exclusion assertions used
the only input immune to the defect. Find the next one. A test that cannot fail
is the thing this round is for.

## WHAT WOULD FALSIFY THE WHOLE BATCH

A reachable sequence after which the runner emits `CDSFL_PARTIAL_RUN=0` and a
summary-shaped tail while some chunk of its population has no known outcome at
the current source state; or a declared count or duration that misdescribes what
ran; or a named test above that cannot fail.

## OUTPUT CONTRACT

1. VERDICT per question: CONFIRMED / REFUTED / UNDECIDED, with the reasoning.
2. Your STRONGEST falsification attempt and whether it succeeded.
3. Any finding, with a TRIAGE line: `TRIAGE | <title> | severity=... | escalate=... | why=...`
4. Disagreement with the other seat is KEPT, not smoothed. Say so plainly.
5. Verify by EXECUTION where you can; a text assertion about code is not
   evidence about behaviour. Do NOT invoke the project's test runner: this
   machine has 8 GiB and the measured heavy-work budget on it is 1 concurrent
   process, which is already spoken for.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 19 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel chunked_recordability_2026-12-06) -->

# Seat verdict on the resumed chunked sweep: same-digest stitching is sound in itself, but the digest misses a folder the tests read

I found one defect that is above threshold. It belongs to the same class you fixed for the memory folder, and I confirmed it by running a falsifier. I have **not** delivered the fix to the source code, for the reason given under Q1.

## Q1. Is same-digest stitching sound? REFUTED

The stitching rule itself holds up. The keys (population, chunk size, chunk count, digest) are consistent. Both ledger readers take the last row per chunk and check the index range. A git failure refuses rather than agreeing. A chunk that straddles an edit is marked UNKNOWN. When a chunk is complete, the record always uses the stitched counts. `record()` works out the exit code from the stitched counts, because the runner emits no `PYTEST_EXIT=` and no caller passes `--exit-code`. So a red row from an earlier leg cannot be recorded green through the exit code.

The hole is in what the digest can see. `SOURCE_EXCLUDE` drops all of `bench/logs/`. But `.gitignore` deliberately leaves `bench/logs/**/*report*.json`, `runner_state.json` and `*.PROVENANCE.jsonl` visible, and guards walk exactly those files. For example, `test_a_declared_mode_is_reconciled_2026-10-18.py:399` runs `rglob("*_report.json")` over `bench/logs` and asserts on every report.

Sequence: leg 1 runs that guard green. A panel round then writes a new `*_report.json` (a round like this one does exactly that). Leg 2 finishes the other chunks. The digest has not moved, so the stitch completes, emits `CDSFL_PARTIAL_RUN=0`, and is recorded. But the green outcome for that chunk describes a tree that no longer exists. Your own Q2 reasoning calls this a CONFIRMED hole when the input is the memory folder.

117 test files mention `bench/logs` and also call glob, rglob, iterdir or walk. That figure comes from grep and over-counts, because a mention is not a walk.

**Falsifier**, now at `scripts/the_suite_digest_is_blind_to_walked_logs_2026-12-06.py`. It imports the real `suite_record`, builds a scratch git repository with the real `.gitignore`, and writes a report there. It ran with this output:
```
git sees it (not ignored): True
digest before 5898106d980996c9 after 5898106d980996c9
FALSIFIED: a guard-walked, non-ignored report changed and the source digest did not
```

**Proposed fix, NOT delivered:** give the suite its own exclusion tuple without `"bench/logs/"`. The real `.gitignore` already hides the bulk logs, so only the files guards read would move the digest. I did not apply it because 2 existing guards pin the current behaviour and would go red:
- `test_a_partial_suite…:809` asserts `SOURCE_EXCLUDE == panel._BATCH_EXCLUDE`.
- `test_an_EXCLUDED_prefix_is_still_excluded_when_UNSTAGED` asserts that an edit to `bench/logs/gen.json` leaves the digest unchanged.

Changing a test so a fix passes is barred to me. Both tests encode the defect, so whoever owns the fix has to amend them with it. I also could not run the board to measure whether any test writes non-ignored files into `bench/logs` during a run. My grep found none, so I cannot claim the fix keeps stitching reachable in practice.

## Q2. Digesting the memory folder: CONFIRMED as the right trade

Refusing the stitch when a memory file changes is the safe direction. A narrower scope, such as hashing file names only, would be blind to guards that read file contents. The objection is consistency: the same reasoning has to apply to `bench/logs` (above). It probably also applies to `bench/tickets/` (2 test files mention it) and `experimental_notes/seat_evidence/` (11). I counted those by grep and did not check what each test does.

## Q3. Mis-triaged parked items: REFUTED for 1 of the 8

"Gitignored paths are absent from porcelain" is not parkable as it stands. It is the same class as the Q1 finding: a guard reads an input the digest cannot see. My guess is that gitignored inputs such as `targets/exp*.md` or `bench/results/` are read by guards, but I have not verified that [SPECULATIVE].

The rest are safe to park:
- `'Timeout'` producing UNKNOWN errs in the safe direction.
- `STOP_ON_FAIL` not pausing on a hung chunk costs time, not soundness, because the row is still marked UNKNOWN.
- The resume resolver's mismatch only changes which chunk it suggests; `coverage_gap` still decides.
- An empty `failed_tests` does not affect `gate()`, which reads `exit_code`, and that comes from the stitched counts.

## Q4. Removing the length prefix: CONFIRMED

Derivation: the encoding writes each path followed by NUL. That is a prefix-free code over byte strings with no NUL in them, so concatenating the codewords can be decoded in only one way. UTF-8 is injective on `str`, so the whole map from a list of paths to bytes is injective, and the empty list (empty string) differs from `[""]` (a single NUL). The length is therefore recoverable from the encoding, and a prefix adds nothing.

A NUL cannot get in through `CDSFL_CHUNK_FILES`: `Path('/tmp/a\0b').is_file()` returns `False` (executed), so the runner refuses that line. Removing the prefix is correct under the additive standard.

## Q5. Which test is vacuous? Partly

`test_the_two_digests_AGREE_WITH_THE_PANELS_by_derived_decision` does use a modified committed file, so the leading-space case is covered. However, its "panel" side is a copy retyped inside the test (`ln[3:].strip()`), not a call to `confer_maths_panel.batch_source_digest`. If the real sibling regresses, the test stays green. That is the same pattern as "compared the tuples, not the decisions", one step further along.

## Strongest falsification attempt

The Q1 route through `bench/logs`. It succeeded.

## WHERE I DISAGREE

- **With the brief's framing of Q2.** The memory folder is presented as the single out-of-tree hole, but the exclusion list creates the same hole inside the repository, for a folder far more guards walk. The brief's own reason for excluding generated paths ("would move on every log line") is already handled by `.gitignore` for the suite's digest. That makes the `SOURCE_EXCLUDE == _BATCH_EXCLUDE` parity test the wrong invariant: the panel and the suite exclude paths for different reasons.
- **With the claim that this delivers the founder's order in the common case.** Any repair edits the tree and moves the digest, so after "pause, fix, resume from N", chunks 1 to N−1 still have to be re-run (they can be run with `CDSFL_CHUNK_ONLY`) before the sweep can be recorded. Stitching only saves re-runs when nothing changed between legs: kills, hangs, restarts. That is sound and honestly stated in `coverage_gap`'s message, but it is less than "never resume from 1".

I made no Wolfram call: Q4 was settled by derivation and by execution.

TRIAGE | suite source digest blind to guard-walked bench/logs reports | severity=CRITICAL | escalate=NONE | why=a stitch can record green a guard outcome measured against a log population that changed between legs; falsifier executed and printed FALSIFIED
TRIAGE | gitignored guard inputs parked though same class as the memory folder | severity=NON_CRITICAL | escalate=NONE | why=same digest-blindness class; not yet shown which gitignored paths guards read, so parked status needs a measurement not a judgement
TRIAGE | panel-agreement test compares against a retyped copy, not the real sibling | severity=NON_CRITICAL | escalate=NONE | why=a regression in confer_maths_panel batch_source_digest would leave this guard green
TRIAGE | stitching only saves re-runs when the tree is unchanged between legs | severity=NON_CRITICAL | escalate=SPEC_OR_PERFORMANCE | why=after any repair the digest moves, so chunks before N must still be re-run; less than the founder's literal order

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 26 recorded tool call(s).

<!-- verbatim-begin: fable (panel chunked_recordability_2026-12-06) -->

# Seat `fable`: the stitch is not sound yet; 2 false-green routes confirmed and fixed, both upstream of the ledger

## Verdicts

| Q | Verdict | Basis |
|---|---|---|
| Q1 same-digest stitching sound | **REFUTED** as a claim about the batch | The ledger logic held, but a row can be written `unknown: false` for a chunk that did not run all its tests |
| Q2 digesting the memory folder | **UNDECIDED** | Safe direction; I measured neither the refusal rate nor what the 9 referencing tests read |
| Q3 parked items mis-triaged | **CONFIRMED correctly parked** (7 named; the brief says 8) | None reaches a false green; one can over-refuse permanently |
| Q4 length-prefix removal | **CONFIRMED sound** | Proven, not sampled |
| Q5 vacuous tests | **3 found** | Below |

## Strongest falsification: succeeded

**F1. pytest's exit code is printed and never read.** `attempt()` derives a chunk's outcome from the summary line alone. pytest exits 2 with a green summary when a session ends early (`pytest.exit()` in a test, SIGINT to the child), and the later tests never run.

I executed the real `main()` and the real `record()` in a scratch git repository: 2 files, chunk size 1. File 1 holds a passing test, then a test that calls `pytest.exit`, then `assert False`.

```
chunk   1/2      0.5s  ...  rc=2  1 passed in 0.20s
chunk   2/2      0.5s  ...  rc=0  1 passed in 0.07s
COVERAGE COMPLETE: 2 of 2 chunk(s) have a known outcome at source digest e7979feacfaf868e
CDSFL_PARTIAL_RUN=0
2 passed in 1.02s
---- RECORDED: {"exit_code": 0, "passed": 2, "failed": 0, "errors": 0, ...}
AssertionError: FALSIFIED: a GREEN full-suite record was written although a red test was never executed
```

This is the brief's own batch falsifier. The monolithic route lacks the hole, because `record()` is handed the real exit code there.

**Fix, delivered in `scripts/chunked_suite_2026-11-30.py`:** `exit_code_contradicts_summary(rc, summary)` returns `rc != 0 and red == 0`, wired into the `if` that appends to `aborted`.

- **Why it is sufficient:** pytest exits 0 only when every collected test ran and none failed, so a green row at rc 0 is sound.
- **Why it does not over-refuse:** a non-zero exit explained by a failed or error count stays a known red.

Same falsifier after the fix:

```
chunks that ABORTED (no summary): [1]
CDSFL_PARTIAL_RUN=1
REFUSING to record ...
```

Guard: `TestANonZeroExitWithAGreenSummaryIsUnknown`, 10 cases. Mutating the call site to `or False` gives 1 failed; mutating the body to `return False` gives 4 failed.

FALSIFIER (it needs a scratch git repository holding the runner, `suite_record.py`, `_cli_help.py` and the 2 test files above; the 2 patches are forced by F5 and by the sandbox denying `ps`):

```python
# FALSIFIER: run with CDSFL_CHUNK=1 CDSFL_CHUNK_LOGDIR=<dir outside the repo>
import importlib.util, sys, pathlib, json, os
repo = pathlib.Path(sys.argv[1]); sys.path.insert(0, str(repo/"scripts"))
spec = importlib.util.spec_from_file_location("runner", repo/"scripts"/"chunked_suite_2026-11-30.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.group_rss_mib = lambda pgid: 0.0          # RSS sampler only
m.main()
import suite_record as sr
rec = sr.record(pathlib.Path(os.environ["CDSFL_CHUNK_LOGDIR"])/"suite_chunked_v2.log", None, None)
assert not (rec["exit_code"] == 0 and rec["failed"] == 0), "FALSIFIED: green record, red test never executed"
```

## Other findings

**F2. A chunk does not run under the recorded command's network guard.** `suite_record.COMMAND` carries `--netguard-strict`; `run_files` launches `pytest -q --no-header` and sets nothing equivalent. One probe test that attempts an outbound call and swallows the error:

```
as the runner invokes it:      1 passed in 0.20s   (rc=0)
as the recorded COMMAND does:  1 passed, 1 error in 0.19s
```

So "the stitched result is exactly what one monolithic run would have produced" is false, in the green direction.

**Fix, delivered:** `child_env()` sets `CDSFL_NETGUARD_STRICT=1` and is passed to `Popen`. I used the variable because the flag would exit 4 on a `CDSFL_CHUNK_FILES` list outside `bench/tests/`. With the variable and the runner's own argv, the probe gives `1 passed, 1 error`. Guard: `TestAChunkRunsUnderTheSameNetworkGuardAsTheRecordedCommand`, 4 tests.

Expect this to turn some chunks red on the next sweep; those are reds the monolithic command already reports.

**F3. The sibling is not right; it is right on 1 of the 5 defects.** I drove the real `batch_source_digest` and the real `source_digest` over one scratch repository:

```
file added inside an untracked dir    source_digest moved=True  batch_source_digest moved=False
file EDITED inside an untracked dir   source_digest moved=True  batch_source_digest moved=False
2nd edit to a path with a space       source_digest moved=True  batch_source_digest moved=False
edit to a staged-renamed file         source_digest moved=True  batch_source_digest moved=False
AssertionError: FALSIFIED: batch_source_digest is blind to 4 of 4 edits source_digest sees
```

Not fixed: I did not trace its consumers and could not run that module's tests within budget. The simplest repair is for it to call `suite_record._porcelain_records`.

**F4 (Q5). Three tests that cannot detect what they are named for.**

- **`test_the_two_digests_AGREE_WITH_THE_PANELS_by_derived_decision`** never imports `batch_source_digest`. It retypes the sibling's parse inline and exercises the 1 case where both agree. F3 is the proof: the two disagree on 4 of 4 other cases and it stays green.
- **`test_main_passes_the_unknown_flag_from_the_three_lists`** greps for `unknown=_unknown`. In `main()`, `_partial` implies a non-empty `_why`, and `aggregate_lines` reads `unknown` only when `why` is empty. Executed: flipping `unknown` with `why` set changes the output `False`. It pins a wire that decides nothing.
- **`test_unknown_outcomes_force_the_partial_sentinel`** passes `partial=True` itself. Executed: all its assertions hold with `unknown=False`.

I left all three in place; repairing or retiring them is the author's call under the additive standard.

**F5. The staged runner executes the live repository.** Line 69 hardcodes `REPO` to the live checkout path, and line 365 puts its `scripts/` first on `sys.path`. A seat that runs its sandbox runner therefore runs the live tree's tests and the live `suite_record.py`, not its own edited copy.

I hit this by accident, and you should know what it did. My first driver ran 3 real chunks (about 70 s) and one earlier stray chunk in the live repository. Nothing was written to the live record or ledger: `record()` refused and the log directory was scratch. That breached your one-heavy-process budget briefly.

Not fixed: `suite_record.py` already uses `Path(__file__).resolve().parents[1]`, but the change needs your decision on why the path was pinned.

## Q2, Q3, Q4 reasoning

**Q4.** Each path is terminated by NUL, not separated. The byte string therefore splits uniquely at its NULs into exactly the original list, empty strings included, so the encoding is injective without any count.

- Checked over 585 lists (lengths 0 to 3, alphabet including `""`, `"\n"`, `"a\nb"`): 0 collisions, and `decode(encode(L)) == L` for all.
- The newline-with-prefix form collides on 108 of the same lists.
- Removal is right. I corrected the docstring in `population_digest`, which still said "the count is mixed in as well".
- Wolfram was not called: this is a finite combinatorial check with a direct inverse, and the kernel was not needed to decide it.

**Q3.** By item:

- **No positive sentinel requirement in `record()`:** a killed runner's log is refused, but only by accident. `parse` trips on the unmodelled word `MiB` in the per-chunk line (executed: `REFUSED ... ['MiB']`). Reformat that line and the last chunk's counts become recordable as the suite. Parked is acceptable; the dependency should be written on the ticket.
- **`'Timeout' in res['out']`:** over-refusal only. But if any passing chunk prints a warning containing "Timeout", that chunk is unknown on every run and the sweep can never be recorded. I did not measure whether such a chunk exists; a grep of the last sweep's chunk outputs settles it before the orchestrator run.
- **Empty `failed_tests`, resolver filter, stop-on-hang, `gate()` text:** none can produce a green. The hung or memory-bound row is written `unknown`.
- **Gitignored paths:** same class as the memory folder. I could not measure it (the sandbox is not a git repository).

**Q2.** The direction is right. The cost is a refusal whenever any memory file is written during a multi-hour sweep, which pushes back toward the restart he forbade. Digesting only what the guards consume would be narrower, but I did not establish what the 9 test files that reference the folder read, so I will not claim it is sufficient.

Two residual Q1 risks, not demonstrated as false greens:

- The digest is sampled at 2 instants, so an edit applied and reverted inside one chunk is invisible. The in-place mutation harness does exactly that if run during a sweep.
- Rows never expire and the digest holds no interpreter or package state, so legs stitch across days and across a `pip install`.

## WHERE I DISAGREE

1. **With the brief's "THE SIBLING WAS RIGHT WHERE THIS WAS WRONG".** F3 shows it blind on 4 of 4 rename, quoting and untracked-directory cases. The lesson recorded from that sentence is wrong, and the new guard named after it inherits the error.
2. **With the framing that the defect "was 1 line" in the digest.** Both false greens I confirmed sit between pytest and the row, where the 5 lenses and 37 mutations did not look. A sound ledger over unsound rows is not a sound stitch.
3. **With "37 of 37 caught, 0 holes" as evidence of coverage.** The harness mutates lines that exist. F1 and F2 are absent lines, so no mutation could reach them.
4. **With the docstring claim of monolithic equivalence.** After F2's fix it is closer, but the ABA and environment gaps above mean it should say "at 1 sampled source state", not "exactly".

## Delivered files (sha256 first 16, after my edits)

| file | sha256 | change |
|---|---|---|
| `scripts/chunked_suite_2026-11-30.py` | `c8fb632ab632ecf3` | `exit_code_contradicts_summary` and `child_env`, both wired |
| `scripts/suite_record.py` | `eef2c452848cf83b` | `population_digest` docstring only |
| `bench/tests/test_a_partial_suite_cannot_be_recorded_2026-11-30.py` | `4d6c56fabb0d149c` | 2 classes, 14 new cases |

Guard file result: `79 passed, 1 deselected in 2.82s`. The deselected one is `TestTheStitchIsEXECUTED`, which I did not run because of F5; it launches the runner against the live repository. The full suite was not run.

TRIAGE | Chunk exit code ignored: early-ended session recorded green | severity=CRITICAL | escalate=NONE | why=Executed end to end: rc=2 chunk with an unrun red test produced CDSFL_PARTIAL_RUN=0 and a recorded exit_code 0; fixed and guarded in the sandbox tree
TRIAGE | Chunks run without the recorded command's strict network guard | severity=CRITICAL | escalate=NONE | why=Same probe test passes as the runner invokes it and errors under suite_record.COMMAND, so a chunked record can be green where the suite is red; fixed and guarded
TRIAGE | batch_source_digest blind to rename, quoted path and untracked directory edits | severity=NON_CRITICAL | escalate=NONE | why=Real function did not move on 4 of 4 edits source_digest saw; consumers not traced, so I hesitated over CRITICAL and left it unfixed
TRIAGE | Derived-decision guard retypes the sibling instead of importing it | severity=NON_CRITICAL | escalate=NONE | why=Test stays green while the 2 real digests disagree on 4 of 4 cases, so it cannot detect the drift it is named for
TRIAGE | Two unknown-flag tests pin a wire that decides nothing | severity=NON_CRITICAL | escalate=NONE | why=Executed: unknown= does not change the tail when why is set, and the sentinel test passes with unknown=False
TRIAGE | Runner hardcodes REPO to the live checkout | severity=NON_CRITICAL | escalate=NONE | why=A sandbox or worktree copy runs the live tree's tests and live suite_record, so a seat's fix is not what its runner imports; it caused my accidental live run
TRIAGE | Sentinel-less log refused only by the MiB word in the chunk line | severity=NON_CRITICAL | escalate=NONE | why=Executed refusal depends on an incidental token; reformatting the per-chunk line would make a killed sweep's last chunk recordable
TRIAGE | Timeout substring may make a passing chunk permanently unknown | severity=NON_CRITICAL | escalate=NONE | why=Over-refusal only, but unmeasured whether any chunk prints the word on a green run, which would block every record
TRIAGE | Digest is sampled at instants and holds no environment state | severity=NON_CRITICAL | escalate=NONE | why=Edit-and-revert inside one chunk and package changes between legs are invisible; reasoned from the code, not demonstrated as a false green

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/chunked_recordability_2026-12-06/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
