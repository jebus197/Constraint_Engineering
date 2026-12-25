# The board batch and the 25 decisions, closing round

Record written 2026-12-24T23:38:11+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

The closing round on the board batch and the same 25 decisions. Its name says joint, but its own topology file says blind, because the joint setting was never switched on. The next joint round names that fault. What was adopted is recorded, item by item, in `THE_FIX_LIST_LIVE_2026-12-10.md`.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# CLOSING JOINT ROUND: the board batch, and 25 decisions that waited on him

Round: `batch_the_board_and_the_25_2026-12-11_joint`
Parents: `batch_the_gate_is_the_blocker_2026-12-10` (blind) and
`batch_7x_and_his_25_verdicts_2026-12-10_joint` (joint).
Seats: free only. 0 paid.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-11T02:06:03+00:00
TICKET ROWS AT FREEZE 9015

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `bench/board_budget.py` | `0201c163e4ec6029` | 72247 | 2026-12-11T00:41:38+00:00 |
| `scripts/suite_record.py` | `365ca135835303e3` | 79398 | 2026-12-11T00:41:31+00:00 |
| `scripts/chunked_suite_2026-11-30.py` | `d02a939cede873e5` | 108049 | 2026-12-10T23:11:38+00:00 |
| `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py` | `79dedbf853164ec1` | 141380 | 2026-12-11T00:43:55+00:00 |
| `scripts/does_footprint_tighten_the_gate_2026-12-10.py` | `0812233267c53d5c` | 11936 | 2026-12-11T00:44:10+00:00 |
| `scripts/which_peak_field_sees_the_children_2026-12-10.py` | `79477ff43674f80e` | 8084 | 2026-12-10T23:07:11+00:00 |
| `scripts/does_the_lane_reach_the_run_path_2026-12-11.py` | `e870b04b4115d7d3` | 11556 | 2026-12-11T00:39:04+00:00 |
| `<batch source set>` | `0713a681600d2578` | 137 changed source path(s) | 2026-12-11T02:06:03+00:00 |

## WHAT THIS ROUND IS FOR

His instruction, 2026-12-11: *"Continue with B220 through B256. Then the free
panel, then the tts."* This is that panel. It reviews a batch of **9 applied
fixes to the commit gate** and **7 closed decisions** out of 25 that had been
waiting on him, and it exists to find what is wrong with them before they land
behind a single commit.

**NOTHING IN THIS BATCH IS COMMITTED.** One commit for the whole batch, and no
board has run: he ruled on 2026-12-10 that a board runs only on his express
word until every fix is in.

## PART 1 -- THE 9 APPLIED GATE FIXES. FIND WHAT IS WRONG WITH THEM.

1. **F17** a panel round no longer gates a commit. 2 archive-walking checks
   moved to the quarantine lane; declared ceiling fell 373 to 371.
2. **F1'** the gate ceiling gained a FLOOR of 2075.0 MiB that cannot fall.
   Measured: the derived ceiling was 1010.34 MiB against a heaviest known-healthy
   group footprint of 1021.2 MiB -- 10.86 MiB BELOW healthy demand.
3. **F11** the watchdog reads summed `ri_phys_footprint` through libproc, with
   summed `ps rss` retained as the fallback.
4. **F2'** the kill decision follows the instrument it names; measured not to
   tighten the gate -- 0 of 8 files newly killed.
5. **F12** the 2 census guards co-located in 1 chunk; 306.82 s off every board.
6. **F3** the post-hoc peak now takes `max(parent footprint, max rss)`, because
   neither field dominates: a child holding 600 MiB moved the footprint by
   -0.14 to +0.19 MiB while max rss moved +197.3 to +490.3 MiB, and a committed
   case runs the other way at 7566.7 against 1992.6 MiB.
7. **7a** a quarantine control: the full-collection record must be GREEN, its
   scope must be the full collection, the lane must be honest, and the record
   must be at HEAD. **Its first version was refuted by both of you** -- the
   population conjunct called a function that does not exist, so it was skipped
   and the control returned True.
8. **7d** that control is wired into `suite_record.validity_refusal()`, the real
   start predicate, with a LANE-ONLY route at HEAD as the cheap alternative:
   1150.63 s over 12 files against 17172.0 s over 1016, 14.9240x cheaper.
9. **F15** every new producer is reached by a test; 1 had 0 and now has 1.

**QUESTIONS.** (a) Which of these 9 is the most likely to be wrong, and why?
(b) 7a's conjunct 4 requires the record at HEAD. Does that make any legitimate
start unsatisfiable? (c) F3 takes a max of 2 instruments that measure different
things. Is a max the right composition, or does it mask a case where the smaller
figure is the correct one?

## PART 2 -- THE 7 CLOSED DECISIONS. CHALLENGE EACH CLOSURE.

Of 25 entries awaiting his ruling, both of you labelled 2 genuinely his
(**B186** the 4th formal standard, **B224** the resource hook behind his
tripwire) and 23 mine. 7 are now CLOSED and 18 remain.

- **B190, B222, B223, B232, B233** closed as SUPERSEDED. Verified: the settling
  ruling exists for 7 of 7 such entries, Wilson [0.645670, 1.000000].
- **B229** closed as RULED AND ADOPTED. Verified by execution: the census exits
  0; restoring the bare substring the defect is named for makes it exit 1 with
  its own diagnostic; restored, exit 0.
- **B255** closed as SUPERSEDED BY B256. Its premise -- "the queue can never
  drain" -- is refuted: 94 OPEN of 451 = 0.208426, Wilson
  [0.173479, 0.248298], and `open_roster` already extracts only the OPEN
  entries into every turn.

**AFTER THE CLOSURES: OPEN fell 99 to 92, awaiting-him 25 to 18**, and the 6
guards that police entry closure pass at 1421 tests.

**QUESTIONS.** (d) Is any of the 7 closures wrong -- in particular, does any
settling ruling fail to cover a clause of the entry it closes? (e) B255 was
closed as superseded by B256 under the additive standard's removal clause. Is
that admissible, or is it a removal without a dominating measurement?

## PART 2b -- 6 MORE RULINGS, EACH WITH THE ENTRY'S OWN PREMISE REFUTED

A 6-reader fan-out measured these before I ruled; every ruling below contradicts
part of the entry it closes, which is why they are here for challenge.

- **B220** RULED: do NOT board the gate-size guard. The file count is already
  pinned EXACTLY by `BOARD_CEILING = 371`, so a third check is the
  addition-nothing-needs shape. The marker was stale by 2 and is refreshed to
  `files=371 collected=6668` -- 1 collection, 0 boards. The collected half stays
  suite-only: 41 of 371 board files derive their test count at RUNTIME,
  0.110512, Wilson [0.082514, 0.146493].
- **B221** RULED: cap the 2 unbounded pass-throughs at 360 and 600 characters
  with ANNOUNCED overflow; leave the goal block uncapped by decision. The
  entry's premise is half refuted -- the roster is bounded at 4000, maxes 3981
  at 1200 entries, and is NOT MONOTONE: 3 of 31 count-decrements INCREASED it.
  Injection fell 6248 to 6025; the hook still exits 0.
- **B225** RULED: keep the 0.01 ceiling, derive the window PER ROW, keep client
  and model version in a separate record. One shared record is 1483.2713x worse
  on tamper precision and implies a 7.265-minute window. **AND THE RULING IS
  INERT:** moving the ceiling across 5 values from 0.0001 to 0.9 changed the DUE
  set 0 times. Ticket `pf:fa78d6f97b27`.
- **B226** RULED NO. The marker reaches 1 of 60 directive files and 0 of 128
  blocks in that file announce themselves as proposed, so the requirement
  refuses nothing. The broad form has a 0.950000 false-positive rate; the
  synonym form is SELF-REFUTING. The real hazard is the reach:
  `pf:b6ef005d9168`.
- **B227** RULED: ratify. **A commit has been refused since 2026-12-06 and 3
  surfaces said it was undecided** -- the entry, B271, and the hook's own
  comment, now corrected. What remains his is the WIDTH. 2 holes recorded: 147
  of 1016 guard files carry no filename date, and the guard is not in the
  ladder's ALWAYS set.
- **B231** RULED: narrow the WRITTEN region. **The entry had the direction
  backwards** -- the spoken path is the stricter one, narrowed per-headline on
  2026-11-14 at 0.908218 coverage, while the written path wrapped the whole
  loop, so the same text was EXEMPT written and COUNTED spoken.

**QUESTIONS.** (g) Is any of these 6 rulings wrong? (h) B227's 2 holes and
B220's suite-only collected half are both deliberate omissions -- is either one
a mistake? (i) B221 caps a hook that SHARES AN INODE with the live hook and
whose contract is MUST ALWAYS EXIT 0. Can either new truncation raise?

## PART 3 -- 3 FINDINGS I MADE AGAINST MYSELF. CONFIRM OR REFUTE THEM.

- **The settled-entry archive copies and never moves.** 9 files, 17.1404 MiB,
  each a distinct sha256 though all exactly 1997001 bytes. The 2026-12-09
  archive holds 322 markers and ALL 322 are also live; archive-only is 0. They
  are NOT truncated. **So the daily snapshot buys nothing.** Ticket
  `pf:8df9c7580eda`.
- **7 entries justify themselves on a surface since fixed.** Each says
  `derived()` returns 8 identifiers and the entry is not among them. It returns
  **25** and all 7 are on it. Ticket `pf:59153f55cf89`.
- **I measured B255 on the wrong population.** My own regex gave 415 markers;
  `parse_entries`, the helper the project defines, gives 451 -- a gap of 36. The
  ruling was unchanged; the figures were wrong.

**QUESTION.** (f) Is there a 4th thing in this batch I have got wrong that I
have not already caught myself?

## THE 3 FORMAL STANDARDS THAT GOVERN YOUR ANSWER

1. **simplest sufficient** -- the smallest change that addresses root cause.
2. **additive** -- nothing removed unless a committed measurement shows the
   replacement dominates on a named property; AND nothing added that no caller
   reaches and no test executes.
3. **composability requires a measurement** -- a composed fix may be
   recommended only with a measurement showing it dominates either part alone.

## DELIVER THE FIX AS A FILE, NOT AS PROSE

Where you propose a change, **WRITE IT INTO THE SANDBOX REPOSITORY TREE AT ITS
REAL PATH** -- `bench/board_budget.py`, `scripts/suite_record.py`,
`scripts/chunked_suite_2026-11-30.py` or
`bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py`. A fix left in
prose or in scratch space is destroyed at teardown and is NOT delivered: the
round harvests a diff from the tree and nothing else. Amend the falsifier in the
same edit, so the fix arrives with the test that would catch its reversion.

## WHEN TO STOP

Stop at diminishing returns, this project's own criterion: when a further pass
produces no finding that would change a decision. Concretely -- stop when each
of questions (a) to (i) has an answer backed by a tool result. Do not pad. A
short answer naming 1 real defect beats a long one confirming me.

## THE OUTPUT SHAPE, FIELD BY FIELD

- **verdict** -- 1 paragraph: is this batch safe to land behind 1 commit?
- **reasoning** -- the tool results that decide it; name the tool, paste output.
- **answers** -- (a) to (i), each answered explicitly.
- **what would refute this** -- the observation that would overturn your own
  verdict. Mandatory.
- **disagreement** -- where you differ from the other seat or from me. Keep it.
- **delivered files** -- the real paths you edited in the sandbox tree.
- **TRIAGE lines** -- `TRIAGE | finding | severity= | escalate= | why=`.

## USE THE HARNESS

Every claim must come from a tool. SymPy, z3, NumPy, SciPy, statsmodels, mpmath,
uncertainties, pint, AST, dis, inspect, crosshair, ruff; Wolfram Language via
the serial gate. Any proportion carries a confidence interval on 2 routes. Do
not execute the project's collection runner: it costs 4.77 h.

## WHY THIS BRIEF DECLARES NO FIGURES, AND WHAT TO DO INSTEAD

Its own validator flags 23 numeric claims as backed by no declared figure. That
is named here rather than left silent, and the reason is structural rather than
laziness.

**A DECLARED FIGURE IS RE-EXECUTED BY THE VALIDATOR, WHICH RUNS PRODUCERS BARE
-- AND BARE MEANS HEAD.** The producers behind almost every figure above are IN
THIS BATCH and therefore NOT at HEAD:
`scripts/does_footprint_tighten_the_gate_2026-12-10.py`,
`scripts/which_peak_field_sees_the_children_2026-12-10.py` and
`scripts/does_the_lane_reach_the_run_path_2026-12-11.py` are all uncommitted.
Declaring them would refuse this brief for a reason unrelated to its content,
which is the trap the project's own instruction names: a figure true only of the
working tree may not be declared.

**SO RE-DERIVE THEM YOURSELF. The sandbox you work in carries the WORKING TREE,
so all 3 producers are present and runnable for you even though the validator
cannot reach them at HEAD.** Run them. If any figure above fails to reproduce,
that is a finding and it is one of the most valuable you can return.

**THE 3 FIGURES THAT ARE NOT MINE AND MUST NOT BE TAKEN ON MY WORD EITHER:**
`4.77` is the full-collection cost in hours, pinned in the project instructions
and injected into every turn -- reproduce it from the per-file cost if you want
to challenge it. `0.7` and `2.37` appear inside quoted entry titles which may
not be edited; they are those entries' own claims, and `2.37` in particular is
one I have already measured as stale at a live 2.6342 MiB.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 21 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel batch_the_board_and_the_25_2026-12-11_joint) -->

## Verdict

The batch is **not safe to land as dispatched**. With my fix applied it is safe to land on the one item I examined fully. 7d's cheap route is dead on the path the code actually uses. `lane_record_state()` reads HEAD with `cwd=str(REPO)`, and `REPO` is not defined in `bench/board_budget.py` (ruff F821). The `NameError` is caught by its own `except Exception`, so whenever `head` is not passed in, the function returns `(False, 'HEAD could not be read: NameError')`. `launch_precondition()` calls it without `head`. On top of that, nothing in the tree writes `resources/lane_record.json`. So the start predicate that 7d wired now refuses every green-record experiment unless the full collection has been recorded at HEAD, which is a 4.77 h run per start. That is exactly the cost `fable` declined to impose, and the "14.9240x cheaper" route exists only in comments and tests. The failure is closed, so it is safe, but the claimed capability is false. This is 7a's first defect over again: every test passed `head=` explicitly, so the default path was never run.

## Reasoning (tool output)

- **ruff:** `ruff check --select F821 bench/board_budget.py` reported "Found 1 error" at line 581–583.
- **Running it:** I loaded the module in isolation (`python3 -I`) and wrote a valid record with all 12 lane files at commit `0123456789ab`.
  - `REPO defined: False`
  - `lane_record_state(path=p)` → `(False, 'HEAD could not be read: NameError')`
  - `lane_record_state(path=p, head="0123456789ab")` → `(True, 'the lane passed at HEAD over 12 file(s)')`
- **No producer:** a grep for `lane_record|LANE_RECORD` across `*.py` and `*.sh` finds only the reader at `board_budget.py:557–654`, the tests, and a prose pointer at `suite_record.py:1365`. Nothing writes the file.
- **Fix, and proof it is guarded:**
  - With the fix, the 7 targeted tests pass.
  - Putting `cwd=str(REPO)` back makes the new test `test_the_lane_record_is_read_on_the_PRODUCTION_path` fail, so the test catches the reversion.
  - The whole file gives 146 passed, 8 failed. All 8 failures read "not tracked by git" or "git could not be reached", because the sandbox is not a git repository. None of them touch this change.
- **Lane cost:** `Fraction` sum of the 10 priced lane files = 1150.63 s; 17172/1150.63 = 14.92399815…, and 1016/12 = 84.6667. Both reproduce. But 2 of the 12 lane files (the panel-archive guards) have no recorded cost, so the lane is dearer than 1150.63 s and 14.9240x is an **upper bound** on the saving, not a measured figure.

## Answers

**(a) Most likely to be wrong: 7d.** It is demonstrated above, not just likely.

**(b) Does conjunct 4 make any legitimate start unsatisfiable?**
- **Before the fix, in effect yes.** The lane route could not succeed, so the only way through was a full-collection record at HEAD. Every commit moves HEAD, so every experiment start cost 4.77 h.
- **One open sub-point.** If `resources/suite_record.json` is tracked in git, committing a fresh record itself moves HEAD past the record's own `commit`. `stale()` compares for strict equality, so the record could never be "at HEAD". I could not check this: the sandbox has no `.git`, and `.gitignore` has no `resources` rule. If the file is tracked, the full-collection route is unsatisfiable outright and the lane route is the only way to start. My fix makes the lane route reachable. `record_lane` writes an untracked-by-design file, which should be confirmed.

**(c) Is a max the right composition in F3?** Yes, provided both figures are lower bounds on the group's true peak.
- Footprint covers only the parent. ru_maxrss is the single largest child, not the sum of concurrent children. So the true peak is at least the larger of the two, and taking the max cannot hide a case where the smaller figure is right.
- The way it could overstate: RSS counts shared, file-backed pages that `phys_footprint` leaves out. That would push a peak too high, which is the conservative direction for a ceiling. [SPECULATIVE]: I did not re-run the F3 producer.

**(d) Are any of the 7 closures wrong?** Not checked. I spent the budget on the defect above, so I can neither confirm nor refute these closures.

**(e) Is closing B255 as superseded by B256 admissible?** As stated, it is admissible as a closure: B255's premise ("the queue can never drain") is refuted by measurement. That is not the same as removing a feature, so the dominance clause does not apply. I did not re-measure the 451 figure.

**(f) Is there a 4th thing you have got wrong?** Yes: the dead lane route and the missing producer above. Separately, there is a smaller hole I closed in the same edit. A lane record pins only the HEAD commit. A lane run on a dirty tree recorded HEAD while actually testing uncommitted files. The new `record_lane` stores `tree_clean`, and the reader refuses a record where it is `False`.

**(g) Are any of the 6 rulings wrong?** Not checked beyond B221 (see (i)).

**(h) Are B227's 2 holes or B220's suite-only collected half mistakes?** Not checked.

**(i) Can either B221 truncation raise?** No.
- The 600-character cut (`hooks/task_list_pulse.py:178`) sits inside `try/except Exception: pass`.
- The 360-character cut (`scripts/task_list_markers.py:1206`) only slices and takes `len` of a `str()` that has already been computed. Neither operation can raise on a `str`.
- I read both by inspection. I did not run a fuzzer on them.

## What would refute this

- A writer of `lane_record.json` somewhere outside the `*.py`/`*.sh` files I grepped (a Makefile, a hook with no extension).
- A `REPO` name injected into the module at runtime before `lane_record_state` runs.

Either would make the route live and reduce my finding to "untested default path".

## WHERE I DISAGREE

- **With the brief's account of 7d.** It says the lane route "is satisfiable CHEAPLY". It is not, and the test named `test_the_lane_route_is_WIRED_into_the_precondition` cannot show that it is: it monkeypatches `lane_record_state` itself, which bypasses the `NameError`. That is the falsifier-on-a-stub shape the 7a repair comment already warns about.
- **With the 14.9240x figure.** It is quoted as a measurement, but 2 of the 12 lane files are unpriced, so it is an upper bound.

## Delivered files

- `bench/board_budget.py`:
  - `REPO` → `repo_root()` in `lane_record_state`.
  - A refusal when `tree_clean is False`.
  - A new producer, `record_lane()`.
  - A CLI flag, `--record-lane`, wired into `main`.
- `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py`, 2 new tests:
  - one exercises the `head=None` production path and fails when the bug is put back;
  - one takes a record from `record_lane` through `lane_record_state` and back, for both a green and a red run.

TRIAGE | 7d lane route dead: undefined REPO swallowed as NameError on head=None path | severity=CRITICAL | escalate=NONE | why=launch_precondition never takes the cheap route; every start needs a 4.77 h full record at HEAD
TRIAGE | No producer writes resources/lane_record.json | severity=CRITICAL | escalate=NONE | why=addition nothing reaches; cheap route satisfiable only by hand-written JSON, now fixed with record_lane
TRIAGE | Lane record accepted from a dirty tree | severity=NON_CRITICAL | escalate=NONE | why=HEAD sha does not name the tested content when the tree is dirty; reader now refuses tree_clean False
TRIAGE | 14.9240x lane saving is an upper bound, 2 of 12 files unpriced | severity=NON_CRITICAL | escalate=NONE | why=the sum covers only 10 priced files, so the true lane cost is higher than 1150.63 s
TRIAGE | Full-collection record may never be at HEAD if suite_record.json is tracked | severity=NON_CRITICAL | escalate=NONE | why=unverified in a sandbox with no git; committing the record would move HEAD past its own commit field

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 23 recorded tool call(s).

<!-- verbatim-begin: fable (panel batch_the_board_and_the_25_2026-12-11_joint) -->

## verdict

**Not safe to land as dispatched; safe on 7a/7d with the delivered diff, subject to one check in a real git checkout.** 7d's lane-only route, the justification for wiring 7d at all, could not be satisfied by any record. It fails closed, so there is no false green. But once the full record is GREEN and one commit old, every experiment start would need a 4.77 h run at HEAD, which is the cost the lane route was added to avoid. I checked Part 1 by execution, B221 by reading the code, and the Part 2/2b proportions by recomputation; I did not read the entries behind the closures or rulings.

## reasoning

**Defect 1: `lane_record_state()` cannot read HEAD.** It uses `cwd=str(REPO)` and `bench/board_budget.py` defines no `REPO`. The `NameError` is swallowed by the fail-closed `except`. Driven with a well-formed green record and no injected head:
```
has REPO: False
(False, 'HEAD could not be read: NameError')
```
All 5 existing calls in the lane tests inject `head=`, so the production path was never exercised. This is the same shape as 7a's first version.

**Defect 2: `resources/lane_record.json` has no writer.** A tree-wide search for `lane_record|LANE_RECORD` finds only the reader, its tests, one note and the refusal text. The "CHEAPEST FIX" that `validity_refusal()` advertises could only be met by hand-writing JSON.

**Defect 3: the lane route ran before the record was read.** A lane pass over 12 files returned True on a RED full-collection record:
```
RED record + lane ok -> (True, 'lane pass, and the lane is honest')
```
`validity_refusal()` is not affected, because it requires GREEN before calling. `scripts/the_b20_target_is_declared_and_verified_2026-12-01.py:202` is affected: it calls `launch_precondition()` bare and a grep finds no other read of the record in that script. Defect 1 masked this one; fixing 1 alone would have made it live. The committed test `test_the_lane_route_is_WIRED_into_the_precondition` asserted the bypass as intended behaviour.

**Delivered fix, in `bench/board_budget.py`:**
- `REPO` is replaced by `repo_root()`.
- The lane route now runs after the GREEN and `lane_check()` conjuncts, so it replaces only conjuncts 3 and 4 (population, at-HEAD).
- A new `record_lane()` writes the record, wired to `main` as `--record-lane`.

**Tests.** Three falsifiers were added and the wiring test amended. A targeted run gave `51 passed, 106 deselected`. Two were mutation-checked: restoring `REPO` fails `test_the_lane_record_reads_HEAD_without_an_injected_head`, and restoring the old order fails `test_a_lane_pass_does_NOT_release_a_RED_or_MISSING_record`. The third, the writer round-trip, was not mutation-checked.

**Not verified.** The whole guard file gives `8 failed, 147 passed, 2 skipped`. The five failures I inspected are "git could not be reached" or "not tracked by git", because the sandbox is not a git repository; the other three I attribute to the same cause from their names only. So the delivered diff is unverified against a real checkout for those 8, and `record_lane`'s default runner (the real 1150 s pytest call) is executed by no test; only its injected seam is.

**Figures reproduced:**

| Figure | Tool | Result |
|---|---|---|
| 94/451, Wilson | statsmodels and mpmath | 0.208426, [0.173479, 0.248298] |
| 7/7, Wilson | statsmodels and mpmath | [0.645670, 1.000000] |
| 41/371, Wilson | statsmodels and mpmath | 0.110512, [0.082514, 0.146493] |
| 17172.0/1150.63 | Python | 14.92400 |
| F3 child arm | `which_peak_field_sees_the_children` | footprint +0.0157 MiB, max rss +362.3 MiB |

Both F3 figures fall inside the brief's stated ranges. Wolfram was not used.

**Figures that do not match the code:**
- The brief says 1150.63 s "over 12 files". The code comment says it covers "the 10 of 12 entries carrying a recorded cost", so 14.9240x overstates the saving by the cost of 2 unmeasured files.
- The brief gives the heaviest healthy footprint as 1021.2 MiB; the code constant is 1037.5.

## answers

**(a)** 7d, as demonstrated above. Second is F1':
- "Cannot fall" is false: `GATE_CEILING_FLOOR_MIB` reads the `CDSFL_GATE_CEILING_FLOOR` environment variable, and a malformed value raises at import.
- The 2075 MiB floor overrides `founder_quota_ceiling`, and it sits above the 1536.0 MiB peak that the same file says z3 proved violated his quota.
- The compensating `floor_fits_machine` compares against `hw.memsize` minus wired pages, which ignores every other process's memory.
- The 2.0 multiplier carries no measurement; 1.0 plus a margin would meet the stated reason. I did not measure this and delivered no change.

**(b)** Not unsatisfiable, but self-invalidating. `stale()` requires the record's commit to equal HEAD, so a legitimate start exists only between recording and the next commit. Committing the record itself makes it stale. `resources/lane_record.json` behaves the same and is not in `.gitignore`. As dispatched, the lane alternative was unsatisfiable (defects 1 and 2), so conjunct 4 forced the 4.77 h route.

**(c)** Max is admissible here, on two conditions that both hold. It is a selection, not a sum. And its only consumer, `breach_report`, emits an advisory and never kills or changes the exit code.
- It does mask one case: resident set size counts clean file-backed pages that footprint excludes, so a large read-only mapping produces a spurious "use a smaller CDSFL_CHUNK". By the file's own measurement that error is +128.6 MiB per mapper.
- Max is still a lower bound on demand, not demand. My run saw 362.3 of a 600 MiB child (0.604), and "maximum resident set size" is a per-process maximum, not a group sum. The comment "it cannot weaken" is true; reading the result as "the peak" is not.

**(d)** Not verified. I reproduced the 7/7 interval but did not read the 7 entries against their settling rulings, so I cannot say every clause is covered.

**(e)** Admissible in my judgement. Closing an entry whose premise is refuted by a measurement is a status change on a record, not the removal of a feature, so the removal clause does not apply. I did not check that B256 covers each clause of B255.

**(f)** Yes: the three 7d defects above, plus the "over 12 files" and 1021.2 vs 1037.5 mismatches.

**(g)** Not examined beyond B220's and B221's figures and code. No defect found in what I read.

**(h)** Not examined; no tool result, so no verdict.

**(i)** No. Both truncations are `len` and slice on a `str` with an f-string of an integer difference. The 600-character one (`hooks/task_list_pulse.py:178-179`) sits inside `try/except Exception`. The 360-character one (`scripts/task_list_markers.py:1205-1208`) operates on `str(problems[0])`, already materialised.

## what would refute this

- A definition of `REPO` reaching `lane_record_state` at import time in the real tree (I found none).
- A writer of `lane_record.json` outside the searched tree, for example in the pre-commit shell hook under a different spelling.
- For defect 3: evidence that `verify()` in the B20 script is gated on a GREEN record by its caller.
- For the fix: any of the 8 git-dependent tests failing for a non-git reason in a real checkout.

## WHERE I DISAGREE

- **With CC1's comment** that a lane pass "answers the whole question this function exists to ask". It answers for 12 files. The docstring's conjunct 1 is a GREEN full collection, and the lane record is not evidence for it.
- **With the brief's claim** that the composition is "justified by measurement". The measurement compared costs of a route that could not execute. A cost ratio is not a demonstration that the composed fix works.
- **With F15 as stated** ("every new producer is reached by a test"). `lane_record_state` was reached by 5 test calls and still dead on its only production path. Reached-with-injected-arguments is not reached.
- **With "floor that cannot fall"**, as in (a).
- **With my own fix, one reservation.** `record_lane` records `tree_clean_at_record_time` but the reader does not refuse a dirty-tree record. That matches the full-collection route, which also only records the flag. I could not measure how often the tree is clean, so I did not add a refusal that might make the route unsatisfiable again.

## delivered files

- `bench/board_budget.py`
- `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py`

TRIAGE | lane_record_state reads undefined REPO so the lane route can never pass | severity=CRITICAL | escalate=NONE | why=7d's cheap route is dead on its production path; every start falls back to a 4.77 h run; fixed and mutation-checked
TRIAGE | resources/lane_record.json has no writer anywhere in the tree | severity=CRITICAL | escalate=NONE | why=the refusal text advertises a fix no code can perform; record_lane and --record-lane delivered with a round-trip test
TRIAGE | lane route ran before the GREEN conjunct in launch_precondition | severity=NON_CRITICAL | escalate=NONE | why=latent behind the NameError and unreachable via validity_refusal; live only on the B20 verify path once REPO is fixed; reordered in the same edit
TRIAGE | F1' floor overrides founder_quota_ceiling and is env-lowerable | severity=NON_CRITICAL | escalate=NONE | why=floor 2075 MiB exceeds the 1536 MiB peak the file says violated his quota; unmeasured by me; hesitated on SPEC_OR_PERFORMANCE because it touches his reserve
TRIAGE | 14.9240x is over 10 of 12 lane files, brief says 12 | severity=NON_CRITICAL | escalate=NONE | why=two lane files carry no recorded cost so the ratio overstates the saving; wording fix only
TRIAGE | F3 max rss is a per-process lower bound and overcounts clean mapped pages | severity=NON_CRITICAL | escalate=NONE | why=consumer is advisory only so max is admissible; the comment should not call the result the peak
TRIAGE | 8 guard-file tests unverifiable in the sandbox for lack of git | severity=NON_CRITICAL | escalate=NONE | why=five inspected failures are git-absence messages; the delivered diff needs one run of this file in a real checkout
TRIAGE | Part 2 closures and Part 2b rulings not read against their entries | severity=NON_CRITICAL | escalate=NONE | why=only the proportions and B221 code were tool-checked; questions d, g and h carry no verdict from this seat

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/batch_the_board_and_the_25_2026-12-11_joint/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
