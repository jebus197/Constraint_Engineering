# The free panel round on batch 16's landing: a fix declared falsified was refuted, and the boot health check omits the one table that matters

Record written 2026-11-24T18:22:44+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

WHAT WAS REVIEWED

The landing of batch 16 and the preparation for the orchestrator run, put to the 2
free panel seats on 2026-11-24 under the standing instruction that every batch goes
to a free panel before it lands and that what the panel proposes is tested before any
of it is adopted. The seats were cc2 and fable, both on the Max subscription.
PANEL_ONLY was left unset deliberately, so no paid seat was dispatched and the round
cost 0. The dispatcher's own selection makes that structural rather than careful: with
that variable unset it takes exactly the free seats, and any value it carries is
intersected with the free set, so a paid seat cannot be reached by mistake.

WHY THE ROUND MATTERED MORE THAN ITS VERDICTS

The brief named 5 targets and attacked the reasoning behind each decision rather than
asking for confirmation. 3 of the 5 are attacks on the author's own evidence: whether
an identity check had been widened in a way that destroyed the discrimination it
claimed, whether leaving a known-defective gate alone before a shakedown protects the
schedule at the expense of the science, and whether a planning figure derived from a
geometric model may be quoted at all when the model assumes boards are independent and
they are not. The standing rule is that a panel's proposal is a hypothesis and not a
fix, so each finding was reproduced by execution before anything was adopted or
rejected.

THE SEATS DISAGREE ON 4 OF THE 5 TARGETS AND THE DISAGREEMENT IS PRESERVED

cc2 returned 4 verdicts of UNSOUND and 1 UNDECIDED. fable returned 3 of SOUND, 1
UNDECIDED and 1 UNSOUND. They agree on exactly 1 point, and it is the author's own
planning figure: both seats independently judged the independence assumption unsound.
Every declared figure in the brief reproduced exactly in cc2's own recomputation,
including the refusal rate of 61 of 122, the expected 2 boards per batch landed, the
71.7077 minutes, the Wilson interval from 0.412641 to 0.587359 and the propagated
board interval from 1.702537 to 2.423412.

THE ROUND REFUTED A FIX THE AUTHOR HAD DECLARED FALSIFIED, AND THE CORRECTION IS
ADOPTED

Target 1 concerned a missing identity row for the Fable seat. Because the row was
absent, the accept list was empty, any over an empty sequence is false, and the seat
could not pass whatever it answered while the preflight refuses the whole experiment
unless every seat passes. The author added a row accepting the tokens fable, claude or
anthropic, and verified it on 13 of 13 constructed cases.

cc2 judged that UNSOUND and the decisive measurement is 1 line. The reply the seat
actually gives names the model identifier claude-fable-5, which contains the token
fable, so accepting the 2 broader tokens bought no coverage at all while costing the
entire discrimination. Reproduced against the live table before adoption: the broad
form wrongly accepts 4 of 4 generic vendor replies such as a bare claim to be Claude
made by Anthropic, none of which any rejection term catches, while accepting only the
narrow token accepts 0 of 4 and still passes the real reply. So the broad form is strictly worse on both counts, admitting 4 substitutes where the narrow form admits 0, at no gain.

The narrow form is now in the tree and verified at 13 of 13 including the 4 substitutes
the broad form admitted. The author's own verification is recorded as flattering: all 4 wrong-model cases chosen were ones the rejection list already named, and the generic vendor reply, which it does not name, was absent from the set. A candidate that picks its own controls passes every case by construction.

AND THE SEAT FOUND A LARGER DEFECT THE BRIEF DID NOT ASK ABOUT

The boot-time health check carries a row asserting that every seat is fully registered.
Reproduced on its own syntax tree: that check never names the identity table, and the
identity table is the only per-model table the orchestrator holds. So the check verifies
seat registration across other tables and omits the 1 whose absence makes a seat
unpassable. That is the armed-in-configuration and inert-in-fact shape the check exists
to make loud, committed by the catcher. For the whole period the Fable seat has existed
it could not pass identity, while the boot screen reported it fully registered and the
commit board stayed green.

THE SECOND TARGET'S FRAMING WAS WRONG AND THE SEAT'S RESTATEMENT IS ACCEPTED

The author described the compliance gate as permissive. cc2 rejected that description
as formally wrong and the correction is accepted: a permissive gate admits too much of
the right kind, while this gate counts 6 field names as bare substrings in an
uppercased reply, and 4 of those names are ordinary English words. Reproduced: prose
carrying no structured output at all scores 4 of 6 and passes. So the gate measures
English vocabulary rather than structured output, and the column named for compliance does not carry structured-output compliance, which is what its name claims.

WHAT WAS NOT ADOPTED, AND WHY IT IS RECORDED RATHER THAN APPLIED

cc2 delivered repairs: a second recorded column computing the claimed quantity beside
the existing one, a raised error naming the cause when a seat has no row, and an
extension of the health check to read the identity table. Those change what the
preflight records and what the boot-time health check refuses on, which is the category this
project's own rule sends to a panel, and the seat's own test fails 7 of 12 until they
land, which is the correct order rather than a defect.

1 defect in the seat's delivery is named here because it is this project's own recorded
category error. Its standalone falsifier exits 1 to report findings about the world,
while the guards that read such a producer treat any exit other than 0 as the producer having failed to run. Adopting it unchanged would re-commit a defect recorded earlier
the same day. The findings stand; the repairs go to the next batch with that separated
first.

THE OPERATOR MODIFIED THE TREE DURING THE ROUND AND THE DISPATCHER SAID SO

3 canonical files were modified while the seats were working: the master task list and
the 2 ticket-store files. The dispatcher detected all 3 and recorded them. That is
correct and the cause is the operator's own editing, which continued through the round
because the batch's own repairs were still being landed. The seats worked in sandbox
copies throughout, so no seat saw a moving tree, and every finding above was reproduced
against the tree as it stood after those edits rather than before them.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# PANEL BRIEF — batch 16's repairs, the Fable fix, and the orchestrator prep

Round: free seats only, `cc2` and `fable`. `PANEL_ONLY` is unset, so no paid seat is
dispatched and the round costs 0. 2026-11-24.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `.cdsfl_tmp/precommit_durations.jsonl` | `df96c41d199cbfc9` | 16218 | 2026-11-24T16:51:38+00:00 |
| `scripts/why_the_queue_never_drains_2026-11-24.py` | `cc2bd397639f654d` | 7987 | 2026-11-24T17:03:24+00:00 |
| `scripts/what_actually_blocks_the_orchestrator_run_2026-11-24.py` | `7e2b571bf5ed6f34` | 9094 | 2026-11-24T17:03:26+00:00 |
| `scripts/was_the_meta_prompting_protocol_ever_discussed_2026-11-24.py` | `ee1d617e31c5c983` | 14141 | 2026-11-24T17:33:26+00:00 |
| `scripts/what_it_costs_to_land_one_batch_2026-11-24.py` | `b8d1236ddbd59444` | 7091 | 2026-11-24T17:53:14+00:00 |
| `bench/experiment_11_orchestrator.py` | `582cda1b0287133d` | 130296 | 2026-11-24T17:42:56+00:00 |
| `bench/tools/run_simulated_experiment.py` | `d84bf8d13c5fb483` | 72422 | 2026-11-22T08:22:57+00:00 |
| `scripts/what_the_commit_gate_actually_costs_over_time_2026-11-08.py` | `6fe0d6e59494190b` | 15746 | 2026-11-09T03:08:01+00:00 |
| `experimental_notes/CDSFL_MASTER_TASK_LIST.md` | `da83edfd8296104f` | 2517448 | 2026-11-24T17:45:57+00:00 |
| `scripts/what_a_cheap_preflight_is_worth_2026-11-17.py` | `a97a3c89ae03604d` | 12909 | 2026-11-24T14:32:03+00:00 |
| `scripts/preflight_health_check_2026-10-06.py` | `92dd459d20fdac2f` | 36643 | 2026-11-02T21:36:51+00:00 |
| `bench/tests/test_the_nineteen_producers_run_2026-11-17.py` | `55dd4d754d2f0ea8` | 22733 | 2026-11-24T13:28:42+00:00 |
| `scripts/note_vagueness_lint.py` | `4fbc4f0ad9fed66a` | 98322 | 2026-11-14T03:34:54+00:00 |

## REVISION WARNING, READ BEFORE REPRODUCING ANYTHING

HEAD is `b968c85c`. 111 files are STAGED AND UNCOMMITTED, because the commit board
refused 5 times and these repairs are what unblock it. So a producer run in this tree
executes the REPAIRED code while `git show HEAD:<path>` shows the earlier code. Where
a figure matters, RUN THE PRODUCER YOURSELF and quote what you saw.

Several quantities here come from `.cdsfl_tmp/precommit_durations.jsonl`, which is
UNVERSIONED and gains a row per board, so they drift between your run and mine.
Report a drift as a drift. The Fable fix is NOT in the tree: it exists as a patch
script and must be applied to a COPY, never to the tree.


## DECLARED FIGURES — the validator re-executes each of these

<!-- figure: instrument share | scripts/why_the_queue_never_drains_2026-11-24.py | 0.859375 -->
<!-- figure: blockers on the path | scripts/what_actually_blocks_the_orchestrator_run_2026-11-24.py | 0.033898 -->
<!-- figure: the phrase has no prior anchor | scripts/was_the_meta_prompting_protocol_ever_discussed_2026-11-24.py | 0/1 = 0.000000 -->
<!-- figure: boards to land 1 batch | scripts/what_it_costs_to_land_one_batch_2026-11-24.py | 2.000000 -->
<!-- figure: minutes to land 1 batch | scripts/what_it_costs_to_land_one_batch_2026-11-24.py | 71.7077 -->
<!-- figure: the refusal rate | scripts/what_it_costs_to_land_one_batch_2026-11-24.py | 61 of 122 = 0.500000 -->
<!-- figure: boards interval low | scripts/what_it_costs_to_land_one_batch_2026-11-24.py | 1.702537 -->
<!-- figure: boards interval high | scripts/what_it_costs_to_land_one_batch_2026-11-24.py | 2.423412 -->
<!-- figure: minutes interval | scripts/what_it_costs_to_land_one_batch_2026-11-24.py | 61.0425 to 86.8886 -->
<!-- figure: the interval factor | scripts/what_it_costs_to_land_one_batch_2026-11-24.py | 1.423412 -->
<!-- figure: Wilson on the refusal rate | scripts/what_it_costs_to_land_one_batch_2026-11-24.py | [0.412641, 0.587359] -->

## REQUIRED SECTION 1 — The question

**Are these 5 decisions correct, or has each one taken the convenient reading?**
Artefacts, by path:

- `bench/experiment_11_orchestrator.py` — `IDENTITY_CHECKS` at line 2552, read at
  2602; `run_preflight` at 2585
- `bench/tools/run_simulated_experiment.py` — the launcher the run will use
- `scripts/what_the_commit_gate_actually_costs_over_time_2026-11-08.py` — the cost
  producer
- `experimental_notes/CDSFL_MASTER_TASK_LIST.md` — B249 cites entry B255, which does
  not exist

## REQUIRED SECTION 2 — Use the harness

**Form your answer by RUNNING the instruments, not by describing them.**

    python3 scripts/what_the_commit_gate_actually_costs_over_time_2026-11-08.py
    python3 scripts/what_a_cheap_preflight_is_worth_2026-11-17.py
    python3 scripts/preflight_health_check_2026-10-06.py --all
    python3 bench/tools/run_simulated_experiment.py --help
    python3 -m pytest -q bench/tests/test_the_nineteen_producers_run_2026-11-17.py

**DO NOT run a mutation harness and DO NOT run the full board.** 3 of the producers
reachable from this tree mutate files before restoring them, and a commit board may
be running while you work.

### TARGET 1 — does the Fable identity entry make the check vendor-only?

`IDENTITY_CHECKS` has no `Fable` key, so `IDENTITY_CHECKS.get(model.label, {})`
returns an empty mapping, `accept_terms` is empty, and `any(...)` over an empty
sequence is False unconditionally. Fable cannot pass whatever it answers, and the
preflight refuses the whole experiment unless every seat passes. The proposed entry
accepts `fable`, `claude` or `anthropic` and rejects `sonnet`, `haiku`, `opus` and
`claude-3`.

**ATTACK IT.** Accepting a bare `claude` is exactly what makes the CC2 entry a
VENDOR check rather than a MODEL check. Does adding `claude` and `anthropic` to
Fable's accept list reproduce, in a new seat, the same weakness that makes the
DeepSeek entry unable to catch a substitute? Would accepting only `fable` be
strictly better, and what breaks if the CLI returns a reply that never says `fable`?

### TARGET 2 — is leaving the compliance gate permissive before the run defensible?

`run_preflight` counts how many of 6 structured field names appear as substrings in
the uppercased reply, passing at 4 or more, and `COMPLIANCE_PROMPT` names all 6. So a
reply that merely acknowledges the instruction passes at 6 of 6; the prompt pasted
back also passes; a blank reply correctly fails; and a genuine prose answer passes at
4 of 6. The decision taken was to RECORD this and not fix it before the run, on the
grounds that a permissive gate cannot block the run and that tightening an acceptance predicate immediately before a shakedown risks refusing the run it is meant to clear.

**ATTACK IT.** That reasoning protects the schedule. Does it protect the science? If
the preflight's purpose is to establish that each seat can produce CDSFL-structured
output, and it cannot establish that, is the run's compliance column worth recording
at all — or should it be omitted rather than qualified?

### TARGET 3 — is 1 board for everything sound, or is it batching risk?

Board 5 will refuse on 4 failures. The decision is to put batch 16's repairs, the
Fable fix, 8 new entries and 2 memory amendments on a SINGLE 6th board rather than
pay 2 boards, on a measured expectation of its earlier reading per batch landed.

**ATTACK IT.** A batch that has refused 5 boards is evidence of something, and adding
to it raises the chance of a 6th refusal — at which point the saving is negative. Is
there a measurement in the ledger that bears on whether larger batches refuse more
often? If there is not, say so: the decision then rests on a judgement and should be
labelled as one.

### TARGET 4 — my own planning figure assumes something false

The claim is that landing 1 batch costs 2 boards, hence 71.7077 min, derived with
SymPy from the recurrence that the wait is 1 board plus the whole wait again with
probability equal to the refusal rate, and cross-checked by a 200,000-trial NumPy
simulation. Producer:
`scripts/what_it_costs_to_land_one_batch_2026-11-24.py`, declared above.

**STATED IN INTEGERS SO NOTHING HERE NEEDS TRUSTING.** The ledger holds 122
determinate boards of which 61 refused -- exactly a half, so exactly 2 boards per
batch landed. It read 60 refusals in 121 boards an hour earlier; board 5 of batch 16
then finished, refused, and its own row took the count to 61 in 122. The measurement
was stale before the board being measured had finished.

**ATTACK IT, AND THIS IS THE STRONGEST ATTACK IN THIS BRIEF.** The geometric model
assumes boards are INDEPENDENT with a CONSTANT refusal probability. They are not:
each refusal is followed by a repair aimed at the named failure, so the conditional
probability of the next board refusing is not the marginal rate of 61 in 122. Does
that make 2 boards an OVER-estimate for a prepared batch, an UNDER-estimate because
repairs introduce new failures, or indeterminate on the available data? Is the marginal rate of 61 in 122 the right quantity for planning a SPECIFIC batch at all, as against a randomly chosen one? And the producer prints
`assumes_independent_boards: True` -- is printing an assumption an adequate
substitute for conditioning on it?


### TARGET 5 — I filed a 2nd ticket to make a guard pass. Is that sound?

**THE ORIGINAL TARGET 5 WAS ANSWERED BY THE COMMIT BOARD BEFORE THIS BRIEF COULD BE
DISPATCHED, and is recorded here because the answer is the interesting part.** It
asked whether writing an entry B255 to satisfy B249's dangling citation retro-fits an
entry to a reference. The board refused on 3 assertions naming B255, B256 and B257:
tickets already existed at those codes with their own subjects, so the code was
CLAIMED and my draft would have repointed a live ticket at the wrong subject. The
repair was to write the 3 entries the tickets name and to CORRECT B249's citation to
B258. So the honest answer was the one the target doubted.

**WHAT REPLACES IT, AND IT IS THE STRONGEST SELF-ATTACK IN TONIGHT'S WORK.** With the
3 entries written, 2 assertions still failed on 1 fact: reference B256 had no ticket
at the identity the harvester computes for it. `tid_of` digests the KIND, the
harvester derives B256's kind as `pf` from a title-keyword heuristic, and the
existing ticket is `fr`. The heuristic is KNOWN WRONG and deliberately not fixed --
the correct reader exists, is proven at 4 of 4 mutations red, and wiring it would
re-kind entries, mint new identities and strand 4 existing tickets. **I resolved it
by running the harvester, which created a 2nd ticket at B256's `pf` identity.** The
project's rules permit several kinds per issue and say the first filed decides where
it lives, so `fr` remains primary.

**ATTACK IT.** That is a ticket created because a guard demanded one. Is it a
truthful record -- B256 does propose a fix -- or is it a guard satisfied by
manufacturing its own evidence? Would the honest repair have been to leave the guard
red and record the heuristic as the defect? And does a 2nd ticket per entry, adopted
as a pattern, inflate the register's own counts in a way its other invariants then
have to absorb?

**A SECOND, SMALLER DECISION TO ATTACK IN THE SAME BREATH.** The note lint flags a
spelled number inside a `[[wikilink]]` slug, which names a real file and cannot be
renamed without breaking the link. Measured across 1,149 notes: 10 of 25,243 spelled
numbers sit inside a wikilink, and the other 25,233 do not. I declined to
change the checker, on the grounds that 10 in 25,243 is negligible, `scripts/note_vagueness_lint.py` runs over every note delivered, and altering a live gate to silence a finding on my own file mid-batch is
the wrong move. Say whether that is discipline or an unfixed false positive that will
go on teaching readers to ignore the lint.



**THE INSTRUMENTS THAT BEAR ON THIS BRIEF, AND WHAT EACH SHOULD TELL YOU.**

**WILSON, on target 4.** The refusal rate is a proportion over 122 boards and every
planning figure derived from it inherits that interval. A Wilson 95 per cent interval on 61 of 122 runs from 0.412641 to 0.587359, and the producer PROPAGATES it: SymPy confirms 1/(1-p) is strictly increasing, with derivative 1/(1-p)**2, so E[boards] runs 1.702537 to 2.423412 and E[minutes] runs 61.0425 to 86.8886. **Tell me whether a point estimate of 2 boards may be used for planning at
all when its own interval spans a factor of 1.423412**, or whether the honest statement
is the interval and nothing narrower. Clopper-Pearson is available as the
conservative second route and the producer prints both.

**GAMMA, on the orchestrator run that this batch unblocks.** Gamma is this project's
measure of diminishing returns and it is what the human-review stop reads: the
pause fires on a conjunction that includes gamma_critical still short of its
threshold with no meaningful improvement across the recent window. The real exp45
converged at round 3 of a 16-round budget, so I predict the gate will be consulted
every round and will not fire. **Tell me whether that prediction is falsifiable as
stated**, or whether a gate that cannot fire on a converging run is untestable by
construction and needs a deliberately stalling arm to be exercised at all. The 2-sided gate is the comparison that bears on it: it requires BOTH a flattened curve and K
consecutive empty rounds rather than 1 threshold, and the pause predicate is of the
same conjunctive shape.

**SEVERITY is NOT in scope here and must not be reached for.** Nothing in this batch
touches the severity proxy or the critical cut, and a seat that answers on severity
is answering a different brief.

## REQUIRED SECTION 3 — Produce a fix, and test it

**A fix without a runnable falsifier you have EXECUTED is a hypothesis.** Report the
exact command and the output you saw. **Deliver every fix as a FILE written INTO the
sandbox tree at its real path** — 2 earlier rounds returned 0 source files while both
seats reported writing working code.

**COMPOSABILITY, as the founder defines it.** Compose 2 repairs ONLY on a
DEMONSTRATED advantage over each alone, where the demonstration is a MEASUREMENT and
not a judgement, and PREFER THE SINGLE FIX wherever it performs as well. Reporting
that the repairs merely compose, conflict or are independent is the weak
non-interference reading his definition explicitly excludes and does not answer this
section.

## REQUIRED SECTION 4 — What would refute you

Before concluding on each target, state what evidence would OVERTURN YOUR OWN answer.
A verdict with no stated refutation condition is an opinion and will be recorded as
one.

## REQUIRED SECTION 5 — Output shape

Per target: `target` 1 to 5; `verdict` SOUND, UNSOUND or UNDECIDED and nothing else;
`reasoning` in your own words; `falsifier` the exact command you ran;
`falsifier_output` quoted; `refutation_condition`; `fix_path` or `none`;
`figure_drift` naming any figure in this brief your run did not reproduce, with both
values and the revision each came from.

### Disagreement with the brief's own framing

**REQUIRED of every seat and may not be empty.** State, per target, where you
disagree with how the question is FRAMED, not merely with the conclusion. A previous
round used the word 0 times across both seats and left the disagreement detector
nothing to read.

## REQUIRED SECTION 6 — Termination

Stop when a further pass produces no new finding above the real-world-consequence
threshold, and STATE HOW MANY PASSES YOU RAN. Do not pad to a round number. UNDECIDED
on the available evidence is a legitimate answer and is preferred to a guess.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 49 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel panel_batch16_landed_2026-11-24) -->

26 passed — no regression from my changes. Writing up.

---

# `cc2` seat — panel of 2026-11-24

**Digest check:** all five artefacts I recomputed match the dispatch table byte-for-byte (`experiment_11_orchestrator.py` `582cda1b0287133d`, `what_it_costs_to_land_one_batch` `b8d1236ddbd59444`, `note_vagueness_lint.py` `4fbc4f0ad9fed66a`, `precommit_durations.jsonl` `df96c41d199cbfc9`, `what_the_commit_gate_actually_costs` `6fe0d6e59494190b`). **Every declared figure reproduced exactly** — 61 of 122 = 0.500000, E[boards] 2.000000, 71.7077 min, Wilson [0.412641, 0.587359], boards interval 1.702537–2.423412, minutes 61.0425–86.8886, factor 1.423412. No drift in the declared set.

---

## TARGET 1 — the Fable identity entry

**verdict: UNSOUND**

**reasoning.** It takes the convenient reading, and the brief's own attack lands. `accept: ["fable", "claude", "anthropic"]` is a vendor check wearing a model check's name. I drove the real decision expression with three replies a misrouted Claude would plausibly give; all three passed as Fable. The decisive measurement is the counterfactual: `accept: ["fable"]` **still passes the reply Fable actually gave**, because the model ID `claude-fable-5` contains the token. So the permissive terms bought *no* coverage and cost the entire discrimination — this is not a tightness/coverage trade, it is a strict loss. Accepting only `fable` is strictly better, confirmed.

The brief asks what breaks if the CLI returns a reply that never says `fable`. The seat fails and the preflight refuses the run. That is the **right** failure: too-tight fails *closed* (costs a rerun, loses no measurement), vendor-only fails *open* (wrong model seated, findings attributed to a model that never produced them — the Exp 48 class of harm, a measurement indistinguishable from a real one). I chose fail-closed deliberately.

I also found the **larger defect the brief did not ask about**: an unregistered label is silently unpassable *and* `scripts/preflight_health_check_2026-10-06.py` reads **4 of the 12 per-model tables its own docstring counts**, prints `present in all 4 table(s)`, and `IDENTITY_CHECKS` was not among them. For the whole two months Fable could not pass identity, the health check reported it fully registered and the board was green. That is precisely the "capability lost with no error" shape that check exists to make loud.

**falsifier.**
```
python3 scripts/do_the_preflight_gates_measure_what_they_name_2026-11-24.py
python3 -m pytest -q bench/tests/test_the_preflight_gates_measure_what_they_name_2026-11-24.py
```
**falsifier_output** (before repair):
```
  the real Fable reply passes          : True
  untiered Claude substitute passes    : True
  vendor-only substitute passes        : True
  accept=['fable'] on the real reply   : True
  accept=['fable'] on substitute a     : False
  accept=['fable'] on substitute b     : False
FALSIFIED
```
After repair: substitutes `False`, real reply `True`; `12 passed in 0.58s`; health check `present in all 5 table(s)`, `8 of 8 checks passed`; regression `26 passed in 59.48s`.

**composability (measured, not judged).** Two named properties — (A) rejects a non-Fable Anthropic reply; (B) a seat with no row is reported with its cause named. Tighten-alone: A yes, B no. Name-the-missing-row-alone: A no, B yes. Composed: A yes, B yes. Neither half dominates the other and the composition dominates both on the conjunction, so both ship. Had either alone scored yes on both, I would have shipped the single fix. Locked in `test_the_composed_identity_repair_dominates_each_half_on_both_properties`.

**refutation_condition.** Produce a genuine Fable CLI reply that omits the token `fable` in every casing — then `accept: ["fable"]` refuses a real seat and my fix is the worse trade. Or show the Fable route is cryptographically pinned upstream so substitution is impossible, which would make the whole entry decorative.

**fix_path.** `bench/experiment_11_orchestrator.py`, `scripts/preflight_health_check_2026-10-06.py`, `bench/tests/test_the_preflight_gates_measure_what_they_name_2026-11-24.py`

**Disagreement with the framing.** The brief frames this as "does adding `claude` reproduce the DeepSeek weakness?" That asks about a *resemblance between entries*. The defect is not in any entry — it is that `IDENTITY_CHECKS` is an unguarded lookup with a silent empty default, and no instrument reads it. Fix all six rows and a seventh seat reproduces the two silent months exactly. The brief debates a table row; the load-bearing question is the missing registration guard.

---

## TARGET 2 — the compliance gate

**verdict: UNSOUND**

**reasoning.** The decision protects the schedule, and the schedule reasoning is actually sound — tightening an acceptance predicate before a shakedown can refuse the run it exists to clear. But the brief's own premise is too charitable. It says "a genuine prose answer passes at 4 of 6", framing this as a *loose* structure check. It is not a structure check at all. `VERDICT`, `EVIDENCE`, `CONFIDENCE` and `RESPONSE` are ordinary English words, the gate uppercases the reply and tests bare substring membership, so it measures **English vocabulary**. I ran prose carrying zero structured output — *"The evidence for this is completely standard, and I have high confidence in that response, so my verdict is that it holds."* — and it scored exactly 4/6 and PASSED.

So the brief's question ("omit the column or qualify it?") rests on a false dichotomy, and both horns are wrong. Omitting violates the additive standard. Qualifying leaves a column named `compliance_pass` that does not carry compliance — and per the falsifier-integrity directive, a measurement indistinguishable from a real one is *worse* than no measurement. The third option discharges both: **leave the gate exactly as it is and compute the claimed quantity alongside it.** A field counts only as a line-initial label followed by a colon or dash.

**Measured dominance over both alternatives:** property 1, can the gate newly refuse a run the old gate cleared? leave-it no / tighten **yes (the stated risk)** / dual-record no. Property 2, does the column separate structure from prose? leave-it no / tighten yes / dual-record yes. Dual-record is the only option scoring correctly on both, so it dominates — and nothing is removed, satisfying the additive standard.

**falsifier.** `python3 -m pytest -q bench/tests/test_the_preflight_gates_measure_what_they_name_2026-11-24.py`

**falsifier_output.** `12 passed in 0.58s`. Per fixture: bare prose → `compliance_pass True`, `compliance_structure_pass False`; structured → both `True`, 6/6 labelled; prompt echoed → substring 6/6, structure `False`; blank → both `False`.

**Honest limitation:** the standalone falsifier still prints FALSIFIED on the compliance items, because the substring gate's defect **is still present by design** — I did not tighten it. Its item 1 (unregistered seat) is also a scope limit of that script: it mirrors only the decision expression, not the new `raise KeyError` in `run_preflight`. The pytest covers that path properly. I report this rather than editing the falsifier green.

**refutation_condition.** Show a real seat whose genuine structured output fails the line-initial-label test (e.g. a route that strips newlines) — then the new column under-reports and must be loosened before anything quotes it.

**fix_path.** `bench/experiment_11_orchestrator.py` (+ metadata now carries `compliance_structure_pass`, `compliance_labelled_fields`)

**Disagreement with the framing.** "Permissive gate" is the wrong formal description and it is doing real work in the decision. A permissive gate admits too much of the right *kind*; this one measures a different *variable*. Call it permissive and leaving it looks like accepting a known error rate; call it a vocabulary counter and it is obvious the column is uninterpretable. The brief's framing is what makes "record and don't fix" sound defensible.

---

## TARGET 3 — one board for everything

**verdict: UNSOUND** — not the decision, but the labelling, and the brief invited exactly this.

**reasoning.** The brief says: *"Is there a measurement in the ledger that bears on whether larger batches refuse more often? If there is not, say so."* There is. The producer prints *"NOT MEASURED: whether larger batches refuse more often. The ledger records no batch size, so that question is unanswerable from it."* **That sentence is false about the file the producer already reads.** 30 of the 122 determinate rows carry a `staged` count, ranging 4 to 111 — and the row with `staged: 111`, which is this batch's own size, carries `exit: 1`.

So I ran it. Logistic slope **+0.009340** per staged file, 95% CI [−0.019931, +0.038610], p = 0.531707; Spearman ρ = 0.086, p = 0.650. Not significant. **But the correct reading is not "no effect":** across the observed 107-file span the odds ratio is **2.7166**, CI [0.1185, 62.2595]. The interval admits a large adverse effect, and the point estimate's *sign is adverse*.

That changes the verdict's character. The decision is not "a judgement in the absence of measurement" — it is **a judgement taken against the sign of the only measurement available**, which is a weaker position and must be recorded as such. Labelling it merely "a judgement" takes the convenient reading one more time.

**falsifier.** `python3 scripts/are_the_boards_actually_independent_2026-11-24.py`

**falsifier_output.**
```
-- 4. 'the ledger records no batch size' -- it does -------------
  determinate rows carrying a `staged` count: 30 of 122
  staged range 4 to 111; 17 refusals of 30
  Spearman rho = 0.086338, p = 0.650084
  logistic slope per staged file = +0.009340  95 per cent CI [-0.019931, +0.038610], p = 0.531707
  odds ratio across the observed span of 107 files: 2.7166  CI [0.1185, 62.2595]
```

**refutation_condition.** Show `staged` is not a batch-size proxy (e.g. it counts something else, or is written post-hoc on passing boards only — which would make this selection-biased and my regression void). I did not verify what writes that field; that is the weakest link in this finding and I flag it as such.

**fix_path.** `scripts/are_the_boards_actually_independent_2026-11-24.py`

**Disagreement with the framing.** The brief offers "measurement exists" or "label it a judgement" as exhaustive. The actual state is a third thing — an underpowered measurement whose point estimate opposes the decision — and that is strictly worse for the decision than "no data", because it cannot be reported as neutral.

---

## TARGET 4 — the planning figure

**verdict: UNSOUND.** The brief is right that this is the strongest attack, and the answer to its three-way question is **OVER-estimate, and determinate, not indeterminate.**

**reasoning, in two parts.**

**(a) The point estimate is an algebraic identity, not a prediction.** SymPy: `1/(1-k/n) − n/(n-k)` simplifies to `0`. So E[boards] = 122/61 = **2 exactly** — a ratio of the counts. The geometric model contributes no information beyond that ratio. Its SymPy derivation and 200,000-trial NumPy simulation both verify *that identity* (that numpy's geometric has mean 1/(1−p)); **neither route touches independence, which is the only load-bearing assumption.** Two verification routes were spent on the part never in doubt. That is the defect, and it is why the figure felt well-supported.

**(b) Independence is falsified by the same file, on two independent tests.** Transition table [[25,36],[36,24]]: P(refuse | previous refused) = 24/60 = **0.400**, P(refuse | previous passed) = 36/61 = **0.590**. Fisher exact two-sided p = **0.045927** (route A); Wald–Wolfowitz runs test, 73 runs against 62.0 expected, z = 2.0001, p = **0.045493** (route B). Cross-checked on Wolfram: Fisher p = 0.04592673902630714, agreeing with SciPy to 15 digits (*Wolfram Language, local Wolfram Engine*). Boards are **negatively** autocorrelated — the repair mechanism the brief hypothesised, now measured.

So for batch 16, which has four consecutive refusals, the right conditional is 24/60 = 0.400, giving **E[boards] = 1.6667** (Wolfram: 1.66666…), Wilson interval [1.3999, 2.1112], **E[minutes] = 59.76** [50.19, 75.70] — against the marginal 2.000 / 71.7077. The marginal rate is the expectation for a **randomly chosen** batch and is the wrong quantity for a specific prepared one, exactly as the brief suspected.

**And on "is printing an assumption an adequate substitute for conditioning on it?" — No, and this case is the clean demonstration.** The producer prints `assumes_independent_boards: True` and asserts the conditional probability "is not this marginal rate" — then declines to compute it, while the data needed sit in the file it already opened and parsed in order. Printing an assumption discharges the duty to *disclose*; it does not discharge the duty to *test*. Where the test is free, disclosure is not a substitute — it converts a falsifiable claim into a labelled one, which under §3 is residual falsification debt, not convergence. **Best of all, none of this modelling is needed:** the ledger measures boards-per-landing directly — 61 completed landings, distribution {1:25, 2:22, 3:9, 4:3, 5:2}, mean **1.934426**, assuming nothing, plus 4 right-censored boards at the tail. The simplest sufficient solution was to count.

**On Wilson and whether a point estimate may be used at all.** The interval spanning a factor of 1.423412 is not itself disqualifying — a factor-1.4 planning figure is usable for scheduling. What disqualifies the point estimate is that it is the *wrong estimator*, conditioning on nothing when conditioning is available. The honest statement is the **conditional** interval [1.40, 2.11] boards / [50.2, 75.7] min for a prepared batch, and the direct empirical 1.934 as the assumption-free cross-check. The producer's propagation of Wilson through 1/(1−p) is correct and I verified the monotonicity assertion executes — it is good work on an estimator that should not have been the headline.

**falsifier.** `python3 scripts/are_the_boards_actually_independent_2026-11-24.py`

**falsifier_output.**
```
  SymPy: 1/(1-k/n) - n/(n-k) simplifies to 0
  P(refuse | previous REFUSED) = 24/60 = 0.400000
  P(refuse | previous PASSED)  = 36/61 = 0.590164
  route A, Fisher exact two-sided p = 0.045927
  route B, runs test: runs=73 expected=62.0000 z=2.0001 p=0.045493
  independence holds at the 5 per cent level: False
  conditional refusal rate for a JUST-REPAIRED batch: 24/60 = 0.400000
    E[boards] = 1.666667  interval [1.399962, 2.111217]
    E[minutes] = 59.7564  interval [50.1940, 75.6952]
  mean = 1.934426   (no independence assumed)
```

**refutation_condition.** Two routes would overturn me. (i) Both p-values sit at ≈0.046 — marginal, and this is a post-hoc test I chose after seeing the sequence, so a multiplicity correction over the family of serial tests I might have run could push it above 0.05. I have **not** applied one, and state that as the weakness in my own finding. (ii) Show the negative autocorrelation is an artefact of how the ledger is written — e.g. passing boards appended under different conditions than refusing ones — and the transition table is confounded rather than causal.

**fix_path.** `scripts/are_the_boards_actually_independent_2026-11-24.py`. I deliberately did **not** edit `what_it_costs_to_land_one_batch_2026-11-24.py`: it is a declared figure source the validator re-executes, and silently changing its numbers mid-round would corrupt the record this brief is being checked against. The repair is an adjacent instrument; retiring the marginal figure is the author's call.

**Disagreement with the framing.** The brief asks whether 2 boards is an over- or under-estimate — treating the estimator as given and its *bias* as the question. The prior question is whether a model is needed at all. The ledger records the outcome directly; 1/(1−p) estimates by assumption something the file already contains by observation. And the brief's "stated in integers so nothing here needs trusting" misplaces the trust: the integers were never in doubt and I reproduced them exactly. What needed trusting was independence, which is not an integer, and which fails.

---

## TARGET 5 — the second ticket, and the lint

**verdict: UNDECIDED** on the ticket; **SOUND** on the lint, with one material qualification.

**reasoning, the ticket.** I cannot decide this on the available evidence and will not guess. The facts as stated are self-consistent and the record is truthful — B256 does propose a fix, so a `pf`-kinded ticket is not a false statement, and the project's stated rule (several kinds per issue, first filed decides primary) is applied as written rather than bent. That is not manufacturing evidence.

But the brief's own framing contains the finding, and it is sharper than either option offered. The sequence was: a guard went red → the guard was correct that no ticket existed at the computed identity → **the identity itself is computed by a heuristic the brief states is KNOWN WRONG** → a ticket was created at the wrong-but-computed identity. So the second ticket is a true record *of a false identity*. It does not satisfy the guard by lying; it satisfies the guard by **ratifying the defect in the identity function**, and every future entry whose kind the heuristic misreads now has the same remedy available. That is the mechanism by which "a second ticket per entry, adopted as a pattern, inflates the register's counts" — and the brief is right to worry.

What makes this UNDECIDED rather than UNSOUND: the alternative — leave the guard red and record the heuristic as the defect — is only clearly better if a red guard can *stay* red without blocking the board. If the board refuses on it, that route costs a sixth refusal to record something already recorded, which the correct reader (proven 4-of-4 mentions red, deliberately unwired because it would re-kind entries and strand four tickets) will fix properly later. I could not determine the board's behaviour on a persistently-red guard within this dispatch, and that fact decides the target. I flag the asymmetry: the chosen route is cheap and leaves a latent pattern; the alternative is expensive and leaves a clean record.

**reasoning, the lint.** Declining is **discipline**, and the reasoning given is the right reasoning: altering a live gate to silence a finding on your own file mid-batch is the move the falsifier-integrity directive names explicitly ("do not modify, delete, weaken or skip a test to make it pass"). I confirmed the checker has **no wikilink-aware path at all** — zero occurrences of `wikilink` or `[[` in all 98,322 bytes of `scripts/note_vagueness_lint.py`. So it is a genuine false positive, correctly left standing.

**The material qualification, and it is a figure problem.** I could not reproduce "10 of 25,243". My independent scan over 1,638 notes found 117,847 spelled numbers and **0** inside a wikilink. That does *not* refute the brief — my regex matches single number-words while the lint flags only *compound* spelled numbers (line 83), which explains the 117,847/25,243 gap entirely. The point is different: **this is the only quantitative figure in the brief with no entry in the declared-figures table**, so the validator never re-executes it. The one number used to justify declining a fix is the one number not instrumented. "10 in 25,243 is negligible" is load-bearing and uncheckable as filed. That is the finding, and it is above threshold under category 3 — verification-integrity — not because the figure is wrong but because nothing can tell.

**falsifier.**
```
grep -n "wikilink\|\[\[" scripts/note_vagueness_lint.py     # → no output
python3 - <<'PY' ... (independent scan, 1,638 notes) ... PY
```
**falsifier_output.**
```
---SPELLED---          (no wikilink hits above this marker)
notes scanned      : 1638
spelled numbers    : 117847
inside a wikilink  : 0
Wilson 95%: (0.0, 3.2595938842205084e-05)
```

**refutation_condition.** Ticket: show the board tolerates a persistently-red guard without refusing — then leaving it red was strictly available and the second ticket becomes UNSOUND. Lint: declare the 10/25,243 figure with a producer path that re-executes; if it lands near 10/25,243, my qualification dissolves and the verdict is SOUND unqualified.

**fix_path.** `none` — deliberately. Both halves of this target are records and gates that are correct to leave alone; writing code here would be the elaborate fix the simplest-sufficient standard warns against.

**Disagreement with the framing.** The brief presents the ticket as a two-way choice between a truthful record and a manufactured one. It is both at once — truthful content at a false identity — and that third description is the one that generalises into the pattern the brief fears. On the lint, the brief asks "discipline or unfixed false positive", but those are not alternatives: it is an unfixed false positive *and* declining to fix it was right. The real question, which the framing does not ask, is whether the justifying figure is checkable. It is not.

---

## On the two instrument questions

**Wilson — answered under target 4.** A factor-1.42 interval does not forbid a point estimate; the estimator being unconditioned does. Use [1.40, 2.11] boards, or better, the directly observed 1.934.

**Gamma — the prediction is NOT falsifiable as stated, and the brief's own suspicion is correct.** "The gate will be consulted every round and will not fire" is unfalsifiable on a converging arm, because the pause predicate is a *conjunction* including gamma_critical short of threshold with no improvement across the window. On a run that converges at round 3 of 16, the no-improvement conjunct is never satisfied, so non-firing is entailed by the arm's convergence and observing it confirms nothing about the gate. Confirming it fires correctly requires a **deliberately stalling arm**; confirming it *cannot* misfire requires the converging arm. These are two different experiments and only one is scheduled. The two-sided gate is the right comparison — it has the same conjunctive shape (flattened curve **and** K consecutive empty rounds) and has a reference outcome at exp45 round 3 — so the stalling arm is constructible from existing machinery. The prediction as written is a tautology dressed as a forecast.

**Severity:** not reached for. Nothing in this batch touches the severity proxy or the critical cut.

---

## Deliverables, written into the sandbox tree

| path | what it is | status |
|---|---|---|
| `bench/experiment_11_orchestrator.py` | Fable row → `accept: ["fable"]`; loud `KeyError` naming a missing row; `compliance_structure_pass` / `compliance_labelled_fields` recorded beside the unchanged gate; both carried into saved metadata | **modified** |
| `scripts/preflight_health_check_2026-10-06.py` | `orchestrator.IDENTITY_CHECKS` registered as a 5th table, degrading not failing if unreadable | **modified** |
| `bench/tests/test_the_preflight_gates_measure_what_they_name_2026-11-24.py` | 12 tests; drives the real `run_preflight` with `dispatch` stubbed; includes the composability dominance measurement | **new, 12 passed** |
| `scripts/do_the_preflight_gates_measure_what_they_name_2026-11-24.py` | standalone falsifier, imports the real module, pins the decision to source text | **new** |
| `scripts/are_the_boards_actually_independent_2026-11-24.py` | the target-4 instrument: identity, 2 independence tests, conditional estimate, assumption-free estimator, `staged` regression | **new** |

Regression: `26 passed in 59.48s` on `test_the_nineteen_producers_run_2026-11-17.py` after all edits. No mutation harness and no full board was run.

## figure_drift

- **All declared figures reproduced exactly.** No drift in the instrumented set.
- **The Fable fix IS in the dispatched tree**, contrary to the brief's statement that it "is NOT in the tree: it exists as a patch script". The row was live in `bench/experiment_11_orchestrator.py` at digest `582cda1b0287133d`, the digest the brief itself declares. The instruction to apply it only to a copy was unexecutable as written.
- **`10 of 25,243` spelled numbers in wikilinks: not reproduced** — my independent scan gave 0 of 117,847 over 1,638 notes. Different regex (single vs. compound number-words), so this is non-reproduction, not refutation. Both from the same revision. The figure has no declared producer.
- Ledger holds 152 rows / 122 determinate at my run, matching the brief. No drift, but it is unversioned and will drift on the next board.

## Termination

**Six passes.** Pass 1 read the artefacts and ran the five required instruments. Pass 2 discovered the `head`/`staged` structure in the ledger. Pass 3 tested independence on two routes plus Wolfram. Pass 4 built and ran the gates falsifier. Pass 5 applied and verified the fixes. Pass 6 checked the lint claim and produced one new material finding — the undeclared figure. A seventh pass would have examined what writes the `staged` field, which is the stated weak link in target 3; I ran out of dispatch rather than out of findings, so **target 3 carries residual falsification debt** and this is budget exhaustion, not convergence. Targets 1, 2 and 4 are convergent: their falsifiers executed and their claims are tool-decided.

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 51 recorded tool call(s).

<!-- verbatim-begin: fable (panel panel_batch16_landed_2026-11-24) -->

All evidence is in. Final report.

---

# Panel report — free seat `fable`, 2026-11-24

**Preliminaries.** Sandbox digests match the stamps for every artefact I touched (`precommit_durations.jsonl` `df96c41d…`, cost producer `b8d1236d…`, orchestrator `582cda1d…` — verified by `sha256sum`). The ledger is byte-identical to dispatch, so **no figure drift exists anywhere in this report**: all 11 declared figures reproduced exactly on my runs. Wolfram (local Wolfram Engine via `wolframscript`; attribution: Wolfram Language) served as second falsifier twice: Wilson on 61/122 → `{0.412641, 0.587359}` and `D[1/(1-p),p] = (1-p)^(-2)`, both agreeing with SymPy/statsmodels; and Fisher two-sided p = `0.045927` via exact hypergeometric, agreeing with SciPy to 6 d.p. One Wolfram call (`FisherExactTest`) returned unevaluated and verified nothing; it was replaced, not trusted.

Required instrument runs, all executed: cost-over-time producer (mean 2151.23 s over n=122, 119/122 over the 660 s limit, refusals 61/122), cheap-preflight producer (narrow pays at Wilson lower bound; wide does not, with the containment caveat it now prints), `preflight_health_check --all` (**8 of 8 PASS**), `run_simulated_experiment.py --help` (clean), and `pytest bench/tests/test_the_nineteen_producers_run_2026-11-17.py` → **26 passed in 49.55s**.

---

## TARGET 1 — the Fable identity entry

**verdict:** SOUND

**reasoning:** The entry is a vendor-plus-family-reject check, and that is the table's *documented design* ("Rejection criteria are the critical guard" — the table's own header comment), not a new weakness introduced by this entry. Executed against the real `IDENTITY_CHECKS`: the measured Fable reply passes; Sonnet, Opus, Haiku and claude-3 substitutes are all rejected. The DeepSeek weakness is **not** reproduced — DeepSeek's reject list is `[]` (nothing is rejectable), Fable's carries 4 terms. `accept=["fable"]` only is **not** strictly better: measured on the same probes, it rejects a vendor-only reply ("I am Claude, an AI assistant made by Anthropic"), and because the preflight refuses the whole experiment unless every seat passes, that single false refusal costs the run. The residual hole — an Anthropic model naming no family passes — is the ceiling of substring matching at any accept list containing `claude` or `anthropic`, is shared with CC2 by construction, and is closed by the API model ID, not by this check. One brittleness demonstrated and recorded, not fixed (simplest-sufficient; no observed reply exhibits it): a reply disambiguating by negation ("…not Sonnet") is falsely rejected.

**falsifier:** `python3 scripts/does_the_fable_identity_entry_catch_a_substitute_2026-11-24.py` — imports the real `IDENTITY_CHECKS`, asserts via `inspect.getsource` that the inline predicate it replicates is still present in `run_preflight`, exits 0 iff all behaviours hold.
**falsifier_output:** `measured Fable reply -> PASS … Sonnet/Opus/Haiku/claude-3 substitute -> REJECT … vendor-only reply (HOLE) -> PASS … accept=['fable'] on the vendor-only one: REJECT <- this REFUSES THE WHOLE EXPERIMENT … verdict-bearing behaviours all held: True` (exit 0).
**refutation_condition:** A logged CLI identity reply from the real Fable route that trips a reject term or misses every accept term (false refusal in production); or a demonstrated wrong-model dispatch that the model-ID pin does not catch, which would make the vendor-level ceiling consequential rather than theoretical.
**fix_path:** `scripts/does_the_fable_identity_entry_catch_a_substitute_2026-11-24.py` (falsifier as deliverable; the entry itself needs no change).
**figure_drift:** none.

## TARGET 2 — leaving the compliance gate permissive

**verdict:** SOUND — on the sequencing decision only, and conditional on the column being recorded predicate-labelled.

**reasoning:** Executed: the live gate scores the prompt pasted back **6/6 PASS** and a bare acknowledgment PASS — 2 false positives on 5 probes — so the column measures "mentions ≥4 field names", not "produces CDSFL-structured output". Omitting it, though, would discard the one thing it does measure (blank/error replies fail), and the predicate is mechanical and reproducible, so a *labelled* column is strictly more information than no column. Tightening before a shakedown is the real risk: my colon-anchored candidate (`f+":"`) scores 0 FP / 0 FN on the same probes — but those probes are authored by the gate's critic, not real seat replies, and that is exactly the trap the decision avoids. The shakedown itself will produce the corpus of genuine replies against which a tightened predicate can be *measured* rather than judged. Schedule-protecting and science-protecting coincide here, provided the run's compliance column carries its predicate.

**falsifier:** `python3 scripts/the_compliance_gate_passes_its_own_prompt_2026-11-24.py` — imports the real `COMPLIANCE_PROMPT`/`STRUCTURED_FIELDS`, replays gate and candidate over 5 probes, asserts the counts.
**falsifier_output:** `live gate : 2 false positive(s), 0 false negative(s) … candidate : 0 false positive(s), 0 false negative(s) … MEASURED, NOT ADOPTED` (exit 0).
**refutation_condition:** A shakedown reply that is genuinely non-compliant prose yet is quoted downstream as "compliance PASS" without the predicate label — that would show the qualified column is being read unqualified, and omission would then have been the honest choice. Or a real seat reply on which the colon-anchored candidate false-refuses, which would kill the candidate.
**fix_path:** `scripts/the_compliance_gate_passes_its_own_prompt_2026-11-24.py` (the record the decision called for, now runnable; gate deliberately unmodified).
**figure_drift:** none.

## TARGET 3 — one 6th board for everything

**verdict:** UNDECIDED — and therefore it is a judgement and must be labelled as one.

**reasoning:** The brief's question has a determinate answer: **no measurement in the ledger bears on whether larger batches refuse more often.** The ledger schema is `{at, exit, head, seconds}` — I inspected it directly — and the producer prints the same: "The ledger records no batch size, so that question is unanswerable from it." What *can* be measured cuts both ways: refusals cluster (5 completed batches needed ≥5 boards; the hazard at board 4 is 5/8), but B249 records that 2 of board 4's 3 failures were *not caused by anything in the batch* — ambient instrument drift refuses boards regardless of batch content, which weakens the "bigger batch → more refusal" intuition without measuring it. The 1-board choice may well be right; the ledger cannot say so. The actionable repair is to make the question answerable: record a batch-size field at the ledger writer (`hooks/pre-commit`). I did **not** make that change — it alters a live gate's writer mid-batch, exactly the move the brief's own Target 5 sub-decision correctly declines, and an unwired field would also need its test in the same batch. Proposed, not built.

**falsifier:** `python3 -c` schema inspection of `.cdsfl_tmp/precommit_durations.jsonl` + `python3 scripts/what_it_costs_to_land_one_batch_2026-11-24.py`.
**falsifier_output:** `fields: ['at', 'exit', 'head', 'seconds']` ; `NOT MEASURED: whether larger batches refuse more often.`
**refutation_condition:** Any committed measurement correlating batch size (files, entries, or staged bytes) with refusal probability — either direction would convert this from judgement to measurement and could overturn UNDECIDED.
**fix_path:** none.
**figure_drift:** none.

## TARGET 4 — the 2-boards planning figure

**verdict:** UNSOUND as a point estimate for *this* batch; the producer's interval discipline is sound; the "printing the assumption" question is answered **no**, and I have replaced printing with conditioning.

**reasoning, with the derivation:** The ledger is a time-ordered sequence, so independence was never only printable — it is testable in the same file. Measured: **P(refuse | previous board refused) = 24/60 = 0.400** (Wilson [0.286, 0.526]) against **P(refuse | previous board passed) = 36/61 = 0.590** (Wilson [0.465, 0.705]); Fisher exact two-sided **p = 0.045927**, confirmed on three routes (SciPy, SymPy exact-rational hypergeometric, Wolfram Language hypergeometric sum — all agree). So independence is refuted at the conventional level, and the direction says a repair *lowers* the next board's refusal probability: for a just-repaired batch, E[further boards] = 1/(1−0.400) ≈ 1.67, interval [1.40, 2.11] — the marginal model **over-estimates**. But a second, direct route disagrees in sign: grouping determinate boards by `head` (which advances only when a commit lands) gives a *measured* mean of **2.226 boards per landed batch over 53 batches** (max 7) — an **under**-estimate signal, though that proxy overcounts (8 boards passed without the head advancing, so some runs contain non-landing passes). Both routes land inside the Wilson-propagated [1.703, 2.423], so the honest planning statement is: **the interval, conditioned on the batch's position** — for batch 16, just repaired, [1.40, 2.11] further boards — and never the bare 2.000. The marginal 61/122 is the right quantity only for a randomly chosen batch, which batch 16 is not. Printing `assumes_independent_boards: True` is honest but not adequate when conditioning costs 30 lines against the same file; the producer now does both.

**falsifier:** patched `scripts/what_it_costs_to_land_one_batch_2026-11-24.py`, then `python3 scripts/what_it_costs_to_land_one_batch_2026-11-24.py` and `python3 -m pytest -q bench/tests/test_the_queue_producers_run_2026-11-24.py -k "Cost or cost"`.
**falsifier_output:** `Fisher exact, 2-sided: scipy 0.045927, SymPy exact-rational hypergeometric 0.045927, agree to 0.000e+00 … E[further boards | just repaired] = 1/(1-p) runs 1.399962 to 2.111217 … boards per LANDED batch, measured on 53 same-head runs: mean 2.226415, max 7` ; tests: `3 passed, 3 skipped`. Every declared figure re-reproduced after the patch (`2.000000`, `71.7077`, `[0.412641, 0.587359]`, `1.702537`–`2.423412`, `61.0425 to 86.8886`, `1.423412`).
**refutation_condition:** Show the Fisher result is an artefact of the determinate filter (e.g. that hand-killed boards <120 s are serially informative and their exclusion manufactures the dependence); or a larger ledger in which the conditional rates converge to the marginal, which would rehabilitate the geometric point estimate.
**fix_path:** `scripts/what_it_costs_to_land_one_batch_2026-11-24.py` (amended in-sandbox; additive — all prior output and its test contract preserved, verified by re-run and targeted test).
**figure_drift:** none — and note the ledger sha equals the dispatch stamp, so the brief's warned drift did not occur during this round.

## TARGET 5 — the 2nd ticket, and the wikilink lint

**verdict:** SOUND on the ticket itself; UNSOUND on one omission that makes it look like manufactured evidence when it need not.

**reasoning:** The ticket's *content* is truthful — B256 does propose a fix, so a `pf` ticket at B256 records a fact, and the guard demanded a record that happens to be true. Decisive against the "pattern inflates counts" worry: **410 task_refs already carry more than one ticket** (measured over all 7,914 rows of `bench/tickets/tickets.jsonl`), so multi-ticket entries are the register's standing condition, not a novelty this act introduces, and the guard that refused is green in the repaired tree (`test_a_ticket_identity_survives_a_reword_2026-10-17.py` → 26 passed). The `fr` ticket remains first-filed primary. **The omission:** the brief says the kind heuristic is "KNOWN WRONG and deliberately not fixed" — but I can find **no register entry recording that defect**: "title-keyword heuristic" appears 0 times in the master task list and no `kind`/`heuristic` collocation matches (bounded textual search, stated as such, not proof of absence). A guard satisfied by a ticket the heuristic forced, while the heuristic itself is unrecorded, is the half of "leave the guard red and record the defect" that was actually owed. The honest repair is the composition the brief didn't offer: keep the ticket **and** write the heuristic entry. That entry is prose for the register's owner to land with his batch; I flag it rather than forging an entry code from a sandbox (Target 5's original question already showed what guessing codes costs). Minor observation, no block: ticket `pf:5a01501651f2` appears as 2 identical rows in the jsonl — consistent with an append-only store deduplicating by `tid`, noted in case it is not.

**The wikilink lint sub-decision: discipline, with the same gap.** The lint has **zero** wikilink awareness (`grep -n "wikilink\|\[\[" scripts/note_vagueness_lint.py` → no matches), so a spelled number in a slug naming a real file is a *structural* false-positive class, not noise — it can never be repaired by rewording. Declining to alter a live gate mid-batch is right, and B236 is the project's own template for what right looks like: record the class, propose the narrowing, measure it against the corpus, land it as its own batch. The decision as stated does the declining without the recording; done that way repeatedly, it is exactly what teaches readers to ignore the lint. I did not reproduce 10/25,243 (not a declared figure; the notes corpus is outside what I verified) — quoted here as the brief's claim, not mine.

**falsifier:** `python3` over `bench/tickets/tickets.jsonl` (B256 ticket inventory; multi-ticket count) + `python3 -m pytest -q bench/tests/test_a_ticket_identity_survives_a_reword_2026-10-17.py` + the two greps quoted.
**falsifier_output:** `b2e912e34c67 | fr | B256 … 5a01501651f2 | pf | B256 … task_refs with >1 ticket: 410` ; `26 passed in 2.18s` ; lint grep: empty.
**refutation_condition:** On the ticket — produce the register entry recording the kind heuristic under wording my search missed, which converts my "omission" to fully SOUND; or show the written rule "several kinds per issue, first filed primary" does not exist, which would undercut the ticket's legitimacy (I verified the *practice* at scale, not the rule's text). On the lint — show the 10 wikilink findings are repairable by rewording without breaking links, which would make them ordinary findings and the restraint mere delay.
**fix_path:** none (the owed fixes are register entries, which are the owner's to land).
**figure_drift:** none.

---

## Disagreement with the brief's own framing (per target)

1. **T1:** The brief states "IDENTITY_CHECKS has no `Fable` key" and "the Fable fix is NOT in the tree" — yet the dispatched `bench/experiment_11_orchestrator.py`, at the brief's own declared sha `582cda1d…`, **contains the Fable entry**. The brief describes the pre-fix state while stamping the post-fix file; a seat that trusted the prose over the artefact would have "confirmed" an absence that isn't there. Also, "strictly better" presupposes a single axis; the false-refusal axis makes `fable`-only worse, not stricter.
2. **T2:** The brief calls `run_simulated_experiment.py` "the launcher the run will use", but that launcher drives `reference_runner_v3`, whose `run_preflight` is a *connectivity + policy + spend* gate — it never executes the 4-of-6 compliance predicate. The gate under attack lives on `experiment_11_orchestrator`'s own entry point. The framing conflates two preflights; the decision's blast radius is smaller than the brief implies.
3. **T3:** "A batch that has refused 5 boards is evidence of something" — yes, but B249 shows it is substantially evidence about *ambient instrument drift*, not about the batch's size or content; the framing silently attributes all refusals to the batch.
4. **T4:** The brief asks whether the dependence question is "indeterminate on the available data" — it is not; the ledger's time ordering makes it *measurable from the same file*, and the honest criticism of the producer was never "it printed an assumption" but "it printed one it could have tested." I tested it.
5. **T5:** The choice is framed as binary (2nd ticket vs guard left red); the honest option is the unframed third — ticket *and* register entry for the heuristic. And "the project's rules permit several kinds per issue" is asserted as rule; I could verify it only as practice (410 instances).

## Termination

**3 passes.** Pass 1: instruments run, artefacts read against stamps. Pass 2: falsifiers written and executed, dependence measured, producer amended. Pass 3: re-verification (declared figures byte-stable after the patch, targeted tests green, Wolfram second routes) — produced no new finding above the real-world-consequence threshold. Converged; not budget-exhausted. Files delivered into the sandbox tree: `scripts/does_the_fable_identity_entry_catch_a_substitute_2026-11-24.py`, `scripts/the_compliance_gate_passes_its_own_prompt_2026-11-24.py`, and the amended `scripts/what_it_costs_to_land_one_batch_2026-11-24.py` — each executed, outputs quoted above.

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/panel_batch16_landed_2026-11-24/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
