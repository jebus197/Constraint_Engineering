# THE PRIORITY ORDER TO B20, ADOPTED 2026-11-24

**READ THIS AFTER ANY COMPACTION.** It is the ordering in force until the
bounded-orchestrator run has executed and been recorded.

## HIS QUESTION, ANSWERED FIRST

He asked whether the external advisory of 2026-11-24 swaps rigour for speed, and
whether its ordering is correct, logical and sane.

**IT DOES NOT SWAP RIGOUR FOR SPEED, and the advisory says so in its own terms
that survive checking.** It preserves the gate, the additive standard,
composability and tools-decide; it requires a FULL BOARD immediately before
launch; and its Priority 2 keeps any defect that would make the experiment
invalid, unsafe or uninterpretable a blocker. Nothing in it lowers a standard.
What it changes is ORDER, which is what he asked for.

**THE ORDERING IS SOUND, WITH 2 REFINEMENTS THAT MATTER.**

**1. 1 SENTENCE OF IT MUST NOT BE READ LITERALLY.** Its section 4 says *"Do not
raise or expand new work that is not required for B20."* Read alone that would
suppress FINDING things, which would gut the 5-step cycle this project runs on.
Read with its own next clause -- *"surface it, park it, continue"* -- it means do
not WORK them. That is the only safe reading. The evening of 2026-11-24 is the
case in point: 2 findings about the pre-board screen were worth having, neither
blocks B20, and both were recorded rather than worked.

**2. ITS PREMISE NEEDED CORRECTING AGAINST THE LIVE TREE, which is what its own
section 2 asks for.** The advisory treats B20 as open with 2 switches owed.
Measured: B20's state is **DEFERRED**, status PROPOSED, ruled 2026-11-09, and all
**4 of its components are BUILT** -- the role layer, the monitoring loop, the
user-interface backend and the fix comparator, each named by at least 1 test. The
2 switches are confirmed as the whole set, the third-gate hypothesis having been
refuted by execution. **AND THE 2 SWITCHES SIT ON 2 DIFFERENT PROGRAMS:** the
human-review switch on the experiment runners, the act switch on the actuator.

**SO WHAT IS ALREADY PREPARED IS B20's DRY-RUN ARM.** The run staged on
2026-11-24 passes the human-review switch and NOT the act switch. The project's
own producer calls that configuration *a DRY-RUN ARM and it is what the bottom
row's ruling needs*, and records that it **has never been run: 0 of 409 archived
run directories set the flag**. The act switch stays deferred.

## THE ORDER IN FORCE

**PRIORITY 1 -- B20's dry-run arm.** Land the staged batch behind 1 commit, run
the free panel first, then execute the run and record its outcome. A full board
immediately before launch. Nothing else is worked as the primary focus until the
record exists.

**PRIORITY 2 -- anything that would make that run invalid, unsafe or
uninterpretable.** This is the only class that may interrupt Priority 1. As of
2026-11-24 the known members are 0: the run cannot bill, verified on 3 grounds
including a tripwire refusing 13 of 13 paid hosts with the local host still
reachable as the control; every seat label carries the simulation suffix at
source; and the paid preflight is referenced 0 times.

**PRIORITY 3 -- recorded and explicitly not worked.** Board-cost and screen
optimisation, ordinary ticket batches that do not touch the run, documentation
and registry tidying, and anything newly found that B20 does not need.

## HOW AN ITEM IS CLASSIFIED, AND IT IS A FIELD RATHER THAN A JUDGEMENT

His instruction of 2026-11-24 was to add a status marking issues critical,
blocking, non-blocking and non-critical, and to begin using it immediately.

**THOSE 4 WORDS NAME 2 AXES, NOT 1 SCALE**, and the store gets 1 field each:

| axis | field | values | means |
|---|---|---|---|
| how much it matters | `severity` | CRITICAL, NON_CRITICAL, empty | empty is UNTRIAGED, which is not a verdict |
| what it stops | `blocks` | a milestone such as B20, or empty | milestone-relative |

**AND THE EXISTING `blocker` FIELD IS LEFT EXACTLY AS IT IS**, which is the part
worth his attention. The store already has such a field, and it encodes HIS OWN stricter
definition, quoted in its source: a true blocker means no other work could
proceed until it was cleared. `declare_blocker` refuses to set it while any other
ticket is workable. Measured: **0 of 7927 rows carry a non-empty blocker**, Wilson
[0.000000, 0.000484] on 2 routes agreeing to 2.17e-19. His new sense is
milestone-relative and far looser; reusing the field would have made that refusal
fire on every ticket. 2 senses, 2 fields, neither weakened.

**THE 4 BUCKETS ARE DERIVED, NOT STORED**, so they cannot drift from the axes
they come from: critical-and-blocking, critical-and-non-blocking,
non-critical-and-blocking, non-critical-and-non-blocking, plus untriaged.

**NON-CRITICAL AND NON-BLOCKING ITEMS ARE FULLY RECORDED AND DO NOT BLOCK**, which
is exactly what he asked for. The store already records every one; what it could
not do was say so.

## WHAT THIS DOES NOT DO

It does not weaken the commit gate, it does not skip the board before the run,
and it does not stop defects being found. It stops them being WORKED out of turn.

## WHAT IS ACTUALLY BLOCKED, MEASURED 2026-11-24 AT 21:35

**THE GATE IS NOT WHAT BLOCKS THIS BATCH. HIS OWN INSTRUCTION IS.**

Measured with `scripts/was_the_panel_line_ignored_2026-11-23.py`, which imports
the commit gate's own predicate rather than re-implementing it: HEAD `b968c85c`
is **COVERED** by the round `panel_b14_b17_20261124T003645Z`. So the gate would
accept a commit of this batch tonight and refuse nothing for want of a review.

**THE PANEL ROUND IS OWED BY HIS STANDING INSTRUCTION INSTEAD**, which says every
batch goes to a free panel and that what the panel proposes is tested before any
of it is adopted. That instruction exists because the same producer measures **6
of 10 commits landing with no useful panel round, 0.600000**, with 6 consecutive,
and because on 2026-11-23 a board was killed 70 seconds in rather than walk past
the advisory line again.

**SO THE CHOICE WAS REAL AND IT IS RECORDED RATHER THAN TAKEN QUIETLY.** The gate
grants permission to commit; his instruction withholds it. The stricter standard
governs, and the batch waits.

## THE 1 THING THAT NEEDS HIM, AND IT IS NOT WORK

    Failed to authenticate: OAuth session expired and could not be refreshed

Both free seats route through the `claude` command-line interface. It is present
at version 2.1.220 and answers a version query, so the installation is sound and
the credential is not. Refreshing it is an interactive login against his own
account, which this side will not do on his behalf.

Recorded as `stm:9be82a378981` with severity CRITICAL and `blocks` naming B20,
each with a written reason -- the first genuine occupant of the field he asked
for the same evening, and the only item in the critical-and-blocking bucket
against 9 that are critical and out of the way.

**A SECOND, SEPARATE WARNING FROM THE SAME PROBE, not the cause and not fixed
here:** the command-line interface reports that it is *"Ignoring 19
permissions.allow entries"* because this workspace has not been trusted. That
discards configuration silently. Accepting the trust dialogue once in this
directory, or recording the acceptance for this project in his own settings file,
clears it. A trust grant is his to give and has not been touched.

## WHAT IS DELIBERATELY NOT BEING WORKED, AND WHY

The Stop gate names B215's ablation scorer as the next entry. Its own text states
what remains: 1 self-contained producer that DERIVES each ablation arm at run
time from the live gate, so the arms cannot drift from what they ablate. **That is
genuine work and it is NOT required for B20**, so under the ordering adopted
above it is Priority 3 and stays recorded rather than started. The Stop gate does
not know the ordering; the ordering governs.

Written under CDSFL note standard v1.9 (1 November 2026).
