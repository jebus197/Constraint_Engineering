# 89 problems, 7 causes: the 360-guard naming run of 2026-11-26

A full run of all 360 guards declared on the commit gate returned 89 problems — 39 failed tests and 50 errors — across 1 hour 51 minutes 40 seconds of wall clock. This note records what those 89 problems were once grouped by **cause** rather than counted, and what was done about each group.

77 of the 89 shared a single cause. The remaining 12 were 6 separate defects. 2 further defects were found along the way that no failing test named at all.

## The run itself

The run used a per-test time cap of 1286 s rather than the project's usual 300 s. The reason is mechanical: when the pytest timeout plugin fires it aborts the whole session, so the summary naming the failures is never printed. An earlier run that night died that way and hid 4 failures behind a row of dots. Raising the per-test cap for this one naming run let the session reach its summary, which is what made the grouping possible.

Result: **39 failed, 5916 passed, 39 skipped, 2 xfailed, 50 errors in 6700.47 s**.

## The dominant cause: 77 of 89

Of the 15 distinct files holding failures, 8 read `scripts/morning_report_build_2026-10-12.py` or the authored-detail file it consumes. The generator was exiting **3**:

```
NO AUTHORED DETAIL for a live item: task:B276
NO AUTHORED DETAIL for a live item: task:B277
```

Entry B276, the advisory assessment, records a reading of 4 advisory documents against the live tree. Entry B277 records a duplicated census producer that 2 guards were each paying 306.47 s for. Both were added earlier the same day. Authored detail had been written for the entry before them — B275, the discussion of making the orchestrator a bounded model — and then the next 2 entries were added without theirs and without regenerating.

That is 2 recorded lessons repeating in 1 night: `a_new_entry_fails_33_guards_away` and `regenerate_the_derived_file_after_every_edit`.

Authoring detail for both and regenerating was a single fix. Re-running the 28 affected files returned **12 failed, 424 passed, 6 skipped, 0 errors in 1239.32 s** — so 1 fix cleared **50 of 50 errors and 27 of 39 failures**.

## The 6 remaining defects

### 1. A memory pointer 19 characters too long — 2 failures

The `MEMORY.md` entry for the report-quoting-his-comment lesson ran 169 characters against a stated 150 limit. Shortened to 148 with the lesson and both figures kept.

### 2. 6 of 9 actuator citations drifted +182 lines — 3 failures

A clean single-delta block shift caused by edits above them in `bench/reference_runner_v3.py`. `scripts/repoint_the_actuator_citations_2026-11-09.py` exists for exactly this and correctly keeps the 2 duplicate `sys.exit(42)` sites distinct, at 22153 and 22223, rather than collapsing both onto the first match. The remedy was run instead of the arithmetic being redone by hand. Guard then reported 28 passed.

### 3. 8 producers and 11 scripts reached by nothing — 3 failures

A new guard, `bench/tests/test_the_new_producers_actually_execute_2026-11-26.py`, **executes** the 7 runnable producers and asserts each one's own headline appears in its stdout — because exit 0 alone is a rubber stamp. This matters because the ratchet's own reached predicate is `p.stem in txt`, a **substring**: a file merely naming all 8 in a comment would have turned it green while running nothing.

The 11 scripts are all mutation harnesses. Every one invokes pytest **and** writes to files, checked by reading all 11. Executing any 1 from inside the suite would recurse into pytest and mutate the live tree while a board reads it. The project had already settled this case on 2026-11-02: an exemption pinned for 4 such harnesses was reported STALE within minutes because a sibling guard asserted each one's reason, and the recorded conclusion is that *a test asserting a property of a script reaches that script*. That precedent was followed rather than the pin widened.

Reachability: **887 of 899 = 0.986652**, Wilson [0.976814, 0.992348] → **899 of 899 = 1.000000**, Wilson [0.995745, 1.000000], Clopper-Pearson [0.995905, 1.000000] — 1 population on both sides, and the guard closes **12** scripts: the 11 harnesses plus `scripts/how_big_must_the_lean_pool_be_2026-11-26.py`.

> **This pair was first reported as 887 of 898 rising to 898 of 898, and those are 2 different populations.** Staging the lean-pool producer grew the tracked script set from 898 to 899 *between* the 2 measurements, so the 2 sides were divided by different denominators and the closed count read 11 instead of 12. Re-measured on 1 population by `scripts/the_2026-11-26_batch_figures.py --reach`. The superseded pair is named here because a reader who remembers it needs to see which side moved.

> **The first version of that tuple reached nothing while 36 tests passed.** It held bare stems and built each path with an f-string, so the literal filename appeared nowhere in the file's text. The 2 ratchets match different forms of the same path: the dated-producer surveyor tests `p.stem in txt`, which has no extension, and `scripts/scripts_are_reached_2026-09-11.py:281` tests `pathlib.Path(s).name in t`, which carries it. A stem is not a name — `a_prefix_is_not_an_identity` in a new coat. Staging was also required before any of it counted, because reachability is decided over `git ls-files`.

### 4. 2 cited run logs recoverable only on this machine — 2 failures

The severity-bounds completion signal and the study-run1b console log, taking the unrecoverable set from 21 to 23. `bench/logs/**` is excluded by `.gitignore:48`, so the guard's preferred remedy is a mirror. Both were copied to `experimental_notes/evidence/cited_run_logs_2026-11-02/` and verified byte-identical by SHA-256 at 635 and 126,737 bytes; the resolver now reports `identical: True` for both.

They were filed under an accurately named group rather than the `panel_records_` prefix `dest_for` would have produced, because a run log filed as a panel record is `a_label_prefix_can_break_a_name_contract`.

### 5. The turn roster at 4026 characters against a typed 4000 — 1 failure

*(4026 was the measurement at 70 open entries; at 71 it is 4085. The producer re-executes it.)*

The bound was the defect. The roster emits 1 row per OPEN entry at a fixed 9 words, so its length grows linearly with the backlog it exists to describe — and the guard refused *because* the backlog grew. Raising the number is the treadmill `scripts/cdsfl_sv.py:commit_timeout` names in its own docstring.

`open_roster` now narrows the descriptor width from 9 words down to a floor of 3 until the whole roster fits, and drops rows only if even the floor overflows — in which case it **states** how many it dropped.

| descriptor width | roster length | fits 4000 budget |
|---|---|---|
| 9 words | 4085 | no |
| 8 words | 3682 | yes |
| 3 words (floor) | 1670 | yes |

71 open entries fit at 8 words with all 71 rows present. The floor costs 1670 characters at 23.52 per entry, so the budget holds about 170 entries before anything is dropped. The table moved from 4026 / 3630 / 1643 at 70 entries because entry B278 itself took the open count to 71, and `scripts/the_2026-11-26_batch_figures.py` re-executes the roster at every width. The guard now reads the budget *from* the producer so the 2 cannot drift, pins the constants against being loosened, and **executes the drop branch** against a synthetic 600-entry list — a branch no test reaches is the addition-nothing-reaches half of `additive-standard`.

### 6. A reader's 60.0 s bound outgrown, and the obvious explanation refuted — 1 failure

The call pins `--since 2026-10-30`, so the window it requests lengthens by a day every day. A workload growing with the calendar looked like the whole story. It is not:

| window | cost | items returned |
|---|---|---|
| 4 days back | 61.46 s | 25 |
| 10 days back | 61.70 s | 40 |
| 27 days back | 61.93 s | 184 |

The reader scans every response file before filtering, so the window is nearly free and the **corpus** is the cost. A relative window would have changed nothing.

The bound is now 2 numbers, each derived:

- a ceiling of **100 s**, being 1 third of the 300 s timeout a shelling guard carries — the requirement the test exists for;
- **10.0 s per MB** against a measured **2.51 s per MB** over the 127 response files and 24.52 MB the reader processes, a factor of 3.98 — the sensitivity half. A return to per-annotation re-splitting is measured in the sibling test at 4.8563 ms against 0.0310 ms cached, a factor of 157, and would breach 10 s/MB many times over.

## 2 defects no failure named

**(a) A script raising `SystemExit` at import.** `scripts/file_against_an_entry_2026-11-26.py` called `answer_help` at module level. That helper reads `sys.argv` when no argv is passed, so a module-level call raises `SystemExit(2)` for any importer whose argv it does not recognise — which is every test that execs it, because pytest's argv carries the test paths. Measured by `scripts/the_2026-11-26_batch_figures.py` **after** the repair: **255 of 279** scripts calling that helper place it inside a def or the `__main__` guard, 0.913978, Wilson [0.875198, 0.941514], and **24 of 24** module-level callers are dated 2026-11-25 or 2026-11-26, Wilson [0.862024, 1.000000]. The pre-repair reading was 252 of 278 with 25 at module level; the 2 differ because this fix moved 1 call and added 1 script, so the producer is the authority. Module level is the anomaly, not the convention. Moved under the guard and verified both ways: `--help` still answers with a usage line, and the module now imports cleanly under a foreign argv.

**(b) A refusal unreachable for the only spelling anyone types.** `scripts/dev_board_2026-11-26.py` refuses `-p no:cacheprovider`, because that flag disables the plugin defining `--lf` and `--stepwise`. The flag splits across argparse: `-p` is an unknown optional and lands in `rest`, while `no:cacheprovider` is a bare token and lands in `paths`, because `paths` is `nargs="*"`. The check scanned `rest` alone, so the flag fell through, pytest exited **4** on a non-existent path, and the tier silently did not refuse. That is `the_passing_input_cannot_test_a_defence`. It now scans both lists; both spellings refuse with 2, and the glued form `-pno:cacheprovider` is guarded too.

## 2 of my own predicates were wrong

Both failed inside the new guard rather than in use, which is the point of writing the guard first.

- The `--help` test first asserted that the words `passed` and `failed` are absent from stdout. `--help` prints the module docstring, which discusses `lastfailed` and the board in prose, so both are present with no board run. A word the subject legitimately writes is not evidence of execution; the predicate was replaced with the run marker the script prints immediately before invoking pytest.
- The synthetic 600-entry list first parsed as **0** open entries, because `MARKER` requires a `status:` field the fixture omitted. Caught by the precondition written before the assertions that mattered — `a_falsifier_on_a_satisfied_precondition_proves_nothing` doing its job.

## Where this leaves the gate

The number of guard files the commit gate is told to run went from 360 to 361, verified by **executing** the shell parse of the `GUARDS` assignment rather than grepping the hook: 361 entries, 0 non-path, 0 duplicates, 0 missing on disk, spanning lines 366 to 727.

Each of the 7 fixes was verified by running its own guard after it, and the 28-file cluster confirmed the dominant cause was cleared. What remains is a full re-run of all 361 guards now the last 2 fixes have landed.

---

Written under CDSFL note standard v2.0.
