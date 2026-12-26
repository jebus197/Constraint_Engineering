# Assessment — Orchestrator_Advisory_Milestone_Only_Boards_Cy_Monitoring_Final_2026-12-08

Advisory: `Responses/Orchestrator_Advisory_Milestone_Only_Boards_Cy_Monitoring_Final_2026-12-08.md`
Assessed: 8 December 2026
Assessor: CC1 (Claude Opus 5), on the founder's instruction of 2026-12-08

The founder's words, verbatim: "As for board policy, this should remain a major
milestone event only. But we will adopt the attached Grok advisory as our working
methodology for the rest of the project, so the board only runs at the start of
each major experiment. This needs to be added to your current best developer
practice machinery."

## How it is mechanised

`bench/development_standard.py` now carries 2 advisories rather than 1, because
this one says of itself that it is an update to the mechanics adopted earlier the
same day. Its 5 rules are held as M1 to M5, ids deliberately prefixed so they can
never be confused with the earlier advisory's R rules, and `all_rules()` derives
the union once so no reader merges them its own way. `advisory_rule_coverage()`
reports every rule's enforcement point, and `check()` refuses a rule that no
principle claims and no external gate enforces. All 10 rules across the 2
advisories now resolve; the standard reports 0 violations over 6 principles.

The standard gained a 6th principle, P6 CY-MONITORING-DURING-EXPERIMENTS, because
rule M2 had no counterpart at all: the 5 existing principles are about what is
verified and none was about how a running experiment is watched.

## Section M1 — FULL BOARDS ARE RESERVED FOR MAJOR MILESTONE EVENTS — ADOPTED, WITH A NEW MECHANISM

Adopted. The tier gate in `hooks/pre-commit` already made the diff-derived ladder
the default between milestones, and that is unchanged.

What this advisory exposed is a conflict the earlier adoption left open. The
0-selection branch of that gate ran the FULL board, announcing "the ladder
selected 0 guards, so the FULL board runs rather than nothing" — precisely the
action rule M1 forbids between milestones. Running nothing instead would land a
commit wholly unverified. Industry practice takes neither, and a SMOKE TIER is
now built: 4 guards declared as `SMOKE_GUARDS` inside the tier-gate markers, 79
tests, 14.22 seconds of test time and 14.53 seconds of wall clock, against a full
board bounded at 7338.4 to 8489.0 seconds — about 505 to 584 times cheaper.

What the smoke tier protects is stated narrowly so it cannot be mistaken for a
board: a commit the ladder cannot scope still cannot remove the gate,
mis-declare the board, add a guard that gates nothing, or leave a declared mirror
stale. It does not protect experiment validity. The tier message says so in its
own output, because a fast gate implying completeness is worse than a slow one.

How often the branch is reached, measured over 30 recent commits: 0 of 30, Wilson
95 per cent [0.000000, 0.113513], Clopper-Pearson [0.000000, 0.115703]. So it is
rare rather than unreachable, and the upper bound does not exclude about 11 per
cent. The smallest real selection in those 30 commits was 7 guards, which refutes
a free-panel claim from the 2026-12-08 round that a new script makes the commonest
additive commit pay the full board.

## Section M2 — USE CY MONITORING DURING EXPERIMENTS — ADOPTED AS A NEW PRINCIPLE, HONESTLY PARTIAL

Adopted, and it is the one rule that required a new principle rather than a new
mechanism. P6 names `hooks/cy_monitor_gate.py` as its enforcement point and the
standard verifies by import that both named functions exist and are reached.

The honest split, recorded in the principle's own gap field rather than in a
footnote. The MONITOR half is enforced: the gate detects a live run and refuses a
stop while one is unattended. The PAUSE half is weaker, and entry B300 records
why — the pause flag existed in the runner and remembering to set it was the
single point of failure, which failed on an 84-chunk sweep. The runner is now
authoritative and refuses an unpaused sweep itself. Nothing mechanically enforces
the 60-second cadence; that remains discipline, and a per-turn reminder is already
at maximum frequency, so reminding more often is not an available lever.

## Section M3 — A NEW GUARD NEEDS A MATERIAL-IMPACT JUSTIFICATION — ADOPTED, ALREADY ENFORCED

Adopted, and it needed nothing new: M3 restates the earlier advisory's R2 almost
word for word, so the standard points both at the same gate rather than minting a
duplicate principle. `hooks/material_impact_gate.py` refuses the creation of a
guard under `bench/tests/` or a script under `scripts/` unless the command
declares one of the founder's 3 classes. Its selftest reports 57 of 57 cases
correct, and it refused the assistant's own command during this very adoption —
a live demonstration rather than a claim.

## Section M4 — SCOPE EXPANSION IS REFUSED AND RECORDED — ADOPTED, ALREADY ENFORCED

Adopted, same gate, same reasoning as M3. The refusal ledger holds every refusal
with its rule label so each can be triaged afterwards as correct or as a false
positive; the running figure is 19 judged false positives of 54 recorded.

## Section M5 — MECHANISE SO THE RULES FAIL CLOSED ON MY OWN OUTPUT — ADOPTED, AND ITS OWN POINT PROVED ITSELF

Adopted. The gate is a `PreToolUse` hook, so it fires on the assistant's actions
with no interaction from the founder — which is what the rule demands.

The rule proved itself during this adoption in a way worth recording. The
advisory-adoption checker reported this advisory unadopted within minutes of the
file being saved, and that notice reached the assistant through a per-turn
injection. But the checker is reached only from a `UserPromptSubmit` hook, the
surface this rule rules out: it fires when the founder types and at no other
moment. So the detection was real and the carrier is still the weak kind:
`scripts/which_advisories_are_unadopted_2026-11-26.py` is reached only from
`hooks/task_list_pulse.py`. That gap is unchanged by this adoption and is
recorded rather than claimed as closed.

## One figure in the advisory that could not be verified

Its evidence section states the suite collects 19,979 tests as of 7 December
2026. The project's live figures are 1016 guard files and 6523 tests collected on
the 373-file commit gate. No current full-suite collected count exists to check
19,979 against, so it is recorded as unverified rather than accepted or disputed.
Nothing in this assessment rests on it.

Written under CDSFL note standard v2.0 (26 November 2026).
