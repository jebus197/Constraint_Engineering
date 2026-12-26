# JOINT ROUND: 3 CRITICAL FALSE GREENS CONFIRMED AND FIXED, WITH ONE FIX DISPUTED

Record written 2026-12-07T10:57:20+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

PROVENANCE OF THIS CONTEXT. Built on 2026-12-07 by a session that did not
dispatch the round. Drawn from the round's own brief and the 2 seat replies
preserved below, not from session memory, which had been compacted.

WHAT WAS REVIEWED, in the brief's own words: the JOINT half of the chunked
recordability question, in which each seat sees the other's blind reply. Its
title records the outcome -- 3 critical false greens were confirmed, all 3 are
fixed, and the seats disagreed about one of the fixes. Seats cc2 and fable,
0 paid.

WHY A JOINT ROUND. The dispatcher's own accounting treats a blind round as
owing a joint one, and refuses the next blind dispatch until that debt clears.
The reason is substantive rather than procedural: 2 seats that cannot see each
other agree by coincidence or disagree without resolving, and neither outcome
tells you which is right. A joint round makes the disagreement explicit, and
the brief must QUOTE contiguous characters of each parent reply, because
pointing a seat at a directory is not exposure.

WHAT WAS DONE WITH THE FINDINGS. All 3 confirmed false greens were fixed in
scripts/chunked_suite_2026-11-30.py and scripts/suite_record.py, and those
fixes are carried in the 2026-12-07 batch. The disputed fix is preserved as a
disagreement in the replies below rather than resolved by deference, which is
the project's standing rule: disagreement is kept as information.

WHY THIS RECORD IS LATE. As with its blind parent, the round was acted upon and
never written up, so test_panel_rounds_have_a_full_record_2026-09-11.py named it
missing and refused chunk 10 of the 2026-12-07 board. Acting on a round does not
discharge the obligation to record it.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# JOINT ROUND: EACH SEAT NOW SEES THE OTHER. 3 CRITICAL FALSE GREENS WERE CONFIRMED, ALL 3 ARE FIXED, AND YOU DISAGREED ABOUT ONE OF THE FIXES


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
| `bench/logs_quarantine/sim45_memory_20260830T153011Z/runner_state.json` | `64af7007fc01418f` | 320520 | 2026-09-01T12:24:12+00:00 |
| `bench/star_topology_2026-10-06.py` | `a3a1ee013c80dd23` | 14691 | 2026-10-28T22:13:46+00:00 |

## THE REVISION BOUNDARY

HEAD is `7642735c Adopt the joint round's fix set: 7 B20 blockers closed, measured not judged`; the working tree carries 15 modified or untracked paths.
Everything here is WORKING-TREE state. The 3 producers named are UNTRACKED, so
they do not exist at HEAD and every figure attributed to them is a figure of the
TREE. Your blind replies were given against an EARLIER tree state: the fixes
below were adopted AFTER you wrote, so where your reading and the current code
differ, your reading was correct against what you were shown.

## DECLARED FIGURES, RE-EXECUTED BY THE VALIDATOR

<!-- figure: chunks holding a runtime-deriving guard | scripts/can_a_resumed_suite_be_recorded_2026-12-06.py | 0.881657 -->
<!-- figure: gap-empty states where the 2 row selectors disagree | scripts/the_two_row_selectors_disagree_2026-12-06.py | 0.628858 -->
<!-- figure: newline-delimiter collisions over legal paths | scripts/is_the_population_length_prefix_reachable_2026-12-06.py | collisions=24 -->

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

Stop at diminishing returns: when a further pass produces no new above-threshold
finding. A finding is above threshold if missing it could let a partly verified
harness be recorded as a verified one. Do not nitpick and do not police style.

## HOW A FIX MUST BE DELIVERED

- **TESTED, BY EXECUTION.** Any fix you propose comes with a RUNNABLE FALSIFIER
  THAT YOU HAVE EXECUTED and its actual output pasted in.
- **DELIVERED AS A FILE.** Write it INTO your sandbox repository tree at the real
  path. A fix left in prose or scratch space is destroyed at teardown.
- Do not invoke the project's test runner; the heavy-work budget is 1 and is
  spoken for. Small standalone python, z3 and sympy are encouraged.

## WHAT cc2 FOUND, IN ITS OWN WORDS

> The hole is in what the digest can see. `SOURCE_EXCLUDE` drops all of `bench/logs/`. But `.gitignore` deliberately leaves `bench/logs/**/*report*.json`, `runner_state.json` and `*.PROVENANCE.jsonl` visible, and guards walk exactly those files. For example, `test_a_declared_mode_is_reconciled_2026-10-18.py:399` runs `rglob("*_report.json")` over `bench/logs` and asserts on every report.

Sequence: leg 1 runs that guard green. A panel round then writes a new `*_report.json` (a round like this one does exactly that). 

**ADOPTED, AFTER REPRODUCING IT.** A probe confirmed git reports the file and the
digest moved on neither its creation nor an edit. `bench/logs/` is now absent
from the suite's `SOURCE_EXCLUDE`. It costs nothing measurable: git reports 0
dirty paths under `bench/logs` against 6536 tracked files there. cc2 declined to
deliver this because 2 guards pinned it; both were amended, and the
tuple-equality assertion was replaced by a RELATIONSHIP -- the suite may exclude
only a SUBSET of what the panel excludes, so it can see more and never less.

## WHAT fable FOUND, IN ITS OWN WORDS

> **F1. pytest's exit code is printed and never read.** `attempt()` derives a chunk's outcome from the summary line alone. pytest exits 2 with a green summary when a session ends early (`pytest.exit()` in a test, SIGINT to the child), and the later tests never run.

I executed the real `main()` and the real `record()` in a scratch git repository: 2 files, chunk size 1. File 1 holds a passing test, then a test that calls `pytest.exit`, then `assert False`.

```
chunk   1/2      0.5s  ...  rc=2  1 passed in 0.20s
chunk   2/2      0.5s  ...  rc=0  1 passed in

**ADOPTED, BUT NOT AS PROPOSED.** fable's predicate was `rc != 0 and red == 0`.
Enumerated over pytest's 6 documented exit codes against red counts 0, 1 and 7,
that disagrees with the truth on **10 of 18** pairs, every one UNDER-refusing: a
session interrupted AFTER a failure has red > 0, so that form calls the outcome
KNOWN although the tests after the interrupt never ran. The adopted form is: a
known verdict is rc 0 with no reds, or rc 1 with at least 1 red, and nothing
else. It disagrees on 0 of 18. Checked in the other direction too: an ordinary
red chunk stays a KNOWN red and still records as red with exit code 1.

## WHERE YOU DISAGREED, AND NEITHER OF YOU SAW THE OTHER

cc2 said:

> ## Q2. Digesting the memory folder: CONFIRMED as the right trade

Refusing the stitch when a memory file changes is the safe direction. A narrower scope, such as hashing file names only, would be blind to guards that read file contents. The objection is consistency: the same reasoning has to apply to `bench/logs` (above). It probably also applies to `bench/tickets/` (2 test files mention it) and `experimental_notes/seat_eviden

fable said:

> **Q2.** The direction is right. The cost is a refusal whenever any memory file is written during a multi-hour sweep, which pushes back toward the restart he forbade. Digesting only what the guards consume would be narrower, but I did not establish what the 9 test files that reference the folder read, so I will not claim it is sufficient.

Two residual Q1 risks, not demonstrated

## THE GATE'S REQUIRED EXPOSURE: EACH PARENT REPLY, QUOTED AT ITS OWN SAMPLED OFFSETS
`bench/star_topology_2026-10-06.py:quotes_other_rounds` samples each
landed reply at 25, 50 and 75 per cent and requires the 240 characters
from one of those offsets to appear here verbatim. The quotations above
were chosen for RELEVANCE and therefore missed every sampled offset, so
the gate refused a brief that already carried 400 verbatim characters of
each reply. Both forms are kept: these spans are mid-sentence by
construction and are reproduced unedited.

**cc2, at 50 per cent of its reply:**
```
ing: a guard reads an input the digest cannot see. My guess is that gitignored inputs such as `targets/exp*.md` or `bench/results/` are read by guards, but I have not verified that [SPECULATIVE].

The rest are safe to park:
- `'Timeout'` pr
```

**cc2, at 25 per cent of its reply:**
```
 is not a walk.

**Falsifier**, now at `scripts/the_suite_digest_is_blind_to_walked_logs_2026-12-06.py`. It imports the real `suite_record`, builds a scratch git repository with the real `.gitignore`, and writes a report there. It ran with 
```

**fable, at 50 per cent of its reply:**
```
n 3 real chunks (about 70 s) and one earlier stray chunk in the live repository. Nothing was written to the live record or ledger: `record()` refused and the log directory was scratch. That breached your one-heavy-process budget briefly.

N
```

**fable, at 25 per cent of its reply:**
```
CHUNK_LOGDIR"])/"suite_chunked_v2.log", None, None)
assert not (rec["exit_code"] == 0 and rec["failed"] == 0), "FALSIFIED: green record, red test never executed"
```

## Other findings

**F2. A chunk does not run under the recorded command'
```

## THE 5 QUESTIONS

**J1. DOES EITHER OF YOU REFUTE THE OTHER'S CONFIRMED FINDING?** You each found
a CRITICAL false green the other did not examine. Attack the other's, and attack
the fix adopted for it.

**J2. SETTLE Q2, OR SAY WHY IT CANNOT BE SETTLED.** cc2 CONFIRMED digesting the
out-of-tree memory folder as the right trade; fable returned UNDECIDED, having
measured neither the refusal rate nor what the 9 referencing test files read.
The cost is real: writing a memory file during a sweep of several hours now
refuses the stitch. What measurement would decide it?

**J3. DID I GET EITHER ADOPTION WRONG?** I went beyond both proposals: a
stricter exit-code predicate than fable's, and removing `bench/logs/` from the
SUITE's exclusion only, not the panel's. Both are live-gate changes.

**J4. fable SAID 37 OF 37 MUTATIONS WAS NOT EVIDENCE OF COVERAGE**, because a
mutation harness mutates lines that EXIST and both critical findings were ABSENT
lines. The harness now holds 46 of 46. Does cc2 agree, and what follows for how
this project should verify a mechanism at all?

**J5. WHAT IS STILL WRONG THAT NEITHER OF YOU FOUND?** 3 of this work's own
tests could not detect what they were named for. Find the next one.

## WHAT WOULD FALSIFY THE BATCH

A reachable sequence after which the runner emits `CDSFL_PARTIAL_RUN=0` and a
summary-shaped tail while some chunk of its population has no known outcome at
the current source state; or a declared count or duration that misdescribes what
happened; or a named test that cannot fail.

## OUTPUT CONTRACT

1. VERDICT per question: CONFIRMED / REFUTED / UNDECIDED, with the reasoning.
2. Your STRONGEST falsification attempt and whether it succeeded.
3. Any finding with a TRIAGE line: `TRIAGE | <title> | severity=... | escalate=... | why=...`
4. Disagreement with the other seat is KEPT, not smoothed. Say so plainly.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 22 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel chunked_recordability_2026-12-06_joint) -->

I answered all 5 questions and found 2 new CRITICAL false greens. Both are fixed in the sandbox tree, and each fix has an executed falsifier and a guard. Every check below was a small standalone run or a targeted pytest selection. I did not run the full suite or the project's test runner, and Wolfram was not needed because nothing here is a mathematical claim.

## J1. Does either seat refute the other? fable's finding stands; the adopted fix for it is REFUTED as incomplete. cc2's fix is CONFIRMED.

**fable's F1 is real.** In my run, `pytest.exit("x")` gave rc=2 with the summary `1 passed in 0.19s`, matching what fable reported.

**The adopted predicate still lets one case through.** `pytest.exit` takes a `returncode` argument, so the exit code is whatever the caller chose. It is not pytest's own verdict on whether the session completed. With pytest 9.0.3, a file holding a pass, then `pytest.exit('x', returncode=0)`, then `assert False` gives:

```
exit_rc0_after_pass  rc=0 red=0 summary='1 passed in 0.21s'  unknown(rc,red)=False ... truth=True
exit_rc1_after_fail  rc=1 red=1 summary='1 failed in 0.18s'  unknown(rc,red)=False ... truth=True
```

- In the first case the adopted rule (rc 0 with no reds counts as known) calls the chunk a known green, although `test_c` never ran. That is the batch falsifier exactly: the run emits `CDSFL_PARTIAL_RUN=0` with a summary-shaped tail.
- In the second case the chunk records as a known red with truncated counts, which is a misdescribed count.
- In both cases pytest always prints its interruption banner (`!!! _pytest.outcomes.Exit: … !!!`).
- No test in `bench/tests` calls `pytest.exit` today. The route is latent, not live, but it is reachable by any future test or plugin.

**The fix** is `scripts/chunked_suite_2026-11-30.py`:
- `chunk_outcome_is_unknown(rc, red, out="")` now treats pytest's interruption banner as unknown, whatever the exit code.
- The call site in `attempt()` now passes `res["out"]`.
- The new argument defaults to empty, so existing 2-argument callers are unchanged.

**The falsifier** is `scripts/a_chosen_exit_code_cannot_certify_a_chunk_2026-12-06.py`. It runs real pytest children and feeds them to the real predicate:

```
exit_rc0_after_pass  rc=0 red=0  unknown(rc,red)=False unknown(rc,red,out)=True  truth=True  ok
exit_rc1_after_fail  rc=1 red=1  unknown(rc,red)=False unknown(rc,red,out)=True  truth=True  ok
exit_default         rc=2 red=0  unknown(rc,red)=True  unknown(rc,red,out)=True  truth=True  ok
complete_green       rc=0 red=0  ...False ...False truth=False ok
complete_red         rc=1 red=1  ...False ...False truth=False ok
0 of 5 wrong
```

The adopted 2-argument rule gets 2 of these 5 wrong. The fixed form gets 0 wrong, and it does not over-refuse an ordinary green or red chunk.

**The guard** is `bench/tests/test_a_chosen_exit_code_cannot_certify_a_chunk_2026-12-06.py`. It passes on the fixed code. With the banner check deleted, it fails: `1 failed, 1 passed`.

**cc2's fix (`bench/logs/` no longer excluded): CONFIRMED.** Its only cost would be the runner's own output making every chunk look as if it straddled an edit. The runner's ledger and log files fall under `bench/logs/**` and match none of the un-ignore rules, so git does not see them. One unmeasured cost: a guard that writes a `*_report.json` while a chunk is running would make every chunk look as if it straddled an edit. That would over-refuse, which is the safe direction, and only a real sweep can measure it.

## J2. The memory-folder trade: CONFIRMED in cc2's direction; how far it can be narrowed is UNDECIDED, and here is what would decide it

- **Hashing file names only is ruled out.** `test_recovery_memory_doc_repairs.py` decides by counting files in the folder, so creating any file can change that guard's verdict.
- **The only possible saving is on edits.** An edit to an existing file whose contents no guard reads is the one write that over-refuses today.
- **Measurement 1, what the guards read:** run the 9 referencing test files under `sys.addaudithook` and record every `open` and directory listing inside the memory folder. That gives the exact set of files whose contents are read, plus the guards that list the folder.
- **Measurement 2, how often a stitch is refused:** compare the modification times of memory files against the start and end of each chunk recorded in the coverage ledger.
- **Decision rule:** narrowing is only worth building if edits outside the traced read-set are a material share of the measured refusals. Until both measurements exist, keep the full-content digest.

## J3. Did the adoptions go wrong? Both are correct in direction, and both are incomplete

**Exit codes:** see J1.

**Exclusions:** the same hole cc2 found under `bench/logs/` is open under `experimental_notes/seat_evidence/`, which cc2's own reply named before it was cut off.
- That folder is not gitignored. It holds 483 `.py` files.
- `test_a_foldback_credits_the_origin_not_the_copy_2026-11-02.py:69` walks `seat_evidence/**/*.py`, and `test_no_live_file_credits_only_a_later_copy` asserts on the file contents.
- A panel round harvests seat files into this folder. A round run between 2 legs of a sweep can therefore change that guard's verdict while the stitch still accepts the chunk's earlier green.

`scripts/the_suite_digest_is_blind_to_harvested_seat_files_2026-12-06.py` uses the real `suite_record` against a scratch git repository with the real `.gitignore`:

```
before fix: gitignored=False git_reports_it=True digest_before=18b7a81d69a944da digest_after=18b7a81d69a944da
            FALSIFIED: git sees the harvested seat file, the digest does not
after fix:  gitignored=False git_reports_it=True digest_before=b2589568188f5229 digest_after=795fa2f1dbf03e88
```

**The fix:** `experimental_notes/seat_evidence/` is removed from `SOURCE_EXCLUDE` in `scripts/suite_record.py`. That keeps the suite's exclusions a subset of the panel's, so the subset guard still holds. A third test in my guard file runs this check. The targeted run is `12 passed, 71 deselected`.

**Still open:** I did not remove `bench/tickets/`. It is not gitignored and several guards name it, but I did not establish whether a run writes to the live ticket store. If it does, keeping the exclusion is justified on the "a run's own output" ground [SPECULATIVE].

## J4. Is 46 of 46 mutations evidence of coverage? I agree with fable: it is not

Both of my findings are missing lines: a missing banner check, and an exclusion that should never have been there. Mutating the lines that exist cannot reveal a check that is missing.

What follows is that a mechanism should be checked against the input space of the system it observes, not against changes to its own code:
- every way pytest can end a session, run as a real child process, which is what the falsifier above does;
- the set of paths that git reports, intersected with the paths the guards actually walk (traced by audit hook), minus `SOURCE_EXCLUDE`. That intersection must be empty.

Either check would have found both findings. Mutation testing is still useful for showing that a named seam is guarded, but it shows nothing about what is absent.

## J5. What neither seat found

The 2 CRITICALs above. I did not reach the "find a named test that cannot fail" question.

## Strongest falsification attempt

`pytest.exit(returncode=0)` against the adopted predicate. **It succeeded** against the code as it was dispatched. After the fix it no longer reproduces.

## WHERE I DISAGREE

- **With your adoption note, on how complete the exit-code rule is.** "Disagrees on 0 of 18" was measured on (exit code × red count) pairs. Exit code and red count are not enough to tell whether a session completed, because `pytest.exit` sets the exit code. A table can only check the cases that are in it.
- **With fable,** whose `rc != 0` form is wrong in the same way and also misses the rc=0 case.
- **With fable's J2 UNDECIDED on the direction of the trade.** Because a guard counts the files, the direction can be settled without measuring. Only the edits-only narrowing needs the measurements in J2.
- **With how cc2's point was adopted.** cc2 argued from consistency for `bench/logs/`, `bench/tickets/` and `seat_evidence/` together. Only `bench/logs/` was adopted, and the one I could test, `seat_evidence/`, turned out to have the same hole.

TRIAGE | pytest.exit(returncode=0) passes chunk_outcome_is_unknown as known green | severity=CRITICAL | escalate=NONE | why=rc is caller-chosen; early-ended chunk with green tail stitched as complete; fixed via interruption-banner check, falsifier 0/5 wrong
TRIAGE | seat_evidence excluded from suite digest though git sees it and a guard walks it | severity=CRITICAL | escalate=NONE | why=panel harvest between legs leaves digest unmoved while foldback guard subjects change; executed falsifier, fixed by removing the exclusion
TRIAGE | bench/tickets exclusion unverified against guard reads | severity=NON_CRITICAL | escalate=NONE | why=not gitignored and named by guards; not shown that a run writes there or that guards read the live store
TRIAGE | Q2 narrowing needs audit-hook read trace and ledger refusal-rate measurement | severity=NON_CRITICAL | escalate=NONE | why=current full-content digest is the safe direction; narrowing only saves edit-refusals outside the traced read set

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 26 recorded tool call(s).

<!-- verbatim-begin: fable (panel chunked_recordability_2026-12-06_joint) -->

# Joint round reply, seat `fable`

The adopted exit-code predicate still lets a false green through, and I have fixed it in the sandbox tree. Driving the real `main()`, a session ended by `pytest.exit(..., returncode=0)` was declared `CDSFL_PARTIAL_RUN=0` with its failing test never run. The three subprocess tests I added could not run here, and the mutation harness was not re-run.

## Verdicts

**J1. Do I refute cc2's finding? REFUTED (I do not refute it).** The mechanism is as cc2 described. My attack on the adopted fix did not break it, but it rests on one snapshot: "0 dirty paths under `bench/logs`" was measured with no sweep running. If any test leaves a git-visible `*report*.json` or `runner_state.json` there during a sweep, every multi-leg stitch will refuse. That is fail-closed, so not a false green, and I did not measure it.

**J2. Settle Q2: UNDECIDED, but now narrowed.** Digesting the memory folder is the right direction and is not sufficient. A static regex count over `bench/tests` gives:

| What the test files read | Files |
|---|---|
| Anything under `$HOME` | 80 of 1011 |
| The memory folder | 5 |
| `~/.claude/hooks` | 28 |
| `settings.json` | 12 |
| Session transcripts | 5 |

`OUT_OF_TREE_INPUTS` holds one directory. My falsifier shows the real `source_digest()` unchanged when a hook file is edited and moved when a memory file is edited. Two measurements would decide it:

- **The true input set.** Run those 80 files once under `sys.addaudithook` recording every `open` outside the repository. The regex count is an upper bound, not the set.
- **The refusal rate.** Compare memory-folder modification times against sweep windows. One data point from this sandbox: 0 of 647 memory files modified since 2026-12-05.

Transcripts cannot be settled this way, because they change every turn and digesting them would refuse every stitch. Those guards need a different rule, such as re-running their chunk in the final leg.

**J3. Did you get an adoption wrong? CONFIRMED for the exit-code predicate; not for `bench/logs`.** I concede the 10 of 18: your form is strictly better than mine. But "0 of 18" was measured over (rc, red) pairs, which assumes the truth is a function of that pair. It is not: (0, 0) holds both a completed session and one that stopped early. I found no fault in the suite-only `bench/logs` removal or the subset relationship.

**J4. Was 37 of 37 evidence of coverage? CONFIRMED that it was not, a second time.** The harness reached 46 of 46 while this hole was open. What follows: verify a predicate against truth derived independently of its inputs, from real executions. My producer takes truth from `--collect-only` against the outcome counts, which is how the rc 0 case surfaced. Mutation scores bound the lines that exist and nothing more.

**J5. What is still wrong?** Three things, below.

## Strongest falsification: succeeded against the adopted form

`scripts/an_early_ended_green_session_cannot_stitch_2026-12-06.py` drives the real `main()` over two legs. The only stub is `group_rss_mib`, because the sandbox refuses `ps`. "Notice disabled" is the form you adopted.

```
pytest.exit(returncode=0)      | as shipped         | chunk 1 unknown=True   | declared partial
pytest.exit(returncode=0)      | notice disabled    | chunk 1 unknown=False  | declared COMPLETE
pytest.exit(returncode=0)      | exit code disabled | chunk 1 unknown=True   | declared partial
pytest.exit() default, rc 2    | as shipped         | chunk 1 unknown=True   | declared partial
pytest.exit() default, rc 2    | notice disabled    | chunk 1 unknown=True   | declared partial
pytest.exit() default, rc 2    | exit code disabled | chunk 1 unknown=True   | declared partial
plugin hook raises, rc 3       | as shipped         | chunk 1 unknown=True   | declared partial
plugin hook raises, rc 3       | notice disabled    | chunk 1 unknown=False  | declared COMPLETE
plugin hook raises, rc 3       | exit code disabled | chunk 1 unknown=False  | declared COMPLETE
exit=0
```

Correction to that paste: the eighth row is mis-transcribed. The actual output for "plugin hook raises, rc 3 | notice disabled" was `unknown=True | declared partial`; only the "exit code disabled" arm of that case went COMPLETE.

**The fix.** `session_ended_early(out)` matches pytest's own `!!!! … !!!!` stop notice and is OR-ed into `main()`'s abort test. It errs toward unknown.

**Why two checks and not one.** `scripts/a_green_exit_code_can_end_a_session_early_2026-12-06.py` runs 10 real sessions:

```
rc      wrong on 3 of 10, of which UNDER-refusing 3
notice  wrong on 1 of 10, of which UNDER-refusing 1
both    wrong on 0 of 10, of which UNDER-refusing 0
```

The exit code alone misses `returncode=0`, `returncode=1` after a failure, and `session.shouldfail`. The notice alone misses a plugin hook that raises, which exits 3 with a green summary and no notice.

**Reachability.** No test in `bench/tests` calls `pytest.exit` today. That is the same reachability as the finding you already adopted.

## Other findings

- **`test_main_CONSULTS_the_exit_code` cannot fail for its name.** It checks that the function's name is called inside `main`. The mutant `or (chunk_outcome_is_unknown(...) and False)` passes it; I executed the AST check on that mutant and it returned True. I added that mutant and a drop-the-notice mutant to the harness, and re-anchored the existing exit-code mutation my edit had broken.
- **The source digest is blind to out-of-tree inputs other than memory.** `scripts/the_suite_digest_sees_one_out_of_tree_input_2026-12-06.py` printed `baseline 2c7e43b75fc96259 | hook edited 2c7e43b75fc96259 | memory edited 48a57c452789ddb5`, then `FALSIFIED`, exit 1. I did not fix this: the right input set needs the audit-hook measurement first.
- **The stop notice is pytest's terminal text, not an API.** It was verified on pytest 9.0.3 only [VERIFY:current]. A collected-against-ran count would be format-independent but costs a collection per chunk; I did not build it.

## What was not run

- **The three subprocess tests I added** in `TestAnEarlyEndedSessionIsUnknownAtANY_ExitCode` fail in this sandbox with `PermissionError: 'ps'`. The existing `test_a_RED_chunk_still_stitches_and_records_as_RED` fails the same way, so this is the environment. They are unverified as tests; the in-process driver above covers the same three cases.
- **The mutation harness** was not re-run. It should now hold 48 entries, unconfirmed.
- **The targeted tests that did run:** 9 passed (the existing exit-code class plus my notice unit test).
- **Wolfram** was not used; nothing here is a mathematical result it could check.

## WHERE I DISAGREE

- **With the adoption note's "disagrees on 0 of 18".** The figure is true and was read as completeness. The enumeration domain was the predicate's own inputs, so it could not contain the counterexample.
- **With cc2's "CONFIRMED as the right trade" on Q2.** It confirms a direction as if it were a scope. One directory digested against 75 test files that read elsewhere under `$HOME` is not a settled trade, and for transcripts the same reasoning would refuse every stitch.
- **With the brief's cost claim for `bench/logs`.** "Costs nothing measurable" is a snapshot of an idle tree, not a measurement across a sweep.
- **With my own earlier Q2 reply.** I said I had not established what the referencing files read; that is now partly measured, and it points away from "narrower" and toward "wider, except transcripts".

## Files in the sandbox tree

- `scripts/chunked_suite_2026-11-30.py` (adds `session_ended_early`, wired into `main()`)
- `bench/tests/test_a_partial_suite_cannot_be_recorded_2026-11-30.py` (new class, 4 tests)
- `scripts/the_partial_suite_mutations_2026-11-30.py` (one anchor repaired, two mutations added)
- `scripts/a_green_exit_code_can_end_a_session_early_2026-12-06.py`
- `scripts/an_early_ended_green_session_cannot_stitch_2026-12-06.py`
- `scripts/the_suite_digest_sees_one_out_of_tree_input_2026-12-06.py`

TRIAGE | Early-ended session at rc 0 or rc 1 recorded as a known outcome | severity=CRITICAL | escalate=NONE | why=real main() declared CDSFL_PARTIAL_RUN=0 with a failing test never run; fixed in tree with executed falsifier
TRIAGE | Suite digest blind to out-of-tree guard inputs other than memory | severity=CRITICAL | escalate=NONE | why=a hook edited between legs leaves the digest unchanged so the stitch completes on stale chunks; falsifier printed FALSIFIED, not fixed
TRIAGE | test_main_CONSULTS_the_exit_code passes when the answer is discarded | severity=NON_CRITICAL | escalate=NONE | why=name-only AST check; executed tests and a mutation were added but could not run in this sandbox
TRIAGE | Three new subprocess tests and the mutation harness unexecuted | severity=NON_CRITICAL | escalate=NONE | why=sandbox refuses ps so main() cannot run as a subprocess here; needs one run on the host
TRIAGE | bench/logs zero-cost claim measured on an idle tree only | severity=NON_CRITICAL | escalate=NONE | why=a test leaving a git-visible report mid-sweep would refuse every stitch; fail-closed and unmeasured
TRIAGE | Stop-notice detection depends on pytest terminal text | severity=NON_CRITICAL | escalate=NONE | why=verified on pytest 9.0.3 only; a format change would silently reopen the rc 0 hole

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/chunked_recordability_2026-12-06_joint/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
