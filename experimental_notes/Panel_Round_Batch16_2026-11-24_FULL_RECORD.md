# The batch 16 free panel round, 2026-11-24

Record written 2026-11-24T10:33:00+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

WHAT WAS REVIEWED

The batch 16 work, put to the 2 free panel seats on 2026-11-24 at 07:10 under the
standing instruction that every batch goes to a free panel before it lands, and
that what the panel proposes is tested before any of it is adopted. The seats
were cc2 and fable, both on the Max subscription. PANEL_ONLY was left unset
deliberately, so no paid seat was dispatched and the round cost nothing; paid
dispatch needs express authorisation and a committed ledger entry, and neither
exists for this round.

The brief ran to 11,331 characters and named 6 targets drawn from the batch: the
producer that wrote 286 duplicate sentences into the master task list, the
collapse script that repaired it, the index heading whose 54 inline pointers
registered as none, the ladder derived from guards that read outside the repository,
the watchdog's stall discriminator,
and the commit gate's own cost measurement.

WHY THE ROUND MATTERS MORE THAN ITS VERDICTS

The seats disagreed with the work on all 6 targets, and that is recorded as
entry B247 rather than smoothed away. The standing rule is that a panel's
proposal is a hypothesis and not a fix, so each disagreement was reproduced by
execution before anything was adopted or rejected. That testing is where the
round earned its cost.

WHAT THE TESTING FOUND, IN BOTH DIRECTIONS

2 of the seats' own figures do not reproduce and are recorded as not
reproducing: a count of 1,024 qualifying inputs against a measured 8,100, and a
redundancy of 25 of 45 against a measured 32 of 45, which is 0.711111. The
second gap has a stated cause rather than a mystery: the batch grew from 46
staged files to 57 between dispatch and testing, so the seat measured a smaller
changeset than the one under review.

Against that, 2 constructions of mine were faulty and the seats were right to
object to the reasoning even where their figures did not hold. Both were
corrected rather than reported as refutations of the seats.

1 further check is worth recording because it nearly produced a false claim. A
candidate repair returned by cc2 was compared against the committed file by
hash before any claim was published, and the 2 were byte-identical, so the seat
had not modified the gate at all. Publishing that as a proposed change would
have attributed work to a seat that did none.

WHAT WAS DONE WITH THE FINDINGS

Every finding that survived execution was applied inside batch 16 and is named
in that batch's commit message. Every finding that did not survive is recorded
with the measurement that refuted it, in the entries the batch lands. Nothing
from this round was adopted on the strength of a seat's assertion alone, and
nothing was discarded on the strength of mine.

WHY THIS NOTE EXISTS AT ALL

The commit gate refused the batch because this round had been dispatched and had
no full record naming it. The refusal was correct. A round that produced 2 seat
replies and 80,998 characters of seat proposals, and then went unwritten, is a
panel round whose findings exist only in a log directory nobody reads. The gate
caught a real omission rather than a formality, and the omission was mine.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# Batch 16 review: are this batch's 3 instrument repairs sound, and is its break-even argument well-posed?

<!-- figure: per-board growth slope | scripts/why_is_the_board_getting_slower_2026-11-23.py | 17.396874 -->
<!-- figure: per-board slope p-value | scripts/why_is_the_board_getting_slower_2026-11-23.py | 1.064722e-32 -->


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `scripts/why_is_the_board_getting_slower_2026-11-23.py` | `bff1406339f5119b` | 15097 | 2026-11-24T06:02:48+00:00 |
| `scripts/amend_the_split_originals_2026-11-24.py` | `818a6e579264d4d5` | 6494 | 2026-11-24T05:52:06+00:00 |
| `scripts/collapse_the_duplicated_amendments_2026-11-24.py` | `9c18ea8c0ccf8a88` | 4175 | 2026-11-24T05:52:07+00:00 |
| `scripts/which_guards_read_outside_the_repo_2026-11-24.py` | `71027fb986f87baa` | 7096 | 2026-11-24T06:24:46+00:00 |
| `scripts/which_guards_does_this_commit_risk_2026-11-22.py` | `a0e04df2e98b7943` | 13033 | 2026-11-24T06:25:31+00:00 |
| `experimental_notes/CDSFL_MASTER_TASK_LIST.md` | `e4c77be9fce2667a` | 2404025 | 2026-11-24T07:06:51+00:00 |
| `.cdsfl_tmp/precommit_durations.jsonl` | `7d962e02c0ccd349` | 15577 | 2026-11-24T05:32:15+00:00 |

## ★ WHICH FIGURES IN THIS BRIEF HAVE A COMMITTED PRODUCER, AND WHICH DO NOT

**2 of the figures above are DECLARED and were re-executed by the brief
validator before this was sent**: the per-board growth slope 17.396874 s and its
p-value 1.064722e-32, both from
`scripts/why_is_the_board_getting_slower_2026-11-23.py`.

**The rest were computed in-session and have NO committed producer**, which this
project's `measured-rate-travels-with-its-script` names as a defect rather than a
convenience: 0.133531 with its interval [0.101315, 0.174008]; 840.27; 2651.53;
0.316900; 0.478261 with its interval [0.379121, 0.579143]; and the 2.3 MB size.
They are stated so you can check them, not so you can rely on them.

**TREAT THAT AS PART OF THE TASK.** Re-derive any figure you intend to reason
from, and say which of them you could not reproduce. A figure you cannot
reproduce is a finding in its own right and ranks above threshold, because this
batch's own entry B244 records 4 confidence-interval bounds that were typed
rather than computed and were wrong by 0.000930 to 0.002432 — close enough that
no reading could have caught them.

## REQUIRED SECTION 1 — The question

**THE SINGLE QUESTION: of the 3 instrument repairs this batch makes and the 1
quantitative argument it rests on, which are wrong?**

The batch is 46 staged files in `Constraint_Engineering` on branch
`sim/shakedown-2026-09-29`, not yet committed. The artefacts under review, by path:

- `scripts/amend_the_split_originals_2026-11-24.py` — the producer whose path
  resolution let its own guard edit the live task list.
- `scripts/collapse_the_duplicated_amendments_2026-11-24.py` — the repair.
- `scripts/why_is_the_board_getting_slower_2026-11-23.py` — `board_guard_count`,
  which under-counted the gate's guards by 2, plus a new per-board growth slope.
- `scripts/which_guards_read_outside_the_repo_2026-11-24.py` and
  `scripts/which_guards_does_this_commit_risk_2026-11-22.py` — the out-of-tree
  ladder input and the ladder that now unions it.
- `experimental_notes/CDSFL_MASTER_TASK_LIST.md` — entries B238 to B245.
- `hooks/pre-commit` — the `GUARDS` list, now 337.

**The facts, each measured.** (a) The producer resolved its target from
`__file__` and never consulted the working directory, and its repeat-run check
searched for a SHOUTED marker the template no longer wrote, so **286 copies of a
sentence reached 13 entry lines, 22 each, where 13 belong**; the repair removed
154,686 bytes from 13 lines, claimed lossless by per-line length arithmetic.
(b) `board_guard_count` matched whole-file lines, so the first guard (sharing its
line with `GUARDS="`) and the last (carrying the closing quote) never matched:
**334 reported as 332**. (c) The ladder derives at-risk guards from the staged
diff, so **45 of 337 = 0.133531**, Wilson [0.101315, 0.174008], that read
out-of-tree surfaces were unselectable; the new producer had **0 callers** until
wired, and wiring moved the deciding set from 71 to 84. (d) The break-even
argument: ladder 840.27 s against a board averaging 2651.53 s gives
**q\* = 0.316900**, and the gate refuses **44 of 92 = 0.478261**, Wilson
[0.379121, 0.579143].

## REQUIRED SECTION 2 — Use the harness

**Form your answer by RUNNING the machinery, not by describing it.** A seat that
returns prose about a fix without having executed anything has not answered.

**The TWO-SIDED GATE is the instrument that bears directly on this question, and
it is not decorative here.** The break-even argument in (d) is a statement about
the gate's own operating characteristic: q\* = L/B is worth paying only if the
gate's refusal probability exceeds it. The gate's refusal record lives in
`.cdsfl_tmp/precommit_durations.jsonl` and is read by
`scripts/why_is_the_board_getting_slower_2026-11-23.py`. **Run that producer.**
It should report the refusal rate, the per-board growth slope (expected near
17.396874 s per board over 119 determinate rows, p near 1.064722e-32) and the
guard count (expected 337). Say whether it does, and whether the refusal rate it
prints supports or refutes q\* as a decision rule — in particular whether a
1-shot ladder cost may be compared against a board that is itself run more than
once per landed commit.

**The SEVERITY MODEL is the second instrument.** Apply it to the 286-copy
duplication: a defect that silently multiplied a 2.3 MB artefact's content by 22
on 13 lines while every instrument reported success. State what severity it
returns and whether that is above or below this project's CRITICAL cut, and say
whether the 2-sided gate would have caught it — it did not, which is itself a
datum about the gate's coverage.

## REQUIRED SECTION 3 — Produce a fix, and test it

A finding without a fix is incomplete. **A fix without a runnable falsifier that
you have EXECUTED is a hypothesis, not a fix.** Report the exact command you ran
and the output you saw, pasted, not summarised.

**DELIVER THE FIX AS A FILE, written INTO the sandbox repository tree at its real
path** — for example `bench/tests/test_<name>_2026-11-24.py` or
`scripts/<name>_2026-11-24.py`. A fix described in prose is not delivered, and a
fix written to scratch space is destroyed when the sandbox is torn down. Rounds 5
and 6 of 2026-09-10 returned 0 source files for exactly that reason while both
seats reported writing and running working code.

**Where more than 1 repair is in play, apply composability as the founder defines
it:** compose ONLY on a DEMONSTRATED advantage over each fix alone, where the
demonstration is a MEASUREMENT and not a judgement, and prefer the single fix
wherever it performs as well. Asking merely whether the repairs compose, conflict
or are independent is the weak non-interference form his definition explicitly
excludes.

**The 6 targets, in priority order.**

1. **The lossless claim.** Is per-line length arithmetic — rebuilt line shorter
   by exactly (n-1) times the sentence length, and containing the sentence once —
   sufficient to prove nothing else was removed? Name a concrete input where it
   passes and bytes were still lost. Write the falsifier.
2. **The ladder's fail-safe.** A surface with no recorded baseline counts as
   MOVED. Name a state where that NARROWS the ladder instead of widening it, or
   where it makes the ladder the whole gate.
3. **The break-even argument** (see Section 2).
4. **B244's direction claim.** 17 of 17 disagreements run 1 way, exact binomial
   p = 1.525879e-05 on a sign test. Is a sign test admissible when the 17 entries
   are not independent draws — they share a classifier and a corpus? If not, name
   the instrument that is, and run it.
5. **B245's proposed fix.** Summing CPU over a descendant tree to distinguish
   working from hung. Name a workload where that reports progress on a genuinely
   hung run. The drafted patch is at
   `scripts/patch_the_stall_probe_walks_the_tree_2026-11-24.py` in the session
   scratchpad and is NOT applied.
6. **Any addition in this batch reaching no caller**, which `additive-standard`
   forbids in its symmetric form. The out-of-tree producer was 1 such; find
   another or state that there is none and how you checked.

## REQUIRED SECTION 4 — What would refute you

**Before you conclude, state what evidence would overturn your own answer**, per
finding. A verdict with no stated refutation condition is an opinion and will be
recorded as one. Where your falsifier passed, say what a failing version of it
would have looked like, so a reader can tell the test was capable of failing.

## REQUIRED SECTION 5 — Output shape

Return these fields, named, in this order:

1. `verdict` — for each of the 6 targets: WRONG, SOUND, or UNDECIDABLE, with 1
   sentence each.
2. `reasoning` — the derivation per target, premises first.
3. `falsifier` — for each fix you propose: the file path you WROTE it to, the
   exact command you RAN, and the output you SAW, pasted verbatim.
4. `harness_output` — what the board-growth producer and the severity model
   actually printed when you ran them, pasted.
5. `refutation_conditions` — what would overturn each verdict.
6. `strongest_disagreement` — **your single strongest disagreement with this
   brief's own framing, and use the word "disagree" when you state it.** Entry
   B238 measured the previous round of this panel and found the word "disagree"
   and its inflections occurred 0 times in both seats' replies, so the detector
   that harvests disagreement from a round had nothing to read. If you genuinely
   disagree with nothing, say so explicitly and name the evidence that would
   change your mind. Agreement indistinguishable from silence is worthless here.
7. `passes_run` — how many falsification passes you ran, and what the last one
   added.

## REQUIRED SECTION 6 — Termination

**Stop on diminishing returns**, which is this project's own criterion: stop when
a further pass produces no new finding above the real-world-consequence threshold
— a finding is above threshold if missing it could cause a wrong commit, a lost
artefact, a false alarm on healthy work, or a figure quoted to the founder that
is not reproducible. Up to 5 passes. **Report how many you ran** in `passes_run`.
Do not generate findings to fill the budget; 2 passes that converge is a complete
answer and is preferred to 5 that pad.

## Rules

- Peer-model confirmation votes are NOT evidence. Programmatic confirmation or a
  human ruling are the only 2 routes.
- Do not propose removing a feature without a committed measurement showing the
  replacement dominates on a named property.
- Every proportion you report carries a confidence interval.

*Written under CDSFL note standard v1.9.*


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 40 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel panel_batch16_20261124T071000Z) -->

All four artefacts under review are byte-identical to dispatch; I added 4 files and modified nothing. Converging at 4 passes.

---

## 1. `verdict`

| # | Target | Verdict | One sentence |
|---|---|---|---|
| 1 | The lossless claim | **WRONG** | The first assertion is a provable identity of `str.split` and therefore carries zero evidence, and neither assertion is a whole-file statement, so a CRLF task list passes both while losing one CR byte per line. |
| 2 | The ladder's fail-safe | **WRONG** | `--record` is a reporting flag with no coupling to whether the guards ran, so observing what moved narrows the out-of-tree input from 9 guards to 0 with 0 guards run in between; the second disjunct ("makes the ladder the whole gate") is **not** reached — the ceiling is 45/337, Wilson [0.101315, 0.174008]. |
| 3 | The break-even argument | **WRONG (ill-posed, not mis-arithmetic)** | `q* = L/B` is a threshold on the **ladder's** refusal probability `q`, and the batch compares it to the **board's** rate `r`; z3 proves `{ladder refuses} ⊆ {board refuses}` so `q ≤ r`, making `r > q*` necessary and not sufficient — and `q` is nowhere measured. |
| 4 | B244's direction claim | **WRONG** | The second classifier returns HIS for all 37 entries, so the disagreement set *is* the set where the first says MINE and its direction is forced with probability 1; `17 = 37 − 20` arithmetically, the sign test's alternative is unfalsifiable, and the admissible instrument (Cohen's κ) returns **exactly 0**. |
| 5 | B245's proposed fix | **WRONG (incompletely measured)** | Tree-wide CPU reports QUIET BUT WORKING on a run whose log is a fixed point, measured at +1.0125 s/s against a 0.02 s floor; the defect diagnosis is right but the replacement is not shown to dominate because specificity is unmeasured. |
| 6 | An addition reaching no caller | **WRONG — one more found** | `--paths-only` on `which_guards_read_outside_the_repo_2026-11-24.py:141` has no caller, no documentation entry and no test, and separately **25 of 45** of that producer's guards (0.555556, Wilson [0.411761, 0.690611]) are byte-identical to what the diff input already selects. |

## 2. `reasoning`

**Target 1.** Premises: `parts = line.split(amend)` gives `len(parts) = n+1` and `Σlen(parts) = len(line) − n·len(amend)`. Therefore `len(parts[0] + amend + "".join(parts[1:])) = len(line) − (n−1)·len(amend)` **identically, for every input**. The repair's first assertion is that identity; it cannot fail. Exhausted over all strings of length ≤ 12 on a 2-letter alphabet: 1,024 qualifying inputs, 0 failures. The second assertion *can* fail — rejoining `"Xa"` to `"b"` manufactures a fresh `"ab"` at the seam, verified — but it fails as a *refusal*, which is safe.

The concrete input where both pass and bytes are lost: `read_text(encoding="utf-8")` opens with `newline=None`, i.e. universal newlines, so CRLF → LF **before any line is examined**; `write_text` emits LF on POSIX. Executed on a 26-line CRLF task list: accounted removal **154,686 B** (reproducing the batch's own figure exactly) plus **26 B unaccounted** = 1 CR per line, both assertions silent. Latent on the dispatched artefact (0 CR bytes measured in the live 2,404,025-byte file, and 0 occurrences of the other seven characters `splitlines` treats as line boundaries) — but the claim under review is *lossless by construction*, and the construction does not deliver it.

The same shape is **worse** in the sibling producer: `amend_the_split_originals_2026-11-24.py:102` uses `splitlines()` **without** `keepends` and rejoins with `"\n"`, so `\v \f \x1c \x1d \x1e \x85 U+2028 U+2029` all become newlines. In *this* file that splits an entry line in two — the exact harm its own docstring warns about ("a new line between them silently strips the entry's state").

**Target 2.** The stated invariant is that no baseline widens. The narrowing sequence, executed: surface moves → `guards_to_add()` returns 9 → operator runs `--record` *to see what moved* → `guards_to_add()` returns **0**, with 0 guards run in between. The movement was consumed by an observation. Second mechanism: `digest()` returns the literal `"ABSENT"` for a missing path and `--record` persists it, so on a machine where the five absolute home paths don't resolve, one `--record` freezes all five and the report prints `unchanged` — a path misconfiguration rendered as health. The second disjunct is refuted by measurement: the union over all five surfaces is 45 of 337, upper Wilson bound 0.174008, so it cannot approach the gate.

**Target 3.** Derived with SymPy: solving `N(L + (1−q)B) = NB` for `q` gives `q* = L/B` with `N` cancelled — so **multiplicity does not move the threshold**, contrary to the brief's framing; it scales the saving `N(qB − L)`, which is linear in `N`. The defect is the substitution. The ladder runs `S ⊆ G` on the same tree (`deciding = (naming & board) − CONTAINS_THE_BOARD`), so z3 returns **unsat** for "ladder refuses ∧ board does not" (proving `q ≤ r`) and **sat** for the converse (proving the inequality is strict in general). B241's own datum — ladder 2 failures where the board found 5 — puts recall below 1. So `r = 0.487395 > q* = 0.316900` is the necessary condition met and nothing more. `q*` also swings with an unnamed base: 0.396582 (whole ledger), 0.316900 (last 60), 0.284000 (last 20). And `44/92 = 0.478261` **is reproducible** — it is the first 92 determinate rows, window 2026-11-08T22:13:13Z → 2026-11-22T08:00:02Z — so it is a stale window, not a typed figure.

**Target 4.** Premises from B244: classifier A says 20 of 37 HIS; classifier B says **37 of 37** HIS. Then `disagreements = 37 − 20 = 17` by arithmetic, and every disagreement must be (A=MINE, B=HIS) with probability 1. "17 of 17 in one direction" is not an observation; it is an algebraic consequence of B being constant. No dataset with a constant second rater can produce a mixed result, so the sign test's alternative is unfalsifiable and its p-value measures nothing. The quoted `1.525879e-05` is exactly `2⁻¹⁶` (SciPy and Wolfram Language agree to 20 digits). McNemar exact returns the *same* value because it *is* the sign test. The admissible instrument is Cohen's κ: with one constant rater, `p_o = p_e = a/n` so `κ = 0` exactly — proved symbolically in SymPy and independently in Wolfram Language, and returned as `0.0` by `sklearn.metrics.cohen_kappa_score`. Byrt bias index = 0.459459. **The finding B244 wants survives and is stronger without the test**: classifier B is a constant function on this population, so it carries no discriminating information at all.

**Target 5.** The drafted patch is absent from this tree (the brief states it is in the session scratchpad), so I tested the mechanism B245 specifies. Workload that defeats it: a descendant busy-polling for a condition that can never hold, while the watched process is blocked forever on a pipe. Measured: named-pid CPU flat (verdict STALLED — B245's own finding reproduced), tree CPU **+1.0125 s over 1.0 s** against the subject's parsed 0.02 s floor (verdict QUIET BUT WORKING), log a fixed point, process alive. The honest scope: a watched process that busy-waits already defeats the single-pid probe, so B245 does not *open* the false all-clear — it widens its surface from one process to the whole descendant tree, and measures only sensitivity.

**Target 6.** `--paths-only` on the out-of-tree producer reaches no caller, appears in no document and is pinned by no test — unlike the *ladder's* `--paths-only`, which is cited in `docs/GLOSSARY.md`, `docs/REPRODUCING.md`, `resources/RECOVERY.md` and pinned by four tests. The existing guard `test_the_out_of_tree_ladder_binds_2026-11-24.py` has 10 tests and covers `digest`, `gate_guards`, `guards_naming` and `SURFACES` — zero touch `--record`, `SIDECAR` or `--paths-only`. Separately: for both twinned surfaces the set difference `surface − diff` is **exactly empty** (23−23 and 2−2), because both inputs match on the same basename token, so the genuinely new contribution is 20 of 337 = 0.059347, Wilson [0.038743, 0.089884], not 45.

## 3. `falsifier`

All four files written **into the sandbox repository tree at real paths**. Commands and output verbatim.

**(a) `bench/tests/test_the_collapse_is_lossless_at_the_whole_file_2026-11-24.py`** (12,667 B) — falsifier + the whole-file fix `whole_file_invariant`.
```
$ python3 -m pytest -q -p no:cacheprovider bench/tests/test_the_collapse_is_lossless_at_the_whole_file_2026-11-24.py
  lines 26; accounted 154686 B; UNACCOUNTED LOSS 26 B; CR before 26 after 0
FALSIFIED
E   AssertionError: FALSIFIED: the per-line length arithmetic and the per-line count check
    both PASSED, and 26 byte(s) outside the amendments were still removed -- 1 CR per
    line, from universal-newline translation in read_text/write_text. The per-line check
    cannot see it.
FAILED ...::test_crlf_task_list_passes_every_per_line_check_and_still_loses_bytes
1 failed, 7 passed in 0.34s
```

**(b) `bench/tests/test_the_out_of_tree_baseline_can_narrow_the_ladder_2026-11-24.py`** (11,971 B) — falsifier + the fix predicate `may_record`.
```
$ python3 -m pytest -q -p no:cacheprovider -s bench/tests/test_the_out_of_tree_baseline_can_narrow_the_ladder_2026-11-24.py
  ladder owed BEFORE --record : 9 guard(s)
  ladder owed AFTER  --record : 0 guard(s)
  guards actually RUN in between: 0
FALSIFIED
  after recording an ABSENT surface, the report says: ['substituted surface token=MEMORY.md   unchanged']
  ceiling 45 of 337 = 0.133531, Wilson [0.101315, 0.174008], Clopper-Pearson [0.099093, 0.174568]
  token CDSFL_MASTER_TASK_LIST.md
    out-of-tree surface : 23 / diff-derived, twin staged : 23 / surface MINUS diff : 0
  token CDSFL_Agent_Operational_Plan.md
    out-of-tree surface : 2 / diff-derived, twin staged : 2 / surface MINUS diff : 0
  of 45 out-of-tree guards, 25 are reachable via a tracked twin = 0.555556, Wilson [0.411761, 0.690611]
  genuinely new contribution 20 of 337 = 0.059347, Wilson [0.038743, 0.089884]
  may_record(attested=False) -> False: REFUSING to record: 1 surface(s) are MOVED with
    guards owed (substituted surface). Recording now forgets the movement without any
    guard having run. Run the ladder's deciding set first, then pass --record --ran-the-guards.
E   AssertionError: FALSIFIED: `--record` reduced the out-of-tree input from 9 guard(s)
    to 0 with 0 guards run in between. The fail-safe the docstring describes holds only
    until someone looks.
1 failed, 5 passed in 1.80s
```

**(c) `bench/tests/test_a_tree_wide_cpu_probe_can_clear_a_hung_run_2026-11-24.py`** (11,486 B).
```
$ python3 -m pytest -q -p no:cacheprovider -s bench/tests/test_a_tree_wide_cpu_probe_can_clear_a_hung_run_2026-11-24.py
E   AssertionError: FALSIFIED: tree-wide CPU advanced 1.0125 s in 1.0 s, over the
    subject's 0.02 s floor, so B245's probe emits QUIET BUT WORKING -- while the log is
    a fixed point, the watched pid is blocked forever on a pipe, and the only active
    descendant polls for a condition that can never hold. A hang reported as healthy.
1 failed, 5 passed in 10.60s
```
**Declared substitution.** `ps` is denied in this sandbox (`PermissionError: [Errno 1] Operation not permitted: 'ps'`), so the subject's `_cpu_seconds` returns `None` for every pid here and the file falls back to `psutil.Process.cpu_times` for the *read* while parsing the *threshold* and reusing the *decision rule* from the subject's source. On a machine where `ps` is permitted it exercises the real reader unchanged. Incidentally: under confinement the subject reports `STALLED ... (CPU time unavailable)` — fail-loud, the safe direction, so not a defect.

**(d) `scripts/is_the_pre_board_ladder_worth_its_cost_2026-11-24.py`** (8,642 B) — the missing producer for `q*`, `L`, `B` and `r`, each with its window and interval. Output in `harness_output` below.

**Composability, as the founder defines it.** I do **not** compose (a) with (b) or (c). Measured: each falsifier fires alone and the three touch disjoint subjects (a text-rewrite invariant, a digest sidecar, a process probe). I have **no measurement** showing a composed fix dominates any single one on a named property, so per the standing directive the single fixes are preferred. Within (a) I *do* compose two clauses — whole-file byte-length **and** amendment-stripped byte equality — and that composition is demonstrated, not judged: `test_the_whole_file_invariant_catches_what_the_per_line_check_misses` shows the length clause alone fires on the CRLF case, while the docstring's stated failure of the length clause alone (a compensating loss) is what the equality clause covers; `test_the_whole_file_invariant_passes_on_the_lossless_case` shows the pair does not cry wolf.

## 4. `harness_output`

**The board-growth producer** — reproduces every declared figure.
```
$ python3 scripts/why_is_the_board_getting_slower_2026-11-23.py
  determinate boards: 119
  mean   35.31 min   median 34.67 min
  LONGEST EVER RECORDED 55.22 min = 0.920 h
  ★ boards exceeding 3 HOURS: 0 of 119
  refusal rate 58 of 119 = 0.487395, Wilson [0.399397, 0.576181]
  so landing 1 batch costs about 1.95 boards in expectation
  GROWTH  slope 1.6996 min/day  p = 1.672976e-26  R^2 = 0.6224
  GROWTH PER BOARD  slope 17.396874 s/board  p = 1.064722e-32  R^2 = 0.7038
          95% CI [15.351955, 19.441793] s/board;  OLS agrees to 1.07e-14
          Kendall tau 0.764157 p = 7.069108e-35; Spearman rho 0.909679 p = 1.807121e-46
          first 59 boards mean 1577.00 s against last 60 at 2651.53 s
  guards on the board NOW: 337
```
Slope **17.396874**, p **1.064722e-32**, 119 determinate rows, **337** guards — all three declared figures confirmed. `337` independently re-derived from `hooks/pre-commit`: 337 block lines, 337 guard matches, 337 unique, 0 missing files, 0 non-matching non-blank lines. The `board_guard_count` repair is **SOUND**. `2651.53` is the **last-60** mean, not the ledger mean (2118.78) — the brief calls it "a board averaging 2651.53 s" without naming the window.

**Does the printed refusal rate support `q*` as a decision rule? No.** It prints `r`, and `q*` is a threshold on `q`. z3: `{ladder refuses ∧ ¬board refuses}` given `S ⊆ G` → **unsat**; the converse → **sat**. So `r` is an upper bound on `q`, and `r > q*` would read identically whether the ladder's recall were 1.0 or 0.0.

**The break-even producer I wrote:**
```
$ python3 scripts/is_the_pre_board_ladder_worth_its_cost_2026-11-24.py
  break-even q        : q* = L/B          -> N has CANCELLED
  saving per landed commit = N*(B*q - L)  (linear in N)
  B [whole ledger, 119 boards] = 2118.78 s -> q* = 0.396582, bootstrap 95% [0.375371, 0.424211]
  B [last half, 60 boards]     = 2651.53 s -> q* = 0.316900, bootstrap 95% [0.306143, 0.332932]
  B [last 20 boards]           = 2958.70 s -> q* = 0.284000, bootstrap 95% [0.275516, 0.292879]
  BOARD refusal rate r = 58 of 119 = 0.487395, Wilson [0.399397, 0.576181]
  the batch quotes 44 of 92 = 0.478261. REPRODUCED as the FIRST 92 determinate rows:
  44 of 92 = 0.478261, Wilson [0.379121, 0.579143], window 2026-11-08T22:13:13Z to 2026-11-22T08:00:02Z.
```
Figures I **could** reproduce: 17.396874, 1.064722e-32, 337, 0.133531 with [0.101315, 0.174008], 2651.53, 0.316900, 0.478261 with [0.379121, 0.579143], 154,686 B, 45/337. Figures I could **not**: `840.27` has no producer and no variance — it is a single observation and I accepted it as an input rather than re-deriving it; the `2.3 MB` size is **2,404,025 B = 2.29 MiB / 2.40 MB**, so it is correct in MiB and not in MB.

**The severity model, applied to the 286-copy duplication.** CDSFL declares no numeric severity scale of its own for review findings, so per the core directive (`σ_d = none` ⇒ inherit the application domain's ordering and critical level, and *say so* rather than supply a number) I report an ordinal, not a figure. On the §10 materiality ordering, inheriting the application domain's critical level: the defect lands in **category 3, verification-integrity corruption** — a guard mutated the artefact it guards — and additionally **category 5, unreproducibility**, since every run of the guard changed the subject. Therefore `c_d(f) ≽_d θ_d`: **at or above the CRITICAL level**. No average, no sum, no interpolation — a single selected category, as the directive requires.

**Would the two-sided gate have caught it? No, and the ledger says so.** On 2026-11-24 the gate ran 4 determinate boards: 3 refusals naming `cheap-guards-red:test_the_spoken_copy_is_not_older_than_its_record`, `test_panel_rounds_have_a_full_record` and `test_panel_records_are_preserved` — all unrelated — and **1 clean exit 0 at 03:23:53**. None of the 337 guards names the task list's byte size or an amendment count. **I checked and discarded a tempting coincidence:** there are exactly 22 `note-lint-ratchet-worsened` refusals in the ledger and exactly 22 copies per entry, but those 22 refusals span 2026-11-09 to 2026-11-23 and so predate the duplication. The match is spurious and I am reporting it as spurious rather than as the gate having caught it.

## 5. `refutation_conditions`

- **T1** — overturned if someone exhibits a strictly-increasing CR count under `read_text`/`write_text` on POSIX, or shows `.cdsfl_tmp`/CI never delivers a CRLF task list *and* that `splitlines()`-without-keepends in the sibling producer is unreachable for all eight boundary characters. A **failing** version of my passing control (`test_lf_task_list_really_is_lossless`) would have shown a byte delta ≠ 154,686 on LF input — it did not, which is why the CRLF delta of +26 is attributable to translation and not to the repair.
- **T2** — overturned by a committed caller that records the sidecar *only after* the deciding set has run, or by evidence `--record` is unreachable to an operator. My capability-inverse test (`may_record` permits the attested and the idle paths) would have failed had the fix been a blanket refusal.
- **T3** — overturned by a logged measurement of `q` exceeding 0.316900 on a named window. Also overturned if `S ⊄ G` — e.g. if the ladder ever ran a guard off the gate's list as *deciding* — which would break the z3 containment; the `advisory` partition currently prevents that.
- **T4** — overturned if the second classifier is **not** constant on some population both can see, i.e. if it ever returns MINE. Then the signs are not forced, the sign test becomes admissible, and κ > 0.
- **T5** — overturned by a committed measurement of the tree probe's false-all-clear rate showing it is 0, or by a drafted patch that gates the tree sum on a progress artefact as well as CPU. My scope test would have *failed* had the named-pid probe refused the self-busy-waiting process — it did not, which is what limits my claim to "widens", not "opens".
- **T6** — overturned by a caller, document reference or test for the out-of-tree `--paths-only`; and by a staged diff in which a twinned surface's guards are *not* selected by the diff input (my set differences were exactly empty, so a single non-empty difference refutes the redundancy figure).
- **Everything above** is overturned if the live tree has diverged from the six digests I verified byte-identical at the end of the run.

## 6. `strongest_disagreement`

**I disagree with the brief's framing of the break-even question.** Section 2 asks "whether a 1-shot ladder cost may be compared against a board that is itself run more than once per landed commit", which frames multiplicity as the flaw. It is not. Solving `N(L + (1−q)B) = NB` for `q` gives `q* = L/B` with `N` cancelling identically — multiplicity scales the saving `N(qB − L)` and leaves the threshold untouched. Pointing at multiplicity sends a reader to a term that cancels, and away from the substitution that actually breaks the argument: `q*` bounds the **ladder's** refusal probability, the brief compares it to the **board's**, and `q ≤ r` is provable by set containment (z3: unsat). What would change my mind: a model in which the ladder *reduces the number of fix cycles* — e.g. if a cheap early refusal caused an operator to batch fixes differently, making `N_ladder < N_board`. Then `N` no longer cancels and multiplicity becomes load-bearing. I see no measurement of `N` under either policy, so I cannot rule that out; I can only say the brief asserts the multiplicity concern without it.

I also disagree, more mildly, with the brief calling `0.478261` a figure "stated so you can check them, not so you can rely on them" alongside the typed-interval cautionary tale of B244. It is fully reproducible as the first 92 determinate rows with its Wilson bounds matching to six places. Its defect is a **missing window**, not a missing producer — a different repair.

## 7. `passes_run`

**4 passes**, converged.

1. Read all five scripts and entries B238–B245; ran the board producer; confirmed 337 / 17.396874 / 1.064722e-32 / 119; flagged the refusal-rate mismatch.
2. Derived the `str.split` identity; built and fired the CRLF falsifier; reproduced 154,686 B; found the sibling producer's `splitlines()`-without-keepends.
3. Measured the ladder redundancy (set difference exactly 0 on both twins); fired the `--record` narrowing; derived κ = 0 in SymPy, sklearn and Wolfram Language; wrote the break-even producer; proved `q ≤ r` in z3; located 44/92 as the first-92 prefix.
4. Discovered `ps` is denied in this sandbox, rebuilt the stall-probe falsifier on a declared `psutil` route and fired it at +1.0125 s/s; swept for unreached additions and found the out-of-tree `--paths-only`; checked and **discarded** the 22-refusals/22-copies coincidence; re-verified all six artefact digests unchanged.

**What the last pass added:** the target-6 second instance (`--paths-only`, no caller, no doc, no test), and the discarded coincidence — which matters because it is the one place in this review where a tempting correlation would have reversed the answer to "did the gate catch it". A fifth pass had no named mechanism left to examine, so by the project's own continuation rule I stopped.

**Two sandbox artefacts, declared so they are not read as findings.** This copy is not a git repository, so `test_the_risked_guards_come_from_the_diff_2026-11-22.py` fails 2 of 4 in `TestThePrintedCommandIsRunnable` with `git diff --cached ... exit status 129`, and the suite's DONE-marker check then reports B210/B216/B241 as completion claims with failing evidence. Both are consequences of the staging, not of the batch. `ps` being denied is the second.

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 41 recorded tool call(s).

<!-- verbatim-begin: fable (panel panel_batch16_20261124T071000Z) -->

All 15 falsifier tests green. Final answer.

---

# verdict

| # | Target | Verdict |
|---|---|---|
| 1 | Lossless claim | **WRONG** — the per-line length assert is an identity of `str.split`/`str.join` and holds for *every* input, so it proves nothing about *which* occurrences were removed; a line where producer duplicates precede a legitimate quoted occurrence passes both asserts while the quotation is gutted (executed). The applied repair itself did no damage — every amendment occurs exactly once in the whole file, so the hazard was latent. |
| 2 | Ladder fail-safe | **WRONG in one direction, with the brief's other alternative refuted** — "no baseline counts as MOVED" can only widen, and no reachable state makes the ladder the whole gate (its ceiling is the 45-guard union); but the *consumer's* error path inverts the fail-safe to the **empty set** (executed: an unreadable surveyed file ⇒ `PermissionError` ⇒ `except Exception` ⇒ `set()`), and at dispatch the no-baseline state is **permanent**: the sidecar does not exist and nothing in the tree ever calls `--record`. |
| 3 | Break-even argument | **WRONG as posed** — the deciding probability is not the board's refusal rate but c·q where c = P(ladder catches \| board would refuse); with B241's own c = 2/5, the point estimate flips to LADDER DOES NOT PAY (0.194958 < 0.316900) and the interval straddles q\*, so the decision is UNDECIDED, not settled. The quoted 44/92 is also a stale window (see reasoning). |
| 4 | B244 direction claim | **Split**: the sign test is **inadmissible** as inference (the 17 are not independent draws — they are a *census* of a deterministic population), but the direction claim itself is **SOUND** as complete enumeration, which is the admissible instrument and which I ran. |
| 5 | B245's proposed fix | **WRONG in its justifying claim** — "a genuinely hung tree … every member is frozen by definition" defines hung as zero-CPU, which is circular; a livelocked descendant (spin-wait) accrues CPU on a run that provably never finishes, and the tree probe calls it working (executed). The fix is still strictly better than the single-pid probe; its residual blind spot must be stated, not defined away. |
| 6 | Additions reaching no caller | **FOUND ONE** — the `--record`/`SIDECAR` recording half of `which_guards_read_outside_the_repo_2026-11-24.py`: 0 callers pass `--record`, the sidecar is absent at dispatch, and the binds guard never touches `survey()`/`guards_to_add()`/`SIDECAR` despite its docstring claiming "both are asserted". |

Of the 3 instrument repairs: **`board_guard_count` is SOUND** (337 on 2 independent routes — the producer's `GUARDS`-block regex and `gate_guards()`'s `findall` — agreeing exactly; first and last guard now counted); the **collapse repair's execution is sound but its lossless claim is overstated**; the **ladder union's wiring is sound** (union before partition, same classification rule) but its fail-safe inverts on error.

# reasoning

**Target 1.** Premise: for any string `s` containing `n` non-overlapping copies of `a`, `parts = s.split(a)` satisfies `Σlen(parts) = len(s) − n·len(a)`; rebuilding with one copy gives length `len(s) − (n−1)·len(a)` *identically*. Therefore the assert cannot fail — verified by 2,000-input fuzz (0 failures) and by the falsifier's shape sweep. A check that cannot fail distinguishes nothing; specifically it cannot distinguish "n producer-appended duplicates" from "k duplicates + (n−k) legitimate occurrences". The sufficient condition is the defect's own mechanism: appended copies are **contiguous**, so every inner split part must be empty. The fix refuses otherwise. Checked against reality: all 13 amendments occur exactly once in the dispatched file (`txt.count(amend) == 1` for all 13), and Σ 21·len(amend) = **154,686 exactly**, confirming the claimed byte removal; file = 2,404,025 bytes = 2.293 MiB ("2.3 MB" reproduces).

**Target 2.** The producer maps *unknown* (no baseline) → MOVED → add guards. The consumer maps *unknown* (producer raised) → `set()` → add nothing, printing one note — to **stdout**, where `--paths-only` consumers read one path per line (the exact channel built after the 2026-11-23 scrape ran 8 of 44 guards). The same epistemic state gets opposite fail-safe directions depending on *where* the ignorance arises. Constructable state: one mode-000 file in the memory folder. Second half: with no sidecar and no `--record` caller, "later runs report only the surfaces whose digest has changed" has never once been true on a real run — the bounding mechanism the module's docstring says prevents "the ladder stops being bounded" is dead code.

**Target 3.** Per attempt: with ladder, E[cost] = L + (1−cq)·B; without, B. Ladder pays iff **cq > L/B**. The brief's rule sets c = 1 silently, which B241's own measurement refutes (board found 5, ladder found 2). With c = 2/5 Wilson [0.117621, 0.769276] and q = 58/119 = 0.487395 Wilson [0.399397, 0.576181]: cq = 0.194958 < q\* = 0.316900; conservative interval on cq [0.046977, 0.443242] straddles q\*. Also: **44/92 reproduces against the dispatched ledger only as the refusal count of the FIRST 92 determinate rows** — the oldest window — while B = 2651.53 is the mean of the **last 60**; mixed windows in one ratio. The committed producer prints 58/119. The brief's hinted objection (1-shot L vs 1.75 boards/commit) is *not* a defect: the fix-retry count is defect-driven and identical on both arms, so the repeat factor multiplies both sides and cancels. One refinement delivered: the quantity saved is the mean of *refused* boards in the window, 2708.09 s, slightly lowering q\* to 0.3103 — direction unchanged.

**Target 4.** p = 2·(1/2)¹⁷ = 1/65536 = 1.52587890625×10⁻⁵ exactly (Fractions; Wolfram Language concurs) — the arithmetic reproduces. Admissibility does not: a sign test models 17 independent Bernoulli(½) draws. Here both classifiers are deterministic functions of the same 37 fixed texts — there is no sampling mechanism, the 37 entries are the *entire population*, and one structural asymmetry (one classifier's attribution default) can flip all 17 at once, so the exchangeable unit is the classifier clause, not the entry; nominal p is anti-conservative by up to 2^(17−k) for k independent clauses. The admissible instrument is **complete enumeration**: I re-executed both classifiers at dispatch — hook route reports 20 of 37 his, tool route 37 of 37 his ⇒ 17 disagreements, all hook-MINE/tool-HIS. On a census, 17/17 is the population parameter; it carries no sampling error and needs no p-value. The *defect claim* stands; the *p-value* should be deleted, not repaired.

**Target 5.** Named workload: a descendant in spin-wait (livelock) — here `while True: x += 1` under a parent blocked on `wait()`. The run provably never terminates (the spin condition is unsatisfiable), the parent's CPU is frozen (current probe says STALLED — B245's near-miss), and tree CPU advances 0.5 s+ per 2.5 s sample (tree probe says QUIET BUT WORKING). Real-world instances: a deadlock with one spinlock holder, a nested `pytest --collect-only` stuck in an import cycle, a polling loop on a file that will never appear. The drafted patch itself is **not in the tree** (`scripts/patch_the_stall_probe_walks_the_tree_2026-11-24.py` absent — scratchpad only), so only the approach was falsifiable, and its justifying universal claim is false while its net direction is still an improvement.

**Target 6.** Checked by: `grep -rn -- "--record"` across `scripts/`, `bench/`, `hooks/` (all hits are other scripts' unrelated flags); `ls .cdsfl_tmp | grep digest` → absent; full read of the binds guard → no reference to `survey`, `guards_to_add`, `SIDECAR`, or `--record`. The two new guards themselves **are** wired (GUARDS lines 701–702 of 341-line hook, count 337 ✓).

**Severity model, applied (Section 2).** The duplication is §10 category 3 — verification-integrity corruption: the guard *was* the mutator of the artefact it guards — hence class HARD; measured by execution (286 counted) ⇒ confidence 1.0; computationally verified ⇒ Ver(True) = 1.0. **Sev = 1.0·1.0·1.0 = 1.0 on the §7.7 per-finding severity scale, above the 0.7 critical cut** (and it satisfies the cut's proven conjunctive form: HARD ∧ verified ∧ conf ≥ 0.7). Reported as a (value, scale-name) pair per §7.7.1; no cross-domain sum attempted. The two-sided gate did not and **could not** catch it: it is a panel-convergence instrument over finding counts and the critical-decay curve; it has no probe over artefact byte integrity, and the defect's only witness — the guard — reported green. That is a coverage datum: self-mutating-instrument defects are invisible to both the gate and the board as instrumented; GUARDS line 702 now covers this one instance only.

# falsifier

All paths repo-relative; all commands run from the sandbox repo root; outputs pasted verbatim (tails).

1. **`bench/tests/test_the_lossless_check_cannot_fail_2026-11-24.py`** (6 tests: identity fuzz, executed loss case, contiguity fix accepts real shape / refuses quoted and interleaved shapes) + fix in **`scripts/collapse_the_duplicated_amendments_2026-11-24.py`** (`collapse_line` with contiguity refusal).
   `python3 -m pytest -q -p no:cacheprovider bench/tests/test_the_lossless_check_cannot_fail_2026-11-24.py` → `6 passed in 0.27s`
   Post-fix dry-run on the live list: `python3 scripts/collapse_the_duplicated_amendments_2026-11-24.py` → `B170  line 2339  already 1 copy` / `lines needing collapse : 0` / `DRY RUN -- pass --apply to write`
2. **`bench/tests/test_the_out_of_tree_fail_safe_inverts_on_error_2026-11-24.py`** (6 tests: digest raises on unreadable file; `guards_to_add` propagates; the real consumer function returns `set()` on a raising producer; note on stderr not stdout; plus the 3 never-written `survey()` baseline-semantics tests) + fix in **`scripts/which_guards_does_this_commit_risk_2026-11-22.py`** (unavailability note → `sys.stderr`).
   `python3 -m pytest -q -p no:cacheprovider bench/tests/test_the_out_of_tree_fail_safe_inverts_on_error_2026-11-24.py` → `6 passed in 0.29s`
3. **`bench/tests/test_tree_cpu_calls_a_livelocked_tree_working_2026-11-24.py`** (constructed hung tree; parent CPU frozen, tree CPU advancing; probes on psutil because `ps` is denied in this sandbox — same cputime semantics).
   `python3 -m pytest -q -p no:cacheprovider bench/tests/test_tree_cpu_calls_a_livelocked_tree_working_2026-11-24.py` → `1 passed in 4.22s`
4. **`scripts/is_the_pre_board_ladder_worth_its_cost_2026-11-24.py`** (committed producer for the break-even, carrying the catch-rate term, every proportion with Wilson) wired by **`bench/tests/test_the_break_even_carries_the_catch_rate_2026-11-24.py`** (2 tests; the second proves the added term can change the decision, so it is not decorative).
   Combined run of all four files: `python3 -m pytest -q -p no:cacheprovider bench/tests/test_the_lossless_check_cannot_fail_2026-11-24.py bench/tests/test_the_out_of_tree_fail_safe_inverts_on_error_2026-11-24.py bench/tests/test_tree_cpu_calls_a_livelocked_tree_working_2026-11-24.py bench/tests/test_the_break_even_carries_the_catch_rate_2026-11-24.py` → `12 passed in 6.61s`

**Composability, per the founder's definition:** nothing is composed. Each fix is the single simplest sufficient repair for its own defect (contiguity refusal; stderr routing; catch-rate term; baseline-semantics tests), and I have no measurement showing any composed pair dominating either member alone, so none is claimed.

**One honest incident:** my first loss-case falsifier FAILED (quote-before-duplicates preserves the quotation, since the first copy is the one kept) — I corrected the arrangement to duplicates-before-quote and the loss reproduced. The failing version is what a falsifier incapable of failing would *not* have produced; it also sharpened the finding: the old logic destroys exactly one legitimate occurrence whichever side it sits on, differing only in *which* one.

**Note:** `scripts/collapse_the_duplicated_amendments_2026-11-24.py` and `scripts/which_guards_does_this_commit_risk_2026-11-22.py` now differ from their dispatch sha256 stamps because they carry the delivered fixes; diffs were printed at application time.

# harness_output

Board-growth producer (`python3 scripts/why_is_the_board_getting_slower_2026-11-23.py`), key lines verbatim:

```
  determinate boards: 119
  refusal rate 58 of 119 = 0.487395, Wilson [0.399397, 0.576181]
  so landing 1 batch costs about 1.95 boards in expectation
  GROWTH PER BOARD  slope 17.396874 s/board  p = 1.064722e-32  R^2 = 0.7038
          95% CI [15.351955, 19.441793] s/board
          statsmodels OLS agrees to 1.07e-14
          Kendall tau 0.764157 p = 7.069108e-35; Spearman rho 0.909679 p = 1.807121e-46
          first 59 boards mean 1577.00 s against last 60 at 2651.53 s
  guards on the board NOW: 337
```

It reports exactly the declared slope, p-value and guard count. Its refusal rate **refutes 44/92 as the current figure** and still **exceeds the naive q\*** — but the naive rule is not the right rule (above). Severity model output (computed from the §7.7 table, since the model is a 3-factor product): `Sev = W(HARD)*conf*Ver(True) = 1.0 >= 0.7 cut: True` → **CRITICAL, (1.0, §7.7 per-finding severity scale)**. New break-even producer output pasted in full earlier; verdict line: `UNDECIDED -- the c*q interval straddles q*`.

**Figure reproduction ledger** (the task the brief set): reproduced exactly — 17.396874, 1.064722e-32, 337, 2651.53 (committed: it is the producer's own last-60 half-split line, see disagreement 3), 0.133531 [0.101315, 0.174008], 0.316900, 2.3 MB (2.293 MiB), 154,686 bytes, 1.525879e-05 (= 1/65536 exactly), 17/37 = 0.459459. **Not reproducible as stated:** 44/92 (only as the stale first-92 prefix of the dispatched ledger; current is 58/119) and **840.27** (a single n=1 observation living only in B245's prose; no producer, no interval possible — my producer takes it as a flagged input rather than pretending to re-measure it).

# refutation_conditions

1. **Lossless/tautology:** a concrete input on which the original length assert *fires* for a reason other than `count`/`split` disagreement on overlapping patterns would refute the identity claim (the amendment text is non-self-overlapping, so none exists); a committed measurement that the 13 live lines contained a legitimate embedded occurrence *before* collapse would convert the latent hazard to realised loss and upgrade the finding.
2. **Fail-safe inversion:** show `out_of_tree_guards()` returning a non-empty set when its producer raises, or a committed caller of `--record` I failed to find (my check: recursive grep over `scripts/`, `bench/`, `hooks/` plus sidecar absence on disk).
3. **Break-even:** a committed measurement of the ladder's catch rate c with interval entirely above q\*·(1/q) ≈ 0.65 would restore the "ladder pays" conclusion; equally, evidence that a ladder catch does *not* skip the board run that attempt (different operating procedure) would void the cost model on both arms.
4. **B244:** evidence that the 17 disagreements trace to ≥ ~10 *independent* classifier clauses would make the effective sample size large enough that the sign test's error is immaterial; a stated superpopulation and sampling model for "entries" would make inference well-posed.
5. **B245:** a definition of "hung" under which CPU-accruing non-progress is out of scope *and* an argument that the `cy` watchdog never watches spin-capable workloads would dissolve the counterexample; my test failing (tree CPU not advancing on the spinner) would have shown the construction invalid.
6. **No-caller finding:** any caller of `--record` or reader/writer of the sidecar in the 46 staged files I could not enumerate (no `.git` in the sandbox — I checked file content, not the staged diff, and that is a stated limit of this review).

# strongest_disagreement

I **disagree** with the brief's own framing of the break-even defect. Section 2 directs the panel at "whether a 1-shot ladder cost may be compared against a board that is itself run more than once per landed commit" — that objection is a red herring: the fix-retry count is defect-driven and identical with or without the ladder, so the ~1.95×/commit repeat factor multiplies both arms of the per-attempt comparison and **cancels**. The defect that actually decides the question is the silently assumed catch rate c = 1, which the batch's own entry B241 contradicts (ladder 2, board 5), and which flips the point-estimate conclusion when restored. I also **disagree** with two secondary framings: (a) listing 2651.53 among figures with "NO committed producer" — the dispatched board-growth producer prints it verbatim as its last-60 half-split mean, so it travels with a script; and (b) the brief's statement that wiring "moved the deciding set from 71 to 84" is presented as a fact of this batch, but with no `.git` in the sandbox it is unverifiable here by construction — a brief that mandates re-derivation should not stamp as fact a figure the sandbox cannot re-derive.

# passes_run

**3.** Pass 1: artefact reads, producer execution, full figure re-derivation (found the stale 44/92 window and the missing catch-rate term). Pass 2: falsifiers written and executed; my own loss-case falsifier failed and was corrected (arrangement matters — a genuine self-refutation absorbed into the finding); livelock probe rebuilt on psutil after the sandbox denied `ps`. Pass 3: Wolfram Language second-checks (all three agreed to the printed precision), survey-semantics tests closing the "both are asserted" gap, and the refused-board-mean refinement to q\* — which moved nothing above threshold. Converged: pass 3 produced no new material finding, and I can name no specific, unexamined mechanism that would justify a fourth.

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/panel_batch16_20261124T071000Z/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
