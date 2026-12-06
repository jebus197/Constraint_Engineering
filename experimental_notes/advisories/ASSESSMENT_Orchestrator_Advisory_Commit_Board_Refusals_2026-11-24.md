# Assessment — Orchestrator_Advisory_Commit_Board_Refusals_2026-11-24

Advisory: `Responses/Orchestrator_Advisory_Commit_Board_Refusals_2026-11-24.txt`
Assessed: 1 December 2026
Assessor: CC1 (Claude Opus 5), on the founder's instruction of 2026-12-01

`.claude/CLAUDE.md` recorded this advisory as **"NOT YET ANSWERED. 7 numbered
sections, read but not yet assessed section by section."** It was cited and
unassessed for 7 days. This is the section-by-section assessment it names, and
it exists because the founder said, of the whole advisory set, that he was not
convinced any of it ever got further than a scratch pad. He was right.

## Section 1 — CONTEXT — ADOPTED

No action required; it restates what the founder asked. Recorded as read.

## Section 2 — MEASURED PICTURE — REFINED, by re-measurement

The advisory asked, in section 6, that the refusal rate and the status of B216
and B217 be **re-measured against the live tree before acting**. Done, and the
figures moved:

- refusal rate **82 of 150 determinate boards = 0.546667**, Wilson
  [0.466828, 0.624175], Clopper-Pearson [0.463428, 0.628026]. Boards per landed
  batch = 1/(1-p) = 75/41 = 1.829268 (SymPy exact).
- board duration is **rising at 134.391 s/day**, 95% CI [111.831, 156.951],
  p = 5.423e-23, r squared 0.483561 — about 15.7 min longer per week.
- cost per landed batch has gone **45.2 min to 160.0 min in 22 days**, a factor
  of 3.5381.
- **187 board invocations across 59 distinct HEADs = 3.17 boards per landed
  commit.**

Producers: `scripts/is_the_verification_unbounded_2026-12-01.py` and
`scripts/what_the_commit_gate_actually_costs_over_time_2026-11-08.py`.

## Section 3 — PRINCIPAL CAUSES — ADOPTED, and its class C confirmed

Its class C, runtime-derived guards invisible to path-based selection, is
confirmed by this project's own prior measurement: 68 of 332 board guards =
0.204819, Wilson [0.164902, 0.251489], derive their subject set at runtime.

## Section 4.1 — EXECUTE THE PRE-BOARD LADDER FROM THE COMMIT HOOK (B216) — DEFERRED, with its reason

The advisory itself says this "changes when the gate runs, so it correctly
requires panel / founder clearance before wiring". It remains the single largest
measured source of avoidable board time and is **surfaced for the next panel and
founder decision**, which is precisely what section 6 instructs.

It is DEFERRED rather than refused, and deliberately not bundled into the
current batch: that batch's board is the **pre-B20 board**, and altering how the
board selects its own guards in the commit whose board gates B20 would put 2
changes behind 1 observation.

## Section 4.2 — ENFORCE SINGLE-BOARD MUTUAL EXCLUSION (B217) — ADOPTED AND BUILT

It was a rule with no mechanism. Both instruction files said never run 2 boards
concurrently and nothing enforced it: `hooks/pre-commit` held no lock, no pid
guard and no flock.

**Measured before building:** 6 of 149 adjacent board pairs in the ledger
**overlap in time** = 0.040268, Wilson [0.018584, 0.085062], Clopper-Pearson
[0.014919, 0.085585] on 2 routes agreeing to 5.20e-18. **8.68 h** of board time
sits inside those overlaps and **at least 1 member of all 6 pairs refused**,
because each board detects the other through the park interlock and both give
up.

**Built** in `hooks/pre-commit` as an atomic `mkdir` lock that releases through
`CDSFL_EXIT_EXTRA` rather than a second `trap`, because this file records that a
second `trap ... EXIT` once silently discarded its duration recorder. It names
itself in `CDSFL_REFUSAL` so a refusal carries its cause into the ledger, per
B128.

**It fails OPEN, a deliberate exception to this file's fail-closed philosophy.**
That philosophy governs correctness guards; a mutual exclusion whose own lock
management breaks would otherwise block every commit for a reason unrelated to
whether the code is correct, while failing open merely restores a known
collision rate of 0.040268. A novel total blockage is worse than a known rare
collision.

**Its P-pass found a real defect before it shipped.** The first liveness test
refused only when `ps -o command=` contained the literal `pre-commit`, so a
holder invoked under any other name was judged "not a board" and the lock was
taken from it — the exact collision the block exists to prevent. Driving the
live file's own bytes showed a second board acquiring a held lock. Replaced by a
conjunction: a live holder blocks when it either names itself a hook or holds a
still-fresh lock, where freshness is **derived** from the duration this hook
itself recorded last run, times the same factor 4 that
`scripts/cdsfl_sv.py:commit_timeout` already uses, floored at 1800 s.

Guard: `bench/tests/test_the_board_lock_binds_2026-12-01.py`, which slices the
lock logic out of the **live file** at test time rather than testing a copy.

## Section 4.3 — HANDLE RUNTIME-DERIVED GUARDS EXPLICITLY — DEFERRED

Conditional on 4.1, which is deferred. Recorded, not worked.

## Section 4.4 — LEAVE GENUINE DEFECTS BLOCKING — ADOPTED

No guard was weakened in this batch. The change of 2026-12-01 to
`scripts/suite_record.py:gate`, which refuses a PAID dispatch when the last
full-suite record is not green, is not a weakening: it is argued in the separate
assessment of the 2026-12-01 advisory and a real paid run is still refused.

## Section 5 — RELATION TO EARLIER ADVISORY — ADOPTED, AND IT SETTLES A QUESTION I HAD TREATED AS MINE

Its words: the earlier recommendation that full boards be reserved for Major
Milestones "is therefore **moderated** by the measured policy already on the
branch: a board before each experiment remains the standing rule through the
remaining development stages. The avoidable-refusal fixes above are the
practical way to reclaim calendar time inside that rule."

So the layered-testing tier split is **moderated by this advisory itself**, not
by my preference. Boards are not to be skipped; avoidable refusals are to be
removed. That is what B217 does and what B216 would do.

## Section 6 — WHAT THE ORCHESTRATOR SHOULD DO — ADOPTED, all 4 instructions

1. Re-measure the refusal rate and B216/B217 status against the live tree —
   **done**, section 2 above.
2. If B216 is still open, surface it for the next panel/founder decision —
   **done**, section 4.1.
3. Continue to treat concurrent boards as forbidden — **done and now
   mechanised**, section 4.2.
4. Do not read this note as permission to skip boards before experiments —
   **accepted**; no board has been skipped and none will be.

## Section 7 — SUMMARY — ADOPTED

Written under CDSFL note standard v2.0 (26 November 2026).
