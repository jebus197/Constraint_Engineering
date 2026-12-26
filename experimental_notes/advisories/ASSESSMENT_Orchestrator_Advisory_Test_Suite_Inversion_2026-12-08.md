# Assessment — Orchestrator_Advisory_Test_Suite_Inversion_2026-12-08

Advisory: `Responses/Orchestrator_Advisory_Test_Suite_Inversion_2026-12-08.md`
Assessed: 8 December 2026
Assessor: CC1 (Claude Opus 5), on the founder's instruction of 2026-12-08

The founder's words, verbatim: "We can place the advisory and your earlier take
on this at the top of the list yes, and ensure that you fully mechanise this and
that it doesn't conflict with your previous Grok inspired best practice advisory
machinery. This should be considered (and constructed as) a hard gate that all
future work must go through, to prevent you from drifting again." And on
precedence between the 2 sources: "Your own take on this today seemed more
comprehensive, so you should probably prefer this, but Grok may have suggested
things you missed, so you can adopt a 'best of both' approach."

## How this advisory is mechanised

`bench/development_standard.py` holds 5 principles, each naming an enforcement
point that must exist and be reached, or marked UNENFORCED with a reason.
`ADVISORY_RULES` holds this advisory's 4 hard rules plus its Immediate-action
section as R1 to R5, and `advisory_rule_coverage()` is the join: a rule claimed
by no principle and held by no external gate is reported as enforced NOWHERE.
`check()` is executed on every commit by
`bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py`, which is on the
commit board, so a principle cannot decay into prose without refusing the
commit. 12 of 12 mutations against that contract are caught, 0 holes, producer
`scripts/the_development_standard_mutations_2026-12-08.py`; z3 returns unsat for
all 3 vacuous-satisfaction attacks on the contract and sat for an honest
principle, so the contract bounds without freezing.

## Where the 2 sources differ, which is the best-of-both he asked for

3 of the 5 principles have no counterpart in this advisory at all, and they are
the ones that bear on why the board grew: sealed fixtures as the precondition
for impact analysis (P2), quarantine rather than deletion (P4), and bookkeeping
checks belonging in a linter rather than a guard (P5). The advisory bounds new
additions; it says nothing about the 383 files already present or about the
0.702910 of cost growth that comes from existing guards walking a record that
grows every session.

2 things in this advisory were absent from the earlier statement of the 5
principles, and both are kept. Its rule 4 requires the refusal AND ITS REASON to
be recorded, which the 5 principles did not ask for; the refusal ledger at
`.cdsfl_tmp/material_impact_refusals.jsonl` carries 53 rows because of it. And
its Immediate-action section states that a gate waiting on founder interaction
every turn is not a gate, which is the measured justification for the
`PreToolUse` design: 3318 of 3466 tool calls were not immediately preceded by a
`UserPromptSubmit` firing, 0.957299, Wilson [0.950047, 0.963539].

## Section R1 — THE FULL BOARD AND SUITE ARE A MILESTONE GATE ONLY — ADOPTED, REFINED

Adopted. `hooks/pre-commit` carries a tier gate -- a switch selecting which set
of guards gates a commit -- at `CDSFL_MILESTONE_GATE`, default 0, so between milestones the gate is the diff-derived ladder and not the
383-file board. Measured on the landing commit of 8 December 2026: the gate ran
97 guards in 2975 s = 49.58 min against the full board's 8489 s = 2.3581 h
earlier the same day, a factor of 2.8534.

Refined on 2 points. First, the advisory's "Do not start them" cannot be read
literally, because the founder authorised a pre-B20 full board in the same day's
instruction; the rule in force is that a full board runs at a milestone or on
his explicit instruction, and at no other time. Second, nothing yet REFUSES a
full-board run between milestones: the tier gate changes the DEFAULT, and
setting the variable is unguarded. That gap is recorded in P1 as the missing
cost bound rather than claimed as enforcement.

A correction the advisory needs: it treats "the full board / full suite" as one
instrument. They are 2 — the board is 383 declared files and the suite is 1016
at 4.77 h — and the earlier advisory's claim that full board runs exceed 3 hours
was false of the instrument that gates commits, where across 114 determinate
recorded runs the longest was 3313 s = 55.22 min and the number reaching 3 hours
was 0.

## Section R2 — NEW GUARDS NEED A MATERIAL-IMPACT JUSTIFICATION — ADOPTED, ALREADY ENFORCED

Adopted, and it needed nothing new. `hooks/material_impact_gate.py` is a
`PreToolUse` gate that refuses the creation of a guard under `bench/tests/` or a
script under `scripts/` unless the command declares one of his 3 classes. Its
own selftest reports 57 of 57 cases correct. The standard names it in
`EXTERNAL_ENFORCEMENT` rather than re-implementing it, so there is no second
reader of this question.

Its measured honesty is recorded rather than assumed: of 53 refusals, 27 were
CORRECT, 19 FALSE_POSITIVE, 6 ACCEPTED_LIMIT and 1 SYNTHETIC_TEST, so it refuses
wrongly on 19 of 53 = 0.358491, Wilson [0.243020, 0.493089], Clopper-Pearson
[0.231431, 0.501967].

## Section R3 — TARGETED OR CHUNKED VERIFICATION IS THE DEFAULT — ADOPTED, REFINED

Adopted. `scripts/chunked_suite_2026-11-30.py` runs the gate in chunks and
pauses at the failing chunk; `scripts/dev_board_2026-11-26.py` is the
development tier and refuses to be used as a commit gate;
`scripts/which_guards_does_this_commit_risk_2026-11-22.py` derives the ladder
from the diff.

Refined on 2 measured points. The resume flags the earlier advisory recommended
are rejected outright in this project, because the board runs with
`-p no:cacheprovider` and the plugin that defines `--lf` is the one being
disabled; the board must keep disabling it, since the cache writes into the
working tree the board is judging. And impact analysis is unsound for most of
the gate: 149 of 170 chunks = 0.876471, Wilson [0.818536, 0.917767], hold at
least 1 guard that builds its subject set at runtime by globbing the live tree,
so the ladder must fail closed to the full board rather than trust its own
selection. Nothing refuses a new guard that globs. That gap is P2.

## Section R4 — SCOPE EXPANSION IS REFUSED AND THE REFUSAL RECORDED — ADOPTED

Adopted, and this clause is Grok's own contribution rather than a restatement of
mine. `hooks/material_impact_gate.py` records every refusal with its reason, and
every one of the 53 rows has been triaged, 0 outstanding. The advisory's
instruction not to escalate a refusal to the founder unless the item is already
on the priority list is honoured by the ticket store's escalation axis, whose
default is that the item is mine to settle.

## Section R5 — MECHANISE THE RULES SO THEY FAIL CLOSED ON MY OWN OUTPUT — ADOPTED, REFINED

Adopted in design and now in fact. The refinement is a defect in the project's own
advisory-adoption checker, `scripts/which_advisories_are_unadopted_2026-11-26.py`,
found while assessing this advisory with it.

`scripts/which_advisories_are_unadopted_2026-11-26.py` is the project's
advisory-adoption checker, and it is reached only from `hooks/task_list_pulse.py`
and from 2 guard files. `task_list_pulse.py` is wired to `UserPromptSubmit`
alone, which is the surface this advisory's own Immediate-action section rules
out: it fires when the founder types and at no other moment. So `which_advisories_are_unadopted_2026-11-26.py`,
built to catch unadopted advice, was itself a reminder rather than a gate, and
this advisory sat unadopted and uncited for the whole day it was issued.

A second, narrower defect in the same machinery: `hooks/pre-commit` does name
this advisory, as "Test-Suite Inversion", but the checker's CITED half searches
for the FILENAME STEM, which the hook does not contain. The citation existed in
prose and was invisible to the instrument. `ADVISORY_STEM` in
`bench/development_standard.py` closes it, and a guard asserts the stem is
findable by the checker's own predicate.

Neither defect is a reason to weaken the rule. Both are reasons the rule needed
a surface that fires on my own actions, which is what the advisory says.

## What is NOT claimed

4 of the 5 principles are UNENFORCED or PARTIAL today and the standard says so
in its data rather than in a footnote. P3, post-submit verification with
culprit-finding, does not exist at all and building it changes how CDSFL
certifies, which is the founder's 4th human-in-the-loop category and therefore
his decision. P4, the quarantine lane, is item 3 of the agreed list and he has
approved it; the board has never fallen, 0 of 98 size-changing transitions were
falls, Wilson [0.000000, 0.037720]. A standard claiming 5 of 5 enforced would be
the additive standard's symmetric failure arriving from the other side.

Written under CDSFL note standard v2.0 (26 November 2026).
