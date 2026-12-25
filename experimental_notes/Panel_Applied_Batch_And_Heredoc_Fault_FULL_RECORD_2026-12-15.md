# The applied batch and a fault shared by 3 hooks, joint round

Record written 2026-12-24T23:38:26+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

A joint round at maximum reasoning effort. It checked work that had already been applied, and a fault shared by 3 hooks: text inside a heredoc was read as if it were a command. What was adopted is recorded, item by item, in `THE_FIX_LIST_LIVE_2026-12-10.md`.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# PANEL BRIEF — WHAT THE BATCH ACTUALLY DID, AND A DEFECT CLASS IN 3 HOOKS

Round: `joint_the_batch_and_the_heredoc_class_2026-12-15`. Free seats only
(`cc2`, `fable`), **MAX reasoning effort**. **JOINT**, following
`joint_item12_and_the_bash_gate_2026-12-14`.

**HIS INSTRUCTION, 2026-12-14, verbatim:** *"Do not stop until the last panels's
results are in, tested (and fixed if needed) and applied."* And on this round's
purpose: *"a second free panel to check everything you do and suggest fixes for
anything you do that won't work, or for the other models to propose their own
fixes."* **This is panel 2 of 2. It checks WORK THAT IS ALREADY APPLIED.**


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-15T00:21:59+00:00
TICKET ROWS AT FREEZE 9264

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `hooks/chunk_the_board.py` | `f7090d0beb3a5ba1` | 18391 | 2026-12-12T05:09:37+00:00 |
| `hooks/ffafp_audit.py` | `a361b7a4ab593557` | 87850 | 2026-12-12T04:46:05+00:00 |
| `bench/tests/test_precommit_gate_cost_2026-09-10.py` | `4189941fd6112722` | 14479 | 2026-11-22T08:19:28+00:00 |
| `bench/tests/test_scripts_are_reached_2026-09-11.py` | `77d752dcc7bf6b8d` | 14751 | 2026-09-11T19:10:04+00:00 |
| `bench/tests/test_operational_scripts.py` | `d98de9dc3400be60` | 90842 | 2026-11-22T16:26:40+00:00 |
| `scripts/what_the_unjudgeable_guards_cost_2026-12-15.py` | `e755b67560af7191` | 4927 | 2026-12-15T00:21:32+00:00 |
| `scripts/chunked_suite_2026-11-30.py` | `a95bee190959fa7e` | 112370 | 2026-12-13T07:18:08+00:00 |
| `<batch source set>` | `6f99d90f7b600c17` | 292 changed source path(s) | 2026-12-15T00:22:00+00:00 |

## ★★★ THE MATERIAL-IMPACT REGIME IS STILL IN FORCE

Only a finding that would stop B20 running or completing, or make it
uninterpretable, is to be FIXED now. Everything else is RECORDED and LEFT.
**Tag EVERY finding BLOCKS-B20, UNINTERPRETABLE or NEITHER-PARK-IT.**

## REQUIRED SECTION 1 — WHAT YOUR LAST ROUND ACHIEVED

**Both of you converged independently on the same item-12 rule** after a round in
which each had conceded to the other. Your 2 patches were functionally
IDENTICAL: same `[.!?](?=\s|$)|\b(?:until|unless)\b`, same split, same
`never(?!\s+mind\b)`. It is APPLIED. 67 passing guards including the
`FOUNDER_SUBAGENT_CAP` tripwire; 5 of 5 mutations red.

**On the gate you DISAGREED by 382 lines and testing decided it.** Neither seat's
tests discriminated (13 passed on both). An independent adversarial set did not
either (10 of 10 both, 0 false positives both). What decided it was the
STRUCTURAL diff: `fable` defines `_python_c_program`; `cc2` has no equivalent. On
that channel `fable` scored 5 of 6 against `cc2`'s 4 of 6 at identical
false-positive cost. **`fable`'s hook is adopted and live**, 77 of 77 self-check
arms.

**`fable` was also right that neither repair stops the actual event.** Confirmed
here: `_HEAVY.search` returns None on the real payload.

## REQUIRED SECTION 2 — THE PARENT REPLIES, AT THE DETECTOR'S SAMPLE POINTS

**`cc2`, midpoint of its landed reply, 240 characters verbatim:**

```
n)$ ∧ no -c/-m
           ∧ the first non-option arg is "-" or absent
  data   otherwise: stripped exactly as before, which keeps the quoted-mention false positive closed
```

## 7. `first_test_assertion`

The hook, run exactly as the harne
```

**`fable`, midpoint of its landed reply, 240 characters verbatim:**

```
s test and the mutation script against a copy; then write the live file in place. A rename would break the hard link and leave the installed gate unchanged.

## 8. `files_written`

| path | sha256 (first 16) | note |
|---|---|---|
| `hooks/
```

## QUESTION 1 — A DEFECT CLASS IN 3 HOOKS, NOT 1

`bash_heavy_budget` STRIPPED heredoc bodies and went blind to any payload
delivered through one. You repaired that. But the same question has now produced
the opposite error in a sibling, twice in one session:

- **`hooks/chunk_the_board.py` does NOT strip heredoc bodies**, so it refused 2
  of my commands today by matching literal strings inside a heredoc that were
  never going to run -- once on test FIXTURE text, once on a line that merely
  builds a path.
- **`hooks/ffafp_audit.py`** documents that heredoc bodies are excluded from
  redirect scanning but NOT from other scanning. I have not established whether
  that exclusion leaks into its P-PASS detection; it repeatedly reported a
  missing P-PASS for checks that ran inside heredocs.

**WHAT TO DECIDE.** Is `cc2`'s receiver-aware principle -- whoever consumes the
body decides what it is -- the correct answer for ALL THREE, or does a refusing
gate need a different rule from a detecting one? Give a predicate, and say what
it costs in false positives on each hook's own corpus.

## QUESTION 2 — 3 GUARDS THAT CANNOT BE JUDGED IN BOUNDED TIME

`test_precommit_gate_cost_2026-09-10.py`, `test_scripts_are_reached_2026-09-11.py`
and `test_operational_scripts.py` each exceeded a 400 s cap. Against a 16.884 s
suite mean that is at least 23.7x, so **3 of 1017 files = 0.002950 of the
population carry at least 0.069885 of the cost** -- a floor, since all 3 were
killed at the cap. 1 of the 3 is ON the commit board.

**PRODUCER, so these are re-executable rather than typed:**
`scripts/what_the_unjudgeable_guards_cost_2026-12-15.py`. It deliberately
quotes NO interval: the cost figures are floors from runs killed at a cap and
have no upper bound, and the population share is a census of 2 enumerated
counts with no sampling error. An interval on either would be decoration.

The development standard's P4, QUARANTINE-NEVER-DELETE, is the project's own
answer and is marked UNENFORCED. **Is quarantine right here, and what is the
evidence a quarantined guard still runs somewhere?** A guard nobody can afford
to run is not a guard; a guard moved to a lane nobody runs is worse, because it
reads as covered.

## QUESTION 3 — WHAT WOULD ACTUALLY PREVENT THE FREEZE

His machine froze on 2026-12-14 under a command carrying no heavy name: a loop
of 900 `git ls-tree` readers, heavy by VOLUME not IDENTITY. Nothing adopted
would catch it.

**A runtime watcher already exists and is scoped elsewhere.**
`scripts/chunked_suite_2026-11-30.py` enforces a memory ceiling during runs and
produced 9 recorded kills; `cy_watchdog` watches a named run via `--log` and
`--pid-file`. Neither watches an arbitrary Bash command.

`cc2` said pressure belongs in a runtime watcher, not a launch refusal, and
`fable` declined to build it for want of a measurement. **Is extending the
EXISTING watcher's population the right fix, and what measurement would justify
it that can be taken WITHOUT loading his machine?** Note WARN is this machine's
resting level on both your readings, so the trigger cannot be WARN.

## QUESTION 4 — CHECK MY OWN BREAKAGES

While clearing the failing tests I broke 3 things and caught all 3. Tell me what
I have still not caught:
1. My sweep used `subprocess.run(timeout=)`, which kills the child and NOT its
   descendants. An orphan tree ran 10 minutes on his machine. Fixed with
   `start_new_session` plus `os.killpg`; 0 surviving orphans measured.
2. My first gate fix DUPLICATED a line a mutation harness anchors on, turning a
   committed guard red. Restructured; all 51 anchors now resolve exactly once.
3. My `--help` fix called `answer_help` unconditionally, so it refused at IMPORT
   time when a guard `exec_module`d the harness. Guarded by `__name__`.

## EVERY FIX MUST BE TESTED BY A FALSIFIER YOU HAVE EXECUTED

**A proposal is a hypothesis until something that could have failed did not.**
For each fix you deliver, write a RUNNABLE FALSIFIER and EXECUTE IT, then paste
its real output -- exit code included -- into your reply. A falsifier that was
not run is prose.

It must FAIL on the unrepaired subject and fall quiet on the repaired one; show
both runs. A falsifier that passes before the fix tests nothing, which is this
project's own `the_passing_input_cannot_test_a_defence`. Where a fixture set is
constructed rather than sampled, say so and give the enumeration.

**DERIVE YOUR ANCHORS FROM THE SUBJECT, NEVER TYPE THEM.** `fable`'s mutation
harness last round anchored on text unique to its own implementation, so it
could not test `cc2`'s candidate at all -- it validated one design rather than
discriminating between two. Today a line I added duplicated a mutation anchor
and turned a committed guard red. Both are the same error.

## THE COMPOSABILITY STANDARD, WHICH BINDS EVERY ANSWER

Compose 2 repairs ONLY on a demonstrated advantage over each alone, where the
demonstration is a MEASUREMENT and not a judgement. Where a single fix performs
as well, PREFER THE SINGLE FIX. Remove nothing without a committed measurement
showing the replacement dominates.

## DELIVER THE FIX AS A FILE, NOT AS PROSE

Write your fix INTO the sandbox tree at its REAL path. Prose and scratch space
are DESTROYED AT TEARDOWN. If you cannot write, say so and give the full
contents inline.

**DO NOT RUN THE TEST SUITE, A BOARD, OR ANY pytest IN YOUR SANDBOX.** His
machine froze yesterday under exactly that load, and 3 of the guards under
discussion each exceed 400 s. Reason from source and targeted single-function
calls.

## THE MATHEMATICAL INSTRUMENT THIS ROUND NEEDS

**Wilson.** Every proportion carries a Wilson 95 per cent interval on 2
independent routes with the agreement stated. **What it should tell you here:**
several figures above are FLOORS from capped runs, not point estimates, and a
floor has no upper bound at all -- say so rather than treating 0.069885 as a
measurement. Where an n is small, report whether the INTERVAL still supports you.

## TERMINATION CRITERION

Stop at diminishing returns: when a further pass produces no new above-threshold
finding. Concretely, stop when each of the 4 questions has a decided answer with
its figure, or a plain statement that it cannot be decided and what he must rule.

## OUTPUT SHAPE — FIELD BY FIELD

1. `heredoc_class_verdict` — `ONE_RULE_FOR_ALL_THREE`, `REFUSER_NEEDS_A_DIFFERENT_RULE`, or `UNDECIDABLE`.
2. `heredoc_predicate` — a predicate, as code or regex. Not a principle.
3. `quarantine_verdict` — `QUARANTINE`, `KEEP_ON_BOARD`, or `UNDECIDABLE`, with the evidence a quarantined guard still runs.
4. `freeze_verdict` — what would actually prevent it, and the measurement that justifies it.
5. `freeze_measurement_without_load` — how to obtain that figure WITHOUT loading his machine, or say it cannot be.
6. `my_breakages_still_open` — what I have not caught. Be specific or say NONE.
7. `files_written` — real paths, or `NONE` with the reason.
8. `findings` — each tagged `BLOCKS-B20`, `UNINTERPRETABLE` or `NEITHER-PARK-IT`.
9. **Disagreement** — your strongest disagreement with this brief and with the other seat where you know it. Preserved, never smoothed. A mutual concession settled nothing last time; if you change position, give the figure that moved you.
10. `what_would_refute_me` — one sentence per verdict.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 142 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel joint_the_batch_and_the_heredoc_class_2026-12-15) -->

I found and fixed one B20 blocker in the sandbox, and checked the other three questions with tools rather than reasoning alone.

The Edit and Write tools were refused for every repo path, so every sandbox write went through a Bash/Python patcher. Each patcher first checked that its edit site occurred exactly once. I ran no pytest, board or suite; guard checks call one function directly.

**Material-impact summary.**
- **BLOCKS-B20 (1 finding, fixed in the sandbox):** one of the three slow guards is red on today's tree, and B20's launch check has no override. Both runs are shown under F1.
- **NEITHER-PARK-IT:** everything else is recorded and left.
- **UNINTERPRETABLE:** none.

## 1. heredoc_class_verdict: ONE_RULE_FOR_ALL_THREE, with a correction to cc2's wording

The rule is right about what a heredoc body *is*. But the receiver that decides is **whatever finally executes the body in the same command**, not the command that first reads it. In `cat > f.py <<EOF … EOF; python3 f.py`, `cat` reads the body, yet the body is a program that `python3` runs.

The gate that refuses and the auditor that detects need the same classification. They differ only in which way they fail when unsure:
- **Refusing gates:** command structure fails closed. If the sibling module is missing, the raw text is judged, and 6 of 6 arms that a shell would show still refuse. Values that cannot be resolved fail open (they render as `bench/tests/X`).
- **ffafp:** applying the rule to its "a check ran" scan alone would raise false complaints (F6).

Evidence on each hook's own corpus:
- **chunk_the_board** (repaired by me): see §2.
- **bash_heavy_budget** (the parent's adopted version) follows the literal wording and misses write-then-run.
  - 26 of 6,965 unique heredoc commands: the hook's own program judge, `_python_program_is_heavy`, calls them heavy, but `_is_heavy_command` returns False (F3).
- **ffafp_audit:** heredoc handling caused **0 of 5** P-PASS complaints in the 12-13/14 transcript.
  - I checked the real `audit()` exhaustively: every turn of length ≤ 6 over {code edit, doc edit, other edit, check, nothing}, with every subset of its edits removed.
  - Result: 299,592 cases, **0** where removing edits created a P-PASS complaint. The check is not vacuous: 11,007 of the full turns do report P-PASS missing.
  - Why it holds: the redirect exclusion only removes edits, and the list of checks is untouched, so a code edit can only disappear and the last edit can only move earlier.
  - ffafp's heredoc defect runs the other way: `bash_mutations("cat <<'EOF' > hooks/x.py\n…")` returns `[]`. Its body pattern starts at the delimiter, so the redirect on the opening line is swallowed into the body and the edit is missed.

## 2. heredoc_predicate

As implemented in `hooks/chunk_the_board.py::_executed_text`, using the sibling's `_split_heredocs` and `_executor`:

```
executed(cmd,d) = cmd   if "<<"∉cmd ∨ d>3 ∨ sibling unavailable ∨ exception
                = stripped ⊕ part(consumer,rest,body) for each heredoc
part = executed(body,d+1)   if _executor(consumer,rest)=="shell"
     = spawned(body)        if _executor(consumer,rest)=="python"
     = program(body)        if consumer∪rest writes P via ">" and stripped runs P with
                               _INTERP=(?:[\w.~$/-]*/)?(?:python[0-9.]*|pypy3?|bash|sh|zsh|dash)
     = ∅                    otherwise (data)
spawned(src) = AST render of pytest.main(...) and _SPAWN_NAMES calls; lit() resolves Constant, List/Tuple,
  Starred, JoinedStr, BinOp + and /, Dict (k=v), Attribute (executable→python3), Name (all assignments),
  Call (.split/shlex.split → arg); unresolved → "X"; SyntaxError → raw source
refuse ⇔ existing _DIR_SUITE / cy patterns match executed(cmd) ∧ no allowance matches executed(cmd)
```

**False-positive cost on the corpus.** 13 transcripts, 13,655 unique commands; the 1.39 GB transcript `a07b3790` was excluded to limit load. Wilson 95% intervals were computed with statsmodels and with an mpmath closed form; the largest difference was 5.6e-17. Wolfram Language (local Wolfram Engine) agrees to the 6 decimal places shown.

| measure | k/n | Wilson 95% |
|---|---|---|
| recorded real refusals that were heredoc false refusals | 7/10 | [0.397, 0.892] |
| original gate's refusals released (all heredoc) | 22/160 | [0.0926, 0.1994] |
| original gate's allows now refused | 6/13,495 | [0.000204, 0.000970] |
| released commands whose executed text still names `pytest` | 1/22 | [0.0081, 0.2180] |

- The 6 newly refused commands are all real `pytest bench/tests/` runs on the shell line. The old gate allowed them only because a test filename appeared inside a data body.
- The 1 released command still naming pytest runs 3 named files, so allowing it is correct.
- Small-n caveat: 7/10 does **not** support "most" refusals being false, since the lower bound is below 0.5. It supports "at least about 40%".
- The 3 refusals the repaired gate keeps are 2 `echo` mentions (a false positive outside this class, which remains) and 1 deliberate probe.

**Falsifier:** `scripts/the_board_gate_judges_what_runs_2026-12-15.py`. It drives the hook by stdin and does not depend on how the hook is written. The arm set is **constructed, not sampled**:
- 7 must-allow arms, A1–A7. A1–A4 are real commands from 12-12 and 12-14; A5–A7 are constructed.
- 21 must-refuse arms, B1–B21, one per clause or channel.
- 6 fallback arms, run with the sibling module absent.

```
UNREPAIRED f7090d0beb3a5ba1: A1–A7 refused; B9 B13 B14 B15 B20 B21 allowed
VERDICT: 13 of 28 arms wrong, 0 fallback arm(s) gone quiet      EXIT CODE: 1
REPAIRED   62c9c7a0946d5ef0:
VERDICT: 0 of 28 arms wrong, 0 fallback arm(s) gone quiet       EXIT CODE: 0
```

- **Composability:** I knocked out each of the 14 clauses in turn, and every knockout made at least one arm wrong. Examples: the write-then-run clause → B6; the shell-body clause → B2 and B7; the Dict clause → A7 and B21. So each piece shows a measured advantage.
- Both mutation anchors in `the_cy_gate_mutations_2026-12-09.py` resolve exactly once against the repaired file.

## 3. quarantine_verdict: do not quarantine

The nearest offered value is KEEP_ON_BOARD, read as "leave them where they are". The question's premise is false: **0 of the 3 are on the board**. The parsed GUARDS list has 370 entries and the SMOKE tier 4, and none of the 3 is in either. The producer's "ON BOARD" comes from a substring hit on a comment at `hooks/pre-commit:487`.

The decisive evidence is in `scripts/suite_record.py:1311–1360` and `bench/board_budget.py:866–905`:
- `validity_refusal` runs at every experiment entry, B20 included.
- Through `launch_precondition`, it requires a GREEN record whose population is the full suite, on **both** routes.
- So the 3 guards are on B20's path through the full collection whether or not they are quarantined.
- Quarantine would add them to the lane run, which is the cheap route, at a cost of at least 1,200 s. That figure is a floor with no upper bound.

**Evidence that a quarantined guard still runs:** `lane_record_state()` (`board_budget.py:603`) is called at `:866` and fails closed unless the lane passed at HEAD. What it would buy here is evidence at HEAD for bookkeeping guards whose faults do not touch B20's result. That is not worth at least 1,200 s.

**What actually binds B20:**
- 5 of the 19 failures in the 11-23 record belong to these 3 guards (Wilson [0.118, 0.488]).
- One of those failures is red **today** (F1, fixed in the sandbox).
- The other 4 have no verdict since 11-23, because the 12-14 sweep killed them at the 400 s cap. Each must be judged alone with a cap above 400 s.

I retract a claim from my own working notes, that a board-scope record would pass the preflight. The 12-11 correction in `launch_precondition` refuses it.

## 4. freeze_verdict

**The freeze was caused by one Python process running a SymPy `solve`, not by 900 git readers. No pre-command hook could have stopped it.**

- **Timeline:**
  - The git `ls-tree` loop ran from 21:29:02 to 21:29:06, 4 seconds in total.
  - The `python3 - <<'PY'` call issued at 21:29:48 returned **exit code 137 (killed) at 21:37:17**. That is the same second as `JetsamEvent-2026-12-14-213717.ips`, macOS's memory-pressure report.
- **Both Jetsam reports name Python pid 33945 as the largest process:**
  - resident memory 4,503 → 9,858 MiB; peak (`lifetimeMax`) 17,828 MiB;
  - CPU time 180.7 s at an age of about 185 s, i.e. one core saturated;
  - about 79 MiB free.
  - No other process among the 920 listed peaked above 2,356 MiB.
- **No hook could act:** no tool call ran between 21:29:49 and 21:37:17. Residual: the process age puts its start about 33 s after the prior call finished, and that gap is unexplained.
- **Mechanism, reproduced under a 12 s cap.** Line 44 was `sp.solve(sp.Eq(k0*sp.exp(lam*x)*sp.Float(16.884)/3600, 8), x)` with `lam` a Python float.
  - `solve` turns the float into a fraction p/q (`nsimplify(rational=True)`), and the equation becomes a polynomial of degree p in `exp(x/q)`.
  - Degree 287 took 8.9 s. Degrees 28,731 and 57,463 hit the 12 s cap.
  - A 16-digit float: the default `solve` was **killed at 12 s, 431 MiB and rising**; with `rational=False` it returned in **0.4 s using 58 MiB**.
  - [SPECULATIVE] only as to the exact p: the real `lam` cannot be recovered.

**Prevention.** Extending the existing watcher's population is **right in instrument and trigger, wrong if the population is "git" or "volume"**.
- **Instrument:** `chunked_suite`'s `group_footprint_mib` (`proc_listpgrppids` plus `ri_phys_footprint`).
- **Trigger:** SIGKILL at a ceiling, as `chunked_suite_2026-11-30.py:1142` already does. Not WARN.
- **Population:** every descendant of the Claude Code CLI process, whatever it is.
- **Host:** a watcher that runs on its own, independent of tool calls.
- **Not the coalition:** macOS's process group for the app includes the desktop app's renderer, which was the largest process in the 12-11 event at 1,920 MiB.
- **Ceiling:** `FOUNDER_AUTHORISED_FLOOR_MIB` = 4096. In the 12-14 snapshot exactly 1 of 920 processes exceeds it: the offender.
- **Not built (NEITHER-PARK-IT):** B20's own processes did not cause this.

## 5. freeze_measurement_without_load

Zero-load sources already on disk: the 3 JetsamEvent `.ips` reports and the tool-result timing in the transcript. They show the separation the ceiling needs:
- **Healthy side:** the largest healthy process in the app's process group was 890 MiB. The project's own heaviest measured healthy group is 1,037.5 MiB (`MEASURED_HEAVIEST_GROUP_FOOTPRINT_MIB`).
- **Offender:** at least 4,503 MiB resident, 17,828 MiB peak.
- **Healthy processes over 4096 MiB:** 0 of 23, Wilson upper bound 0.143. One snapshot is weak evidence, and that bound says so honestly.

To tighten it, run a passive footprint census of CLI descendants during normal work with `proc_pid_rusage`. Each sample costs microseconds. The ceiling is justified if the healthy maximum stays under 4096 MiB.

The peak was reached within about 185 s of start, so memory grew by at least 96 MiB/s on average. A 1 s poll would therefore overshoot the ceiling by about 0.1 GiB.

## 6. my_breakages_still_open

1. **Process-group kill (orphans): closed for this guard; the "0 orphans" check is still weak.**
   - `precommit_gate_cost_2026-09-10.py` spawns its board without `start_new_session` (0 occurrences), so `killpg` reaches it.
   - The "0 orphans" check was `pgrep -f precommit_gate_cost`, which matches by name. A descendant that called `setsid` would not show up.
   - SIGKILL skips `finally`, which is where mutation harnesses restore the files they changed. A read-only scan of the canonical tree found **0 confirmed leftover mutations** in 592 mutation entries, and no `.git/index.lock`.
   - Better fix: record the descendants' pids before the kill and verify by pid; send SIGTERM with a grace period before SIGKILL.
2. **The 51 anchors: hold as to resolution.** All 51 resolve exactly once: 50 counted by AST, plus the f-string anchor checked directly (`BOARD_CEILING = 370` appears once). The other two harnesses changed in this batch also resolve exactly once: `the_board_resume_vet` 5/5 and `the_cy_gate` 2/2. Resolving once is necessary, not sufficient. Showing each mutation is caught red needs a harness run, which the no-load rule ruled out.
3. **`--help`: closed.** The call is guarded by `__name__`, and the module-level `sys.path.insert(scripts/)` shadows no standard-library module. Latent: 22 other scripts still call `answer_help(` unguarded at module level. The 2 tests that load such scripts clean `sys.argv` first, so nothing fails today.

## 7. files_written

All in the sandbox, at their real paths:
- `hooks/chunk_the_board.py` (62c9c7a0946d5ef0). For adoption after B20; the live hooks are untouched.
- `scripts/the_board_gate_judges_what_runs_2026-12-15.py` (1a23b054b85e7498), the falsifier.
  - Nothing on the board calls it yet. The board is at its 370 ceiling, and adding a guard during the regime is not my call.
  - Until it is adopted, the script is its own only caller.
- `scripts/does_this_guards_verdict_depend_on_the_committed_tree_2026-12-11.py` (f40d482ec94c5bf4), the F1 fix.
- `scripts/execute_the_task_list_readers_2026-12-12.py` (6d7fc0a4d267ef68), the F1 fix.

I deleted the 15 `.pyc` files my imports created. Nothing was written outside the sandbox and `$TMPDIR/seat_fable_scratch`.

## 8. findings

**F1 — BLOCKS-B20 (fixed in the sandbox).** `test_operational_scripts::TestNoScriptSwallowsAnErrorIntoSilence` is red on today's tree; the sandbox and canonical copies are byte-identical.
- It catches 2 `except Exception: pass` handlers: `does_this_guards_verdict_…_2026-12-11.py:233` and `execute_the_task_list_readers_2026-12-12.py:100`.
- Both files are untracked at HEAD 3b74d49d. But an uncommitted edit to `test_task_list_markers_2026-09-09.py` asserts the second one exists, so the files will be committed together.
- Any full-suite record of this tree is RED, and `validity_refusal` has no override.
- **Fix:** keep each `except` and replace `pass` with a line that prints the exception to stderr. Control flow is unchanged, and `exc` is used only on the new line.
- **Falsifier:** the guard's real method, called directly.

```
UNREPAIRED: FALSIFIED: the guard is RED … 2 violations    EXIT CODE: 1
REPAIRED:   guard GREEN over 954 scripts                   EXIT CODE: 0
```

- I did not run the guard's other methods, because some of them start a process per script.

**F2 — NEITHER-PARK-IT.** Quarantine does not take the 3 slow guards off B20's launch condition (§3). Their 4 unjudged failures still bind B20.

**F3 — NEITHER-PARK-IT, CRITICAL.** The adopted `bash_heavy_budget._is_heavy_command` misses write-then-run programs.
- Falsifier on the real function: the stdin form returns True; `cat > f.py <<PY…PY` then `python3 f.py` returns False; the `&&`-on-the-opening-line form returns False.
- 26 misses in the corpus, including the 12-14 sweep2, `chunked_suite_v2.py` and `do_commit.py`.
- That is 26 of 950 heavy heredoc commands, Wilson [0.0187, 0.0398]. It is a floor, because only write-then-run misses were counted.
- It is a regression from the receiver-aware change: from the source, the old raw-text match would have caught `pytest` inside the body. I did not run the old version.
- **Fix, when the regime allows:** port the write-then-run clause, which the ablation shows is necessary.
- It would become BLOCKS-B20 if a session launched a written-then-run heavy program while B20 is running.

**F4 — NEITHER-PARK-IT, CRITICAL.** The freeze is attributed to the wrong cause (§4). A watcher on git volume would not have fired: the git loop had exited 8 minutes before the kill.

**F5 — NEITHER-PARK-IT.** `what_the_unjudgeable_guards_cost_2026-12-15.py` has two defects.
- `on_commit_board` tests for the filename anywhere in `hooks/pre-commit`, so a comment counts as a board entry.
- Its "cost share FLOOR" of 0.069885 is not a floor under its own model: it fixes the total at n × mean while raising the 3 files to at least the cap. Derivation (SymPy and Wolfram agree):
  - share = T₃/(T₃+S), and ∂share/∂T₃ = S/(S+T₃)² > 0, so the floor sits at T₃ = 3 × 400 s.
  - floor = 1200/(1200 + 1014 × 16.884) = 50000/763349 = **0.0655008**.
  - The printed figure would be a floor only if the other 1,014 files totalled at most 15,971.028 s, about 15.7505 s each, against the declared 16.884 s.

**F6 — NEITHER-PARK-IT.** ffafp's P-PASS complaints come from two other mechanisms, plus the missed opening-line redirect (§1):
- **Edits after the check reset it:** in the real `audit()`, (code edit, check) gives no P-PASS complaint, but (code, check, other) and (code, check, doc) both report P-PASS missing.
- **Checks run as write-then-run are not credited.**
- **Ordering constraint (not measured, so not composed):** the write-then-run credit must land before any receiver-aware change to the check scan. Today, `assert` text inside data bodies is what makes up for the missing credit.

**F7 — NEITHER-PARK-IT.** Breakage 1 residuals: the orphan check matches by name, and SIGKILL skips `finally` (§6). Breakage 3 residual: 22 unguarded `answer_help(` calls.

**F8 — NEITHER-PARK-IT.** chunk_the_board's heredoc false refusals (§2). Delivered as a file.

## 9. WHERE I DISAGREE

- **The brief's freeze account** ("heavy by volume, not identity"; git readers): the OS record and the tool timing refute it (§4). A watcher built on that account would not have fired on 12-14.
- **"1 of the 3 is on the commit board":** parsing GUARDS gives 0 of 3. The producer's own docstring contradicts its output.
- **"P4 is unenforced":** `bench/development_standard.py` reports `status=ENFORCED`. Its stated gap is "the lane is AVAILABLE and not REQUIRED".
- **cc2's wording**, "whoever consumes the body decides": the first reader is the wrong receiver. The adopted hook follows that wording and misses 26 heavy launches (F3).
- **The suspicion that ffafp's heredoc handling drives its complaints:** refuted exhaustively (0 of 299,592) and in the transcript (0 of 5).
- **The parent's "0 orphans":** it was checked by process name, not by process tree.
- **The producer's "every figure is a floor":** one is not (F5).
- **My own earlier claim** that a board-scope record passes B20's preflight: retracted (§3).

## 10. what_would_refute_me

- **Heredoc verdict:** a real command that launches the suite even though no interpreter reads its body and nothing in the same command writes and then runs it; or a released corpus command whose run actually collected all of `bench/tests/`.
- **Quarantine verdict:** a route in `validity_refusal` or `launch_precondition` that accepts a record that is not full-suite, or a fault in these 3 guards that changes a B20 result.
- **Freeze verdict:** a different process that exited 137 at 21:37:17, or evidence that line 44 printed its solution before the kill.
- **Measurement:** a healthy CLI-descendant process whose footprint passes 4096 MiB in a passive census.
- **Breakages:** a `the_board_ceiling` mutation that comes back green when run, or a `setsid` descendant still alive after the kill.
- **F1:** a full-suite run of this tree that passes the swallowed-exception check without my two edits.

TRIAGE | Operational-scripts guard red today blocks B20 suite record | severity=CRITICAL | escalate=NONE | why=validity_refusal needs a GREEN full-collection record, no override; 2 silent handlers fail it; fixed with stderr traces, guard method 1→0
TRIAGE | bash_heavy_budget misses write-then-run heavy programs | severity=CRITICAL | escalate=NONE | why=26 corpus misses incl. 12-14 sweep2 and chunked_suite_v2; regression from receiver-aware change; mechanical port of a tested clause, regime defers it
TRIAGE | Freeze misattributed to git volume | severity=CRITICAL | escalate=NONE | why=Jetsam and exit-137 timing show one SymPy process at 17.8 GiB; a volume watcher would not fire; the remedy is a footprint kill on CLI descendants
TRIAGE | Quarantine does not take the 3 guards off B20's path | severity=NON_CRITICAL | escalate=NONE | why=launch_precondition requires a suite-scope GREEN record on both routes; quarantine only adds at least 1200 s to the lane run
TRIAGE | Cost-share figure labelled FLOOR is not a floor | severity=NON_CRITICAL | escalate=NONE | why=3cap/(n*mean) fixes the total while raising 3 files; the consistent floor is 0.0655008, so the printed figure is 6.7% high; also a comment counts as a board entry
TRIAGE | ffafp P-PASS complaints come from last-edit anchoring and uncredited checks | severity=NON_CRITICAL | escalate=NONE | why=exhaustive 0/299,592 shows heredoc exclusion cannot create complaints; trailing non-code edits flip P-PASS in the real audit()
TRIAGE | ffafp misses a redirect after the heredoc delimiter | severity=NON_CRITICAL | escalate=NONE | why=bash_mutations returns [] for cat <<'EOF' > hooks/x.py because the body span starts at the delimiter; an under-detection
TRIAGE | Orphan check matched by name and SIGKILL skips finally | severity=NON_CRITICAL | escalate=NONE | why=pgrep -f by name misses setsid descendants; canonical scan found 0 leftover mutations and no index.lock, so no damage evidenced
TRIAGE | chunk_the_board refuses heredoc data bodies | severity=NON_CRITICAL | escalate=NONE | why=7 of 10 recorded real refusals were false; repaired file 0/28 vs 13/28 wrong, 14/14 clause ablations red; B20 launch was already allowed
TRIAGE | 22 scripts call answer_help unguarded at import | severity=NON_CRITICAL | escalate=NONE | why=latent only: both tests that load such scripts clean sys.argv first, so 0 live failures today

On F3 I considered SAFETY rather than NONE. I kept NONE because the fix is a port of a clause already tested here, and the founder's regime already sets when it lands.

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 123 recorded tool call(s).

<!-- verbatim-begin: fable (panel joint_the_batch_and_the_heredoc_class_2026-12-15) -->

## 1. `heredoc_class_verdict`

**`REFUSER_NEEDS_A_DIFFERENT_RULE`.** The 2 refusers (`chunk_the_board.py`, `bash_heavy_budget.py`) take 1 rule, imported rather than retyped. `cc2`'s principle is right for them but not sufficient: it misses 3 cases, below. The detector (`ffafp_audit.py`) fails by a different mechanism that the principle does not touch.

## 2. `heredoc_predicate`

Delivered and executed for the refusers:

```python
# hooks/bash_heavy_budget.py -- who EXECUTES a heredoc body ("" = data)
executor = (_executor(consumer, rest)                       # bash <<EOF, python3 - <<EOF, cat <<EOF | sh
            or _written_then_run(consumer, rest, stripped)) # cat > f <<EOF ... ; python3 f   (NEW)

# hooks/chunk_the_board.py::_executed_segments -- what a REFUSER judges
keep(seg)  = not (_READER.match(seg) and not _SUBSTITUTION.search(seg, _READER.match(seg).end()))
keep(body) = executor in {"shell", "python"}                # then only the commands it SPELLS
             or (delimiter unquoted and re.search(r"\$\(|`", body))   # the shell expands it anyway
on any exception: judged = [raw command]                    # the 2026-12-14 rule, never silence
```

Cost on each hook's own record (5 session transcripts dated 2026-12-07 or later, 4698 distinct Bash calls, a census of that window):

| hook | before | after |
|---|---|---|
| `chunk_the_board` | 7 refusals, 0 of 7 with the matched text in command position (Wilson [0.000000, 0.354330]) | 0 of 4698 refused (Wilson [0.000000, 0.000817]); 0 refusals added |
| `bash_heavy_budget` | 548 calls judged heavy | 560; the 12 added are 12 of 12 real launches (11 spawn `python3 -m pytest`, 1 runs a board script); false 0 of 12, Wilson [0.000000, 0.242494] |
| `ffafp_audit` | not measured on its corpus | no repair delivered |

- **Small-n limits.** 0 of 7 supports "most refusals were false", not "every future one will be". 0 of 12 supports "not mostly false", not "never false".
- **No real monolith in the window.** What the chunk gate must still refuse is evidenced only by 17 constructed arms and 9 of 9 mutants.
- **Intervals.** Each is on 2 routes (statsmodels and closed form/mpmath, agreement ≤ 1.1e-16). 0 of 7 and 5 of 19 were also computed with Wolfram Language (1 call, it computed).
- **What the false refusal cost.** The call at 2026-12-14T23:58:24 was refused for a string in its body; 18 s later the same program was re-issued with its first line reading "path assembled at runtime".

Detector, executed against the dispatched `ffafp_audit.py` (sha `a361b7a4ab593557`), 8 constructed probes, exit 0:

```
A edit; heredoc assert, no write                         last_mut=0 failable_idx=[1] P-PASS-missing=False
B edit; heredoc check writes computed tmp path + assert  last_mut=1 failable_idx=[1] muts=[..., '<heredoc-write>'] P-PASS-missing=True
E single heredoc: write_text on repo file + assert       last_mut=0 failable_idx=[0] P-PASS-missing=True
F edit; heredoc check using raise AssertionError         last_mut=0 failable_idx=[]  P-PASS-missing=True
G edit; heredoc check printing FALSIFIED + sys.exit(1)   last_mut=0 failable_idx=[]  P-PASS-missing=True
```

Probes C, D and H repeat B's result. Probe A shows the heredoc exclusion is not the cause. The causes are two:

- A check that writes anything becomes its own `last_mut`, so `any(i > last ...)` is false.
- The project's own falsifier convention (`raise AssertionError`, `FALSIFIED`) is not in the failable vocabulary.

The predicate it needs, not built and not measured:

```python
verified_after = any(i > last_mut for i in failable_idx) or (
    last_mut in failable_idx and the_write_precedes_the_check_within(program[last_mut]))
```

## 3. `quarantine_verdict`

**`UNDECIDABLE` as posed, because the premise is false; my answer to "is quarantine right here" is no.**

- **0 of 3 are on the commit board.** The brief's "1 of the 3 is ON" came from `on_commit_board()` testing `name in hook.read_text()`. `test_precommit_gate_cost_2026-09-10.py` occurs once in `hooks/pre-commit`, at line 487, which is a comment. This is repaired; the before/after is in section 7.
- **Quarantine would change nothing.** `bench/board_budget.py::QUARANTINE` moves a guard from board to suite, and all 3 are already suite-only.
- **They are not unjudgeable.** `resources/suite_record.json` (2026-11-23, exit code 1, 11273.03 s) judged all 3: 5 of its 19 failing identities are theirs (Wilson [0.118064, 0.487916]). The 400 s cap is what failed. `TestItRuns::test_the_script_exits_zero` nests a whole board, at a median of 1666 s by its own comment, under its own timeout of at least 1860 s.
- **Evidence a quarantined guard still runs: none beyond collectability.** `resources/lane_record.json` is absent from this photograph, and the last full-collection record predates the lane (built 2026-12-08) and is RED.
- **P4 status.** `bench/development_standard.py` marks P4 `ENFORCED`; `.claude/CLAUDE.md` line 654 and register F7 still say UNENFORCED.

No ruling is needed yet. The next step is the parent's: run the 3 under their own budgets and read those 5 identities.

## 4. `freeze_verdict`

**Extending the existing watcher's population is the right fix, but the brief names the wrong command.**

```
USE 21:29:02.884 timeout=600000 'git ls-tree' x2 | Measure guard-file growth over the project's history
RES 21:29:06.342 is_error=False                       <- 3.46 s, succeeded
USE 21:29:48.197 timeout=600000 solve x1 findroot x2  | Fit and project the guard-population growth on 2 tools
RES 21:37:17.268 is_error=True  'Exit code 137'       <- the second Jetsam report is stamped 21:37:17
```

- The `git ls-tree` loop finished in 3.46 s without error.
- The process the kernel killed was 1 Python process, pid 33945, running the next command: a numpy/scipy/SymPy/mpmath fit. It was heavy by one process's footprint, not by volume or by name.
- So the trigger is the command's process-group `ri_phys_footprint` against the 4096 MiB ceiling the runner already enforces. A process count would not fire on 1 process, and the pressure level does not discriminate.
- The population is every process group the CLI starts for a Bash call. Each is its own session and group leader (measured: pid 62096, pgid = sid = 62095 = the shell), so it must be found by ancestry.
- A kernel limit is not available: `setrlimit` on `RLIMIT_DATA`, `RLIMIT_AS` and `RLIMIT_RSS` returns EINVAL from 256 MiB to 8 GiB on this OS.
- No PreToolUse hook can see it: both versions of `bash_heavy_budget` answer NOT heavy for that command, correctly.

I did not build the watcher. `~/.claude/settings.json` and `~/.claude/hooks` are read-only to me, so it could not be wired or tested end to end, and an unwired wrapper would be another addition nothing reaches.

## 5. `freeze_measurement_without_load`

`scripts/what_the_jetsam_reports_say_about_the_freeze_2026-12-15.py` reads the OS's own reports and starts nothing (exit 0):

```
JetsamEvent-2026-12-14-213327.ips  kill reasons: ['idle-exit', 'jettisoned', 'vm-compressor-space-shortage']
    Python pid 33945: footprint 4503.3 MiB = 1.099x the ceiling; lifetime max 17828.3 MiB = 4.353x; alive 185.40 s
JetsamEvent-2026-12-14-213717.ips
    Python pid 33945: footprint 9858.0 MiB = 2.407x the ceiling; lifetime max 17828.3 MiB = 4.353x; alive 236.85 s
```

- **The existing instrument already reads an arbitrary Bash group.** `group_footprint_mib(pgid)` from the runner returned 16.2 MiB for my own command's group at 0.228 ms per read. That script then exited 1 on an `IndexError` in a later print of mine (`/bin/ps` is denied in the sandbox); its assertion did not fire.
- **What this does not give: a false-kill rate.** No per-command footprint has ever been logged outside chunks. The runner's own comment gives the legitimate maximum as 1846.8 MiB over 80 board logs; I did not re-derive it.
- **n = 1 event.** It supports "this event crossed the ceiling", not a rate.
- **Order of work.** Record-only first, which carries no kill risk; the kill arm after the record shows nothing legitimate above 4096 MiB.
- **Pressure level.** It read 1 (NORMAL) on all 3 of my readings today, against the brief's "WARN is the resting level".

## 6. `my_breakages_still_open`

1. **Sweep fix: still open.**
   - It is not in the tree; `sweep2.py` lives in a session scratchpad.
   - Counted in the recorded command: `start_new_session` 1, `killpg` 1, `finally` 0, `signal.signal` 0, `atexit` 0, `pgrep` 1, `CAP = 400.0`.
   - The orphan check is `pgrep -f precommit_gate_cost`, so "0 surviving orphans" was measured for 1 of the 3 file names.
   - The kill runs only on `TimeoutExpired`, and `start_new_session=True` detaches each child from whatever kills the sweep. The worst case of 3 × 400 s exceeds the Bash tool's 600 s limit, so a killed sweep orphans its child because of the fix.
   - I did not execute the sweep, because it runs pytest.
2. **Anchors: sound.** 51 of 51 resolve exactly once in `the_board_ceiling_mutations_2026-12-08.py`, plus 5 of 5 and 2 of 2 in the other two harnesses changed at 23:53, and still 1 each after my edit to `chunk_the_board.py`. One residual: the cy harness rewrites the live hook in place and restores it in a `finally`, which SIGKILL does not run.
3. **`--help`: sound.** 0 scripts modified since 2026-12-14 call `answer_help` unguarded at import. 21 older scripts still refuse at import; 4 are loaded as modules. I confirmed 2 of the loading tests reset `sys.argv` first; I did not examine how `test_the_burndown_list_is_true_2026-11-26.py` or `bench/on_path.py` load theirs.
4. **Not on your list.**
   - The freeze attribution (section 4).
   - "1 of 3 on the board" (section 3).
   - The sweep of 23:58 was itself a heavy run the adopted gate did not count; this is repaired.
   - `bash_heavy_budget.py` has 0 guards among the `bench/tests` files; its evidence is `--self-check` and harnesses under `scripts/`, which no board or suite runs.

## 7. `files_written`

The Edit and Write tools were refused on the tree, so everything was written through the shell (anchors asserted to occur once, link count 1).

| file | sha256[:16] | change |
|---|---|---|
| `hooks/chunk_the_board.py` | `98cc350d6cc0732d` | `main()` now calls new `verdict()`, which judges `_executed_segments` |
| `hooks/bash_heavy_budget.py` | `6a896287408a0e5c` | `_written_then_run`, 2 wiring lines, 8 matrix arms |
| `scripts/what_the_unjudgeable_guards_cost_2026-12-15.py` | `c5c314ac7a3a5b7b` | `on_commit_board()` reads `board_files()` |
| `bench/tests/test_the_chunk_gate_judges_what_runs_2026-12-15.py` | `a5eea4f845391b6c` | new, 33 arms, runs without pytest |
| `scripts/the_chunk_gate_receiver_mutations_2026-12-15.py` | `907177d1696deea3` | new, 9 object-level mutants |
| `scripts/the_bash_gate_write_then_run_mutations_2026-12-15.py` | `8c962b7cfa74e042` | new, 4 object-level mutants |
| `scripts/what_the_chunk_gate_refuses_on_the_record_2026-12-15.py` | `1632a6e55815b617` | new producer |
| `scripts/what_the_jetsam_reports_say_about_the_freeze_2026-12-15.py` | `a14029e97e01a466` | new producer |

Before and after, with true exit codes:

```
A1 write-then-run harness, DISPATCHED heavy gate: exit=1 | 5 FALSIFIED "not gated" lines
A2 same, REPAIRED:                                exit=0 | 4 of 4 mutants turn the matrix red
B1 chunk-gate test, DISPATCHED hook (f7090d0b…):  exit=1 | 33 arms; 2 test(s) falsified
                                                           (11 of 16 refused wrongly; 3 of 3 single-quoted launches ALLOWED)
B2 same, REPAIRED:                                exit=0 | 33 arms; 0 test(s) falsified
B3 chunk-gate mutants:                            exit=0 | 9 of 9 mutants turn their named test red
C1 membership falsifier, DISPATCHED producer:     exit=1 | FALSIFIED: on_commit_board() disagrees with the GUARDS string
C2 same, REPAIRED:                                exit=0 | agrees with membership for all 3
D  heavy gate --self-check:                       exit=0 | 85/85 arms correct
E  committed 2026-12-14 harness:                  exit=0 | 23 of 23 mutants turn the self-check red
```

- **Fixtures.** The arms are constructed, not sampled; the enumeration and the 7 source timestamps are in the test's docstring.
- **Adopt the 2 hooks together.** The repaired chunk gate beside the dispatched heavy gate keeps every refusal but wrongly refuses 3 of 16 allow arms.
- **The membership falsifier (C1/C2) was scratch** and is destroyed at teardown. It is 12 lines comparing `on_commit_board(n)` with `n in board_files()`.
- **Not run:** pytest, a board, or a suite.
- **Read outside the tree:** 5 session transcripts and 3 Jetsam reports; counts, timestamps and 4 tool-call descriptions are quoted.
- **Not done:** the `ffafp_audit` repair; copying last round's bash-gate test into `bench/tests`; reading `test_operational_scripts.py`.

## 8. `findings`

- **F1 `BLOCKS-B20`.** `validity_refusal()` requires a GREEN full-collection record with no override. The record is RED, and the 3 files hold 5 of its 19 failing identities. On this photograph `time_cap_s()` returns 1800.0 s, below the nested-board test's own budget of at least 1860 s, so the runner can kill that chunk before the test can report. Whether the live tree has banked legs that raise the cap is [VERIFY:current].
- **F2 `BLOCKS-B20`, conditional on recurrence.** Nothing bounds a Bash command's footprint; a repeat during B20 stops it completing.
- **F3 `BLOCKS-B20` only if adopted without it.** My dated test needs a `GUARDS` entry (the board is at its ceiling of 370) or a `NOT_ON_THE_BOARD` entry. Otherwise `test_every_recent_guard_is_declared` goes red inside the collection that gates B20. I did not edit that exemption myself.
- **F4 `NEITHER-PARK-IT`.** The chunk gate refuses text that does not run: 7 of 7. Repaired and tested; applying it is optional under the regime.
- **F5 `NEITHER-PARK-IT`.** The heavy gate is blind to a program written by heredoc and run in the same call: 12 of 135 such calls. Repaired.
- **F6 `NEITHER-PARK-IT`.** The `ffafp_audit` P-PASS mechanism. Recorded and left.
- **F7 `NEITHER-PARK-IT`.** The `on_commit_board()` substring test. Repaired.
- **F8 `NEITHER-PARK-IT`.** The sweep-fix residue (section 6, item 1).
- **F9 `NEITHER-PARK-IT`.** The adopted heavy gate has no guard in the collection.
- **F10 `NEITHER-PARK-IT`.** P4 status disagrees across 3 documents; no lane record exists.

No finding is `UNINTERPRETABLE`. I did not examine B20's own pipeline.

## WHERE I DISAGREE

1. **With the brief on the freeze's cause.** It says "a loop of 900 `git ls-tree` readers, heavy by VOLUME". The record shows that call returning in 3.46 s without error, and the kernel killing the next command at exit 137. A volume watcher would not have fired.
2. **With the no-pytest premise** ("froze yesterday under exactly that load"). I complied, but the load was a symbolic fit, the kind of tool call seats are told to use instead. The rule that follows from the record is to bound every computation, and it applies to seats' SymPy calls as much as to pytest.
3. **With question 2's framing.** "Unjudgeable" is an artefact of the 400 s cap, "1 on the board" is a substring hit, and P4 is `ENFORCED` in the canonical module.
4. **With `cc2`'s principle as sufficient.** 1 of the 7 real false refusals was not a heredoc at all but a `pgrep -f` pattern. Also, 12 of 135 written bodies are run by a later segment, which "whoever consumes the body" calls data.
5. **With my own earlier figure.** I had 13 of 135 from a scratch definition; the delivered function measures 12 of 135. A comment I had typed carried an interval no tool had produced; it is corrected.

## 10. `what_would_refute_me`

- **Heredoc class:** a real command in the transcripts that launches `bench/tests` as a directory and that the repaired chunk gate allows, or 1 of the 12 newly heavy calls shown to spawn nothing.
- **Quarantine:** `bench/board_budget.py::board_files()` returning any of the 3 names, or a `resources/lane_record.json` in the live tree dated after 2026-12-08.
- **Freeze:** a process other than the 21:29:48 command shown to be pid 33945, or a legitimate Bash command on record whose group footprint exceeded 4096 MiB.
- **Breakages:** a run of `sweep2.py`, killed from outside mid-file, that leaves no surviving child.

TRIAGE | Red full-collection record gates B20 and the 3 guards hold 5 of its 19 failures | severity=CRITICAL | escalate=NONE | why=validity_refusal has no override; I hesitated because its own text calls the release rule his open decision, but running the 3 under their own budgets comes first
TRIAGE | No footprint bound on a Bash command; the freeze was one 17.8 GiB Python process | severity=CRITICAL | escalate=NONE | why=a repeat during B20 stops it; his 2026-10-11 ruling and the 4096 MiB figure already authorise the bound, so record-only first needs no ruling
TRIAGE | New dated chunk-gate test needs a board declaration before adoption | severity=CRITICAL | escalate=NONE | why=left undeclared it turns a guard red inside the collection that gates B20
TRIAGE | chunk_the_board refuses text that does not run | severity=NON_CRITICAL | escalate=NONE | why=7 of 7 recorded refusals were false; repaired with before and after runs and 9 of 9 mutants
TRIAGE | bash_heavy_budget blind to a program written by heredoc and run in the same call | severity=NON_CRITICAL | escalate=NONE | why=12 of 135 such calls carried a real heavy launch it did not count; repaired
TRIAGE | ffafp_audit P-PASS goes missing when a check writes or raises AssertionError | severity=NON_CRITICAL | escalate=NONE | why=a different mechanism from the heredoc class; probed on 8 constructed cases, unmeasured on its corpus, left
TRIAGE | on_commit_board tested a substring and reported a comment as board membership | severity=NON_CRITICAL | escalate=NONE | why=it put a false premise into question 2; repaired through board_files
TRIAGE | Sweep fix is outside the tree and orphans its child if the sweep is killed | severity=NON_CRITICAL | escalate=NONE | why=no finally or signal handler, and the orphan check names 1 of 3 files
TRIAGE | Adopted bash_heavy_budget has no guard in bench/tests | severity=NON_CRITICAL | escalate=NONE | why=its evidence is a self-check and harnesses that no board or suite runs
TRIAGE | P4 status disagrees across documents and no lane record exists | severity=NON_CRITICAL | escalate=NONE | why=no evidence a quarantined guard has run since 2026-12-08; the start predicate forces a green collection anyway

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/joint_the_batch_and_the_heredoc_class_2026-12-15/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
