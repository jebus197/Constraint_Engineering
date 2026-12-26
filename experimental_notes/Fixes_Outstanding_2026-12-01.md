# Fixes outstanding — 2026-12-01

7 fixes agreed on the evening of 2026-12-01, **reordered on the founder's instruction** so the easiest fix to make and confirm comes first and the longest and most involved work comes last. Executed strictly 1 at a time: after each fix work stops, the result is reported, and the next does not begin until the previous one is settled.

Every figure was produced by executing a script. Proportions carry a 95 per cent interval on 2 independent routes (Wilson by SymPy and NumPy; Clopper-Pearson by SciPy and an mpmath bracketed bisection).

**On the ordering.** An arithmetic ranking model was built first and **discarded**, refuted by its own output in 3 of 7 places: it ranked by file size and raw check count, so it placed the single-marker edit 4th because that file is 2,747 lines, placed the scope wiring 3rd because it has only 3 checks, and placed the gate repair last because a 55-case selftest inflates a count although those 55 run in 1 command. The order below ranks by **size of the change to be authored** and **whether it touches a live hook or the commit gate**.

| New | Was | Issue | Scale | Certification criterion |
|---|---|---|---|---|
| 1 | 4 | B307 raised as a work entry during a freeze | 1 marker, no code | Open count falls by exactly 1; ticket survives |
| 2 | 5 | A gate refuses for a reason no longer true | 333-line hook | Gate matches runner on all 5 forms; inode shared |
| 3 | 3 | 0 of 19 advisory sections carry a verdict | 3 docs, 19 verdicts, no code | Checker itself reports them adopted |
| 4 | 2 | 28 of 100 open entries await a ruling not owed | 28 judgements, no code | Classifier re-run; every move names its category |
| 5 | 6 | Half the best-practice gate's refusals were wrong | 690-line live hook | 9 pass, 8 still refuse, 55-case selftest green |
| 6 | 7 | The scope predicate exists and nothing calls it | 942 lines, 2 files | Off-path refused **and** on-path admitted |
| 7 | 1 | The commit board cannot resume from a failure | 1,586-line commit gate | Partial board pauses; position matches; resume runs tail only |

---

## 1. B307 was raised as a work entry during a freeze *(was 4)*

Smallest item. No code. 2 checks.

**Issue.** B307 (the best-practice gate reached by 0 committed tests) is a non-blocker. Under the freeze agreed 2026-11-29 it belonged in the ticket store only. Ticket `pf:36af333d1ac0` exists, so the finding is recorded twice — correctly as a ticket, wrongly as an entry that then appears in the per-turn line and in the 100.

**Fix.** Withdraw the entry, reason recorded. Leave the ticket untouched: the finding is real and its 4 defects were genuinely found and fixed.

**Test.** 1 state marker changed. Entry count read before and after by executing the parser (before: 451 entries, 100 open). Ticket store read from a fresh instance to confirm survival.

**Certified when** the open count falls by exactly 1, the ticket is still open, and no other entry was altered.

## 2. A gate refuses for a reason that is no longer true *(was 5)*

Small change to a 333-line hook. 5 command forms to verify.

**Issue.** `hooks/chunk_the_board.py` refuses a chunked run claiming it "will sweep every chunk recording failures instead of PAUSING at the first one", advising `CDSFL_CHUNK_STOP_ON_FAIL=1`. Executing the runner's own expression shows a bare launch already pauses — the default is `1`. The reason is false of the current runner and the remedy sets what is already set. Recorded as B300 (cy's pause half).

**Fix.** Correct the message to state something true; retain a genuine check that fires only where pausing is actually disabled, otherwise silent.

**Test.** The runner's parsing expression executed under a bare environment and each of the 4 falsy values; the gate then driven with each form and its decision compared against real behaviour. Edited **in place**, not by replace-and-rename, because the file shares an inode with its repository copy; inode checked before and after.

**Certified when** the gate agrees with the runner on all 5 forms *including those it must still refuse*, and hook and repo copy still share 1 inode.

## 3. 19 advisory sections carry no verdict *(was 3)*

No code and nothing can break, but 3 documents to read and 19 verdicts to write.

**Issue.** The adoption checker requires a verdict per numbered section. Across the 3 advisories reported unadopted there are 19 sections (8, 8, 3) and 0 verdicts — 0.000000, Wilson [0.000000, 0.168179], Clopper-Pearson [0.000000, 0.176467]. The advisory titled *Layered Testing and Board Policy* holds 8 of them and has no assessment file at all.

**Fix.** 1 assessment file per advisory, 1 heading per section, each carrying ADOPTED / REFINED / REFUTED / DEFERRED with reasoning, written against the advisory text rather than from memory of it.

**Test / certified when** `scripts/which_advisories_are_unadopted_2026-11-26.py` itself reports them adopted and its derived section count matches the verdicts written.

## 4. 28 entries await a ruling that is not owed *(was 2)*

No code, but 28 separate judgements.

**Issue.** 28 of 100 open entries classify as awaiting the founder — 0.280000, Wilson [0.201397, 0.374880], Clopper-Pearson [0.194794, 0.378667]. Only 4 categories are his: computationally irreducible, safety, legal or ethical, and a fundamental change to how CDSFL works as a whole. His instruction of 2026-11-29 states any non-blocker can go to the orchestrator experiment instead.

**Fix.** Test each of the 28 against those 4 and against B20-blocking; anything that is neither goes to the experiment as input, entry closed with the disposition recorded.

**Test / certified when** the new count is produced by executing `scripts/how_many_decisions_actually_need_him_2026-11-01.py` (before value pinned at 28), not counted by hand, and every item moved carries a written reason naming the category it failed.

## 5. Half the best-practice gate's refusals were wrong *(was 6)*

Predicate change inside a 690-line live hook; 17 recorded inputs to replay plus a 55-case selftest.

**Issue.** The refusal ledger of `hooks/material_impact_gate.py` holds 18 rows, 9 triaged FALSE_POSITIVE — 0.500000, Wilson [0.290310, 0.709690], Clopper-Pearson [0.260191, 0.739809]. All 9 are over-refusals; 0 under-refusals. 5 of the 9 share 1 cause: text naming a launcher script inside a test fixture read as an attempt to launch it.

**Fix.** Address the shared cause so a mention inside a fixture is distinguished from an actual invocation. The predicate guarding the experiment's launch is **not** weakened — the single error here with an irreversible consequence.

**Test / certified when** the 9 now pass, the 8 still refuse, and the 55-case selftest is green — all 3 together, with correct refusals unchanged at 8. Inode checked, per fix 2.

## 6. The scope predicate exists and nothing calls it *(was 7)*

Wiring a 37,619-byte module into a live hook; 942 lines across 2 files; both directions must be proven.

**Issue.** `bench/on_path.py` holds 37,619 bytes of working scope logic including `partition()` and `blocks_the_run_or_blocked()`. **0 of 17 wired hooks reference it** — 0.000000, Wilson [0.000000, 0.184318], Clopper-Pearson [0.000000, 0.195064]. The freeze gate meant to call it does not exist: drafted, refuted by a free panel on 11 points, never landed. Consequently nothing mechanically prevented the error in fix 1. This is an addition nothing reaches — the failure mode `additive-standard` exists to catch.

**Fix.** Wire the existing predicate so an off-path work entry is refused, printing the ticket command as its remedy. The refuted draft is **not** rebuilt from itself; its 11 defects are the brief for a later rework, which is a separate item.

**Test / certified when** an off-path finding is refused, an on-path finding is **admitted**, and the refusal reads back from the audit ledger with its rule and reason. The admission case matters — a gate that refuses everything is not working.

**Dependency.** Follows fix 5 and must not precede it: a second refusing gate stacked on a 0.500000 false-positive rate doubles friction without doubling protection.

## 7. The commit board cannot resume from a failure *(was 1)*

Largest and most involved: it changes the commit gate itself, 1,586 lines, and its test requires running a partial board.

**Issue.** The commit gate has 0 chunking and 0 resume logic, so every refusal costs a full re-run of all 364 guards. Across 151 recorded boards: 106.461 h total, of which 80 were re-runs immediately following a refusal, costing 60.312 h (bootstrap 95 per cent [52.985, 68.259] h, 20,000 resamples). Refusal-driven re-runs: 80 of 151 = 0.529801, Wilson [0.450444, 0.607680].

**Fix.** Record the failing guard and resume from it after repair. 1 full un-chunked pass still runs before any landing commit, so the gate continues to certify that all 364 guards import and execute together in a single process. The gate is not weakened; only the loop around it stops paying full price.

**Test — method specified by the founder, 2026-12-01.** A partial board of approximately 25 per cent (18 of 74 chunks, approximately 91 of 364 guards) establishes whether the existing chunking and pause behaviour work as specified, at roughly a quarter of the cost. A guard inside that range is then deliberately failed, the recorded position read back and compared against the known position, the guard repaired, and the run resumed; the executed set compared against the expected tail.

**Certified when** all 3 hold: the partial board pauses where expected, the recorded position matches, and the resumed run executes the tail and not the whole list. A full un-chunked pass over all 364 is still required before a landing commit, but is not part of certifying this fix.

**Honest limit.** 60.312 h is a ceiling, not a prediction. A resume still re-runs from the guard that failed onward, and the position of past failures was never recorded, so the true saving lies between 0 and the ceiling and cannot be derived from existing data.

**STATUS: COMPLETE AND CERTIFIED 2026-12-05, and the fix carried 2 defects of its own that its own falsification found.** All 3 certification conditions hold together: the partial board paused where expected; the recorded position matched the known position on 3 separate legs, at chunks 9, 11 and 14; and the resumed run executed the tail, the final leg reporting `chunks executed: 14 onwards` and closing chunks 14 through 18 at `SUITE_EXIT=0`.

**The 2 defects in the fix, neither found by running it.** `scripts/chunked_suite_2026-11-30.py` writes its `=== RUN ... ===` marker inside `faillog()` on first open, and `faillog()` was called only when a chunk FAILED, so a clean run appended nothing and `cy_resume_2026-12-01.failures()`, which scopes to the LAST marker, kept returning the previously paused chunk. With a stale position at chunk 9 and a fresh break at chunk 3, `CDSFL_CHUNK_START=auto` would answer 9 and SKIP chunks 1 through 8 — the UNDER-verifying direction that `CDSFL_CHUNK_START=auto` exists to close. The repair introduced the 2nd: the marker was written and never flushed, so it sat in the text buffer. Measured live during leg 2e of the 25 per cent board test: **0 bytes** on disk with the handle open, **54** after an explicit `flush()`. A killed run lost the marker entirely, and `cy` pauses and kills runs by design. Both fixed; the flush sits at `scripts/chunked_suite_2026-11-30.py:319`.

**Evidence.** `bench/tests/test_the_gate_failure_is_a_resume_point_2026-12-05.py` — **42 passed, exit 0**, 6 tests new. `scripts/the_resume_point_mutations_2026-12-05.py` — **17 of 17 mutations turned the guard RED**, all 4 mutated files restored byte-identically; 7 of the 17 are new and target the marker (never written, written-but-unflushed, stamp removed, stamp made conditional, stamp moved ahead of the gate's refusals, handle re-stamped per call, stamp moved to import time).

**2 of the new tests were themselves wrong, and tools caught both, not reading.** `test_importing_the_producer_writes_no_log` was VACUOUS: it probed a path the producer never writes, because `FAILLOG_DIR` is derived at import from `CDSFL_CHUNK_LOGDIR` (producer line 277), so adding an import-time write left it passing at exit 0. It now sets that variable before importing and asserts the derivation, and the same mutation turns it red — `the passing input cannot test a defence`. `test_the_stamp_is_unconditional_and_follows_every_refusal` asserted `len(calls) == 1` and went RED ON CORRECT CODE: `main()` legitimately holds 2 call sites, the stamp at line 879, which runs whatever the outcome, and the per-failure row writer at line 818 under `For`+`If`, which must be conditional. It now asserts the property — at least 1 ungated call, every ungated call after the last `return 2` — rather than a count: `derive the anchor, never the expectation`.

**LIVE, in situ.** A clean completing run left a start-of-run marker with **0 rows beneath it**, after which `auto` answered chunk **1** with *"FULL re-run, not a resume"*, confirmed on both the reader and the runner's own resolver. Ticket `pf:758fcc2d7daf`, the chunked run marker stamped on first failure, is CLOSED as FIXED with that verification recorded.

**A cost observed and NOT explained.** Chunk 16 of 18 took 977.39 s for 31 tests against chunk 15's 15.66 s for 43; both `rc=0`, so this is cost and not failure. **Total-time ratio 62.413155, per-test ratio 86.573085** — different quantities, and the first version of the ticket mislabelled one as the other. The obvious explanation is REFUTED: 2 uncached `_annotations()` call sites account for 106.410000 s = **0.108872** of the chunk, and a prediction of about 120 s for the whole chunk was wrong by a factor of 8.144917 (mpmath and SymPy agreeing to 0.000e+00). About 0.89 is unattributed and no claim is made about where it sits; attributing it needs the board's own `--durations` table, which is generated and deleted on every board run. Recorded as `pf:6e0ed65fd786` against B218, the board's per-guard cost growing with every measurement, and deliberately NOT worked.

## After the 7

3 steps remain to reach the start of the orchestrator experiment: the joint panel round the dispatcher is already owed, 1 full board over the settled tree, and 1 commit on the branch with no merge to main. The experiment itself is not launched without explicit instruction.

### A finding that changes what that full board certifies, raised before it is run

**7 of the 8 guard files touched during these 7 fixes are not named in `hooks/pre-commit`**, so they are not on its 366-file board and gate nothing. Measured on 2 independent routes agreeing on **8 of 8**: `chunked_board_2026-11-30.board_files()`, which regex-scans the hook, and a direct substring search of the same file. `git config core.hooksPath` resolves to the repository's own `hooks/`, so that file IS the hook that runs and there is no installed-copy split to explain it. All **5** guard files created during these fixes are absent — including `test_the_gate_failure_is_a_resume_point_2026-12-05.py`, which certifies fix 7 — along with 2 modified files.

**No confidence interval is quoted on 7 of 8, deliberately.** Those 8 are the COMPLETE enumeration of the guard files this session touched, not a sample from a frame, so an interval has nothing to describe. The same applies to 17 of 17 mutations.

**Why it matters now.** The full board immediately before B20, the bounded-orchestrator run, is what certifies the harness, and as things stand it would pass without executing a single one of this batch's 7 repairs. A green pre-B20 board is therefore a weaker statement than it appears.

**Why it is not fixed here.** Naming a file in `hooks/pre-commit` changes when a live gate refuses, and the standing rule sends any such change to the free panel regardless of size — and that panel round is the next step in the agreed sequence. The class is already on record at B207, a reader parsing a durations table the board never emits, which notes that a guard off the gate's list is invisible to the board; what is new is the count, 7 of 8, and that it covers this whole batch. Filed as `wr:3222eed3b858`, CRITICAL, declaring it blocks B20.

**The cost, stated as the reason for caution rather than against acting.** The full suite is 1007 guard files x 16.884 s = **4.7228 h**; 7 more add **118.188 s** to every later run, for ever, which is **0.006951** of 1 suite run (NumPy and mpmath agreeing to 8.882e-16). The board is a different and smaller instrument than the suite and its own per-file cost has not been measured, so no figure is quoted for it.

### Documentation parity gap, recorded not fixed

This markdown twin carried **0 STATUS blocks** for any of the 7 fixes until fix 7's was added above, while the spoken companion on the Desktop carried 6. The outcomes of fixes 1 through 6 are therefore still absent from the versioned record, which is the surface a third party reads. Recorded rather than back-filled here, because re-rendering 6 outcomes is a separate body of work from certifying fix 7.

---

Written under CDSFL note standard v2.0.
