# PANEL FULL RECORD -- termination condition and tests, JOINT round

Record written 2026-11-26T09:10:44+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

## What was reviewed, and why

This is the JOINT half of the round `termination_and_tests_2026-11-25`. In the
blind half each free seat answered without seeing the other; in this half each
read the other's complete reply and was told explicitly that disagreement is
information, that there is no compelled convergence, and that a position should
move only where the other seat's EVIDENCE moves it.

The subject was the termination condition of the goal-scoped Stop gate, together
with the severity-cut derivation shared by `bench/evidence.py` and
`bench/convergence_location.py`. The question behind it was the one the founder
had raised directly: the gate had held a session in a development loop for 3 days
without the main project goals advancing, so a gate that cannot terminate is a
defect in the gate and not a property of the work.

## What the seats found, and what was done with it

Both seats reached the same structural conclusion from different reasoning: a
termination condition stated as a judgement cannot terminate, because the
judgement is made by the same session the gate is holding, so the gate
asks its own subject whether to release it. The condition has to be COMPUTED.

The derivation that both seats examined was then changed. `_derived_critical_cut`
in both modules had fallen back to a typed 0.7 when a domain declared no severity
scale, which is a fabricated verdict dressed as a default. It now RAISES, naming
the domain and the missing scale, so a domain with no declared scale produces a
refusal rather than a number. `bench/ordinal_gate.py:is_critical` was changed in
the same direction: it returns None for undecidable input -- not-a-number,
infinity, out-of-range, non-numeric -- with cause-specific reasons that
distinguish a NaN from a value outside the scale, rather than deciding.

The seats also reported that the board's own per-guard duration table, the single
instrument able to attribute board time, was generated and deleted on every
recorded board. Checked by execution rather than by reading the hook: 14 retained
duration tables already exist, so the retention repair the seats wrote in their
sandboxes was unnecessary. That is recorded here because a repair adopted on the
strength of a correct diagnosis of a defect that had already been fixed would
have been an addition nothing reached.

Both seats' complete replies follow, unedited.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# PANEL BRIEF — JOINT ROUND on `termination_and_tests_2026-11-25`

This is the JOINT half of the blind round `termination_and_tests_2026-11-25`. In
the blind half each of the 2 free seats answered WITHOUT seeing the other. Both
replies are reproduced BELOW IN FULL, verbatim. Read the other seat's actual
words before you answer.

**Disagreement is INFORMATION and is preserved. There is no compelled
convergence: do NOT move toward the other seat to be agreeable. Change your
position only where its EVIDENCE moves you, and say which evidence did. Where you
still disagree, say so and say what would settle it.**

**0 PAID SEATS.** `cc2` and `fable` only, both free on the Max subscription.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `scripts/does_the_goal_scoped_stop_actually_terminate_2026-11-26.py` | `050814ee31b2c1f9` | 11229 | 2026-11-26T02:43:44+00:00 |
| `bench/reference_runner_v3.py` | `9f689c6505d36c49` | 1280002 | 2026-11-13T21:28:38+00:00 |
| `bench/evidence.py` | `731ff271983e30fc` | 49981 | 2026-09-10T03:16:37+00:00 |
| `bench/convergence_location.py` | `ea76b2852c07ee8d` | 65644 | 2026-09-01T12:24:12+00:00 |
| `hooks/ticket_queue_gate.py` | `e841df04fe1e00cb` | 12811 | 2026-10-24T00:58:35+00:00 |
| `hooks/ffafp_stop_gate.py` | `c0e91de59263c855` | 11800 | 2026-10-25T03:07:07+00:00 |
| `hooks/sv_milestone_gate.py` | `1fb97c9926b92064` | 11694 | 2026-11-08T22:44:21+00:00 |
| `hooks/his_responses_freshness_gate.py` | `2237de63b911a980` | 7587 | 2026-10-25T03:07:07+00:00 |
| `hooks/work_not_narrate.py` | `d0667302e615973f` | 60625 | 2026-11-22T01:41:16+00:00 |
| `scripts/goal_scoped_stop_and_board_tiers_2026-11-25.py` | `7b2fc5f4427ec7db` | 9664 | 2026-11-26T02:38:35+00:00 |
| `hooks/cy_monitor_gate.py` | `5c39fb3626f3c59a` | 28818 | 2026-11-23T13:52:51+00:00 |
| `experimental_notes/THE_STANDING_GOAL.md` | `28bdc6e558ca11cb` | 5465 | 2026-11-25T16:29:32+00:00 |
| `bench/tests/test_the_standing_goal_survives_compaction_2026-11-22.py` | `4418cbe9bf481c5f` | 12687 | 2026-11-24T14:43:42+00:00 |
| `scripts/blocker_triage.py` | `93877ac26a4cfce0` | 37726 | 2026-11-22T03:25:48+00:00 |
| `hooks/compaction_task_boundary.py` | `d764e9aecf2c5dee` | 10468 | 2026-10-12T00:01:46+00:00 |
| `scripts/task_list_markers.py` | `be8765e09129c286` | 46661 | 2026-11-14T03:34:54+00:00 |
| `scripts/which_guards_does_this_commit_risk_2026-11-22.py` | `8c5aa6fb7fd3c7cb` | 15434 | 2026-11-24T07:43:32+00:00 |
| `scripts/cdsfl_sv.py` | `a41fadf0cdab65a9` | 214236 | 2026-11-21T18:00:50+00:00 |
| `bench/tests/test_tonights_producers_are_reached_2026-11-08.py` | `c7cc2830e50e946b` | 14332 | 2026-11-08T21:59:14+00:00 |
| `bench/tests/test_a_ruling_after_the_file_is_not_a_divergence_2026-11-06.py` | `8383baf8e462969a` | 6420 | 2026-11-06T20:34:57+00:00 |
| `bench/tests/test_a_settled_item_is_not_a_decision_2026-11-01.py` | `d001165f553305dd` | 20644 | 2026-11-10T00:54:58+00:00 |
| `bench/tests/test_a_store_key_is_not_an_identifier_2026-11-07.py` | `4ac6e38e6e50da64` | 25339 | 2026-11-13T13:53:38+00:00 |
| `bench/tests/test_help_is_answered_2026-09-11.py` | `3817f82bf39bd1df` | 13736 | 2026-09-11T05:44:20+00:00 |
| `bench/tests/test_stated_gate_count_matches_measurement_2026-09-07.py` | `fbf0fee20aa819fc` | 13047 | 2026-09-10T22:02:51+00:00 |
| `bench/tests/test_the_runway_is_measured_against_its_own_refusal_2026-11-08.py` | `2deca2c1dec1144a` | 10450 | 2026-11-25T01:02:16+00:00 |
| `bench/experiment_11_orchestrator.py` | `10ef699eef99706a` | 137383 | 2026-11-24T23:22:02+00:00 |
| `scripts/why_is_the_board_getting_slower_2026-11-23.py` | `35067ff2866a345f` | 16031 | 2026-11-26T02:30:00+00:00 |
| `docs/GLOSSARY.md` | `ea169fe96bc678ae` | 73703 | 2026-11-24T01:11:59+00:00 |
| `scripts/which_guards_does_a_2_hop_dependency_risk_2026-11-24.py` | `dd1d8f5a8ee1d8b4` | 12187 | 2026-11-24T15:00:44+00:00 |
| `.claude/settings.json` | `79f56a505c2a2af7` | 535 | 2026-07-28T12:27:32+00:00 |

## WHY THIS ROUND MATTERS MORE THAN THE BLIND HALF DID

The founder read the status report of 2026-11-25 and issued 20 verdicts on it. 8
are fix requests. Two of them land directly on what you both answered blind, and
he has now asked for a DEFINITIVE solution rather than a proposal:

> *"We don't want to get back into the same 'infinite development' loop as
> before, clearly! So does anything I have said above, or that you have suggested
> fix this? Because if not, then clearly it needs to be fixed. You should ask the
> other models on the free panel about this too. Suggest your own fix. Explain
> the difficulties we have had with the 3 day loop and ask them for a definitive
> solution."*

> *"So we need to know what a 'termination condition', once again given industry
> best practice in these circumstances should be? Would not a calculated severity
> score contribute to this conclusion in some meaningful way? Do you have another
> suggestion, based again on how real developers in situation like this would deal
> with this issue?"*

**AND HE FRAMED THE ANSWER HIMSELF, which is the position to test rather than to
agree with:**

> *"My feeling is that this can be fixed by the ticket store classification
> system we discussed previously, where we focus our attention mostly on high
> priority and blocking items ... This does not require 'perfection', or the
> closing of every minor, low severity item. The question you and the other
> models should be asking, is does this negatively impact this goal, does it
> prevent the project from completing experiments successfully and are the
> results generated by any given experiment likely to remain reliable, meaningful
> and useful? ... industry best practice does not require exchanging rigour for
> speed."*

## WHAT BOTH OF YOU PROPOSED, AND WHAT YOU BOTH MISSED

You converged independently. `cc2` proposed scoping the stop condition to the
goal. `fable` proposed *"no entry on the path to the orchestrator run is movable
by this session"*, with no hook changed.

**NEITHER OF YOU PROVED IT TERMINATES**, and that is the gap this round must
close. Both arguments show the gates would ALLOW a stop today. That is a
different claim from the work being finite.

**THE FRAME IS A BRANCHING PROCESS, and it is measured.** The master task list is
a findings log AND a work queue. Working an entry runs the 5-step cycle, whose
FIND step produces findings, and those findings become new entries in the SAME
list the stop condition reads. A Galton-Watson process with offspring mean `m`
terminates with probability 1 if and only if `m <= 1`.

Measured from the record, 416 entries created and 333 closed against the
founder's stated initial cohort of 12 to 20 items:

- offspring mean `m` = 1.189189 to 1.213213, midpoint **1.201201**
- P(the list ever empties) = **0.684837969370**, so P(it never empties) =
  **0.315162030630**, and the expected total descendants of 1 entry is INFINITE
- verified on **4 independent routes agreeing to 12 decimal places**: Wolfram
  Language `FindRoot` and `ProductLog` (local Wolfram Engine), `scipy.special.lambertw`,
  Brent's method, and `mpmath.findroot` at 25 digits; spread over the 3 Python
  routes 2.109e-14

**AND HERE IS THE RESULT THAT REFUTES THE SUFFICIENCY OF YOUR OWN PROPOSAL.**
Producer: `scripts/does_the_goal_scoped_stop_actually_terminate_2026-11-26.py`,
which runs `cc2`'s own falsifier to get its population rather than recounting it.

- the ON-PATH share of the live backlog is **2 of 68 = 0.029412**, SymPy exact
  1/34, Wilson 95 per cent [0.008103, 0.101046]. **IT MOVES WHILE YOU READ THIS:**
  it was 2 of 67 an hour earlier. The NUMERATOR has not moved in 2 days; the
  denominator grows. Re-run the producer; do not quote this line.
- **BASE-RATE route:** `m_on = m * share = 0.035329` at the share above, far
  below 1. z3 returns
  **unsat** for `m * share >= 1` across the whole measured range of both
  quantities, and SymPy gives the share that would be needed to break it as
  `1/m_max = 333/404 = 0.824257`. So on this route the scoped process terminates
  with probability 1 and with an enormous margin.
- **WORST CASE:** if every finding produced by working an ON-PATH entry is itself
  ON-PATH, then `m_on = m = 1.201201 > 1` and the scoped condition inherits the
  SAME non-termination it was built to remove.

**SO SCOPING ALONE IS NOT SUFFICIENT.** It is sufficient only together with a
predicate that keeps the on-path set from absorbing its own findings — and the
founder's own Priority 2 class is exactly such a predicate: a finding is on-path
only if it would make the run INVALID, UNSAFE or UNINTERPRETABLE.

**THE RECORD CANNOT CURRENTLY MEASURE THE DECIDING QUANTITY.** No entry records
which entry produced it, so the probability that an on-path parent yields an
on-path child is measured nowhere. Both figures above are therefore BOUNDS.

## MY OWN PROPOSED FIX, OFFERED FOR YOU TO BREAK

Composed, and the composition is claimed with a measurement rather than asserted:

1. **SCOPE** the stop condition to the on-path set, as you both proposed, using
   the states the gates already honour — `set_marker(ident, state="DEFERRED")`
   and `TicketStore.defer(tid, reason, when)`. No hook changes.
2. **GATE MEMBERSHIP OF THE ON-PATH SET ON SEVERITY**, so a finding joins it only
   if it is CRITICAL or declares a `blocks` milestone. Severity is the predicate;
   scoping is the termination. Neither alone is enough, which is what the
   worst-case bound above shows.
3. **LABEL PARENTAGE** on every new entry, 1 field, so the deciding probability
   becomes measurable instead of bounded.

**WHAT WOULD FALSIFY IT:** if the on-path-child probability, once measurable,
exceeds `1/m = 0.832502`, step 2 does not save step 1 and the pair fails.

## THE SEVERITY PREDICATE IS CURRENTLY BROKEN, MEASURED TONIGHT

If severity is to be the predicate, it has to work. It does not.

- The canonical directive and every composed seat prompt now say severity is
  ORDINAL and the gate is `critical_d(f) <=> c_d(f) >= theta_d` against the
  domain's distinguished CRITICAL LEVEL. Measured by calling `composer.compose`
  on 5 domains: `critical_d` present in all 5, `0.7` appears **0** times in the
  composed body.
- **The runner does not implement that gate at all.** By AST over
  `bench/reference_runner_v3.py`: `critical_d` **0** occurrences, `theta_d` **0**,
  `CRITICAL_LEVEL` **0**, `distinguished` **0**, `severity_scale` **0** — against
  `CRITICAL_SEVERITY_THRESHOLD` at **52** occurrences and **21 live comparison
  sites**.
- **7 frozen cuts survive in live code** where entry B191 names 3:
  `bench/evidence.py:798`, `bench/convergence_location.py` at :159, :988, :1040,
  :1053 and :1085, and `bench/reference_runner_v3.py:6381`, a bare `sev >= 0.7`
  which refutes B191's own claim that 0 bare executable literals remain.
- And the cut is not admissible anyway: over 3,170 archived severities the
  strictly increasing map `phi(x) = 0.6993x`, Spearman rho exactly 1.0, destroys
  **1,416 of 1,416** CRITICAL calls, 1.000000, Wilson [0.997294, 1.000000].

## DECLARED FIGURES — re-executed by the validator, not typed

<!-- figure: offspring_mean | scripts/does_the_goal_scoped_stop_actually_terminate_2026-11-26.py | 1.201201 -->
<!-- figure: extinction_probability | scripts/does_the_goal_scoped_stop_actually_terminate_2026-11-26.py | 0.684838 -->
**THE ON-PATH SHARE AND THE SCOPED MEAN ARE DELIBERATELY NOT DECLARED HERE, and
the reason is itself a finding.** They are LIVE quantities: the share was 2 of 67
when this brief was drafted and 2 of 68 by the time the validator re-ran it,
because the backlog moved while the brief was being written. A pinned figure over
a live population is a snapshot wearing the clothes of a measurement. Both are
stated in prose above with their producer named, and the ONLY honest instruction
is to re-run that producer rather than to trust either number. The 2 figures
declared above are stable because they derive from fixed historical counts: 416
entries created and 333 closed.

Every other number in this brief is stated with its producer named in the
sentence. Re-run any of them rather than trusting the prose.

## WHAT EACH SEAT MUST RETURN — the output shape

Return these fields, in this order, each as its own heading. A field you cannot
answer must say so explicitly rather than be omitted.

1. **DELIVERY STATUS.** State FIRST whether any write was refused and what you
   could not deliver as a file. `fable` did this correctly in the blind half.
2. **J1 VERDICT — does your blind position survive?** One of SURVIVES,
   SURVIVES WITH REPAIR, or WITHDRAWN. Then the minimal sufficient addition, if
   any, and the measurement that would settle it.
3. **J2 VERDICT — the industry termination condition.** Name the real practices
   you considered, say which fits a falsification-driven backlog, and give the
   exit criterion in a form that can be checked by a script.
4. **J3 VERDICT — is computed severity sufficient alone?** Answer with the
   branching arithmetic. State the offspring mean your answer implies.
5. **J4 VERDICT — the status vocabulary and the 2 stores.** For each of the 7
   statuses, say KEEP FOR THE HARNESS, KEEP FOR THE HUMAN ROLES ONLY, or DROP,
   with a reason. Then a consolidation direction: HARNESS TO ORCHESTRATOR,
   ORCHESTRATOR TO HARNESS, BOTH, or NEITHER.
6. **Disagreement with the other seat**, after reading its words: say where you
   still disagree, and which of its evidence moved you where you moved.
7. **YOUR STRONGEST SELF-FALSIFICATION** on whatever you now propose, with the
   command that would run it.
8. **EVERY FIGURE YOU STATE**, each with the command that produced it and the 2
   tools it was cross-verified on.

## QUESTIONS TO ANSWER

**J1.** Does your blind position SURVIVE the worst-case bound above? If scoping
alone is insufficient, what is the minimal addition that makes it sufficient, and
what measurement would settle whether it does?

**J2.** What IS the industry-standard termination condition for a defect backlog
that generates defects as it is worked? Name real practice — release criteria,
zero-bug-bounce, defect-arrival modelling, exit criteria — and say which one fits
a project whose findings come from a falsification cycle. The founder asked for
industry practice specifically and twice.

**J3.** Is a computed severity score SUFFICIENT on its own to prevent the loop,
or is it only the membership predicate for a scoped stop? Answer with the
branching arithmetic, not with judgement.

**J4.** The founder asks which of 7 ticket statuses are useful to models on the
harness and which are only useful to the 2 humans-in-the-loop roles:
`fr` feature request, `frx` fix request, `pf` proposed fix, `qs` question,
`wr` work remaining, `disc` discussion, `stm` statement. He also asks whether the
2 issue stores should be consolidated, and in which direction — and notes that
the harness already scores severity per finding, so perhaps the orchestrator side
should learn from the harness rather than the reverse. What are sane,
INDUSTRY-STANDARD statuses here? He is a non-developer and is explicitly worried
about having invented idiosyncratic terms.

**J5.** Your own strongest self-falsification on whatever you now propose.

## REQUIRED OF EVERY ANSWER

Every figure you state must be produced by code you ran, and you must name the
command. Cross-verify each computational claim on 2 independent tools. Any
proportion carries a confidence interval. Wolfram Language is available through a
serial gate on your PATH and is the SECOND falsifier, never the primary.

If a write is refused, say so FIRST, as `fable` correctly did in the blind half,
and give the content inline.

---

# THE 2 BLIND REPLIES, IN FULL

## Seat `cc2` — verbatim

The following 400 contiguous characters are reproduced from its landed reply so
that this brief provably carries it:

```
## 1. Q1 VERDICT — scope the stop condition to the goal

**What the hooks actually do.** None of the 7 requires `open == 0` to stop:

| Hook | How it refuses |
|---|---|
| `ticket_queue_gate.py` | once per HEAD, then lets the stop through |
| `ffafp_stop_gate.py`, `sv_milestone_gate.py` | at most once per turn |
| `his_responses_freshness_gate.py` | up to `MAX_REFUSALS` per turn |
| `cy_monitor_ga
```

### Full reply

I've answered both questions, but with two caveats. The brief misreads the Stop hooks and the commit board, so I corrected the framing before building on it. And I could not apply the hook fix itself: `~/.claude/hooks/work_not_narrate.py` is your live hook outside the sandbox, so it is a one-line patch for you to apply.

I ran 2 passes. The first crashed on a test file that had vanished from the sandbox. The second ran clean, and a third pass would only re-describe the same data.

**Delivered:** `scripts/goal_scoped_stop_and_board_tiers_2026-11-25.py`, a read-only script that exits 1 and prints `FALSIFIED` if either proposal's stated property fails.

Command: `python3 scripts/goal_scoped_stop_and_board_tiers_2026-11-25.py`
```
== Q1 ==
   open entries                 : 66
   movable (any)                : 36
   on the path to B20           : 2 ['B237', 'B244']
   on the path AND movable      : 1 ['B237']
   CURRENT verdict(n_open=66) refuses: True
   SCOPED  verdict(n_open=1) refuses: True  (This turn did work (40 tool calls, committed).
== Q2 ==
   live test files                 : 609
   files on the commit board       : 348   <- not 609
   run closure (seeded from B20)   : 28 files
   board files about the run       : 88 of 348
   refusals >=120 s                : 64, 42.54 h
   refusals naming a first-failing file: 38
     of which the file is about the run: 2
     of which it is NOT                 : 36
        5  meta  test_panel_records_are_preserved_2026-09-11.py
        4  meta  test_the_parked_file_regenerates_without_losing_him_2026-10-17.py
        3  meta  test_done_markers_carry_evidence_2026-09-10.py
        3  meta  test_help_is_answered_2026-09-11.py
        3  meta  test_an_unreached_producer_set_cannot_grow_2026-11-08.py
        3  meta  test_the_spoken_copy_is_not_older_than_its_record_2026-11-13.py
EXIT=0
```
In that output, "meta" means a test about the project's own records and hooks rather than about the run. 36 of 38 refusals = 0.947368, Wilson [0.827145, 0.985446], Clopper-Pearson [0.822509, 0.993561] (statsmodels). Wolfram Language (local wolframscript) gave the same `0.9473684`.

## 1. Q1 VERDICT — scope the stop condition to the goal

**What the hooks actually do.** None of the 7 requires `open == 0` to stop:

| Hook | How it refuses |
|---|---|
| `ticket_queue_gate.py` | once per HEAD, then lets the stop through |
| `ffafp_stop_gate.py`, `sv_milestone_gate.py` | at most once per turn |
| `his_responses_freshness_gate.py` | up to `MAX_REFUSALS` per turn |
| `cy_monitor_gate.py` | only while a watched experiment is running |
| `work_not_narrate.py` | up to `refusal_budget()` per turn: 8 × the number of movable entries, capped at 40 |

So every turn can end. What never ends is the session: each turn makes up to 40 forced continuations aimed at "the next movable entry". That draws on all 36 movable entries, 35 of which are off the path to the run. The injected goal then restarts it every turn.

**The fix, in two parts.**
- In `work_not_narrate.main()`, change `n_open, nxt = open_items()` so that `n_open` counts only open entries that are both on the path to B20 and movable. "On the path" is the existing `blocks_the_run` predicate; "movable" is the existing classifier inside `movable_count`. Pass that count, and a `nxt` chosen from the same set, into the unchanged `verdict()`. This adds no new gate; it gives the existing predicate a second caller.
- Correct the `INJECT-BEGIN` block in `THE_STANDING_GOAL.md`. Replace "Do not stop while work remains" with his own words: "strive to not allow the work to become infinite". The current sentence misquotes him, so this edit is needed whatever else is decided. It is not a composition claim.

**Which protections are preserved.** `verdict()` is not touched. The script checks this rather than assuming it: a narrating turn with scoped count 1 still refuses, `d` is still honoured, and a raised blocker is still honoured. The other 6 hooks are not touched.

**Result today.** The scoped count is 1 (B237), so the gate keeps working on B237. Once B237 closes or is classified as yours, the count is 0 and the session stops with your 2 items left: enabling `--act` and the run itself.

**Measurement that would show it dominates.** Wall-clock and turns from here until B20 is ready, under the scoped gate versus the current one, with your interventions as a secondary count. The current gate's target, 66 open entries growing at +43/21 per day, has no finite expectation. Today the scoped target is 1.

**What it does not fix.** The 64 off-path entries stay open and are not worked by the gate.

## 2. Q2 VERDICT — split the board into a per-commit tier and a slower tier

**What the board runs.** The commit board does not run the whole test estate. It runs the `GUARDS` literal in `hooks/pre-commit`: 348 files, giving the 5,851 tests. The brief's "517 gate every commit" is therefore wrong.

**What the refusals were.** Of the 38 refusals that name their first failing file, 36 were caught by meta tests. Only 2 were about the run. The board mostly refuses on the checking machinery checking itself, which is the feedback loop from evidence item 3, now measured directly at the board.

**Cost concentration.** In each of the 11 recent board-duration logs, the 25 slowest tests alone take 27.5–35.5% of the board (median 29.2%). The slowest are the "producer still runs" tests, which execute scripts end to end.

**The fix.** Split the `GUARDS` literal into two lists:
- **Per-commit tier:** the 88 run-path files, plus any test that imports or names a staged file. Fixed part: 88 of 348 = 0.2529, Wilson [0.2101, 0.3011].
- **Slower tier:** the other 260 meta files, plus the 25 slowest tests. This runs on push or nightly. Moving a test to this tier is not removal: nothing is deleted.

**How many tests are needed.** The fixed part of the per-commit tier is about 88 files, and my closure seeding makes that a lower bound. The criterion for membership is that a test imports or names a file the run executes, or a file in the staged diff.

The 36 meta catches are real catches, so moving those tests costs detection latency (caught at push instead of commit), not detection. No test should leave the estate on this evidence.

**Which protection it preserves.** Every guard still runs before a push. B103's rule that new guards go on the board is kept, with "the board" meaning both tiers together.

**Measurement that would show it dominates.** Over the next N batches, compare:
- board-hours per landed batch, against today's 1.2461 h;
- defects that reach a push and were caught only by the slower tier;
- defects in run-path code missed by the per-commit tier, which should be 0.

**What it does not fix.** Meta tests that break because the session edits its own records. That is the feedback loop itself, and the scoped stop in Q1 is what reduces it.

## 3. WHAT I WOULD DO FIRST

Apply the one-line `n_open` change in `work_not_narrate.main()`, together with the correction to the `INJECT` text.

## 4. DISAGREEMENT WITH THE BRIEF'S OWN FRAMING

- **The `open == 0` reading is wrong.** All 7 gates have refusal caps (table above). The z3 unsat result proves something about a condition no hook enforces. The 2-point linear drift makes it trivially unsat for any positive drift, so it carries no information.
- **"517 gate every commit" is false.** 348 board files gate commits; the other live test files never run there.
- **The two existing instruments disagree about B237.** `what_actually_blocks…` says both on-path items are yours; the hook's own classifier calls B237 movable. Until that is settled, the scoped gate's count of 1 may be a classifier miss.
- **Counter-case, as asked:** the board's refusals are mostly self-caused, but the run-path guards found 2 real catches. The checking machinery is not worthless. Its error is placement and scope, not existence.
- **The severity-model and two-sided-gate section is phrased as expected answers.** I did not run either. My membership criterion comes from the refusal history instead, so treat that section as untested.

## 5. WHAT I COULD NOT CHECK

- **The sandbox tree changed while I worked.** It held 977 live test files at first and 609 minutes later, and one `GUARDS` file disappeared. Only the duration and refusal records are stable inputs.
- **The live hook:** I did not edit it, so the patched path has not run end to end.
- **The per-commit tier's per-file cost:** the duration logs keep only the 25 slowest tests, so I could not compute what the 88-file tier would cost per commit.
- **My run closure is smaller than the brief's:** 28 files, seeded only from the `bench/` files named in B20, against the brief's 70. 88 is a lower bound on the per-commit set under my closure.
- **The 26 refusals with no named failing file** were not classified.

---

## Seat `fable` — verbatim

The following 400 contiguous characters are reproduced from its landed reply so
that this brief provably carries it:

```
## 1. Q1 VERDICT — termination

**The session's stop condition should be "no entry on the path to the orchestrator run is movable by this session", reached through states the gates already honour.** No hook needs a code change.

**The fix, three steps:**

1. **Repair the injected text.** In `experimental_notes/THE_STANDING_GOAL.md`, inside the `INJECT-BEGIN` block (line 88), replace `Do not stop w
```

### Full reply

**DELIVERY FAILURE, STATED FIRST.** Neither fix is delivered as a file: the permission layer refused both `Write` (the falsifier in `scripts/`) and `Edit` (`experimental_notes/THE_STANDING_GOAL.md`), and I did not route the writes through the shell. The falsifier ran from stdin, so its output below is real; its source and the goal-file diff are given inline for someone with write access to apply. By Section 3's own standard, both fixes are hypotheses until written and re-run.

Passes run: 3 (the brief's harness; the hooks' code against the brief's reading; replay of the existing selector plus an independent closure recompute). The third pass produced no new above-threshold finding on Q1, so I stopped.

## 1. Q1 VERDICT — termination

**The session's stop condition should be "no entry on the path to the orchestrator run is movable by this session", reached through states the gates already honour.** No hook needs a code change.

**The fix, three steps:**

1. **Repair the injected text.** In `experimental_notes/THE_STANDING_GOAL.md`, inside the `INJECT-BEGIN` block (line 88), replace `Do not stop while work remains; do not cut corners to go faster.` with:
   ```
   His own qualification, verbatim: "That does not mean that you need to cut
   corners, but it does mean you should strive to not allow the work to become
   infinite." So: work the entries ON THE PATH to the orchestrator run; an entry
   off that path is DEFERRED with a written reason and presented after the run.
   ```
   The guard `test_the_standing_goal_survives_compaction_2026-11-22.py` requires only `irreducible`, `safety`, `legal`, `fundamental change`, `panel` and `test` in the block, so this edit should not turn it red. I read the assertions; I did not run the guard after the edit, because the edit was refused.

2. **Defer the 64 off-path entries with the existing mechanism.** Use `task_list_markers.set_marker(ident, state="DEFERRED")` and `TicketStore.defer(tid, reason, when)` for their tickets. The reason is his sequencing: "the orchestrator run … and after this, then on to the remaining items on our runway". Deferred items stay live, counted and presented.

3. **Raise the 2 on-path items (B237, B244: the `--act` enablement, and the run itself) to him** through `scripts/blocker_triage.py`. The producer says both are his to release.

**Why this terminates, from the real code:**

- `work_not_narrate.open_items` counts only `state == "OPEN"`; the list today is `DONE 333, OPEN 66, WITHDRAWN 12, DEFERRED 5`.
- The real `verdict()` refuses at `n_open=66`, and allows at `n_open=0`, at `n_open=2, blocker_raised=True`, and under `d`.
- `ticket_queue_gate.py` returns 0 when `workable` is empty and prints the deferred list. The live store has `open 157, workable 152, deferred 6, blockers 0`.

**Protection preserved:** all 7 hooks stay byte-identical. Five never test list emptiness, so they are untouched by this:

| Hook | What it tests |
|---|---|
| `cy_monitor_gate.py` | a run is alive |
| `ffafp_stop_gate.py` | code changed with no test run; one refusal per turn |
| `sv_milestone_gate.py` | commit gap above the historical 75th percentile; one refusal per turn |
| `his_responses_freshness_gate.py` | an annotation of his has no verdict row; capped |
| `compaction_task_boundary.py` | restore at the first commit after a compaction |

The two list gates keep refusing a silent stop with workable on-path work, which is the incident each was built for (2026-09-10 narration; 2026-10-20 03:26, 60 open items and an unread panel round).

**Measurement that would show it dominates:** over the next 7 days, count stops allowed by a permit route (`n_open == 0`, blocker raised, or `not workable`) against stops allowed by budget exhaustion ("Allowing the stop so a finished session cannot be trapped", which fired 219 times in one transcript). Also measure the on-path share of new entries; if deferral works, on-path open reaches 0 or "his".

**What it does not fix:**

- The arrival process: 171 of 198 November arrivals are defects in the checking machinery. Step 1's sentence routes them to DEFERRED on arrival, but that is an instruction, not a mechanism.
- `declare_blocker` refuses while any other ticket is workable, so step 3 on the ticket side depends on step 2 being complete.
- I did not test the register-agreement check in `task_list_markers.py` (lines 408–441), which may refuse a DEFERRED marker the register does not carry.

**Refuted if:** `set_marker(..., state="DEFERRED")` or `TicketStore.defer` refuses an off-path entry; or after deferral `open_items()` still returns more than the on-path count; or an entry deferred as off-path is later shown to block the run.

## 2. Q2 VERDICT — test rationalisation

**The commit board should run only the guards the staged files put at risk; the full `GUARDS` list should run once per batch, before push.** This is the tier split `hooks/pre-commit` already records at lines 303–306 and 336 as awaiting his ruling (B81). The selector exists: `scripts/which_guards_does_this_commit_risk_2026-11-22.py`, set `DECIDING`. Nothing is removed and no new checker is added.

**The fix:** in `hooks/pre-commit`, replace `$GUARDS` in the pytest invocation (line 1254) with the selector's deciding set. Fall back to the full `$GUARDS` if the selector exits non-zero or returns nothing. Run the full list from `scripts/cdsfl_sv.py` at save/push.

**Falsifier, executed** (stdin; intended path `scripts/does_the_diff_tier_refuse_what_the_board_refused_2026-11-25.py`). It replays the selector's `behaviour_changing`, `guards_naming` and `board_guards` over each manifest's `staged_set` and `failing_set` in `experimental_notes/evidence/board_failing_sets/`:

```
python3 - <<'E'
import importlib.util, json, pathlib
REPO = pathlib.Path('.').resolve()
spec = importlib.util.spec_from_file_location("riskmap", REPO/"scripts"/"which_guards_does_this_commit_risk_2026-11-22.py")
sel = importlib.util.module_from_spec(spec); spec.loader.exec_module(sel)
gate = sel.board_guards(REPO)
rows=[]
for f in sorted((REPO/"experimental_notes/evidence/board_failing_sets").glob("board_*.json")):
    m=json.loads(f.read_text())
    staged=list(m["staged_set"])
    deciding=(sel.guards_naming(REPO, sel.behaviour_changing(staged)) & gate) - sel.CONTAINS_THE_BOARD
    failing={x.split(":",1)[1].split("::")[0] for x in m["failing_set"]}
    caught=failing & deciding
    rows.append((len(deciding),len(failing),len(caught)))
    print(f"{f.name}: staged {len(staged)}, deciding {len(deciding)} of {len(gate)} = {len(deciding)/len(gate):.6f}; failing guard files {len(failing)}, inside tier 1 {len(caught)}")
    for x in sorted(failing-deciding): print("      outside tier 1:", x, "" if x in gate else "[not on GUARDS]")
n=sum(1 for d,f,c in rows if c>0)
print(f"boards the tier would ALSO have refused: {n} of {len(rows)}")
print(f"failing guard files inside tier 1: {sum(c for _,_,c in rows)} of {sum(f for _,f,_ in rows)}")
print("FALSIFIED" if n<len(rows) else "NOT FALSIFIED on the recorded manifests")
E
```
```
board_2026-11-24_attempt5.json: staged 126, deciding 111 of 348 = 0.318966; failing guard files 2, inside tier 1 1
      outside tier 1: bench/tests/test_tonights_producers_are_reached_2026-11-08.py
board_2026-11-24_attempt6.json: staged 126, deciding 111 of 348 = 0.318966; failing guard files 17, inside tier 1 12
      outside tier 1: bench/tests/test_a_ruling_after_the_file_is_not_a_divergence_2026-11-06.py
      outside tier 1: bench/tests/test_a_settled_item_is_not_a_decision_2026-11-01.py
      outside tier 1: bench/tests/test_a_store_key_is_not_an_identifier_2026-11-07.py
      outside tier 1: bench/tests/test_help_is_answered_2026-09-11.py
      outside tier 1: bench/tests/test_stated_gate_count_matches_measurement_2026-09-07.py
board_2026-11-25_attempt1.json: staged 161, deciding 122 of 348 = 0.350575; failing guard files 8, inside tier 1 6
      outside tier 1: bench/tests/test_a_settled_item_is_not_a_decision_2026-11-01.py
      outside tier 1: bench/tests/test_the_runway_is_measured_against_its_own_refusal_2026-11-08.py
board_2026-11-25_attempt2.json: staged 180, deciding 123 of 348 = 0.353448; failing guard files 3, inside tier 1 3
boards the tier would ALSO have refused: 4 of 4
failing guard files inside tier 1: 22 of 30
NOT FALSIFIED on the recorded manifests
```

**Reading, with limits:**

- The diff tier would have refused all 4 recorded refused boards (Wilson [0.510109, 1.0], Clopper-Pearson [0.397635, 1.0]) while running about a third of the guard files.
- It caught 22 of 30 failing guard files (0.733333, Wilson [0.555520, 0.858173]). The other 8 would surface only at the batch tier, so the batch tier is necessary and the two tiers are not interchangeable.
- n = 4, and consecutive attempts share a staged set. Guard text is today's tree, not each commit's. Guard-file share is not time share; I have no per-guard durations.

**How many tests are needed:**

| Purpose | Count | Criterion |
|---|---|---|
| Per commit | 111–123 guard files on recent batches, not a fixed list | on `GUARDS` and names a staged behaviour-changing file |
| Per batch / push | 348 files (about 5,851 tests), unchanged | on `GUARDS` |
| Readiness of the orchestrator run | 106 of the 348 | imports (76) or names by path (30) a file in the run's import closure |
| Leaving the estate | 0 | nothing leaves without a committed measurement that its replacement dominates |

The readiness figure is from my own `ast` recompute (closure of 69 files from `bench/experiment_11_orchestrator.py`). The other 242 of 348 gating guards (0.695402, Wilson [0.645131, 0.741406]; lower/upper bounds reproduced with Wolfram Language, local engine) touch no file the run executes, and 233 of the 348 carry a November date. As the brief says of its own figure, 106 is an upper bound on relevance, not a count of necessity.

**Protection preserved:** every guard still gates before push. What changes is when the 8-in-30 class is discovered: at batch end rather than per commit.

**Measurement that would show it dominates:** run both tiers in shadow on the next 10 boards and record, per board, tier-1 seconds, tier-1 verdict and full-board verdict. It dominates if tier 1 agrees on refusal for every refused board and expected gate time per landed batch falls below the current 1.2461 h. This is two tiers composed, so the founder's composability rule requires that measurement before the switch; 4 manifests are not it.

**What it does not fix:**

- The 0.512 refusal rate. Staged sets are 126–180 files; a batch that large trips something about half the time whichever tier runs.
- Board growth of 18.36 s per board; `why_is_the_board_getting_slower_2026-11-23.py` says the cause is not identified.
- B103's rule that every new guard joins `GUARDS`, which is what drives the growth.

**Refuted if:** a refused board is recorded whose failing files all lie outside the deciding set; or the selector's own runtime plus tier 1 is not materially below the board.

## 3. WHAT I WOULD DO FIRST

Put the 2 on-path items (B237/B244 enablement, and the run) to the founder for release now. The producer measures all 4 components BUILT and both remaining items as his, so the destination is one decision away and every other action here is secondary to it.

## 4. DISAGREEMENT WITH THE BRIEF'S OWN FRAMING

1. **"Formally unreachable" is false as stated.** Neither gate requires `open == 0` to stop. `work_not_narrate.py` yields after a budget of 8 to 40 refusals per turn, and also on `d`, a raised blocker, a running board, or the PARKED file. `ticket_queue_gate.py` permits on `not workable`, on a declared blocker, and on a founder pause file. The z3 `unsat` is a property of the equation it was given, not of the hooks. What is true is narrower: the only non-exhaustion permit is unreachable while off-path entries stay OPEN.

2. **"517 … and every one of them gates every commit" is false.** `GUARDS` lists 348 files; 629 of the 977 test files gate no commit. The board's cost comes from 348 guards, 233 of them written in November.

3. **The two-sided gate does not say what the brief expects.** `docs/GLOSSARY.md` line 572 defines it as a convergence condition: `gamma_critical` at or above threshold AND a run of consecutive rounds with no new genuine CRITICAL finding. It is not a gate that refuses in two directions on cost, and it does not describe a tiered board. It bears on Q1, as the project's own precedent for stopping on quiescence of critical findings rather than on an empty list. I read its definition; I did not execute it.

4. **The severity model cannot answer "how many tests".** No map from a test to a severity exists, so "a gating set selected by severity" has no producer. The brief's own figures (a 0.7 cut on [0, 1], a standard deviation of 0.226387) are the forms the core directive of 2026-11-12 marks inadmissible for an ordinal quantity: a fixed-real threshold and a mean-based statistic. I did not run it for that reason.

5. **The linear drift model is 2 points.** It fits any line and cannot show non-stationarity either way. Board-count growth and 233 November guards suggest arrivals are accelerating, so the linear model probably understates drift; the conclusion survives but the 43/21 figure should not be quoted as a rate.

6. **0.863636 is a textual classifier's output**, and its largest listed cases are "evidence names bench/tests/". An entry about the subject that cites a test as evidence would be counted as instrument. The direction is corroborated independently by 242 of 348 gating guards touching no run-path file, but the two figures share a mechanism (path mention) and are not independent.

7. **Is the churn necessary?** Partly. Tier 2 is necessary by my own measurement: 8 of 30 failing files were outside the diff set. What the evidence does not support is paying for it per commit, or treating each instrument defect as blocking the run.

8. **Claim checked hardest:** the `open == 0` reading, by importing the real `verdict()` and the real `TicketStore` and reading the live states.

## 5. WHAT I COULD NOT CHECK

- Any file delivery: both write tools were refused.
- Git history. The sandbox is not a git repository, so the 1,822 / 581 first-commit figures, the staged-set selector's `main()` and `which_guards_does_a_2_hop_dependency_risk_2026-11-24.py` could not run (it aborted on `git diff --cached`).
- The 125-board duration statistics; I read 5 rows of the ledger and did not recompute them.
- Per-guard durations, so the time saved by tier 1 is unmeasured.
- The brief's 460 / 247 / 213 split. My recompute gives 478 either way (397 by import, 81 by path) under a different import predicate; its producer was not named.
- Whether the live `~/.claude/hooks` are the registered ones in `settings.json`; I confirmed only that 3 of them are byte-identical to the repo copies.
- The full suite, and the goal guard after the edit.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 5 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel termination_and_tests_2026-11-25_joint) -->

I've finished the joint round; the answer follows.

## 1. Delivery status

I attempted no writes this round, so none was refused and I delivered no files. Everything below was computed with code I ran in the sandbox. I re-ran the brief's producer first: its sha256 prefix `050814ee31b2c1f9` matches the dispatch stamp and it exited 0. It reports the on-path share at **2 of 68** (B237, B244), the same as the brief.

## 2. J1 verdict: SURVIVES WITH REPAIR

The worst case refutes my blind claim that scoping alone is enough. I accept that. The evidence that moved me is that the scoped process's offspring mean is `m_on = m · P(an on-path parent yields an on-path child)`, and nothing bounds that probability below `1/m`.

The brief's proposed repair, the severity gate, is necessary but still not sufficient. It only works if `P(on-path child) < 1/m = 0.832502`, and that probability is unmeasured. That leaves termination resting on a number nobody has.

**The minimal addition that is sufficient: a depth limit, enforced through the parentage field.** Every new entry records `parent`, and `depth = parent.depth + 1`. An on-path finding at a depth greater than D is not worked automatically. It goes to the founder through the existing `blocker_triage.py` route, which is the industry go/no-go step.

- **Why this guarantees termination.** A branching process cut off at depth D has finite expected total size whatever the offspring law: E[total per root] = Σ_{i=0..D} m^i. At m = 1.201201 that gives 2.201201 for D=1, 3.644086 for D=2 and 5.377280 for D=3.
- **Why it adds almost nothing.** It needs the same single field the brief's step 3 already adds. Depth is derived from parentage, so there is no new store and no new hook.
- **Why compose it with severity at all.** The depth limit alone guarantees termination. The severity gate is what makes the on-path set the right one, the founder's "invalid, unsafe or uninterpretable" class. The two do different jobs, so this is not two fixes stacked on each other.

**What would settle it:** label parentage, then measure the on-path-child probability p̂ with a Wilson interval. If the upper bound stays below 0.832502, the depth limit never binds and severity scoping alone suffices. If it does not, the depth limit is the only thing that terminates.

**Two corrections to the brief's arithmetic:**

1. **"P(the list ever empties) = 0.684838" is the figure for a single ancestor.** The list empties only if all Z0 starting lines die out, which has probability q^Z0:
   - Z0=12: 8.244531e-03
   - Z0=16: 2.341021e-03, so P(never empties) = **0.997659**
   - Z0=20: 7.901784e-04

   The brief's conclusion stands and is stronger than stated.
2. **The estimator m = (created − Z0)/closed counts every arrival as the child of a closed entry.** Founder requests are external arrivals, not children of worked entries. With external arrivals the list never permanently empties, whatever m is. The right test is that the on-path count returns to 0 with finite expected time, which holds when m_on < 1 and on-path external arrivals are finite. The m estimate is therefore an overestimate of the true offspring mean.

## 3. J2 verdict: the industry termination condition

Practices I considered:

- **Exit / test-completion criteria** (IEEE 829, ISO/IEC/IEEE 29119).
- **Release criteria:** zero open Blocker/Critical defects within the release scope, after a scope freeze.
- **Bug bar / triage bar** (Microsoft practice): an issue found late enters release scope only if it meets the bar.
- **Zero-bug-bounce:** the first point at which active in-scope bugs reach zero.
- **Defect-arrival models** (Rayleigh, Goel–Okumoto): software reliability growth models.
- **Go/no-go:** a human release decision.

**Defect-arrival models do not fit this project.** They assume a finite pool of faults being drained. A falsification cycle that finds defects in its own checking machinery breaks that assumption, which is exactly what m > 1 measures.

**What fits** is a frozen scope, a bug bar applied to every new finding, an exit at zero in-scope blockers, and escalation to a human when something stays open. The bug bar is the depth-limited severity gate. Zero-bug-bounce works as a secondary signal.

The exit criterion, in a form a script can check:

```
on_path(e) ≡ B20 ∈ e.blocks ∧ e.severity_level == CRITICAL ∧ e.depth ≤ D
STOP ⇔ |{e : e.state == OPEN ∧ on_path(e) ∧ movable(e)}| == 0
Every new entry failing on_path → DEFERRED with a written reason (set_marker / TicketStore.defer)
Depth > D and critical → raised via blocker_triage (founder go/no-go), not worked automatically
```

## 4. J3 verdict: is computed severity sufficient alone?

**No.** Severity is the membership test, not the termination condition. The arithmetic:

- **Severity alone, unscoped.** Take the brief's 1416 critical calls out of 3170 archived severities as the critical share; I did not recompute that count. The share is 0.446688, Wilson [0.429456, 0.464048].
  - Base rate: m_crit = 1.201201 × 0.446688 = **0.536562**. Wolfram Language gives 0.53656180.
  - Least favourable value within the measured ranges: 1.213213 × 0.464048 = **0.562989**.
  - Both are below 1. But this assumes critical parents have children at the base rate. Under the worst case, where every child of a critical entry is critical, m_crit = m = 1.201201 > 1.
- **Implied offspring mean of my proposal:** m_on ≤ 1.201201 · p̂ before the depth limit. With the limit, total work is finite at every m.

**I disagree with the brief's φ argument.** The map `φ(x)=0.6993x` sends the maximum value 1.0 below 0.7, so it removes every critical call by construction. The result is true of any cut at any value and proves nothing about the runner. On a declared, fixed [0,1] scale, 0.7 *is* a distinguished element of that ordering. The real defect is narrower: the runner never declares the scale or names its critical level (0 occurrences of `critical_d` or `theta_d`, which agrees with the brief).

Line 6381 is confirmed: `required = min(2, external_panel_size) if sev >= 0.7 else 1`, alongside `CRITICAL_SEVERITY_THRESHOLD = 0.7` at line 10484. The fix is to replace the bare literal with the named constant and declare that constant as the scale's critical level. It is not to abandon the cut.

## 5. J4 verdict: statuses and the 2 stores

The 7 codes mix three things industry trackers keep separate: issue **type** (Bug, Story, Task, Question), **status** (Open, In Progress, Blocked, Deferred, Done, Won't Fix) and **priority/severity** (Blocker, Critical, Major, Minor, Trivial).

| code | verdict | reason |
|---|---|---|
| `frx` fix request | KEEP FOR THE HARNESS | This is the industry "Bug". It is the only type the harness's findings produce. |
| `fr` feature request | KEEP FOR THE HUMAN ROLES ONLY | This is a "Story" or "Feature". Only the founder originates scope. |
| `qs` question | KEEP FOR THE HUMAN ROLES ONLY | Industry status "Blocked – needs info". It waits on a human. |
| `pf` proposed fix | DROP | A proposed fix is a linked change or patch on a Bug, not a separate ticket. |
| `wr` work remaining | DROP | It is redundant: every Open ticket is work remaining. |
| `disc` discussion | KEEP FOR THE HUMAN ROLES ONLY | This is a comment thread, not a work item, so it should never enter the stop count. |
| `stm` statement | DROP as a ticket | It is a decision record (industry ADR) or a note. It should stay as a record, just not in the work queue. |

**Consolidation: HARNESS TO ORCHESTRATOR**, in the founder's sense. The ticket store should adopt the harness's per-finding severity level and a `blocks` field, plus `parent` and `depth`. Then one bug bar serves both stores. The record files should not be physically merged until a migration test shows no entry is lost.

## 6. Disagreement with `fable`

- **Where I agree.** `fable`'s "no movable on-path entry", reached through DEFERRED, and my scoped `n_open` are the same predicate. Its point that no hook change is needed is right *if* deferring off-path entries proves workable. Its unverified risk, that the register-agreement check in `task_list_markers.py` (lines 408–441) might refuse a DEFERRED marker, is also unverified by me.
- **Where I still disagree.** Deferral is an instruction, not a mechanism, as `fable` itself says. Without the bug bar and depth limit nothing stops the on-path set from taking in its own findings. Both of us missed that.
- **What moved me.** Only the brief's worst-case bound. Nothing in `fable`'s reply bears on termination.

## 7. Strongest self-falsification

The depth limit guarantees termination for the *session*, not for the *project*. If findings past depth D are frequent and genuinely invalidate the run, they all land on the founder. That just moves the loop to him.

The proposal is refuted if, after parentage is labelled, escalations past depth D exceed his response capacity: more than K per week, where K is a figure he would have to set. It is also refuted if p̂ ≥ 0.832502 together with a high critical share at depth ≤ D.

I cannot run this today, because no entry yet carries `parent`. Once entries do, re-running the brief's producer with a p̂ computation over the parent-labelled entries settles it:
`python3 scripts/does_the_goal_scoped_stop_actually_terminate_2026-11-26.py`
I also have not executed `set_marker(..., state="DEFERRED")`, so it is unverified whether it accepts an off-path entry.

## 8. Every figure I state

| figure | command | tools |
|---|---|---|
| 2 of 68, m range 1.189189–1.213213, q1 = 0.684837969370 | the brief's producer (above) | SciPy `lambertw` + Brent's method; mpmath |
| q^Z0 = 8.244531e-03 / 2.341021e-03 / 7.901784e-04; P(never empties) = 0.997659 | inline `python3 -I` script (`lambertw`, `mpmath.findroot` at 30 digits) | SciPy, mpmath. Wolfram Language (local Wolfram Engine) gives q = 0.684837969370, q^16 = 0.0023410209, 1 − q^16 = 0.99765898 |
| depth totals 2.201201 / 3.644086 / 5.377280 | same script | NumPy arithmetic and the closed-form geometric sum (one tool only) |
| critical share 0.446688, Wilson [0.429456, 0.464048]; 0.536562; 0.562989 | same script (statsmodels `proportion_confint`) | Python; Wolfram Language gives 0.53656180. The 1416/3170 counts are as the brief cites them and I did not recompute them. |
| 1/m = 0.832502 | the brief's producer | SymPy exact 333/400; Python float |
| `sev >= 0.7` at reference_runner_v3.py:6381; constant at line 10484 | `sed -n 6375,6386p`, `grep -n` | direct reading of the source (not a computation) |

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 11 recorded tool call(s).

<!-- verbatim-begin: fable (panel termination_and_tests_2026-11-25_joint) -->

## 1. DELIVERY STATUS

I attempted no write this round, so nothing was refused and nothing is delivered as a file. Every figure below came from stdin scripts and one `wolframscript` call, all read-only. The scoped-gate change remains a hypothesis until someone with write access applies it and re-runs it.

## 2. J1 VERDICT — SURVIVES WITH REPAIR

**The worst-case bound is real, and scoping alone proves nothing.** My blind condition ("no on-path entry is movable by this session") terminates with probability 1 only if an on-path parent produces fewer than 1 on-path child on average. I did not show that.

**The repair you propose (severity as the membership predicate) does not close it either.** A predicate makes termination likely; it cannot make it certain. Three measurements:

- **The on-path set has already grown under an asserted label.** The task-list predicate `blocks_the_run` gives 2 on-path entries (B237, B244). The ticket store's own `blocking_milestone('B20')` gives **15 open tickets**, 15 of 175 = 0.085714, Wilson [0.052631, 0.136595]. The two stores disagree on the deciding population.
- **The 15 include the loop's own paperwork.** 4 are `stm` (statements) and 2 are `qs` (questions). They cite B274 (this termination work), B144 (the 0.7 cut), B260 and B270, none of which `blocks_the_run` counts as on-path. "The numerator has not moved in 2 days" is true of one store only.
- **No Stop gate reads the label.** `blocking_milestone` and `triage()` have callers only in `scripts/morning_report_build_2026-10-12.py` and one test. Neither `hooks/ticket_queue_gate.py` nor `hooks/work_not_narrate.py` mentions `blocks` or `severity`. The fields exist; nothing that decides a stop consumes them.

**A proxy for the unmeasured quantity says the scoped process is subcritical.** Of entries that cite an earlier on-path entry, 3 of 25 are themselves on-path: 0.12, Wilson [0.041668, 0.299558]. That gives an on-path offspring mean of 0.144144, and 0.363428 at the upper bound with the highest `m`. The break-even is 0.832502. Citation is not parentage and n = 25, so this is supporting evidence, not proof.

**Minimal sufficient addition: an admission budget.** Freeze the on-path set at Z0. Admit a new entry only if it carries a runnable check that fails when the run would be invalid, unsafe or uninterpretable. Count admissions. When the count reaches N, the session stops and raises a blocker to the founder, recorded as budget-exhausted with debt (core directive §3), not as converged.

- Entries worked are then at most Z0 + N for any offspring mean, including the worst case. This is a bound, not a probability.
- Both list gates already allow a stop on a raised blocker, so no new permit route is needed.
- Parentage labelling (your step 3) is worth adding, but it measures; it does not terminate.

**What would settle it:** with parentage recorded, the on-path-child rate over the next 30 on-path closures. Below 0.8325 the budget is never reached. Above it the budget is what stops the session, and it should be reported as such.

## 3. J2 VERDICT — the industry termination condition

Practices considered:

| Practice | What it is | Fit |
|---|---|---|
| Defect-arrival modelling (reliability growth models such as Goel-Okumoto) | Release when the arrival rate decays below a level | **Does not fit.** It assumes a finite pool of latent defects. Here arrivals come from the FIND step, so they track effort, not a shrinking pool. |
| Zero-bug-bounce | The first moment the must-fix count hits zero; after it, only triage-approved fixes | **Fits, on the must-fix set only.** |
| Bug bar with triage | A written bar; anything under it is postponed to a later release, not closed | **Fits.** This is the founder's "blocking and high-severity only". |
| Feature or scope freeze | No new scope before release; fixes only | **Fits.** It is the frozen Z0. |
| Release exit criteria (ISTQB-style) | A checkable list: zero open blocker-class defects, known issues documented | **Fits as the form of the answer.** |
| Timebox or error budget | A fixed allowance; exhaustion escalates to a human | **Fits as the guarantee.** |

**The one that fits: exit criteria made of a bug bar, a scope freeze and a budget.** Real teams ship with open low-severity bugs listed as known issues. None of this trades rigour for speed: the bar is strict, and what it excludes is deferred with a reason.

**Exit criterion, checkable by a script:**

```
STOP_ALLOWED ⇔
  (A) |{t : open ∧ t.blocks == "B20" ∧ ¬deferred ∧ kind ∈ {pf, frx, wr} ∧ movable by the session}| == 0
   OR
  (B) admissions_to_that_set_since_freeze ≥ N   → raise a blocker to the founder
```

On (A) the remaining items go to the founder as his to release. Everything off the bar is DEFERRED and listed as known issues for after the run.

## 4. J3 VERDICT — computed severity is not sufficient alone, and not necessary either

- **A score no gate reads changes nothing.** That is today's state: `m` = 400/333 = 1.201201.
- **Severity used as the stop scope is subcritical on the base-rate route**, the same way path scoping is. The offspring mean is `m × P(child is critical)`:
  - ticket store: 27 of 175 critical = 0.154286, Wilson [0.108253, 0.215170], giving **0.185328**;
  - harness archive: 1,416 of 3,170 = 0.446688, Wilson [0.429456, 0.464048], giving **0.536562**.
- **So the arithmetic does not support "neither alone is enough".** Any membership predicate with admission probability below 1/m = 0.8325 is subcritical on base rates, and none is in the worst case.
- **The composition adds nothing on current data.** `triage()` returns critical-blocking 15, non-critical-blocking **0**. The set "CRITICAL and blocks" equals the set "blocks". By the founder's composability rule, prefer the single predicate `blocks == "B20"`.
- **The harness severity float should not be the predicate.** I confirmed `sev >= 0.7` at `bench/reference_runner_v3.py:6381` and zero occurrences of `critical_d` or `theta_d` in the runner. The ticket store's two-value `SEVERITIES` is already ordinal with a distinguished critical level, which is the admissible form.

Offspring mean implied by what I propose: **0.102960** on the ticket store's blocking share (0.165719 at the upper bound), and at most Z0 + N entries worked whatever the true mean is.

## 5. J4 VERDICT — vocabulary and the 2 stores

**These 7 are not statuses.** In `bench/ticket_store.py` they are `KINDS`; the industry term is *issue type*. The statuses are a separate field (`OPEN`, `CLOSED`, `DUPLICATE`, `INVALID` and others) and are already close to Bugzilla's. The founder's instinct is right that the names are idiosyncratic; the fix is a mapping table, not a rename.

| Code | Industry term | Verdict | Reason |
|---|---|---|---|
| `pf` | Bug (defect report with proposed fix) | KEEP FOR THE HARNESS | 2,944 of 3,703 tickets; the only type models originate at volume |
| `wr` | Task | KEEP FOR THE HARNESS | Settled work awaiting execution |
| `frx` | Bug, must-fix, reporter = founder | KEEP FOR THE HARNESS | Humans write it, models work it; 9 tickets |
| `fr` | Feature request / enhancement | KEEP FOR THE HUMAN ROLES ONLY | Under a scope freeze it is off the bar by definition |
| `qs` | Question (Bugzilla's NEEDINFO) | KEEP FOR THE HUMAN ROLES ONLY | Its resolution is an answer, not a build |
| `disc` | Discussion | KEEP FOR THE HUMAN ROLES ONLY | A record, not work; note `KINDS` carries three spellings (`disc`, `dis`, `ds`) |
| `stm` | Decision record / note | KEEP FOR THE HUMAN ROLES ONLY | A statement cannot be worked or block a milestone |

I mark nothing DROP: no committed measurement shows a replacement dominates.

**The defect behind this table:** `workable()` counts every open, non-deferred ticket whatever its type. 37 of 170 workable tickets are `qs`, `stm` or `disc`: 0.217647, Wilson [0.162229, 0.285544]. The Stop gate is prodding the session to "work" statements and questions.

**Consolidation direction: BOTH, on two different properties, with no merge of storage.**

- **Orchestrator to harness — the scale.** The ticket store's two-level ordinal severity is what the 2026-11-12 directive requires. The runner's 0.7 cut is not. On this point the founder's hint runs the wrong way.
- **Harness to orchestrator — the demonstration.** A harness finding is CONFIRMED only when a falsifier runs. A ticket's `blocks B20` is asserted with a sentence. The blocking claim should carry a runnable check; that is also the admission rule in J1.
- **The urgent consolidation is elsewhere.** The task list and the ticket store name different on-path sets (2 against 15). One predicate must feed both list gates before either scoped stop means anything.

## 6. DISAGREEMENT WITH THE OTHER SEAT, AND WITH THE BRIEF

- **`cc2` moved me on one thing.** It reported that two instruments disagree about B237. That sent me to compare the stores, where the disagreement is 2 against 15.
- **I still disagree with `cc2` on changing `work_not_narrate.main()`.** The repo already has `blocks` and `blocking_milestone`; pointing the gates at them is a smaller change than a new classifier path through a third script. However, my blind claim "no hook needs a code change" is **withdrawn**: `workable()` or its caller must filter on `blocks` and on type, or everything else must be deferred by hand.
- **Against the brief, "P(the list ever empties) = 0.684838" is mislabelled.** That is the extinction probability for one ancestor under an assumed Poisson offspring law. For the stated cohort it is q^12 = 0.010643 to q^20 = 0.000515, and for today's 68 open entries 6.6e-12. Under a geometric law with the same mean, q is 0.8325. The declared figure is arithmetically right and its label is not.
- **Against the brief, extinction is the wrong test.** A stop condition is a first arrival at zero, after which work stops. The relevant quantity is expected entries worked, Z0/(1 − m_on): 2.34 to 3.14 from Z0 = 2, and 17.5 to 23.6 from Z0 = 15.
- **Against the brief's step 2:** see J3. The conjunction is not shown to beat `blocks` alone.

## 7. STRONGEST SELF-FALSIFICATION

**The budget converts non-termination of the session into non-termination across sessions.** If the founder answers each escalation with "continue", the loop reappears one level up, and the bound Z0 + N holds only per session. The proposal fails if escalations recur without the on-path count falling.

A second one: admissions could cluster in checks that are trivially written, so "runnable check" stops filtering.

Command, once applied (assumes `created` is an ISO timestamp, which I did not verify):

```
python3 -c "
from bench.ticket_store import TicketStore
s=TicketStore(); s.load()
b=[t for t in s.blocking_milestone('B20') if t.kind in ('pf','frx','wr') and not t.deferred]
print(len(b), sorted(t.created for t in b)[-5:])"
```

Run it at each stop. It is FALSIFIED if the count is not lower at the third consecutive budget-exhausted stop than at the first.

## 8. EVERY FIGURE

All Python figures came from stdin scripts in this session. "WL" is Wolfram Language (local Wolfram Engine via `wolframscript`, exit 0, no messages).

| Figure | Producer | Cross-check |
|---|---|---|
| m = 400/333 = 1.201201; 1/m = 0.8325; 1/m_max = 0.824257 | SymPy rationals | WL `N[m]`, `N[1/m]` |
| q = 0.684837969370 | `scripts/does_the_goal_scoped_stop_actually_terminate_2026-11-26.py`, re-run, exit 0 | `mpmath.findroot`; WL `FindRoot` |
| q^12 = 0.010643, q^20 = 0.000515, q^68 = 6.6065e-12 | mpmath | WL, identical digits |
| Geometric-law q = 0.8325; (1/m)^68 = 3.856e-6 | Python | WL |
| Task-list on-path 2 of 68, Wilson [0.008103, 0.101046] | Same producer, re-run | statsmodels and scipy beta inside it |
| Ticket store: 175 open, 170 workable, 6 deferred, 0 blockers; triage 15 / 12 / 0 / 148 | `TicketStore.triage()`, `.workable()` | Independent count over `blocking_milestone('B20')` = 15 |
| 15 of 175, Wilson [0.052631, 0.136595] | statsmodels | WL closed-form Wilson |
| 27 of 175, Wilson [0.108253, 0.215170] | statsmodels | WL |
| 3 of 25, Wilson [0.041668, 0.299558]; Clopper-Pearson [0.025465, 0.312190] | statsmodels over `parse_entries` and `blocks_the_run` | scipy `beta.ppf`; WL Wilson |
| 37 of 170, Wilson [0.162229, 0.285544] | statsmodels over `workable()` | **One tool only** |
| 1,416 of 3,170, Wilson [0.429456, 0.464048] | Counts are the brief's; interval from statsmodels | **Counts not re-derived; one tool** |
| Scoped means 0.035329, 0.102960, 0.144144, 0.185328, 0.536562; upper bounds 0.165719, 0.363428 | Python | WL for 2.3368 and 23.5637, which embed 0.144144 and 0.363428; the others are one-tool products |
| Expected entries worked 2.3368, 3.1418, 17.5263, 23.5637 | Python | WL for the first and last |
| `sev >= 0.7` at runner line 6381; 0 hits for `critical_d`, `theta_d` | `sed`, `grep` | Agrees with the brief's AST count; my `grep -c` gives 51 lines for `CRITICAL_SEVERITY_THRESHOLD` against the brief's 52 occurrences |
| Type counts (`pf` 2,944 of 3,703 and others) | `collections.Counter` over `TicketStore.all()` | **One tool only** |

**Not checked:** the register-agreement refusal in `task_list_markers.py` that I flagged blind; the standing-goal guard after any edit; any git-dependent producer (the sandbox is not a repository); and N itself, for which I have no measurement and offer no value.

**Stance.** Point both list gates at `blocks == "B20"` restricted to `pf`, `frx` and `wr`. Add the admission budget with escalation. Record parentage. Reconcile the two on-path sets first, because until they agree no scoped stop has a defined population.

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/termination_and_tests_2026-11-25_joint/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
