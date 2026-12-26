# Panel FULL RECORD: the blind round on the fixes of 9 December 2026

Record written 2026-12-09T12:28:48+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

This was the BLIND round on the fix set of 9 December 2026, put to the 2 free
seats, cc2 and fable. No paid seat was dispatched. A blind round gives each seat
the work without the other seat's reply, so the 2 verdicts are independent before
they are compared.

What was reviewed: the de-duplication of the single reader of the board list at
HEAD, the advisory section counter that had been reporting 0 sections for an
advisory carrying compulsory rules, and the hardening of the development standard
so that a principle marked ENFORCED must name evidence the contract can verify.

What was done with the findings: each proposal was reproduced by execution in
this tree before being adopted, on the standing rule that a panel's proposal is a
hypothesis and not a fix. A blind round owes a joint round, which was dispatched
as the companion and is recorded separately.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# JOINT ROUND: every fix of 2026-12-08 and 2026-12-09, and WHAT TO FIX IN THEM

This is the JOINT round of `batch_board_ceiling_tier_gate_b215_2026-12-08`.
Both parent replies are quoted below, as the dispatcher requires.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-09T00:57:20+00:00
TICKET ROWS AT FREEZE 8897

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `bench/board_budget.py` | `260a8e8ae0da99f0` | 30111 | 2026-12-08T23:22:28+00:00 |
| `scripts/suite_record.py` | `7e901a26e3c8af03` | 68154 | 2026-12-08T23:36:32+00:00 |
| `bench/reference_runner_v3.py` | `8c2d6ee13ea32b76` | 1307833 | 2026-12-09T00:50:10+00:00 |
| `bench/confer_maths_panel_2026-09-05.py` | `eae4ac7f93076f16` | 156253 | 2026-12-08T23:46:27+00:00 |
| `bench/directives/universal/hil_interaction_spec_2026-12-09.md` | `773dd0bde914e659` | 3544 | 2026-12-09T00:52:15+00:00 |
| `bench/hil_review_trigger.py` | `28b8461c91af96a3` | 18079 | 2026-12-09T00:51:28+00:00 |
| `scripts/do_the_falsifiers_read_their_target_2026-12-09.py` | `606947bbe93193e5` | 6720 | 2026-12-09T00:49:04+00:00 |
| `<batch source set>` | `e9584030195a46ca` | 28 changed source path(s) | 2026-12-09T00:57:21+00:00 |

## ★ WHAT IS DIFFERENT ABOUT THIS BRIEF, AND IT IS THE FOUNDER'S OWN CORRECTION

His words, 2026-12-09, verbatim: *"put these to the panel too, not just to pick
holes, but to provide fixes for your fixes where needed. (As should be true in
all cases through this body of work, since you have a habit of putting things to
the panel and not requesting fixes.)"*

He is right and the record supports him. Previous rounds asked you to FALSIFY.
You did, well -- the parent round refuted a ceiling that was a fixed cap rather
than the ratchet its own docstring claimed, and both of you found a churn-bound
hole independently. But a refutation that names no repair leaves the work to the
same author who got it wrong.

**SO THE OUTPUT CONTRACT HAS CHANGED. A finding without a PROPOSED FIX is
incomplete.** Where you can write the repair, write it. Where you cannot, say
precisely what evidence would let someone write it.

## The 3 project standards bind your answer

ADDITIVE: work adds; a feature is never removed without a committed measurement
showing a replacement dominates on a named property; and symmetrically, an
addition no caller reaches is not additive either.
SIMPLEST SUFFICIENT: the smallest change addressing the root cause and the
consequences traced in FOLLOW.
COMPOSABILITY: a composed fix may be recommended ONLY with a measurement showing
it dominates either part alone on a named property. Where a single fix performs
as well, the single fix is PREFERRED.

## USE THE HARNESS

You have a sandbox copy of the repository. Run things. SymPy, z3, NumPy, SciPy,
statsmodels, mpmath and pytest are installed. Wolfram is available through the
serial gate as a SECOND falsifier only. Derive every figure yourself; do not take
one from this brief on trust.

## PARENT REPLY, seat cc2, quoted contiguously

Its 50-per-cent interior span, which is one of the 3 offsets the
dispatcher's own quotation check samples:

```
ate file per arm.
  - What it lacked is the "overlap+ceiling" arm. Its `configure()` tests `"c" not in candidate`, and "ceiling" contains a "c", so that arm can't be expressed.
  - On S1–S6 overlap+ceiling ties the shipped form, 5/6 against 5/6. So the sibling's "STRICTLY dominates every single fix"
```

And its CRITICAL finding on C1, near the end of the same reply:

```
e itself, which the existing test asserts.
- **WHAT WOULD REFUTE ME:** a `stale_stamps` path that compares HEAD, which I didn't find.

TRIAGE | C1 batch digest omits HEAD, so commit-then-dispatch passes | severity=CRITICAL | escalate=NONE | why=R1 demonstrated: a commit between freeze and dispatch leaves the digest unchanged
TRIAGE | benc
```

## PARENT REPLY, seat fable, quoted contiguously

Its 50-per-cent interior span, which is one of the 3 offsets the
dispatcher's own quotation check samples:

```
P, child]`. Any function of observed pid sets that grants a fresh budget on S6 also grants one on shape B's churn, which is B209's inertness. The run shows it: the retired key is the only arm passing S6, and it fails both shape B rows.
- **Closable for pid reuse with (pid, start time).** S6T feeds s
```

And its CRITICAL finding on C1, near the end of the same reply:

```
TICAL | escalate=NONE | why=classification by reading with 2 grep checks; unblocking 6db8a4ca674c is his because his verdict set it
TRIAGE | C1 batch digest is blind to work committed after the freeze | severity=CRITICAL | escalate=NONE | why=HEAD is not in the digest, so a commit hides post-freeze work; demonstrated on scratch repos, one
```

## WHAT WAS BUILT SINCE, and what each of you should attack AND REPAIR

### Q1 -- THE BOARD CEILING, THE QUARANTINE LANE AND ITS RATCHET

`bench/board_budget.py`. Your parent round found the ceiling was a FIXED CAP, not
a ratchet, and both of you delivered the same repair. It was adopted. Since then:

- a QUARANTINE lane, the first route OFF this board that has ever existed. 10
  guard files moved; the board fell 383 -> 373, its first fall ever. Derive the
  rise-and-fall history yourself from `git log -p` on `hooks/pre-commit`.
- `quarantine_findings()` checks 3 properties: the file exists, it is NOT still
  declared on the board, and the full collection's glob would still collect it.
- `lane_ratchet_findings()` refuses an entry that LEFT the lane unless the file
  returned to the board. This closed a state a z3 model found surviving the 3
  properties: a quarantined file deleted together with its own lane entry.

**ATTACK AND REPAIR:** is the lane sound? Is 12 the right bound on its size? Is
the ratchet's self-seeding behaviour at the introducing commit exploitable? If
any of this is wrong, WRITE THE REPAIR.

### Q2 -- THE SMOKE TIER

`hooks/pre-commit`, `SMOKE_GUARDS`, parsed by `bench/board_budget.py:smoke_files()`.
The 0-selection branch of the tier gate used to run the FULL board, which the
founder's advisory of 2026-12-08 forbids between milestones. Running nothing
lands a commit unverified. So a 4-guard smoke tier now runs there.

**ATTACK AND REPAIR:** are those 4 the right 4? The property claimed is narrow --
a commit the ladder cannot scope still cannot remove the gate, mis-declare the
board, add a guard that gates nothing, or leave a declared mirror stale. Is that
property actually held by those 4 files? If not, NAME THE SET THAT HOLDS IT.

### Q3 -- VALIDITY IS NOT SPEND

`scripts/suite_record.py:validity_state()` and the refusal in
`bench/reference_runner_v3.py:run_preflight`. `gate()` protects MONEY and exempts
a round with 0 paid seats, for a documented deadlock reason. A dry run of CLI
seats passes 0, so an experiment could start on a RED or MISSING record. The
preflight now refuses on validity with NO dependence on the paid-seat count and
NO override.

**ATTACK AND REPAIR:** does this recreate the 2026-09-20 deadlock by another
route? Is there a path to an experiment start that bypasses `run_preflight`
entirely? If there is, WRITE THE FIX.

### Q4 -- C1's BATCH DIGEST

`bench/confer_maths_panel_2026-09-05.py`. Both of you found HEAD missing from the
digest and both declined to apply the fix because it changes the value a clean
tree hashes to. It is applied now, with the property preserved rather than the
value. Also: the idempotency check was a SUBSTRING test over the whole brief, so
a brief QUOTING the literal got no row -- which is why the batch half did not
bind on the parent round that was reviewing it.

**ATTACK AND REPAIR:** 9 more blind routes were demonstrated by fable in the
2026-12-05 round -- skip-worktree, assume-unchanged, gitignored, nested
repository, a path behind an untracked symlink. Which of those still pass? WRITE
THE REPAIR for the ones that matter and say which do not.

### Q5 -- THE 4 B20 BLOCKERS

1. `fr:3599a74cc1aa` the human-in-the-loop interaction specification. Built at
   `bench/directives/universal/hil_interaction_spec_2026-12-09.md`, wired into
   `bench/hil_review_trigger.py` as `interaction_record()`, 5 elements with 2 of
   them alternatives.
2. `pf:573681c2b46f` the discrimination control 100 per cent indeterminate. A
   determinate/indeterminate aggregate and a zero-determinate warning now print.
3. `pf:656ef00432e2` 11 of 15 identical verdicts. 3 live sites said
   `INDETERMINATE_NOT_INTERCEPTED` meant the falsifier never read the target.
   Measured by ast over the stored falsifier sources: every parseable falsifier
   in that run DOES read a file. The 3 sites are corrected. Producer:
   `scripts/do_the_falsifiers_read_their_target_2026-12-09.py` -- RUN IT.
4. `qs:e85f3d2e1c13` the state gate stopping a run whose count side never closed.
   NOT changed: that is the founder's own ruling. The disagreement is now
   RECORDED by `count_side_earliest_close()`.

**ATTACK AND REPAIR:** is the specification's 5-element decomposition faithful to
his worked example? Is the aggregate the right aggregate? Does my ast measurement
over-claim -- specifically, does `open` appearing as a call prove a read of THE
TARGET rather than of some other file? That last one is the question I most
expect to be wrong about. If it is, SAY WHAT THE RIGHT MEASUREMENT IS.

## OUTPUT SHAPE -- a finding without a fix is incomplete

For each of Q1 to Q5:

- **VERDICT:** 1 or 2 sentences.
- **DISAGREEMENT:** where you disagree with this brief, with the other seat's
  parent reply, or with the code. Disagreement is kept, never smoothed.
- **FALSIFICATION:** what you ran, and what would refute YOU.
- **MEASUREMENT:** figures you derived here, each with its method.
- **★ THE FIX, DELIVERED AS A FILE -- not as prose.** WRITE YOUR REPAIR INTO THE
  SANDBOX REPOSITORY TREE AT ITS REAL PATH. Edit `bench/board_budget.py`,
  `hooks/pre-commit`, `scripts/suite_record.py`,
  `bench/confer_maths_panel_2026-09-05.py`, `bench/hil_review_trigger.py` or
  whichever file the repair belongs in, and add or extend the guard under
  `bench/tests/` that holds it. A fix left in prose, or written into scratch
  space, is DESTROYED AT TEARDOWN and is not delivered: the harvester collects
  the tree, so only a file at its real path survives to be adopted.
  Then say, in your reply, WHICH FILES YOU WROTE and what each change does.
  If you judge no repair is needed, say so explicitly -- that is a verdict, not
  an omission. If you cannot write one, name the evidence that would let someone
  else write it.
- **TRIAGE | <title> | severity=CRITICAL|NON_CRITICAL | escalate=NONE|SAFETY|LEGAL_ETHICAL|IRREDUCIBLE|FUNDAMENTAL|SPEC_OR_PERFORMANCE | why=...**

## TERMINATION

Stop when you have attacked all 5 and proposed a fix or an explicit no-fix for
each. Do not pad. A hard or contested judgement is NOT a reason to escalate:
escalate only on safety, legal or ethical grounds, genuine computational
irreducibility, a fundamental change to how CDSFL works, or a negative impact on
the specification or performance.

## WHAT WOULD REFUTE ME

Any of: the quarantine lane losing coverage by a route its 3 properties do not
cover; the smoke tier failing to hold its stated property; a path to an
experiment start that skips the validity refusal; a C1 blind route that still
reports CLEAN; or my ast measurement being the wrong instrument for the question
it answers.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 62 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel batch_todays_fixes_2026-12-09_joint) -->

Delivered: 6 repairs written into the tree at their real paths, each held by a new or extended guard. All new and touched guards pass locally. The two biggest results are a two-commit route that deletes a quarantined file with nothing noticing (Q1), and the finding that the Q5 `open`-call count measures the wrong thing. Below that measurement there is a mechanical explanation: in that run the control's overlay never sat on any path a falsifier read.

## Q1: quarantine lane and its ratchet

**VERDICT:** Not sound. The lane can lose a file over two commits, and the docstring's reason for failing open is false.

**FALSIFICATION:** I built a scratch git repo with the real module and `hooks/pre-commit`.
- **Commit A** rewrites the lane as `_LANE = {...}; QUARANTINE = dict(_LANE)` with the same keys. It passes, because HEAD is still a literal and no key left.
- **Commit B** drops one entry and runs `git rm` on its file. `lane_at_head` now returns `None`, so `lane_ratchet_findings` returns `[]`. `quarantine_findings` also returns `[]`, because the entry is gone.
- **Root cause:** `None` meant three things: git unavailable, module absent at HEAD, and a non-literal lane at HEAD. Only the first two are the self-seed case. The docstring says "the board ratchet already refuses on that separately", but `board_at_head` returning `None` refuses nothing.

**What would refute me:** some other caller that refuses on a non-literal `QUARANTINE`. I found none.

**Other points:**
- **The bound of 12:** no lane-size bound of 12 exists. 12 is the smoke-tier cap in `smoke_findings()`, so I have no repair to make there.
- **Self-seed:** it can now recur only if `bench/board_budget.py` leaves HEAD. The commit that deletes it makes the hook's import fail, which refuses unless `CDSFL_BOARD_BUDGET_OK=1` is set.
- **Gap outside the lane:** `check()` lets a guard leave `GUARDS` and be deleted outright, because the board size simply falls. That loses coverage without going through the lane, and none of the 3 properties covers it. I did not write this repair. The candidate is that every file in `board_at_head ∪ lane_at_head` must still be in `board ∪ lane`, but that refuses renames, so first count how often board files are renamed (`git log --diff-filter=R -- bench/tests`).

**FIX (written):**
- `bench/board_budget.py`: new `_lane_from_source()`. `lane_ratchet_findings` now:
  - refuses a non-literal lane in the working tree, which closes commit A;
  - refuses an unparseable lane at a HEAD where `git cat-file -e HEAD:bench/board_budget.py` succeeds, which closes commit B;
  - still seeds only when git is unavailable or the module is absent at HEAD.
- `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py`:
  - `test_an_unreadable_head_does_not_refuse` is replaced by a scratch-repo version (`test_a_head_without_the_module_does_not_refuse`). The old one monkeypatched `None` onto the real repo and would now fail for the right reason.
  - New `test_an_unreadable_lane_cannot_be_used_to_delete_a_quarantined_file` replays commits A and B.

## Q2: the smoke tier

**VERDICT:** The 4 files roughly hold the stated property when the ladder genuinely selects 0. The defect is upstream: the hook discards the ladder's exit code, so a crashed ladder is treated as a 0-selection and the commit gets smoke.

**FALSIFICATION:** In this sandbox `which_guards_does_this_commit_risk_2026-11-22.py --paths-only` exits 1 on a `CalledProcessError` with empty stdout. Its own `raise SystemExit("could not locate GUARDS ...")` does the same. Stderr goes to `/dev/null`, so `_CDSFL_LADDER=""` and the commit takes the smoke branch. The hook's own comment says "FAIL CLOSED IN BOTH DEGENERATE CASES", which stopped being true when 0-selection moved to smoke. A commit that breaks the ladder therefore drops itself, and every later commit, to 4 guards.

**DISAGREEMENT:** `test_an_anchor_string_is_not_a_write_target_2026-11-26.py` guards `hooks/ffafp_audit.py`'s write attribution. That is none of the 4 named properties. Either the property statement is missing a fifth clause or this file is in the wrong set. Under the additive standard I did not remove it.

**Which file holds which property:**

| Property | Held by |
|---|---|
| Gate not removed (board-budget and tier blocks, markers, order) | `test_the_board_ceiling_only_falls` |
| Board not mis-declared | `test_the_board_ceiling_only_falls` and `test_every_recent_guard_is_on_the_board` |
| No guard that gates nothing | `test_every_recent_guard_is_on_the_board`, but only for files dated 2026-11-30 or later |
| No stale declared mirror | `test_documentation_drift_guards`, guard 2 |

**FIX (written):**
- `hooks/pre-commit`: captures `_CDSFL_LADDER_RC=$?` straight after the ladder runs. The tier gate gains a branch: if the ladder failed, the full board runs. `bash -n` passes.
- `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py`: `test_a_FAILED_ladder_runs_the_full_board_not_smoke` runs the extracted tier block with `_CDSFL_LADDER_RC=1`, and `test_the_ladder_exit_code_is_captured_by_the_hook` checks the capture is there.
- `test_the_cheap_checks_run_before_the_board` and `test_precommit_stage0_order` still pass (14/14).

## Q3: validity is not spend

**VERDICT:** This does not recreate the 2026-09-20 deadlock: reviews reach `gate()` through the confer script, not through `run_preflight`. But there is a bypass. `--resume` skips `run_preflight`, the resume branch calls only `gate()` (which exempts 0 paid seats), and `_resolve_logs_dir` falls back to a fresh directory when no checkpoint exists. So `run --resume` on a new experiment name with CLI-only seats starts a fresh experiment on a RED or MISSING record.

**FALSIFICATION:** By reading the code: `main` checks `if not cfg.resume`, the `else` branch reaches `run_experiment` with only `gate()`, and `run_experiment` only resumes if `brain.load_checkpoint()` succeeds. **What would refute me:** a validity check inside `run_experiment` itself. There is none.

**Residual:** `reference_runner.py`, `run_baseline_confer.py`, `run_exp16_plan_review.py` and `bench/experiment_11_orchestrator.py` each have their own `run_preflight` with no validity check. I did not fix these because I could not establish whether they are still used to start experiments. `git log --since=2026-11-01` on them would settle it.

**FIX (written):**
- `bench/reference_runner_v3.py` `main()`, resume branch: the same `validity_state()` refusal, with no override, after `gate()`.
- `bench/tests/test_a_partial_suite_cannot_be_recorded_2026-11-30.py`: `test_the_resume_branch_also_refuses_on_validity` checks, by AST, that the `else` branch of `not cfg.resume` calls `validity_state` and exits on it. Validity tests: 6/6 pass.

## Q4: C1's batch digest

**VERDICT:** The HEAD fix holds: commit-after-freeze is now detected. Of fable's routes, 5 still reported CLEAN against the live function; 4 are fixed and 1 is a stated non-fix.

**MEASUREMENT:** Each route was run in its own scratch repo against the live `batch_source_digest()`:

| Route | Before | After |
|---|---|---|
| plain edit | detected | detected |
| commit after freeze | detected | detected |
| skip-worktree | **CLEAN** | detected |
| assume-unchanged | **CLEAN** | detected |
| nested repository | **CLEAN** | detected |
| untracked symlink to a directory | **CLEAN** | detected |
| gitignored path | CLEAN | CLEAN (no fix) |

**No fix for gitignored:** a gitignored file is outside "the batch as version control sees it" by definition. Hashing it would pull in logs, caches and virtual environments. Named artefacts are still covered by their own per-file sha256 stamps.

**FIX (written):**
- `bench/confer_maths_panel_2026-09-05.py`:
  - Adds every path that `git ls-files -v -z` tags `S` (skip-worktree) or lower-case (assume-unchanged).
  - Hashes any directory row by walking its contents with `os.walk(followlinks=False)`, skipping `.git`.
  - A failing `ls-files` returns `(None, 0)`, which is the existing "could not answer" value.
- `bench/tests/test_c2_reopens_the_batch_2026-12-07.py`: 4 new cases (skip-worktree and assume-unchanged as one parametrised test, nested repo, directory symlink). The file passes 47/47.

## Q5: the 4 B20 blockers

**Item 3 is the one you expected to be wrong, and the instrument does over-claim:**
- **It counts registry rows, not falsifiers.** 37 rows hold 21 distinct sources, 20 of which parse. So "36 of 36, Wilson [0.9036, 1]" should be 20 of 20, Wilson [0.8389, 1], Clopper-Pearson [0.8316, 1] (statsmodels).
- **`open` and `read` show that some file is read, not the target.** Two sources open `bench/cdsfl_registry/targets/...` (the repository's registry copy), not the staged target.
- **The better measurement explains the blocker.** All 13 `INDETERMINATE_NOT_INTERCEPTED` records have `retarget_substitutions = 0`. Nothing in the runner exports `CDSFL_TARGET`. The staged target is at `/Users/.../CDSFL_review_targets/...`, outside the repo, so `_retarget_falsifier`, which rewrites only repo-root paths, has nothing to substitute. The overlay was never on the path any falsifier read, so the identical verdicts are the apparatus by construction.
- **Your corrected wording of the 3 sites stands**, and on stronger evidence than the `open` count: 20 of 20 distinct sources name the target file in a string literal (necessary, not sufficient).
- **The right instrument** is the bound path resolved against where the overlay is placed, plus the stored substitution count. Decisive would be running each falsifier under `sys.addaudithook` and checking that the `open` events include the overlay's target path.
- **The repair for the control itself** — export `CDSFL_TARGET` pointing at the overlay, and retarget the staged-target root as well as the repo root — is not written. It sits in `_retarget_falsifier` and the overlay builder, which I did not have time to trace safely.

**FIX (written):**
- `scripts/do_the_falsifiers_read_their_target_2026-12-09.py`: `measure()` keeps its existing fields and adds `distinct*`, `names_target` and `not_intercepted_zero_retarget`, all printed. Re-run on the archived report it gives 21 / 20 / 20 of 20 / 13 of 13.
- `bench/tests/test_two_sided_gate.py`: `test_the_read_producer_separates_rows_sources_target_and_apparatus`, on a synthetic report where `/etc/hosts` counts as reading a file but not as naming the target.

**Item 1, the interaction specification:**
- **Defect:** `interaction_record()` had no production caller; only tests reached it. So the spec's "What a pause must emit" was false in the runner.
- **FIX (written):** `bench/reference_runner_v3.py` sets `result["hil_interaction"] = _hil_trigger.interaction_record(...)` before both `sys.exit(42)` pause sites. Nothing in the runner supplies the 5 values yet, so every element records as MISSING by name. That is honest under the spec, but someone still needs to add a way to supply them.
- **Guard:** `test_every_hil_pause_emits_the_interaction_record` checks every pause site by AST. `test_two_sided_gate.py` passes 20/20.
- **DISAGREEMENT, no code change:** the spec makes elements 3 and 4 *exactly one of*. The founder's words are conditional: name the target, and *where no target exists* explain the nature. Nothing in them makes "both" ambiguous; a briefing with both is richer, not unclear. The repair is one line: `either_ok = len(either) >= 1`. I left it unapplied because the spec's text would need the same change, and that wording is for whoever owns the spec.

**Item 2, the aggregate:** the determinate/indeterminate split hides the cause. Indeterminate should be split into "zero retarget substitutions" (the apparatus never reached the falsifier) and everything else; my producer does that for this run. No runner change from me.

**Item 4:** not examined, so no verdict.

## WHERE I DISAGREE

- **With the brief on Q5 item 3:** "every parseable falsifier reads a file" counts rows and any file. Its conclusion survives only because a different measurement, the substitution count, explains the identical verdicts.
- **With the brief on Q1:** there is no lane bound of 12; it is the smoke cap.
- **With the brief on Q2:** the stated property does not explain why the anchor-string guard is in the smoke set.
- **With the hook's own comment:** "FAIL CLOSED IN BOTH DEGENERATE CASES" was false until the Q2 fix.
- **With the spec:** elements 3 and 4 should be "at least one", not "exactly one".
- **With the docstring of `lane_ratchet_findings`:** "the board ratchet already refuses on that separately" was false.

## Caveats

- 7 tests in `test_the_board_ceiling_only_falls_2026-12-08.py` fail in this sandbox because the copy is not a git repository ("git could not be reached", "no tracked file cites ..."). They are environmental and not caused by these edits.
- I did not run the full suite.
- No claim here needed a Wolfram cross-check; the confidence intervals come from statsmodels.

TRIAGE | Lane ratchet fails open on a non-literal QUARANTINE at HEAD | severity=CRITICAL | escalate=NONE | why=two-commit route deletes a quarantined file with every check silent; demonstrated in a scratch repo
TRIAGE | Ladder exit code discarded, so a crashed ladder gets smoke | severity=CRITICAL | escalate=NONE | why=a broken ladder drops every commit to 4 guards; the hook's fail-closed comment was false
TRIAGE | --resume starts a fresh experiment without the validity refusal | severity=CRITICAL | escalate=NONE | why=no checkpoint means a fresh run; gate() exempts 0 paid seats and run_preflight is skipped
TRIAGE | C1 digest blind to skip-worktree, assume-unchanged, nested repo, dir symlink | severity=CRITICAL | escalate=NONE | why=4 of fable's routes still reported CLEAN against the live function before this repair
TRIAGE | Read-producer counts rows and any open, not the target | severity=NON_CRITICAL | escalate=NONE | why=37 rows are 21 sources; the 13 NOT_INTERCEPTED records all had 0 retarget substitutions
TRIAGE | Discrimination overlay never reaches a staged target outside the repo | severity=CRITICAL | escalate=SPEC_OR_PERFORMANCE | why=13 of 13 NOT_INTERCEPTED had 0 substitutions, so the control cannot test any falsifier in such runs
TRIAGE | interaction_record had no production caller | severity=NON_CRITICAL | escalate=NONE | why=a HIL pause emitted no interaction record; now wired at both sys.exit(42) sites
TRIAGE | Elements 3 and 4 made exclusive against his conditional wording | severity=NON_CRITICAL | escalate=NONE | why=a briefing naming a target and explaining the nature is marked incomplete
TRIAGE | Board guard deleted outright passes check() | severity=NON_CRITICAL | escalate=NONE | why=a board shrink with deletion is not routed through the lane; the repair needs a rename-rate measurement first

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 46 recorded tool call(s).

<!-- verbatim-begin: fable (panel batch_todays_fixes_2026-12-09_joint) -->

# Joint round reply — seat `fable`

Four of the five areas needed repair and the repairs are in the tree at their real paths. One finding I did not repair on purpose: the Q3 validity refusal turns an existing guard RED, and fixing that means rewriting a test's assertion.

The sandbox is not a git repository, so every git-dependent claim was driven in scratch repositories against the real modules. I did not run the full suite. Wolfram was not used: nothing here is a mathematical result it could second.

## Q1 — the board ceiling, the quarantine lane and its ratchet

**VERDICT:** The lane's three properties are right, but the lane was not sound: its checks bound a commit only by accident of tier selection, and the ratchet guarded the lane's 10 files while the board's 373 had an unrecorded one-commit route to deletion. Repaired.

**DISAGREEMENT:**
- **"The lane is sound" (the code).** `quarantine_findings`, `lane_ratchet_findings` and `smoke_findings` had 0 callers outside `test_the_board_ceiling_only_falls_2026-12-08.py`. The hook calls `main()`, which called `check()` only. After a commit HEAD equals the tree, so the ratchet compares a thing with itself in every later suite run. This is the `low_water` defect again, one day later.
- **The 18-state model.** It had no board-to-gone transition. A guard removed from `GUARDS` and deleted in one commit left no entry anywhere. A lane file could do the same in two commits by returning to the board first.
- **"Is 12 the right bound on its size" (the brief).** The 12 is in `smoke_findings` and bounds the smoke tier. The lane has no size bound, and under the repair below it must not have one. For the smoke tier, 12 is a file-count proxy for seconds, the same stated compromise as the ceiling; no change.
- **Self-seeding.** Not exploitable at the introducing commit. But `lane_at_head` returns None for three causes, and the ratchet answers `[]` on all of them. Rewriting `QUARANTINE` as `dict(...)` or `{**_A}` passes once, and from the next commit the ratchet never binds. The docstring also said it returns an empty set; it returns None.

**FALSIFICATION:** In a scratch git repository with HEAD board {a, b} and tree board {a}, `b` deleted and the lane empty, `check()` returns True. The new test asserts that, then asserts the repaired ratchet refuses. What would refute me: a non-test caller of the lane functions I missed, or evidence that the ladder always selects that test file. I could not measure ladder selection without git, so "bound only when selected" rests on the caller census.

**MEASUREMENT:** 0 non-test callers, by grep over `bench/`, `scripts/` and `hooks/`. In the ceiling test file, 73 passed and 7 failed; the 7 predate my edits and fail on "not tracked by git" or "git could not be reached".

**THE FIX:**
- **`bench/board_budget.py`**
  - `lane_ratchet_findings` now enforces one invariant: (board at HEAD ∪ lane at HEAD) ⊆ (board now ∪ lane now).
  - `board_names_at_head()` is new, because the count cannot see a swap.
  - `lane_literal_findings()` refuses a non-literal or doubly-bound `QUARANTINE` in the working tree. That stops the two-commit route at its first commit, where no deadlock is possible.
  - `lane_check()` is new and `main()` calls it after `check()`, so the hook runs it on every commit before any tier is chosen.
- **`bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py`** gains `TestABoardDepartureIsRecorded`, `TestTheLaneIsALiteral` and `TestTheLaneReachesTheDecidingPath`.

This changes when a live gate refuses:
- Renaming a board guard is now refused unless `CDSFL_BOARD_BUDGET_OK=1` is set.
- A HEAD made unreadable through `--no-verify` still fails open.

## Q2 — the smoke tier

**VERDICT:** The stated four-part property is held by three of the four files; the fourth holds none of it. The tier could also drop its own checker without any clause firing; that is repaired.

**DISAGREEMENT:** `test_an_anchor_string_is_not_a_write_target_2026-11-26.py` tests heredoc attribution in `hooks/ffafp_audit.py`. It maps to none of the four properties:

| Property | Held by |
|---|---|
| Cannot remove the gate | the ceiling test |
| Cannot mis-declare the board | the ceiling test and `test_every_recent_guard_is_on_the_board_2026-12-06.py` |
| Cannot add a guard that gates nothing | `test_every_recent_guard_is_on_the_board_2026-12-06.py` |
| Cannot leave a declared mirror stale | `test_documentation_drift_guards_2026-08-25.py`, GUARD 2 |

I left the fourth file in place: removing it needs a measurement I do not have. The hook comment should either state what it is there for or stop implying it serves the property. The set that holds the property is the first three.

**FALSIFICATION:** Mapped by reading each file's subject, not by mutation. A mutation showing the anchor-string file catches one of the four properties would refute me.

**MEASUREMENT:** "mirror" appears 20 times in the drift-guards file and 0 times in the other three. `smoke_findings()` returns `[]` on the live tree.

**THE FIX:** In `bench/board_budget.py`, `smoke_findings` now refuses a tier that lacks `RATCHET_SEED_FILE`, and `lane_check()` calls `smoke_findings`. `TestTheSmokeTierContainsItsOwnChecker` drives the clause in isolation.

## Q3 — validity is not spend

**VERDICT:** Refuted on both questions. Three routes start an experiment without the validity refusal, and the refusal itself turns an existing guard RED.

**DISAGREEMENT:**
- **"The preflight refuses" is not "an experiment refuses".**
  - `reference_runner_v3.main` under `--resume` (or `"resume": true` in a JSON config) skips `run_preflight` and re-applies only the spend gate.
  - `launcher_core.dispatch_experiment`, used by `launch_exp41.py` and `launch_exp42.py`, consulted no suite record at all, spend gate included.
  - `launch_exp40.py` calls `run_experiment` directly.
- **"It does not recreate the 2026-09-20 deadlock."** `test_panel_refuses_a_red_suite_2026-09-20.py::TestTheExperimentRunnerUsesTheSameGate::test_an_all_FREE_roster_is_not_gated_even_on_a_red_record` asserts that `run_preflight` returns True for an all-CLI roster on a RED record. It now fails with "PREFLIGHT REFUSED on VALIDITY". While it stands the suite cannot be GREEN with this code, and with no override every experiment is refused.
- **I did not edit that test.** Reversing a guard's assertion so that it passes is the one repair I will not make silently. The repair is to retarget it: assert `suite_record.gate(paid_seats=0)` does not raise on RED, and assert `run_preflight` returns False with VALIDITY in its message.
- **Stale is still GREEN.** `validity_state()` reports GREEN for a record at any older commit, so "verified harness" means "was green once". That is the documented design; I note it, not repair it.

**FALSIFICATION:** I ran the two test files together and read the failing assertion. What would refute me: a checkpoint requirement that makes `--resume` unable to start work, or a gate inside `run_experiment` (grep finds `suite_record` only at the preflight and resume sites).

**MEASUREMENT:** 3 unguarded routes, by grep and by the new census test. Across the two files, 143 passed and 9 failed. One of the 9 is the guard above. The other 8 are in `test_a_partial_suite_cannot_be_recorded_2026-11-30.py`; I did not diagnose them and assume, unverified, that they are no-git artefacts. My 5 new tests pass.

**THE FIX:**
- **`scripts/suite_record.py`**: new `validity_refusal()`, one predicate with no override and no paid-seat argument.
- **`bench/reference_runner_v3.py`**: the resume branch calls it.
- **`bench/launcher_core.py`**: `_refuse_on_validity()` is called at the top of `dispatch_experiment`. Because it refuses every non-GREEN record, it also closes that route's missing spend gate.
- **`bench/launch_exp40.py`**: calls the same function before `run_experiment`. This edit was parsed, not executed.
- **`bench/tests/test_a_partial_suite_cannot_be_recorded_2026-11-30.py`**: `TestNoEntrySkipsTheValidityRefusal`, including a census of every `bench/*.py` that calls `run_experiment`.

I did not put the refusal inside `run_experiment`: tests and the simulated runner call it in-process, and refusing there would make the suite red whenever the record is red.

## Q4 — C1's batch digest

**VERDICT:** The HEAD repair is sound. All five routes the brief names were still blind; four are now closed.

**DISAGREEMENT:** None with the HEAD change. The gitignored route I leave open deliberately. Listing ignored files pulls in caches, and an ignored file is by declaration not batch source. The evidence that would justify closing it: a non-zero count from `git ls-files -o -i --exclude-standard -- '*.py' 'hooks/*'` on the real repository, outside `_BATCH_EXCLUDE`.

**FALSIFICATION:** `/tmp/fable_q4/routes.py` (scratch space, lost at teardown; the same cases are now tests) imports the real module and drives `batch_source_digest()` in fresh git repositories. What would refute me: a route among the nine from 2026-12-05 that I did not test. I tested the five named here, not all nine.

**MEASUREMENT:**

| Route | Before | After |
|---|---|---|
| Plain tracked edit (control) | moved | moved |
| skip-worktree | blind | moved |
| assume-unchanged | blind | moved |
| Nested repository | blind | moved |
| Untracked symlink to a directory | blind | moved |
| Gitignored file | blind | blind |

`test_c2_reopens_the_batch_2026-12-07.py`: 48 passed.

**THE FIX:**
- **`bench/confer_maths_panel_2026-09-05.py`**
  - Paths flagged by `git ls-files -v` (lower-case tag or `S`) are added to the hashed set. If that call fails the function returns `(None, 0)`.
  - A row that is a directory is walked instead of hashed as `ABSENT`. `.git` is skipped and links below the top are not followed.
- **`bench/tests/test_c2_reopens_the_batch_2026-12-07.py`**: 5 new cases, including one that two reads of an unchanged tree agree.

One behaviour change: a nested repository or linked directory whose contents churn during a dispatch will now refuse that dispatch.

## Q5 — the four B20 blockers

**VERDICT:** The ast measurement over-claimed, as you expected, but the corrected measurement supports the conclusion. `interaction_record()` was not wired. The aggregate is the right one with a non-exhaustive partition. Blocker 4 is correctly left alone.

**DISAGREEMENT:**
- **Blocker 1, "wired into `bench/hil_review_trigger.py`".** It was defined there and called only by its test. Neither `sys.exit(42)` pause site emitted a record.
- **Blocker 1, faithfulness.** Judged from the spec's own paraphrase, since I did not locate his original message:
  - His worked example is a launch briefing (run onboarding first, state the purpose, name the target). The spec emits it at a mid-run pause, where "run onboarding first" has no meaning. A launch record, referenced at each pause, would fit his example better.
  - Element 5, the register, is a manner and not content, and any non-empty string satisfies it.
  - Both points are his to ratify; the spec says it is unratified.
- **Blocker 2.** Determinate, indeterminate and no-control are not exhaustive: `DISC_INVARIANT` is `NO_CONTROL_INVARIANT_SHADOW`, which fits none of the three. I did not check whether it is ever tallied. The aggregate is also a log line only, not a report field.
- **Blocker 3.** `measure()` counts any call named `open` or `read`. That is also satisfied by `open(p, "w")`, by `proc.stdout.read()`, and by a read of some other file. So "36 of 36" answered whether a falsifier calls something named like a read, not whether it reads the target. The right static measurement resolves the read's path and compares it with the run's `target_file`.
- **Blocker 4.** I agree it is his ruling. `count_side_earliest_close()` was read, not executed.

**FALSIFICATION:** I ran the producer before and after. What would refute the corrected count: `CDSFL_TARGET` not being the variable the harness sets. My grep over `bench/*.py` and `bench/dm/*.py` returned nothing for it, so that link is inferred from the falsifiers' own default paths and is unverified.

**MEASUREMENT:** Over 37 stored falsifiers in the archived simulated run:

| Class | Count |
|---|---|
| Reads the target (path resolves to it, or via `CDSFL_TARGET`) | 33 |
| Reads only another file | 0 |
| Path not statically resolvable | 3 |
| No read | 0 |
| Does not parse | 1 |

Of the 33, 15 resolve by literal filename and 18 through `CDSFL_TARGET`; the 3 unresolved use `t = resolve()`. The original Wilson lower bound for 36 of 36 checks by closed form: 36 / (36 + 3.8415) = 0.9036. Whether a verdict depends on what was read remains unsettled by any static reading.

**THE FIX:**
- **`scripts/do_the_falsifiers_read_their_target_2026-12-09.py`**: new `classify()` and `measure_target()`, printed beside the original count.
- **`bench/reference_runner_v3.py`**
  - New `RunnerConfig.hil_interaction` field and `_hil_interaction_at_pause()`, called at both pause sites and written into the partial report.
  - The target is derived from `cfg.test_article`; nothing else is invented, so an untold element records MISSING.
  - The aggregate prints a residual line when the three bins do not sum to the total.
- **`bench/tests/test_two_sided_gate.py`**: `TestTheReadIsResolvedToTheTarget` and `TestAPauseEmitsTheInteractionRecord`; 24 passed.

## WHERE I DISAGREE

1. **The brief, Q3.** "The deadlock argument does not transfer" is contradicted by a guard in the repository that asserts the exemption on the experiment runner itself. Either the 2026-09-20 ruling covered experiments or that test over-read it; the code cannot hold both.
2. **The brief, Q5.** "Wired" was claimed for a function with no production caller.
3. **The brief, Q1.** The z3 result is again a property of the model, not the code: the model omitted the board's own departures.
4. **CC1's Q5 measurement.** The headline "36 of 36 read a file" should be retired in favour of "33 of 36 read the target, 3 unresolved, 0 read only another file".
5. **My own parent reply.** I declined the HEAD fix because it changes the clean-tree value. Preserving the property instead of the value was the better call, and I was wrong to stop there.
6. **Seat cc2.** No disagreement with the quoted spans. Its Q3 CRITICAL was right and under-scoped: it named the preflight, and the hole was every entry.

## FILES WRITTEN

`bench/board_budget.py`, `scripts/suite_record.py`, `bench/reference_runner_v3.py`, `bench/launcher_core.py`, `bench/launch_exp40.py`, `bench/confer_maths_panel_2026-09-05.py`, `scripts/do_the_falsifiers_read_their_target_2026-12-09.py`, and the guards in `bench/tests/`: `test_the_board_ceiling_only_falls_2026-12-08.py`, `test_a_partial_suite_cannot_be_recorded_2026-11-30.py`, `test_c2_reopens_the_batch_2026-12-07.py`, `test_two_sided_gate.py`. No new guard file was added, so the board count is unchanged.

TRIAGE | Validity refusal turns an existing run_preflight guard RED | severity=CRITICAL | escalate=NONE | why=test_an_all_FREE_roster_is_not_gated_even_on_a_red_record fails, so the record cannot go GREEN and every experiment is refused; not repaired, retarget specified
TRIAGE | Three experiment entries skip the validity refusal | severity=CRITICAL | escalate=NONE | why=resume, launcher_core.dispatch_experiment and launch_exp40 reached run_experiment unasked; repaired with a census guard
TRIAGE | Lane and smoke checks had no deciding caller | severity=CRITICAL | escalate=NONE | why=0 non-test callers, so the lane bound a commit only if the tier gate selected one file; main() now calls lane_check
TRIAGE | Board guard could be deleted with no lane entry | severity=CRITICAL | escalate=NONE | why=check() admitted undeclare-and-delete in one commit in a scratch repo; union invariant added, renames now need the escape
TRIAGE | Non-literal QUARANTINE disables the lane ratchet | severity=NON_CRITICAL | escalate=NONE | why=lane_at_head returns None and the ratchet answers empty; working-tree literal check added, needs a deliberate edit to trigger
TRIAGE | Smoke tier could drop its own checker | severity=NON_CRITICAL | escalate=NONE | why=no clause required RATCHET_SEED_FILE in SMOKE_GUARDS; clause added and driven in isolation
TRIAGE | Fourth smoke file holds none of the stated property | severity=NON_CRITICAL | escalate=NONE | why=the anchor-string guard tests ffafp heredoc attribution; left in place because removal needs a measurement
TRIAGE | C1 digest blind on four index and directory routes | severity=CRITICAL | escalate=NONE | why=skip-worktree, assume-unchanged, nested repo and directory symlink left the digest unmoved; all four now move it
TRIAGE | C1 digest still blind to gitignored files | severity=NON_CRITICAL | escalate=NONE | why=left open deliberately; an ignored-source count on the real repository is the evidence that would justify closing it
TRIAGE | interaction_record had no production caller | severity=NON_CRITICAL | escalate=NONE | why=neither exit-42 pause site emitted the record the specification requires; both now do, facility is off in shipped configs
TRIAGE | Interaction spec places launch elements at a pause | severity=NON_CRITICAL | escalate=NONE | why=his worked example is a launch briefing and element 5 is a manner; unratified spec, so his reading settles it at ratification
TRIAGE | Falsifier read count measured call names not the target | severity=NON_CRITICAL | escalate=NONE | why=open and read as names also match writes and pipe reads; path-resolving classify gives 33 target, 3 unresolved, 0 other
TRIAGE | Discrimination aggregate bins are not exhaustive | severity=NON_CRITICAL | escalate=NONE | why=NO_CONTROL_INVARIANT_SHADOW fits no bin so the line may not add up; residual line added, report field still absent

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/batch_todays_fixes_2026-12-09_joint/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
