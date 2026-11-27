# The free panel round on the 89-problem batch

Record written 2026-11-27T03:17:56+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

WHAT WAS REVIEWED. 10 repairs, labelled R1 to R10, assembled from the 89 problems the 360-guard naming run returned on 2026-11-26. The round put every one of them up to be broken rather than confirmed. 2 free seats were dispatched, cc2 and fable, with no compelled convergence.

WHAT THE SEATS FOUND, AND IT WAS NOT A ROUND THAT CONFIRMED THE WORK. fable returned a verdict per repair: R3 unsound as dispatched, R4 sound for the wrong reason, R7 sound in its ceiling but carrying a second bound that is unreached, R10 sound in itself but the cause of R3's failure, R1 and R2 unverifiable inside a sandbox, and R5, R6, R8 and R9 sound. 7 defects were found in total, 0 were escalated, and all 7 were reproduced by execution before any of the seats' code or reasoning was adopted.

THE FINDING THAT CHANGED HOW THE BATCH WAS CLOSED. fable's central disagreement was that a batch whose closing measurement predates its last edit has no closing measurement. The 361-guard run that returned 4 failures had been taken before the final dead-switch repair landed, and that repair inserted 23 lines into the one file whose line numbers a set of actuator citations index. All 7 citations moved by exactly 23 and a declared guard was failing while the written record said the batch was green. The repointer confirmed 7 citations moving with a single distinct delta of 23, and the guard went from 3 failures to 28 passes. Every closing measurement since has been taken after the last edit, including after the record itself.

THE 2 FINDINGS INSIDE THE GUARD WRITTEN TO PREVENT THAT CLASS OF DEFECT. First, an exemption predicate asserted that 11 mutation harnesses each invoke pytest and write files, and asserted it by searching source text. fable showed that an inert file satisfies both halves, since a docstring mentioning pytest and naming a copy function passes a substring search without calling anything. It was replaced with a syntax-tree walk and verified in both directions. Second, the test added to pin that repair was itself nearly vacuous: it deleted the matching lines, which broke the parse for 10 of the 11 harnesses so they were skipped, leaving 1 actually exercised. Renaming the literal instead keeps each module valid, and 49 tests now pass with 0 skipped against 39 passed and 10 skipped before.

THE COMPOSABILITY FINDING. 1 repair shipped 2 bounds where 1 dominates. A constraint solver returns unsat for any run that passes the time ceiling while breaching the per-megabyte rate at a corpus of 10 megabytes or more, so the rate bound could never fire; at the live corpus size of 24.52 megabytes the largest rate a passing run can show is 4.078303 seconds per megabyte on exact rationals. fable declined to remove the bound without a committed measurement, which is the project's composability standard applied correctly by a seat rather than by the assistant. The measurement now exists and the bound is gone. The surviving ceiling was then found to sit below an allowance adjusted cost: an allowance of 3.207394 taken from the guard's own history puts that cost at 197.45 seconds against a 100 second ceiling and a 180 second subprocess cap, so under contention the test would have errored rather than failed. That allowance is NOT a measured load factor, which was established on the 27th of November 2026 and is recorded as entry B283: the figure 982.97 seconds was a manual unloaded run of 2 test files and 306.47 seconds is a producer script, so the ratio divides 2 unloaded numbers of 2 different subjects. Measuring the same test alone gives 980.86 seconds, and 980.86 divided by 982.97 is 0.997853. The limits are therefore unjustified in their stated reason though not refuted in value, and they are left unchanged rather than re-chosen. The 3 limits are now ordered with an assertion so a slow run always names the bound it breached.

WHAT WAS DONE WITH THE FINDINGS. All 7 were reproduced and fixed, and the record of each sits in entry B280 of the master task list. 3 items were recorded and deliberately not fixed: 2 repairs are unverifiable inside a sandbox, a stored suite record is stale and would refuse a paid round, and an environment variable carrying a cache-provider flag escapes the development tier's refusal.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# PANEL BRIEF — the 2026-11-26 batch: 89 board problems reduced to 7 causes


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `experimental_notes/data/morning_report_decisions.json` | `8c165ea8ab370959` | 357750 | 2026-11-26T19:51:12+00:00 |
| `scripts/morning_report_build_2026-10-12.py` | `a25ec369302e7fc0` | 107722 | 2026-11-26T09:57:26+00:00 |
| `bench/tools/cy_actuator_2026-11-03.py` | `1bda3b61dd9a6493` | 18331 | 2026-11-26T15:46:08+00:00 |
| `scripts/repoint_the_actuator_citations_2026-11-09.py` | `36ffd5c5ec344c5d` | 5384 | 2026-11-10T02:42:56+00:00 |
| `bench/tests/test_the_new_producers_actually_execute_2026-11-26.py` | `1e96bd157d982db9` | 17244 | 2026-11-26T19:09:01+00:00 |
| `scripts/task_list_markers.py` | `27d7c516e1fd32fa` | 64180 | 2026-11-26T16:23:01+00:00 |
| `bench/tests/test_an_entry_code_never_travels_alone_in_chat_2026-11-10.py` | `8ec2825fa5026fbc` | 17825 | 2026-11-26T16:24:19+00:00 |
| `bench/tests/test_a_png_named_md_is_not_his_writing_2026-11-03.py` | `4ebd19eb23759475` | 14215 | 2026-11-26T16:30:51+00:00 |
| `scripts/file_against_an_entry_2026-11-26.py` | `5087534d7081d71c` | 6126 | 2026-11-26T15:43:33+00:00 |
| `scripts/dev_board_2026-11-26.py` | `7d032d46ecb301c4` | 7259 | 2026-11-26T15:49:20+00:00 |
| `scripts/the_2026-11-26_batch_figures.py` | `67f092fc32b2b9cc` | 16641 | 2026-11-26T19:14:09+00:00 |
| `scripts/what_the_domain_cut_changes_on_the_archive_2026-11-26.py` | `b812bc9975df4bcf` | 5922 | 2026-11-26T03:53:50+00:00 |
| `experimental_notes/CDSFL_MASTER_TASK_LIST.md` | `f727621abc1190ed` | 2627510 | 2026-11-26T19:51:12+00:00 |
| `resources/MEMORY.md` | `d59dab114e134ad1` | 11108 | 2026-08-15T14:28:29+00:00 |
| `scripts/how_big_must_the_lean_pool_be_2026-11-26.py` | `e4c9d7eb45b597f4` | 9417 | 2026-11-26T14:37:10+00:00 |
| `scripts/mirror_panel_records_2026-09-11.py` | `6762316cde42543e` | 14749 | 2026-09-21T00:07:58+00:00 |
| `bench/tests/test_help_is_answered_2026-09-11.py` | `3817f82bf39bd1df` | 13736 | 2026-09-11T05:44:20+00:00 |
| `bench/tests/test_the_domain_cut_enforcement_can_be_turned_on_2026-11-26.py` | `8cba1c1aab36b565` | 7114 | 2026-11-26T19:49:24+00:00 |
| `bench/evidence.py` | `4fc68ae431ce6f34` | 52925 | 2026-11-26T04:34:10+00:00 |
| `bench/convergence_location.py` | `2ed6bc3e965a082a` | 68793 | 2026-11-26T04:34:10+00:00 |
| `bench/ordinal_gate.py` | `593f3eb29a0d683f` | 10093 | 2026-11-26T05:04:57+00:00 |
| `scripts/scripts_are_reached_2026-09-11.py` | `982db48da5c85f10` | 17462 | 2026-11-03T11:39:16+00:00 |
| `scripts/the_unreached_producer_debt_is_not_todays_2026-11-08.py` | `d30148b8f580ea56` | 6928 | 2026-11-10T17:12:30+00:00 |
| `scripts/resolve_cited_evidence_2026-09-11.py` | `5e2eada1e9191da4` | 9084 | 2026-10-28T22:12:55+00:00 |
| `scripts/note_vagueness_lint.py` | `f957736fe1ddabe0` | 107774 | 2026-11-26T05:04:51+00:00 |

## REQUIRED SECTION 1 — The question

**Is any of the 9 repairs listed below unsound, unreached, or sound for the wrong reason — and which single one is most likely to be wrong?**

Everything below was done in one session on 2026-11-26 and is STAGED BUT NOT COMMITTED in `/Users/georgejackson/Developer_Projects/Constraint_Engineering`. Read the actual files. Do not treat this brief's description as the evidence; it is the claim you are testing.

Artefacts under review, by path:

- `experimental_notes/data/morning_report_decisions.json` and `scripts/morning_report_build_2026-10-12.py`
- `bench/tools/cy_actuator_2026-11-03.py` and `scripts/repoint_the_actuator_citations_2026-11-09.py`
- `bench/tests/test_the_new_producers_actually_execute_2026-11-26.py` (NEW, 282 lines)
- `scripts/task_list_markers.py` (`open_roster`, `ROSTER_CHAR_BUDGET`, `ROSTER_MIN_TITLE_WORDS`)
- `bench/tests/test_an_entry_code_never_travels_alone_in_chat_2026-11-10.py`
- `bench/tests/test_a_png_named_md_is_not_his_writing_2026-11-03.py`
- `scripts/file_against_an_entry_2026-11-26.py`
- `scripts/dev_board_2026-11-26.py`
- `experimental_notes/evidence/cited_run_logs_2026-11-02/`
- `hooks/pre-commit` (the `GUARDS` assignment, lines 366 to 727)

### The starting and ending measurements

All 360 declared guard files, run with a 1400 s per-test cap because pytest-timeout aborts the whole SESSION when it fires and the project's global cap is 300 s, so the FAILED summary never prints:

**39 failed, 5916 passed, 39 skipped, 2 xfailed, 50 errors in 6700.47 s.**

After the repairs, the same 361 files:

**4 failed, 6052 passed, 27 skipped, 2 xfailed in 6908.64 s** — and those 4 were caused by adding the new entry B278 itself. Both remedies the guards named were then run and their 40 tests pass.

### Declared figures — these are RE-EXECUTED before this brief is dispatched

Every figure below is declared against the producer that prints it, so the
dispatcher re-runs it rather than trusting this prose. That mechanism found 3
drifts in this batch's own reported numbers: the reachability pair had mixed 2
populations, the roster figure predated this batch's own new entry, and the
`answer_help` share predated the repair.

<!-- NOTE: the 4 ROSTER figures are deliberately NOT declared. They move with
     every task-list edit -- entry B279 took the open count from 71 to 72
     within the hour and the validator REFUSED this brief over 23.52, which is
     the mechanism working. A figure that changes with the state it measures
     cannot be a declared constant; run
     `python3 scripts/the_2026-11-26_batch_figures.py` for the current widths. -->
<!-- figure: generator share of the failures | scripts/the_2026-11-26_batch_figures.py | 0.692308 -->
<!-- figure: Wilson lower on that share | scripts/the_2026-11-26_batch_figures.py | 0.535787 -->
<!-- figure: Wilson upper on that share | scripts/the_2026-11-26_batch_figures.py | 0.814341 -->
<!-- figure: share of all 89 problems cleared | scripts/the_2026-11-26_batch_figures.py | 0.955056 -->
<!-- figure: answer_help placed inside a def or main guard | scripts/the_2026-11-26_batch_figures.py | 0.913978 -->
<!-- figure: Wilson lower on the answer_help share | scripts/the_2026-11-26_batch_figures.py | 0.875198 -->
<!-- figure: seconds of the before run | scripts/the_2026-11-26_batch_figures.py | 6700.47 -->
<!-- figure: seconds of the after run | scripts/the_2026-11-26_batch_figures.py | 6908.64 -->
<!-- figure: reader megabytes processed | scripts/the_2026-11-26_batch_figures.py | 24.52 -->
<!-- figure: reader seconds at the 4-day window | scripts/the_2026-11-26_batch_figures.py | 61.46 -->
<!-- figure: reader seconds at the 27-day window | scripts/the_2026-11-26_batch_figures.py | 61.93 -->
<!-- figure: reached before the new guard | scripts/the_2026-11-26_batch_figures.py | 0.986652 -->
<!-- figure: Wilson lower on reached before | scripts/the_2026-11-26_batch_figures.py | 0.976814 -->
<!-- figure: Wilson upper on reached before | scripts/the_2026-11-26_batch_figures.py | 0.992348 -->
<!-- figure: reached after the new guard | scripts/the_2026-11-26_batch_figures.py | 1.000000 -->
<!-- figure: Wilson lower on reached after | scripts/the_2026-11-26_batch_figures.py | 0.995745 -->
<!-- figure: Wilson upper on the answer_help share | scripts/the_2026-11-26_batch_figures.py | 0.941514 -->
<!-- figure: Wilson lower on the module-level dating | scripts/the_2026-11-26_batch_figures.py | 0.862024 -->
<!-- figure: the superseded typed wall-clock bound | scripts/the_2026-11-26_batch_figures.py | 60.0 -->
<!-- figure: the unloaded single run that outgrew it | scripts/the_2026-11-26_batch_figures.py | 61.56 -->
<!-- figure: reader seconds at the 10-day window | scripts/the_2026-11-26_batch_figures.py | 61.70 -->
<!-- figure: the per-MB bound now in force | scripts/the_2026-11-26_batch_figures.py | 10.0 -->
<!-- figure: the measured cost per MB | scripts/the_2026-11-26_batch_figures.py | 2.51 -->
<!-- figure: the frozen critical cut the domain rule replaced | scripts/what_the_domain_cut_changes_on_the_archive_2026-11-26.py | 0.7000 -->
<!-- figure: headroom of the rate bound over the measurement | scripts/the_2026-11-26_batch_figures.py | 3.98 -->

### The 9 repairs

**R1. 77 of 89 problems had one cause.** Entries B276, the advisory assessment, and B277, the duplicated census producer, were added to `experimental_notes/CDSFL_MASTER_TASK_LIST.md` without authored detail in `morning_report_decisions.json`, so the generator exited 3 and every guard reading it failed or errored. Detail was authored for both and the derived surfaces regenerated. CLAIM: this one fix accounted for 50 of 50 errors and 27 of 39 failures, the failure share being 0.692308, Wilson [0.535787, 0.814341].

**R2.** A `MEMORY.md` entry ran 169 characters against a 150 limit; shortened to 148. Is 148 stable, and is the shortened hook still faithful to the lesson it points at?

**R3.** 6 of 9 declared citations in the cy actuator had drifted +182 lines; the purpose-built repointer was run with `--apply`. `sys.exit(42)` occurs at BOTH a round site and a phase site; verify the 2 did not collapse onto one match. They are now pinned at 22153 and 22223.

**R4.** The NEW guard executes 7 producers and asserts each one's own headline appears in stdout; exercises `dev_board_2026-11-26.py` through its refusals only, because that script invokes pytest; and vouches for 11 mutation harnesses by ASSERTING each still invokes pytest and still writes to files, instead of pinning an exemption. Reachability went 887 of 899 = 0.986652, Wilson [0.976814, 0.992348], to 899 of 899 = 1.000000, Wilson [0.995745, 1.000000] -- ONE population both sides, and the guard closes 12 scripts: the 11 harnesses plus `scripts/how_big_must_the_lean_pool_be_2026-11-26.py`. ATTACK HARDEST HERE: is asserting a property a legitimate substitute for execution, or a rubber stamp wearing a reason? Could a harness satisfy both assertions while no longer needing the exemption?

**R5.** 2 cited run logs under the gitignored `bench/logs/` were mirrored and verified byte-identical by SHA-256 at 635 and 126737 bytes. They were deliberately NOT filed under the `panel_records_` prefix that `scripts/mirror_panel_records_2026-09-11.py:dest_for` produces, because they are run logs, not panel records. Does that create a second definition of where a copy goes?

**R6.** `open_roster` emitted 4026 characters against a typed 4000 bound, because it emits 1 row per OPEN entry at a fixed 9 words and so grows with the backlog. It now narrows the descriptor width from 9 words to a floor of 3 until the roster fits, and drops rows only if even the floor overflows, appending `+N more in the task list`. Every open entry keeps a descriptor and the total can never exceed the budget; the widths move with the open count, so run `python3 scripts/the_2026-11-26_batch_figures.py` for the current ones rather than trusting a number here. Does narrowing ever strip the content word note-standard Rule 32 requires? Is the drop branch's arithmetic right? Is the guard circular now that it reads the budget from the producer?

**R7.** A typed 60.0 s wall-clock bound was outgrown (61.56 s unloaded). The hypothesis that the fixed `--since 2026-10-30` window was to blame was MEASURED AND REFUTED: windows 4, 10 and 27 days back cost 61.46, 61.70 and 61.93 s while returning 25, 40 and 184 items. The bound is now a 100 s ceiling, being 1 third of the 300 s timeout a shelling guard carries, PLUS 10.0 s per MB against a measured 2.51 s per MB over 127 files and 24.52 MB. Is 1 third defensible or arbitrary? Does the per-MB bound still catch the 157x regression it claims to?

**R8.** `file_against_an_entry_2026-11-26.py` called `answer_help` at MODULE level, so it raised `SystemExit(2)` for any importer whose argv it did not recognise — every test that execs it, because pytest's argv carries the test paths. Measured AFTER the repair by `scripts/the_2026-11-26_batch_figures.py`: 255 of 279 scripts calling that helper place it inside a def or the `__main__` guard, 0.913978, Wilson [0.875198, 0.941514], and 24 of 24 module-level callers are dated 2026-11-25 or 2026-11-26, 1.000000, Wilson [0.862024, 1.000000]. The call was moved under the guard. Does that break the contract `bench/tests/test_help_is_answered_2026-09-11.py` enforces? Should the other 24 have moved in the same batch, or is leaving them correct?

**R9.** `dev_board_2026-11-26.py`'s refusal of `-p no:cacheprovider` was UNREACHABLE: `-p` is an unknown optional and lands in argparse's `rest`, while `no:cacheprovider` is a bare token and lands in `paths` because `paths` is `nargs="*"`. The check scanned `rest` alone, so pytest exited 4 on a non-existent path instead of the tier refusing with 2. It now scans both. Are there further spellings that still escape?

**R10, ADDED AFTER THE JOINT ROUND AND IT IS YOUR OWN FINDING COMING BACK.**
`cc2` found in the joint round on `batch_depth_and_domain_cut_2026-11-26` that
`domain_cut_enforced` was a DEAD SWITCH: read by `getattr` in
`wire_module_mirrors`, recorded in the run artefact, but absent from
`RunnerConfig`'s 101 fields and from the launcher, so only a test double had
ever set it. Reproduced by execution before adoption, then fixed with 3
insertions -- the field defaulting False, a `--domain-cut-enforced` flag, and
the flag threaded into the config. Measured both ways: OFF gives
`critical_cut_live` 0.7 with `critical_cut` 0.8 and a provenance beginning
`NOT ENFORCED`; ON gives `critical_cut_live` 0.8. Guard:
`bench/tests/test_the_domain_cut_enforcement_can_be_turned_on_2026-11-26.py`,
5 tests, 3 of 3 mutations red, restore byte-identical by SHA-256.

**ATTACK IT.** The guard hardened your version in 2 places and you should say
whether the hardening is right: the module global is restored from a CAPTURED
value in teardown rather than by calling `wire_module_mirrors(RunnerConfig())`
again, because that restore is itself a mutation; and the launcher's parser is
EXECUTED rather than its `--help` text searched, because a flag that parses and
is never passed would satisfy a text search. One assertion remains source-text,
on the threading, and its boundary is stated in the test rather than hidden --
is that the strongest available form, or is there a seam I missed? Also: is the
default-OFF still right given `fable`'s +4747 / -6573 measurement, and does
leaving the other 24 module-level `answer_help` callers unmoved (R8) belong in
the same batch or a separate one?

## REQUIRED SECTION 2 — Use the harness

Form your answer by RUNNING the machinery, not by describing it. A seat that returns prose about a repair without having executed anything has not answered.

**The instrument that bears directly on this question is the SEVERITY MODEL, with the two-sided gate behind it.** Use it, and state what it says.

- `bench/evidence.py` and `bench/convergence_location.py` share `_derived_critical_cut`, which as of the 2026-11-25 round RAISES rather than falling back to a typed 0.7000 when a domain declares no severity scale. `bench/ordinal_gate.py:is_critical` returns `None` for undecidable input — not-a-number, infinity, out-of-range, non-numeric — with cause-specific reasons.
- **The expectation this brief commits to, so that you can refute it:** every one of R1 to R9 concerns guard and reporting INFRASTRUCTURE, and no committed experimental result depends on any of them, so each should come out **NON_CRITICAL** under the model's own cut. If you find a repair whose failure would invalidate a committed MEASUREMENT — not merely a guard — the model should return CRITICAL for it, and that is a finding against this brief.
- Run `scripts/what_the_domain_cut_changes_on_the_archive_2026-11-26.py` if you want the cut's behaviour across the 7465 archived severities before relying on it.
- `nu` and `S_k` do not bear on this question and you are not expected to invoke them; say so if you disagree.

Other instruments that bear, and which you should execute rather than read:

- `scripts/scripts_are_reached_2026-09-11.py` and `scripts/the_unreached_producer_debt_is_not_todays_2026-11-08.py` for R4. Note that the 2 match DIFFERENT forms of the same path: one tests `p.stem in txt`, the other `pathlib.Path(s).name in t`.
- `scripts/resolve_cited_evidence_2026-09-11.py` for R5.
- `scripts/note_vagueness_lint.py` for R6's Rule 32 question.
- `python3 -m pytest <file> -p no:cacheprovider -q` for any guard.

## REQUIRED SECTION 3 — Produce a fix, and test it

A finding without a fix is incomplete. A fix without a runnable falsifier that you have EXECUTED is a hypothesis, not a fix. Report the exact command you ran and the output you saw.

**Deliver every fix as a FILE, written INTO the sandbox repository tree at its real path.** A fix described in prose is not delivered, and a fix written to scratch space is destroyed when the sandbox is torn down. Rounds 5 and 6 of 2026-09-10 returned 0 source files for exactly that reason while both seats reported writing and running working code.

**Composability, as the founder defines it.** Where more than one repair is in play — R7 ships 2 bounds, a 100 s ceiling and a 10.0 s per MB rate — compose ONLY on a DEMONSTRATED advantage over each part alone, where the demonstration is a MEASUREMENT and not a judgement, and prefer the single fix wherever it performs as well. Asking merely whether the 2 bounds conflict, or are independent, is the weak non-interference form his definition explicitly excludes. So: say whether 1 bound would do, and if you claim the pair dominates, name the property and the measurement.

## REQUIRED SECTION 4 — What would refute you

Before you conclude, state what evidence would overturn your own answer. A verdict with no stated refutation condition is an opinion, not a finding. Be concrete: name the file, the command, and the output that would change your mind.

## REQUIRED SECTION 5 — Output shape

Return these fields, named, in this order. Replies are compared field by field and no parser should have to guess.

1. `VERDICT` — per repair R1 to R9: `sound`, `unsound`, or `unverifiable`.
2. `REASONING` — why, grounded in what you executed.
3. `FALSIFIER` — the command you ran to try to break it.
4. `FALSIFIER_RESULT` — the output you saw, and whether the attempt succeeded.
5. `FIX` — for anything unsound: the path you wrote into the sandbox tree, and the smallest change that repairs it.
6. `DISAGREEMENT` — your strongest disagreement with THIS BRIEF'S OWN FRAMING, as a field and not as prose elsewhere. A round that reconciles is the one most likely to converge by deference, and deference is not evidence. If you genuinely have none, write `DISAGREEMENT: none` and say why.
7. `MOST_LIKELY_WRONG` — the single repair you think most likely to be wrong, and the exact command that would prove it.

Then one line per finding in exactly this shape, because it is parsed:

TRIAGE | <short title> | severity=CRITICAL|NON_CRITICAL | escalate=NONE|SAFETY|LEGAL_ETHICAL|IRREDUCIBLE|SPEC_OR_PERFORMANCE|FUNDAMENTAL | why=<at least 12 characters>

## REQUIRED SECTION 6 — Termination

Stop on DIMINISHING RETURNS, which is this project's own criterion: stop when a further pass over the 9 repairs produces no new finding above the real-world-consequence threshold, and **state how many passes you ran**. A finding is above threshold if missing it could cause a wrong measurement, a guard that passes work it has not checked, or a refused commit with no cause named.

Cap: 3 passes for this round. Do not nitpick, do not generate findings for their own sake, and do not police style. If a repair is sound, say so in 1 line and spend your effort on the ones you doubt.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 14 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel batch_89_problems_2026-11-26) -->

## Panel reply: the 2026-11-26 batch

I made one pass with a tight budget. The sandbox refused writes to the repository tree (the targets are staged read-only), so I could not deliver my fix as a file. Below I give it as an exact edit that I ran against the real sources. I did not run the severity model (`is_critical` / `_derived_critical_cut`) or the domain-cut archive script, so my severities are judged on consequence and are not the model's output.

### 1. VERDICT
- **R1:** unverifiable (not executed by me)
- **R2:** unverifiable (not executed by me)
- **R3:** **unsound at the state dispatched.** It was right when it was applied, but the R10 edit broke it again.
- **R4:** **unsound in part.** The 7 producers really do execute. But the "reason for the exemption" assertion is a substring check, and I showed it vouching for harnesses whose pytest invocation had been deleted.
- **R5:** unverifiable (not executed by me)
- **R6:** sound for the behaviour I executed: 3730 characters against the 4000 budget, 72 rows, nothing dropped, width 9 gives 4133, width 8 fits. I did not test the drop branch or Rule 32.
- **R7:** unverifiable (not executed by me)
- **R8:** unverifiable (not executed by me)
- **R9:** sound for the argv spellings. `-p no:cacheprovider` and `-pno:cacheprovider` both exit 2. `PYTEST_ADDOPTS` is outside argv and still escapes (see DISAGREEMENT).
- **R10:** its own guard passes 5 of 5, but it is the cause of R3's breakage.

### 2. REASONING
**R3.** `bench/reference_runner_v3.py` was last modified at 19:49:48, after the "after" board run. Its digest is not in the stamp table. R10 inserted about 23 lines of comment plus the field near lines 2164–2183. That shifted every declared actuator citation by +23:
- `sys.exit(42)` now sits at 22176 and 22246.
- The pins at 22153 and 22223 now land on a comment and an f-string.
- The two sites did not collapse onto one match: both are 70 lines apart before and after, so that part of R3 holds.

`bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py` is in the `GUARDS` list at line 553 of `hooks/pre-commit`, and it now fails 3 tests. So the staged batch would be refused at commit. The guard names the cause, but the brief's headline "4 failed, all from B278" does not describe the tree that was dispatched. The general lesson: R10 landed after the closing measurement and was only checked by its own guard.

**R4.** `test_the_reason_for_the_exemption_still_holds` asserts `"pytest" in src`. I deleted every line that actually invokes pytest from each harness and re-ran that predicate. It still passed for 2 of the 11 (`the_marking_clause_mutations_2026-11-12.py` and `the_refuted_rate_guard_mutations_2026-11-09.py`), because their prose mentions pytest.

So the answer to "could a harness satisfy both assertions while no longer needing the exemption?" is yes, demonstrated. A property assertion is a legitimate stand-in for execution only if the property is the invocation itself, not the word. The write half has the same weakness: `"shutil."` matches `shutil.which`. I did not mutate that half.

### 3. FALSIFIER
- R3: `python3 scripts/repoint_the_actuator_citations_2026-11-09.py`, then `python3 -m pytest bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py -p no:cacheprovider -q`
- R4: a Python loop that strips every line containing `"pytest"` or `pytest.main` from each of the 11 harnesses, then evaluates `"pytest" in mutated`
- R9: `python3 -m pytest bench/tests/test_the_new_producers_actually_execute_2026-11-26.py -p no:cacheprovider -q -k "Exempted or dev or Development"`
- R6: `python3 scripts/the_2026-11-26_batch_figures.py`
- R10: `python3 -m pytest bench/tests/test_the_domain_cut_enforcement_can_be_turned_on_2026-11-26.py -p no:cacheprovider -q`

### 4. FALSIFIER_RESULT
- **R3, attempt succeeded:**
  - repointer: `7 citation(s) move; distinct deltas: [23] … 1 delta -> a clean block shift`
  - guard: `3 failed, 33 passed`, the failures being `test_every_citation_points_at_a_line_holding_its_substring`, `test_it_reports_no_drift_on_the_current_tree` and `test_the_drifted_case_is_what_the_floor_is_for`
- **R4, attempt succeeded:** `still_passes_with_no_invocation: True` for marking_clause and refuted_rate_guard; False for the other 9.
- **R9, attempt failed (repair holds):** `27 passed, 10 deselected`.
- **R6:** `what open_roster actually emits: 3730 chars, 72 rows, dropped=no`
- **R10:** `5 passed`

### 5. FIX
Not written to disk: the Edit tool asked for a write permission that was never granted.

- **R3:** run `python3 scripts/repoint_the_actuator_citations_2026-11-09.py --apply` after R10, then re-run the actuator guard. This is the purpose-built remedy, and it reports a single clean +23 shift.
- **R4:** two edits to `bench/tests/test_the_new_producers_actually_execute_2026-11-26.py`:
  - add `import re` to the imports;
  - replace `assert "pytest" in src` with
    ```python
    invokes = re.search(r'"-m"\s*,\s*"pytest"|pytest\.main\(', src)
    assert invokes, (
    ```
  - I ran the new predicate: **True on all 11 real sources, False on both mutated copies that the old predicate passed.**
  - The same tightening is worth making to the write half (`\.write_(text|bytes)\(|os\.replace\(`), but I have not measured that one.

### 6. DISAGREEMENT
- The brief's closing measurement (6908.64 s, 4 failed) is treated as covering "the batch", but R10 was added after it. R10 edits `reference_runner_v3.py`, which is not in the stamp table. The re-executed figures cannot catch this, because none of them reads the actuator guard.
- Smaller: R9 claims a refusal, but `PYTEST_ADDOPTS="-p no:cacheprovider"` bypasses argv entirely. That is acceptable if the tier's contract is argv-only, but the test should say so.
- I agree with the brief's expectation that none of R1–R10 invalidates a committed measurement.

### 7. MOST_LIKELY_WRONG
R3, as dispatched. This proves it: `python3 -m pytest bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py -p no:cacheprovider -q` gives 3 failed.

**What would refute me:**
- On R3: if the stamped digest of `reference_runner_v3.py` at the brief's "after" run shows the R10 insertion already present and the actuator guard green.
- On R4: if the docstring mentions of pytest in those 2 harnesses turn out to be deliberately load-bearing invocations, for example via `runpy`. They are not, according to my grep.

### Termination
One pass, capped by budget. Material findings: 2. R1, R2, R5, R7 and R8 were not examined, so they are not a convergence.

TRIAGE | R10 insertion re-drifted actuator citations; staged tree fails pre-commit guard | severity=NON_CRITICAL | escalate=NONE | why=guard in GUARDS fails 3 tests; refused commit with cause named, no measurement affected
TRIAGE | R4 exemption predicate is a substring; 2 of 11 harnesses pass with invocation deleted | severity=NON_CRITICAL | escalate=NONE | why=guard vouches for a property it has not checked; fix is a 1-line invocation regex, tested

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 21 recorded tool call(s).

<!-- verbatim-begin: fable (panel batch_89_problems_2026-11-26) -->

## 1. VERDICT

| Repair | Verdict |
|---|---|
| R1 | unverifiable (generator not re-run; its downstream guards pass here) |
| R2 | unverifiable (`resources/MEMORY.md` is stamped 2026-08-15, so the edited file is not in the sandbox) |
| R3 | **unsound as dispatched** — the pins 22153 / 22223 are stale; fixed in the sandbox |
| R4 | sound in effect, **sound for the wrong reason** on the harness predicate; fixed |
| R5 | sound on byte identity; the second-definition question is unverifiable (resolver needs git) |
| R6 | sound |
| R7 | ceiling sound; **per-MB bound unreached**; pair does not dominate the ceiling alone |
| R8 | sound |
| R9 | sound for the two `no:cacheprovider` spellings |
| R10 | sound in itself, but it is what broke R3 |

Passes run: 2. I stopped there because the remaining items were below threshold.

## 2. REASONING

**R3 / R10.** R10 inserted 23 lines into `bench/reference_runner_v3.py` at lines 2164–2183 (file modified 19:49), after the repointer was applied (actuator modified 15:46). All 7 `A2.*` citations are now off by +23. The two `sys.exit(42)` sites are at 22176 and 22246, not 22153 and 22223. They did not collapse onto one match: the repointer resolves them in block order with a single delta. The brief's "4 failed" after-figure therefore predates R10 and does not describe the staged tree.

**R4.** The assertion-instead-of-execution approach is legitimate, but the predicate was a substring search: `"pytest" in src` plus `"shutil." in src`. An inert script whose docstring mentions pytest and which calls `shutil.which` satisfies both. So yes, a harness could pass both assertions while no longer needing the exemption. An AST predicate (a subprocess call with a literal `"pytest"` argument, plus a call to a file-writing method) holds on 11 of 11 real harnesses and rejects the inert script.

**R6.** At 72 open entries the roster is 4133 characters at 9 words, 3730 at 8 (the width chosen) and 1692 at the 3-word floor.
- **Rule 32:** no descriptor is empty or one word at widths 3 to 9; empties first appear at 2 words (7 entries), so the floor of 3 is the right floor. I did not run `note_vagueness_lint.py` myself; the guard that feeds rows through it passed.
- **Drop branch:** arithmetic is right. The tail is sized for `N−i`, the final tail uses `N−i−1` or fewer, which is never longer; output was at or under budget for every forced budget of 30 or more.
- **Circularity:** the guard is not vacuous, since it builds its own oversized list (`open_roster(big)`).
- **Below threshold:** `open_roster(words=2)` raises `UnboundLocalError`, but no caller passes `words`.

**R7.** Derived from the bounds in the test itself:
- With a 100 s ceiling and a 10 s/MB rate, the rate assertion can only fire while the ceiling passes if the corpus is under 10 MB. The corpus is 24.52 MB and grows; z3 returns `unsat` for corpus ≥ 10 MB.
- The 157x regression would take about 9649 s. It is stopped by `subprocess.run(timeout=180)` raising `TimeoutExpired`, never by the rate assertion, so the claim that the per-MB bound catches it is false.
- The ceiling trips at a 1.63x slowdown, the subprocess timeout at 2.93x, the rate bound at 3.98x. The ceiling is strictly more sensitive, so one bound does the job.
- One third is defensible as a requirement, but headroom is only 1.63x. The project's own board load factor of 3.2074 would put the reader at about 197 s. If the 6.80 s → 61.56 s growth over roughly 23 days continues, the ceiling refuses again in about 5 days [SPECULATIVE: cause of that growth not established].

**R8.** `--help` prints a usage line, a bare run executes the demo, and importing with a foreign argv no longer raises `SystemExit`; `test_help_is_answered_2026-09-11.py` passes. Leaving the other 24 module-level callers is correct for this batch: moving them is 24 edits with no failing guard behind them. `dev_board_2026-11-26.py` is one of them, and its call uses `takes_no_arguments=False`, so it does not exit on foreign arguments.

**R9.** All four `no:cacheprovider` spellings I tried refuse with 2. `PYTEST_ADDOPTS="-p no:cacheprovider"` is not refused, but the run still collected 27 tests, so I have no evidence it is harmful.

**R10.** Its 5-test guard passes. Capturing and restoring the module global, and executing the parser rather than searching help text, are both the right hardening. I did not attack the remaining source-text assertion on threading, and I did not re-measure default-OFF.

**Severity model.** `ordinal_gate.is_critical(severity, domain)` needs a domain, and guard infrastructure declares no scale, so severity is inherited from the application. No committed measurement depends on any of R1–R10, so all findings are NON_CRITICAL. I did not obtain a numeric verdict from the model and am not supplying one.

## 3. FALSIFIER

- R3: `python3 -m pytest bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py -p no:cacheprovider -q`
- R4: inline AST-versus-substring comparison over `MUTATION_HARNESSES` and an inert script, now a test in the guard.
- R7: `python3 scripts/panel_falsifiers/r7_the_per_mb_bound_is_implied_by_the_ceiling_2026-11-26.py`
- R6: `open_roster` at widths 9 down to 1 and at forced budgets 0 to 1500.
- R9: `python3 scripts/dev_board_2026-11-26.py <spelling> bench/tests/test_help_is_answered_2026-09-11.py --collect-only`
- R5: `shasum -a 256` on each mirror and its `bench/logs/` original.
- R8: `runpy.run_path` with `sys.argv=['pytest','bench/tests/x.py']`.

## 4. FALSIFIER_RESULT

- **R3: attempt succeeded.** `3 failed, 25 passed` before the fix; the repointer reported `7 citation(s) move; distinct deltas: [23]`. After `--apply`: `28 passed`.
- **R4: attempt succeeded.** Substring predicate on the inert script: `True`. AST predicate: `(False, False)`; 11 of 11 harnesses `(True, True)`. After the fix: `26 passed, 12 deselected`.
- **R7: attempt succeeded.** `rate bound fires while ceiling passes, corpus >= 24.52 MB: unsat` then `FALSIFIED`, exit 1.
- **R6: failed to break.** No overflow, no empty descriptor at 3 words or more.
- **R9: failed to break** for `-p no:cacheprovider`, `-pno:cacheprovider`, `-p=no:cacheprovider` and `-o addopts=-pno:cacheprovider`; all returned 2.
- **R5: failed to break.** `800a45796082d9e5` at 635 bytes and `65d71f40ce444311` at 126737 bytes, identical to the originals.
- **R8: failed to break.** `import with foreign argv: no SystemExit`.
- **Combined guard run:** `1 failed, 96 passed in 63.14s`. The one failure is a sandbox artefact: `which_advisories_are_unadopted_2026-11-26.py` refuses because `git grep` exits 128 here.

Wolfram was not used; z3 settled the one derivation.

## 5. FIX

Written into the sandbox tree:

1. `bench/tools/cy_actuator_2026-11-03.py` — 7 line numbers re-pointed by the project's own repointer. sha256 prefix is now `43f0da701a0356b7` (was `1bda3b61dd9a6493`). Re-run the repointer after any further edit to the runner.
2. `bench/tests/test_the_new_producers_actually_execute_2026-11-26.py` — added `_invokes_pytest_and_writes` (AST) and a negative-control test, `test_a_script_that_only_mentions_pytest_does_not_justify_an_exemption`; the two substring assertions now use it.
3. `scripts/panel_falsifiers/r7_the_per_mb_bound_is_implied_by_the_ceiling_2026-11-26.py` — the R7 falsifier. It reads the bounds from the real test class. I did not remove the per-MB assertion: removal needs your committed measurement, and this script is the candidate for it. I did not check whether a new file in `scripts/panel_falsifiers/` enters the reachability population; run `scripts/scripts_are_reached_2026-09-11.py` before staging it.
4. `scripts/file_against_an_entry_2026-11-26.py` — a comment said "252 of the 278 … 25", which contradicts the measured 255 of 279 and 24 (and 252 + 25 ≠ 278). Corrected.

## 6. DISAGREEMENT

The brief presents the after-run ("4 failed … 40 tests pass") as the end state and then adds R10 as a later item without re-running the guards R10's edit could move. R10 edited the one file that R3's citations index by line number. A batch whose closing measurement predates its last edit has no closing measurement. The declared-figures mechanism re-executes the figures but not the board they summarise.

Second, narrower: the brief asks whether the R7 pair "conflicts". The useful question is whether the second bound can ever fire, and it cannot.

## 7. MOST_LIKELY_WRONG

**R3**, already shown wrong against the dispatched tree:

`python3 -m pytest bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py -p no:cacheprovider -q` on the staged tree, before applying fix 1.

## What would refute me

- **R3:** that command printing `28 passed` on your staged tree with the actuator at `1bda3b61dd9a6493` and `grep -n "sys.exit(42)" bench/reference_runner_v3.py` showing 22153 and 22223. That would mean my sandbox copy of the runner differs from yours.
- **R4:** a real harness among the 11 for which `_invokes_pytest_and_writes` returns False, for example one that invokes pytest through `os.system` or a string command.
- **R7:** the falsifier printing `sat`, or a `Responses` corpus under 10 MB on a machine where the test does not skip.
- **R6:** an open entry whose 3-word descriptor fails the Rule 32 predicate in `note_vagueness_lint.py`.

TRIAGE | R10 runner insertion re-drifted the R3 actuator citations by +23, guard red | severity=NON_CRITICAL | escalate=NONE | why=staged tree fails 3 tests in the actuator guard; cause is named and one repointer run fixes it; no measurement depends on it
TRIAGE | Brief's closing board figure predates R10 edit | severity=NON_CRITICAL | escalate=NONE | why=the 4-failed after-run does not describe the dispatched tree; re-run affected guards after the last edit
TRIAGE | R4 harness exemption predicate was a substring search | severity=NON_CRITICAL | escalate=NONE | why=an inert script mentioning pytest and shutil passed both assertions; replaced with AST predicate and negative control
TRIAGE | R7 per-MB bound is implied by the 100 s ceiling and never fires | severity=NON_CRITICAL | escalate=NONE | why=z3 unsat for corpus at or above 10 MB; the 157x regression is caught by the subprocess timeout, not this assertion
TRIAGE | R7 ceiling has 1.63x headroom against a 3.2x board load factor | severity=NON_CRITICAL | escalate=NONE | why=a loaded board or about 5 more days of corpus growth would refuse again; trend cause is speculative
TRIAGE | R8 stale counts in file_against_an_entry comment | severity=NON_CRITICAL | escalate=NONE | why=comment said 252 of 278 and 25 against measured 255 of 279 and 24; corrected in place
TRIAGE | open_roster raises UnboundLocalError when words is below the floor | severity=NON_CRITICAL | escalate=NONE | why=latent only; no caller passes words, so nothing reaches it today

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/batch_89_problems_2026-11-26/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
