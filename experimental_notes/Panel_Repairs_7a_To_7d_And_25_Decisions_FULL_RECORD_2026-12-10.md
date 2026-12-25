# Repairs 7a to 7d and 25 waiting decisions, joint round

Record written 2026-12-24T23:38:09+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

A joint round on the repairs numbered 7a to 7d in the fix list, and on 25 decisions that had been waiting for George. The outcome of each decision is in `THE_25_VERDICTS_TRIAGED_2026-12-11.md`.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# JOINT ROUND: the 7.x repairs, and 25 decisions that have waited on him

Round: `batch_7x_and_his_25_verdicts_2026-12-10_joint`
Parent (blind): `batch_the_gate_is_the_blocker_2026-12-10`
Seats: free only. 0 paid.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-10T23:56:25+00:00
TICKET ROWS AT FREEZE 8979

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `scripts/how_many_decisions_actually_need_him_2026-11-01.py` | `165dc41aa669965b` | 29079 | 2026-12-09T23:04:12+00:00 |
| `scripts/task_list_markers.py` | `6748a1a21ae09cc2` | 64978 | 2026-11-30T01:47:04+00:00 |
| `bench/board_budget.py` | `8fe33784b2d87f6d` | 65562 | 2026-12-10T23:54:31+00:00 |
| `scripts/the_b20_target_is_declared_and_verified_2026-12-01.py` | `dababa19eb1eba52` | 12050 | 2026-12-10T23:54:05+00:00 |
| `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py` | `eff0a9c928790d77` | 130947 | 2026-12-10T23:54:29+00:00 |
| `<batch source set>` | `dc27e92a66e4bac1` | 129 changed source path(s) | 2026-12-10T23:56:25+00:00 |

## WHY THIS ROUND EXISTS, in his words

He asked, 2026-12-10: *"Start with 7a, and run the joint round now."* And on the
backlog: *"my recollection is that you recently said several days ago that there
were '29 fixes/verdicts awaiting your ruling' and I told you to put them to a
free panel to fix/clear."*

**HIS RECOLLECTION IS CORRECT AND IT IS A DIFFERENT 29 FROM THE ONE IN THE
PARENT ROUND.** His own words, found in an earlier session: *"Also you say there
are 29 verdicts awaiting me."* That is a RULING BACKLOG. The parent round's 29
is the count of files surviving an adversarial challenge of a 147-file cull
candidate set. 2 unrelated quantities, 1 number.

**THE BACKLOG HAS NOT CLEARED.** Counted by the project's own classifier
(`scripts/how_many_decisions_actually_need_him_2026-11-01.py:classify_text` over
`scripts/task_list_markers.py:parse_entries`): **25 OPEN entries are classified
OWED** today against the 29 he remembers. So 4 discharged and 25 stand.

## PART 1 -- CONFIRM OR REFUTE WHAT THE PARENT ROUND CONCLUDED

Both parent seats refuted the cull. Verbatim, 260 contiguous characters each.

**`cc2`, parent reply:**

> confidence** — Medium. The audit-hook events are verified; the overall design is not built.

## Q4: Which checks can be culled?

**verdict** — Quarantine with no deletion is correct. But quarantine on its own is the simplest sufficient fix. The fixture rewrite

**`fable`, parent reply:**

> hook route is unsound; medium that no other route exists.

## Q4 — which checks are needed

**verdict** — Nothing needs culling; quarantine alone clears the blocker, and one roughly 306 s cost is a duplicated producer run that can be shared.

**reasoning**
- *

**WHAT I DID WITH THAT.** `fable`'s duplicated-producer finding was applied: the
2 census guards now sit in 1 chunk, so the producer runs once. `cc2`'s staging
order was applied: the memory instrument was switched only after the ceiling
gained a floor. **The ordering control both of you named was NOT applied, and I
quarantined 2 files without it.** That is 7a, below.

## PART 2 -- 7a, BUILT. CHALLENGE IT.

`bench/board_budget.py:launch_precondition(record_population=None,
state_reader=None)` returns `(ok, why)` conjoining 3 things: the full-collection
record is GREEN; `lane_check()` says the lane is honest; and the recorded
population ACTUALLY CONTAINED the quarantined files. It is consulted by
`scripts/the_b20_target_is_declared_and_verified_2026-12-01.py:verify()`, which
appends a problem and exits 2 on drift, and it FAILS CLOSED on any exception.

It is NOT in the per-commit gate, deliberately: a quarantined guard is removed
from the board on purpose, and putting this in `check()` would make every commit
wait on a full-collection record and reinstate the cost the lane removes.

**Measured before building it: 0 references to the quarantine lane in any
start-side check, and the freeze script that would sequence a milestone run is
absent from the tree (entry B291, drafted and uncommitted).** So the condition
had nowhere to attach.

**Live right now it REFUSES:** *the full-collection record is RED -- exit code 1,
18 failed at 7e1cbb0b.*

**ITS OWN WEAKNESSES, STATED SO YOU DO NOT HAVE TO FIND THEM:**
1. The 3rd conjunct holds by construction today, because the record covers the
   whole collection. It is checked rather than assumed, but it has never fired.
2. `state_reader` exists because the first reversion showed the record conjunct
   masks the population conjunct. An injectable reader is a test seam in
   production code; say if that is the wrong trade.
3. The control gates `verify()`, not an actual start, because no start predicate
   exists. A caller that never runs is an addition reaching nothing.

**QUESTIONS.** (a) Is the 3-conjunct form right, or is there a 4th? (b) Is
`verify()` the correct attachment point given the freeze script is absent, or
should the control refuse somewhere else? (c) Does gating `verify()` rather than
a start leave the hole open?

## PART 3 -- 7b AND 7c, PROPOSED, NOT BUILT

**7b: quarantine by MEASURED SECONDS, not by taxonomy label.** Both of you said
the criterion should be whether a check's subject is reached by the run or
reporting path, measured, not judged from the check's subject. Is per-file
measured cost the right proxy, or does it select slow VALIDITY checks and
quarantine exactly the wrong ones?

**7c: retire the parent round's 29.** `430.47` and `118 overturned` appear in
exactly 1 file in this repository -- my own fix list -- and no committed producer
emits them, so under `measured-rate-travels-with-its-script` they are claims
about evidence. Retire, or reproduce? If reproduce, what is the honest
adversarial protocol, given the original adversary was instructed to default to
overturning and so measured how easily a route can be constructed?

## PART 4 -- THE 25 DECISIONS THAT HAVE WAITED ON HIM

His standing instruction is that only 4 classes reach him: computationally
irreducible, safety, legality, or a material negative impact on how the harness
runs as a whole. **For each entry below, say which of 3 it is: (i) genuinely
his, naming which of the 4 classes; (ii) MINE and I should simply decide it;
(iii) ALREADY SETTLED elsewhere in the record and the entry is stale.**

Be willing to say (ii) or (iii) for most of them. The failure mode this round
exists to correct is a backlog that grows because I route my own hard judgements
to him.

```
B255 THE MASTER TASK LIST IS A FINDINGS LOG
B256 ARCHIVE THE 333 SETTLED ENTRIES: 2.37 MiB FALLS
B261 THE DIRECTIVE EVERY SEAT RECEIVES CONTAINS 0 MENTIONS
B264 THE DEEPSEEK SEAT'S IDENTITY REJECTION LIST IS EMPTY WHERE
B267 THE BOOT HEALTH CHECK VERIFIES SEAT REGISTRATION ACROSS 5
B94 The 2 decisions left over from the verified-flag repair
B143 THE APPENDIX'S SEVERITY FORMULA CANNOT BE COMPUTED BECAUSE
B144 THE CRITICAL CUT OF 0.7 IS NOT A SEVERITY
B154 2 DECISIONS ARE OWED TO HIM FROM THE NIGHT'S
B160 THE FIGURE THE TURN HOOK PRINTS TO HIM RESTS
B186 HE PROPOSES A 4th FORMAL PROJECT STANDARD, REAL-WORLD APPLICABILITY
B190 A PANEL ANSWERED A QUESTION HE ASKED
B219 A WRITE OUTSIDE THE REPOSITORY CAN REFUSE A COMMIT
B220 WHETHER THE GUARD THAT CHECKS THE GATE'S OWN DECLARED
B221 HOW MANY CHARACTERS MAY BE INJECTED INTO EVERY TURN
B222 WHETHER THE 26 OUTSTANDING INSTRUCTIONS ARE WORKED
B223 3 POINTS ON THE SECONDARY FALSIFIER: DEFAULT-ON
B224 local_resource_budget.py LETS 126 OF 150 REAL INSTRUCTIONS THROUGH
B225 THE EXPOSURE CEILING, RECOMMENDED AT 1 PER CENT
B226 WHETHER THE NOT-IN-FORCE MARKER IS REQUIRED ON ANY BLOCK
B227 WHETHER THE GUARD GAP MAY BE GATED AT ALL
B229 THE ASKING AND GIVING PATTERNS OVERLAP BY SUBSTRING
B231 WHETHER THE TEXT-TO-SPEECH RENDERER WRAPS GENUINELY QUOTED MATERIAL
B232 THAT THE COMPOSED HALF IS UNBUILT AND ITS DOMINANCE
B233 WHICH OLDER MEMORY POINTERS MOVE TO THE ARCHIVE qs:9050c9958c85
```

## THE 3 FORMAL STANDARDS THAT GOVERN YOUR ANSWER

1. **simplest sufficient** -- the smallest change that addresses root cause.
2. **additive** -- nothing removed unless a committed measurement shows the
   replacement dominates on a named property; AND nothing added that no caller
   reaches and no test executes.
3. **composability requires a measurement** -- a composed fix may be
   recommended only with a measurement showing it dominates either part alone.

## USE THE HARNESS

Every claim must come from a tool. SymPy, z3, NumPy, SciPy, statsmodels, mpmath,
uncertainties, pint, AST, dis, inspect, crosshair, ruff; Wolfram Language via the
serial gate. Any proportion carries a confidence interval on 2 routes. Do not
run the test runner over the whole collection; it costs 4.77 h.

Close with TRIAGE lines: `TRIAGE | finding | severity= | escalate= | why=`.

## DELIVER THE FIX AS A FILE, NOT AS PROSE

Where you propose a change, **WRITE IT INTO THE SANDBOX REPOSITORY TREE AT ITS
REAL PATH** — edit `bench/board_budget.py`, `scripts/the_b20_target_is_declared_and_verified_2026-12-01.py`
or `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py` in place. A fix
left in prose, in a scratch directory, or in a temporary file is destroyed at
teardown and is NOT delivered: it will be harvested as a diff from the tree and
nothing else. Add or amend the falsifier in the same edit, so the fix arrives
with the test that would catch its reversion.

## WHEN TO STOP

Stop at diminishing returns, which is this project's own criterion: when a
further pass produces no finding that would change a decision, stop and say so.
Concretely — stop when every Part 2 question has an answer backed by a tool
result, every Part 4 entry carries one of the 3 labels, and a further pass over
the same material adds no new above-threshold finding. Do not pad to length. A
short answer that names 1 real defect beats a long one that confirms me.

## THE OUTPUT SHAPE, FIELD BY FIELD

Return exactly these fields, in this order:

- **verdict** — 1 paragraph. For 7a: SOUND, SOUND-WITH-CHANGES or REFUTED.
- **reasoning** — the tool results that decide it. Name the tool and paste the
  output. A claim with no tool behind it does not count.
- **7a answers** — (a), (b), (c) from Part 2, each answered explicitly.
- **7b** — is measured cost the right proxy? If not, name the proxy you would
  use and how to measure it.
- **7c** — RETIRE or REPRODUCE, and if reproduce, the adversarial protocol.
- **part 4 table** — one row per entry: `ENTRY | (i) HIS + which of the 4 classes
  | (ii) MINE | (iii) STALE`, with 1 line of why.
- **what would refute this** — the observation that would overturn your own
  verdict. Mandatory.
- **disagreement** — where you disagree with the other seat or with me. Keep it;
  do not smooth it to consensus.
- **delivered files** — the real paths you edited in the sandbox tree.
- **TRIAGE lines** — `TRIAGE | finding | severity= | escalate= | why=` for every
  finding, severity CRITICAL or NON_CRITICAL, escalate NONE unless it is one of
  his 4 classes.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 15 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel batch_7x_and_his_25_verdicts_2026-12-10_joint) -->

**verdict** — 7a is **SOUND-WITH-CHANGES**, and I have made the change. Requiring the 3 conditions together is the right shape. But the 3rd condition did nothing in production. It calls `_m.recorded_population()`, and `scripts/suite_record.py` does not define that function. So `pop` stays `None`, the check is skipped, and the function returns `ok`. The 1st condition accepts any record that exited 0, whatever it covered. That includes a complete board-only sweep written by `scripts/chunked_suite_2026-11-30.py`, and such a sweep leaves out every quarantined file by design. So a green board run could release a milestone over the quarantined lane, which is exactly the hole 7a exists to close. Your weakness 1 says the 3rd condition "is checked rather than assumed". It was neither. It was assumed, and the check was never reached. I fixed this and added a 4th condition: the record must be at HEAD.

**reasoning**
- **Falsifier on the code as dispatched** (`python3 /tmp/f7a.py .`; it imports the real `bench/board_budget.py` and `scripts/suite_record.py`):
  ```
  suite_record has recorded_population: False
  population of a board sweep command: board
  True record GREEN, lane honest at 12 file(s)
  FALSIFIED: board-scoped GREEN record releases a milestone over the quarantined lane
  ```
- **The route is reachable, read from the code.** When `CDSFL_CHUNK_FILES` is set and the run completes, `chunked_suite_2026-11-30.py` writes `COMPLETE_SENTINEL` plus `CDSFL_RUN_COMMAND: … (N chunk(s), NOT the full suite)`. `record()` refuses only partial runs, so it stores `population: "board"` and `exit_code 0`. `validity_state()` then returns `GREEN` and only states the scope in its message text, so nothing refuses it.
- **After the fix,** the same falsifier refuses. In this sandbox the refusal comes from the HEAD condition, because there is no git here. The scope refusal is proven by the stubbed tests below.
- **Targeted tests:** `pytest bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py -k "control or lane or record or population or verifier"` gives **43 passed**.
- **Mutation check:** I replaced each new refusal with `if False:` one at a time. Each mutant was killed by exactly one test: `1 failed, 2 passed` both times. `ruff --select F,E9` reports clean.
- **A side observation:** `QUARANTINE` has **12** entries. The brief speaks of quarantining 2 files. Either the brief is out of date, or the lane grew without that being reported.

**7a answers**
- **(a) Yes, there is a 4th condition, and the 1st needed tightening.**
  - The 1st is now: GREEN **and** the record's scope is `suite`. The record holds no file list. The only population fact it carries is its declared scope, and `lane_check()` already proves the suite's glob collects every quarantined file. Together those give the 3rd condition its real content in production.
  - The 4th is: the record is at HEAD. A quarantined guard runs only in the full collection. A GREEN record from an older commit says nothing about changes since then, including changes in the code those guards test, not only in the guard files themselves. `suite_record.stale()` already says it is the check "for launchers"; I reuse it rather than write a new one.
  - The cost: a milestone needs a full-collection run at HEAD. That is the inherent price of quarantining, not something this change adds.
- **(b) Yes, `verify()` is the right place to attach it for now.** It is the only start-side caller that exists, and the AST test confirms it calls this function. When the B291 freeze script lands, it should call `launch_precondition()` directly. Moving it later is a one-line change, so keeping it in `verify()` blocks nothing.
- **(c) Yes, the hole stays open in practice until a real start calls this.** `verify()` returns exit 2, but nothing stops an experiment from starting without running `verify()`. That is an existing gap, not a defect in 7a. I am not adding a start predicate in this round, because the freeze script is absent and I would be guessing at its interface. On weakness 2: keep the test seam. My fix adds one more seam, `record_facts`, and the new production-path test runs the default reader. The production default is what that test executes, so the seam no longer hides it.

**7b — measured seconds alone is the wrong proxy.** Cost and value are independent axes. Selecting only on seconds will preferentially quarantine slow end-to-end validity checks, because those are slow precisely because they exercise the real run path [SPECULATIVE: not measured here]. The proxy I would use:
- **The selection rule:** a file is a candidate if it is costly **and** it covers nothing that the rest of the board does not also cover. Seconds decide the order in which candidates are considered, never whether a file is eligible.
- **How to measure coverage:** run `coverage.py` once with dynamic contexts per test file, from the full-collection run that 7a now requires anyway. Then work out the set of run-path lines (`bench/reference_runner_v3.py`, `bench/dm/*`) that only that file covers.
- **The safety rule:** a file whose unique coverage of the run path is non-zero is never quarantined.

**7c — RETIRE.** No committed producer emits `430.47` or `118 overturned`. The adversary that produced them was told to default to overturning, so the figure measures how easily a route can be constructed, not whether one actually exists. Reproducing it would cost a full protocol to rescue a number that no current decision depends on, since 7b replaces the criterion. If it is ever wanted:
- the adversary gets no default verdict;
- each "overturned" claim must come with a runnable falsifier, for example a mutation in the check's subject that only that file catches;
- the runner re-executes that falsifier, and the re-run decides the verdict.

**part 4 table** — I read each entry's own text with `task_list_markers` over `CDSFL_MASTER_TASK_LIST.md`. Result: (i) 2/25, Wilson [0.022, 0.250], Clopper-Pearson [0.010, 0.260]; (ii) 14/25; (iii) 9/25.

| entry | label | why |
|---|---|---|
| B255 | (ii) MINE | Restructuring the list is process tooling. It falls in none of the 4 classes. |
| B256 | (ii) MINE | An audited file move. The 47-reader audit is mechanical work. |
| B261 | (ii) MINE | The layer-1 format is already adopted; delivering it through the composer is a wiring repair. I hesitated because it touches every seat. |
| B264 | (ii) MINE | Adding a rejection list just brings DeepSeek level with the other seats. It removes nothing. |
| B267 | (ii) MINE | Adds the 1 missing table to the boot health check, which is exactly the defect the check exists to catch. |
| B94 | (iii) STALE | "Tools decide, not votes" already settles that `v_bar` must not count a model's own claim of being verified. Fixing the siblings' closure label follows from the same principle. |
| B143 | (iii) STALE | The ordinal-severity text of 2026-11-12 makes a magnitude weight in §7.7 inadmissible. Repointing `severity_is_proven` follows from that. |
| B144 | (iii) STALE | Settled by the same 2026-11-12 ordinal directive (`c_d ≽_d θ_d`). |
| B154 | (iii) STALE | The entry itself says "DECISION 1 IS ANSWERED … RETAIN 7". He had already authorised the panel for decision 2. |
| B160 | (ii) MINE | The standing rule is that state is recorded, never inferred. Take the recorded-fact option. |
| B186 | (i) HIS — FUNDAMENTAL | Adopting a 4th formal standard changes how CDSFL works as a whole, and it is his own proposal. |
| B190 | (iii) STALE | The core directive's "COMPOSING ACROSS DOMAINS" rule (report both consequences) appears to settle the disjunction question [SPECULATIVE: inferred from the directive text, not from any ruling he recorded]. The delivery fault is mine. |
| B219 | (ii) MINE | A defect, with no ask in it. |
| B220 | (ii) MINE | Board-gate policy, decidable by measurement. |
| B221 | (ii) MINE | The ceiling can be measured against his machine. Decide it and report the number. |
| B222 | (iii) STALE | His stated order is already the default, and nothing is promoted without a reason. |
| B223 | (iii) STALE | His 2026-09-17 standing instruction: Wolfram is the second falsifier, on, and never the only source for a claim. |
| B224 | (i) HIS — SAFETY | He put a tripwire on that hook (the resource budget for his machine), so any edit needs his permission on record. |
| B225 | (ii) MINE | A staleness tolerance. Measure it and set it. |
| B226 | (ii) MINE | A tightening of a convention, not one of the 4 classes. |
| B227 | (ii) MINE | A cost-allocation question about the board. Decide it by measurement. |
| B229 | (ii) MINE | A demonstrated defect that has recurred twice. Fix it. |
| B231 | (ii) MINE | Rendering consistency. |
| B232 | (iii) STALE | The composability standard already forbids recommending an unbuilt composed fix. Awareness is not a ruling. |
| B233 | (iii) STALE | The entry itself says "a committed mechanism already decides it on a measured rule". |

**what would refute this**
- For 7a: a committed `recorded_population` (or an equivalent file list) somewhere I did not search, or proof that no code path can write a board-scoped record with `exit_code 0`.
- For the HEAD condition: a measurement showing milestone starts must happen on a record that is not at HEAD, with the lane's subjects provably unchanged since the record.
- For Part 4: a recorded ruling of his that contradicts any row marked (iii).

**WHERE I DISAGREE**
- **With your weakness 1.** "Checked rather than assumed" was false. The 3rd condition never ran in production, and the test that "drives the population check" covered only the injected path.
- **With the parent seats' framing (`cc2`'s "milestone lane green at HEAD" was right and `fable` did not check).** `cc2` named "at HEAD", and the build dropped it. Only the GREEN half shipped.
- **With your routing of B261 and B226 as his.** "Changes what every seat is told" and "refuses work allowed today" are hard judgements. They are not among his 4 classes.

**delivered files**
- `bench/board_budget.py`: `launch_precondition` gains `record_facts` and the scope and HEAD refusals; the dead `recorded_population` lookup is removed.
- `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py`: 2 existing tests are stubbed for the new seam, and 3 tests are new (board-scoped, stale, and the production reader).

TRIAGE | 7a population conjunct dead in production; board-scoped GREEN releases lane | severity=CRITICAL | escalate=NONE | why=recorded_population undefined so conjunct skipped; falsifier printed FALSIFIED on real code
TRIAGE | 7a lacks at-HEAD conjunct; stale GREEN releases lane | severity=CRITICAL | escalate=NONE | why=quarantined guards run only in full collection, so a stale record leaves post-record changes unchecked
TRIAGE | No start predicate calls launch_precondition; verify() only | severity=NON_CRITICAL | escalate=NONE | why=freeze script absent; rewire to it when B291 lands, one-line change
TRIAGE | 7b seconds-only proxy selects slow validity checks | severity=NON_CRITICAL | escalate=NONE | why=cost and value are independent axes; gate eligibility on unique run-path coverage
TRIAGE | 7c figures 430.47 / 118 have no producer | severity=NON_CRITICAL | escalate=NONE | why=claims about evidence with no committed script and a biased adversary; retire
TRIAGE | QUARANTINE holds 12 entries vs 2 reported | severity=NON_CRITICAL | escalate=NONE | why=lane size in the brief disagrees with the code; reconcile the report
TRIAGE | Backlog: 23 of 25 entries are not his | severity=NON_CRITICAL | escalate=NONE | why=only B186 (FUNDAMENTAL) and B224 (SAFETY) meet his 4 classes; Wilson [0.022,0.250]

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 12 recorded tool call(s).

<!-- verbatim-begin: fable (panel batch_7x_and_his_25_verdicts_2026-12-10_joint) -->

**verdict** — 7a is SOUND-WITH-CHANGES. The conjunction is the right shape, but the 3rd conjunct was dead on the production path: it read `suite_record.recorded_population`, which `scripts/suite_record.py` does not define, so the check was skipped whenever `verify()` called it. A green record of a board sweep, which excludes the lane by construction, returned `True`. I repaired that in place and added a 4th conjunct (the record is at HEAD). The attachment-point hole in question (c) is still open and I did not close it.

**reasoning**

- **Dead conjunct, executed.** A falsifier importing the real `bench/board_budget.py` and `scripts/suite_record.py`, with `lane_check` stubbed honest and `state_reader` returning GREEN for a stale board record, printed before the fix:
  ```
  suite_record has recorded_population: False
  population_of(board_cmd) = board
  launch_precondition on GREEN board+stale record -> True | record GREEN, lane honest at 12 file(s)
  FALSIFIED
  ```
  After the fix the same script returns `False | the green record is STALE -- recorded at 7e1cbb0b, HEAD is . ...`.
- **Why the existing tests missed it.** Both population tests pass `record_population=` explicitly, so the no-argument path `verify()` uses was never exercised. The brief's "checked rather than assumed" was true only under test.
- **Stale records pass conjunct 1.** `validity_state()` returns GREEN on `exit_code == 0` whatever `stale()` says; it only appends the staleness note to the text (read at `scripts/suite_record.py:1247-1300`).
- **Why staleness matters for the lane specifically.** Between the record's commit and HEAD the per-commit board re-runs board files and no lane file. A stale green record is therefore no evidence about the lane. `cc2`'s parent wording was "milestone lane green at HEAD", and the HEAD half was not built.
- **Mutation check (pytest).** With the scope and stale checks replaced by `if False:`, `-k "BOARD_record or STALE_green"` gives `2 failed, 144 deselected`. Restored, `-k "control or population or lane or scope or record or verifier"` gives `57 passed, 89 deselected`.
- **Whole guard file.** `8 failed, 136 passed, 2 skipped`. The failure messages I read (about 3 of the 8) are all git-absence in the sandbox ("git could not be reached", "not tracked by git", "no tracked file cites"), not this edit. I did not inspect the other 5 and did not run the file before editing, so that is not a before/after comparison.
- **Live state.** `--verify` still refuses on conjunct 1: `quarantine control: the full-collection record is RED -- exit code 1, 18 failed at 7e1cbb0b`.
- **Backlog count.** `classify_text` over `parse_entries()` gives 25 OPEN entries of kind OWED out of 451, matching the brief.
- **Wolfram.** Not run; nothing here is a numeric or symbolic result it could second-check.

**7a answers**

- **(a) Is there a 4th conjunct?** Yes: the record is at HEAD. The 3rd conjunct also needed to be made real. It now reads the scope from the record's own `command` via `population_of` and refuses anything other than `suite`. Suite scope plus an honest lane implies the lane ran, because `quarantine_findings` already checks every lane file against the `bench/tests/test_*.py` glob.
- **(b) Is `verify()` the right attachment point?** No. A start predicate does exist: `suite_record.validity_refusal()`, called at `bench/launcher_core.py:380` and `bench/reference_runner_v3.py:23759`. Its docstring also names `run_preflight` and `launch_exp40`, which I did not confirm by grep. The brief's weakness 3 ("no start predicate exists") is therefore wrong. `verify()` has no caller that starts anything: its only non-test reference is a comment at `hooks/material_impact_gate.py:171`.
- **(c) Does gating `verify()` leave the hole open?** Yes. An experiment launched through `launcher_core.dispatch_experiment` never consults the lane. Today that is masked because `validity_refusal()` refuses on the RED record. Once the record is green and then aged by one commit, `validity_refusal()` returns `None` and a lane fault reaches a result.
- **Why I did not wire it.** Calling `launch_precondition()` from those start sites makes every experiment start require a suite record at HEAD, at 4.77 h per start. That is cheaper to satisfy with a lane-only run at HEAD (12 files), which needs a second record. Whether a second record exists is the question `suite_record.py` marks as his open decision ("2 different things want 2 records").
- **`state_reader` seam.** Acceptable; I added `scope_reader` on the same grounds. The alternative is patching a module that is re-loaded inside the function, which is worse.

**7b** — Measured seconds is the right proxy for what quarantine buys and the wrong proxy for whether it is safe. Used alone it will pick a slow validity check, because cost and reach are unrelated properties. Use cost to rank candidates and reach to admit them. Reach is measurable: take the AST import closure of the start entry points (`reference_runner_v3`, `launcher_core`, the reporting path) and intersect it with the modules each candidate test imports. An empty intersection means admissible; a non-empty one means it stays on the board whatever it costs. I did not run this over the 12 lane files, so whether any current entry fails it is unmeasured. Their stated reasons already carry both halves ("485.26 s … bookkeeping"), but the second half is a judgement, not a measurement.

**7c** — RETIRE. No committed producer emits `430.47` or `118 overturned`. The adversary was told to default to overturning, so the figure measures how easily a route can be constructed, not how many files are needed. Both parent seats concluded nothing should be culled, so no decision consumes the number. If it is ever needed, the honest protocol is: a committed producer; a neutral-prior adversary; and "needed" decided by execution — mutate the check's subject and see whether the check alone goes red — never by an argued route.

**part 4 table** — Labels rest on each entry's STATUS line and live asks as the classifier extracted them, not the full 1–15k-character bodies. The (iii) rows are the ones to verify before closing.

| ENTRY | label | why |
|---|---|---|
| B255 | (ii) MINE | Restructuring a bookkeeping document is none of the 4 classes; his diagnosis is already given. |
| B256 | (ii) MINE | Archiving is not deletion; audit the 47 readers, then do it. |
| B261 | (ii) MINE | Adding a mention to the directive is additive; put the wording to the free panel. |
| B264 | (ii) MINE | Design-or-omission is testable: does a wrong identity pass? |
| B267 | (ii) MINE | Its own STATUS says "MINE"; the later amendment re-routed it to him without cause. |
| B94 | (iii) STALE | The 2026-11-12 ordinal ruling (select, never average) settles `v_bar`; the site repair is yours. |
| B143 | (iii) STALE / (ii) | The 3rd weight is moot once the cut is an element of the domain's ordering; repointing `severity_is_proven` is yours. |
| B144 | (iii) STALE / (ii) | The 0.7 cut is superseded by the domain's critical level; the ticket closed in error is bookkeeping — file a successor. |
| B154 | (ii) MINE | Keep the level at 7 (no measurement supports loosening); the 22 drafts he already authorised for the panel. |
| B160 | (ii) MINE | A classifier predicate is an instrument; fix it and report the old and new counts side by side. |
| B186 | (i) HIS — material impact on the harness as a whole | It is his own proposed 4th standard; only he can adopt the wording. Send one draft, one yes/no. |
| B190 | (iii) STALE | The directive's cross-domain rule (report both unless a conversion is cited) answers the commensuration question. |
| B219 | (ii) MINE | A guard reading a directory outside the repository mid-run is a guard defect. |
| B220 | (ii) MINE | Guard placement on the gate is a cost question; settle it with the 7b measurement. |
| B221 | (ii) MINE | Pick a ceiling above the measured 1,248 characters and ratchet it. |
| B222 | (iii) STALE | The entry quotes his stated order ("after the master task list"); that is the ruling. |
| B223 | (iii) STALE / (ii) | His 2026-09-17 standing instruction makes the secondary default-on and never sole source; the 2 software domains are yours. |
| B224 | (i) HIS — material impact on how the harness runs | The hook sits behind a tripwire he placed deliberately and protects his 8 GiB machine. |
| B225 | (ii) MINE | n = 4 supports no rate; adopt the recommended 1 per cent and revisit with data. |
| B226 | (iii) STALE | The directive in force already says the sentinel MUST be on every block; composer enforcement is yours. |
| B227 | (ii) MINE | Gate design; none of the 4 classes. |
| B229 | (ii) MINE | A substring overlap between two patterns is a plain defect. |
| B231 | (ii) MINE | Match the markdown renderer; he can reverse it on hearing it. |
| B232 | (iii) STALE | The composability standard already forbids recommending it unmeasured; "awareness" is not a decision. |
| B233 | (ii) MINE | Memory housekeeping. |

That is 2 his, 15 yours, 8 stale.

**what would refute this**

- A caller, outside the ones I grepped, that passes a real population to `launch_precondition`, or a definition of `recorded_population` somewhere that gets loaded as `suite_record` — the falsifier printing `False` rules out the latter for the sandbox tree.
- For the HEAD conjunct: evidence that some per-commit path does execute lane files, which would make a stale record sufficient.
- For Part 4: any (iii) entry whose body holds a question the cited ruling does not actually answer.

**WHERE I DISAGREE**

- **With weakness 1 in the brief.** The 3rd conjunct did not "hold by construction"; in production it was not evaluated at all. "It has never fired" understated it: it could not fire.
- **With weakness 3 in the brief.** A start predicate exists at 2 grep-confirmed call sites. The control is attached to a declaration verifier that nothing launches from.
- **With `cc2`'s parent sentence "This adds a condition; it weakens nothing", as it was implemented.** Any-commit GREEN was substituted for "green at HEAD", and that substitution removes the content.
- **With my own HEAD conjunct, on cost.** It demands a 4.77 h run per milestone. A lane-only record at HEAD would be sufficient and far cheaper, but I did not build it because it presupposes the two-record decision. I marked that NONE with hesitation: it is a cost trade and the conservative form is in force meanwhile.
- **With routing B255, B256 and B261 to him.** "It changes what X is" is not one of his 4 classes.

**delivered files**

- `bench/board_budget.py` — `launch_precondition` gains `scope_reader`, the scope check replacing the dead `hasattr`, and the HEAD conjunct.
- `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py` — 2 existing tests amended to pass `scope_reader`; 4 added (green board or unknown record refused, stale refused, suite at HEAD accepted, every `_m.` attribute the control reads is defined in `suite_record.py`).
- `scripts/the_b20_target_is_declared_and_verified_2026-12-01.py` — unchanged.

TRIAGE | launch_precondition 3rd conjunct read undefined suite_record.recorded_population so a green board record released the lane | severity=CRITICAL | escalate=NONE | why=executed falsifier returned True on a record excluding the lane; fixed in place with a test that goes red on reversion
TRIAGE | stale GREEN record satisfied the control although lane files run only in the full collection | severity=CRITICAL | escalate=NONE | why=validity_state reports GREEN behind HEAD so the lane was unchecked since the record commit; HEAD conjunct added and mutation-tested
TRIAGE | control is attached to verify() which no start path calls while validity_refusal has 2 confirmed start callers | severity=CRITICAL | escalate=NONE | why=experiment starts never consult the lane; not wired because cheapest form needs a lane-only record at HEAD which touches his open two-record question
TRIAGE | 7b measured seconds alone can quarantine a slow validity check | severity=NON_CRITICAL | escalate=NONE | why=cost ranks candidates but admission needs measured import-closure reach; not run over the 12 lane files
TRIAGE | 7c retire 430.47 and 118 overturned | severity=NON_CRITICAL | escalate=NONE | why=no committed producer, protocol measured constructibility, and no decision consumes the figures
TRIAGE | Part 4 backlog is 2 his, 15 mine, 8 stale | severity=NON_CRITICAL | escalate=NONE | why=only B186 and B224 fall in his 4 classes; stale rows rest on status lines and asks and need a body check before closing
TRIAGE | B186 his proposed 4th standard awaits his wording | severity=NON_CRITICAL | escalate=FUNDAMENTAL | why=a standard governing every decision is a change to how CDSFL works and it is his own proposal
TRIAGE | B224 local_resource_budget hook behind his deliberate tripwire | severity=NON_CRITICAL | escalate=SPEC_OR_PERFORMANCE | why=the hook protects his 8 GiB machine, lets 126 of 150 through, and he explicitly reserved changes to it

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/batch_7x_and_his_25_verdicts_2026-12-10_joint/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
