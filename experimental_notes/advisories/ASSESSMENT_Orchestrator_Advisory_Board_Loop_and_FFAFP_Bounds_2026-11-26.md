# Assessment — Orchestrator_Advisory_Board_Loop_and_FFAFP_Bounds_2026-11-26

Advisory: `Responses/Orchestrator_Advisory_Board_Loop_and_FFAFP_Bounds_2026-11-26.txt`
Assessed: 1 December 2026
Assessor: CC1 (Claude Opus 5), on the founder's instruction of 2026-12-01

`.claude/CLAUDE.md` recorded this advisory as **"ADOPTED, WITH A MEASURED REFINEMENT
THAT ITS SECTION 1 CANNOT WORK WITHOUT"**, while the adoption checker reported it
**UNADOPTED** because no assessment file existed. This is that record.

**THIS ADVISORY CARRIES 4 TOP-LEVEL SECTIONS AND THE CHECKER CAN ONLY SEE 3.** Its
`_SECTION` pattern requires 6 or more characters from a class that excludes digits, so
the heading `2. B20 PRIORITY — ADOPT THE 24 NOVEMBER ADVISORY NOW` fails at its 2nd
character. Counting rule-delimited headings instead gives 8, 8 and 4 across the 3
advisories — **20 sections, where the checker reports 19.** An assessment with 19
verdicts would therefore have satisfied the checker while leaving a real section
unassessed. **Section 2 below is that section, and it is assessed here.** The checker
defect is filed as ticket `pf:81ec8338c6a8` — the adoption checker undercounts sections
whose heading contains digits — and is not fixed here, because it is a non-blocker under
the standing priority order.

A note on the advisory's own PRELIMINARY WARNING, which is adopted: it asks that every
concrete claim about board duration, refusal rate or open tickets be treated as
provisional until confirmed against the live tree. Each figure below was re-derived by
executing a script on 2026-12-01 rather than taken from the advisory.

## Section 1 — BOARD DEVELOPMENT LOOP, STOP RESTARTING FROM SCRATCH — REFINED, because its named mechanism is rejected by this project's own gate

**The diagnosis is correct and is adopted.** Re-measured over 151 determinate boards:
**80 of 151 = 0.529801** refuse, Wilson [0.450444, 0.607680], and **60.312 h** of the
106.461 h of total board time went on boards that immediately followed a refusal,
bootstrap 95 per cent [52.985, 68.259] h. The advisory's "34 to 55 minutes" is now a
median of 37.92 min against a maximum of 124.07 min, so its concern has grown rather
than passed.

**The prescribed mechanism does not work here, and this was found by testing it rather
than by adopting it.** `--lf`, `--ff` and `--stepwise` are rejected outright:
`hooks/pre-commit` runs the board with `-p no:cacheprovider`, so pytest answers
`error: unrecognized arguments: --lf`, because the plugin that defines the flag is the
one being disabled. **And the board must keep disabling it** — the cache writes
`.pytest_cache` into the working tree, so a board that enabled it would dirty the tree it
is judging, which is the recorded failure `a guard can write to the live file it guards`.
A second defect in the unscoped form: `--lf` with no paths collects the whole repository
and dies with `Interrupted: 299 errors during collection`, because
`scripts/panel_falsifiers/` holds scripts that are deliberately broken.

**The refinement, which is what was actually adopted: 2 tiers, not a flag change.**
`.pytest_cache/` is now ignored; `scripts/dev_board_2026-11-26.py` is the development
tier, which keeps the cache, defaults `--stepwise`, scopes to `bench/tests`, and
**refuses to be used as a gate** (`--gate` exits 2) or to be handed the board's own flag.
The full board remains the only commit gate.

**Its clause (a) and (b) are adopted unchanged** — the full board is reserved for the
final verification before a landing commit and for Major Milestones including the
pre-experiment board. **Its closing instruction not to run 2 boards concurrently is
ADOPTED AND ENFORCED**, not merely agreed: `hooks/pre-commit` holds a repository-scoped
board lock at `$CDSFL_GITDIR/cdsfl_board.lock`.

**What remains owed is the resume half**, which is item 7 of the current fixes list: the
board records the guard at which it failed and resumes from there, with 1 full un-chunked
pass still required before any landing commit.

## Section 2 — B20 PRIORITY, ADOPT THE 24 NOVEMBER ADVISORY NOW — ADOPTED, and this is the section the checker cannot see

The instruction is to adopt the Priority Order advisory of 24 November as a standing
instruction, to confirm against the live tree first, and not to let lower-priority
tickets, newly discovered surface issues or further FFAFP expansion displace the
experiment.

**Adopted.** The companion assessment
`ASSESSMENT_Orchestrator_Advisory_Priority_Order_for_B20_2026-11-24.md` records the
verdict on each of that advisory's 8 sections, including the live-tree check its own
Section 2 demands and the revision that check produced — the remaining work is the
actuator alone, not the 2 switches the advisory assumed.

**The "do not let it be displaced" clause was breached once and the breach is named
rather than smoothed:** on 2026-12-01 a non-blocking finding was raised as a task-list
work entry during the freeze and was withdrawn the same day. No mechanism prevented it;
`bench/on_path.py` holds the scope predicate and **0 of 17 wired hooks reach it**, Wilson
[0.000000, 0.184318]. Wiring it is item 6 of the current fixes list.

## Section 3 — BOUND FFAFP, PREVENT THE INFINITE CASCADE — ADOPTED, all 4 bounds, and in force

Adopted verbatim and already carried in `.claude/CLAUDE.md` as the FFAFP bound:

- FFAFP applies only to a defect that would make the experiment invalid or would cause
  the pre-experiment board to refuse.
- Anything else found during analysis is recorded and explicitly parked, and may not
  expand the current batch.
- A fix is complete when the gate-relevant guards pass and the change satisfies the
  additive and simplest-sufficient standards; further polish is a new item.
- Blast radius is limited to what is needed to make the failing guard green.

**It is enforced by intention rather than by a mechanism, and that limit is stated
rather than hidden.** `hooks/ffafp_stop_gate.py` enforces the 5 FFAFP steps and holds
**0** references to any scope predicate, so it bounds the method and not the subject. The
single match for the word "frozen" in that file is prose in a comment on line 40.

## Section 4 — OPERATIONAL SUMMARY (EXECUTE IN THIS ORDER) — ADOPTED, with the current status of each of its 5 steps

1. Finish whatever is running and clear its immediate defects — **done.** The chunked
   sweep completed, every chunk green, and 6 defects found during it were fixed and each
   falsified before being called fixed.
2. Adopt the B20 Priority Order advisory as standing instruction — **done**, Section 2,
   and recorded per section in the companion assessment.
3. Switch the ordinary development loop to stop-on-failure and reserve full boards for
   final gates and Major Milestones — **partly done.** The 2-tier split exists and the
   chunked runners pause by default, verified by executing the runner's own expression.
   The resume-capable commit board is item 7 and not yet built.
4. Bound every FFAFP cycle to gate-relevant defects only and park everything else —
   **adopted and in force**, Section 3, with its enforcement gap named.
5. Proceed to the pre-experiment board and then to the experiment itself — **not yet
   reached.** 5 items of the current fixes list stand before it, then the owed joint
   panel round, 1 full board, and 1 commit on the branch with no merge to main. The
   experiment is not launched without explicit founder instruction.

The closing instruction to confirm each step against the live tree before acting and not
to expand scope is adopted, and is the discipline under which each verdict above was
written.

---

Written under CDSFL note standard v2.0.
