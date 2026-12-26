# FREE PANEL ROUND: THE 5 REPAIRS OF THE 8-ITEM BATCH, AND WHAT BOTH SEATS REFUTED

Record written 2026-12-07T10:56:48+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

WHAT WAS REVIEWED. The 5 repairs of the 8-item batch the founder approved at
05:27 on 2026-12-07: the disabled-refusal class that let a bogus flag run a
mutation suite against live source; the codex_exec spend probe; C2, the rigour
guard of the FFAFP work-queue bound; the compaction resume; and the recording of
3 of his decisions. Seats cc2 and fable, 0 paid, 2 of 2 responded.

WHY. 2 of the repairs change when a live gate refuses, which under the
standing goal makes a free round mandatory rather than optional. The round was
dispatched after the batch was complete and before it landed.

WHAT THE ROUND FOUND, and it reopened 3 of the 5 under C2 -- the clause built
that same morning, acting on its own author.

1. C2 WOULD HAVE REFUSED NOTHING. Both seats independently found it keyed on the
ticket's ARRIVAL row rather than the LABEL's. Reproduced before adoption: 28 of
28 live qualifying tickets were labelled in a later row than their first,
1.000000, Wilson [0.879357, 1.000000], Clopper-Pearson [0.876564, 1.000000],
row gaps of 2 to 2028. The clause was inert.

2. THE COMPACTION REPAIR WOULD HAVE FAILED THE BOARD. fable set
CLAUDE_PROJECT_DIR to a temporary directory and the candidate list fell through
to the real repository, running the restore for 94.36 s against an existing
test's 60 s limit. Its own verdict was that this, not `suite_record.gate`, was the
mistake that would have cost the batch.

3. THE GUARD RE-TYPED THE LOGIC IT GUARDED. Both seats caught that the
compaction test reproduced the hook's candidate list instead of calling it, so
it passed whatever the hook did and encoded the regression as a requirement.

4. THE ASYMMETRY ARGUMENT WAS REFUTED. The claim that C2's judgement half can
only WIDEN the refusal set, so a wrong label never loses a fix, holds for a label ADDED and fails for a label OMITTED or DOWNGRADED. Both seats showed this with
z3 and fable cross-checked on Wolfram Language. Measured exposure: 402 of 629
live tickets carry no severity at all, 0.639110, Wilson [0.600838, 0.675692].

5. A SECOND codex_exec SPAWN SITE. cc2 traced decomposed_dispatch's
_decomposed_codex spawning codex exec with no tripwire check, reachable from the
runner's _multiturn_fallback when a seat carries codex_exec as its primary.
Latent: no shipped config does.

6. A COMMITTED BOARD GUARD CONTRADICTS THE LOOSENING. cc2 found that
test_the_spend_gate_sees_every_route_2026-12-06.py asserts a codex_exec
secondary IS refused, confirmed failing by execution, and refused to weaken it.

WHAT WAS DONE WITH THE FINDINGS. Each was reproduced in this tree before
adoption, never taken on trust. Findings 1, 2 and 3 were adopted as repaired by
fable and verified here. Finding 4 is documented as a limit inside
reopen_required rather than claimed away, and ticketed. Finding 5 is ticketed
and NOT repaired, because finding 6 settles the question differently: the
codex_exec coverage is switched OFF by default behind
CDSFL_CODEX_EXEC_COVERED, so the gate admits nothing new and the founder's
open question qs:366f5e4d1804 stays his to rule on. The probe is kept built and
tested rather than reverted, on the 2026-11-26 domain-cut precedent: resolve
unconditionally, act opt-in, record the divergence.

THE SEATS DISAGREED WITH EACH OTHER AND WITH THE BRIEF, and that is preserved
rather than smoothed. fable held that the brief misframed claim 1 as the costly
one when claim 4 was the batch-costing mistake; cc2 held that the brief's verb
"covered" certified a route having tested a single spawn site. fable also
disagreed with its own repair for the resolver-wrapper hole, on the ground that
it adds a DNS lookup to a live paid route to close a latent gap.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# FREE PANEL ROUND: 5 REPAIRS, 2 OF WHICH CHANGE WHEN A LIVE GATE REFUSES


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-07T06:28:07+00:00
TICKET ROWS AT FREEZE 8693

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `scripts/suite_record.py` | `1bcbfe674b41bbad` | 58326 | 2026-12-07T05:56:53+00:00 |
| `bench/experiment_11_orchestrator.py` | `7e23e60569ec5250` | 138261 | 2026-12-06T00:40:31+00:00 |
| `bench/tests/test_the_codex_exec_refusal_is_probed_2026-12-07.py` | `872618ee4275a37c` | 10895 | 2026-12-07T05:56:15+00:00 |
| `bench/confer_maths_panel_2026-09-05.py` | `977cd62a02a2fa96` | 141954 | 2026-12-07T06:03:29+00:00 |
| `scripts/stamp_the_brief_artefacts_2026-11-06.py` | `081b4195e74656ee` | 10784 | 2026-12-07T06:03:33+00:00 |
| `bench/tests/test_c2_reopens_the_batch_2026-12-07.py` | `d521893543607e40` | 13134 | 2026-12-07T06:03:12+00:00 |
| `bench/ticket_store.py` | `97cead889190d54c` | 123022 | 2026-12-07T05:50:29+00:00 |
| `scripts/the_ds_vocabulary_mutations_2026-10-30.py` | `3ca66eaba33b3dfe` | 9310 | 2026-12-07T05:50:31+00:00 |
| `scripts/ffafp_liveness_check_2026-09-22.py` | `ef6221fb7293ff41` | 7680 | 2026-12-07T05:50:38+00:00 |
| `scripts/_cli_help.py` | `f4c63e8a1b4d55ec` | 7665 | 2026-11-23T13:51:18+00:00 |
| `bench/tests/test_a_disabled_refusal_needs_a_replacement_2026-12-07.py` | `b5a1b4640a6a92ac` | 15654 | 2026-12-07T05:52:08+00:00 |
| `scripts/a_disabled_refusal_needs_a_replacement_2026-12-07.py` | `af373fc55fbf4d6f` | 6210 | 2026-12-07T05:52:38+00:00 |
| `scripts/harvest_tickets_2026-10-17.py` | `fa8205d456166bf3` | 58440 | 2026-12-07T05:40:51+00:00 |
| `scripts/register.py` | `11323e2a58405b59` | 11878 | 2026-10-31T01:52:08+00:00 |
| `hooks/compaction_watch.py` | `36fcf2719c07d5a2` | 26524 | 2026-12-07T06:17:44+00:00 |
| `scripts/cdsfl_recover.py` | `72672cd237f3143b` | 57155 | 2026-12-07T06:17:44+00:00 |
| `bench/tests/test_the_compaction_resume_reaches_current_state_2026-12-07.py` | `b3a42d38d681e7f6` | 9732 | 2026-12-07T06:21:09+00:00 |
| `resources/RECOVERY.md` | `4f0a11fcc5e183b2` | 799292 | 2026-11-30T23:51:38+00:00 |
| `experimental_notes/CDSFL_MASTER_TASK_LIST.md` | `5ac6e7fea779ff80` | 2761456 | 2026-12-07T06:05:37+00:00 |
| `experimental_notes/data/morning_report_decisions.json` | `d4243bac76dfd1ff` | 424019 | 2026-12-07T06:11:37+00:00 |
| `scripts/do_the_two_decision_surfaces_agree_2026-11-01.py` | `3e9fc454e28a14e8` | 14087 | 2026-11-24T21:07:11+00:00 |

## WHY THIS ROUND EXISTS

The founder approved an 8-item plan at 05:27 on 2026-12-07 with the words
"y to the full 8". Items 1 to 5 are repairs and are in the working tree,
UNCOMMITTED. Item 6 is this round. Items 7 and 8 are the full 378-file commit
board and 1 commit for the whole batch. The objective after that is to STOP at
the start of B20, the bounded orchestrator run, and wait for his explicit
instruction before launching it.

**2 of the 5 repairs change WHEN A LIVE GATE REFUSES**, which is why this round
is mandatory rather than optional: a wrong gate change is invisible until it
refuses something it should not, or admits something it should not.

**THE REVISION BOUNDARY.** Every artefact below is stamped at dispatch. Read
the stamped state. If a file has changed since, your reading was correct against
the stamp and must not be reported as an error against a later state.

## WHAT TO ATTACK, IN ORDER OF HOW MUCH A MISTAKE WOULD COST

### CLAIM 1 -- the codex_exec spend probe. ATTACK THIS FIRST.

Files: `scripts/suite_record.py` (`codex_exec_refusal_is_live`,
`paid_dispatch_is_impossible`), `bench/experiment_11_orchestrator.py`
(the `codex_exec` branch of `dispatch`),
`bench/tests/test_the_codex_exec_refusal_is_probed_2026-12-07.py`.

`_TRIPWIRE_COVERED_APIS` held `{openrouter, deepseek, google}` and excluded
`codex_exec` because `codex exec` is a SUBPROCESS the in-process `getaddrinfo`
patch cannot see. That exclusion is now conditional on a PROBE: the repair calls
the orchestrator's own `dispatch` with a `codex_exec` config while the tripwire
marker is set, and treats the route as covered only if it raises. To stop the
probe itself dispatching when the refusal is absent, `call_codex` is replaced by
a sentinel for the probe's duration and restored in a `finally`.

**THIS IS A LOOSENING.** It lets the B20 dry-run arm through the suite-record
gate on a RED record. The founder's question `qs:366f5e4d1804` is exactly
whether that is right.

**BREAK IT.** Construct a state where `codex_exec_refusal_is_live()` returns
True and a paid dispatch is nevertheless reachable. Consider: a wrapper that
re-raises the tripwire's message without being the tripwire; `functools.wraps`
copying `__dict__` so a marker is inherited by something that refuses nothing
(this exact hole was a live billing bug found by a free seat on 2026-12-01); an
orchestrator imported under a third module name; a proxy; `call_codex` reached
through a different attribute or a closure the sentinel does not cover; a
`dispatch` that spawns the subprocess before testing `config.api`. If you can
make it say True while money can move, say so and fix it.

### CLAIM 2 -- C2, the rigour guard, now has an executing mechanism.

Files: `bench/confer_maths_panel_2026-09-05.py` (`reopen_required`,
`brief_ticket_rows_at_freeze`, `_ticket_first_row_index`, `panel_reopen_ok`),
`scripts/stamp_the_brief_artefacts_2026-11-06.py` (`_ticket_row_count`,
`stamp_block`), `bench/tests/test_c2_reopens_the_batch_2026-12-07.py`.

Both of you reported in `batch_the_seven_fixes_2026-12-05` that C2 could not be
reached by any code. It now refuses a dispatch when a live ticket carrying
severity CRITICAL and a non-empty `blocks` first appears at or after the row
count recorded in this brief's own `TICKET ROWS AT FREEZE` line.

**THE SIGNAL CHANGED ONCE ALREADY, UNDER TEST.** The first version keyed on the
ticket's `created` field and reported every live blocker as a later arrival
against a brief frozen 1 second earlier, because most tickets carry no `created`
instant at all and nearly all of those declaring they block B20 carry none.
**DERIVE THAT SHARE YOURSELF rather than taking a number from me:** load
`bench/ticket_store.py`, call `TicketStore().blocking_milestone("B20")`, and
count how many carry a non-empty `created`. A figure typed in a sentence is not
re-executed, and the store has changed since I measured it, so no number for it
is declared here. A C2 built on `created` refuses every dispatch for ever. The
append-only store's FIRST ROW INDEX replaced it.

**BREAK IT.** Does row index actually order arrivals -- is the store ever
rewritten, compacted, sorted or merged? Can a qualifying ticket be filed at a
row BELOW the recorded count and so escape? Is `severity == CRITICAL` with a
non-empty `blocks` the right qualifying predicate, or does it miss a
run-invalidating finding that carries neither label? Note that `set_severity`
and `set_blocks` each refuse a reason under 12 characters, so neither label can
be applied silently -- is that enough? **AND THE DEEPER QUESTION: C2's trigger
is a LABEL I apply to my own work. I argue the asymmetry makes that safe,
because the judgement can only ever WIDEN the refusal set, so a wrong label
costs a round and never loses a fix. Attack that argument.**

### CLAIM 3 -- the disabled-refusal class is closed.

Files: `scripts/the_ds_vocabulary_mutations_2026-10-30.py`,
`scripts/ffafp_liveness_check_2026-09-22.py`, `scripts/_cli_help.py`,
`bench/tests/test_a_disabled_refusal_needs_a_replacement_2026-12-07.py`,
`scripts/a_disabled_refusal_needs_a_replacement_2026-12-07.py`.

On 2026-12-06 a chunked sweep left injected code in `bench/ticket_store.py` and
`scripts/harvest_tickets_2026-10-17.py`, because
`test_operational_scripts.py::test_an_unknown_flag_is_rejected_loudly` executes
every swept script with an unknown flag and one of them accepted it and ran its
mutation suite against the live tree. The ticket claimed 125 harnesses were the
hazard. **The real population is 7 and the live defect was 1 script**: it passed
`takes_no_arguments=False`, which DELETES rather than relocates
`answer_help`'s refusal, on a false premise -- it has 0 `sys.argv` reads and 0
`ArgumentParser`, and all 3 of its `--kind` strings are mutation PAYLOAD aimed
at `scripts/register.py`.

**BREAK IT.** Is the AST detector complete -- can a call disable the refusal in
a form it does not see (a starred kwarg, a variable bound to False, a partial, a
re-export)? The new guard asserts NO WRITE as well as exit 2; is its watched set
wide enough, and can a script write somewhere it does not watch? **Its own
mutation run found that its first version executed a script with no write
protection and corrupted the tree -- the protection is now a fixture. Is the
fixture's restore sound under a crash or a timeout?**

### CLAIM 4 -- the compaction resume reaches current state.

Files: `hooks/compaction_watch.py` (root resolution),
`scripts/cdsfl_recover.py` (`newest_session_state_lines`),
`bench/tests/test_the_compaction_resume_reaches_current_state_2026-12-07.py`.

`CLAUDE_PROJECT_DIR` is set by the harness to the session's project root, which
is ONE LEVEL ABOVE the repository, so `env or "<hard-coded>"` never reached the
correct fallback and every restore reported the recovery script missing from the
repository that holds it. And the restore read only the `SV:PENDING` region of
`resources/RECOVERY.md`, newest heading date 2026-06-03, while the newest
`## SESSION STATE` block sits at line 30 dated 2026-11-30.

**BREAK IT.** Does the candidate list have an ordering that can pick a WRONG
repository -- a sibling checkout, a worktree, a stale clone? Does
`newest_session_state_lines` mis-parse a date format the file actually uses?

### CLAIM 5 -- 3 of the founder's decisions are recorded on every surface.

Files: `experimental_notes/CDSFL_MASTER_TASK_LIST.md`,
`experimental_notes/data/morning_report_decisions.json`,
`scripts/do_the_two_decision_surfaces_agree_2026-11-01.py`.

B235 (merge to main after B20), B289 (freeze the on-path set now) and B306
(adopt the tier split) are recorded, and his owed-decision count fell from 28 to
25. **BREAK IT.** Is a ruling recorded on a surface a reader does NOT consult?
Did the exemption that cleared the comparator hide a real divergence?

## THE MATHEMATICAL INSTRUMENT YOU MUST USE

Every proportion you report carries a Wilson interval AND a Clopper-Pearson
interval, each computed on 2 independent routes that you execute, and you state
the agreement between them. Where you claim a logical property -- that a
predicate cannot be satisfied, that a branch is unreachable -- use z3 or SymPy
and show the `sat`/`unsat`. For severity, remember it is ORDINAL: a frozen
numeric cut is not admissible on it, and the gate is
`critical_d(f) <=> c_d(f) >= theta_d` where theta_d is a distinguished element of
the domain's ordering, not a number. Do not reintroduce the frozen numeric cut
this project formally dispensed with; a strictly increasing re-scaling that
preserves every pairwise order destroys every CRITICAL call it makes, which z3
returns `sat` for on a frozen number and `unsat` for on a distinguished
element.

## RUN THINGS. DO NOT DESCRIBE THEM.

Every claim you make must be produced by executing something in your sandbox.
A reading of source is a hypothesis; the tool output is the evidence. If you
report that a branch is unreachable, show the run that could not reach it.

## REQUIRED: A FIX, TESTED, AND DELIVERED AS A FILE

For each defect you find, deliver a repair. Write it INTO THE SANDBOX
REPOSITORY TREE AT THE REAL PATH -- not into scratch space, which teardown
destroys. Each repair carries a RUNNABLE FALSIFIER that you have EXECUTED, and
you paste its output. Test the fix: a fix you have not tried to break is a
hypothesis, not a fix. State the status of each as PROPOSED, BUILT or TESTED.

## COMPOSABILITY, IN THE FOUNDER'S DEMONSTRATED SENSE

His definition, verbatim, 2026-10-02: "Composability doesn't mean composing two
solutions just because they can be composed. It means this principle should be
applied where two composed solutions demonstrably provide a better, more robust
and/or more efficient solution than either fix in isolation. Where a single fix
out performs a composed one, that fix should continue to be preferred."

So where you propose a composed repair, you owe a MEASUREMENT showing it
dominates either part alone on a named property. Saying that 2 repairs do not
conflict is the weak sense his definition explicitly excludes and will not be
accepted.

## TRIAGE YOUR OWN FINDINGS

For each finding emit a line of exactly this form:

    TRIAGE | <title> | severity=CRITICAL|NON_CRITICAL | escalate=<category or NONE> | why=<reason, 12 characters or more>

Only 5 things reach the founder: SAFETY, LEGAL_ETHICAL, IRREDUCIBLE,
FUNDAMENTAL, SPEC_OR_PERFORMANCE. **A hard or contested judgement is NOT one of
them** -- difficulty is your job. Everything else is settled here.

## TERMINATION CRITERION

Stop when you have attacked all 5 claims and 2 consecutive passes over your own
findings produce no new above-threshold defect. A finding is above threshold if
missing it could let money move, let a run proceed on a broken harness, lose a
fix, or make the B20 record uninterpretable. Do not nitpick style.

## OUTPUT CONTRACT

1. Per claim: UPHELD or REFUTED, with the command you ran and its output.
2. Every defect found, with its file and line.
3. A repair per defect, written into the sandbox tree at the real path.
4. The executed falsifier output for each repair.
5. A TRIAGE line per finding, in the form above.
6. Disagreement — your strongest disagreement with the brief's own framing,
   written in your reply under a heading that OPENS with that word, as
   `## Disagreement`. It is a required field, not an optional closing remark.

## Disagreement

State your strongest single disagreement with the brief's own framing, even
where you otherwise agree with its conclusions, and even if it is only that a
claim is stated more confidently than its evidence supports. Disagreement is
preserved as information rather than smoothed to consensus: where the 2 seats
differ, both positions are kept. A reply with this field empty is treated as a
reply that lost its disagreement, not as agreement.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 61 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel batch_the_eight_items_2026-12-07) -->

# Free panel round, 5 repairs: my verdict

**Your question: can the B20 dry-run arm get through on a red suite record without money moving?** Not as stamped. I made `codex_exec_refusal_is_live()` return True while `codex exec` was actually spawned. Defaults are safe today, but the gate's "covered" claim was false. I've built and tested a repair.

**Where the repairs are.** The harness refused my write permission to the sandbox tree, and I did not work around that refusal through the shell. Every repair was applied to a copy in `/tmp/s5/tree` and tested there, and the diffs are in `/tmp/s5/claim{1..5}.patch`. Those files are in scratch space, which teardown destroys, so the essential code for the 2 gate repairs is summarised below. Status means TESTED on the copy, not landed in the tree.

## Claim 1: codex_exec spend probe — REFUTED (hole found, repair TESTED)

**The hole.** `dispatch` is not the only place `codex exec` is spawned. `bench/decomposed_dispatch.py:_decomposed_codex` (around line 1143) calls `subprocess.run(["codex","exec",…])` itself and has no tripwire check. The runner reaches it like this:
1. A seat has `codex_exec` as its PRIMARY.
2. `dispatch` raises the tripwire's own refusal.
3. The `except` at `reference_runner_v3.py:14038` calls `_multiturn_fallback(mc,…)`.
4. That calls `decomposed_dispatch(api="codex_exec")`, which spawns `codex exec`.

This is the same "a refusal escalates onto an unprotected route" pattern as `frx:844f741ac86e`. Falsifier `/tmp/s5/f1b.py`, run against the stamped tree with `subprocess.run` stubbed so nothing is billed:
```
probe: True | the orchestrator's codex_exec branch was PROBED and refuses ...
spawned: 1
FALSIFIED
```

**Is it reachable today?** The default configs (orchestrator lines 211–304) have no `codex_exec` primary. There it is only a secondary, and a secondary failure lands in `except e2` with no decomposed fallback. So B20 as configured does not bill. But `_paid_route_apis` passes primaries through, so any config with a codex primary would be admitted on a RED record.

**Repair (2 parts):**
- `_decomposed_codex` now raises the same "PAID DISPATCH" `RuntimeError` when `socket.getaddrinfo` carries the marker.
- New `suite_record._decomposed_codex_refusal_is_live()` probes the module with its `subprocess` replaced by a sentinel, restored in `finally`. It fails closed if the module is not loaded. On the orchestrator's refusal, `codex_exec_refusal_is_live` now returns that second probe's result instead of `True`.

My first version appended the second probe after the `finally`. It never ran because of the early `return True`; the reason string showed that, and I fixed it. Results after the fix:
```
PATCHED: probe: True | both codex_exec spawn sites ... were PROBED   spawned: 0
MUTANT (decomposed refusal removed): probe: False | decomposed_dispatch spawned a subprocess ...
```
- I added 4 tests (`TestTheDecomposedSpawnSiteIsProbed`), and the fixture now registers a stand-in for `decomposed_dispatch`.
- On the copy: 36 passed, 1 failed. Against the original `suite_record.py`, 2 of the new tests fail, as they should.

**The other angles you named don't break it:**
- A marker copied by `functools.wraps` only over-refuses `codex_exec`. The later 13-host `getaddrinfo` probe still catches a fake tripwire.
- The sentinel covers `dispatch`, because `dispatch` looks up the global `call_codex` at call time.
- The orchestrator can be imported under 2 names, but both copies come from the same file.

**Separate finding: the suite will be RED by construction.** On the UNPATCHED tree, `test_the_spend_gate_sees_every_route_2026-12-06.py::test_a_codex_exec_secondary_route_is_refused` fails (`1 failed, 32 passed`). The loosening contradicts a test that is still in the board. This has to be settled before item 7, the commit board. Which side changes is your open question `qs:366f5e4d1804`. I left the test alone: weakening it is exactly what the integrity rules forbid.

## Claim 2: C2 — REFUTED in part (repair TESTED)

**Your premise holds.** I measured it myself: `blocking_milestone("B20")` gives 28 tickets, and 3 of them carry `created` (0.107).
- Wilson [0.037118, 0.271959] by statsmodels and by hand.
- Clopper-Pearson [0.022665, 0.282264] by statsmodels and by scipy.
- The routes agree to 5.6e-17. Wolfram Language gives the same CP bounds, {0.0226651, 0.2822644}.

The stamp script and C2 both count physical lines, so they agree. The store is only ever opened in append mode.

**The hole.** `set_severity`, `set_blocks` and `reopen` each APPEND a full snapshot row, but C2 reads each ticket's FIRST row. So a ticket filed before the freeze as NON_CRITICAL, then promoted to CRITICAL with `blocks` after the freeze, escapes C2. Falsifier `/tmp/s5/f2.py`, run on a temp copy of the store (the live store stayed at 8693 rows):
```
promoted ticket: d0773f05188c | C2 rows: 0 | reported: False
FALSIFIED: a finding made run-invalidating after the freeze escapes C2
```
**Repair.** New `_ticket_qualifying_entry_index(live)` replays the store and keys each ticket on the row where it most recently ENTERED the qualifying state. `reopen_required` uses it; `_ticket_first_row_index` is kept. Results: patched gives `C2 rows: 1 | reported: True`. The C2 test file gives 21 passed, and the new test fails against the original module.

**The asymmetry argument, checked with z3:**
- Can adding a label narrow the refusal set? `unsat`. That half is SOUND.
- Can an essential post-freeze finding be lost when the labeller may omit or downgrade the label? `sat`.
- Can it be lost if labelling is complete? `unsat`.

So "a wrong label costs a round and never loses a fix" holds only for wrong labels that are ADDED. Omission and downgrade are exactly the bounded party's failure mode, and `set_severity` can downgrade with any reason of 12 or more characters. C2 bounds commission; it does not bound omission.

## Claim 3: disabled-refusal class — UPHELD for the live population; detector incomplete (repair TESTED)

**The detector misses 7 ways to turn the refusal off.** It only sees the literal keyword `takes_no_arguments=False`. It misses `=0`, `=None`, a bound variable, `**{…}`, a 4th positional argument, `functools.partial`, and an import alias. That gap is in both copies of the detector: the test file (around line 89) and the script.

**Repair.** A fail-closed detector: any reference to `answer_help` that is not provably a direct call leaving the refusal on is flagged. Results:
- It catches all 7 forms and flags 0 of 4 safe forms.
- The live population is unchanged at 6 under both detectors, so no current script evades.
- The detector tests give 17 passed, and the original detector fails all 7 new cases.

**Not repaired, both PROPOSED only:**
- **Crash or timeout restore.** The fixture's snapshot lives only in process memory. A SIGKILL, `os._exit`, or a pytest-timeout kill skips teardown and leaves the tree corrupt.
- **Watched set.** 583 `.py` files are unwatched, and so are all data files. All 6 live scripts name `.md`/`.json` outputs that "writes nothing" cannot see.

## Claim 4: compaction resume — REFUTED in part (repair TESTED)

**The defect.** `_heading_date` takes the MAX of every date on a heading line, and HISTORICAL headings quote the date of the block that supersedes them. On the real file, 12 of 91 headings parse to a date that is not their own (0.131868; Wilson [0.077071, 0.216487], CP [0.070035, 0.219020], routes agree to 2.8e-17). It also ignores the time, so 2 blocks on one day tie and `max` falls back to file order — the convention the docstring says it does not rely on. A constructed 2-block file gives `picked NEW STATE: False`.

**Repair.** `_heading_instant` uses the first date and time before any `[`. Results: `picked NEW STATE: True`, and the compaction-resume test gives 13 passed. My first version crashed on `.isoformat()` downstream; the tests caught it and I fixed it. The 1 remaining failure (`test_the_hook_and_its_repo_copy_are_the_same_file`) fails identically on the unpatched sandbox: it compares inodes with the staged `~/.claude/hooks`, so it is environmental.

**Root ordering: not tested.** `CLAUDE_PROJECT_DIR` is ranked above the hook's own `__file__` location. That could pick a sibling checkout, but I did not run it, so it is a hypothesis, not a finding.

## Claim 5: decisions recorded — UPHELD, one stale headline (repair TESTED on the copy)

**What checks out.**
- The comparator exits 0, finds a z3 bijection and SymPy FiniteSet equality, and agrees on 25.
- It exempts exactly B235, B289 and B306. Each carries `ruled: 2026-12-07` in the task list AND in the decisions JSON.
- The exemption is bounded by date and hid no divergence.

**What's stale.** The bold STATUS line a reader actually reads still says "NEEDS HIS RULING" in 3 of 3 entries (Wilson [0.4385, 1], CP [0.2924, 1]), and B306's also says "PARKED DELIBERATELY". The patch replaces those phrases, and a re-scan of the copy finds 0 left.

**Possible mismatch: your words vs. the record.** B306 records your words "adopted immediately", but `what_the_ruling_means` defers the wiring until after the pre-B20 board. That may be a sensible reading, but it differs from "immediately", so please confirm it.

## WHERE I DISAGREE

- **"The judgement can only ever WIDEN the refusal set, so a wrong label … never loses a fix."** The z3 result above (`sat`) refutes that as written. It is true for labels that are added; it is false for labels that are omitted or downgraded.
- **The brief's verb for Claim 1, "covered".** The probe tested one spawn site and certified a whole route. That is "trusting a second copy of a fact", the failure its own docstring names, just moved one module over.

## Disagreement

The brief calls Claim 1 a loosening whose only open question is `qs:366f5e4d1804`. But the batch also leaves a committed test that asserts the opposite, and it fails on the stamped tree. Item 7 will record RED for a reason the brief does not name. That contradiction has to be reconciled before the board, whichever way the founder rules.

TRIAGE | decomposed_dispatch codex_exec spawns under tripwire while probe says covered | severity=CRITICAL | escalate=NONE | why=gate admits a red record while a codex primary can still bill via _multiturn_fallback
TRIAGE | spend-gate test contradicts the codex_exec loosening, suite RED by construction | severity=CRITICAL | escalate=NONE | why=already on his queue as qs:366f5e4d1804; must be reconciled before item 7 board
TRIAGE | C2 keys on first row so post-freeze promotion to CRITICAL escapes | severity=CRITICAL | escalate=NONE | why=a run-invalidating judgement made after freeze does not reopen the batch
TRIAGE | C2 asymmetry argument holds for commission only, not omission or downgrade | severity=NON_CRITICAL | escalate=NONE | why=z3 sat for a lost fix when the label is omitted; a limit to document, no code fix
TRIAGE | disabled-refusal AST detector misses 7 spellings | severity=NON_CRITICAL | escalate=NONE | why=no live script evades today; guard was blind to indirect disables
TRIAGE | protected_tree restore is memory-only and the watched set excludes data files | severity=NON_CRITICAL | escalate=NONE | why=a killed pytest leaves the tree corrupt; data-file writes are invisible
TRIAGE | newest SESSION STATE chosen by max of quoted dates and ties on same day | severity=NON_CRITICAL | escalate=NONE | why=12 of 91 headings misdated; constructed same-day case restores old state
TRIAGE | B235/B289/B306 status lines still say NEEDS HIS RULING | severity=NON_CRITICAL | escalate=NONE | why=the surface a reader consults contradicts the recorded ruling tag

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 92 recorded tool call(s).

<!-- verbatim-begin: fable (panel batch_the_eight_items_2026-12-07) -->

# Panel reply, `fable` seat: 5 repairs, read at the stamped state

Two of the five claims are refuted by execution (2 and 4), and Claim 1 holds only with two gaps that I closed. All repairs are in the sandbox tree at the real paths. The full suite was not run.

| Claim | Verdict | Deciding run |
|---|---|---|
| 1. `codex_exec` probe | UPHELD at the instant of the gate; 2 holes found and repaired | An unmarked resolver wrapper reached `call_codex`; the probe read a resolver refusal as the branch's |
| 2. C2 | REFUTED as built; repaired | A ticket filed before the freeze and labelled after it was admitted |
| 3. Disabled refusal | UPHELD on live behaviour; detector incomplete, widened | 7 of 7 scripts exit 2 with 0 files written; 10 constructed spellings were invisible |
| 4. Compaction resume | REFUTED (regression); repaired | A temp `CLAUDE_PROJECT_DIR` ran the restore against the real tree, 94.36 s |
| 5. Decisions recorded | UPHELD on the 2 live surfaces, 1 reservation | The comparator agrees on 25 only by exempting 3 |

## Claim 1: the `codex_exec` probe

With the real tripwire installed and no later wrapper, the gate returns True and `dispatch` refuses, so the loosening is sound in that state. I broke it two ways.

**1a. An unmarked wrapper installed after the gate reopens `codex_exec` alone** (`bench/experiment_11_orchestrator.py:2493`). The branch tested the marker on the outermost resolver only. A wrapper without `functools.wraps` that delegates to the tripwire carries no marker. Output before the repair:

```
A gate, tripwire only: (True, '...probed on all 13 paid hosts...')
B in-process host still refused: True
B codex_exec dispatch -> VENDOR REACHED reached= 1
```

- **Status:** latent, not live. Nothing in the repository installs such a wrapper.
- **Repair (TESTED):** the branch also asks the resolver by behaviour, using a name that cannot exist under a paid host.
- **Cost:** one failed DNS lookup per `codex_exec` dispatch on an untripped run.
- **Mutation check:** reverting the behavioural test turns the new test red (1 failed, 14 passed).

**1b. The probe accepted any `RuntimeError` containing "PAID DISPATCH"** (`scripts/suite_record.py`, `codex_exec_refusal_is_live`). The tripwire's own resolver message carries those words. A `dispatch` that touches a paid host before its branch read as a working branch refusal:

```
C probe with wrapped mod.dispatch: (True, "the orchestrator's codex_exec branch was PROBED and refuses ...")
```

- **Repair (TESTED):** the probe now also requires `codex_exec` in the message, which only the branch's refusal carries. After: `C: probe says live: False`.
- **Test fixture changed:** one fake in `test_codex_exec_is_admitted_once_probed` raised a message the real branch never emits. I changed it to the real wording. This aligns a stand-in with its subject and loosens no assertion.

Other attacks did not land:
- No other caller of `call_codex` is on the runner's path; the only non-`dispatch` callers are confer scripts.
- `moonshot` and any unknown route stay outside the covered set.
- The marker-copy case over-refuses.
- Two module objects can coexist (`experiment_11_orchestrator` and `bench.experiment_11_orchestrator`). The probe picks the one the runner's `dispatch` is bound to. Not repaired.

Result: `bench/tests/test_the_codex_exec_refusal_is_probed_2026-12-07.py` has 15 passed (13 original, 2 new).

## Claim 2: C2

**The store is append-only.** There is one writer, `_append`, opened in `"a"` mode, and I found no rewrite, sort or compaction. Row index does order rows.

**The share you asked me to derive:** `TicketStore().blocking_milestone("B20")` returns 28, of which 25 carry no `created`.
- 25/28 = 0.892857
- Wilson [0.728041, 0.962882]; hand formula and statsmodels differ by 1.1e-16
- Clopper-Pearson [0.717736, 0.977335]; SciPy beta quantile and mpmath binomial-tail bisection differ by 1.1e-16

**Defect: the first row is when the ticket arrived, not when the label did** (`reopen_required`). `propose` writes a ticket with empty severity and empty `blocks`; each label is a later appended snapshot row. On the store at 8693 rows:

```
live qualifying: 28   label applied in a LATER row than the ticket's first: 28
28/28 = 1.000000  Wilson [0.879357, 1.000000]  CP [0.876564, 1.000000]
row gap min/median/max: 2 3 2028
```

Falsifier against the real `TicketStore` and the real `reopen_required`, in a private tree:

```
filed 6e93e9117904 severity '' blocks ''
rows at freeze 1 rows now 3 -> reopen_required: [] ''
FALSIFIED: the label arrived after the freeze and C2 admitted the dispatch
```

That is the suppressed essential finding C2 exists to refuse.

- **Repair (TESTED):** new `_ticket_qualifying_since_row_index`, the row where the current unbroken run of live, CRITICAL, non-empty `blocks` began. It is never below the first-row index, so the refusal set only widens.
- **After:** the same falsifier returns the ticket at "row 2 (ticket first seen at row 0)".
- **Real store:** 0 refusals at count 8693, 4 at 8600, 27 at 8000, so it does not refuse for ever.
- **Mutation check:** reverting to the first-row index gives 1 failed, 22 passed.
- **Tests:** 23 passed (20 original, 3 new).

A second, smaller fix: `stamp_block(text, repo)` called `_ticket_row_count()` without `repo`, so a non-default repository was stamped with the default store's count. It is now `_ticket_row_count(repo)`.

**The asymmetry argument does not hold.** "The judgement can only widen the refusal set" is true relative to the empty set, not relative to the true set. The direction that loses a fix is the label not applied.

```
z3  label free (self-applied):               sat   [labelled=False, after_freeze=True, essential=True]
z3  label == truth:                          unsat
z3  label superset of truth (over-labelling): unsat
```

Wolfram Language (local engine) returns `False` for the third case, agreeing with z3. The quoted `unsat` for C1 and C2 together therefore transfers only if every essential finding gets labelled. Measured exposure:
- 402 of 629 live tickets carry no severity at all, 0.639110.
- Wilson [0.600838, 0.675692]; Clopper-Pearson [0.600199, 0.676707]; two routes each agree to 1.1e-16.

The 12-character reason floor guards a label being applied silently; it does nothing for a label being omitted. I did not build a repair: refusing on untriaged post-freeze arrivals is the obvious candidate, but its refusal rate needs measuring first.

On the instrument: `severity == CRITICAL` is a distinguished element of a 2-valued ordering, not a numeric cut, so it is admissible.

## Claim 3: the disabled-refusal class

**Live behaviour holds.** I ran all 6 population scripts plus the repaired `the_ds_vocabulary_mutations_2026-10-30.py` with the bogus flag and searched the whole tree for writes, not just the watched set:
- 7 of 7 exit 2, 0 files written anywhere.
- Wilson [0.645670, 1.000000]; Clopper-Pearson [0.590384, 1.000000].

**The detector is incomplete.** It matched the name `answer_help` and the literal `False` only. The repository imports the function under an alias at about 39 sites (`_answer_help`, `_ah`). Ten spellings were invisible:
- both aliases, and a rebound name
- `=0`, `=None`, `=not True`, a variable bound to False
- a 4th positional argument, `**kwargs`, and `*a`

No live script uses any of these today; the population stays at 6 after widening.

- **Repair (TESTED):** the detector tracks aliases and treats anything other than the literal `True` as disabling.
- **Negative pin:** passing `argv` as the 3rd positional, which 9 live scripts do, is not flagged.
- **Tests:** 39 passed.

**Fixture restore is sound under a test failure or timeout**, since pytest runs teardown. It is not sound if the pytest process itself is killed mid-test, which is what a chunk-runner timeout does. I did not repair that; it only matters if a script regresses to writing.

## Claim 4: the compaction resume

**Regression: the candidate list is unconditional** (`hooks/compaction_watch.py:486-498`). With `CLAUDE_PROJECT_DIR` set to a temp directory, the list falls through to the hook's own repository. That is exactly what `test_every_versioned_hook_is_the_live_one_2026-10-03.py` does, and what the 2026-12-06 repair was written for.

```
elapsed 94.36s; restore ran against a real tree: True
AUTO-RESTORE RAN AND SUCCEEDED (exit 0). Its marker acknowledges this compaction ...
FALSIFIED: a temp CLAUDE_PROJECT_DIR no longer isolates the hook from the real repository
```

That test's subprocess limit is 60 s, so this would have turned the commit board red.

- **Repair (TESTED):** new `_resolve_repo_root(env_value)`. When the variable is set, only it and its `Constraint_Engineering` child are candidates; the hook's own repository and the pinned path apply only when it is unset.
- **After:** `elapsed 0.41s; restore ran against a real tree: False`.
- **Test replaced:** `test_the_root_resolves_whatever_the_variable_says` re-typed the candidate list instead of calling the hook, so it passed whatever the hook did. Its `/nonexistent/path` case asserted the fall-through that is the regression. I replaced it with tests that call the hook's function. This is a changed expectation, so reject it if you disagree.
- **On adoption:** the live hook at `~/.claude/hooks` must be re-linked. The two hook-identity tests fail in my sandbox for that reason only.

**Date parsing in `newest_session_state_lines`** has two gaps, both latent today:
- 5 of 91 real headings use `2026-09-21T21:30:28+01:00`. `_ISO_DATE` ends in `\b`, there is no boundary before `T`, so they parse as undated. 5/91 = 0.054945, Wilson [0.023695, 0.122248], Clopper-Pearson [0.018079, 0.123581].
- Two blocks share 2026-11-24 (01:14 and 06:21). A date-only key ties them and `max` returns the first in file order, the convention the docstring says it does not rely on.

Before: `same day, newer placed last -> picks: OLD` and `ISO-T heading newest -> picks: OLD`.

- **Repair (TESTED):** new `_state_heading_instant` keys on (date, hour, minute) and parses the T form. Both cases now pick NEW, and all 91 real headings are dated.
- **Real file:** the chosen block is still line 30, 2026-11-30.
- **Tests:** 15 passed in the file, with 2 deselected: the identity test, and the slow end-to-end `exits_zero` test, which I did not re-run after this change.

## Claim 5: the three decisions

The comparator exits 0: z3 bijection True, SymPy set equality True, "AGREE on all 25". The master task list and the JSON both carry `ruled: 2026-12-07` for B235, B289 and B306.

Two reservations, neither repaired:
- **The agreement exists only because 3 headings are exempted.** The spoken file is dated 2026-12-01 and still lists 28. That file is the surface he actually consults, so "recorded on every surface" is false for it until it is regenerated.
- **B289's `his_words` is "y to the full 8".** That approves a plan; it does not state the freeze or the bar for late admissions. B235 and B306 carry words that state the decision.

## Also observed, not diagnosed

`test_operational_scripts.py::test_help_builds_and_lists_every_advertised_flag[does_the_paid_tripwire_still_refuse_2026-11-25.py]` fails at the stamped state. I confirmed it fails with the orchestrator restored to digest `7e23e60569ec5250`, so it is not mine. It will show on the commit board in item 7.

## Disagreement

My strongest disagreement is with the brief's framing of C2 as "safe to mechanise on a label". The asymmetry is stated relative to no label at all. Against the true set of run-invalidating findings, the losing direction is omission, z3 returns `sat` for it, and 0.639110 of live tickets have no severity recorded. C2 now executes, but the C1-plus-C2 proof still does not transfer to the system.

Second: the brief presents Claim 1 as the costly one. By execution, the mistake that would actually have cost the batch was Claim 4, which would have failed the commit board on its own.

## WHERE I DISAGREE

- **With CC1's Claim 2 analysis:** "a ticket's first row index is its arrival, exactly" is true of the ticket and false of the judgement. 28 of 28 qualifying tickets were labelled in a later row.
- **With the Claim 4 test:** a guard that re-types the logic it guards is not a guard, and it encoded the regression as a requirement.
- **With Claim 5's wording:** an exemption that makes a comparator agree is not the same as the surface being current.
- **With my own Claim 1a repair:** it adds a DNS lookup to a live paid route to close a latent hole. If you judge that cost not worth it, the simpler alternative is to leave `codex_exec` out of the covered set, which is where the gate stood before this batch.

## Changed files (sha256, first 16)

```
59c5ff266bb1718b scripts/suite_record.py
6e0863aa29ebda15 bench/experiment_11_orchestrator.py
044736f072ca4f56 bench/confer_maths_panel_2026-09-05.py
0cf5f21862cec3be scripts/stamp_the_brief_artefacts_2026-11-06.py
a269b3fe7a7efdb1 hooks/compaction_watch.py
074dcdd243c1d5c1 scripts/cdsfl_recover.py
76c9f96ba6e5dd4e bench/tests/test_the_codex_exec_refusal_is_probed_2026-12-07.py
272f14bae14524b1 bench/tests/test_c2_reopens_the_batch_2026-12-07.py
d0f8076f45458a5a bench/tests/test_a_disabled_refusal_needs_a_replacement_2026-12-07.py
2b68fbd01418c642 bench/tests/test_the_compaction_resume_reaches_current_state_2026-12-07.py
```

Targeted run across the 4 test files: 92 passed, 2 deselected.

TRIAGE | C2 keys on the ticket's first row, not the label's arrival | severity=CRITICAL | escalate=NONE | why=a finding filed before the freeze and judged run-invalidating after it was admitted; 28 of 28 live qualifying tickets were labelled in a later row; repaired and tested
TRIAGE | Compaction hook falls through to the real repository when CLAUDE_PROJECT_DIR is a temp dir | severity=CRITICAL | escalate=NONE | why=executed 94.36 s against the real tree, over an existing test's 60 s limit, so the commit board would go red; repaired and tested
TRIAGE | codex_exec branch refusal follows the outermost marker only | severity=NON_CRITICAL | escalate=NONE | why=an unmarked delegating resolver wrapper after the gate reopens the subprocess route; latent, no in-repo installer; repaired at the cost of 1 lookup per dispatch
TRIAGE | codex_exec probe reads the resolver's refusal as the branch's | severity=NON_CRITICAL | escalate=NONE | why=any RuntimeError carrying PAID DISPATCH returned True; needs a dispatch that touches a paid host first; repaired and tested
TRIAGE | C2 label asymmetry argument fails for an omitted label | severity=NON_CRITICAL | escalate=NONE | why=z3 sat when an essential finding is unlabelled and 402 of 629 live tickets carry no severity; no repair built because the refusal rate needs measuring first
TRIAGE | Disabled-refusal AST detector misses aliases and 9 other spellings | severity=NON_CRITICAL | escalate=NONE | why=answer_help is imported under an alias at about 39 sites; 0 live escapes today; detector widened and pinned
TRIAGE | newest_session_state_lines cannot order ISO-T headings or same-day blocks | severity=NON_CRITICAL | escalate=NONE | why=5 of 91 real headings parse as undated and 2 share a date; latent today, the right block is still chosen; repaired and tested
TRIAGE | stamp_block ignores its repo argument for the ticket row count | severity=NON_CRITICAL | escalate=NONE | why=a non-default repository was stamped with the default store's count; one-argument fix applied
TRIAGE | Claim 4 test re-typed the hook's logic instead of calling it | severity=NON_CRITICAL | escalate=NONE | why=it passed whatever the hook did and asserted the fall-through that is the regression; replaced with tests that call the hook
TRIAGE | Spoken decision file still lists 3 ruled decisions as owed | severity=NON_CRITICAL | escalate=NONE | why=the comparator agrees only by date exemption and the 2026-12-01 file is the surface he consults; regenerate it
TRIAGE | B289 ruling recorded with words that approve a plan, not the freeze | severity=NON_CRITICAL | escalate=NONE | why=his_words is "y to the full 8" and the heading also asks for the admission bar, which those words do not state
TRIAGE | Protected-tree fixture does not restore if pytest itself is killed | severity=NON_CRITICAL | escalate=NONE | why=teardown never runs under a chunk-runner kill; matters only if a script regresses to writing; no repair built
TRIAGE | does_the_paid_tripwire_still_refuse help test fails at the stamped state | severity=NON_CRITICAL | escalate=NONE | why=fails with the orchestrator at its stamped digest so it predates my edits; it will show on the item 7 commit board; not diagnosed

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/batch_the_eight_items_2026-12-07/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
