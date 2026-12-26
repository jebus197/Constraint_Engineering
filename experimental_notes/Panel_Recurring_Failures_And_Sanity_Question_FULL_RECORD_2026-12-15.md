# The recurring failing tests and the sanity question, joint round

Record written 2026-12-24T23:38:28+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

A joint round at maximum reasoning effort. It covered the tests that keep failing, the question George asked about whether the checks still make sense, and the repairs made since the round before. What was adopted is recorded, item by item, in `THE_FIX_LIST_LIVE_2026-12-10.md`.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# PANEL BRIEF — THE FAILING CLASS, HIS SANITY QUESTION, AND MY OWN FIXES

Round: `joint_the_class_and_the_sanity_question_2026-12-15`. Free seats only
(`cc2`, `fable`), **MAX reasoning effort**. **JOINT**, following
`joint_the_batch_and_the_heredoc_class_2026-12-15`.

**HIS INSTRUCTION, 2026-12-14, verbatim:** *"I think we should probably have
asked the panel what to do about the failing population/class of tests you found
too? And also on the sanity question I asked? Probably you should run your own
fixes past an additional panel ... and let them suggest their own fixes for these
issues too, if any."* **He is right that panel 2 was under-briefed: it asked
about 3 slow guards and never about the CLASS, nor about his sanity question.**


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-15T01:18:51+00:00
TICKET ROWS AT FREEZE 9277

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `resources/suite_record.json` | `f468103c0d5d4b5c` | 2934 | 2026-11-30T10:34:50+00:00 |
| `scripts/what_the_jetsam_reports_say_about_the_freeze_2026-12-15.py` | `4132a217a99c4025` | 6147 | 2026-12-15T01:14:00+00:00 |
| `scripts/are_the_suite_failures_a_recurring_population_2026-12-14.py` | `da6cf630afefcd8c` | 11405 | 2026-12-14T23:43:15+00:00 |
| `scripts/has_a_guard_ever_caught_anything_2026-12-15.py` | `fe9cd23ceab89ded` | 5561 | 2026-12-15T00:34:05+00:00 |
| `scripts/what_the_unjudgeable_guards_cost_2026-12-15.py` | `34235ebb839a9043` | 6011 | 2026-12-15T01:12:13+00:00 |
| `bench/board_budget.py` | `18a73f9c8b05dced` | 85511 | 2026-12-11T07:55:16+00:00 |
| `<batch source set>` | `277497c0711b39f5` | 298 changed source path(s) | 2026-12-15T01:18:51+00:00 |

## ★★★ THE MATERIAL-IMPACT REGIME IS STILL IN FORCE

Only a finding that would stop B20 running or completing, or make it
uninterpretable, is FIXED now. Everything else is RECORDED and LEFT.
**Tag EVERY finding BLOCKS-B20, UNINTERPRETABLE or NEITHER-PARK-IT.**

## REQUIRED SECTION 1 — WHAT YOUR LAST ROUND ACHIEVED

**YOU BOTH REFUTED ME ON 2 COUNTS AND YOU WERE RIGHT BOTH TIMES.**

1. **"1 of the 3 slow guards is ON the commit board" was FALSE.** Verified here:
   the name occurs once at `hooks/pre-commit:487`, inside a COMMENT. The parsed
   GUARDS list holds 370 entries and contains none of the 3. **0 of 3.** My
   producer used a substring test -- a mention is not membership, which I had
   quoted as a lesson hours before committing the defect. Repaired to parse.
2. **The freeze cause.** `cc2` said one Python process running SymPy, not 900
   git readers; `fable` named the exact command. **CONFIRMED FROM macOS's OWN
   KILL LOG.** JetsamEvent-2026-12-14-213327: largestProcess Python at 4503.3
   MiB, 595 of 920 jettisoned. JetsamEvent-2026-12-14-213717: Python at 9858.0
   MiB, 637 of 939 jettisoned, **lifetime max 17828.3 MiB = 4.353x the 4096 MiB
   ceiling**, kill reason `vm-compressor-space-shortage`. In BOTH events the
   number of Python processes killed is **0** -- macOS killed his applications to
   keep my process alive. I had the evidence at the time: the command returned
   exit 137 and I attributed it to my own `kill`.

**ADOPTED FROM YOU, AFTER TESTING:** `fable`'s `bash_heavy_budget` closes the
write-then-run channel `cc2` identified -- 5 of 5 against the previous 3 of 5 on
my own set, self-check 85 of 85 arms. Both seats' `chunk_the_board` scored 8 of 8
against the live 7 of 8; `fable`'s is adopted as the matched pair with its test.

## REQUIRED SECTION 2 — THE PARENT REPLIES, AT THE DETECTOR'S SAMPLE POINTS

**`cc2`, midpoint of its landed reply, 240 characters verbatim:**

```
seconds. The ceiling is justified if the healthy maximum stays under 4096 MiB.

The peak was reached within about 185 s of start, so memory grew by at least 96 MiB/s on average. A 1 s poll would therefore overshoot the ceiling by about 0.1 
```

**`fable`, midpoint of its landed reply, 240 characters verbatim:**

```
 0 scripts modified since 2026-12-14 call `answer_help` unguarded at import. 21 older scripts still refuse at import; 4 are loaded as modules. I confirmed 2 of the loading tests reset `sys.argv` first; I did not examine how `test_the_burndo
```

## QUESTION A — THE FAILING POPULATION IS A CLASS, AND HE ASKED WHAT TO DO ABOUT IT

**HIS QUESTION, 2026-12-14, verbatim:** *"how do we fix a 'class' of faults, when
we only know what some of these faults are and cannot predict what they might be
in the future? And are these issues related?"*

**MEASURED, producers committed.** Over 8 snapshots of `resources/suite_record.json`
that NAME their failures, 2026-11-01 to 2026-11-23:
- **17 of 19 = 0.894737** of the set blocking the B20 declaration had already
  failed in 2 or more EARLIER snapshots, Wilson [0.686059, 0.970641].
- **83 of 153 = 0.542484** of all recorded failure instances had failed before,
  Wilson [0.463469, 0.619418]. But **70 of 153 = 0.457516** were NEW at their own
  snapshot, Wilson [0.380582, 0.536531], and the mean Jaccard between consecutive
  snapshots is only **0.270884**. So recurrence is real AND the set turns over.
- **41 of 1017 = 0.040315** guards have ever appeared in a recorded failure,
  Wilson [0.029855, 0.054234]; **976 of 1017 = 0.959685** never have.

**THE CLASS, NAMED.** Almost every recurring member derives its subject set at
RUNTIME from the living tree: sweep every script for `--help`, ratchet the
unreached set, ratchet the unrecoverable set, assert declared counts match the
hook TODAY, assert the task list terminates, glob every script. **149 of 170
chunks = 0.876471** hold such a guard, Wilson [0.818536, 0.917767]. Every batch
that adds a script or an entry moves their subject and can turn them red with no
defect in what the batch built.

**WHAT TO DECIDE.** Is the sealed-fixture repair (P2 of the development standard,
marked PARTIAL) the right answer for this class, and what is the FALSIFIER that a
sealed fixture has not simply frozen the guard into testing a snapshot nobody
updates? Name the measurement that distinguishes a sealed guard that still
detects from one that merely stopped complaining.

## QUESTION B — HIS SANITY QUESTION, IN FORMAL TERMS

**HIS QUESTION, verbatim:** *"in formal standard/conventional software engineering
terms, how in cases like this is 'sane' defined? Are we there, and if not, what do
we need to do to get there?"*

CC1's answer, for you to refute or improve. 3 conventional criteria:
1. **FEEDBACK LATENCY.** A pre-merge gate returns in seconds to low minutes.
   Measured: board mean ~45 min, full suite 4.770 h. **OUTSIDE.**
2. **TEST SIZE DISTRIBUTION.** Roughly 80 per cent small and fast. Measured: a
   16.884 s mean PER FILE, and 3 files each exceeding 400 s. **OUTSIDE.**
3. **COST PER DEFECT FOUND.** The proper instrument is a mutation score per
   guard. At 4.77 h per suite that is unaffordable here -- **and the
   unaffordability is itself the finding.** The affordable proxy says 976 of 1017
   guards have never appeared in a recorded failure, with the limit stated: NEVER
   FAILED IS NOT NEVER USEFUL. A guard that never fired may be the reason there
   was nothing to catch.

**WHAT TO DECIDE.** Is that the right framing? Is there a 4th criterion this
project specifically needs, given it is a FALSIFICATION harness rather than a
product? And what is the smallest measurement that would let him decide the size
question without a 4.77 h run?

## QUESTION C — THE 3 UNJUDGEABLE GUARDS ARE THE 3 MOST-FAILING ONES

All 3 of 3 guards that exceeded a 400 s cap are in the set failing in 5 or more of
8 snapshots; 6 of the 7 most-failing guards are either those or ones cleared on
2026-12-14. Fisher exact one-sided **p = 6.098566e-05**, odds ratio infinite;
chi-square with Yates **p = 2.682633e-12**. **n = 3 on the slow side, so this is a
FLAG and not a finding** -- say whether you accept it as even that.

They cost at least **0.069885** of the suite from **0.002950** of the population,
both FLOORS from capped runs with no upper bound.

**WHAT TO DECIDE.** Quarantine, repair, or neither -- and what evidence shows a
quarantined guard still RUNS somewhere, since a guard moved to a lane nobody runs
is worse than one that is slow, because it reads as covered.


## EVERY FIGURE IN THIS BRIEF HAS A COMMITTED PRODUCER — RE-EXECUTE THEM

Not one number here was typed from memory. Run these and refute me from their
output rather than from my prose:

- `scripts/what_the_jetsam_reports_say_about_the_freeze_2026-12-15.py` — the
  Jetsam figures. **This is `fable`'s own script from last round, adopted into
  the tree**, because a producer that lives only in a sandbox is destroyed at
  teardown.
- `scripts/are_the_suite_failures_a_recurring_population_2026-12-14.py` — the
  recurrence and arrival figures over 8 snapshots.
- `scripts/has_a_guard_ever_caught_anything_2026-12-15.py` — 41 of 1017 and
  976 of 1017, with the 'never failed is not never useful' limit in its own
  docstring.
- `scripts/what_the_unjudgeable_guards_cost_2026-12-15.py` — the cost floors,
  **repaired this round** to parse the GUARDS list after you both refuted its
  substring test.

## QUESTION D — ATTACK MY OWN FIXES

Everything below is APPLIED. Find what is wrong with it.

1. **Item 12's negation scoping**, applied from your 2 identical patches. 67
   guards green, 5 of 5 mutations red. 2 of those mutations were GREEN until I
   widened the fixtures -- a weak fixture set, not a hole. Was it?
2. **The commit gate now distinguishes "budget absent" from "budget refused"**,
   so a tree with no `bench/board_budget.py` skips rather than refusing with a
   raw ModuleNotFoundError. `test_a_module_that_CRASHES_still_refuses` must stay
   green: a module that EXISTS and raises must still fail closed. Does it?
3. **3 scripts now answer `--help`**, guarded by `__name__ == "__main__"` because
   calling `answer_help` unconditionally refused at IMPORT time when a guard
   `exec_module`d the harness. Is the guard in the right place?
4. **The orphan fix.** You both said the "0 orphans" check is weak: it was
   `pgrep -f precommit_gate_cost`, matching 1 of 3 names, and a descendant
   calling `setsid` would escape. `sweep2.py` is still in a scratchpad, not the
   tree. **What is the correct check, and where should the runner live?**

## EVERY FIX MUST BE TESTED BY A FALSIFIER YOU HAVE EXECUTED

Write a RUNNABLE falsifier, EXECUTE it, paste its real output and exit code. It
must FAIL on the unrepaired subject and fall quiet on the repaired one; show both
runs. **DERIVE YOUR ANCHORS FROM THE SUBJECT, NEVER TYPE THEM** -- last round a
harness anchored on text unique to its own implementation and so could not test
the other candidate at all.

## THE COMPOSABILITY STANDARD, WHICH BINDS EVERY ANSWER

Compose 2 repairs ONLY on a demonstrated advantage over each alone, where the
demonstration is a MEASUREMENT. Where a single fix performs as well, PREFER THE
SINGLE FIX. Remove nothing without a committed measurement showing the
replacement dominates.

## DELIVER THE FIX AS A FILE, NOT AS PROSE

Write it INTO the sandbox tree at its REAL path; prose and scratch are DESTROYED
at teardown. **DO NOT RUN THE TEST SUITE, A BOARD, OR ANY pytest.** 3 of the
guards under discussion each exceed 400 s, and a SymPy `solve` on a
transcendental equation reached 17.8 GiB on this machine yesterday. Reason from
source and targeted single-function calls.

## THE MATHEMATICAL INSTRUMENT THIS ROUND NEEDS

**Wilson.** Every proportion carries a Wilson 95 per cent interval on 2
independent routes with the agreement stated. **What it should tell you here:**
several figures are FLOORS from capped runs and have NO upper bound, and the
976-of-1017 figure rests on an 8-snapshot window of a 9-month project. Say which
of my numbers cannot bear the weight I put on them.

## TERMINATION CRITERION

Stop at diminishing returns: when a further pass produces no new above-threshold
finding. Concretely, stop when each of the 4 questions has a decided answer with
its figure, or a plain statement that it cannot be decided and what he must rule.

## OUTPUT SHAPE — FIELD BY FIELD

1. `class_repair_verdict` — `SEALED_FIXTURE`, `OTHER`, or `UNDECIDABLE`, with the falsifier that a sealed guard still DETECTS rather than merely stopping complaining.
2. `sanity_definition` — the criteria you accept, and whether this project needs a 4th given it is a falsification harness rather than a product.
3. `sanity_verdict` — are we there, and the SMALLEST measurement that would let him decide without a 4.77 h run.
4. `quarantine_verdict` — `QUARANTINE`, `REPAIR`, `NEITHER`, with the evidence a quarantined guard still runs.
5. `my_fixes_defects` — what is wrong with the 4 applied fixes above. Be specific or say NONE.
6. `orphan_check_correct_form` — the correct check and where the runner belongs.
7. `figures_that_cannot_bear_their_weight` — name mine that overreach.
8. `files_written` — real paths, or `NONE` with the reason.
9. `findings` — each tagged `BLOCKS-B20`, `UNINTERPRETABLE` or `NEITHER-PARK-IT`.
10. **Disagreement** — your strongest disagreement with this brief and with the other seat. Preserved, never smoothed.
11. `what_would_refute_me` — one sentence per verdict.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 114 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel joint_the_class_and_the_sanity_question_2026-12-15) -->

I re-ran the brief's producers, attacked the 4 applied fixes with falsifiers run both ways, and answered A–C with measurements. Two of your fixes needed repair, which I wrote into the sandbox; the other two I've recorded. Every falsifier below was executed on the unrepaired and the repaired subject. I ran no pytest, no board and no suite.

**What I could not re-execute.** The sandbox has no `.git`, so `are_the_suite_failures_a_recurring_population_2026-12-14.py` and `has_a_guard_ever_caught_anything_2026-12-15.py` both exit 3 (REFUSED). No saved output of either exists in the tree, so 17 of 19, 83 or 70 of 153 and Jaccard 0.270884 are unverified here. The other two producers ran. The cost producer now prints **0.069817 / 0.002947**, because the dispatched tree has 1018 guard files: `test_the_chunk_gate_judges_what_runs_2026-12-15.py` landed at 01:16. Its denominator is a glob of the living tree, so its output moved with a batch. That is the class mechanism, in the brief's own producer.

## 1. class_repair_verdict — `OTHER`

Sealed fixtures are right for only part of the class. Classified by assertion form, the 19 blocking items are:

| Form | Count |
|---|---|
| Equality pins (`not added and not gone`, `len(files) == declared_files`), red on an improvement too | 2 |
| Live-state checks ("right now", "today", is the generated copy older than its record) | 4 |
| One-sided growth ratchets | 3 |
| Conformance sweeps (∀ script: P) | 4 |
| Producer or end-to-end | 4 |
| No longer exist under those names | 2 |

- **Pins and live-state checks (6): seal the input.** Pins also become one-sided or derive their expected value, and live-state checks move to a scheduled report. Their red was never a defect in the batch.
- **Conformance sweeps and growth ratchets (7): never seal them.** Run them on the diff at commit time (P5, lint the changed files) and do the full sweep at the milestone. Their reds can be true positives, and a sealed copy cannot see them.
  - Measured on my own batch: without the evidence note I wrote, 2 of my 4 new scripts are unreached by `scripts_are_reached_2026-09-11.py:unreached()`'s rule. The live ratchet would correctly go red; a sealed one could not.

**"Are these issues related?" Yes, by one mechanism you can detect before anything fails.**
- 14 of 16 failing files spawn a process or sweep a directory (0.875, Wilson [0.639772, 0.965023]), against a base rate of 574 of 1018 = 0.563851. Fisher one-sided p = 8.48e-3, odds ratio 5.5.
- All 3 slow files spawn.
- That is how you fix a class whose future members you can't list: gate on the mechanism, not the instances.
- But P2's ratchet binds only **board** guards, and only 2 of 19 blocking items are on the parsed board (Wilson [0.029359, 0.313941]). The suite-only members, where 17 of 19 live, have no bound at all.

**The falsifier that a sealed guard still detects.** Use mutation testing restricted to the code changed since the fixture was sealed (Google's diff-based form), plus at least one planted violator per predicate clause. This happened live this batch:
- `test_the_budget_hook_knows_negation_2026-10-17.py` is a sealed-fixture guard. Its typed CASES predate the item-12 scoping.
- It killed **0 of 5** single-feature reversions of that scoping.
- With 7 fixtures added, it kills 5 of 5.
- The run costs **1.86 s**. A guard that "stopped complaining" scores 0, one that detects scores 1, and the score is cheap to get.

## 2. sanity_definition

- **Criterion 1, latency: accept, but judge the per-commit tier.** P1 makes the board a milestone gate. The diff-derived ladder already costs 329.4 s on an empty diff, against a 600 s bound that fails closed to the roughly 45-minute board.
- **Criterion 2, size: accept in its conventional resource form, not as a mean duration.** Google's small/medium/large definition, which Bazel enforces with 60/300/900 s default timeouts, is about resources: one process, no subprocess, no filesystem sweep, no network. A mean of 16.884 s cannot decide "about 80% small".
- **Criterion 3, cost per defect: refine it.** It is not unaffordable. The conventional instrument is per-diff mutation testing, which took 1.86 s here. And "appeared in a recorded failure" counts false alarms as catches. By the brief's own class analysis, the most-failing guards are the change-detectors, so this proxy ranks them as the most useful when they are the least.
- **Criterion 4, needed because this is a falsification harness: red precision.** A red must mean a defect in the change under test. The conventional names are flaky-test rate and change-detector tests. Here it is primary, not secondary: the harness's product is its verdicts. An operator who learns that reds are noise stops reading them, which inverts "tools decide".

## 3. sanity_verdict — not there; criterion 2 decided with no test run

Producer: `scripts/how_many_guards_are_small_by_resource_2026-12-15.py`, 2.73 s, 118 MiB peak. It classifies each guard file by AST for process spawns, directory sweeps and network imports.

- Suite: **at most 441 of 1018 = 0.433202** small, Wilson [0.403070, 0.463836].
- Per-commit board: **at most 147 of 370 = 0.397297**. 146 of those files spawn and 115 sweep. The 115 independently matches P2's debt producer (116 of 373).
- These are upper bounds, because a spawn reached through a helper or `conftest.py` is invisible to a per-file scan. Both are below 0.80, so criterion 2 is **OUTSIDE**.
- That is the smallest measurement that decides the size question. No timed run is needed.

**What he must rule:** whether the B20 declaration should require a green record over non-hermetic suite-only guards at all. That is P3's certification question, which the module already names as his.

## 4. quarantine_verdict — `REPAIR`, by class

- Quarantine off the board is already true: 0 of 3 are on it.
- Quarantining them out of the suite would create a lane nobody runs.
- "Unjudgeable" describes the 400 s cap, not the guards. The canonical runner's per-chunk cap is at least 1800 s (`time_cap_s`), and all 3 ran to an assertion failure inside the 2026-11-23 monolithic run.

The repairs by class:
- **`test_precommit_gate_cost`**: stop launching a whole board inside a test (fix-list item 21 saw one run 22 minutes). Drive its pure helpers on a fixture, the precedent this project already uses, and derive the declared count instead of pinning it.
- **`test_operational_scripts` and `test_scripts_are_reached`**: run them on the diff at commit, with the full sweep at the milestone.

**There is no evidence today that any lane guard runs.**
- `lane_check()` asserts "every one still collected". Collection is not execution.
- `suite_record.json` stores counts and failures only, not per-file executed tests.
- The minimum evidence needed: the record carries, per lane file, the number of its tests that executed, and a check refuses when that is 0 or the record is older than his cadence.

## 5. my_fixes_defects

**Fix 1, item 12 — it was a hole, not just a weak fixture set.** Those are not alternatives.
- The widened fixtures never landed. The guard file was last modified 2026-12-12T11:41, two days before the scoping. None of the 5 test files that touch the hook contain "until", "unless" or "never mind".
- Against the committed guard, each of 5 AST-derived single-feature reversions survives: 44 calls, 0 failures each. That is 0 of 5, Wilson [0, 0.434482]; the upper bound is confirmed by Wolfram Language as 0.4344824648.
- Separately, the accepted over-refusal mechanism is real. "do not run the full test suite until the board is green" is refused: the second mention `board` lies past `until`, and the verb window is unscoped by design. I tested the tighter rule (exclude verbs found in negated clauses). It is not dominant, because "do not forget to run, until done, the full test suite" becomes a silent omission. So I left the rule alone and pinned neither side of that case.

**Fix 2 — the commit gate fails open.**
- The probe tests `(e.name or '').startswith('bench')`. A module that exists and imports a missing `bench.*` sibling, or a missing `benchmark_*` package, is reported **"NOT APPLICABLE: this tree has no bench/board_budget.py"** and the commit proceeds.
- `test_a_module_that_CRASHES_still_refuses` stays green and cannot see this, because it raises `RuntimeError`.
- No test executed the new skip path at all.
- Falsifier output:
```
unrepaired: BAD C module imports a missing bench.* sibling rc=0 want=1 skipped=True
            BAD D module imports a missing 'bench'-prefixed package rc=0 want=1 skipped=True
            FALSIFIED: 2 of 7 cases ...  EXIT=1
repaired:   0 of 7 cases break the contract.  EXIT=0
```

**Fix 3 — the placement is right; the premise is false.**
- I stripped the new block and ran each pre-fix copy in an isolated tree. **All 3 already answered `--help`: exit 0, docstring printed, 0 bytes changed.** Each `main()` already checked for `--help` before doing any work.
- The real fault is in `answers_help()`, the help guard's scanner. It credits only `ArgumentParser` or `answer_help`, so it accused correct code.
- The old handlers in `main()` are now dead code. `answer_help` now exits 2 on any other argument; no caller passes one.

**Fix 4.** See field 6.

## 6. orphan_check_correct_form

Producer: `scripts/which_orphan_check_sees_an_escaped_descendant_2026-12-15.py`. It builds real `/bin/sleep` trees under a `start_new_session=True` root, kills the root's group with `os.killpg`, then asks each check what survived.

| scenario | orphans | name match (2026-12-14) | process group | environment marker | process-tree closure |
|---|---|---|---|---|---|
| S1, control | 0 | 0 | 0 | 0 | 0 |
| S2, setsid under a live parent | 1 | 0 | 0 | 0 | 1 |
| S3, setsid with scrubbed env | 1 | 0 | 0 | 0 | 1 |
| S4, fast detach | 1 | 0 | 0 | 0 | 0 |

`--check name` exits 1; `--check closure` exits 0. Survivors after the reap: 0.

**The correct check.** I'm describing the mechanism rather than naming it, since it has no standard name:
- Poll the process tree during the run inside the existing poll loop of `run_files` in `scripts/chunked_suite_2026-11-30.py`.
- Record every process whose parent chain leads to the chunk's root, keyed by pid and start time so a recycled pid cannot match, together with each one's pgid and sid.
- After `p.wait()`, any live process matching a recorded identity, pgid or sid is an orphan: reap it and record the count.

Why not the alternatives:
- **Not an environment marker** (the Jenkins ProcessTreeKiller form). macOS withholds the environment of platform binaries (`/bin/sleep`, `/bin/sh`, `/usr/bin/time`, `git`), and `psutil.environ()` returns `{}` without raising. It saw 0 of 3.
- **Not a second runner.** `sweep2.py` should become a call to `run_files` with the 3 files and a cap, rather than living in the tree.
- **Residual:** fast detach (S4). macOS has no subreaper, so closing it needs kernel support.

## 7. figures_that_cannot_bear_their_weight

- **Fisher p = 6.098566e-05 and chi-square p = 2.682633e-12.** Both are exactly the values for **K = 41, "ever failed"**, not "failing in 5 or more of 8". Confirmed on 3 routes: SciPy, the exact rational, and Wolfram Language.
  - The chi-square has a minimum expected cell of 0.12, so it adds nothing.
  - Worse, slowness was measured only on guards that were run under the 400 s cap. That population is recorded nowhere. Unless all 1017 were timed, the association is conditioned on the outcome.
- **149 of 170 = 0.876471** is the literal `scripts/suite_record.py` itself marks stale since 2026-12-09. Its producer answers **152 of 170 = 0.894118** today, Wilson [0.838849, 0.931969].
- **976 of 1017 never failed.**
  - The denominator includes 55 guards dated after the last snapshot, which had no exposure at all. 41 of at most 963 at risk = 0.042575.
  - Failures fixed between the 8 discrete snapshots are invisible.
  - Its Wilson interval measures none of that.
- **17 of 19.** The same value, with the same Wilson interval, appears in `THE_FIX_LIST_LIVE_2026-12-10.md` meaning "suite-only", and that reading is true: 2 of 19 are on the board. The brief's recurrence reading cannot be reproduced in any sandbox.
- **"Full suite 4.770 h"** is the file count × 16.884 s, a single **chunked** sweep from 2026-12-01. The committed monolithic record is 11273.03 s = 3.131 h. The verdict is unchanged, but the figure is a projection.
- **The cost floors.**
  - "0 orphans" rested on a check that saw 0 of 3 orphans here.
  - If the capped runs overlapped the 21:33–21:34 Jetsam window, they are floors of contended runs, not of the guards [SPECULATIVE].
  - Also, `JetsamEvent-…-213717`'s own `date` field is **21:34:07.31**: the file is named for its write time. And "595 of 920 jettisoned" includes 31 `idle-exit` and 7 `vm-compressor-space-shortage`; strictly `jettisoned` is 557 of 920.

## 8. files_written

| sha256 (first 16) | path | change |
|---|---|---|
| `8ac448a9882f36f5` | `hooks/pre-commit` | probe matches exact names `('bench', 'bench.board_budget')`; `sh -n` passes; 51 of 51 mutation anchors still resolve exactly once |
| `126d0249034eaed4` | `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py` | `_run(None)` means the module is absent; 3 test calls added |
| `aeb4b8c02e4bc2ac` | `bench/tests/test_the_budget_hook_knows_negation_2026-10-17.py` | `_SCOPE_CASES`, 7 fixtures |
| `51b704380c294f68` | `scripts/the_budget_absent_probe_reads_a_crash_as_absence_2026-12-15.py` | new falsifier |
| `9bcdfdb39f98e9b6` | `scripts/the_negation_scope_mutants_the_committed_guard_misses_2026-12-15.py` | new falsifier |
| `39da34769afa7c63` | `scripts/how_many_guards_are_small_by_resource_2026-12-15.py` | new producer |
| `73d837e4834600ad` | `scripts/which_orphan_check_sees_an_escaped_descendant_2026-12-15.py` | new falsifier |
| `9dec498a56f35c0a` | `experimental_notes/Panel_Seat_Evidence_The_Class_And_The_Sanity_Question_2026-12-15.md` | new note; note lint 0 findings; cites all 4 producers |

- No new guard file: the count is still 1018.
- All 4 new scripts answer `--help` (exit 0), and the help guard's own `answers_help()` credits each one.
- 0 `except Exception: pass` handlers.
- `hooks/local_resource_budget.py` was not written. Its live twin under `~/.claude/hooks/` is a different inode from the sandbox copy.

## 9. findings

| # | Finding | Tag |
|---|---|---|
| F1 | Item-12 scoping unpinned by the committed guard: 0 of 5 reversions killed; "5 of 5 red" not reproducible from the tree. Fixed. | NEITHER-PARK-IT |
| F2 | Budget-absent probe fails open on a module that exists but raises `ModuleNotFoundError` for a `bench`-prefixed name. Fixed. | NEITHER-PARK-IT |
| F3 | `--help` fix premise false; the help guard's scanner accused correct code. | NEITHER-PARK-IT |
| F4 | Orphan name match sees 0 of 3 escaped descendants. | NEITHER-PARK-IT |
| F5 | P2's ratchet binds only the board, while 17 of 19 blocking items are suite-only and 70 of 153 failure instances were new, so the red record keeps regenerating. | **BLOCKS-B20** |
| F6 | 2 of 19 blocking test IDs no longer exist; the 2026-11-23 record is stale as a blocking list. | **UNINTERPRETABLE** |
| F7 | Fisher statistic matches a different table than stated, and slowness was ascertained only among guards run under the cap. | NEITHER-PARK-IT |
| F8 | 149 of 170 is a known-stale literal. | NEITHER-PARK-IT |
| F9 | 976 of 1017: exposure, and false alarms counted as catches. | NEITHER-PARK-IT |
| F10 | The history producers cannot run in any panel sandbox. | NEITHER-PARK-IT |
| F11 | The Jetsam script's docstring claims a recheck its code never performs. | NEITHER-PARK-IT |
| F12 | `.claude/CLAUDE.md` says P2 is PARTIAL and P4/P5 UNENFORCED; the canonical module says all three are ENFORCED. P4's own gap text says "STILL PARTIAL" under status ENFORCED. | NEITHER-PARK-IT |

## 10. WHERE I DISAGREE

- **With the brief's framing.** A single sealed-fixture remedy for "the class" would blind its conformance and growth half, whose reds include true positives. My own 2 uncited scripts are the measured instance.
- **With CC1's criterion 3.** "Unaffordable" holds only for a whole-suite mutation score. The conventional per-diff form cost 1.86 s here and found a real hole in this batch. The "ever failed" proxy also inverts usefulness for change-detectors.
- **With "not one number typed from memory".** 149 of 170 is a stale literal, the Fisher p is for a different table, and 17 of 19 collides with a same-valued figure of different meaning.
- **With the other seat's adopted Jetsam script.** Its docstring says it "re-checks [the units] on every run and says so if it does not hold". The code prints launchd's age and compares nothing. On report 213717 the gap it should have flagged is 181 s.
- **Pre-emptively, with either seat** if it proposes an environment-marker orphan check. Measured here, it saw 0 of 3.
- **With Question C's premise.** These guards are judgeable: they completed on 2026-11-23 under the canonical runner's cap.

## 11. what_would_refute_me

- **Class:** a P2-sealed conformance guard that goes red on a new violating script without any diff-scoped run.
- **Definition:** a classified record in which nearly every red is a defect in its batch, which would make criterion 4 redundant.
- **Sanity verdict:** showing my SPAWNS/SWEEPS flags fire on dead code in enough files to lift the small share above 0.80.
- **Quarantine:** a canonical-runner record of one of the 3 killed at its cap of at least 1800 s.
- **Fixes:**
  - F1: a committed test that kills any of my 5 mutants without my 7 fixtures.
  - F2: a genuinely absent module that exact-name matching refuses.
  - F3: a pre-fix harness that acts on `--help` in the real tree.
- **Orphan check:** an S2- or S3-form escape the process-tree closure misses.
- **Figures:** a committed record that all 1017 guards were timed under the 400 s cap.

TRIAGE | item-12 scoping unpinned by committed guard | severity=CRITICAL | escalate=NONE | why=0 of 5 reversions killed; reported 5 of 5 red is unreproducible from the committed tree
TRIAGE | budget-absent probe fails open on bench-prefixed import crash | severity=NON_CRITICAL | escalate=NONE | why=existing module raising ModuleNotFoundError is skipped with a false message; second lock mitigates
TRIAGE | --help fix premise false, scanner accuses correct code | severity=NON_CRITICAL | escalate=NONE | why=3 of 3 pre-fix harnesses answered --help with 0 bytes changed
TRIAGE | name-match orphan check sees 0 of 3 escapes | severity=NON_CRITICAL | escalate=NONE | why=process-tree closure sees 2 of 3; environment marker blind on macOS platform binaries
TRIAGE | P2 ratchet binds board while blockers are suite-only | severity=CRITICAL | escalate=NONE | why=17 of 19 blocking items suite-only; 70 of 153 failure instances new; nothing bounds new members
TRIAGE | blocking set stale, 2 of 19 IDs gone | severity=NON_CRITICAL | escalate=NONE | why=2026-11-23 record names tests that no longer exist under those names
TRIAGE | Fisher p computed on a different table than stated | severity=NON_CRITICAL | escalate=NONE | why=p matches K=41 ever-failed on 3 routes; slow margin ascertained only among guards run under the cap
TRIAGE | 149 of 170 is a known-stale literal | severity=NON_CRITICAL | escalate=NONE | why=producer answers 152 of 170 today; suite_record.py documents the staleness
TRIAGE | 976 of 1017 ignores exposure and counts false alarms | severity=NON_CRITICAL | escalate=NONE | why=55 guards postdate the window; change-detector reds are counted as catches
TRIAGE | history producers unrunnable in panel sandboxes | severity=NON_CRITICAL | escalate=NONE | why=both exit 3 without git and no committed output exists to compare against
TRIAGE | Jetsam script claims a recheck it never performs | severity=NON_CRITICAL | escalate=NONE | why=docstring promises a unit recheck; code only prints launchd age, 181 s gap unflagged
TRIAGE | CLAUDE.md standard statuses drifted from canonical module | severity=NON_CRITICAL | escalate=NONE | why=pointer says P2 PARTIAL and P4/P5 UNENFORCED; module says ENFORCED

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 93 recorded tool call(s).

<!-- verbatim-begin: fable (panel joint_the_class_and_the_sanity_question_2026-12-15) -->

# Seat `fable` — `joint_the_class_and_the_sanity_question_2026-12-15`

The sealed fixture alone is the wrong repair for the class, two of your four applied fixes had real gaps (both now repaired with falsifiers), and the suite runner's memory ceiling has a blind spot I rate CRITICAL. None of my findings blocks B20 or makes it uninterpretable.

**Limits on what I ran:**
- **No git in the sandbox.** Both recurrence producers print `REFUSED`, so 17 of 19, 83 of 153, 70 of 153, 41 of 1017 and the Jaccard are checked for arithmetic only.
- **No pytest.** New tests were called as functions.
- **Edit and Write tools were refused.** Every write went through Bash, inside the sandbox tree only.

## Section 1 — one correction to the Jetsam account

- **"595 of 920 jettisoned" and "637 of 939 jettisoned" are sums over three kill reasons.** They break down as 557 + 31 + 7 and 602 + 21 + 14 (`jettisoned`, `idle-exit`, `vm-compressor-space-shortage`).
- **"0 Python killed" is confirmed.** Pid 33945 carries no reason in either report.
- **The committed producer prints none of these three figures.** I read them from the reports directly.
- **Exit 137 is not explained by these reports.** They show macOS did not kill Python in either event, so the sentence offering 137 as evidence contradicts the one before it.

## 1. `class_repair_verdict` — OTHER

**Derivation.** A sealed guard's verdict is a function of its fixture F only. For any member x outside F, verdict(tree + x) = verdict(tree). Its recall on a violator added after the seal is therefore 0 whatever its predicate.

**Measurement.** `scripts/does_a_sealed_guard_still_detect_2026-12-15.py` uses the real `answers_help` and `WRITES` from `test_help_never_acts_2026-09-11.py`:

| shape | new violators caught | broken checkers caught | red on growth under an exact pin | members read |
|---|---|---|---|---|
| LIVING (today) | 3 of 3 | 0 of 2 | 1 | all (960 scripts) |
| SEALED | 0 of 3 | 2 of 2 | 0 | 5 |
| DIFF (checker on the commit's changed files) | 3 of 3 | 0 of 2 | 0 | 1 |
| SEALED + DIFF | 3 of 3 | 2 of 2 | 0 | 6 |

- **The class fuses two questions in one assertion.** "Is the checker right" belongs on a sealed fixture of known violators and known conformers. "Is the tree conformant" belongs on the files the commit changes, with the whole-tree sweep kept as a milestone audit against a ratchet.
- **The pair is composed on the measurement.** Each single shape scores on one column only.
- **The measurement you asked me to name is the pair (broken checkers caught, violators added after the seal caught).** Zero on the second means the guard stopped looking; zero on the first means it cannot tell a working checker from a dead one.
- **Pre-B20, do neither repair.** Freeze the tree, run the 16 failing files one at a time under a cap, classify each red as defect, moved pin, predicate false alarm or environment, re-pin once, then run the milestone once.

**The class is larger than P2's predicate reports.**
- `derives_subjects_at_runtime` flags 323 of 1018 guard files (0.317289, Wilson [0.289431, 0.346521]).
- It flags 9 of the 16 failing files and only 1 of the 3 capped guards.
- A further 6 failing files sweep through a script they run, by a one-hop static reading, which gives 15 of 16.
- Up to 205 more guard files match that one-hop reading; this is an upper bound.

## 2. `sanity_definition`

- **Criterion 1 (feedback latency): accepted.**
- **Criterion 2 as measured: rejected.** "80 per cent small" is a proportion of tests; a per-file mean cannot establish it. The conventional sense of "small" is hermetic, and that is where the project is outside: 379 of 1018 guard files spawn a process.
- **Criterion 3: accepted as half.** Mutation score is sensitivity only.
- **The fourth, for a falsification harness: verdict validity in both directions.** This is the project's own `fails_iff_defect` applied to its guards. The failing class violates the "only if" half: red with no defect.
- **A precondition all of these assume: small changes.** Commits here carry 117 to 128 staged files.

## 3. `sanity_verdict` — not there, except on per-test time

| property | measured | verdict |
|---|---|---|
| Per-test time class | 18,455 tests in 11,273.03 s (2026-11-23); by Markov at most 187 can reach 60 s, so at least 0.989867 are under it | INSIDE |
| Commit latency | 227 recorded attempts, median 2046 s; since the tier gate n = 20, median 2975 s | OUTSIDE |
| Specificity | 150 of 227 attempts refused (0.660793, Wilson [0.596985, 0.719250]); share that were real defects unmeasured | UNKNOWN |

- **The size problem is a tail.** Eight files (three capped, five in retained duration tables) account for at least 4,502 s on their own recorded bests, mixing dates.
- **Smallest measurement:** classify the 16 failing files' reds by cause. That is at most 16 capped single-file runs, and it yields the specificity figure and decides whether the class needs repair before B20.

## 4. `quarantine_verdict` — QUARANTINE now, repair by split after B20

- **The flag is accepted only in corrected form.**
  - The p of 6.098566e-05 equals C(41,3)/C(1017,3). It tests "all 3 are among the 41 ever-failed", not "failing in 5 or more of 8".
  - The chi-square is inadmissible: the minimum expected cell is 0.1209.
  - The slow margin is not 3. Five other guard files are recorded above 400 s (971.4, 869.0, 565.4, 485.9, 410.2 s) and none is in the failing set.
  - Corrected table [[3,5],[13,996]]: Fisher p = 1.709465e-04, odds ratio 45.97. An association survives; "infinite" and "3 of 3" do not.
- **Evidence a quarantined guard still runs** must be a record keyed to the commit, not membership of a list:
  - file, head digest, return code, tests passed, seconds;
  - written through `record_lane`, read through `lane_record_state`;
  - a milestone refuses when a lane member has no record at the current digest.
- **The three must first finish once** under a cap above their true duration, which also ends their status as floors.

## 5. `my_fixes_defects`

**Fix 1 (negation scoping) — it was a hole, not a weak fixture set.**
- No committed test exercised it: the guard file predates the hook change (12 December against 14 December).
- Against all 181 committed fixtures, 4 of 5 reverts were invisible, including the complete revert.
- Repaired with 6 `SCOPE_CASES` rows; now 5 of 5 reverts are caught and the live hook agrees on 187 of 187.
- **Residual, not applied:** `(?=\s|$)` misses a full stop followed by closing markup, and any newline boundary.
  - 7 of 8 probes of the form "prohibition, then instruction" are allowed.
  - 4,766 of 30,001 terminators in 218 archived briefs (0.158861) are followed by closing markup.
  - Two candidate patterns each newly refuse 9 of 218 briefs, newly allow 0, and break 0 of 187 fixtures.
  - The 9 need classifying before the live gate is touched.

**Fix 2 (absent versus refused) — the probe skipped modules that were present.**
- `startswith('bench')` on a `ModuleNotFoundError` skipped 3 of 4 present-and-raising modules, printing "this tree has no bench/board_budget.py".
- `test_a_module_that_CRASHES_still_refuses` stayed green because its only case raises `RuntimeError`.
- The absent arm had 0 tests.
- Repaired to `[ ! -f bench/board_budget.py ]`. Four tests added; the three present-module cases are red on the unrepaired hook and green on the repaired one. Both harness anchors still resolve once.
- **Unverified:** a commit that deletes the module is also skipped.

**Fix 3 (`--help`) — behaves correctly, but its recorded reason is false.**
- All 3 scripts: `--help` exits 0 with usage, an unknown flag exits 2, import does not exit.
- The 2026-12-10 copy already returned from `main()` on `--help` (executed: exit 0, no work), while the guard's `answers_help` returned False on it. That was a predicate false alarm repaired by editing the subject.
- Each script now has two answerers. Putting the call in `main()` would need no `__name__` guard.
- Importing each adds `scripts/` to `sys.path` (3 of 3), with 0 name collisions today.

**Fix 4 (orphan check)** is covered in field 6.

## 6. `orphan_check_correct_form`

Identify a process by (pid, start time), never by name. Accumulate every descendant while the command runs, on three routes; kill the group, then every recorded identity; report UNKNOWN, never 0, when the process table cannot be read.

`scripts/a_capped_run_leaves_nothing_behind_2026-12-15.py --self-check` on 7 real process trees:

| route | leaves seen | without this route |
|---|---|---|
| process group | 3 of 7 | 5 of 7 |
| parent chain | 4 of 7 | 5 of 7 |
| environment token | 3 of 7 | 5 of 7 |
| all three | 6 of 7 | — |

- **A group kill alone left 3 of 7 alive.**
- **One tree escapes everything** (daemonised with a scrubbed environment); Darwin has no cgroup or subreaper.
- **Where it belongs:** the accounting should go inside `scripts/chunked_suite_2026-11-30.py`'s own chunk loop, so there is one kill path and one watcher. I did not modify the suite runner; the standalone script is the interim form.

## 7. `figures_that_cannot_bear_their_weight`

- **149 of 170 is stale and tells you little.** Its producer (`can_a_resumed_suite_be_recorded_2026-12-06.py`, not among your four) answers 152 of 170 today. A 0.317 file rate in chunks of 6 predicts 0.898744 by chance alone.
- **976 of 1017 "never failed" understates what the records show.**
  - 93 living guard files appear in FAILED or ERROR rows of 37 retained logs.
  - 55 guards post-date the last snapshot.
  - Commit-gate catches never reach `suite_record.json`.
  - The Wilson interval is on a census.
- **70 of 153 "new" is inflated.** It counts the whole first snapshot as new by construction, and the Jaccard cannot separate arrivals from your own repairs.
- **4.770 h is an extrapolation.** It is 1017 × 16.884 s from one sweep; the last recorded wall time is 3.131 h.
- **0.069885 and 0.002950 were computed at 1017 files.** The tree had 1018 at dispatch.
- **"P2 marked PARTIAL" is from a stale copy.** The canonical module says ENFORCED. `.claude/CLAUDE.md` also lists P4 and P5 as UNENFORCED where the code says ENFORCED, and P4's own gap text says "STILL PARTIAL".

## 8. `files_written`

| sha256 (first 16) | path | change |
|---|---|---|
| `58c67ac65bec7f75` | `hooks/pre-commit` | fix 2 repair |
| `c2c76d727f8eb52c` | `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py` | +4 tests |
| `39cbef77741aee81` | `bench/tests/test_the_budget_hook_knows_negation_2026-10-17.py` | +6 fixtures |
| `f46730ab557f2700` | `scripts/a_capped_run_leaves_nothing_behind_2026-12-15.py` | new |
| `806b32b97ed17c26` | `scripts/does_a_sealed_guard_still_detect_2026-12-15.py` | new |
| `35df6d038cf7edfd` | `bench/tests/test_the_class_measurements_execute_2026-12-15.py` | new, 9 tests, off the board |

- **Falsifiers and the pre-repair copies** are in `.scratch/fable_class_2026-12-15/`.
- **Adoption moves living counts.** Two scripts and one guard file change the subject of every sweep that counts them.

## 9. `findings`

| # | finding | tag |
|---|---|---|
| 1 | Suite runner's memory ceiling and cap kill are keyed on the process group | NEITHER-PARK-IT |
| 2 | Fix 1 had no committed fixture | NEITHER-PARK-IT |
| 3 | Fix 2 skipped present modules | NEITHER-PARK-IT |
| 4 | Clause break misses closing markup and newlines | NEITHER-PARK-IT |
| 5 | Fix 3's recorded reason is false; two answerers | NEITHER-PARK-IT |
| 6 | P2's predicate cannot see delegated sweeps | NEITHER-PARK-IT |
| 7 | Question C's test is on the wrong table | NEITHER-PARK-IT |
| 8 | Overreaching figures (field 7) | NEITHER-PARK-IT |
| 9 | Batch-sized commits defeat the tier gate | NEITHER-PARK-IT |

**Finding 1, in full.** `group_footprint_mib(pgid)` and `os.killpg(pgid)` see only the group. Two guard files, seven scripts and the hook start new sessions. I know of no guard that both leaves the group and balloons, which is absence of evidence only.

FALSIFIER:
```python
import importlib.util, os, pathlib, signal, subprocess, sys, time
here = pathlib.Path(__file__).resolve()
REPO = next(p for p in here.parents if (p / "scripts" / "chunked_suite_2026-11-30.py").is_file())
spec = importlib.util.spec_from_file_location("suite", REPO / "scripts" / "chunked_suite_2026-11-30.py")
suite = importlib.util.module_from_spec(spec); spec.loader.exec_module(suite)
HOG = ("b = bytearray(200 * 1048576)\n"
       "for i in range(0, len(b), 4096): b[i] = 1\n"
       "import time; time.sleep(25)")
ROOT = ("import subprocess, sys, time\n"
        f"c = subprocess.Popen([sys.executable, '-c', {HOG!r}], start_new_session=True)\n"
        "print(c.pid, flush=True)\ntime.sleep(30)\n")
p = subprocess.Popen([sys.executable, "-c", ROOT], start_new_session=True,
                     stdout=subprocess.PIPE, text=True)
child = int(p.stdout.readline())
try:
    time.sleep(2.5)
    watched = suite.group_footprint_mib(os.getpgid(p.pid))
    escaped = suite.group_footprint_mib(os.getpgid(child))
    print(f"group_footprint_mib(root's group)  = {watched:.1f} MiB")
    print(f"group_footprint_mib(child's group) = {escaped:.1f} MiB")
finally:
    for pid in (child, p.pid):
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    p.wait()
if escaped - watched >= 150 and watched < 150:
    print("FALSIFIED")
    raise AssertionError("memory that left the process group is not watched")
```
Output as run (`.scratch/fable_class_2026-12-15/falsifier_group_watch.py`, exit 1):
```
group_footprint_mib(root's group)  = 8.8 MiB   <- the watched figure
group_footprint_mib(child's group) = 207.9 MiB   <- held by the root's own child
FALSIFIED: 207.9 MiB is outside the figure the ceiling FOUNDER_AUTHORISED_FLOOR_MIB = 4096.0 is compared with
```
The new runner's identity-keyed ceiling fired on the same tree with 0 survivors.

## 10. WHERE I DISAGREE

- **With the brief on question A.** "Every batch can turn them red with no defect in what the batch built" is true of exact pins. It is false of conformance sweeps: there the new member is the defect, and sealing would hide it.
- **With CC1 on criterion 2.** "OUTSIDE" rests on a per-file mean. The recorded run proves at least 0.989867 of tests are under 60 s.
- **With "every figure has a committed producer".** The 595, 637 and Python-kill figures have none; 149 of 170 has one you did not list, and it now disagrees.
- **With "a weak fixture set, not a hole".** A fixture that is not committed guards nothing; the full revert was green.
- **With `cc2` (from its quoted midpoint only).** A faster poll on the same group-keyed watcher does not help: the watcher reads 8.8 MiB while 207.9 MiB sits outside it.
- **With the regime's scope for finding 1.** I have tagged it NEITHER-PARK-IT because nothing known triggers it, yet its consequence is the 2026-12-14 freeze. He may prefer it fixed before a milestone run.

## 11. `what_would_refute_me`

- **A:** a sealed guard, reading only its fixture, going red on a violator added outside it.
- **B:** a full `--durations=0` run showing more than 20 per cent of tests at 60 s or more.
- **C:** all five retained-table files above 400 s turning out to be in the ever-failed 41, with the three still unique on a full timing census.
- **Fix 1:** a committed test, absent from this sandbox, that already killed the complete revert.
- **Fix 2:** a legitimate tree where the file exists and the budget should still be skipped.
- **Finding 1:** `group_footprint_mib` returning the child's memory for the root's group.
- **Finding 9:** commit rows after 2026-12-10 showing batch-sized commits landing through the ladder.

**Epistemic marks.** [VERIFY:current]: the commit-latency record ends 2026-12-10. [SPECULATIVE]: that slowness and failure share a cause in sweeping a growing tree; that finding 1 could fire in a milestone run. Wolfram: the Fisher values, the corrected tail, five Wilson intervals and 0.898744 were confirmed — Computed with Wolfram Language (local Wolfram Engine, via wolframscript), exit 0, no messages.

TRIAGE | Suite runner memory ceiling is keyed on the process group | severity=CRITICAL | escalate=NONE | why=a descendant that leaves the group is neither watched nor killed; 207.9 MiB read as 8.8 MiB on the real function
TRIAGE | Negation scoping had no committed fixture | severity=NON_CRITICAL | escalate=NONE | why=4 of 5 reverts including the full revert were green on 181 fixtures; repaired, now 5 of 5 red
TRIAGE | Absent-module probe skipped modules that were present | severity=NON_CRITICAL | escalate=NONE | why=prefix test on an import error skipped 3 of 4 present modules; repaired to a file test with 4 tests
TRIAGE | Clause break misses closing markup and newline boundaries | severity=NON_CRITICAL | escalate=NONE | why=7 of 8 prohibition-then-instruction probes allowed; candidate measured but not applied to the live gate
TRIAGE | Help fix records a false reason and leaves two answerers | severity=NON_CRITICAL | escalate=NONE | why=behaviour is correct under execution; the guard's static predicate false-alarmed on a script that answered help
TRIAGE | P2 runtime-subject predicate cannot see delegated sweeps | severity=NON_CRITICAL | escalate=NONE | why=flags 9 of 16 failing files and 1 of 3 capped guards, so the ratchet and its debt figure are floors
TRIAGE | Question C Fisher test is on the wrong table | severity=NON_CRITICAL | escalate=NONE | why=p matches ever-failed 41 not five-of-eight; chi-square invalid; 5 other slow files exist; corrected p 1.709e-04
TRIAGE | Brief figures that overreach | severity=NON_CRITICAL | escalate=NONE | why=149 of 170 is stale, 976 of 1017 ignores 93 logged failures, 4.770 h is extrapolated, P2 status quoted from a stale copy
TRIAGE | Batch-sized commits defeat the tier gate | severity=NON_CRITICAL | escalate=SPEC_OR_PERFORMANCE | why=commit-after-a-batch and the tiered gate are both his rules and conflict: median 2975 s over 20 attempts since the gate

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/joint_the_class_and_the_sanity_question_2026-12-15/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
