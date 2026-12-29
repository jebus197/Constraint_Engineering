# CDSFL Glossary

Every term, acronym, Greek letter, and component name used in the project.
Alphabetical. If a term is not here, it should be added.

---

### Abstraction Index (H(x))

Measures finding depth: formality times information density times generalisation scope. Captures the difference between spotting a typo and identifying a paradigm-level architectural flaw. Defined in Mathematical Appendix Section 7.2.

### Anti-trap budget

The cap on how many times the `cy` stop gate (`hooks/cy_monitor_gate.py`) may
refuse to let a session end while a run is live, after which it allows the stop
regardless so a session cannot be held for ever. Also called the refusal budget.
`MAX_REFUSALS = 60` is the per-activity budget, counted against 1 activity
key, and
`MAX_REFUSALS_PER_SESSION = 180` is an absolute per-session ceiling; the gate
releases when EITHER is exceeded. Each session has its own count of both, and a
session in which the gate refused no stop for 36 hours starts anew. Claude Code
has a limit of its own: it ends a turn after 8 refusals in a row (its change log,
2.1.143), so a session is held only as long as it answers a refusal with work.

**Until 2026-12-28 neither limit held while 2 sessions were open.** The count was
kept for 1 session only, so each stop of another session set it back. The gate was
parked for that reason from 2026-11-25 to 2026-12-28, after 795 refusals against
the ceiling of 180, and used again once each session had its own count.

**It was inert for exactly the runs the gate cannot read, which is task entry
B209.** For a run with no watched directory the key embedded the list of running
process identifiers, and the board's real shape is 1 stable parent with
sub-second children, so the key changed on nearly every poll and the counter
reset to 1. Repaired 2026-11-23 by deriving the key from the session and an
epoch that advances only on a DISJOINT observation, with the per-session ceiling
as the backstop. Scored at the deciding layer by
`bench/tests/test_the_cy_gate_releases_on_the_live_shape_2026-11-23.py`: the
pre-repair gate is trapped on 4 of 5 measured shapes, the repair releases at
event 61 on the live shape and still refuses a new session.

### B Cell

Immune pipeline cell type. Stage 3 verification agent. B Cell v1 uses SymPy for mathematical claim verification. B Cell v2 adds AST (Abstract Syntax Tree) analysis and Z3 SMT (Satisfiability Modulo Theories) solver for formal verification. Produces structured verdicts.

### `exhausted` marking

The flag `_update_finding_statuses` sets on a finding that has persisted for
`exhausted_round_threshold` rounds with recorded review activity, which causes
`unverified_critical_count` (the A4 convergence blocker) to skip it. `EXHAUSTED_ELIGIBLE_STATUSES`
names the statuses it may apply to. It is the one release path out of the A4 blocker.

**Do not call this "the release valve".** That phrase entered the codebase from a panel
seat's comment in commit `2ef96a15` on 2026-09-09, spread to 12 identifier sites and 10
comments, and was never defined here — so it read as project vocabulary while being nobody's
agreed term. Founder ruling 2026-10-05: use the formal name, or the fully technical form,
never a coined one. Renamed throughout the live tree on that date; the archived seat replies
and `experimental_notes/seat_evidence/` keep the old wording because they are a record of
what was actually written.

### Acceptance threshold

The success level a candidate model must reach before a promotion gate advances it a rung on the [rung ladder](#rung-ladder). **NOT a live mechanism.** It belongs to a promotion-gate design proposed by panel seats on 2026-10-08 and never adopted into `bench/`; the proposal survives only under `experimental_notes/seat_evidence/rung_promotion_and_model_ids_2026-10-08/`. The design's own finding was that the founder's promotion rule needs a threshold rather than more attempts. Triaged in the Seat Design Triage note of 2 November 2026.

### Audit Observer

The mechanism that confines a dispatched seat's file access
(`bench/falsifier_verify.py:1438`). It refuses a read outside the seat's own
sandbox, including anything inside the run's evidence tree, because a falsifier
that can read run evidence can read earlier verdicts and its verdict would no
longer be independent.

Added to this glossary on 2026-10-15. In notes it had been called the
"confinement guard", which is not its name and appears nowhere else in the project.  [coinage] On 2026-10-15 it was found refusing falsifiers permission to read the
very document they were asked to review, 18 times per run, because the runner had
been staging its working copy of the target inside that same evidence tree since
2026-09-01. Both halves were individually correct; the repair moved the working
copy to a permitted location and mirrors it back into the archive on every write.

### Decomposition Futility

`_decomposition_is_futile()` (`bench/reference_runner_v3.py:655`): returns true
when splitting a payload could not bring any single turn under the effective
limit, because the NON-DECOMPOSABLE part already exceeds it. When it holds,
`should_decompose_v2` declines to split. An explicit `pre_decompose_models`
override is honoured rather than overridden, because that is a human or an
immune escalation and a derived argument must not silently countermand an
instruction. Since 2026-12-28 the setting `ask_whole` stands above all of
this: where it is true, as in the 5 files of experiment 52, no reviewer is asked
in parts, not even after a whole question has failed.

Measured in the 2 free runs of 2026-10-15: it held 24 of 24 decisions across all
6 seats with 0 splits.

### Blackboard

Communication topology where models share state through a central FindingRegistry rather than direct messaging. Models see only the registry summary, not each other's raw output. See also Star topology (runner sense).

**The term "star topology" has 2 distinct meanings in this project and conflating them has cost a procedure.** The RUNNER sense is this one: seats talk to a central registry rather than to each other, within a single experiment round. The PANEL sense is a 2-part review — a blind round followed by a joint round — and is a different mechanism at a different layer. Until 2026-10-08 only the runner sense was documented, while rounds were being reported as "star topology" in the panel sense; see Blind round / Joint round (panel review).

### Best-practice gate

**The founder's own name for `hooks/material_impact_gate.py`**, from his words of
2026-12-01: *"any B20 blockers, as per your best practice gate"*. A `PreToolUse`
gate on `Bash`, `Write` and `Edit` that refuses 3 populations -- DELIVERY,
EXPANSION, and a standing B20 LAUNCH guard holding his reservation on starting the
bounded-orchestrator run. It records every refusal to an audit ledger with a rule
label, so a refusal can be triaged afterwards as correct or as a false positive.
**It is named here because the term reached 3 delivered documents before any
resource defined it**, which is Rule 32: an identifier never travels alone.

### Tier gate

**The switch in `hooks/pre-commit` that selects WHICH set of guards gates a
commit**, at `CDSFL_MILESTONE_GATE`, default 0. At 1 the full declared board runs
and the commit is a MILESTONE gate; at 0 the gate is the diff-derived ladder from
`scripts/which_guards_does_this_commit_risk_2026-11-22.py` and the output SAYS SO,
because a fast gate implying completeness is worse than a slow one. **Measured on
2026-12-08**: the landing commit ran 97 guards in 2975 s = 49.58 min, against the
full board's 8489 s = 2.3581 h earlier the same day, a factor of 2.8534. It is the
enforcement point P1 of the development standard names, and it is PARTIAL rather
than complete: the split is wired, and there is still no COST bound on the
between-milestone gate. See Development standard.

### Development standard

**The 5 industry practices this project is held to, with each one's enforcement
point or an explicit admission that it has none** -- `bench/development_standard.py`.
P1 tiered gate, P2 impact analysis on sealed fixtures, P3 post-submit for expensive
checks, P4 quarantine never delete, P5 bookkeeping is a linter. `check()` refuses a
commit when a principle names a mechanism that does not exist or that no caller
reaches, so a principle cannot decay into prose; a principle with no mechanism must
be marked UNENFORCED and carry a reason of at least 40 characters. **4 of the 5 are
UNENFORCED or PARTIAL today and the module says so in its data.** It NAMES
`hooks/material_impact_gate.py` for the advisory rules that gate already enforces
rather than re-implementing them, so the 2 never disagree: that gate decides whether
an ACTION may proceed, this decides whether the STANDARD is still mechanised. Answers
`Responses/Orchestrator_Advisory_Test_Suite_Inversion_2026-12-08.md`. 12 of 12
mutations caught by `scripts/the_development_standard_mutations_2026-12-08.py`.

### Freeze gate

**A gate that would refuse raising an off-path work entry while a freeze is in
force, and it DOES NOT EXIST.** Drafted, refuted by a free panel on 11 points, and
never landed. The predicate it would call does exist -- `bench/on_path.py`, holding
`partition()` and `blocks_the_run_or_blocked()`. **The gap is not academic:**
nothing mechanically prevented a non-blocker being raised as a task entry during
the freeze agreed 2026-11-29, which is the defect ticket `pf:36af333d1ac0`, the
best-practice gate reached by 0 committed tests, records. **The refuted draft is
not to be rebuilt from itself**; its 11 defects are the brief for a rework.

### Chunked sweep

**A chunked run that continues through every chunk recording failures, instead of
PAUSING at the first failing chunk.** The opposite of the paused run that
`CDSFL_CHUNK_STOP_ON_FAIL` produces, and the reason that flag defaults to on. A
sweep is legitimate when the whole failure set is wanted -- `CDSFL_SWEEP_OK=1`
declares that deliberately -- and is the wrong mode for the fix-and-verify loop,
because it pays for every chunk to learn about the first. The founder asked for
pause-and-resume 4 times before it was mechanised; see Chunked board / chunked
suite.

### Blind round / Joint round (panel review)

The two halves of a panel review under **star topology (panel sense)**. In the BLIND round each seat answers without access to any other seat's reply; in the JOINT round that follows, each seat sees the others' blind answers and may revise, concede or hold. Agreement reached in a blind round is independent evidence; agreement reached in a joint round may be deference, which this project does not accept as confirmation. Disagreement surviving the joint round is preserved as information rather than resolved by preference.

Declared per round by `PANEL_BLIND_OF` (rounds whose replies must be purged from this round's sandboxes) and `PANEL_JOINT_OF` (rounds whose replies this round carries). Since 2026-10-08 the declaration is also WRITTEN to `topology.json` in the round directory, because an environment variable steers a run and leaves no evidence, so nothing afterwards could audit it.

**Both halves are required.** Measured 2026-10-08, of 99 archived rounds collecting 2 or more replies, 15 had a joint round — 0.151515, Wilson [0.094023, 0.235041]. Producer: `scripts/the_joint_round_was_almost_never_run_2026-10-08.py`. A lone blind round reported as star topology is the failure the founder identified that day; the dispatcher now refuses a new blind round while an earlier one still owes its joint half.

### CC1

Claude Code running in UX (interactive) mode, currently Opus 4.7. The operator instance — runs the conversation, coordinates work. Not a panel participant. Uses the Max subscription. The model version is rotated; the roster of record is `docs/REPRODUCING.md` § Model Confer Dispatch.

### CC2

Claude Code running in piped mode (`claude -p`), currently Opus 4.7. Headless CLI instance dispatched via the Claude binary. Used as verification agent (CC2v) in runners and available for confer. Same Max subscription as CC1. Version rotates with CC1; same roster of record.

### CC2v

CC2 verification agent. Runs between rounds in the experiment runners. P-passes OPEN findings that the immune pipeline cannot mechanically verify. Produces structured verdicts: CONFIRM, REJECT, DUPLICATE, ESCALATE. Confidence-gated at 0.7. Activates from round 6. A CONFIRM is the vote of another model and is recorded as that: the finding becomes CORROBORATED, never CONFIRMED (since 2026-12-26; 12 findings of 4 earlier runs that such a vote had confirmed are named in `bench/directives/universal/archived_run_confounds.json`).

### CDSFL

Constraint-Driven Synthesis and Falsification. The protocol-level architecture for scientific cognition that this project implements. Formalises Popperian falsification as a structured protocol for multi-model analytical collaboration.

### C(H,E)

Popper's degree of corroboration. Measures how well evidence E supports hypothesis H given background knowledge. Used in the runner to track overall corroboration of findings. Defined in the white paper Section 2.1.

### Cheap guards

The subset of the test suite that the commit hook runs before allowing a commit,
as distinct from the suite itself. The phrase is what `hooks/pre-commit` prints
when it refuses -- "REFUSED. The cheap guards are red." -- so it is the first
thing a reader meets when a commit is blocked, and until 2026-11-12 it was
defined in no reference document at all: 6 files use it, 0 explain it.

"Cheap" means cheap to run relative to the whole suite, not weak. The set is
named explicitly in the hook rather than discovered, so adding a test file does
not automatically add it to the board.

**The share is MEASURED and MOVES, so it is not pinned here.** Run
`scripts/the_gate_board_is_not_the_suite_2026-11-04.py` for the current figure.
It is roughly a 6th of collected tests, which means the large majority are never
run by a commit, and a regression outside the named set can sit unnoticed. 1 did,
red for 26 commits. **2 stamped values for the same day are in circulation
in this project's own notes and they disagree in the numerator, which is why the
producer is cited here instead of a number.**

**A green board is NOT a green suite**, and reporting it as one is a recorded
failure of 2026-11-04. When quoting the result of a commit, say which set it
covers.

### Closure-State Labels (F4 lexicon)

Four-label vocabulary describing a code component's maturity within the runtime pipeline. Locked 21 April 2026 (three labels); extended 13 May 2026 (added `tripwire`). Full definitions in `resources/ONBOARDING.md` under "Closure-State Lexicon". Promotion order: `library_complete` → `tripwire` (if applicable) → `shadow_integrated` → `live_operational`. The `tripwire` tier is optional and applies specifically to flag-gated runtime guards.

- **`library_complete`** — code present and tested, not hooked into any live or shadow pipeline path.
- **`tripwire`** — code hooked into the pipeline, observation-only by default (off, or on-emit-only), but becomes assertive (halts the run, blocks the gate, drives an outcome) when an explicit flag is set. Example: `DEBUG_CHANNEL_CHECK` assertion at `bench/reference_runner_v3.py:3510`.
- **`shadow_integrated`** — code hooked into the live pipeline in observation-only capacity. Runs on every relevant input, emits logs and metrics, but does not drive verdicts, promotions, or gate decisions. Example: K/L/M shadow-audit logging.
- **`live_operational`** — code drives live decisions; outputs affect verdicts, gates, or downstream state. Reversion requires explicit policy change. Examples: §17 feedback directive, §18 divergence directive.

### Coherence Budget

A per-model ceiling on CONSTRAINT DENSITY in a composed system prompt, where
density is the constraint count divided by the estimated token length. The
comparison is still computed and still reported in the "over coherence budget"
warning. **It governs nothing.**

CORRECTED 2026-10-17, on his correction of 2026-10-16 that this entry "still
states the penalty claim both panel seats retracted, and still describes the
retired pruner as active". Two sentences were wrong, and this is the definition
an operator looks up, so both mattered:

- **The pruner is retired by default**, on his ruling of 2026-10-13.
  `_prune_for_coherence` is the only effectful consumer of the budget, and the
  earlier wording described it as routinely pruning SOFT directives and then
  whole SOFT packets. It does not run unless deliberately enabled.
- **No detection penalty is applied.** The earlier wording said a coherence
  penalty written kappa(m,g) < 1 applies to effective detection. Both panel
  seats retracted that from the code on 2026-10-16, because nothing in the
  repository computes or applies such a quantity. Re-checked by execution
  2026-10-17: kappa(m,g) in the penalty sense occurs at 6 live sites, of which
  3 are a PROMPT PAYLOAD in `bench/gemini_math_audit.py` describing the
  mathematics to a model, 2 are test assertions, and 1 is the composer comment
  recording this withdrawal. None is a computation. Producer:
  `scripts/what_kappa_actually_is_in_the_tree_2026-10-17.py`.

The ceiling itself was RETIRED as a governing mechanism on 2026-10-17 — see
[Density budget](#density-budget) — on his ruling that "the 'density' of a
prompt shouldn't matter to a model, so long as the core system/directives prompt
survives untouched, and the overall prompt length stays within a model's
measured capability ceiling." What replaces it is prompt LENGTH against a seat's
measured `max_successful_prompt_chars`.

Added to this glossary on 2026-10-15 because the term is emitted at run time by
the composer and appears in 4 documentation files while having had no definition
here, so a reader who met it had nowhere to look it up.

### Coherence Budget Recalibration

`update_coherence_budgets_from_experiments()` (`composer.py:1647`): recomputed
the per-model coherence budget ceilings from archived experiment data rather
than using the hard-coded defaults.

**RETIRED 2026-10-17. It now RAISES**, and the refusal names his ruling, the
proof and the replacement, because a retired function that silently no-ops
cannot be told from a working one. The original body is kept visible as
`_retired_update_coherence_budgets_from_experiments` (`composer.py:1694`), since
a removal a reader cannot inspect is not reviewable.

WHY, and it is a committed measurement rather than a judgement. The quantity it
calibrated is provably counterproductive:
`bench/tests/test_falsifier_C0001_prune_inversion_2026-09-10.py` establishes by
z3 that "pruning shortened the text AND density did not worsen" is
UNSATISFIABLE — density is constraints over tokens, so removing text shrinks the
denominator while the constraint count stands, and pruning to REDUCE density
RAISES it. His ruling of 2026-10-16 asked what retiring it would cost, and the
answer was nothing: repairing it instead meant emitting 2 extra fields per
dispatch into every run's records and invalidating replay against every older
run.

STATUS BEFORE RETIREMENT, measured 2026-10-15 and kept here because it is why
retirement was cheap: inert in 3 independent ways, each sufficient on its own.
No caller invoked it; it mutated a value that lived only in memory; and handed a
real run's logs it returned the existing defaults, because none of the 61
recorded entries carried the 2 fields it read. Its arithmetic was sound — given
data in the documented shape it moved the first seat's budget from 0.02 to
0.0571 — so this was a mismatch between what the runner records and what the
calibrator expected to read, not a calculation error.

### Composer

The directive composition system (`bench/cdsfl_registry/composer.py`). Produces per-model phenotype-transformed versions of CDSFL directives. Each model receives the same underlying constraints but formatted for its processing characteristics (length caps, format density, stripping levels).

### Confer/Defer

Multi-model protocol. Confer: models review each other's findings iteratively, seeking convergence. Defer: escalation to HIL when models cannot resolve a disagreement. The confer protocol forces agents into analytical territory none explored alone.

### Convergence Gate

The state gate, 1 of the 2 stop rules that have to agree before a run ends as converged (ruling of 8 November 2026; the other is the `Two-sided gate`). Five boolean conditions evaluated per round, tracked in gate_history. Fires when all five conditions are simultaneously true for a sustained window. The conditions: an earliest round, open critical and high findings within bound and not rising, no more new findings than allowed, nothing contested, and gamma above a threshold that depends on the round. Defined in topology spec T4.

### Computed Evidence

A record attached to a CRITICAL finding that the machinery may not clear
automatically, carrying the answer it nevertheless worked out: the verdict, the
model that produced it, the falsifier that ran, and the panel's proposed fix. A
critical is never retired by a refutation — CONFIRM-only stands, because on
Exp 42 two of three REFUTED verdicts on criticals were themselves wrong — but the
computation is no longer discarded. The finding and the evidence reach the human
together. Founder ruling, 2026-08-03. See `_record_computed_evidence`.

### `UNRESOLVED` section (round summary)

The block of the per-round registry summary that names the findings holding
convergence open, and asks the panel to resolve them by attaching a runnable
falsifier addressed by finding id. Distinct from the `SETTLED` block, which names
findings that are genuinely confirmed, closed or merged and tells the panel to leave
them alone unless it has new evidence: a CHALLENGE for a CONFIRMED one, a REOPEN for a
CLOSED one, which a CHALLENGE does not move.

It exists because those two sets were conflated. `UNCONFIRMED` is the one status
that `unverified_critical_count` treats as an A4 convergence blocker, and it was
rendered inside `SETTLED` under the text "These findings are confirmed, closed, or
merged. Do not CHALLENGE or re-describe them." Measured over the archive by
`scripts/the_blockers_are_shown_as_settled_2026-10-05.py`, attributing blockers by
leave-one-out against each real registry: 175 of 175 attributed blockers were
rendered under `SETTLED`, 100.0000%, Wilson [97.8520%, 100.0000%], across 22 of 59
archived registries. The panel was not failing to clear those findings; it was
instructed not to touch them.

The word was overloaded and only that use was wrong: `gamma_critical` reaches the
gate through `_settled_novelty_series`, which partitions on
`_NON_NOVEL_TERMINAL_STATUSES` and already excluded `UNCONFIRMED` from "settled".
The arithmetic and the prose disagreed about one word, and the prose was wrong.
Added 2026-10-05. See `FindingRegistry.build_summary`.

### In-round falsifier re-attachment

The acceptance and execution of an id-addressed `FALSIFIER: <id>` plus fenced code
block supplied in an ordinary round reply, rather than only during the post-verdict
closing sweep. It is the one capability `_post_convergence_sweep` held that the round
loop did not, and because the sweep runs after `converged` is assigned, nothing it
resolved could reach the convergence gate.

The governing invariant, which restates the founder's 2026-07-28 anti-gaming guard
rather than relaxing it: **a finding leaves the blocker count on executed evidence
only.** `reverify_falsifier` runs the supplied code; reasoned prose is recorded and
clears nothing. Convergence therefore cannot be bought with an assertion. Criticals
remain CONFIRM-only — a refutation is recorded as Computed Evidence and retires
nothing.

Monotonicity is proved rather than assumed, since the structural guarantee of
running after the verdict is given up: `record_in_round_falsifier_reattachments` can
only remove blockers from `unverified_critical_count`, never add one. Verified three
independent ways by
`scripts/in_round_clearance_is_monotone_2026-10-05.py` — z3 unsat, a SymPy bound,
and 248 transitions executed against the shipped counter. Added 2026-10-05. See
`record_in_round_falsifier_reattachments`, and `record_in_round_withdrawals` for the
prose channel that deliberately moves nothing.

### CT Cell (Cytotoxic T Cell)

Immune pipeline cell type. Stage 2 code trace verification. Executes concrete code traces to verify or refute finding claims. CT v2 adds falsification — actively tries to construct counterexamples. Timeout: 300 seconds.

### CX

Codex, GPT-5.4 dispatched via OpenRouter API. Originally ran via `codex exec` CLI with OpenAI's agent system prompt; moved to OpenRouter at Run 6 for reliability. See Model Panel Config memory file for full detail.

### DC Cell (Dendritic Cell)

Immune pipeline cell type. Stage 1 intake. Receives raw findings, performs initial classification, routes to appropriate verification cells.

### Decay Curve (D)

Plot of finding rate over rounds. Genuine analysis produces diminishing rates (Duane NHPP model, gamma greater than 0). Chatbot churn produces flat curves (gamma approximately 0). The shape distinguishes analysis from noise.

### Decomposition

Strategy for context-constrained models. When a prompt exceeds a model's context budget, it is decomposed into smaller chunks dispatched sequentially. DeepSeek always runs decomposed (threshold 0). See `bench/decomposed_dispatch.py`.

### Discovery Efficiency (rho)

Ratio of novel findings to raw findings per round. Captures information that gamma misses: raw output can be high while novelty is low. Not yet formalised in the Mathematical Appendix (Gap 2 in the model audit). Invented during Experiment 36.

### Duane NHPP

Non-Homogeneous Poisson Process model used to estimate gamma (convergence parameter). Applied to cumulative novel finding counts across rounds. Log-log regression over canonical novelty counts. Named after J.T. Duane (1964).

### Durations retention

The block in `hooks/pre-commit`, between the markers `>>> CDSFL durations
retention` and `<<< CDSFL durations retention`, that copies pytest's
`--durations` table out of the board log before the hook deletes it. It writes
`.cdsfl_tmp/board_durations_<stamp>.log`, whose first line stamps the run as
`# board <stamp> guards=<count> exit=<code>`.

It exists because the table had no retained reader. Entry B207 exported
`--durations=25` to feed
`scripts/which_tests_outlive_the_global_timeout_2026-10-18.py:read_durations`,
which takes a FILE PATH -- while the hook wrote the table into a log it removed
1 line after reading it into a shell variable. Measured 2026-11-23: **0 retained
durations artefacts existed from any board since B207 landed.** The table did
reach standard error through the log follower, so it survived only when a caller
happened to redirect; a plain `git commit` lost it to the terminal.

The block contains no pipe and no `||`, deliberately.
`bench/tests/test_the_board_verdict_reaches_the_refusal_2026-11-17.py` lifts the
whole board region, strips comments and refuses either form, because a POSIX
shell reports the LAST pipeline element's status and a bare `|| true` swallows a
verdict -- this project has lost an exit code to that twice. It cannot fail a
commit: the exit code is already captured above it, the shell is not in `-e`
mode, and the block's last statement is an `unset` that always succeeds.

### Emergence

When multiple agents work under structured falsification, the composite system's cognitive yield Y exceeds any individual's. Formalised in Mathematical Appendix Section 8.2. Strong emergence condition: Y_composite exceeds Y_union plus z times sigma-hat.

### Endocrine Layer

Health monitoring subsystem (`bench/endocrine.py`). Runs periodic health cycles computing diagnostics across security, dead code, type safety, null deref, and style categories. Provides pacing signals and fix evaluation sandbox.

### Falsifier, and the falsifier gate

A falsifier is a runnable program attached to a finding that imports the real target (or opens the real document) and demonstrates the defect. Under the falsifier gate (`falsifier_gate_enabled`) the runner independently re-executes it, and **that** verdict — never the model's prose — decides the finding. Four outcomes, defined at `bench/falsifier_verify.py:120-150`:

- **CONFIRMED** — the re-run actively demonstrated the defect: it raised an `AssertionError` or printed the literal token `FALSIFIED`.
- **REFUTED** — the falsifier ran to a clean exit and demonstrated nothing.
- **UNTOOLABLE** — no falsifier code was supplied.
- **ERROR** — timeout, harness failure, or a non-zero exit that is not a genuine demonstration (a broken falsifier: bad import, typo, raw exception).

The asymmetry is deliberate. A CONFIRMED requires an active demonstration, which is hard to fake; a clean exit is never promoted to a confirmation. On a CRITICAL finding the gate is CONFIRM-only: REFUTED, ERROR, UNTOOLABLE, or a critical with no falsifier all escalate to the human rather than being auto-resolved, because a logically broken falsifier exits cleanly and would otherwise mask a real defect.

The falsifier source and its verdict are both preserved in a run's report, under `registry.entries[<id>].falsifier_code` and `.falsifier_verdict`.

### f_del (Delivery Feasibility)

Parameter modelling the probability that a model can successfully deliver findings given its current context state. Degrades with context size but currently modelled as a constant (Gap 4 in the model audit).

### Field envelope

A delimiter for one finding field that carries the field name and the owning finding id inside itself: `<<<CDSFL_FIELD field=SEVERITY id=F001>>>0.9<<<CDSFL_FIELD_END>>>`. It is found by a plain substring scan, so surrounding indentation, bullets, blockquote markers, bold wrapping, line order and position are never read — which is what distinguishes it from a bare field label, a word that can equally be a heading, a key inside a data structure, or a passing mention in a sentence. Optional and preferred: a reply that uses no envelope is parsed by the five free-prose format arms exactly as before, so a model is never penalised for plain fields. In a VERDICT field the id is the registry's number of the finding that is judged, such as C0012. Added 2026-10-04 in `bench/field_envelope.py`; measured by `scripts/field_envelope_measurement_2026-10-04.py`.

### FFAFP (Find-Follow-Analyse-Fix-P-pass)

Five-step intra-model reasoning cycle. (1) Find the issue, its location, and the evidence. (2) Follow consequences through the entire system before touching anything — trace dependencies, interfaces, downstream effects. (3) Analyse dispassionately with available tools (CONFIRMED, UNCERTAIN, or REJECTED). (4) Fix with the simplest sufficient correction addressing root cause and downstream consequences. (5) P-pass: actively try to disprove the fix. Triggered by the `f` metacognitive command. Supersedes the original 3-step FFF (Find-Follow-Fix) and the 4-step FFAF (Find-Follow-Analyse-Fix).

### FFF (Find-Follow-Fix) [DEPRECATED]

Original 3-step intra-model reasoning cycle. Superseded by FFAFP. Historical references in experiment logs reflect the protocol used at the time of those experiments.

### FindingRegistry

Central blackboard data structure in star topology. Maintains canonical finding entries with status (OPEN, CONFIRMED, CONTESTED, MERGED, UNCONFIRMED, CLOSED). Programmatic status transitions. Persists across rounds via checkpoints.

### Fingerprint

Four-dimensional capability profile per model: (D, v-bar, A, C). D equals decay rate, v-bar equals verification score (fraction confirmed by SymPy or similar), A equals total verified findings, C equals coverage of constraint space. Used by ITC for targeted interventions.

### Mechanical acceptance gate

The two-sided test that decides whether a model's proposed patch is admitted, in `bench/build_acceptance.py`. Three conditions, all mechanical, no model vote and no assistant judgment: (1) the model's own new test must FAIL at the parent commit, (2) the same test must PASS with the patch applied, (3) the full suite must not gain a failure the parent does not already have. Condition (1) is the discrimination control's logic applied to patches: a test that passes without the fix was not testing the defect, so firing alone proves nothing. Named in the module's first line since 2026-08-22 and in project notes since 20 April 2026, but absent from this glossary until 2026-08-23, which is why the founder did not recognise it. Distinct from the **falsifier gate**, which judges a model's falsifier against a target document rather than a patch against a test suite.

### Gamma (gamma)

Duane NHPP convergence parameter. Estimated from cumulative novel findings via log-log regression. Gamma greater than 0 indicates discovery rate depletion (convergence). Gamma approximately 0 indicates churn. Gamma less than 0 indicates divergence. Gap 1 in the model audit: gamma misclassifies system-level churn because it only sees novel rate, not raw-to-novel divergence.

### Gamma_critical (gamma_critical)

The Duane NHPP decay parameter computed over CRITICAL findings only, as distinct from `gamma`, which is computed over all findings. **`gamma_critical` is the input to the two-sided convergence gate; `gamma` is telemetry** — the runner's own terminal reason string labels it so. Both series are recorded per run as `gamma_critical_history` and `gamma_history` (a third, `gamma_all_history`, also appears in reports). Quoting one under a bare label "Gamma" is ambiguous; always name the series.

### HARD/SOFT Classification

Constraints classified as non-negotiable (HARD) or preference-based (SOFT). HARD constraints include physics, mathematics, law, safety, and explicit absolutes. SOFT constraints include economic, preference, and convenience. Ambiguous defaults to HARD.

### HIL (Human-in-the-Loop)

Founder review. Findings escalated to HIL when models cannot resolve disagreements, when CC2v assigns ESCALATE verdict, or when contested findings persist beyond threshold. HIL decisions are final within the experiment scope.

### HT Cell (Helper T Cell)

Immune pipeline cell type. Duplicate detection. HT v2 flags approximate duplicates per round using similarity matching. Helps reduce churn by identifying when models are re-describing known issues.

### Irreducible-Queue Alarm

Fires when the number of findings locked in an unresolvable state exceeds a bound
(default 2). Its premise is that a large pile of genuinely irreducible findings
almost always indicates the INSTRUMENT rather than the document. The instrument fails in 2 distinct ways that must be separated: **misconfiguration**, where the machinery works and this run cannot reach it, and **mechanical failure**, where it is broken. Misconfiguration is checked first because it is cheaper to rule out and was the cause on 2026-09-09, when the 1-seat exp56 arm's routing ladder was empty by construction. An unusually hard document is the rarest cause and the only one that is not a defect —
vindicated on 2026-08-01, when the pile was caused by a routing ladder that never
received the target and raising the bound twice was wrong both times. Since
2026-08-02 it HALTS the run rather than merely refusing to declare convergence.

### Immune Pipeline

Six-cell-type verification system inspired by biological immune response. Stages: DC (intake) then CT (code trace) then B Cell (formal verification) then NK (deduplication) then HT (duplicate flagging) then RT (reconciliation). Processes raw findings into verified, rejected, or escalated classifications.

### Insect Brain

Central relay module (`bench/insect_brain.py`). Manages checkpoint persistence, round coordination, model dispatch in relay mode, and convergence signalling. Named for its role as a minimal coordination hub.

### ITC (Intelligent Task Controller)

Adaptive recovery system. Classifies model failures and applies corrective strategies. Key strategies: restart_fresh (new context), change_focus (redirect attention via registry), decompose (break into chunks). Never benches models. Gap 3 in the model audit: ITC feedback loop (restart_fresh creating rediscoveries) is not modelled.

### Kappa (kappa)

Inter-rater agreement metric. Measures the degree of consensus among models on finding status. Used as one of the convergence gate conditions. Computed from status agreement across the finding registry.

### Merkle Tree

RFC 9162 (CDSFL) and RFC 6962 (OpenBrain, Genesis) hash tree structure providing cryptographic verification. Each finding is hashed and incorporated into a tree. Inclusion proofs demonstrate that a specific finding was part of a sealed epoch. Implemented in `bench/verification_chain.py`.

### Launch Preflight (A9)

Three checks that REFUSE to start a run whose machinery contradicts its target:
the target exists and is non-empty; routing is enabled on a prose target (it is
the only absorber between the falsifier gate and the human queue); and the
falsifier gate is enabled on a prose target (with S_k off and fix-verification
unable to close, it is the only route to a terminal state). Deliberately short —
everything the harness can correct at runtime it corrects at runtime, and a
preflight that re-litigated those would be noise. It raises; it does not warn.

### NK Cell (Natural Killer Cell)

Immune pipeline cell type. Stage 4 deduplication. NK v1 uses Jaccard similarity for finding matching. NK v2 adds tau_sim threshold (0.50), intra-round deduplication, and the bug-closed gate (first verified fix wins, subsequent findings about the same bug rejected). Convergence tau_sim (0.33, for clustering) is decoupled from immune tau_sim.

### P-Pass

Popperian falsification pass. Generate a conclusion, actively try to disprove it, repair if falsified, repeat until diminishing returns. The core mechanism of CDSFL. Up to five passes for standard P-pass. Can be invoked with shorthand `p`.

### phi_fmt (Format Yield)

Parameter modelling a model's ability to produce correctly formatted output. Degrades with context size but currently modelled as a constant (Gap 4 in the model audit, coupled with f_del).

### PolicyEngine

Hierarchical constraint enforcement system (`bench/cdsfl_registry/`). Five-layer cascade with monotonicity: lower layers cannot weaken higher-layer HARD constraints. Layers: foundation, domain, task, session, model-specific. Not "the registry" (standing correction).

### Quiet arm

The threshold-free side of the two-sided convergence gate: the run must see K consecutive rounds with no new critical finding (default 3) before convergence is permitted. It is the insurance endpoint of the same diminishing-returns curve that gamma measures, and it must agree with the gamma side for the gate to fire — neither alone. Named `REQUIRED_QUIET_RUN` in `bench/reference_runner_v3.py`. It fires at most once per run, so a per-window rate cannot price it; what can be priced is the false-quiet chance, measured by `bench/the_false_quiet_rate_is_not_the_gates_rate_2026-10-08.py`.

### Relay Mode

Communication topology where models exchange messages through the insect brain as central relay. Models see each other's reasoning. Three sub-modes: findings, conversational, directed. Contrast with star (blackboard) topology.

### Rho (rho)

Discovery efficiency: novel findings divided by raw findings per round. See Discovery Efficiency.

### RT Cell (Regulatory T Cell)

Immune pipeline cell type. Stage 6 reconciliation. Final gate that ensures consistency across all verification results. Three-path reconciliation: LOCKED (high confidence, tool-verified), UNSCORED (low confidence, absence of evidence), standard agreement.

### Runner

The Python program that orchestrates a multi-model analysis session. Since Experiment 40 there is one active runner, `bench/reference_runner_v3.py`, driven by the shared launcher `bench/launch_exp42.py` and selected per experiment by a committed config under `bench/expNN_configs/`; the launcher's name is historical, not Experiment-42-specific. `bench/reference_runner.py` is the frozen Experiment 38/39 baseline. Experiments 29–37 each have their own standalone script (e.g. `run_exp36_evidence.py`), retained as records. All share infrastructure from `runner_core.py` and `experiment_11_orchestrator.py`.

### Pre-board ladder

Also called the diff-derived ladder.

The subset of board guards selected from a commit's STAGED DIFF and run before
the full board, so a batch that is going to be refused is refused in minutes
rather than after the whole board. Derived by
`scripts/which_guards_does_this_commit_risk_2026-11-22.py --paths-only`; the
commit hook does not run it, it only verifies that a stage-0 snapshot matches
the tree, via `scripts/the_preboard_evidence_matches_the_tree_2026-11-23.py`.

**It is a PRE-FILTER and never a substitute for the board.** Measured
2026-11-23: it already selects 3 of the 5 guards that refused commits that day,
worth 2.4006 h, yet nothing compels it to run. And it is structurally blind to
3 guard classes — whole-tree invariant ratchets that fire on an addition
elsewhere, date-driven freshness gates that go red on an empty diff, and
cross-file coupling where the touched file is an INPUT to an untouched guard's
predicate. Demonstrated the same day: the ladder passed clean at 2269 tests
while `test_an_unreached_producer_set_cannot_grow_2026-11-08.py` was red. 68 of
332 board guards derive their subject set at runtime and so cannot be reached by
path selection at all. Tracked as task entry B216.

### Rung ladder

The ordered tiers of model capability a seat is routed through, weakest rung first, with a stronger rung consumed only when the weaker one fails to settle the question. A 2-rung ladder ending in an opus-class rung reached 7 of 7 on the measurement recorded at `bench/routing.py:18`. A ladder earned on single successes under-promotes capable models, which is why promotion is gated rather than granted on one pass. See also [Acceptance threshold](#acceptance-threshold).

### S_k Tristate, and NO_SCORE

The fix-admission score reports ADMISSIBLE, REJECTED, ESCALATE or **NO_SCORE**.
NO_SCORE is not a third grade of admissibility: it is the statement that S_k has
no opinion, because the target is not the substrate S_k is defined over. On a
prose target S_k does not merely fail to help, it inverts — measured 2026-08-01,
a fix injecting a shell-injection call into a fenced listing scored 1.0000
ADMISSIBLE while a correct prose fix scored 0.6667. Fix efficacy then enters the
residual-risk term as zero rather than as a misleading number.

Since 2026-12-26 a repair that nothing has tried gets NO_SCORE as well. Before a
repair can lower the residual risk, the runner puts it in and runs the finding's
own test again: a repair that silences the test is scored, a repair that does not
is REJECTED, and a repair whose trial gives no answer is held and moves nothing.

### Second-Order Cognition

System that analyses problems (first-order), monitors its own analytical performance (computes gamma, rho, verification rates from its own output), and adjusts behaviour based on that monitoring (metacognitive feedback protocol). Meets the formal definition in Mathematical Appendix Section 8.3. Substrate-agnostic.

### Similarity Function

The rule that decides whether two critical findings describe the SAME defect or different ones. Named by the founder on 2026-08-16; the code had been calling it "the combined identity rule", and this assistant had been calling it several invented things, which is why it is fixed here. Deciding this correctly is load-bearing: a run ends when no new critical findings appear, so mistaking two defects for one can end a review early.

Three tiers, none of which asks a model to judge:

**Tier 1, location.** A critical naming a symbol or heading that nothing has flagged before is new. Free.

**Tier 2, stem signature** (`signature_similarity`, `bench/convergence_location.py`). Jaccard overlap of the HARD TOKENS in two findings — numbers, units, claim identifiers, symbols, formulae — not their wording. Measured on 6 completed runs, 165 criticals: coverage 161/165 (97.6%); same-defect pairs median 0.559 (n=28), different-defect pairs median 0.000 (n=290), Mann-Whitney p = 1.9e-25. This tier carries the rule.

**Tier 3, computed outcome** (`outcome_agreement`). The founder's second criterion: one narrow question per pair — do these two findings assert the same computed VALUE? Returns SAME, DIFFERENT or UNKNOWN. Coverage 94/165 (57.0%); Fisher exact p = 1.4e-07; in the whole sample it never once called a same-defect pair DIFFERENT. It can only MERGE findings, never grant novelty — so a wrong answer costs a finding and can never fake a convergence.

The premise is that STEM prose is dense with quantities, constants, units and identifiers, so identity is decidable WITHOUT understanding or recomputing the content. A rival tier built to a model panel's design (perturb the target, compare how two falsifiers respond) scored Fisher p = 0.71 on the same archive — no association at all — and was removed on 2026-08-12.

Not to be confused with the NK cell's Jaccard deduplication (`tau_sim`), which is a different mechanism at a different stage.

### Skin Barrier

Immune pipeline front-gate filter. Pre-filters obviously malformed or garbage findings before they enter the full pipeline. Reduces processing load on downstream cells.

### Target Kind

`python` or `prose`, resolved by the harness from the target itself rather than
declared in configuration; a config declaration may veto a run on disagreement
but can never redirect it. It governs which mechanisms apply — not whether the
target is computable. Prose is fully reviewable; what changes is that file-based
Python tools (ruff, mypy, bandit) cannot read a markdown file, so they are
bypassed and reported NOT_APPLICABLE rather than run and believed.

### Stall Detector

Secondary convergence mechanism, independent from the primary gate. Checks whether open findings and contested counts have been static for a sustained window combined with gamma threshold. Two tiers: advisory (gamma at least 0.30, log only) and terminate (gamma at least 0.45, fires STALL_CONVERGED). The second tier is switched off by default, so the detector reports and ends no run.

### Star Topology

Structured blackboard communication topology. Models interact only with the central FindingRegistry, not with each other directly. The runner owns all state. See also Blackboard.

### Substrate Agnosticism

Design principle: none of the mathematical formulas reference substrate-specific terms (model, machine, AI). Every quantity is computable from structured analytical findings regardless of source — human, machine, proprietary, open-source. Defined in Mathematical Appendix Section 8.4. Testable prediction: human teams under CDSFL will exhibit measurable decay curves.

### Substrate Ceiling

The architecture amplifies existing competence but cannot create competence from nothing. A panel of models that cannot analyse code will not produce valid code analysis regardless of the protocol.

### Two-sided gate (critical quiescence)

The gamma side of the runner's stop decision since the Experiment 40 arc; since 8 November 2026 the state gate has to agree as well. It fires only when both sides of the same diminishing-returns measure agree: `gamma_critical` at or above threshold (default 0.41 since 27 October 2026, 0.30 before) **AND** a run of consecutive rounds (default 3) producing no new genuine CRITICAL finding — with no unverified critical pending, nothing contested, and the irreducible queue within bound. Either side alone is insufficient. Reported in a run's `convergence_reason` inside `BOTH GATES AGREE: ...` as `HARDENED_CONVERGED`, in the older form of the gate as `CRITICAL_QUIESCENCE_CONVERGED (two-sided gate)`. Implemented in `_check_gamma_alt_convergence` and, in the stricter form that is the default, `_check_hardened_convergence` (`bench/reference_runner_v3.py`); the values in force for any given config are printed by `python3 bench/launch_exp42.py --config <config> --dry-run`.

Where the cumulative critical count over the whole run is zero, the decay curve does not exist and `gamma_critical` returns 0.0 — indistinguishable, numerically, from the worst case. That run converges on the count side alone, guarded by a requirement that the panel produced findings of some severity, and is labelled `VACUOUS CURVE` so a reader can judge it.

### V-hat (V-hat)

Value-based termination criterion in the Mathematical Appendix. The runner's convergence gate uses a state-based approach instead. Gap 5 in the model audit: runner gate conditions do not match appendix termination criteria.

### Veto, and NO_APPLICABLE_CHECKS

A veto is a check that may only REJECT, never license a close. `ast.parse` on a
document's fenced listings is the canonical case: it is a statement about the
LISTING, never about the FIX. Every harmful fix is syntactically valid, so a clean
parse returning PASS closed a fix injecting `subprocess.call(..., shell=True)`
(measured, 2026-08-01). Verification is therefore tri-state — FAIL /
NO_APPLICABLE_CHECKS / PASS — and vetoes are recorded in `vetoes_run`, kept
separate from `checks_run`, because a veto that passes must never read as a check
that ran.

### Verification Chain

Cryptographic audit trail (`bench/verification_chain.py`). Implements RFC 9162 with hash chains, Ed25519 signing, epoch sealing, and inclusion proofs. Provides tamper-evident record of all findings and their verification status.

### Y (Cognitive Yield)

Total cognitive yield: finding count times mean abstraction depth. When findings decrease but depth increases, total yield can still rise. Captures ascending abstraction as a distinct cognitive mode. Defined in Mathematical Appendix Section 7.

### Simple classifier

The founder's term, 2026-10-17, for the role that assigns a finding to the checking
instrument its content calls for, as distinct from a role that judges the finding
itself. Haiku performs it today for routing. His point in naming it is that a
decision of this shape is **not** model voting: the classifier selects which
instrument adjudicates, and the instrument's output then decides. His words: *"not
'model voting'... more akin to the simple classifier work already done by Haiku"*.
The same role is proposed for comparing candidate fixes, now that fold-fixes-back stands
at the close of a run (since 17 October 2026), deciding which fixes compose and which meet the
simplest-sufficient and additive standards. See `worker role`, `orchestrator role`.

### Worker role

One of the 3 roles the founder names for a seat in the harness, 2026-10-17: the
role the panel models currently perform, reviewing a target and producing findings.
Named alongside `simple classifier` and `orchestrator role` as the 3 separately
selectable and configurable roles a researcher should be able to assign per model.

### Orchestrator role

The third of the founder's 3 roles, 2026-10-17, and the one CC1 performs today from
outside the harness: monitoring a run, pausing on anything anomalous, applying the
five-step reasoning cycle, resuming, and discussing findings with the researcher.
His design is that a model bound inside the harness should hold this role and serve
as the primary researcher interface. Built and first used in the orchestrator run of
2026-12-25 and 2026-12-26 (task B20): a model watched a whole simulated experiment and
decided after every round whether it went on. It proposes repairs and does not carry
them out, and it is not yet the interface for researchers. What the run showed:
`experimental_notes/The_Orchestrator_Run_Analysis_2026-12-26.md`.

### Adversarial verifier

The second stage of a 2-stage audit: an agent given one claimed finding and
briefed to REFUTE it, defaulting to "not a finding" when uncertain, with no
access to the reasoning that produced the claim. Introduced for the
verdict-coverage audit of 2026-10-17, where it refuted 24 of 44 claimed gaps
(54.5455%), so the unverified first pass would have overstated the result by
more than double. It is the operational form of the isolated adversarial pass
in the extended falsification procedure.

### Bidirectional ladder

The founder's requirement for the routing ladder, 2026-10-07: a ladder must go
both down AND up, so a seat whose measured capability improves can climb it
rather than being fixed at the rank it first earned. His words: *"A ladder is
bidirectional. It goes both up and down."* His stated reason is that model
capability changes over time, so a one-way ladder locks a seat into a stale
ranking. Since October 2026 each run tries to measure the order at its first routing and then keeps it
(`season_strength_order` in `bench/routing.py`), so a seat can rise as well as fall. Where the results do
not separate the seats the run keeps a fixed list of names; so it was in the 3 runs since then whose logs name the order.

### Classifier arm

The measurable half of the bound-orchestrator experiment (task B20): the
orchestrator decides which of several candidate repairs is better, which
compose, and which meet the simplest-sufficient and additive standards. It is
scorable against ground truth because `bench/fix_efficacy.py` already provides
an executable criterion for a single repair, namely whether the repair cures the
defect its own falsifier demonstrates. It has not been run as an experiment of its
own; the run of 2026-12-26 was the `monitor arm`. See also `shadow arm`.

### Monitor arm

The unmeasurable half of the bound-orchestrator experiment (task B20): the
founder's `cy` protocol performed from inside the harness, meaning noticing that
a running experiment has gone wrong, pausing it, analysing, repairing and
resuming. It has no defined predicate, because "gone wrong" is not specified
anywhere, so there is nothing to score it against. Keeping it separate from the
`classifier arm` prevents a measurable result being confounded with an
unmeasurable one. Run on 2026-12-25 and 2026-12-26. Because the predicate is still
missing, what the orchestrator saw and missed was judged afterwards by readers who
had taken no part in the run.

### Shadow arm

A run in which a candidate mechanism observes and records what it would have
decided, while the existing mechanism continues to decide, so agreement can be
measured afterwards without the candidate affecting the run. Once proposed for the
bound orchestrator (task B20) because it needs no stable harness and risks no
decision; the run of 2026-12-26 went further, and the orchestrator's word was carried
out. The same pattern is used elsewhere in the project for calibrators
promoted only on non-distortion evidence.

### Decomposition guard

The routine that decides whether a payload is too large for a seat and must be
split before dispatch. It reads that seat's recorded
`max_successful_prompt_chars` from `bench/fingerprints/`, multiplies it by 0.9,
and splits when the non-decomposable part of the payload exceeds the result. Its
full name in code is the decomposition futility guard, because it also declines
to split where splitting cannot help.

It is the consumer that made the per-experiment fingerprint reset only partial
until 2026-10-17: it loaded fingerprints through a path that took no scope, so
under `fingerprint_scope="experiment"` the run re-measured its seats while this
guard still split payloads on a prior experiment's capacities. Both loaders now
honour one declared scope. See `fingerprint scope`.

### Fingerprint scope

`RunnerConfig.fingerprint_scope`, defaulting to `experiment` on the founder's
ruling of 2026-10-16 that fingerprints are recomputed in each experiment's blind
round. Under `experiment` no seat observations are inherited from an earlier run;
under `persist` they are. Declared once per run and honoured by both the main
observation path and the `decomposition guard`.

### Pre-commit gate

The subset of the repository's test files that `sh hooks/pre-commit` executes
before a commit is allowed through, named in that script's `GUARDS` list. It is
deliberately NOT the full board: the full suite takes 5,634 s against the gate's
312 s to 325 s, a factor of 18.05, so a gate that ran everything would stop
being run. Its reach is therefore a measured quantity rather than an assumption
— `scripts/precommit_gate_cost_2026-09-10.py` `repository_reach()` is the
producer, and the denominator moves whenever a test file is added, so any figure
quoted for it is correct only for the commit that produced it. A refusal from
this gate is evidence, not an obstacle: it has caught real faults on every
occasion it has fired. Distinct from the `pre-commit ratchet`, which is a single rule
inside the same hook, and from the full board.

### Pre-commit ratchet

The rule in `hooks/pre-commit` that a commit may not make any single note worse
by the note linter's count. Judged PER FILE, never on a total: a first version
summed every staged note and compared totals, so cleaning one note paid for
dirtying another.

It lints COPIES of the staged and HEAD versions under a temporary directory,
which is why `--as` exists: a temporary path is under neither
`experimental_notes/` nor a `*_tts/` folder, so every path-sensitive rule
returned nothing for both sides and the `note-standard stamp` rule never
participated at all until 2026-10-17.

### Note-lint ratchet

The same mechanism as the `pre-commit ratchet`, named from the linter's side.
The two terms are interchangeable in this project's notes; the mechanism is one.

### Note-standard stamp

The line a delivered note or TTS file carries naming the CDSFL note standard it
was written under, for example "Written under CDSFL note standard v1.8". Founder
instruction 2026-10-11: "it helps me to track which notes standards you are
using across files."

The requirement is TRACEABILITY, not uniformity. A note written in April under
v1.3 and stamped v1.3 is correctly stamped and is not a defect; rewriting it to
name the current standard would make the record worse and is the retroactive
editing he refused on 2026-10-17. A stamp naming a standard the project never
used is a defect, because it tells him nothing.

### Confinement guard  [coinage]

**THIS IS NOT THE MECHANISM'S NAME.** The heading carries the coinage marker so a
reader searching for the phrase still finds this entry, while the note lint drops
the line from the project vocabulary -- which is the only way a glossary can say
"this is not what it is called" without thereby making it what it is called. The
entry at the head of this file already records that the phrase appears nowhere
else in the project. Marker added 2026-10-28, after
`test_the_note_lint_catches_a_coined_term_2026-10-15.py` found that this UNMARKED
heading was admitting the coinage as vocabulary, so the rule could no longer flag
the very term its own glossary entry deprecates.

The mechanism itself is the rule in `bench/falsifier_verify.py` that a falsifier
may not read this project's own run evidence, so that it demonstrates a defect
rather than reading a prior verdict. `EVIDENCE_SEGMENTS` names the directories it
refuses.

Its known regression: it also refused the run's own working copy of the document
under review, 18 times per run, until the target was staged under the allowed
root on 2026-10-15.

### Estimability gate

The check that the decay measure gamma has enough data to be estimated at a
given threshold before a band label is printed for it. Without it a band was
printed for a quantity that was not yet measurable, which reads as a measurement
and is not one.

### Context-budget gate

The check in `runner_core.py` that a composed prompt fits the recorded context
limit of the seat it is bound for. Its failure mode is silent: a seat missing
from `MODEL_SPECS` yields a limit of infinity, so the gate can never fire and
the capability is lost with no error.

### Density budget

Also called the coherence budget: a per-model ceiling on how densely packed with
constraints a composed prompt may be, expressed as directives per thousand
characters. When a model exceeds its ceiling the composer was meant to prune optional
content until it is under. That raises the density instead of lowering it, so since
October 2026 the pruning is off by default (`composer_coherence_pruning`).

The founder's position, 2026-10-16: *"The 'density' of a prompt shouldn't matter
to a model, so long as the core system/directives prompt survives untouched, and
the overall prompt length stays within a model's measured capability ceiling."*
So the quantity that should bound a prompt is LENGTH against measured capability,
which is what the `fingerprint scope` records, not density. See `calibrated
budget`.

### Calibrated budget

A `density budget` recomputed from past experiments rather than taken from a
hard-coded default. The recalibration routine was retired on 17 October 2026, and its
task, B8, with it: it raises an error that names the ruling (see `Coherence Budget
Recalibration`). Before that it was inert on 3 independent layers: nothing called it,
it changed a value held only in memory, and handed real logs it returned its existing
defaults, because the runner did not record the 2 fields it read.

### Structural filter

The AST walk over `bench/` and `scripts/` that counts how many per-model tables a
new seat must be added to. Its raw total overstates the admission cost about
threefold, because most hits are tests that GUARD the roster rather than admit to
it, and historical one-off experiment runners whose edit would alter what those
runs did. The live figure is 12 tables across 6 files plus 1 registry file. See
task B13.

### Verdict-tuple guard

The check that a function returning a verdict returns the whole tuple its caller
expects, rather than a truthy object that passes a bare `if`. Its own defect,
recorded as task A17: it matched function names across the WHOLE repository, so
an unrelated function sharing a name could be flagged by collision.

### Block sweep

Reading a document by blank-line-separated block rather than by line, so a
finding is attributed to the paragraph that contains it. Contrast `heading-line
sweep`, which walks only the bold heading lines; the two disagree whenever an
entry's heading and its body are split differently, which is how 47 of 141 task
entries were missed by a harvester on 2026-10-17.

### Heading-line sweep

Reading a document by matching its bold heading lines only. Cheaper than a
`block sweep` and systematically blind to any entry whose identifier is written
differently from the rest, or which shares a paragraph with another entry.

### Commit-time gate

Any check wired into `hooks/pre-commit` that can refuse the commit. Distinguished
from an advisory check because its verdict stops work: the project's measured
experience over 2026-10-16 and 2026-10-17 is that advisory output was repeatedly
ignored while every refusal was acted on.

### Blocking ratchet

A `commit-time gate` that compares a measurement before and after the change and
refuses when it worsens, rather than requiring an absolute standard. It is the
idiom this project uses where an archive cannot honestly be retrofitted: the
`pre-commit ratchet` on note findings is the main instance.

### Sandbox-independence guard

The check that a panel seat's sandbox contains no trace of another seat's work,
so a blind round is genuinely blind. Its motivating failure: 5 of 7 sandboxes
were never entered at all, and one seat read a rival's reply mid-round.

### Except arm

The `except` branch of a try block, named when the point is that the branch
itself is the defect -- for example an exception swallowed near a dispatch point
so a failure continues as a degraded success. This codebase has a recorded
tendency to swallow broad exceptions near dispatch.

### Named guard

A test or check cited by name in a DONE marker as the evidence for that entry.
The DONE-evidence rule requires the named file to exist, to hold a real test, and
to sit somewhere the suite collects -- all 3 checked, because a marker naming a
file that nothing runs is a completion claim with no support.

### Fingerprint ladder

A proposed `capability ladder` whose rung order is derived from recorded seat
fingerprints rather than from a hard-coded vendor list. REFUTED by a free seat on
2026-10-06: the heterogeneity figure justifying it is computed on FINDING RATE,
which is productivity, not falsification capability, and ranking on it reproduces
the inversion `competence_provenance` exists to prevent.

### Status stamp

The leading `DONE 2026-09-10.` or `WITHDRAWN 2026-09-11.` clause on a master
task-list entry's heading, recording when the entry was settled. It is
provenance, not substance, so the ticket harvester strips it along with the
entry's identifier before taking the first sentence as the ticket's text.
Measured 2026-10-17: leaving it in place made 22 of 141 ticket texts a bare
stub, because once the identifier was removed the remaining sentence was a
15-character stamp, under the 20-character floor that triggers the fallback.

### Recomputing gate

A guard that re-derives a value and compares it to the stored one, rather than
comparing two copies of the stored value. Introduced 2026-10-17 after mutation
testing showed the opposite form was vacuous: `Ticket.tid` is a stored field
that `asdict` copies, so `new.tid != old.tid` could never fire however the
identity digest behaved, and deleting the check left all 19 guards green. The
`ticket_store` paths that change a ticket now recompute the digest from the new
content, so the gate fires the moment identity starts depending on the text
again.

### Reference-keyed identity

A ticket identity digested from its kind and the master task-list reference it
carries, with the entry's prose excluded. Adopted 2026-10-17 because digesting
the prose moved the identity on every reword: 5 references already held 2
tickets each, and improving the text-extraction rule alone re-minted 114 of 141
identities. References are unique across the 141 entries, so excluding the text
cannot cause the collision the reference was introduced to prevent.

### Search label

A ticket's human-readable title, as distinct from its substance. It is what the
pre-work search reads, so a label naming the wrong entry defeats the search even
when the record itself is correct — measured 2026-10-17 at 9 of 141, 6.3830%
with a Wilson interval from 3.3941% to 11.6854%. `retitle` is the one path that
may change it, and it moves nothing else.

### Superseded identity

The identity a ticket held before an identity migration. The old record is kept
and marked MERGED, naming its successor, so an identifier already cited in a
note or a commit message still resolves. A record left LIVE at a superseded
identity is a defect: 17 such records made the register report 46 open items
against 31 live references until they were swept into their canonical tickets.

### Redirect record

A ticket whose status is MERGED or DUPLICATE. It ends no trail — its resolution
names the surviving ticket, so a reader following it reaches the live record.
The over-merge check therefore excludes redirects, added 2026-10-17 after it
reported 4 false positives on records retired by an identity migration.

### One-attempt guard

The rule that a finding whose routing has already been attempted once is not
re-admitted, so a single entry cannot consume a paid dispatch every round. It is
one of the two reasons the routing ladder refuses an archived blocker: measured
2026-10-17, 1 of the 73 refusals is a spent one-attempt guard, the other 72
being entries not escalated and already served.

### Release gate

The convergence check that refuses to release a run while any unverified
critical finding remains. At `bench/reference_runner_v3.py` it reads
`unverified_critical_count` and, on any non-zero value, records the telemetry
mode `a4_blocked` and returns False, so the run continues to its round cap
instead of converging. A blocker the routing ladder will not serve therefore
holds this gate shut while being impossible to work.

### Legacy gate

The gamma-alt convergence path the hardened gate bypasses. It tests the
all-novelty gamma slope on its own, without the critical/structural conjunction
and without recomputing on the settled post-reconciliation registry. Still
selectable per experiment by setting `hardened_gate_enabled=False`, because an
experiment reproducing an archived run needs the gate that run used — the
founder's ruling of 2026-10-05 sets the default, not the only option.

### Hardened gate

The convergence gate enabled by `hardened_gate_enabled`, on by default since
2026-10-17 on the founder's ruling of 2026-10-05. It converges only on the
CONJUNCTION of a sustained, leave-one-round-out-robust critical gamma and N
consecutive settled rounds carrying no novel critical finding, computed on the
settled post-reconciliation registry rather than the live-at-round transient.
All-novelty gamma is kept as a diagnostic and reaches no decision. Since
2026-11-08 the state gate has to agree as well before a run ends. The 3
shakedown legs ran under it and converged at rounds 3, 4 and 4.

### Count arm

The side of the two-sided convergence gate that requires a run of consecutive
rounds with no novel critical finding — the quiet-run condition. The other side
is the gamma arm, which requires the critical decay curve to have flattened.
Both must be satisfied: measured 2026-10-08, the gamma arm blocked 0 of 23
archived premature windows, so the count arm alone determined the false-quiet
rate, and raising its required run from 3 to 7 on the founder's ruling is what
reduced that rate. Since 2026-10-27, also on the founder's ruling, it is 3 again and the gamma
threshold is 0.41.

### Critical threshold

In the branching analysis of the task list, R = 1 — the point at which a process
producing R new entries per entry closed changes from terminating with
probability 1 to possibly never terminating. Equivalently p = 1/2 for
p = additions / (additions + closures), which is why the test against it is an
ordinary proportion test. Not to be confused with `CRITICAL_SEVERITY_THRESHOLD`,
the severity at or above which a finding counts as critical.

### Full harness

The complete experimental apparatus as it runs a real experiment — the runner,
the panel dispatch, the registry, the routing ladder, the falsifier arm, the
immune memory and the policy layers together — as distinguished from a simulated
run, a standalone script, or a single module exercised by a test. The founder
uses the term when asking whether a mechanism built for one part of the system
also applies to the apparatus as a whole, as in his question of 2026-10-17 about
whether the harness's own `FindingRegistry` should adopt the ticket register's
hashed-identity principles.

### Independence class

A declared label on each tool in `bench/cdsfl_registry/tool_manifest.toml`
saying WHAT KIND OF ROUTE that tool takes to a verdict: `symbolic`, `numeric`,
`search`, `artefact`, `execute`, `reference` or `model`. It exists because
2 falsifiers can be different programs and still be the same evidence — if both
reduce to the same computation, agreement between them is not corroboration.
2 tools sharing a verifier function are never independent whatever their
declared classes say, and that override is enforced in code rather than left to
the manifest author.

### Secondary falsifier

A second, independent route attached to a claim alongside its primary
falsifier, selected by `bench/falsifier_pairing.py`. The rule, which is the
founder's: the primary is never displaced; a secondary is added only when a
candidate is INDEPENDENT of the primary by `independence class` rather than
merely different by name; and where no independent candidate is available,
installable from the curated list, or free, the claim runs on its primary alone
rather than acquiring a decorative second opinion. The outcome of the selection
is recorded as a reason code — `SELECTED`, `NO_CANDIDATES`,
`NO_INDEPENDENT_CANDIDATE`, `INDEPENDENT_CANDIDATE_IS_PAID` or
`INDEPENDENT_CANDIDATE_NOT_INSTALLED` — so a claim verified by a single route says
WHY rather than appearing under-verified.

### secondary_only

A manifest flag marking a tool that may corroborate a falsifier but may never be
the primary route to a verdict. Wolfram carries it, implementing the founder's
ruling of 2026-09-28 that no result may depend on a proprietary kernel. The flag is enforced by `bench/falsifier_pairing.py`, so the ruling
is executed rather than remembered.

### Host-side function calling

How a remote model seat uses a tool installed only on this
machine: the seat emits a tool call, the host evaluates it against the local
installation, and the host returns the result into the seat's context. Nothing is
installed remotely and no credential leaves the machine. It is how the Wolfram
kernel became reachable by all 6 seats rather than by the single seat running
locally.

### Falsifier

A self-contained Python snippet a model attaches to a critical finding, which
raises `AssertionError` or prints `FALSIFIED` **if and only if the claimed
defect is real**. It must import the real target module, so it exercises
repository code rather than a model-retyped copy. The runner then re-runs it
independently and the runner's result is the verdict — never the model's prose
claim. The independence is load-bearing rather than decorative: the smoke tests
of 3 June 2026 proved a model can attach a *correct* falsifier while making zero
tool calls of its own, so the independent re-run is the only trustworthy
decision point. Implemented in `bench/falsifier_verify.py`.

### Proof

A printed derivation offered as the reason a claim holds. It is the same kind of
artefact as a falsifier — a model-authored thing the harness re-runs — and it
differs in exactly one respect, which is **polarity**.

**A falsifier succeeds by failing. A proof succeeds by holding.** A falsifier
that raises has demonstrated the defect; a proof that raises has demonstrated
nothing. So the raw verdict convention, under which a run that does not fail
means the defect is absent, reads a correct proof as a refutation. That is why a
proof needs its own step rather than reuse of the falsifier path, and it is the
single substantive thing the definition settles.

Two things about the existing machinery are measured rather than assumed, both
by execution. **The re-verification already works on prose**: run against all 5
prose fixtures under `bench/tests/fixtures/stem/` it returns `CONFIRMED` on 5 of
5 pristine documents across structural engineering, statistics, metrology,
algorithms and numerical analysis, so the finding side is not missing a step on
prose in 5 fields. **What is missing is the input**: the specialist dispatch
reads a regex-scraped substring of a finding's description and never reads the
model's derivation, so the tools run against a fragment of the claim rather than
against the argument offered for it.

**What the definition therefore requires of a proof**, all of it following from
the code rather than added to it: it is re-run by the harness, not believed; its
polarity is declared, so a holding proof is recorded as a proof held and never
as a refutation; an empty proof is refused rather than scored zero, because a
model could otherwise print one harmless line and have its repair admitted; and
a crash escalates rather than deciding, since a failed measurement is not a
result. Written 2026-11-01 on the founder's ruling that the definition follows
from the code, is the assistant's to write and his to ratify, and needs no
panel.

### Save gate

The set of completeness checks `scripts/cdsfl_sv.py` runs BEFORE it writes or
commits anything, and which refuse the whole save rather than warning. There are
5: that the persistent-memory folder was written this session, that Open Brain is
reachable, that the 2 copies of the tracker agree byte for byte, that the memory
index is inside the loader's own limits, and that the recovery document is not
further behind than the save will leave it. Its postconditions are re-measured
AFTER the save and include `no credential tracked`, which scans every tracked
file for credential shapes — the reason a credential store belongs outside the
repository rather than inside it.

### Blocking gate

The rule that prevents a run from CLOSING while a critical finding is still open,
as distinct from the convergence gate, which decides whether the evidence has
settled. What is critical depends on whether the run names a scale.

**With a scale** (`domain_cut_enforced`, which every paid run has to switch on
since 29 December 2026) a finding is critical from the critical level of that
scale: High on CVSS v4.0, Grade 3 on CTCAE v6.0, 7 of 10 on the AIAG-VDA FMEA
scale, Category 2 of the GHS health hazards. The settings of a run may name the
field that its text serves (`severity_application`), and then the scale of that
field is in force. They have to where the subject has no scale of its own, as
physics has none: a run without a scale does not start. That is the form of the
formal model, `critical_d(f) ⇔ c_d(f) ≽_d θ_d`
(`bench/directives/universal/cdsfl_core_formal.md`), with the levels in
`bench/cdsfl_registry/domain_manifest.toml` and their reading in
`bench/ordinal_gate.py`. The reviewer states a level, its test works that level
out, and the harness plays the test; a severity that nobody has worked out counts
as stated and is marked. For the experiments 53, 50 and 51 all of this was fixed
beforehand in `bench/exp40_baseline/CRITICAL_DEFINITION_PREREG_2026-12-29.md`.

**Without a scale** a run judges by the older cut of 0.7
(`CRITICAL_SEVERITY_THRESHOLD`), as every run before that day did.

Promoting the appendix's own severity formula to this gate
is refused today for a measured reason rather than a cautious one: the
verification factor scores an unassessed claim at one half, so under the product
form every finding nobody attached a falsifier to would fall BELOW the cut, and a
model could clear the gate by omission.

### Authenticated envelope

The plain, non-secret header of an encrypted file — its format version, cipher
name, key-derivation parameters, salt and nonce — whose bytes are signed by the
same authenticated cipher that protects the contents, by being passed as
additional authenticated data. Without it those parameters are unprotected, and
anyone holding a stolen file can rewrite a memory-hard key-derivation function to
a cheap one and then attack the passphrase at the lower cost. With it, any edit
to the header makes the file fail to open. Used by `bench/credential_store.py`,
where a guard pins it by editing the `cipher` label specifically, because that
field does NOT feed the key derivation and so is the only edit the binding alone
can catch.

**Fold-back gate** — the check in the reference runner (`_apply_back_gate`) that decides whether a model's proposed fix may be overlaid onto the target artefact. A fix it refuses stays CLOSED in the registry and is never applied. Added to this glossary 2026-11-11, when B22's runway note needed to name it.

**Ver(verification)** — the verification factor of the per-finding severity formula in `docs/MATHEMATICAL_APPENDIX.md` section 7.7: `Ver(True) = 1.0`, `Ver(None) = 0.5`, `Ver(False) = 0.0`, so a computationally disproved finding scores 0 whatever its confidence. **It was written `V` until 2026-11-11 and was renamed on the founder's instruction**, because `bench/directives/universal/cdsfl_core_formal.md:417` uses `V(f)` for MATERIALITY — the consequence if the defect ships — so one letter named a consequence in one canonical document and an evidence weight in the other. The 2 meanings are the 2 halves the severity work of 2026-11-11 is separating, which is why the collision mattered rather than merely read badly. The guards and the mutation harness that parse the section 7.7 table follow the new spelling and deliberately do NOT accept the old one, so a revert to the colliding name goes red.

**Environment seam** — an environment variable a generator reads so that a test can redirect the generator's writes out of the live repository and into a scratch directory. Without one, a test that must run a producer to read its printed output also inherits that producer's unconditional file writes, so the measurement alters the tree it is measuring. Prepared for the morning-report and decisions generators on 2026-11-13 and P-passed at 12 checks of 12; named in this glossary 2026-11-14, when entry B175's decision needed to use the term in a document delivered to the founder.

**Guard board** — the set of guard files the commit hook runs as a nested pytest session before it will allow a commit. It is a SUBSET of the full suite and must never be described as the suite: measured 2026-11-04, the board covered 2,569 of 15,431 tests, which is why a board that is green says nothing about the 12,862 it did not run. Named in this glossary 2026-11-14 for the same reason as the entry above.
