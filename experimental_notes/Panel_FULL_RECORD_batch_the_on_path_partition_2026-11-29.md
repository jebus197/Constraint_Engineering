# The round that refuted the on-path batch's termination claim: both seats independently, and the measured scoped flow is 1.750000 to 3.125000

Record written 2026-11-29T03:24:07+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.



## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# PANEL BRIEF — the termination condition, the on-path partition, and what is wrong with them

**0 PAID SEATS.** `cc2` and `fable` only, both free on the Max subscription.

This is a BLIND round. Answer without seeing the other seat.

**Your task is to find what is WRONG, not to confirm what is right.**

## REQUIRED SECTION 1 — The question

**The founder has asked twice for a definitive fix to a development loop that
does not terminate, and this round is the second half of that instruction.**
His words, marked `frx`, verbatim: *"We don't want to get back into the same
'infinite development' loop as before, clearly! So does anything I have said
above, or that you have suggested fix this? Because if not, then clearly it
needs to be fixed. You should ask the other models on the free panel about this
too. Suggest your own fix. Explain the difficulties we have had with the 3 day
loop and ask them for a definitive solution. You can suggest your own soluton to
them too."*

And, separately, marked `frx`: *"so it seems/seemed natural to me that a finite
list of issues would terminate at some point? But surely (again as I am a not
developer), this is an issue that all developers must ultimately face? So we need
to know what a 'termination condition', once again given industry best practice
in these circumstances should be? Would not a calculated severity score
contribute to this conclusion in some meaningful way?"*

**THE DIFFICULTY, CONCRETELY.** Over an interrupted 3-day run this project's
master task list grew from 18 open entries to 79 while 4 closed. The mechanism is
not laziness: working an entry runs a 5-step cycle whose FIND step produces
findings, and those findings become new entries in the same list the stop
condition reads. 50 entries landed on a single day and 48 are still open.

**THE ANSWER THIS BATCH GIVES, which is what you are to break.** The loop is a
Galton-Watson branching process. Such a process terminates with probability 1 if
and only if the offspring mean `m` is at most 1. Measured for the unscoped loop,
`m = 1.201201`, so the list never empties with probability `0.315162` and the
expected total descendants of one entry is infinite. Scoping the stop condition
to the entries on the path to the milestone divides `m` by the on-path share.
The new module `bench/on_path.py` is that scoping, as one predicate, with the
partition and the stopping rule built on it.

**THE ARTEFACT UNDER REVIEW** is the uncommitted working tree, principally
`bench/on_path.py`, its guard
`bench/tests/test_the_on_path_partition_binds_2026-11-29.py`, and the figure
producer `scripts/the_2026-11-29_batch_figures.py`.

## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. Recompute
with `sha256sum <path>` to compare.

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `bench/on_path.py` | `bd923cc55b976b81` | 18442 | 2026-11-29T02:36:30+00:00 |
| `bench/tests/test_the_on_path_partition_binds_2026-11-29.py` | `8128e1a6a56bc7e2` | 10981 | 2026-11-29T01:57:48+00:00 |
| `scripts/the_2026-11-29_batch_figures.py` | `14b0ed857341255c` | 13176 | 2026-11-29T02:02:33+00:00 |
| `scripts/the_render_write_split_mutations_2026-11-29.py` | `3137e0df467557d5` | 14858 | 2026-11-29T02:35:16+00:00 |
| `scripts/render_the_task_list_as_one_line_each_2026-11-26.py` | `bc9318ce4c96bb40` | 16688 | 2026-11-29T02:36:30+00:00 |
| `hooks/pre-commit` | `9936ab33cdf9ee49` | 90364 | 2026-11-29T02:36:30+00:00 |
| `hooks/stage0_restage.sh` | `f0429ae944dadfd3` | 16641 | 2026-11-29T02:36:30+00:00 |
| `scripts/raise_an_entry_2026-11-02.py` | `0cc64c5d188d9eb1` | 20421 | 2026-11-29T02:36:30+00:00 |
| `scripts/how_much_of_his_burndown_list_is_done_2026-11-27.py` | `ee80455d36f2a62a` | 16895 | 2026-11-29T02:36:30+00:00 |

## DECLARED FIGURES

<!-- figure: the scoped offspring mean | scripts/the_2026-11-29_batch_figures.py | 0.148296 -->
<!-- figure: the on-path share | scripts/the_2026-11-29_batch_figures.py | 0.123457 -->
<!-- figure: blocking tickets no entry can reach | scripts/the_2026-11-29_batch_figures.py | 0.470588 -->
<!-- figure: the boundary share at which scoping fails | scripts/the_2026-11-29_batch_figures.py | 0.832500 -->
<!-- figure: his burndown list settled | scripts/the_2026-11-29_batch_figures.py | 0.629630 -->
<!-- figure: the UNSCOPED offspring mean | scripts/the_2026-11-29_batch_figures.py | 1.201201 -->
<!-- figure: P(the unscoped list never empties) | scripts/does_the_goal_scoped_stop_actually_terminate_2026-11-26.py | 0.315162 -->
<!-- figure: the SymPy boundary share at m_max | scripts/the_2026-11-29_batch_figures.py | 0.824258 -->

**5 numbers in this brief carry NO declared figure, each deliberately, and the
reason is given so a seat can judge whether to accept it.**

* `0.7` -- the formally defunct frozen severity cut, cited as the thing that was
  WRONG. A configured constant re-executes to itself, so a figure on it could
  not fail.
* `0.30` -- `gamma_alt_threshold`, a configured default in the two-sided gate.
  Same reason.
* `0.101266` and `0.121641` -- the SUPERSEDED on-path share and scoped offspring
  mean, named on purpose so a reader who saw them earlier can see which moved
  and by how much. Declaring a superseded figure would make the declaration
  fail, which is the correct behaviour and the wrong use of the mechanism.
* `0.5` -- the on-path offspring ratio OBSERVED IN THIS ONE BATCH, 4 parents to
  2 children. It is labelled an anecdote in the text, n is 1, and no producer
  computes it because the record does not store a finding's parent. That absence
  is itself one of the things this round is asked to rule on.

Every figure above is printed by that one script, which reads the WORKING TREE
because this batch is uncommitted. Each proportion carries a Wilson interval on
2 independent routes and a Clopper-Pearson interval on 2 more.

**★ THESE FIGURES MOVED WHILE THIS BRIEF WAS BEING WRITTEN, AND THAT IS ITSELF
EVIDENCE YOU SHOULD WEIGH.** The batch raised 2 new entries, B287 and B288, both
of which declare that they block the orchestrator run. So the on-path share rose
from `0.101266` to `0.123457` and the scoped offspring mean from `0.121641` to
`0.148296` — working on-path items produced on-path children, live, in front of
us. `z3` still returns `unsat`. **4 on-path parents produced 2 on-path children
in this batch, a ratio of 0.5, which is below 1 — but n is 1 batch, so that is an
anecdote and not a measurement, and it is offered as one.** The project does not
record a finding's parent entry, so the probability that an on-path entry yields
an on-path child is measured NOWHERE. Say whether that gap is fatal to the
argument.

## WHAT THE JOINT ROUND OF THIS SAME NIGHT ALREADY FOUND — DO NOT REPEAT IT

Before this round was dispatched, the dispatcher REFUSED it because the blind
round `batch_89_problems_2026-11-26` still owed a joint round. That refusal was
honoured rather than overridden with `PANEL_SKIP_TOPOLOGY=1`, the joint round was
run, and **both free seats independently found a real defect** which has since
been reproduced, fixed and guarded in this tree. **Do not spend this round on
it. Spend it on `bench/on_path.py`, which no seat has seen.**

**WHAT THEY FOUND.** `bench/tests/test_the_new_producers_actually_execute_2026-11-26.py`
decides whether a mutation harness is exempt from being run by walking its AST
for a pytest invocation and a file write. `_WRITE_CALLS` held the BARE method
names `replace` and `copy`, which are `str.replace`, `dict.copy` and
`list.copy`. Reproduced here by execution before adoption:

    str.replace + dict.copy only  -> (invokes=False, writes=True)
    a data list ["pytest","nose"] -> (invokes=True,  writes=False)
    a bare `import pytest`        -> (invokes=True,  writes=False)

All 14 harnesses passed the write half only because each ALSO calls
`write_text`. The invocation half had a removal test; the write half had none.

**AND THE 2 SEATS DISAGREED, WHICH IS WHY THE JOINT ROUND EARNED ITS COST.**
`cc2` wanted the invocation half tightened too; `fable` left it under
simplest-sufficient on the ground that no harness depends on the loose form.
**The disagreement was settled by MEASUREMENT rather than by preferring a
seat**: the tightened form accepts 14 of 14 harnesses, exactly as the loose form
does, so tightening costs nothing and closes 3 holes. `fable`'s position is
refuted by execution. 3 reversions of the adopted fix each turn the guard red.

**`fable` ALSO FOUND A SECOND LIVE DEFECT, reproduced with a control.** pytest
reads `PYTEST_ADDOPTS` and prepends it to argv, so `-p no:cacheprovider` reached
`scripts/dev_board_2026-11-26.py` through a route its refusal never scanned.
Control: variable unset, a real run exits 0 and WRITES `.pytest_cache`; variable
set, the run exited 0 and wrote NOTHING, so the development tier silently lost
the resume state that is its whole purpose. The refusal now reads the
environment and names the route it came from.

**THE METHODOLOGICAL POINT IS THE ONE TO CARRY INTO THIS ROUND**, and it is
`fable`'s: a "sound" verdict in the blind half covered only what each falsifier
OBSERVED. Both seats had run the task-list renderer through the guard and passed
it on its stdout anchor; neither compared the tree before and after, which is
exactly how entry B285 survived a panel review. **So when you judge
`bench/on_path.py` below, do not report what its output says. Report what you
executed and what the state was before and after.**

## REQUIRED SECTION 2 — Use the harness

**Form your answer by RUNNING things in your sandbox, not by describing them.**
A seat that returns prose without having executed anything has not answered.

The instruments that bear on this question, and what each is expected to say:

1. **THE SEVERITY MODEL.** The founder asks whether a calculated severity score
   is itself a termination condition. This batch says it is not: severity is the
   judgement that decides whether a finding is ON-PATH, and the SCOPING is what
   makes the process finite. Severity is ORDINAL in this project — the gate is
   `critical_d(f) <=> c_d(f) >= theta_d` where `theta_d` is a distinguished
   element of the domain's consequence ordering, not a number, and the frozen
   0.7 cut is formally defunct. Run `bench/ordinal_gate.py` and
   `scripts/the_cut_is_a_domain_property_not_a_constant_2026-11-11.py`.
   **Decide for yourself whether severity can carry the weight this batch puts
   on it**, given that it is ordinal and that 29 of 51 domain encodings declare
   no severity scale at all.
2. **THE TWO-SIDED GATE** (`gamma_critical >= 0.30` AND K consecutive
   zero-new-critical rounds). It is the project's existing, working answer to
   "when has a RUN converged", and the question here is whether the same shape
   answers "when has the DEVELOPMENT converged". Run
   `bench/tests/test_two_sided_gate.py`. **State whether the development stop
   should be two-sided in the same way, and what its second side would be.**
3. **GAMMA, the decay curve.** Diminishing returns is this project's foundation.
   If the development loop genuinely has diminishing returns, `gamma` over the
   per-day new-entry counts should show it. **Measure it and say whether it
   does**, because if it does not, the premise that a finite list terminates is
   in question and the founder deserves to know.
4. **THE BRANCHING MODEL ITSELF.** Run
   `scripts/does_the_goal_scoped_stop_actually_terminate_2026-11-26.py` and
   `scripts/the_2026-11-29_batch_figures.py`. The second carries a z3 `unsat`
   for any admissible pair reaching 1, and a SymPy boundary at `0.824258`.

## REQUIRED SECTION 3 — Produce a fix, and test it

A finding without a fix is incomplete. A fix without a runnable falsifier that
has been EXECUTED is a hypothesis, not a fix. Report the exact command you ran
and the output you saw.

**DELIVER THE FIX AS A FILE, written INTO your sandbox repository tree at its
real path.** A fix described in prose is not delivered, and a fix written to
scratch space is destroyed when the sandbox is torn down. Two rounds on
2026-09-10 returned 0 source files for exactly that reason while both seats
reported writing and running working code.

**COMPOSABILITY, as the founder defines it and not as it is usually meant.**
His words: *"Composability doesn't mean composing two solutions just because they
can be composed. It means this principle should be applied where two composed
solutions demonstrably provide a better, more robust and/or more efficient
solution than either fix in isolation. Where a single fix out performs a composed
one, that fix should continue to be preferred."* So: compose ONLY on a
DEMONSTRATED advantage over each part alone, where the demonstration is a
MEASUREMENT and not a judgement. Saying merely that two repairs compose, conflict
or are independent is the weak non-interference form his definition excludes.
This batch makes exactly one composability claim — that scoping and severity
together terminate the loop where neither does alone — and you should attack it
on that standard.

**THE 5 THINGS IN THIS BATCH, each with the hole you should look for first.**

1. **`bench/on_path.py` — one on-path predicate, replacing a measured
   disagreement.** The task-list surface names 2 entries, the ticket store names
   9 through `task_ref`, and the OVERLAP IS 1. The module takes the UNION, on
   the ground that under-counting a blocker is what makes a run invalid. **Attack
   the union choice**: it can only grow the on-path set, which raises the share
   and so raises the scoped offspring mean toward 1.
2. **The stopping rule.** `OnPath.terminated()` is true when no on-path entry
   and no blocking ticket remains open. **Attack the default that an UNTRIAGED
   ticket is OFF-path** — 11 open tickets carry no severity, and admitting them
   would put 21 items on the path and rising.
3. **The approved partition** — open entries split into panel-now and
   experiment-input. The founder approved it in these words: *"we run the free
   panel on those issues that would prevent the experiment completing
   successfully and from being interpretable, and the rest we can put to a
   simulated experiment including the orchestrator test. Verdict: Approved."*
   **Attack exhaustiveness and disjointness**, and attack whether 71 of 81
   entries going to a simulated experiment is a disposal rather than a plan.
4. **Entry B285 — a guard on the commit board rewrote 2 live versioned files.**
   `scripts/render_the_task_list_as_one_line_each_2026-11-26.py` is executed
   bare by a board guard and used to write its 2 outputs unconditionally, so the
   board dirtied the tree it was judging. Its write is now behind `--write`,
   default off, and the single real write moved into `hooks/pre-commit` STAGE 0
   above the Desktop mirror refresh. **Attack the stage-0 placement** and the
   `STAGE:` re-staging contract in `hooks/stage0_restage.sh`.
5. **THE SECOND TERMINATION MECHANISM IS VACUOUS, and this is the finding we
   most want a second opinion on.** `task_list_markers.DEPTH_LIMIT` is 3 and
   `depth_escalations()` is wired into `check()`, which runs on every commit
   board and on every turn through `hooks/task_list_pulse.py`, with its own
   guard and its own mutation harness. It has nevertheless decided NOTHING: all
   430 entries sit at depth 0 because 0 of 430 carry a `parent:` field, so
   `beyond_depth_limit` has never been true for any entry that has ever
   existed. An 8th surface was added to `scripts/raise_an_entry_2026-11-02.py`
   to REPORT this when a new entry is raised. **Attack the decision to report
   rather than refuse**, and tell us whether retrospectively parenting 430
   entries is worth doing or is make-work.

## REQUIRED SECTION 4 — What would refute you

Before you conclude, state what evidence would overturn your own answer. A
verdict with no stated refutation condition is an opinion, not a finding.

For the central claim, name the measurement that would refute it. Ours is: an
on-path offspring mean at or above 1, which would mean working an on-path entry
produces at least one further on-path entry on average, and the scoped condition
would inherit the same non-termination the unscoped one has.

## REQUIRED SECTION 5 — Output shape

Return these fields, each as its own heading, so replies can be compared without
a parser guessing:

1. **VERDICT** — on the termination condition: sound, unsound, or insufficient.
2. **REASONING** — the derivation, not the conclusion.
3. **FALSIFIER AND ITS EXECUTED RESULT** — the command you ran and the output
   you saw. Not what you would run.
4. **FIX** — the path you wrote in your sandbox tree, and what it changes.
5. **DISAGREEMENT** — your strongest disagreement with this brief's own framing.
   Disagreement is preserved as information and is never smoothed to consensus.
   A reply with no disagreement section is incomplete.
6. **TRIAGE** — one line per finding, in exactly this form:
   `TRIAGE | <title> | severity=CRITICAL|NON_CRITICAL | escalate=NONE|SAFETY|LEGAL_ETHICAL|IRREDUCIBLE|FUNDAMENTAL|SPEC_OR_PERFORMANCE | why=<at least 12 characters>`
   A finding with no TRIAGE line is recorded as UNTRIAGED, which is true, rather
   than being assigned a severity nobody chose. Escalate ONLY on those 5
   categories; a hard or contested judgement is not one of them.
7. **THE DEFINITIVE ANSWER TO THE 3-DAY LOOP** — the founder asked for a
   definitive solution from industry practice. Give yours in one paragraph, name
   the practice it comes from, and say what it would refuse.

## REQUIRED SECTION 6 — Termination

Stop when a further pass produces no new above-threshold findings. A finding is
above threshold if missing it could cause real-world failure, an invalid
experiment, or an uninterpretable result. Say how many passes you ran.

Do not nitpick. Do not generate findings for their own sake. Do not police
style. Target correctness, safety and interface consistency.

Written under CDSFL note standard v2.0 (26 November 2026).


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 23 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel batch_the_on_path_partition_2026-11-29) -->

## VERDICT

**INSUFFICIENT.** The stopping rule `OnPath.terminated()` is a correct predicate. The proof that it is ever reached is not sound. The number offered as the scoped offspring mean, `m × share = 0.148296`, does not measure the quantity that decides whether the loop terminates, and the measurement it uses leans towards "terminates" because of how the policy works.

## REASONING

1. **The product uses the wrong share.** In a Galton-Watson process, the scoped loop terminates for sure only if `m·q ≤ 1`, where `q = P(child is on-path | parent is on-path)`. `offspring_mean_scoped` uses the **stock share** instead: on-path entries divided by open entries. `q` does not appear in it, so the module returns the same answer whether `q` is 0.1 or 1.0.
2. **The scoped policy pushes the stock share down on its own.** Off-path entries are never worked, so they pile up in the denominator. The share therefore falls whatever `q` is. The z3 `unsat` and the Wilson intervals put a sampling interval on a stock ratio. They do not test `q` at all.
3. **The brief's own anecdote counts against the model.** 4 on-path parents produced 2 on-path children. That is 3.37 times the module's prediction of 0.148. The exact Poisson 95% interval for that rate is [0.061, 1.806], which includes 1. So the one observation available neither confirms termination nor rules out non-termination.
4. **The missing parent record is fatal to the proof.** It is not fatal to the approach, because the `parent:` field already exists in `task_list_markers` and can be filled in.
5. **Gamma shows no diminishing returns.** I estimated per-day new entries from the first date in each entry's text (B200 onwards): 8, 6, 53, 8, 6 for 11-22 to 11-27. Over the whole window gamma is 0.97, which is essentially no decay. After the spike it is 0.34. The estimate depends entirely on the window chosen, and the counts are confounded with how much work was done each day. The founder should know that the list has not shown diminishing returns yet.
6. **Severity cannot carry the weight put on it.** It is ordinal and works properly as the bar that decides whether a finding is on-path. It cannot be the quantity that proves termination. The claim that scoping and severity together terminate the loop where neither does alone has no measurement behind it. The only number offered, `m × share`, does not involve severity at all. By the founder's composability standard the claim is not demonstrated.
7. **A depth limit is the only mechanism here that terminates without knowing `q`.** With depth 3, each root's expected admitted descendants are 1 + 1.2 + 1.44 + 1.73 ≈ 5.37, which is finite for any `m`. It is idle only because no entry records a parent. The parent field is therefore what both mechanisms hinge on: it makes `q` measurable and it makes `DEPTH_LIMIT` live.

**Second defect, in the partition.** `task_list_markers.STATES` includes BLOCKED, but `survey`, `_task_list_on_path` and `partition` keep only state OPEN. As a result:
- the BLOCKED branch of `blocks_the_run_or_blocked` can never run;
- a BLOCKED entry appears in **neither** half of the "exhaustive" partition;
- its blocking ticket appears in neither `from_tickets` nor `unreachable`.

There are 0 BLOCKED entries today, so no live figure moves. The existing guard passes only because it checks exhaustiveness over OPEN entries, which makes it true by definition.

**Third defect, in the command-line entry point.** `python3 bench/on_path.py` raised `ModuleNotFoundError: No module named 'bench'`, because `_store()` imports `bench` before anything puts the repository root on `sys.path`.

## FALSIFIER AND ITS EXECUTED RESULT

The tree's md5 was `492071680b3d9366…` before and after `python3 -m bench.on_path` and both figure producers, so none of them mutate the tree. I did not examine the B285 STAGE 0 placement or `stage0_restage.sh` (item 4).

- **`python3 -I /tmp/fx/f1.py "$PWD"`** imports the real module and uses its seams. The fixture has a BLOCKED entry B900 with 2 on-path children. Against the original module:
  - entries came back as `('B901','B902')` and the partition as on `('B901','B902')`, off `('B20',)`, so B900 was in neither half;
  - the `m × share` figure was 0.80;
  - it printed 3× `FALSIFIED`: B900 missing from the partition, missing from the on-path set, and its ticket neither reachable nor reported unreachable.
  
  After the fix the entries are `('B900','B901','B902')`.
- **`python3 -I /tmp/fx/f2.py`** simulates the policy (400 runs, starting from 81 open entries of which 10 are on-path). With `q = 0.9`, the true `m_on` is 1.081. The analytic probability that the list never empties is 0.794, and 82.5% of simulated runs were still alive at step 400. The module's estimator never went above 0.608 (mean 0.269), so it would have declared termination throughout.
- **Guard results:**
  - with the fix, the extended guard passes 22 of 22;
  - with the original `on_path.py` swapped back in, it gives `5 failed, 17 passed`;
  - with only the BLOCKED change reverted, the 2 targeted tests fail;
  - the file was restored after each check, confirmed with `cmp`;
  - `bench/tests/test_two_sided_gate.py`: 2 passed.

## FIX

**`bench/on_path.py`** (sha256 now `098058e68cdb5dd6`):
- puts the repository root on `sys.path` at the top of the module, so the command-line form runs;
- adds `LIVE_STATES = ("OPEN","BLOCKED")`, used at all 3 places that filter on state;
- adds `Offspring` and `observed_on_path_offspring()`. This measures on-path children per on-path parent from the `parent:` field and takes an exact Poisson upper 95% bound. It returns `UNMEASURED` when no entry has a parent, `SUBCRITICAL` only when the upper bound is below 1 (so at least 4 childless parents are needed), and `NOT_SHOWN_SUBCRITICAL` otherwise;
- adds that result to `report()`. The live tree now prints `UNMEASURED (0 … / 0 …)`.

The existing `m × share` path is left in place, in line with the additive standard.

**`bench/tests/test_the_on_path_partition_binds_2026-11-29.py`** (sha256 now `a6273b0a892f5dce`) gains 5 tests:
- a BLOCKED entry is on-path and inside the partition;
- the stock estimator says 0.90 while the measurement shows 2 on-path children from 1 on-path parent;
- 4 childless parents give `SUBCRITICAL`;
- the live tree, with no parents recorded, reads `UNMEASURED`;
- the command-line form runs as a script.

I appended these to the existing guard file because the sandbox refused to create a new file.

**Not implemented, recommended.** `scripts/raise_an_entry_2026-11-02.py` should **refuse**, not merely report, an entry raised during a working cycle that has no `parent:` value, accepting an explicit founding marker instead. Retrospectively parenting the 430 existing entries is make-work, because the history cannot be recovered reliably. Parent from now on.

## DISAGREEMENT

The brief treats `z3 unsat` and the 0.7090 margin below the boundary share as evidence that the loop terminates. They establish only that a stock ratio is below 0.8325. The B287 and B288 episode, where on-path children appeared at 3.4 times the predicted rate, is the strongest evidence the brief has, and it was presented as reassurance.

I also disagree with taking the union: it is the right default, but it gives anyone who raises a finding the power to put it on the path by setting `blocks=B20` themselves. B287 and B288 did exactly that, and nothing checks such declarations against the blocker bar.

Two smaller points:
- The docstring's figures are out of date: it says 26 items, 2/79 and 8/79, while the live values are 21 and 10/81.
- My copy of `scripts/the_2026-11-29_batch_figures.py` hashes to `da7f2a0103360507`, not the dispatch stamp `14b0ed857341255c`.

## TRIAGE
TRIAGE | Scoped mean m×stock-share omits q and drifts toward "terminates" | severity=CRITICAL | escalate=NONE | why=simulated q=0.9 gives P(never empties)=0.794 while the estimator never exceeds 0.608; the claim that the loop terminates is unproven
TRIAGE | BLOCKED entries dropped from partition and on-path set | severity=CRITICAL | escalate=NONE | why=falsifier f1: a BLOCKED entry and its blocking ticket vanish from both halves, so the stop can fire with a blocker open
TRIAGE | Severity-plus-scope composability claim lacks a measurement | severity=NON_CRITICAL | escalate=NONE | why=the only measurement offered does not involve severity, so the founder's standard is not met
TRIAGE | Gamma over daily entry counts shows no diminishing returns | severity=NON_CRITICAL | escalate=SPEC_OR_PERFORMANCE | why=gamma is 0.97 over the whole window and 0.34 after the spike; the premise that the list decays is unestablished
TRIAGE | bench/on_path.py command line crashes when run as a script | severity=NON_CRITICAL | escalate=NONE | why=ModuleNotFoundError for bench before sys.path is set; fixed and guarded
TRIAGE | Self-declared blocks=B20 lets any finding put itself on the path | severity=NON_CRITICAL | escalate=NONE | why=the union admits unchecked declarations, as B287 and B288 did, inflating the on-path set
TRIAGE | Raiser should refuse unparented entries, not just report them | severity=NON_CRITICAL | escalate=NONE | why=the parent field is what makes q measurable and the depth limit live; reporting alone keeps both idle

## THE DEFINITIVE ANSWER TO THE 3-DAY LOOP

Use **release scope freeze with a bug bar**. This is standard release-management practice: a milestone's scope is frozen at a date, and after that a new bug becomes a release blocker only if it meets a stated bar and the release owner accepts it. Microsoft's ship-room bug bar, Chromium's ReleaseBlocker label and Scrum's sprint-goal scope freeze all work this way.

- Freeze the on-path set for B20 now.
- A new finding joins it only if it meets the ordinal bar (it would make the run invalid, unsafe or uninterpretable), **and** it names its parent, **and** it sits within `DEPTH_LIMIT = 3` of a frozen root.
- Anything else is recorded and goes to the experiment.
- When the frozen set is empty, or the depth limit refuses an addition, the decision goes to the founder as a go or no-go. That is a single call for him, not an open-ended backlog.

This terminates whatever `m` is, because it is a finite set of roots times a bounded depth. The `q` measurement then becomes a check on the process rather than the proof. It would refuse three things: unparented on-path additions, descendants beyond depth 3, and `m × share` offered as proof of termination.

## WHAT WOULD REFUTE ME

- A parent-labelled measurement giving an on-path offspring upper bound below 1. That would make the scoped rule sound as it stands.
- A demonstration that the stock share tracks `q` under the scoped policy.

## TERMINATION

I ran 2 passes. The second covered the fix, the two reversion checks and the mutation check, and it produced no new findings above threshold.

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 36 recorded tool call(s).

<!-- verbatim-begin: fable (panel batch_the_on_path_partition_2026-11-29) -->

## 1. VERDICT

**UNSOUND as proved; the stopping rule itself is the right shape but INSUFFICIENT alone.** `OnPath.terminated()` is a reasonable exit criterion. The claim that it is *finite* — the declared figure `0.148296` — is not a measurement of the scoped process and is contradicted by the project's own ticket store.

## 2. REASONING

**The declared scoped mean is the wrong quantity.** `offspring_mean_scoped` returns `m × share`. The scoped process's mean is `m × P(child on-path | parent on-path)`. The originating script says so in its own docstring ("The scoped mean is NOT the unscoped mean times the on-path SHARE"), calls the worst case "the one that decides it", and reports the worst case as failing. `bench/on_path.py` and the batch producer then assert termination on the base-rate route alone. The z3 `unsat` is interval arithmetic on that same route (1.213213 × 0.212551 ≈ 0.258); it adds no information about the conditional probability.

**The parentage gap is not fatal to measurement, because the flow can be counted without it.** The ticket store keeps every ticket that ever declared `blocks=B20`, settled or not. Applying the batch's own estimator form, (raised − cohort)/settled, to that population:

| quantity | value |
|---|---|
| ever raised / settled / open | 25 / 8 / 17 |
| founder-statement kinds (`fr`, `frx`, `stm`), i.e. not offspring | 11 |
| m_on, cohort 0 | 3.125 |
| m_on, cohort = the 11 founder statements | 1.75 |
| m_on < 1 requires cohort above | 17 (z3 `unsat` for cohort ≤ 17; SymPy `17 < c`; Wolfram Language `c > 17`) |

So the scoped mean is below 1 only if more than 17 of 25 on-path tickets were not produced by on-path work. With the 11 founder statements as the cohort, the 14 remaining arrivals against 8 settlements have probability 4.2e-11 under m_on = 0.148296 (Poisson). The base-rate figure is rejected by the record; the true value is not shown to be below 1.

**Entry-level evidence agrees.** All 10 on-path entries were added on or after 2026-11-24 and none has closed. The on-path count has gone 5 → 8 → 10.

**The model omits immigration.** 11 of 25 on-path tickets are the founder's own statements. A branching process with immigration does not go extinct even at m < 1; its population settles near λ/(1−m). "Terminates with probability 1" needs intake to stop, which is a freeze, not a property of the loop.

**Severity does not decide on-path in the implementation.** Open tickets cross-tabulated: 13 CRITICAL tickets declare no milestone, and 1 NON_CRITICAL ticket blocks B20. The scope is the self-declared `blocks` field, set by the same agent doing the work. The composability claim (scoping + severity terminate where neither does alone) therefore has no measurement behind it: the composed arm's own measured flow is 1.75–3.125.

**Gamma shows no diminishing returns.** Over 308 dated entries on 29 active days, the project's `_estimate_gamma` returns 0.0000 on three of four windowings (0.1727 on calendar days since 2026-11-01, below 0.30). An independent NumPy log-log fit gives cumulative ∝ t^1.378, i.e. gamma = −0.378, which the project estimator clamps to 0. The founder should be told plainly: a list that generates its own entries is not a finite list.

**Smaller points, executed:**
- `python3 bench/on_path.py` exited 1 with `ModuleNotFoundError: No module named 'bench'`; only `-m bench.on_path` worked. Fixed.
- The `BLOCKED` branch in `blocks_the_run_or_blocked` is unreachable: the caller requires `state == "OPEN"` first. No entry is BLOCKED today (states: 334 DONE, 81 OPEN, 12 WITHDRAWN, 5 DEFERRED), so the guard's `extra` check is vacuous. Not changed.
- A blocking ticket whose `task_ref` names a non-open entry would appear in neither `from_tickets` nor `unreachable`. No live case today, and `terminated()` still holds on it, so it fails safe.

**On the five attack points:**
1. **Union:** correct choice. Its effect on the share is irrelevant because the share is not the deciding quantity.
2. **Untriaged off-path:** acceptable only if triage is bounded. As written, not triaging is a route to `terminated()`. 10 open tickets are untriaged.
3. **Partition:** exhaustive and disjoint over OPEN entries (test passes). It silently excludes the 5 DEFERRED entries and the 8 unreachable tickets from both halves. 71 to "the experiment" is a disposal unless the experiment's output is barred from re-entering the on-path set without a `blocks` ruling.
4. **Stage-0 placement and `hooks/stage0_restage.sh`:** not examined. I ran out of budget; the producer's section 5 (bare run mutates 0 files) reproduced, nothing more.
5. **Depth limit:** reporting is right, refusing all parentless entries is not, and retro-parenting 430 entries is make-work. The measurement that mattered was available without parentage. If parentage is wanted, require it only on entries declaring `blocks=<milestone>`, going forward.

## 3. FALSIFIER AND ITS EXECUTED RESULT

`python3 bench/on_path.py` (after the fix):

```
MEASURED FLOW OF TICKETS BLOCKING B20
  ever raised / settled / still open  : 25 / 8 / 17
  of those raised, founder statements : 11
  scoped offspring mean, cohort 0     : 3.125000
  scoped offspring mean, cohort = founder statements : 1.750000
  m_on < 1 needs a cohort ABOVE       : 17
  THE RECORD SHOWS THE SCOPED SET DRAINING : False
```

`python3 -m pytest bench/tests/test_the_scoped_flow_is_counted_not_modelled_2026-11-29.py -q -p no:cacheprovider` → `6 passed in 8.87s`.

Before I corrected a fixture in my own new test, the two test files together gave 22 passed, 1 failed; all 17 existing on-path guard tests passed after the edit to `bench/on_path.py`. `bench/tests/test_two_sided_gate.py` and the on-path guard gave `19 passed` before any edit.

Tree state: sha256 of every non-`.pyc` file before and after. The only differences are `bench/on_path.py` (modified) and the new test file. The batch producer and the bare renderer run left everything else unchanged.

## 4. FIX

- **`bench/on_path.py`**:
  - adds `ScopedFlow`, `scoped_flow()` and `EXOGENOUS_KINDS`: births, deaths and founder-sourced arrivals of the scoped population, counted from `TicketStore.all()`;
  - `report()` now prints them, so `main()` reaches it;
  - puts `REPO` on `sys.path` at import so direct execution works.
  - Nothing removed; `offspring_mean_scoped` is untouched.
- **`bench/tests/test_the_scoped_flow_is_counted_not_modelled_2026-11-29.py`**: 6 tests on injected stores plus a subprocess run of the script.

Not done: the existing test `test_the_scoped_mean_is_below_one_so_the_loop_terminates` and the declared figure `0.148296` still assert the base-rate claim. I did not alter them; they should be relabelled as the base-rate bound, not the scoped mean.

**The second side of a two-sided development stop:** yes, it should be two-sided. Side 1 is `terminated()`. Side 2 is `ScopedFlow`: over K consecutive batches, settlements must exceed non-founder arrivals. If not, the loop halts and the scope goes to the founder; it does not continue.

## 5. DISAGREEMENT

The brief frames the open question as whether an unmeasured conditional probability is fatal, and offers a 4→2 anecdote. The question was answerable from data already in the tree, and the answer goes against the batch. The brief's own "figures moved while writing" paragraph is the scoped population growing with zero closures, presented as reassurance. I also disagree that termination should be *proved* by a branching model at all: with founder intake and self-declared scope, no extinction theorem applies. Termination here is a policy that is enforced, not a property that is derived.

## 6. WHAT WOULD REFUTE ME

- Parentage on the 14 non-founder B20 tickets showing more than 6 were not raised from on-path work (cohort > 17).
- A run of batches where B20 settlements exceed non-founder B20 arrivals.
- Evidence that `blocks=B20` was back-filled onto old tickets, which would make "ever raised" an overcount of arrivals. 22 of 25 carry no `created` stamp, so I could not date them.

Passes: 2. The second pass (smaller on_path defects) produced nothing above threshold.

## 7. THE DEFINITIVE ANSWER TO THE 3-DAY LOOP

Use **release exit criteria with a bug bar and a scope freeze** — standard release-management practice (ship-blocker triage, zero-bug-bounce, known-issues list). Freeze the B20 blocker set at a named moment. After that, a new item joins only by an explicit ruling that it would make the run invalid, unsafe or uninterpretable. Everything else is recorded as a known issue and cannot block. The run launches when the frozen set is empty. If blocker arrivals meet or exceed settlements for K consecutive batches, development stops and the founder chooses between cutting scope and running the dry-run arm with the known-issues list. It refuses three things: self-declared `blocks=B20` on a new finding without that ruling, counting an untriaged ticket as either cleared or blocking past a triage deadline, and any claim that the loop "terminates with probability 1". Severity contributes as the bar for admission; it is not the stop.

TRIAGE | Declared scoped offspring mean 0.148296 is base-rate share, refuted by ticket-store flow (1.75 to 3.125) | severity=CRITICAL | escalate=NONE | why=the batch's central termination claim rests on a quantity its own source script disowns and the record contradicts
TRIAGE | Branching model omits founder intake; 11 of 25 on-path tickets are exogenous | severity=CRITICAL | escalate=NONE | why=with immigration no extinction result holds, so termination needs a scope freeze not a proof
TRIAGE | Severity does not decide on-path; 13 open CRITICAL tickets off-path, 1 NON_CRITICAL on-path | severity=NON_CRITICAL | escalate=NONE | why=the composability claim has no measurement but the blocks field still scopes correctly
TRIAGE | Gamma over daily new entries shows no diminishing returns (0.0 clamped, -0.378 unclamped) | severity=CRITICAL | escalate=NONE | why=the premise that the list is finite is false and the founder asked directly
TRIAGE | bench/on_path.py crashed when run as a script | severity=NON_CRITICAL | escalate=NONE | why=entry point unreachable by direct execution; fixed and tested here
TRIAGE | BLOCKED branch in blocks_the_run_or_blocked is unreachable | severity=NON_CRITICAL | escalate=NONE | why=dead addition and a vacuous guard clause, no live BLOCKED entries today
TRIAGE | Untriaged-off-path default lets non-triage satisfy the stop | severity=NON_CRITICAL | escalate=NONE | why=10 untriaged tickets today; needs a triage deadline before the stop can be trusted
TRIAGE | Stage-0 placement and STAGE re-staging contract not examined | severity=NON_CRITICAL | escalate=NONE | why=budget ran out; no verdict offered on item 4 beyond the reproduced dry-run figure

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/batch_the_on_path_partition_2026-11-29/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
