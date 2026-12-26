# Assessment — Orchestrator_Advisory_Priority_Order_for_B20_2026-11-24

Advisory: `Responses/Orchestrator_Advisory_Priority_Order_for_B20_2026-11-24.txt`
Assessed: 1 December 2026
Assessor: CC1 (Claude Opus 5), on the founder's instruction of 2026-12-01

`.claude/CLAUDE.md` recorded this advisory as **"ADOPTED, WITH THE REVISION ITS OWN
SECTION 2 ASKS FOR"**, but the adoption checker reported it **UNADOPTED** because no
assessment file existed and no section carried a recorded verdict. Both statements were
true at once: the substance had been acted on, and nothing in the repository recorded a
verdict per section. This is that record.

## Section 1 — PURPOSE — ADOPTED

Recorded as read. The concern it names — that the orchestrator spends calendar time on
work of lower consequence than the bounded-orchestrator experiment — is accepted as
accurate, and Section 4 below records a measured breach of exactly that.

## Section 2 — PRELIMINARY CHECK (DO THIS FIRST) — ADOPTED, PERFORMED, AND IT REVISED THE ADVISORY'S OWN PREMISE

The check was performed on 2026-11-26 by reading the module rather than the task entry,
which is what this section asks for.

**Its premise is false and the revision it invites is recorded.** The advisory asks
whether "the two remaining switches" are still all that the experiment needs. They are
not. The precondition — that `probe()` return the events it emitted and that the mid-run
pulse carry the latest — **was already built on 2026-11-03 and both halves are live**:
`probe()` returns events as its 7th element, the mid-run `write_pulse` at
`scripts/cy_watchdog_2026-10-02.py:857` passes `events=events`, and the payload writes
`"events"` into the pulse file capped at the last 8.

**So the remaining work before the experiment is the ACTUATOR alone** — a loop that
performs pause, diagnose, fix and resume unattended. Entry B20 is stale on this point
and still says the precondition is owed.

The instruction not to assume the remote commit history is complete is adopted, and it
is load-bearing: the working tree currently holds uncommitted entries and gate changes
that HEAD does not.

## Section 3 — TEMPORARY PRIORITY ORDER — ADOPTED, all 3 priorities, and in force

Priority 1 is finishing the experiment's remaining work with a full board immediately
before launch and the outcome recorded. Priority 2 is only a defect that would make the
experiment invalid, unsafe or uninterpretable. Priority 3 is everything else and is
explicitly deferrable: board-cost optimisation, ordinary ticket batches, note hygiene and
registry tidy-ups.

This ordering governs the current fixes list. It is also the reason items 3 to 7 of that
list are not promoted above the experiment.

## Section 4 — STANDING RULE WHILE B20 REMAINS OPEN — ADOPTED, AND IT WAS BREACHED; THE BREACH IS NAMED HERE

The rule is: do not raise or expand new work that is not required for the experiment;
surface it, park it, continue.

**Adopted, and the honest record is that it was broken.** On 2026-12-01 a non-blocking
finding was raised as a full task-list work entry during the freeze, which is the
displacement this section exists to prevent. It was corrected the same day: the entry was
withdrawn, the finding was left in the ticket store where it belonged, and the open entry
count fell from 100 to 99. That correction is item 1 of the current fixes list.

**A mechanism for it does not yet exist, and that is the more useful finding.**
`bench/on_path.py` holds 37,619 bytes of working scope logic and **0 of 17 wired hooks
reference it** — 0.000000, Wilson [0.000000, 0.184318], Clopper-Pearson
[0.000000, 0.195064]. The freeze gate intended to call it does not exist: it was drafted,
refuted by a free panel on 11 separate points, and never landed. So this section has been
enforced by intention alone, which is the condition `additive-standard` forbids in its
symmetric form. Wiring it is item 6 of the current fixes list.

## Section 5 — AFTER B20 — ADOPTED, not yet applicable

The lifting of the temporary order, the resumption of normal priority, and the reset of
the changes-since-last-full-board counter are adopted as written and take effect once the
experiment has run and been recorded. No action is possible before then.

## Section 6 — RELATION TO PROJECT STANDARDS — ADOPTED

The advisory's own statement that it weakens neither the gate, the additive standard,
composability nor tools-decide is checked and accepted: it alters ordering only, and
genuine blockers remain blockers. No conflict with an existing founder ruling was found.

## Section 7 — WHAT THE ORCHESTRATOR SHOULD DO — ADOPTED, all 5 steps, with step 5 discharged by this file

1. Perform the preliminary live-tree check — **done**, Section 2, and it produced a
   revision.
2. Adopt the temporary priority order — **done**, Section 3.
3. Keep the experiment as the single highest-priority open item — **in force**.
4. Classify arising items under Priority 2 or 3 and act only on Priority 2 — **in force,
   with 1 recorded breach and its correction**, Section 4.
5. Record the adoption and any revisions so the decision survives compaction — **this
   file is that record.** Before it existed, the adoption lived in `.claude/CLAUDE.md`
   prose only, which is why the checker could not see it.

## Section 8 — SUMMARY — ADOPTED

Adopted without modification. The instruction to re-check the live tree first and then
execute is the sequence followed here.

---

Written under CDSFL note standard v2.0.
