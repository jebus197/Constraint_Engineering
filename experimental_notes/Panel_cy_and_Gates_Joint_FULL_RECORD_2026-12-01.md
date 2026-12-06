# The cy monitor and the two gates: the joint half

Record written 2026-12-06T01:24:29+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.



## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# JOINT ROUND: THE cy GATE, THE SPEND GATE AND THE BOARD LOCK

## ARTEFACT STAMPS AT DISPATCH

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `hooks/chunk_the_board.py` | `f7090d0beb3a5ba1` | 18391 | 2026-12-01T20:38:28+00:00 |
| `scripts/chunked_suite_2026-11-30.py` | `dd290399fb64a14c` | 58422 | 2026-12-05T16:02:35+00:00 |
| `scripts/cy_resume_2026-12-01.py` | `232ec1e9941d503d` | 15549 | 2026-12-05T16:02:35+00:00 |
| `scripts/suite_record.py` | `fac925a8cb076ec4` | 23307 | 2026-12-01T08:22:52+00:00 |
| `hooks/pre-commit` | `89866507f8a7d5db` | 99171 | 2026-12-05T16:02:35+00:00 |
| `bench/tests/test_cy_is_mechanical_2026-12-01.py` | `4169f9aae157f456` | 22591 | 2026-12-01T10:52:34+00:00 |
| `bench/tests/test_the_spend_gate_measures_possibility_2026-12-01.py` | `06084f056753551a` | 7583 | 2026-12-01T07:59:00+00:00 |
| `bench/tests/test_the_board_lock_binds_2026-12-01.py` | `aadcb88464575cfc` | 7816 | 2026-12-01T07:58:06+00:00 |

HEAD is `31490832 Clear 26 suite failures, and record the joint round that refuted my own claim` and nothing in this batch is committed. Every artefact above is
WORKING-TREE state and has MOVED since the blind round of cy_and_gates_2026-12-01 read it, which
is the entire point of this round.

## WHY THIS ROUND EXISTS

The blind round `cy_and_gates_2026-12-01` ran 2 free seats, `cc2` and `fable`, on the cy gate,
the founder's machine quota, the spend gate and the board lock. **Both seats
refuted most of what they were asked to attack.** Repairs were then built in this
tree in response. This joint round exists to answer 1 question that a blind round
structurally cannot: **did those repairs close what the seats found, and where the
2 seats DISAGREED WITH EACH OTHER, which of them was right?**

The dispatcher refused to open a new blind round while this one was owed, and that
refusal is honoured rather than overridden. `PANEL_SKIP_TOPOLOGY=1` exists and is
not used.

## ★ EACH SEAT'S OWN WORDS, 240 CONTIGUOUS CHARACTERS, VERBATIM

Pointing a seat at a directory is not exposure and nothing checks that it read it.
So each parent reply is quoted here directly. The full replies are in the sandbox
at `bench/logs/cy_and_gates_2026-12-01/cc2.json` and `.../fable.json` under the key `response`,
and the seat diffs at `.../seat_proposals.diff`. **READ THE FULL REPLIES. These
quotes exist so that neither seat can proceed without having seen the other's
actual words.**

**`cc2`, verbatim, the span at 25 per cent of its reply:**

`````
ropic.com:443 HTTP/1.1
FALSIFIED: paid host egressed via proxy with the tripwire installed and the gate waived
```
The tripwire only patches `getaddrinfo` in this process, which resolves only the proxy's name; the proxy resolves the paid ho
`````

**`cc2`, verbatim, the span at 50 per cent of its reply:**

`````
board prints `REFUSED -- board 13472 is already running` and the script prints `clean`.
   - The lock is now `${CDSFL_BOARD_LOCK_PATH:-/tmp/cdsfl_board.lock}`. The override is used by the existing lock test, which isolated itself through `T
`````

**`cc2`, verbatim, the span at 75 per cent of its reply:**

`````
e transcript-reader refutation:** I did not measure it, so I neither confirm nor dispute it.

### fix_paths
- `hooks/chunk_the_board.py`
- `scripts/chunked_suite_2026-11-30.py`
- `scripts/suite_record.py`
- `hooks/pre-commit`
- `bench/tests
`````

**`fable`, verbatim, the span at 25 per cent of its reply:**

`````
d `"0"`, the flag on a different command, and `--only` in a trailing comment.
- The 3 the fixed gate still misses are `$PY <runner>`, `xargs python3` and `runpy.run_path` in `-c`. No parser of shell text can resolve them.
- The form list is
`````

**`fable`, verbatim, the span at 50 per cent of its reply:**

`````
ere it stalls at n = 1.
- So: conservative in direction, not unjustified, but not one-step. Wolfram did not compute (the call hung and was killed), so the identity rests on SymPy alone.

**`answer_help` (5).** Safe. It still runs first unde
`````

**`fable`, verbatim, the span at 75 per cent of its reply:**

`````
ate left in place. By the founder's composability rule the single fix is preferred. I kept the cy rule in the gate because removal needs a committed measurement, but it is now redundant for the pause and I expect another seat to defend it.

`````

**EVERY NUMBER INSIDE THOSE BLOCKS IS THE OTHER SEAT'S FIGURE, QUOTED VERBATIM, AND IS NOT A CLAIM OF MINE.** Reproduce it or refute it; do not inherit it.

## ★ WHERE THE 2 SEATS DISAGREED, AND THIS IS THE CORE OF THE ROUND

Both agreed, independently, that claims 1, 4 and 6 were REFUTED and that claim 5
was UNPROVEN. They did NOT agree on 2 of the 7:

| claim | `cc2` said | `fable` said |
|---|---|---|
| 2 -- a mention is not a launch | **CONFIRMED** for the import, `-c`, `bash -lc` and `cd &&` forms | **REFUTED**: the original refused a commit message and a heredoc that merely name the runner, and missed real launches |
| 3 -- a falsy-looking value is falsy | **CONFIRMED**: `CY_FALSY` and `FALSY` are the same tuple, `=0` and `=off` refused | **REFUTED at the gate, CONFIRMED in the runner**: `CDSFL_CHUNK_STOP_ON_FAIL="0"` read as set by the gate |

**A DISAGREEMENT IS INFORMATION AND IS NOT TO BE SMOOTHED.** Each of you tested a
DIFFERENT set of command forms, which is the likely cause: `fable` drove 30 launch
forms and reported misses on 17 of them, while `cc2` enumerated 4 named forms. If
that is the whole explanation, say so and show it. If it is not, 1 of the 2
verdicts is wrong and the other seat should be able to construct the form that
settles it.

## WHAT WAS BUILT IN RESPONSE, AND IT IS A HYPOTHESIS UNTIL YOU TEST IT

A panel's proposal is a hypothesis, not a fix, and so is a repair written in
answer to one. 3 guards were built or extended:

- `bench/tests/test_cy_is_mechanical_2026-12-01.py` -- 20 tests, 420 lines.
- `bench/tests/test_the_spend_gate_measures_possibility_2026-12-01.py` -- 10 tests,
  175 lines. New in response to the spend-gate finding.
- `bench/tests/test_the_board_lock_binds_2026-12-01.py` -- 10 tests, 206 lines. New
  in response to the board-lock finding. B217, never run 2 boards at once, had been
  a rule with NO mechanism: both instruction files stated it and `hooks/pre-commit`
  held no lock, no pid guard and no flock.

**CLAIM TO ATTACK, AND IT IS THE ONE THAT TOUCHES MONEY.** The spend gate now
refuses by SPEND POSSIBILITY rather than by seat names. **Both seats reached a paid
host while the gate believed billing was impossible** -- `cc2` by a proxy route,
`fable` by a proxy route AND a marker-without-behaviour route where
`functools.wraps` copies `__dict__` so a later wrapper carries the tripwire marker
whether or not it still refuses. **Falsify by finding a 3rd route, or by showing
either original route still reaches a paid host in the repaired tree.** This is the
single error in this batch with an irreversible consequence: everything else is
recoverable, spend is not.

**2 FURTHER CLAIMS TO ATTACK.**

- **The board lock binds in scope.** `fable` refuted it on scope: it refused an
  unrelated repository, and 2 boards in 1 repository overlapped. Falsify by finding
  a scope on which it still over-refuses or under-refuses.
- **`chunk_size_for_peak` and `founder_quota_ceiling` are now reached by a caller.**
  `cc2` found both unwired and declined to wire `chunk_size_for_peak`, on the stated
  ground that resizing chunks mid-run changes chunk indices while the resume index
  depends on them staying fixed. **That reasoning is accepted as sound and the
  question is put back to the panel:** is there a resize rule that preserves resume
  indices, or is per-run-fixed chunk size the correct answer? `cc2` also found that
  `chunk_size_for_peak` returns its input unchanged at 12 when the headroom
  fraction is passed as zero, so at the tightest headroom it does not shrink at
  all -- reproduce it by calling the function rather than trusting this sentence.

## WHAT I MOST WANT BROKEN, in order

1. **The spend gate.** A 3rd egress route, or either known route surviving in the
   repaired tree.
2. **The seat disagreement on claims 2 and 3.** Construct the command form that
   settles it. A verdict with no form behind it is an opinion.
3. **The board lock's scope**, in both directions: an unrelated repository it still
   refuses, or 2 boards in 1 repository it still admits.
4. **The resume index under a variable chunk size.** If `chunk_size_for_peak` is
   ever wired, does any resume position become wrong? An index that silently points
   at the wrong chunk can SKIP chunks that never ran, which is the
   under-verification direction.

## THE MATHEMATICAL INSTRUMENT YOU MUST USE

Every quantitative claim needs an actual tool invocation, not prose, cross-verified
on 2 INDEPENDENT routes -- different independence classes, not 1 function called
twice. SymPy or z3 for symbolic and constraint claims, SciPy with statsmodels or
NumPy with mpmath for statistical ones, Wolfram only ever as the SECOND falsifier
against open-source output and never as the primary route. Any proportion carries
an interval, computed and never typed. **A proportion over a CENSUS carries no
interval**, because a census has no sampling frame. Where you quote a Wilson bound,
state the n it rests on: a bound computed over your own chosen set of command forms
is a statement about your choice of forms, not about the world, and the seat
disagreement above may be exactly that.

## RUN THINGS. DO NOT DESCRIBE THEM.

A test that asserts on the SOURCE TEXT of a module asserts only that the module
describes itself consistently; it cannot detect a producer and a consumer that
disagree, because each description is individually correct. Where both forms exist
as live code, CALL them and compare outputs.

## REQUIRED: A FIX, TESTED, AND DELIVERED AS A FILE

- Write the **fix** into the sandbox tree at its **real path**. A fix left in prose
  or scratch space is destroyed at teardown and is not delivered.
- Write a runnable **falsifier** and EXECUTE it. Quote its output. Show it RED
  before your fix and GREEN after; a falsifier that passes on unfixed code tests
  nothing.
- Say what would **refute** your own answer.
- **Do not invoke the test runner across the suite or the board directory.** Name
  specific test files. The founder's machine has 8 logical cores and 8 GiB, its
  measured heavy-work budget is 1 concurrent process, and a monolithic run is
  refused by a wired gate.
- **2 of the previous round's guard failures were SANDBOX ARTEFACTS**, as `fable`
  correctly identified: the sandbox copy is not hard-linked to the live gate and
  the sandbox tree is not a git repository. Distinguish a sandbox artefact from a
  real failure before reporting it, and say which you have.

## COMPOSABILITY, IN THE FOUNDER'S DEMONSTRATED SENSE

His definition, 2026-10-02: composing 2 solutions is justified only where the
composed pair demonstrably provides a better, more robust or more efficient
solution than either in isolation, and where a single fix outperforms a composed
one, the single fix is preferred. **The previous round's claim 5 was UNPROVEN
precisely because neither half was wired, so nothing was composed and no
measurement existed.** If you propose composing your fix with mine or with the
other seat's, MEASURE that the pair dominates either alone on a named property and
report the measurement. The weak reading, that 2 repairs merely do not conflict, is
the sense his definition explicitly excludes.

## TERMINATION CRITERION

Stop when 2 consecutive passes produce no new above-threshold finding, or at 5
passes, whichever comes first. A finding is above threshold if missing it could let
a paid host be billed while a gate believes spend impossible, let an unpaused sweep
proceed, let a resume skip a chunk that never ran, or let 2 boards run at once. Do
not nitpick style. Diminishing returns is this project's own criterion and it
governs here: terminate rather than generate findings for their own sake.

## OUTPUT CONTRACT

1. **A VERDICT ON THE OTHER SEAT'S DISAGREEMENT.** For claims 2 and 3, say which
   seat was right and show the command form that settles it. This is the question
   the blind round could not answer and is why this round exists.
2. **A VERDICT ON WHETHER YOUR OWN FINDINGS WERE CLOSED** by what was built, each
   CLOSED, NOT CLOSED or PARTLY CLOSED, with the executed evidence.
3. **YOUR STRONGEST FALSIFICATION** of the repaired tree, reproduced by execution,
   with the command and its output.
4. **AN ANSWER on the chunk-resize question**: is there a resize rule that
   preserves resume indices, or is per-run-fixed chunk size correct?
5. **DISAGREEMENT IS PRESERVED, NOT SMOOTHED.** There is no compelled convergence.
   Where you still disagree with the other seat after reading its words above, say
   so and say on what evidence.
6. **TRIAGE EVERY FINDING** using the literal marker named in your system prompt.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 66 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel cy_and_gates_2026-12-01_joint) -->

# Joint round: verdict on the spend gate, the cy gate, the board lock and the resume index

The repaired tree did not close the money question. I found 2 more routes to a paid host, and both work in the tree as dispatched. I also found 3 more defects, 1 each in the cy runner, the board lock and the resume path. All 5 are now fixed in the sandbox at their real paths. Each fix was shown failing on the original tree and passing after the fix by a falsifier that loads the real modules.

## 1. Who was right on claims 2 and 3

I ran 14 command forms through the real `cy_verdict` (`/tmp/seat_fz/cy_forms.py`). The forms are my own choice, so I give counts with no interval.

**Claim 3 (a falsy-looking value is falsy): `fable` was right about the gate, and `cc2` was right about the runner.**
- `CDSFL_CHUNK_STOP_ON_FAIL="0" python3 scripts/chunked_suite_2026-11-30.py` was allowed by the gate. The regex `(\S*)` captures `"0"` with its quotes, which is not in `FALSY`, yet the shell passes `0` to the runner. `'off'` behaves the same way.
- `cc2`'s check, that `CY_FALSY == FALSY`, is true, but it only compares the two lists. It cannot see that the gate and the shell read the quoted value differently.
- **A third instance neither seat tested:** in the runner, `_deliberate_sweep = bool(os.environ.get("CDSFL_SWEEP_OK","").strip())`. So `CDSFL_SWEEP_OK=0` or `=no` let the runner skip its own pause check. I ran the real runner with `CDSFL_CHUNK_STOP_ON_FAIL=0 CDSFL_SWEEP_OK=0`: it got past the check (it printed `CHUNKED SUITE RUN v2 -- 1 files in 1 chunks`) and started an unpaused sweep. With `SWEEP_OK` unset it refused.

**Claim 2 (a mention is not a launch): both were right, on different forms, which confirms the brief's explanation.**
- `cc2`'s 4 forms all classify correctly: the `-c` import form is allowed, and `bash -lc` and `cd &&` are refused.
- `fable`'s forms show the gate refusing things that launch nothing: a `git commit -m "... CDSFL_CHUNK_STOP_ON_FAIL=0 python3 scripts/chunked_suite..."` message, a heredoc, and the flag set on a different command (`=0 echo x; python3 …`). Those are 3 refusals out of 5 non-launches. The gate also misses real launches: `export …=0; python3 …`, a trailing `# --only 3` comment, and `runpy` inside `-c`.
- None of the misses produces an unpaused sweep, because the runner refuses for itself. That holds only once the `SWEEP_OK` fix is in. The wrong refusals cost friction, not correctness. I left them alone: removing them would need a measurement, and they are below threshold.

## 2. Were my findings closed?

This seat had no findings in the blind round (it was run by `cc2` and `fable`). So here I judge whether the repairs closed what those 2 seats found:
- **Copied tripwire marker (`fable`): closed.** The gate now probes whether the tripwire actually refuses, instead of trusting the marker.
- **Proxy route (`cc2`/`fable`): partly closed.** Only 6 exact variable names were checked. `Https_Proxy` still worked; see §3.
- **Board lock scope (`fable`): partly closed.** Different repositories are now separated correctly. Two worktrees of the same repository are not; see §3. The 10 existing lock tests run in a non-git `tmp_path`, so they only ever exercise the `TMPDIR` fallback, never the per-repository key that was the actual repair.
- **`chunk_size_for_peak(12, 5000, 0.0)`: closed.** Calling it returns `1`. `(12, 1536, 1238)` returns `9`. It is wired only as advice, which is the right choice.

## 3. Strongest falsifications: the spend gate

Falsifier: `/tmp/seat_fz/falsify_spend.py`. It loads the real `suite_record`, `run_simulated_experiment.install_paid_tripwire` and `experiment_11_orchestrator.dispatch`, with a red suite record. Output on the original tree, then on the fixed tree:
```
=== ORIGINAL
FALSIFIED A: gate proceeded on RED ('no spend') while Https_Proxy routes paid traffic around the tripwire
B ChatGPT primary/secondary: openrouter / codex_exec | gate rc: 0
B primary raised: RuntimeError OpenRouter call failed after 3 attempts ...
B secondary returned: 'CHILD: no tripwire, gaierror\n{"findings":[]}'
FALSIFIED B: gate proceeded on RED ('no seat can bill') and a codex_exec subprocess launched outside the tripwire
=== WITH MY FIX
A ... gate rc: 2
B ... gate rc: 2
routes surviving: 0
```
- **Route A: the proxy check is case-sensitive.** `urllib.request.getproxies()`, which httpx uses, lower-cases any `*_proxy` variable name. On macOS it also reads the system proxy settings, which no environment variable shows.
- **Route B: subprocess fallback. This one does not depend on configuration.** ChatGPT and Codex use `openrouter` first and `codex_exec` as their fallback. When the tripwire raises its `RuntimeError` on the first route, the runner's `except Exception` catches it and falls back to `codex exec`, a separate process the in-process tripwire cannot see. **The tripwire's own refusal is what moves the call onto the unprotected route.** In the test, the fake `codex` binary's child process had no tripwire (it got a `gaierror` from a real lookup instead).

**Fix:**
- `suite_record.py`: added `_TRIPWIRE_COVERED_APIS = {openrouter, deepseek, google}`. `gate(..., paid_apis=None)` now trusts the tripwire only when every paid route, first and fallback, is in that set. `None` refuses.
- The proxy check now asks `getproxies()` directly.
- Both runner call sites (`reference_runner_v3.py` ~18827 and ~23538) now pass each seat's first and fallback routes.

**One consequence to know about:** B20's dry-run arm includes ChatGPT and Codex, so it is again refused on a red suite record. That is the correct outcome: that arm could reach `codex exec`. I mention it because it reverses the reason the gate was relaxed in the first place.

**Tests:** I added 7 tests to the spend-gate file; all 19 pass. In `test_panel_refuses_a_red_suite` and `test_paid_dispatch_needs_authorisation`, 41 of 41 pass. Those files execute the runner's real `run_preflight` call site, so the new `paid_apis` path is reached by existing tests. If the runner change ships without the `suite_record` change, 5 of them fail with `TypeError` on the new keyword, so the 2 files must ship together. The new tests' failure on the original `suite_record` is the same `TypeError` and does not count as evidence; the falsifier script above is the real before/after check.

## Other fixes

- **cy gate, quoted value** (`hooks/chunk_the_board.py`): the gate now strips the quotes the shell would remove. Misses fall from 5 of 9 to 3 of 9.
- **Runner, `CDSFL_SWEEP_OK`** (`scripts/chunked_suite_2026-11-30.py`): read through `CY_FALSY`. Before the fix, `=0` and `=no` passed the pause check and the run only crashed later on a sandbox log path. After it, both refuse and `=1` still proceeds.
- **Board lock** (`hooks/pre-commit`): now keyed on `git rev-parse --git-common-dir`. Falsifier `/tmp/seat_fz/lock_scope.py` drives the real lock code from the hook in real git repositories. Original: `worktree of the SAME repo  second board refused=False` → FALSIFIED. Fixed: worktree refused, unrelated repository not refused, same checkout refused. I added a test; it fails on the original and passes on the fix.

## 4. The chunk-resize question

Per-run-fixed chunk size is correct within a run. Across runs, the rule that keeps resume positions valid is to **carry the file offset, not the chunk index**: `k' = ⌊o/C'⌋ + 1`, which always starts at or before the offset `o`.
- z3 finds no counterexample to `⌊o/C'⌋·C' ≤ o` (unsat).
- Reusing an index after a size change can skip files: z3 finds one (`c=2, k=15, cn=3`), and an exhaustive NumPy sweep finds 158,340 skipping cases against 0 violations for the offset rule.

This was not hypothetical. Using the real `chunk_of`: a run following the runner's own advice of `CDSFL_CHUNK=9` fails at chunk 10, which covers files 81–89. `cy_resume` then printed `CDSFL_CHUNK_START=10` with no size. At the default size of 12 that starts at file 108, **skipping files 81–107, including the failing one**. The faillog's run marker already records `chunk=`. I added `recorded_chunk_size()`, and the printed resume and re-check commands now include `CDSFL_CHUNK=9`. I added a test; it fails on the original and passes on the fix. The `--board` printout (`--resume-from`) is not covered by this fix.

## Test results and sandbox artefacts

Across the 4 touched test files: 143 passed, 3 failed. All 3 failures are sandbox artefacts and also fail without my changes: the sandbox has no `.git`, and the hook is not hard-linked to `~/.claude`. Separately, `drive()` in the cy tests runs the live `~/.claude` copy of the gate, not this tree's copy, so my new cy tests call `REPO_GATE` directly.

## WHERE I DISAGREE

- **With `fable`'s claim that "no parser of shell text can resolve them":** true, but it doesn't settle anything. The gate's misses don't matter only because the runner refuses for itself, and that refusal had its own falsy-value hole (`SWEEP_OK=0`), which neither seat tested.
- **With `cc2`'s confirmation of claim 3:** comparing the two value lists is a check on what each component says about itself. Running the quoted form refutes it.
- **With the brief:** "both known routes closed" was true for the 2 named routes and false for the class. The tripwire covers one process, and the runner's own fallback leaves that process.
- **With the lock's own comment** that `--git-dir` "resolves correctly for a worktree": it resolves to a lock per worktree, which is the under-refusal the comment means to prevent.

**What would refute my answer:** evidence that `codex exec` can never bill (for example, it is subscription-only and quota is not spend), which would make Route B lower severity. Or a ruling that B217 is a per-machine rule, in which case even `--git-common-dir` is too narrow.

**Not done:** a race remains in the stale-lock takeover. If 2 boards start together after a stale lock, both can `rm -rf` and `mkdir`, so both may hold the lock. I identified this by reading the code and did not run it. Wolfram was not used; the z3 and NumPy checks are 2 independent routes.

TRIAGE | Spend gate: tripwire RuntimeError escalates to codex_exec subprocess | severity=CRITICAL | escalate=NONE | why=gate declared billing impossible while a fallback subprocess route outside the tripwire was executed
TRIAGE | Spend gate: mixed-case/system proxy bypasses exact-name proxy check | severity=CRITICAL | escalate=NONE | why=Https_Proxy honoured by httpx via getproxies yet gate proceeded on red, executed
TRIAGE | B20 dry-run arm refused again on red record after spend fix | severity=NON_CRITICAL | escalate=SPEC_OR_PERFORMANCE | why=correct money direction but reverses the relaxation the founder's arm relied on
TRIAGE | Runner CDSFL_SWEEP_OK=0 licenses unpaused sweep | severity=CRITICAL | escalate=NONE | why=bool of a non-empty string; executed runner swept past its own pause check
TRIAGE | Resume index replayed under different chunk size skips files | severity=CRITICAL | escalate=NONE | why=executed chunk_of: START=10 at size 12 skips files 81-107 incl the failing file
TRIAGE | Board lock keyed on --git-dir admits 2 boards in 2 worktrees | severity=CRITICAL | escalate=NONE | why=real-repo falsifier: second worktree board took the lock while the first held it
TRIAGE | Cy gate reads shell-quoted "0" as not falsy | severity=NON_CRITICAL | escalate=NONE | why=gate miss backstopped by runner self-refusal once SWEEP_OK is fixed
TRIAGE | Lock guard tests only exercise the TMPDIR fallback branch | severity=NON_CRITICAL | escalate=NONE | why=rig runs in non-git tmp_path so the per-repository key was never executed
TRIAGE | Cy gate refuses commit messages and heredocs naming the runner | severity=NON_CRITICAL | escalate=NONE | why=over-refusal costs friction only; fable's claim-2 refutation reproduced
TRIAGE | Stale-lock takeover race between two simultaneous starters | severity=NON_CRITICAL | escalate=NONE | why=rm-rf then mkdir interleaving lets both hold; identified by reading, not executed

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 40 recorded tool call(s).

<!-- verbatim-begin: fable (panel cy_and_gates_2026-12-01_joint) -->

## Joint round verdict: cy gate, spend gate, board lock

The repairs closed the two original spend routes and the lock's TMPDIR defect, but I broke the repaired tree in four places by execution and fixed each at its real path. Each falsifier was red before the fix and green after.

## 1. The seat disagreement on claims 2 and 3

**`fable` was right on both, and the difference in forms is the whole explanation.** `cc2`'s four named forms do pass; the forms that fail are ones `cc2` did not drive. I ran 17 forms through bash, the repository gate and the runner's real `main()` (`scripts/does_the_cy_gate_agree_with_the_runner_2026-12-05.py`). This is a census of my chosen forms, so it carries no interval.

- **Claim 2 (a mention is not a launch): REFUTED, still open.** The form that settles it:
  `echo "CDSFL_CHUNK_STOP_ON_FAIL=0 python3 scripts/chunked_suite_2026-11-30.py"` is refused, and so are the heredoc and `printf` forms (3 of 4 mention forms). `_is_a_launch` replaces quotes with spaces, so quoted text tokenises as a launch. I did not fix this: the cost is a rephrased command, and the fix is a per-command shell parse.
- **Claim 3 (a falsy-looking value is falsy): REFUTED at the gate, and also in the runner on the sibling variable.**
  - `CDSFL_CHUNK_STOP_ON_FAIL="0"`, `='off'` and `export …=0;` were allowed by the gate while the shell handed the runner a falsy value.
  - The runner read `CDSFL_SWEEP_OK` as `bool(value.strip())`, so `=0`, `=false` and `=no` each counted as a deliberate sweep.
  - Together: `CDSFL_CHUNK_STOP_ON_FAIL="0" CDSFL_SWEEP_OK=false python3 <runner>` passed the gate and reached dispatch unpaused.

```
before: census of 17 forms: unpaused sweeps 3; mentions the gate refuses 3; disabling launches the gate allows 5
        FALSIFIED: an unpaused sweep nobody asked for reaches dispatch
after:  census of 17 forms: unpaused sweeps 0; mentions the gate refuses 3; disabling launches the gate allows 0
        clean
```

The "before" line is the dispatched gate with the dispatched runner. With only the runner reverted the sweeps return (3) while the gate allows 0, so the runner fix alone is what stops the sweep.

## 2. Were the blind round's findings closed?

| finding | status | evidence |
|---|---|---|
| Spend: proxy via the 6 named variables | CLOSED in code, but unguarded | `HTTPS_PROXY` set gives `impossible=False`; the guard file had 0 tests naming a proxy |
| Spend: copied marker | CLOSED in code, but unguarded | a permissive `functools.wraps` wrapper gives `False`; 0 tests named it |
| Spend: probe covers the paid hosts | PARTLY CLOSED | only `api.openai.com` was probed; a resolver refusing that one host and resolving the other 12 gave `impossible=True` |
| Spend: restore after preflight | NOT CLOSED, disclosed | the read is still taken at preflight; unchanged |
| cy gate misses launches | CLOSED by the runner | the runner's default pauses and it refuses an explicit disable, except the `CDSFL_SWEEP_OK` hole above |
| Quota has a caller | CLOSED | `main()` calls `founder_quota_ceiling`; at headroom 900 it gives 469.9 against the fraction's 540.0 |
| `chunk_size_for_peak` has a caller | CLOSED as advice | called at line 843; `chunk_size_for_peak(12, 5000, 0.0)` now returns 1, and `(12, 1536.0, 1238.0)` returns 9 |
| Lock keyed on TMPDIR | PARTLY CLOSED | unrelated repository and other-TMPDIR cases pass; linked worktrees do not (below) |
| Lock race between `mkdir` and pid write | NOT CLOSED | not reproduced by me either |

## 3. Strongest falsification: a third spend route

The gate reads six environment variable names. The clients do not: httpx, requests and urllib call `urllib.request.getproxies()`. That function matches any variable whose lower-cased name ends `_proxy`, and on macOS with no such variable it reads the system proxy configuration. `bench/decomposed_dispatch.py` builds `httpx.Client(...)` with default settings, so the runner's real client honours both.

```
$ python3 scripts/is_the_spend_gate_blind_to_a_proxy_the_client_honours_2026-12-05.py
route A mixed-case Https_Proxy: gate believed impossible=True; listener received 'CONNECT api.openai.com:443 HTTP/1.1'
route B macOS system proxy (OS boundary stubbed): gate believed impossible=True; listener received 'CONNECT api.openai.com:443 HTTP/1.1'
FALSIFIED: paid host sent to a proxy while the gate believed billing impossible, routes ['A', 'B']
```

After the fix both routes print `impossible=False` and the script exits 0. Nothing left the machine; the proxy is a listener on 127.0.0.1.

- **Route A** is fully real: a real environment variable and a real httpx client.
- **Route B** stubs `urllib.request._get_proxies`, because setting a real system proxy needs administrator rights. The stub sits at the OS boundary; everything above it is real code.
- **Reach on this machine:** `scutil --proxy` shows no proxy configured and `getproxies()` returns `{}`, so both routes are latent here today.

The fix calls `urllib.request.getproxies()` and returns False on any entry, and probes every host in `PAID_HOSTS`, not just one.

## 4. The chunk-resize question

**There is a resize rule that preserves resume, and index reuse without it is unsafe in the growing direction.** A chunk index names files only together with the size it was counted at. The run marker already stamps `chunk=<size>`, but `resume_point` never read it.

```
$ python3 scripts/does_a_resume_skip_files_when_the_chunk_size_changed_2026-12-05.py
paused at chunk 9 of size 6; resumed at size 12: START=9, first file run 96, first unverified file 48, files skipped 48
paused at chunk 2 of size 4; resumed at size 12: START=2, first file run 12, first unverified file 4, files skipped 8
FALSIFIED: a resume skipped files that never passed: [(6, 12, 48), (4, 12, 8)]
```

This is live, not hypothetical: the runner's low-headroom refusal tells the operator to lower `CDSFL_CHUNK`, and a later run at the default 12 with `CDSFL_CHUNK_START=auto` is the skipping case.

**Derivation.** Chunk c at size s begins at file s(c−1), 0-based. Reusing c at size s′ begins at s′(c−1), which is past s(c−1) exactly when s′ > s and c > 1. The translated index floor(s(c−1)/s′) + 1 begins at s′·floor(s(c−1)/s′) ≤ s(c−1), so nothing unverified is skipped and at most s′−1 passed files are re-run.

- **z3:** all four claims return `unsat` (no counterexample).
- **Enumeration over 1..60 cubed:** 0 skips under the translated rule; index reuse skips in 104,430 cases, exactly the cases with s′ > s and c > 1.
- **Wolfram Language** (local Wolfram Engine, via wolframscript): `Resolve[Exists[...]]` for a skip under the translated rule returned `False`.

After the fix the same script prints `files skipped 0` on all four cases. Resizing mid-run remains wrong, as `cc2` said; resizing between runs is safe with this translation.

**Not covered:** a change of file population between runs (board list against full suite, or a test file added ahead of the resume point) shifts indices the same way. The marker does not stamp the population, so I left it.

## 5. The board lock's scope

The repair's comment says `--git-dir` "resolves correctly for a worktree". It resolves to `.git/worktrees/<name>`, which is per worktree.

```
$ python3 scripts/does_the_board_lock_span_a_repositorys_worktrees_2026-12-05.py
A unrelated repository: 2nd board GOT_THE_LOCK
B same repository, other TMPDIR: 2nd board REFUSED
C linked worktree of the same repository: 2nd board GOT_THE_LOCK   <-- WRONG, wanted REFUSED
FALSIFIED: the lock's scope is wrong on ['C']
```

After changing to `--git-common-dir`, C is refused and the script prints `clean`. The falsifier slices the hook's own lock block through the guard's `_slice_live_lock`, so it drives the real bytes.

The existing lock guard ran every test outside a git repository, so it reached only the TMPDIR fallback and the repository keying had no executed test. I added one.

## Regression runs

| test file | result |
|---|---|
| `test_the_spend_gate_measures_possibility_2026-12-01.py` + `test_suite_record_2026-09-20.py` | 42 passed |
| `test_the_gate_failure_is_a_resume_point_2026-12-05.py` | 50 passed |
| `test_cy_is_mechanical_2026-12-01.py` | 2 failed, both sandbox artefacts (hard-link to the live gate; git tracking) |
| `test_the_board_lock_binds_2026-12-01.py` | 11 passed, 1 failed on a missing `.git/hooks` (sandbox artefact) |
| `test_the_board_and_suite_are_chunked_2026-11-30.py` | 26 passed, 1 failed on the hard-link check (sandbox artefact) |

With the `getproxies()` block reverted, the two new proxy tests fail (2 failed, 17 passed), so they test the fix.

Not run: the runner's `main()` end to end with real chunks (its `REPO` is hard-coded to the live repository), and the full hook. The live gate at `~/.claude/hooks/` is untouched.

## Fix paths

- `scripts/suite_record.py` — asks `getproxies()`; probes every paid host
- `scripts/chunked_suite_2026-11-30.py` — `CDSFL_SWEEP_OK` read through `CY_FALSY`
- `hooks/chunk_the_board.py` — `_flag_disabled` unquotes and stops at `;`
- `scripts/cy_resume_2026-12-01.py` — `marker_chunk_size`, `translate_chunk`, used by `resume_point`
- `hooks/pre-commit` — lock in the git common directory
- Tests appended to the four guard files above (spend, resume, lock, cy)
- Four falsifiers in `scripts/`, each dated `2026-12-05`

## WHERE I DISAGREE

1. **With `cc2`'s CONFIRMED on claim 3.** "`CY_FALSY` and `FALSY` are the same tuple" is a statement about source text. The two tuples were equal and the gate and runner still disagreed on `"0"`, because the gate compared the quoted text and the shell strips the quotes. That is the producer-and-consumer mismatch the brief warns about.
2. **With the brief's sentence that the repairs are guarded.** The spend guard file contained no test naming a proxy or a copied marker, and the lock guard never ran inside a repository. The repairs were in the code; the tests would not have caught their removal.
3. **With my own blind-round position that the gate's cy rule is redundant.** The runner alone let `CDSFL_SWEEP_OK=false` sweep; the gate refused the unquoted form of that command. Neither alone was sufficient before today's fix. After it, the runner alone gives 0 sweeps on the 17 forms, so the gate's rule is again an early warning only. I have no committed measurement that justifies removing it, so it stays.
4. **With treating B217 as a per-repository rule at all.** Its stated ground is the machine's 8 cores and 8 GiB, which two boards in two unrelated repositories also exhaust. I kept per-repository scope because the scratch-repository test needs it, but the resource argument says machine-wide. That is a scope decision I did not make.

## What would refute me

- **Spend:** evidence that every paid client is built with `trust_env=False`, which would make both proxy routes unreachable.
- **Resume:** a pair of runs where the translated start lands after a file that never passed; z3 says none exists for a fixed population.
- **Lock:** evidence that no board is ever run from a linked worktree of this repository.
- **Claim 3:** a shell that hands the runner the literal `"0"` with its quotes.

TRIAGE | Spend gate blind to proxies the client honours | severity=CRITICAL | escalate=NONE | why=CONNECT api.openai.com reached a listener while the gate said billing impossible; fixed by calling getproxies, latent on this machine today
TRIAGE | Spend probe covered 1 of 13 paid hosts | severity=NON_CRITICAL | escalate=NONE | why=needs a resolver refusing only openai, which no code here builds; fixed by probing every host in PAID_HOSTS
TRIAGE | Spend repairs shipped with no test naming either route | severity=NON_CRITICAL | escalate=NONE | why=proxy and copied-marker repairs could be removed without any guard going red; tests added and shown red on revert
TRIAGE | CDSFL_SWEEP_OK=false read as a deliberate sweep | severity=CRITICAL | escalate=NONE | why=with a quoted 0 the gate allowed it and the runner reached dispatch unpaused; fixed in runner and gate
TRIAGE | Gate refuses echo, heredoc and printf mentions | severity=NON_CRITICAL | escalate=NONE | why=false refusal of text that launches nothing; settles claim 2 for fable; not fixed because it needs a shell parse
TRIAGE | Resume at a larger chunk size skips unverified files | severity=CRITICAL | escalate=NONE | why=paused at chunk 9 of size 6 then resumed at size 12 skipped 48 files that never passed; fixed by translating through the marker
TRIAGE | Resume index not tied to the file population | severity=NON_CRITICAL | escalate=NONE | why=a changed file list shifts indices the same way; marker does not stamp the population; not fixed, not driven
TRIAGE | Board lock is per worktree, not per repository | severity=CRITICAL | escalate=NONE | why=a board in a linked worktree overlapped a board in the main checkout; fixed with git-common-dir and a real-repository test
TRIAGE | Restore-after-preflight spend route unchanged | severity=NON_CRITICAL | escalate=NONE | why=gate reads at preflight not at dispatch; disclosed in the docstring and no caller restores mid-run today

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/cy_and_gates_2026-12-01_joint/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
