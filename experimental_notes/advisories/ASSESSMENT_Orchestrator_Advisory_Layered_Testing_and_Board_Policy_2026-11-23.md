# Assessment — Orchestrator_Advisory_Layered_Testing_and_Board_Policy_2026-11-23

Advisory: `Responses/Orchestrator_Advisory_Layered_Testing_and_Board_Policy_2026-11-23.txt`
Assessed: 1 December 2026
Assessor: CC1 (Claude Opus 5), on the founder's instruction of 2026-12-01

`.claude/CLAUDE.md` recorded this advisory as **"ANSWERED AND PARTLY REFUTED"**, but
only 1 of its 8 sections had ever been answered in substance — the 3-hour claim in
Section 2. The adoption checker reported it **UNADOPTED** because no assessment file
existed. This is the section-by-section assessment, written against the advisory text
read in full, not from memory of it.

**Every figure below was produced by executing a script on 2026-12-01 and carries a
95 per cent interval on 2 independent routes.** The board ledger
`.cdsfl_tmp/precommit_durations.jsonl` is unversioned and gains a row per board, so
these go stale by construction and must be re-derived rather than copied.

## Section 1 — CONTEXT (George asked) — ADOPTED

Restates what the founder asked and needs no action. Recorded as read. His 4 stated
requirements are each answered below: rigour not dropped (Section 4A), when a full
board is required (Section 5), an unambiguous milestone rule (Section 5), and the
low-token pattern (Section 6).

## Section 2 — FINDINGS — REFINED, by re-measurement, and the central claim is still refuted

The claim that **"Full board wall-clock has grown past three hours"** is false of the
instrument that gates commits. Measured over 151 determinate recorded boards: the
longest is **7444 s = 124.07 min**, the median **2275 s = 37.92 min**, and the number
reaching 3 hours is **0 of 151** — Wilson [0.000000, 0.024809], Clopper-Pearson
[0.000000, 0.024134].

**The margin is thinner than when this was first answered and that correction is
recorded here deliberately.** `.claude/CLAUDE.md` cites a longest board of 3313 s =
55.22 min over 114 runs. The maximum has since grown by a factor of about 2.25. The
refutation holds, but a reader who remembers 55 minutes should know the figure is now
124 minutes.

The **18,419 tests** cited belong to the FULL SUITE, a different instrument that does
not gate commits. The commit board is **364 guard files**, which is 0.361829 of the
1006 guard files in the tree.

**The concern behind the finding survives and is the figure that governs planning:**
the gate refuses **80 of 151 = 0.529801**, Wilson [0.450444, 0.607680], so landing 1
batch costs close to 2 boards in expectation. Of 106.461 h of total board time,
**60.312 h** went on boards that immediately followed a refusal — bootstrap 95 per cent
[52.985, 68.259] h over 20,000 resamples.

The low-token observation in this section is **correct and is adopted** under Section 6.

## Section 3 — STANDARD BEST PRACTICE (reminder) — ADOPTED

The 4-layer scheme (smoke, fast regression, integration, full board) is ordinary
practice and is adopted as the project's model. Nothing in it conflicts with
`additive-standard` or `simplicity-default`.

## Section 4 — RECOMMENDED POLICY FOR CDSFL — ADOPTED, and 3 of its 4 clauses are already built

- **4A, full board as the final non-negotiable gate for the 5 listed cases — ADOPTED and
  IN FORCE.** `hooks/pre-commit` is the only commit gate and `scripts/dev_board_2026-11-26.py`
  **refuses** to be used as one (`--gate` exits 2), so the cheaper layer cannot be
  mistaken for the gate.
- **4B, at least 2 cheaper layers — ADOPTED and BUILT.** `scripts/dev_board_2026-11-26.py`
  is the development tier; `scripts/chunked_board_2026-11-30.py` and
  `scripts/chunked_suite_2026-11-30.py` are the chunked, pausing, resumable layers.
  The stated target of under 10 to 15 minutes is **not yet verified** against the live
  tier and is owed a measurement.
- **4C, full board only at Major Milestones — ADOPTED**, per Section 5.
- **4D, board wall-clock treated as a measurable quantity — ADOPTED and BUILT.**
  `.cdsfl_tmp/precommit_durations.jsonl` records duration, exit code, guard count and
  staged set for every board; `scripts/what_the_commit_gate_actually_costs_over_time_2026-11-08.py`
  reads it. The unbounded-growth concern is live: the maximum has risen 2.25x since the
  figure in `.claude/CLAUDE.md` was pinned.

## Section 5 — DEFINITION OF A MAJOR MILESTONE — ADOPTED, all 6 criteria, unmodified

The definition is unambiguous as written and is adopted verbatim as the rule. The
clarifications are adopted with it: a batch of 10 to 14 ordinary fixes is not
automatically a milestone; a change to how severity or residual risk is computed is 1 of them
regardless of file count; and the counter resets after a passing full board.

The instruction for an uncovered edge case — state it and request a ruling rather than
defaulting to a multi-hour board — is adopted and is the behaviour used for the
addendum question below.

## Section 6 — ON THE LOW TOKEN / HIGH WALL-CLOCK PATTERN — ADOPTED as diagnosis

The diagnosis is correct: low token use during a long autonomous period is a symptom of
being blocked on verification, not of efficiency. It is adopted. The remedy is the
layered scheme of Sections 3 and 4, and the specific mechanism is the resume-capable
board, which is item 7 of the current fixes list and not yet built.

## Section 7 — IMPLEMENTATION NOTES (simplest sufficient) — REFINED, because 1 of its 6 notes does not work in this project

5 of the 6 notes are adopted unchanged: do not weaken the final gate; invent no new
philosophy; prefer explicit markers or directory separation; record board runtime as a
tracked metric; cap or reschedule archive-parametrised tests that grow without bound.

**The 6th is refined by measurement.** The note "prefer fail-fast behaviour and re-run
only the failed subset after fixes where the tooling permits" is sound in principle but
its obvious implementation is **rejected outright here**: `hooks/pre-commit` runs the
board with `-p no:cacheprovider`, so pytest answers `error: unrecognized arguments:
--lf`, because the plugin defining the flag is the one being disabled. **And the board
must keep disabling it** — the cache writes `.pytest_cache` into the working tree, and a
gate that dirties the tree it is judging is the recorded failure
`a guard can write to the live file it guards`. The refinement is the 2-tier split
assessed under Section 1 of the 2026-11-26 advisory.

## Section 8 — SUMMARY FOR THE ORCHESTRATOR — ADOPTED

Adopted without modification. The closing instruction — that an existing founder ruling
or pre-registered decision takes precedence and any conflict must be surfaced — is
adopted, and 1 conflict is surfaced in Section 8A.

## Section 8A — ADDENDUM (written by the founder himself) — ADOPTED, AND HIS QUESTION IS ANSWERED HERE

The addendum designates the bounded-orchestrator experiment a Major Milestone under
Section 5 and rules that the next full board runs immediately before it. **Adopted and
in force.**

**It also contains a direct question from him that had never been answered, and it had
been sitting inside an unassessed advisory since 23 November 2026.** His words:

> "Should the full board run before each experiment, or after, or both?"

**THE QUESTION IS NOT ANSWERED FLATLY HERE, AND AN EARLIER VERSION OF THIS SECTION DID
ANSWER IT FLATLY. The founder corrected that on 2026-12-01: the question "has now been
substantially qualified by chunking and cy", and he is right.** The first answer written
here was BEFORE-only, and its 3rd and heaviest reason was COST, derived from a board
treated as an indivisible multi-hour event. Chunking and cy each move a different term of
that argument, and they do not move it the same way.

**TERM 1, COST, MOVED AGAINST the before-only answer.** The cost reason assumed a
verification is paid as one whole monolith per attempt. Under chunking it is not: a run
pauses at the first failing chunk, the defect is repaired in place, and the run resumes
from that chunk. Measured on 2026-12-01 over a run of all 364 board guards executed as 74 groups of 5, each group its own pytest process: the worst group peaked at 251.2 MiB against a ceiling of 1099.32 MiB, which is 0.228505 of it. So
a second verification is far cheaper than a second monolith, and "both" is more
affordable than the first answer allowed.

**TERM 2, NEED, MOVED IN FAVOUR of the before-only answer, and for a separate reason.**
Under cy the experiment is monitored throughout, paused on anything odd, repaired, and
resumed. Defects arising DURING a run are therefore caught at the time rather than
discovered afterwards by a board. That is the specific question an after-board would
answer, and cy answers it live.

**TERM 3, WHAT IS STILL TRUE TODAY, and it is the one that decides the current policy.**
The COMMIT GATE is still monolithic: `hooks/pre-commit` contains 0 chunking logic and 0
resume logic, verified by reading it. So chunking has reduced the cost of a verification
SWEEP and has not yet reduced the cost of a GATE-GRADE board. Of 151 determinate recorded
boards, 80 refused and 60.312 h of the 106.461 h total went on re-runs following a
refusal, bootstrap 95 per cent [52.985, 68.259] h.

**SO THE POSITION, STATED AS A CONDITIONAL RATHER THAN A RULING.**

- **While the gate cannot resume (today):** a full board immediately BEFORE the
  experiment, which is already his ruling of 2026-11-23 and is in force; the
  after-experiment check rides on the ordinary gated commit that records the outcome,
  because that commit runs the full board anyway. No second independent board.
- **Once the gate can resume (item 7 of the current fixes list):** the cost objection to
  a genuine after-board largely dissolves, and BOTH becomes affordable. Whether it is
  then WORTH running is a different question, and term 2 argues it may still not be,
  because cy already covers the failure mode an after-board would catch.

**THE FINAL POLICY IS HIS AND IS NOT TAKEN HERE.** He wrote that he "wishes to consult"
on it, so this section records the terms, the measurements, and which mechanism moves
which term. It does not settle it. What is recorded as settled is only his existing
ruling: a full board immediately before the bounded-orchestrator experiment.

---

Written under CDSFL note standard v2.0.
