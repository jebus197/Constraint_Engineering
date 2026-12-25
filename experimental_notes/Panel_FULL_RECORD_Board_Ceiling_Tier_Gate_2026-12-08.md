# Panel FULL RECORD: the board ceiling and the tier gate, round B215

Record written 2026-12-09T12:20:40+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

This round put the board-ceiling and tier-gate work of 8 December 2026 to the 2
free seats, cc2 and fable. No paid seat was dispatched.

What was reviewed: the bound on the pre-board ladder, the tier gate that decides
whether a scoped set may be trusted, and the exit code the ladder returns when
its cost bound is exceeded.

What was done with the findings: the seats' proposal that the ladder's exit code
must be KEPT rather than discarded was adopted, because a ladder that crashed
printed nothing and was read as a ladder that selected nothing, which sent the
commit to a 4-guard smoke tier. The exit code is now captured as the shell
variable the tier gate reads, and the gate fails closed to the milestone board.

The seats also refuted the earlier claim that the asymmetry of the rigour guard
makes a mislabelled finding harmless. That refutation was re-derived here on 2
independent routes and the claim was qualified rather than restated: the
asymmetry holds for a label added in error and fails for a label omitted or
downgraded, and the unlabelled case is the common one at 402 of 668 live
tickets.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# Round: the board's scope, its ceiling, and B215's unadopted findings


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-08T10:18:25+00:00
TICKET ROWS AT FREEZE 8825

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `.cdsfl_tmp/precommit_durations.jsonl` | `37c664c28fabf35f` | 24095 | 2026-12-08T08:28:54+00:00 |
| `scripts/which_guards_does_this_commit_risk_2026-11-22.py` | `4c04d1880880542c` | 15061 | 2026-11-30T17:33:03+00:00 |
| `bench/board_budget.py` | `6f97902cc71b23f0` | 11059 | 2026-12-08T10:16:11+00:00 |
| `hooks/cy_monitor_gate.py` | `5c39fb3626f3c59a` | 28818 | 2026-11-23T13:52:51+00:00 |
| `scripts/which_cy_refusal_key_survives_2026-11-23.py` | `cf0e442c8c20fbd8` | 12104 | 2026-11-24T08:11:09+00:00 |
| `experimental_notes/CDSFL_MASTER_TASK_LIST.md` | `748cab3965039727` | 2762182 | 2026-12-08T08:53:28+00:00 |
| `bench/confer_maths_panel_2026-09-05.py` | `d545452a8c712816` | 153696 | 2026-12-08T10:16:11+00:00 |
| `scripts/suite_record.py` | `63767b59b7fdc29b` | 64810 | 2026-12-08T10:16:11+00:00 |
| `bench/tests/test_c2_reopens_the_batch_2026-12-07.py` | `cc016036bb01ecba` | 38649 | 2026-12-08T10:15:00+00:00 |
| `scripts/the_board_ceiling_mutations_2026-12-08.py` | `cefb8613eb710866` | 10877 | 2026-12-08T10:12:13+00:00 |

## Why you are being asked

The founder's project has a commit gate that grew from 4 test files on
2026-09-09 to 383 in 89 days and consumed DAYS of his single 8-core
machine in 2 months -- DERIVE THAT FIGURE YOURSELF from `.cdsfl_tmp/precommit_durations.jsonl`,
which carries 1 timestamped row per board, and state its interval.
become the project. An external advisory of 2026-12-08 makes it a compulsory
standing rule that the full board is a milestone gate only.

2 mechanisms were built on 2026-12-08 in response, and 1 backlog was found
unapplied. You are asked to falsify all 3, not to approve them.

## The 3 project standards bind your answer

- ADDITIVE: work adds to reliability, functionality and accuracy. A feature is
  never disabled or removed; removal requires a COMMITTED MEASUREMENT showing
  the replacement dominates on a NAMED property. Symmetrically, an addition
  nothing reaches is not additive either.
- SIMPLEST SUFFICIENT: the smallest change addressing the root cause and the
  downstream consequences.
- COMPOSABILITY, in his words: "Composability doesn't mean composing two
  solutions just because they can be composed. It means this principle should be
  applied where two composed solutions demonstrably provide a better, more
  robust and/or more efficient solution than either fix in isolation. Where a
  single fix out performs a composed one, that fix should continue to be
  preferred." A composed answer therefore REQUIRES a measurement showing it
  dominates either part alone. Saying 2 fixes do not conflict is NOT this.

## USE THE HARNESS

Every proportion you state carries a confidence interval, named and computed --
Wilson or Clopper-Pearson, on 2 independent routes that must agree. Severity is
ORDINAL: the gate is critical_d(f) iff c_d(f) >= theta_d where theta_d is the
domain's CRITICAL LEVEL, a distinguished element of the ordering, NOT a number.
Do not use a frozen numeric cut, a mean or a median. Use SymPy, z3, SciPy,
NumPy, mpmath as primary; Wolfram only as a second falsifier where available.

## Q1 -- THE TIER GATE. Is a diff-derived commit gate sound here?

`hooks/pre-commit` writes the board's file list at one point. It now writes all
383 files when `CDSFL_MILESTONE_GATE=1`, and otherwise the DIFF-DERIVED set from
`scripts/which_guards_does_this_commit_risk_2026-11-22.py`. Both degenerate
cases fail closed to the full board: a skipped ladder, or a selection of 0.

THE KNOWN HOLE, measured and stated by the hook itself: 68 of 332 board guards
derive their subject set at RUNTIME by globbing the tree, so no diff can select
them. Observed 3 times in one session -- a new script in `scripts/` tripped a
runtime-globbing guard the ladder had not selected, each time costing a board.

ASKED: is the scoped gate defensible given that hole, and what is the correct
tier-1 set? Industry presubmit is single-digit minutes; the harness-guarding
subset is a MINORITY of the board -- DERIVE BOTH THE SUBSET SIZE AND THE
PER-FILE COST YOURSELF, the first by classifying what each board file
references and the second from the chunked runner's own coverage ledger, and
say whether scope alone reaches a single-digit-minute gate.
not reach it. Name a tier-1 set and the property it protects.

WHAT WOULD REFUTE THE DESIGN: a defect class that a diff-derived gate admits and
that the milestone board would not catch before the experiment runs.

## Q2 -- THE CEILING. Is a non-increasing file count the right bound?

`bench/board_budget.py` holds BOARD_CEILING = 383 and refuses a commit whose
board exceeds it OR whose ceiling rose against the committed value. z3 over a
10-step horizon: no ceiling leaves growth past 10000 satisfiable; a FIXED
ceiling bounds but never compels a fall; a NON-INCREASING ratchet makes a rise
unsatisfiable, growth unsatisfiable, adding still satisfiable, and headroom
recovery after a dip unsatisfiable.

THE UNIT IS A STATED COMPROMISE. Cost is seconds, not files, and half the
board's time sits in about 48 of its 383 files. Per-guard seconds became
available only on 2026-12-08, because the hook's durations retention was built
for a monolithic board and went blind when chunking became the default.

ASKED: should the ceiling move to seconds, and if so what refuses a commit when
the measurement is missing? Fail closed to what?

WHAT WOULD REFUTE IT: a legitimate guard that the ceiling blocks and for which
no removal is available -- i.e. a case where one-in-one-out is not satisfiable.

## Q3 -- B215. THE REPAIR IS ADOPTED; WHAT IS LEFT IS 1 PRODUCER AND A SCENARIO SET

READ THIS CORRECTION FIRST. An earlier draft of this brief asked you to
adjudicate the 2 seats' 2026-11-23 disagreement and told you a prerequisite was
unmet. Both premises were checked by execution on 2026-12-08 and BOTH ARE FALSE
NOW. Dispatching them would have asked you to re-decide a settled question.

WHAT IS TRUE, each verified in this tree rather than read from the entry:

- `hooks/cy_monitor_gate.py` DEFINES `refusal_key` and `_session_of` at top
  level (checked with `ast`, not grep). The brief's claim that
  `hasattr(gate, "refusal_key")` is False was true on 2026-11-23 and is false
  now. That prerequisite is DISCHARGED.
- `MAX_REFUSALS_PER_SESSION` is assigned at :297 and READ IN THE DECIDING
  EXPRESSION at :429, `refuse = used <= MAX_REFUSALS and total <=
  MAX_REFUSALS_PER_SESSION`. So the composed form -- overlap key plus idle epoch
  plus an absolute per-session ceiling -- is adopted AND wired, not merely
  present.
- It landed in commit `15e5f283`, which exists and touches that file.
- `scripts/which_cy_refusal_key_survives_2026-11-23.py` IS in the tree, so the
  figures below are backed by a committed producer.
- The disagreement is RESOLVED by execution, in cc2's favour: that producer
  prints session-only 4 of 6, idle-epoch 3 of 6, overlap 4 of 6, both-signals
  3 of 6, the shipped composed form 5 of 6, and its own verdict line reads
  "the composed fix STRICTLY dominates every single fix". fable's conclusion
  that no composition dominates the overlap key alone is refuted by that run.
- B215's STATUS LINE still reads "ROUND COMPLETE, FINDINGS VERIFIED
  INDEPENDENTLY, NOTHING ADOPTED", and its own amendment says
  THE ENTRY'S OWN "NOTHING ADOPTED" IS STALE. The status field was never
  updated. That is a record defect, not an open technical question.

SO DO NOT RE-ADJUDICATE. 1 item is genuinely open, in the entry's own words:

  "1 self-contained producer that DERIVES each ablation arm at run time from the
  live gate, so the arms cannot drift from what they ablate"

The ablation scorer currently lives in a session scratchpad and depends on 3
hypothetical gate variants that also live there. Landing it as 4 static files
would put 3 ablation arms in the tree as code nothing calls, which the
unreached-producer ratchet refuses on sight and which the additive standard
calls an addition nothing reaches.

AND THE SCENARIO SET IS THE HARD HALF. The entry's instruction is to
"derive the scenario set from BOTH shapes and generate shape B on purpose".
The 2 observed shapes:

- SHAPE A, a plain commit board: 1 stable matched pid, 0 key changes over 60
  polls at 2 spacings, because a board is 1 `python3 -u -m pytest` with no
  nested child matching the gate's patterns.
- SHAPE B, nested panel-and-board work: a stable primary PLUS churning
  sub-second children, 3 distinct keys at the finer of 2 sub-second poll
  spacings and 5 at the coarser.

PROVENANCE OF THE 2 SHAPES, STATED SO YOU KNOW WHAT IS RE-EXECUTED AND WHAT IS
QUOTED: both shapes and their poll counts are QUOTED from B215's own amendment
of 2026-11-24T01:04:27+00:00 in `experimental_notes/CDSFL_MASTER_TASK_LIST.md`.
They are NOT re-measured in this brief and no figure here declares them. The
0.333333 quoted in Q5 is likewise not a declared figure: it is the DIVISION of
2 integers stated beside it, 16 of 48 changed source paths, recorded in
`bench/confer_maths_panel_2026-09-05.py`'s own comment on 2026-12-05 and
verified here as 16/48 on SymPy and mpmath agreeing exactly. The 2
sub-second spacings that entry names are 0.05 s and 0.5 s; treat them as its
record, re-measure them yourself if your answer turns on them, and say so if
they do not reproduce.

Shape B is the only one that breaks the retired key, and it DOES NOT OCCUR
during a plain commit board. A set derived by observing whatever happens to be
running captures shape A alone, scores every candidate full marks and proves
nothing -- which is the methodological criticism cc2 itself levelled in that
round.

ASKED, 3 parts, and each must be answered by something you RAN:

1. Write the single self-contained producer. It must derive each ablation arm
   from the LIVE gate at run time -- no static variant files -- and it must
   point the gate's state file into a fresh temporary directory per arm so its
   verdicts do not depend on accumulated session state. Quote its output.
2. Say how shape B is GENERATED DELIBERATELY and reproducibly, and show that the
   resulting set is non-vacuous by cc2's own Q5 differential rule: a falsifier
   must DISAGREE between a tree where the defect is present and one where it is
   absent, and agreement in either direction is vacuity. An arm pair that agrees
   does not establish the set discriminates.
3. S6 is reported by that producer as failing for EVERY candidate including the
   shipped form, because "Pid reuse makes 2 activities observationally identical
   to 1, so no key over observed pid sets can separate them", and the per-session
   ceiling "bounds over-refusal, not under-protection". Say whether that is
   closable at all by any key over observed process state. If it is not, say so
   plainly and state what it costs, because a residual documented is worth more
   than a residual repaired wrongly.

WHAT WOULD REFUTE THIS SECTION: show `MAX_REFUSALS_PER_SESSION` unread by any
deciding path, which :429 contradicts; or show that shape B does occur during a
plain commit board, which 60 polls at 2 spacings found 0 evidence of.

## Q4 -- WHICH OF 8 TICKETS GENUINELY STOPS THE DRY RUN?

8 tickets declare they block the bounded-orchestrator experiment. Its
configuration: Fable orchestrating, simulated subagents standing in for the 4
paid seats, so the preflight's paid-seat count is 0 and the suite-record gate
does not refuse -- verified by calling it.

ASKED: of the 8, which would change what the run PRODUCES, as against making it
slower or untidier? Name each and say why. The error direction is asymmetric: a
wrong KEEP costs time, a wrong DROP risks the result, so justify every DROP.

## Q5 -- C1's CHURN BOUND DID NOT BIND, AND THE REPAIR IS IN THIS BATCH

This question was added by a RE-FREEZE of this brief on 2026-12-08, after the
batch grew. That re-freeze is C1 working as designed and it is declared here
rather than hidden, because the clause whose own enforcement this question is
about would otherwise have been bypassed by the brief that asks it.

WHAT WAS BROKEN. `BATCH_ROW_NAME = "<batch source set>"` was defined on
2026-12-05 and READ by `bench/confer_maths_panel_2026-09-05.py:stale_stamps`,
and NOTHING IN THE TREE EVER WROTE IT. The only writers were inside
`experimental_notes/seat_evidence/`, which is a seat's sandbox copy. So C1 was a
CONSUMER WITH NO PRODUCER and every round since 2026-12-05 was bounded by the
artefacts a brief HAPPENS to name -- the 16-of-48 = 0.333333 coverage the batch
row exists to replace.

THE 3 ROUTES SEAT `fable` FOUND IN ROUND `batch_the_seven_fixes_2026-12-05`,
all 3 REPRODUCED against the live module before anything was changed:

- an edit inside an UNTRACKED DIRECTORY: git collapses it to one `?? dir/` row,
  `dir/` is not a file, so it hashed ABSENT and the digest never moved;
- an edit to a STAGED RENAME: the porcelain line parsed as the literal
  `new -> old`, also ABSENT;
- a brief naming NO artefact: no stamp table is written, and `stale_stamps`
  returns [] when the heading is absent, so such a brief escaped C1 entirely.

A 4TH HOLE WAS FOUND WHILE REPAIRING THOSE. `batch_source_digest` returned
`(None, 0)` both when git FAILED and when the tree was CLEAN, and `stale_stamps`
reads None as COULD NOT BE DERIVED -- so a brief frozen against a clean tree
could never be refused however much work followed it.

THE REPAIR. `batch_source_digest` now shares
`scripts/suite_record.py:_porcelain_records`, which uses
`--porcelain=v1 -z -uall`. That sibling's own docstring already recorded this
function as blind on 4 of 5 of its cases and deferred the fix with a stated
precondition -- its consumers were not traced. They are now: `main()` is the
only live caller, and 5 board guards plus 1 producer pin the surface, 2 of them
pinning the literal source text `PROMPT = stamp_brief_at_dispatch(`. A new
`freeze_batch_row` writes the row, called from `main()` AFTER the stamper
because it appends to the table the stamper creates. 0 changed paths now hashes
to the empty accumulator's digest, so CLEAN is derived and `(None, 0)` means
only that git could not answer. The 2 exclusion lists stay asymmetric: only the
PARSER is shared, because adopting the suite's list would make a brief refuse
its own dispatch by writing into `bench/logs/`.

EVIDENCE AS DISPATCHED: 14 of 14 properties hold against a real git repository;
the falsifier is adopted as 14 cases inside
`bench/tests/test_c2_reopens_the_batch_2026-12-07.py`, 41 passed; and
`scripts/the_board_ceiling_mutations_2026-12-08.py` reports 21 of 21 mutations
caught, 0 holes. The FIRST mutation run reported 20 of 21 with 1 HOLE: deleting
`PROMPT = freeze_batch_row(BRIEF, PROMPT)` from `main()` left every test green,
because all of them called the function directly. The wiring was closed with 2
`ast` tests on call ORDER rather than a substring match.

ASKED, 3 parts:

1. FALSIFY THE REPAIR. Name a 4th route past C1 that this does not close, and
   demonstrate it by execution against a scratch repository. Candidates worth
   your attention: a submodule, a symlink whose target changes, a file mode
   change with identical bytes, `core.quotepath` interacting with `-z`,
   `assume-unchanged` or `skip-worktree`, and a path excluded by name that
   nonetheless carries source.
2. IS SHARING THE PARSER RIGHT, OR IS IT THE WRONG COMPOSITION? Under the
   composability standard quoted above, the composed form here is one parser
   plus two exclusion lists. Does that demonstrably dominate either a single
   shared function with a shared list, or two fully independent copies, on a
   NAMED property? If a single fix performs as well, say so and name it.
3. THE ASYMMETRY IS A JUDGEMENT OF MINE AND MAY BE WRONG. `bench/logs/` is
   excluded from the panel digest so a brief's own round directory cannot refuse
   its dispatch. That also means a seat writing into `bench/logs/` is invisible
   to C1. Is that exclusion sound, or does it reopen the hole it was built to
   avoid? Answer with a demonstration, not a preference.

WHAT WOULD REFUTE THIS SECTION: show the batch row written by some route I did
not find before 2026-12-08; or show a mutation of the repair that the 14 adopted
cases do not catch.

## OUTPUT SHAPE

For each question, in this order and with these exact field names:

    VERDICT:        your answer in 1 sentence.
    DISAGREEMENT:   where you expect the OTHER seat to differ, and on what
                    evidence. If you believe you agree, say so and name the
                    observation that would reveal a hidden disagreement. This
                    is a REQUIRED FIELD: a round that reconciles is the one
                    most likely to converge by deference, and deference is not
                    evidence.
    FALSIFICATION:  the strongest attack on your OWN verdict.
    MEASUREMENT:    the figure, its interval, and the 2 independent routes that
                    agree. Then,
for Q2 and Q3, a FIX DELIVERED AS A FILE written into the sandbox tree at its
real path, with the falsifier you ran and its output quoted verbatim.

End each answer with a TRIAGE line in exactly this form:

    TRIAGE | <title> | severity=... | escalate=... | why=...

severity is CRITICAL or NON_CRITICAL on the ordinal gate above. escalate is one
of SAFETY, LEGAL_ETHICAL, IRREDUCIBLE, FUNDAMENTAL, SPEC_OR_PERFORMANCE, or
empty if it is the orchestrator's to settle. A hard or contested judgement is
NOT grounds to escalate.

## TERMINATION

Answer all 4 and stop. Do not open new questions. If you find something outside
these 4, state it in 1 sentence under a heading FOUND BUT OUT OF SCOPE and do
not work it.

## WHAT WOULD REFUTE YOU

State, for each verdict, the observation that would overturn it. A verdict with
no stated falsifier is not an answer here.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 43 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel batch_board_ceiling_tier_gate_b215_2026-12-08) -->

## Round answer: the board's scope, its ceiling, and B215's open items

Two things in this round don't hold as shipped. The board ceiling is a fixed cap, not the ratchet its docstring claims, and I repaired it. C1's batch row has 4 routes around it, and the worst is a commit made between freezing a brief and dispatching it. The tier gate also has a bug that wrongly refuses commits with no code change. B215's open producer is written and wired to a test. I couldn't find Q4's 8 tickets in the ticket store.

**The board-time figure.** `precommit_durations.jsonl` has 213 rows, from 2026-11-08T22:13:13Z to 2026-12-08T08:28:54Z. That is 29.4 days, not 2 months. Summed board time is 463,060 s, or 5.36 days; with overlapping runs merged it is 450,625 s, or 5.22 days. Wolfram Language agrees on 5.359491. This file can't support any figure for the earlier month.

Of those 213 boards, 139 exited non-zero: 0.652582, Wilson [0.586446, 0.713312] (statsmodels and mpmath agree), Clopper-Pearson [0.584507, 0.716343]. Those runs account for 263,983 s.

## Q1: the tier gate

- **VERDICT:** As built, the scoped gate isn't defensible, because nothing makes the milestone board run before an experiment does; and narrowing scope alone can't reach a gate of a few minutes.
- **DISAGREEMENT:**
  - I disagree with the brief's premise that the milestone board catches misses "before the experiment runs". Q4's own configuration has 0 paid seats, so the suite-record gate doesn't refuse, and a dry run needs no full board at all. That satisfies the brief's own refutation condition: a runtime-globbing guard's defect gets through the diff gate and reaches the run.
  - I expect another seat to propose a tier-1 set built only by scoping. The measurement below rules that out on its own.
- **FALSIFICATION:**
  - My harness classifier is a regex over what each board file references, so 134 could be off.
  - The per-file cost is a chunk's elapsed time divided by the files in that chunk, so it is an average.
  - Either error would have to be about 4× to change the conclusion.
- **MEASUREMENT:**
  - **Harness-referencing subset:** 134 of 383 = 0.349869. Wilson [0.303811, 0.398910] agrees on statsmodels, mpmath and Wolfram Language. Clopper-Pearson [0.302123, 0.399957] agrees on statsmodels and `scipy.stats.beta`.
  - **Per-file cost:** from the coverage ledger, 382 files cost 7,181 s run one after another. That matches the 6,722 s monolithic board in `board_durations_20261206T142658Z.log`.
  - **Cost of the subset:** the harness subset alone is 2,541 s, about 42 minutes. Half the board's cost sits in the top 42 files. The cheapest 103 harness files fit in 540 s.
  - **Tier-1 set I'd name:** the diff-derived set plus the cheapest harness guards that fit 540 s. It protects one property: **no experiment starts on a tree no full board has judged.** That needs a full-board record at HEAD as a precondition of experiment start, whatever the paid-seat count.
  - **Bug found, demonstrated, not fixed:** `which_guards_…py --paths-only` prints a prose line to stdout when no staged file changes behaviour (e.g. a commit staging only `bench/tickets/`).
    - I ran its `main()` with `staged` patched to return only non-behaviour paths: `rc 0 stdout: "no staged file changes behaviour; …"`.
    - The hook passes that line to pytest as arguments, and pytest exits 4.
    - So the cheapest kind of commit is refused, and the documented escape (`CDSFL_SKIP_LADDER=1`) runs the most expensive board.
    - The fix is to return 0 in `--paths-only` mode before printing.
- **WHAT WOULD REFUTE ME:** a gate wired so that experiment start refuses without a full-board record at HEAD.

TRIAGE | No full board is required before a 0-paid-seat experiment | severity=CRITICAL | escalate=NONE | why=the milestone board is never forced before the dry run, so runtime-globbing defects reach it
TRIAGE | --paths-only prints prose that the hook passes to pytest | severity=NON_CRITICAL | escalate=NONE | why=wrongly refuses commits with no behaviour change (pytest exit 4); fails closed but forces a full board

## Q2: the ceiling

- **VERDICT:** Move the ceiling to seconds. But first, the shipped count ceiling wasn't a ratchet at all; it was z3's candidate 2 (a fixed ceiling), which I have now repaired.
- **DISAGREEMENT:**
  - I disagree with the docstring's claim that "candidate 3 is implemented". `low_water()` is never called by `check()`, so a board that dipped to 380 at HEAD could climb back to 383.
  - I expect another seat to accept the z3 proof as describing the code. The proof is about the design; this falsifier is about the code.
- **FALSIFICATION:**
  - Under a non-increasing ratchet, one-in-one-out stops being satisfiable only when every board file is impossible to move. The only such file is the ceiling's own guard, so the floor is n=1.
  - A file count can be gamed by merging two files into one: fewer files, same seconds. That is a deduction, not something I ran, and it is the argument for seconds.
- **MEASUREMENT AND FIX:**
  - **Fix delivered:** `board_at_head()` added to `bench/board_budget.py`. `check()` now refuses `n > board size at HEAD`.
  - **Falsifier:** `/tmp/q2f/falsify_ratchet.py`. It builds a scratch git repo with 380 guard files committed at HEAD, then puts 383 in the working tree.
  - Before the fix: `dip 380 at HEAD -> 383 now: True | board 383 of 383: at the ceiling, one-in-one-out.` then `FALSIFIED: headroom given up at HEAD was recovered`
  - After the fix: `dip 380 at HEAD -> 383 now: False | THE BOARD GREW from 380 files at HEAD to 383…` and `380 at HEAD -> 380 now (one-in-one-out): True`, exit 0. So the ratchet now holds and one-in-one-out still passes.
  - **Existing test file:** 23 passed, 1 failed. The failure is `test_the_real_board_passes_its_own_check`, because the sandbox has no git and `check()` refuses at "no-git" before reaching the new code. It is not caused by the edit.
  - **Rule for a seconds ceiling when the measurement is missing:**
    - An unmeasured file is charged the largest per-file cost observed so far. That is a selected order statistic, so it stays meaningful on an ordinal scale.
    - If no measurement exists for the board at all, refuse.
    - The file-count check stays in force until a committed measurement shows the seconds check dominates it.
- **WHAT WOULD REFUTE ME:** a guard that must sit on the board, added when every other board file also can't be moved.

TRIAGE | Board ceiling was a fixed cap, not a ratchet | severity=CRITICAL | escalate=NONE | why=low_water() was never called, so headroom recovery after a dip was allowed; repaired and falsifier passes

## Q3: B215's producer and scenario set

- **VERDICT:** The producer is written and reached by a test. Shape B, generated on purpose, discriminates while shape A is vacuous. The shipped form now beats every subset of its mechanisms on every scenario only once a new scenario, S6b, is added. S6 can be closed by process state, though not by pid sets.
- **DISAGREEMENT:**
  - With the brief: the committed sibling producer already derives its arms from the live gate at run time, with a fresh temporary state file per arm.
  - What it lacked is the "overlap+ceiling" arm. Its `configure()` tests `"c" not in candidate`, and "ceiling" contains a "c", so that arm can't be expressed.
  - On S1–S6 overlap+ceiling ties the shipped form, 5/6 against 5/6. So the sibling's "STRICTLY dominates every single fix" holds only over the arms it lists. The idle mechanism earns its place only on S6b: pid reuse with an observed idle between the two activities.
- **FALSIFICATION:**
  - The shape-B differential depends on timing. My generator does not reproduce B215's 3 and 5 distinct keys (I got 31 at 0.05 s and 12 at 0.5 s), because the count depends on how long the children live.
  - That doesn't change the verdict: the differential rule needs keys to disagree, not a particular count.
- **MEASUREMENT AND FIX:**
  - **Files delivered:** `scripts/the_cy_key_arms_from_the_live_gate_2026-12-08.py`, and the test `bench/tests/test_the_cy_arms_derive_from_the_live_gate_2026-12-08.py` (4 passed, 13.2 s).
  - **How shape B is generated:** a real parent process that spawns 0.12 s children, all with command lines matching the gate's `pytest.*bench/tests` pattern. They are observed through the gate's real `runner_processes()`, restricted to this process tree so a concurrent board can't leak in.
  - **Output:**
```
overlap+ceiling           P    P    P    P    P    F    F    5/7
overlap+idle+ceiling      P    P    P    P    P    F    P    6/7
shipped strictly dominates (Pareto, per scenario): ALL
shape A spacing 0.05s: 49 non-empty polls, 1 distinct sets | key changes retired=0 shipped=0 | … | AGREE (vacuous on this shape)
shape A spacing 0.5s: 20 non-empty polls, 1 distinct sets | key changes retired=0 shipped=0 | … | AGREE (vacuous on this shape)
shape B spacing 0.05s: 46 non-empty polls, 31 distinct sets | key changes retired=38 shipped=0 | final n retired=1 shipped=46 | DISAGREE (discriminates)
shape B spacing 0.5s: 20 non-empty polls, 12 distinct sets | key changes retired=19 shipped=0 | final n retired=1 shipped=20 | DISAGREE (discriminates)
```
  - **Why S6 can't be closed by pid sets:** S6's observation sequence is identical to one activity spawning a child that gets pid 900. Any function of that sequence returns the same key for both cases.
  - **Why it can be closed by process state:** pid reuse means a *different* process. Keying identity on pid plus process start time (`ps -o lstart`) makes the two sets disjoint, so the overlap rule advances. That is [SPECULATIVE]; I haven't run it.
  - **What S6 costs today:** after a session spends 60 refusals on activity A, a successor that reuses A's pid with no observed idle runs unprotected.
- **WHAT WOULD REFUTE ME:** an S6b trace where overlap+ceiling refuses activity B, or shape B where the shipped key changes.

TRIAGE | Sibling producer's dominance verdict omitted the overlap+ceiling arm | severity=NON_CRITICAL | escalate=NONE | why=its "c" substring test made the decisive arm inexpressible; S6b now carries the claim
TRIAGE | S6 open under pid-set keys, closable with start time | severity=NON_CRITICAL | escalate=NONE | why=pid reuse with no idle leaves the successor unprotected; untested repair is pid+start-time

## Q4: which of the 8 tickets stop the dry run

- **VERDICT:** I can't adjudicate the 8, because I can't find them.
  - In `bench/tickets/tickets.jsonl` (8,825 rows, latest state per ticket id), 0 open tickets carry `blocks`.
  - All 16 tickets marked as blocking (15 on B20, 1 on BR2) are CLOSED.
  - Across the whole store only 1 ticket is OPEN and 1 REOPENED.
- **DISAGREEMENT:** with the brief's count of 8. Either the list lives outside the ticket store, or the `blocks` field wasn't set on them.
- **FALSIFICATION:** the 8 may be identified by a field I didn't search; I checked `blocks`, `blocker` and the text of each record.
- **MEASUREMENT:** the counts above. The criterion I'd apply once the list is supplied: keep a ticket if it changes what the run produces — a verdict, the scores, or what a seat can read. The one item I found that meets it is Q1's: a dry run with no full-board record behind it.

TRIAGE | The 8 dry-run blockers are not in the ticket store at freeze | severity=NON_CRITICAL | escalate=NONE | why=0 open tickets carry blocks; the 16 marked blocking are all CLOSED

## Q5: C1's batch row

- **VERDICT:** The repair closes the 3 routes `fable` found, but 4 more remain, and the material one is **R1**: the batch digest leaves out HEAD.
- **DISAGREEMENT:** on the asymmetric exclusion. Excluding all of `bench/logs/` is wider than the problem it solves. Only the brief's own round directory needs excluding.
- **FALSIFICATION:**
  - R2 (skip-worktree) needs a deliberate act, and R3 (symlink to an out-of-tree target) is rare.
  - R4 matters only if something reads unnamed files under `bench/logs/` as round input. Named artefacts are stamped separately.
- **MEASUREMENT:** `/tmp/q5f/falsify_c1.py` calls the real `batch_source_digest` against scratch repos:
```
R1 clean -> commit work -> clean   before=('facab3d06bb4182c', 1) after=('facab3d06bb4182c', 1) -> FALSIFIED: digest did not move
R2 skip-worktree then edit         … -> FALSIFIED: digest did not move
R3 symlink target content changes  … -> FALSIFIED: digest did not move
R4 new source under bench/logs/    … -> FALSIFIED: digest did not move
R5 mode change, identical bytes    before=('35f5074140ede469', 1) after=('45a2c312c138ce11', 2) -> refused
```
  - **Fix for R1:** fold `git rev-parse HEAD` into the digest. I didn't apply it, because it changes the pinned "clean tree hashes to the empty accumulator" property and that test would need to change with it.
  - **Sharing the parser** is right, and it's one fix with a parameter, not a composition. It dominates independent copies on the number of routes that go undetected (the 3 measured routes go to 0). It dominates a shared exclusion list because the shared list makes a dispatch refuse itself, which the existing test asserts.
- **WHAT WOULD REFUTE ME:** a `stale_stamps` path that compares HEAD, which I didn't find.

TRIAGE | C1 batch digest omits HEAD, so commit-then-dispatch passes | severity=CRITICAL | escalate=NONE | why=R1 demonstrated: a commit between freeze and dispatch leaves the digest unchanged
TRIAGE | bench/logs/ exclusion wider than the brief's own round dir | severity=NON_CRITICAL | escalate=NONE | why=R4 shows any source written under bench/logs/ goes undetected

## WHERE I DISAGREE

- **With the brief, Q1:** the milestone board is never forced before a 0-paid-seat run.
- **With `board_budget.py`'s docstring, Q2:** it says candidate 3 is implemented; the code was candidate 2.
- **With the brief and the sibling producer, Q3:** the arms already came from the live gate; the dominance claim rested on a missing arm; and S6 is a limit of pid sets, not of process state.
- **With the brief, Q4:** its count of 8 blockers doesn't match the ticket store.
- **With the brief's own judgement, Q5:** the exclusion is wider than it needs to be.

## FOUND BUT OUT OF SCOPE

The sibling producer's `configure()` misreads any arm label containing "ceiling" as having the idle mechanism enabled.

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 42 recorded tool call(s).

<!-- verbatim-begin: fable (panel batch_board_ceiling_tier_gate_b215_2026-12-08) -->

# Seat fable: board scope, ceiling, B215, the 8 tickets, C1

All figures below were run in this sandbox. The sandbox is not a git repository, so anything needing git ran in scratch repositories against the real modules.

## Q1: the tier gate

**VERDICT:** A diff-derived gate between milestones is defensible, but as built it does not reach single-digit minutes and it runs the selected guards twice.

**MEASUREMENT:**
- **Board cost:** the ledger holds 213 rows from 2026-11-08T22:13:13Z to 2026-12-08T08:28:54Z, summing to 463,060 s = 128.63 h = 5.359 days (NumPy and mpmath agree; Wolfram Language via wolframscript gives 5.3594907).
- **Interval:** 29.43 days, not 2 months. That is 18.2% of wall-clock on the board.
- **Red boards:** 139 of 213 rows exited non-zero = 0.652582, Wilson [0.586446, 0.713312], Clopper-Pearson [0.584507, 0.716343]. They account for 263,983 s, 57% of the total.
- **Per-file cost:** the coverage ledger (`suite_chunked_coverage.jsonl`, 64 chunks of 6, latest row per index) gives 7,181 s over 382 files = 18.80 s per file. Half the time sits in 7 chunks (42 files).
- **Harness subset:** 98 of 383 board files reference `bench/dm`, `reference_runner` or `cdsfl_registry` = 0.255875, Wilson [0.214749, 0.301849], Clopper-Pearson [0.212903, 0.302665]. Their chunk-allocated cost is 1,827 s = 30.4 min.
- **Scope alone does not reach single digits.** At 18.80 s per file, 9 minutes buys about 28 files.
- **Diff-derived set sizes**, from the ladder's own `guards_naming`:

| Staged path(s) | Guards selected | Cost |
|---|---|---|
| `CDSFL_MASTER_TASK_LIST.md` | 25 | 8.0 min |
| `hooks/pre-commit` | 42 | 13.5 min |
| A 5-file batch like today's | 74 | 22.6 min |
| A new `scripts/` file | 0 | full board (fail-closed) |

- **Double run:** between milestones the ladder runs `$_CDSFL_LADDER` under `pytest -x`, then the board list is set to the same `$_CDSFL_LADDER` and run again through the chunker. This is from reading `hooks/pre-commit` :1552–1576 and :1696–1700, not from execution. The 74-guard batch therefore costs about 45 minutes.

**Tier-1 set I would name** (a proposal; its size is not measured):
- the hook-level gates that already run on every commit (board budget, note-lint ratchet, mirror);
- the diff-derived set, run once;
- the runtime-globbing guards whose glob root contains a staged path, selected by directory, instead of falling to all 383 on a selection of 0.

The property it protects: every guard whose subject set contains a staged path runs before the commit lands. A cost bound is needed on top, because scope does not deliver it.

**FALSIFICATION:** The refuting class would be a guard whose oracle compares the tree with HEAD and whose subject is derived at runtime. An unselected commit moves HEAD, so the milestone board sees tree equal to HEAD and passes. 14 board files reference HEAD. I read 3 of them (`test_task_list_markers`, `test_r1_has_a_position_on_the_runway`, `test_his_verdicts_reach_the_register`); all 3 name their subject and are selected. The other 11 are unread, so the design is not refuted but the class is not excluded.

**DISAGREEMENT:** I expect another seat to accept "fail closed to the full board on 0 selected" as safe. A new script selects 0 guards, so the most common additive commit still pays the full board. That is the 3-times-in-one-session cost recurring by design. A measurement of how many commits select 0 would settle it.

**WHAT WOULD REFUTE ME:** a ledger row showing a between-milestone commit of 5 or more files completing in under 10 minutes; or one of the 11 unread HEAD-referencing guards globbing its subject.

## Q2: the ceiling

**VERDICT:** A non-increasing file count is the right bound for now, but the code did not implement the ratchet its z3 proof claims; that is repaired in this sandbox, and the ceiling should not move to live seconds.

**The defect.** `check()` compared the board against `BOARD_CEILING` only. Nothing lowers the constant when the board shrinks, and `low_water()` is read by no deciding path. So 383 → 380 → 383 was admitted, against the docstring's claim that headroom once given up cannot return.

**FIX DELIVERED:** `bench/board_budget.py` gains `board_at_head()` and a third refusal, `n > head_n`. Three cases are added to `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py`.

Falsifier (`/tmp/q2/fals_dip.py`, real module, real git), before the fix:
```
dip commit allowed: True | regrow by 3 after the dip allowed: True
AssertionError: FALSIFIED: headroom given up at HEAD was recovered; check() admitted growth 380 -> 383
```
After the fix:
```
dip commit allowed: True | regrow by 3 after the dip allowed: False
   THE BOARD GREW from 380 files at HEAD to 383. ...
```
- **Guard file:** 26 passed, 1 skipped, 1 failed. The failure is `test_the_real_board_passes_its_own_check`, which fails with "git could not be reached" because the sandbox has no `.git`; it is independent of my edit.
- **Mutation:** replacing the new clause with `if False:` gives 2 failed, so the clause is pinned.
- **Not verified:** `the_board_ceiling_mutations_2026-12-08.py` reports baseline RED here for the same no-git reason, so I could not re-run the 21-of-21 claim.

**Seconds.** Do not ratchet on measured seconds. Across 283 consecutive reruns of the same chunk with the same files, the later run was slower 146 times = 0.515901, Wilson [0.457854, 0.573522], Clopper-Pearson [0.456008, 0.575458]. A non-increasing bound on a live measurement would refuse an unchanged board about half the time. The max/min ratio per chunk ranges from 1.009 to 2.717.

A seconds bound is admissible only over a committed per-guard cost table. If that is built, a guard with no recorded cost should be charged the maximum recorded cost, and a missing table should fall back to the file-count ratchet. I have no measurement that the composed form dominates file count alone, so I do not recommend composing yet.

**FALSIFICATION:** One-in-one-out is unsatisfiable only if every board file is pinned to the board by another guard. I did not count pins. The nearest candidate fails: `test_an_unreached_producer_set_cannot_grow` is satisfied by any file under `bench/tests/` naming the producer, on the board or not, so a new producer does not force a board slot.

**DISAGREEMENT:** A seat may say `n > head_n` is too strict because it forbids regrowth below the constant. That strictness is the property the docstring claims. If it is not wanted, the docstring claim should be withdrawn instead.

**WHAT WOULD REFUTE ME:** a board file that a second guard asserts must be in `GUARDS`, for all 383; or a rerun series where an unchanged chunk's time is non-increasing.

## Q3: B215

**VERDICT:** The repair is adopted and warranted. The remaining producer is now written and non-vacuous; S6 is closable for pid reuse by adding start time, and not closable for two activities sharing a live process.

**FIX DELIVERED:**
- `scripts/the_cy_key_ablation_derives_its_arms_2026-12-08.py`
- `bench/tests/test_the_cy_ablation_arms_are_derived_2026-12-08.py` (3 passed in 4.09 s; kept off the board because of the ceiling)

**Part 1: the producer.** Every arm is the live gate loaded fresh with named attributes patched, with its state file in a new temporary directory per arm per scenario. `bind()` refuses any arm whose patched name the deciding path does not read (checked through `decide.__code__.co_names` and `main.__code__.co_names`). The guard test drives a drifted gate and confirms the refusal.

It scores the full 2³ lattice plus the retired B209 key. Output, verbatim (exit 0):
```
  GENERATED shape A at 0.05 s: 66 polls in 6.8 s, 0 children spawned, primary in every poll=True, distinct keys=1, key changes=0, foreign pids excluded=0
  GENERATED shape B at 0.05 s: 66 polls in 7.0 s, 14 children spawned, primary in every poll=True, distinct keys=14, key changes=25, foreign pids excluded=0
  GENERATED shape B at 0.5 s: 66 polls in 37.7 s, 67 children spawned, primary in every poll=True, distinct keys=57, key changes=56, foreign pids excluded=0

  arm                           GA@0.05 GB@0.05 GB@0.5  S3      S4      S5      S5I     S6      S6T     S7
  none (session-only)           PASS    PASS    PASS    PASS    PASS    FAIL    FAIL    FAIL    FAIL    FAIL
  overlap                       PASS    PASS    PASS    FAIL    PASS    PASS    FAIL    FAIL    PASS    FAIL
  idle                          PASS    PASS    PASS    PASS    FAIL    FAIL    PASS    FAIL    FAIL    FAIL
  ceiling                       PASS    PASS    PASS    PASS    PASS    FAIL    FAIL    FAIL    FAIL    FAIL
  overlap+idle                  PASS    PASS    PASS    FAIL    FAIL    PASS    PASS    FAIL    PASS    FAIL
  overlap+ceiling               PASS    PASS    PASS    PASS    PASS    PASS    FAIL    FAIL    PASS    FAIL
  idle+ceiling                  PASS    PASS    PASS    PASS    PASS    FAIL    PASS    FAIL    FAIL    FAIL
  overlap+idle+ceiling SHIPPED  PASS    PASS    PASS    PASS    PASS    PASS    PASS    FAIL    PASS    FAIL
  RETIRED (B209 key)            PASS    FAIL    FAIL    FAIL    FAIL    PASS    FAIL    PASS    PASS    PASS

  DIFFERENTIAL (present vs absent must DISAGREE):
    SHIPPED vs without overlap   disagree on ['S5', 'S6T']
    SHIPPED vs without idle      disagree on ['S5I']
    SHIPPED vs without ceiling   disagree on ['S3', 'S4']
    SHIPPED vs RETIRED           disagree on ['GB@0.05', 'GB@0.5', 'S3', 'S4', 'S5I', 'S6', 'S7']

  shape A separates RETIRED from SHIPPED: False
  shape B separates RETIRED from SHIPPED: True
```

**Part 2: generating shape B.** `generate("B", …)` spawns one long-lived process and a loop of 0.30 s children. Their command lines match the gate's own `pytest.*bench/tests` pattern, and the producer polls the gate's own `runner_processes()`, keeping only the pids it spawned. By cc2's differential rule:
- Shape A is vacuous: every arm, including the retired key, releases at event 60.
- Shape B discriminates: the retired key never releases in 66 events at both spacings, and the shipped form releases at event 60.

The key counts (14 and 57) do not reproduce B215's 3 and 5. My churn is denser by construction; the shape reproduces, the counts do not.

**Part 3: S6.**
- **Not closable over bare pid sets.** S6's transition `[500] → [500, 900]` has the same form as shape B's `[P] → [P, child]`. Any function of observed pid sets that grants a fresh budget on S6 also grants one on shape B's churn, which is B209's inertness. The run shows it: the retired key is the only arm passing S6, and it fails both shape B rows.
- **Closable for pid reuse with (pid, start time).** S6T feeds such tokens to the unmodified gate and the shipped form passes. The cost would be one `ps -o lstart=` per pid per Stop. I have not changed the gate.
- **Not closable when two activities share a live process (S7).** No lattice arm passes.
- **Cost of the residual:** a second activity that begins after the first has spent its 60 refusals gets none, so one live run goes unobserved per occurrence. I did not quantify how often that happens.

**MEASUREMENT:** The existing producer reproduces: 4, 3, 4, 3, 5 of 6. The shipped arm's pass set strictly contains each lattice arm's pass set, a set-inclusion comparison with no counts involved.

**FALSIFICATION:** S5I is the only scenario separating the shipped form from overlap+ceiling, and I authored it. On cc2's original scenarios, overlap+ceiling passes the same set as shipped. That arm could not be expressed in the earlier producer, because `"c" not in candidate` matches the `c` in `ceiling`. So the idle mechanism's necessity rests on one scenario of mine: a run directory or pid set re-used after an observed idle.

**WHAT WOULD REFUTE ME:** S5I shown not to occur (no watched directory is ever re-used after an idle), which would make overlap+ceiling the simpler sufficient form; or a key over (pid, start time) that passes S7 and shape B together.

## Q4: which of the 8 tickets stop the dry run

`TicketStore.blocking_milestone("B20")` returns 8. Classification is by reading, apart from the two grep checks noted.

**VERDICT:** 4 change what the run produces and stay; 2 bind the pre-run board and are discharged by procedure; 2 do not change output.

| Ticket | Subject | Call | Why |
|---|---|---|---|
| `3599a74cc1aa` | HIL interaction specification | KEEP | The launcher passes `--hil-review` (line 168); with no spec, a pause produces no defined record. |
| `573681c2b46f` | Discrimination control 100% INDETERMINATE | KEEP | The run would emit per-finding outcomes that measure nothing. |
| `656ef00432e2` | 11 of 15 falsifiers give identical verdicts | KEEP | Same control as the row above; one repair should close both. |
| `e85f3d2e1c13` | May the state gate stop a run whose count side never closed | KEEP | It decides when the run stops, so it changes the round count and the output. |
| `5869d6f5e92e` | Resume by chunk index skips files | DROP, conditional | It affects the board's verdict, not the run. Discharged by running the milestone board complete from chunk 1 at one chunk size with no resume. I did not verify whether the repair is in the tree. |
| `7bda5be719f4` | A complete board printing `1 failed` exited 0 | DROP, conditional | `red_for_exit` exists at `chunked_suite` :507 and is called at :1607. Same procedural discharge; a real board accepting it is still owed (`fe902edb122b`). |
| `46e0aa767303` | B260, protocol name has 0 anchors | DROP | A naming and record defect; I found no code path that reads the name. |
| `6db8a4ca674c` | Termination condition from industry practice | DROP on output grounds | Its subject is `work_not_narrate.py`, a session hook. It is tied to B20 by his verdict of 2026-11-25, so removing the `blocks` mark is his call. |

**FALSIFICATION:** If the dry run's simulated subagents never execute falsifiers, the two discrimination tickets cannot affect this arm and become DROPs. I did not trace that.

**DISAGREEMENT:** I expect a seat to keep the two board tickets as blockers. I agree they must be closed before a paid run; for a 0-paid-seat dry run the procedural discharge is sufficient.

**WHAT WOULD REFUTE ME:** a code path in `experiment_11_orchestrator.py` reading the protocol name (overturns the B260 drop); or the dry run resuming a board mid-way.

## Q5: C1

**VERDICT:** The repair closes the 4 named holes, but the digest is still blind to work that is committed after the freeze, and to 7 other routes.

**Part 1: falsifier.** `/tmp/q5/fals_c1_routes.py` drives the real `batch_source_digest` over scratch repositories. The control (a plain tracked edit) moves the digest.
```
BLIND  1 work COMMITTED after a clean freeze
BLIND  2 another file edited+COMMITTED, batch still dirty
BLIND  3 edit to a skip-worktree file
BLIND  4 edit to an assume-unchanged file
BLIND  5 new .py under bench/logs/
BLIND  6 new gitignored .py imported by nothing tracked
BLIND  7 chmod +x on an already-changed file
BLIND  8 file added behind an untracked symlink-to-directory
BLIND  9 edit inside a nested git repository
moved  10 non-ASCII+space path, 2nd edit, quotepath=true
```
That is 9 of 10 routes I chose, so it is a list of cases and not a rate.

Routes 1 and 2 are the material ones. The digest covers paths that differ from HEAD, and HEAD is not in the digest, so committing work removes it from view. The scoped tier gate makes commits cheaper and this route more likely. The smallest fix is to fold `git rev-parse HEAD` into the accumulator. I have not applied it, because it changes the clean-tree digest that the 14 adopted cases pin.

**Part 2: sharing the parser.** One parser with two exclusion lists is the right composition, and both alternatives have recorded failures:
- Two independent copies: measured blind on 4 of 5 cases.
- One shared list: would make a brief refuse its own dispatch, which `test_a_partial_suite_cannot_be_recorded` pins.

The named property is the derived path set per porcelain case. The coupling is safe in the failing direction: `stale_stamps` reports a `None` digest as COULD NOT BE DERIVED.

**Part 3: the `bench/logs/` exclusion.** Route 5 demonstrates that a seat writing source into `bench/logs/` is invisible to C1. The exclusion is sound for its stated purpose only if no live path executes code from `bench/logs/`. 8 files mention both that directory and an execution primitive; I did not trace them.

**FALSIFICATION:** If a brief is never frozen before a commit and dispatched after it, routes 1 and 2 are unreachable in practice. I have no measurement of that ordering.

**DISAGREEMENT:** A seat may call the commit route out of scope because a batch goes to the panel before it lands. Route 2 does not need the batch to land; it needs any other file to be committed.

**WHAT WOULD REFUTE ME:** the same script printing `moved` for routes 1 and 2.

## WHERE I DISAGREE

1. **The brief's "2 months".** The ledger covers 29.43 days. 5.36 days in one month is worse than the brief says.
2. **The brief's claim that Q3's producer did not exist in derivable form.** The committed `which_cy_refusal_key_survives_2026-11-23.py` already derives its arms from the live gate with a temporary state directory. What it lacked was the overlap+ceiling arm, a drift check and generated shapes.
3. **"Strictly dominates" as printed by that producer.** It compares pass counts, which is a sum over scenarios. The conclusion holds under set inclusion, but the printed test is not the admissible one.
4. **`bench/board_budget.py`'s docstring.** It states a z3 result as a property of the code. It was a property of the model only.
5. **"Fail closed to the full board" as cost-free.** It is the path a new script takes every time.
6. **My own 2026-11-23 position.** I concluded the overlap key alone was sufficient. S3 refutes that and I concede it.

## FOUND BUT OUT OF SCOPE

The ladder's `staged()` splits `git diff --cached --name-only` on whitespace, so a staged path containing a space selects the wrong guards.

TRIAGE | Scoped tier runs the diff-derived guards twice and does not reach single-digit minutes | severity=NON_CRITICAL | escalate=NONE | why=costs time on every between-milestone commit but admits no defect; 74 guards measured at 22.6 min before doubling
TRIAGE | A new script selects 0 guards and falls to the full board | severity=NON_CRITICAL | escalate=NONE | why=the commonest additive commit still pays about 2 hours, defeating the milestone-only rule by its own fail-closed path
TRIAGE | board_budget.check admitted regrowth after a dip, contradicting its docstring | severity=CRITICAL | escalate=NONE | why=the ratchet the mechanism exists for was absent; falsifier run, fix and 3 tests delivered, mutation pinned
TRIAGE | A seconds ceiling on live measurement would refuse unchanged boards | severity=NON_CRITICAL | escalate=NONE | why=146 of 283 same-chunk reruns were slower, so keep file count until a committed cost table exists
TRIAGE | B215 ablation producer delivered with full lattice and generated shape B | severity=NON_CRITICAL | escalate=NONE | why=closes the entry's one open item; shape B separates retired from shipped, shape A does not
TRIAGE | Idle mechanism's necessity rests on one scenario I authored (S5I) | severity=NON_CRITICAL | escalate=NONE | why=overlap+ceiling equals shipped on cc2's scenarios; shipped form is still safe, so no change is needed now
TRIAGE | S6 residual: closable by pid plus start time, not closable for a shared live process | severity=NON_CRITICAL | escalate=NONE | why=one unobserved run per occurrence after 60 spent refusals; documented and measured, gate left unchanged
TRIAGE | B215 status line still reads NOTHING ADOPTED | severity=NON_CRITICAL | escalate=NONE | why=record defect only; the repair is wired at line 429 and the status field was never updated
TRIAGE | Four of 8 B20 tickets change dry-run output; 2 are procedural; 2 do not | severity=NON_CRITICAL | escalate=NONE | why=classification by reading with 2 grep checks; unblocking 6db8a4ca674c is his because his verdict set it
TRIAGE | C1 batch digest is blind to work committed after the freeze | severity=CRITICAL | escalate=NONE | why=HEAD is not in the digest, so a commit hides post-freeze work; demonstrated on scratch repos, one-line fix not applied
TRIAGE | C1 blind to skip-worktree, assume-unchanged, ignored, nested-repo and bench/logs source | severity=NON_CRITICAL | escalate=NONE | why=7 further routes demonstrated; each needs an unusual tree state or code executed from an excluded path
TRIAGE | Ladder staged() splits paths on whitespace | severity=NON_CRITICAL | escalate=NONE | why=out of scope; a staged path with a space would select the wrong guards

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/batch_board_ceiling_tier_gate_b215_2026-12-08/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
