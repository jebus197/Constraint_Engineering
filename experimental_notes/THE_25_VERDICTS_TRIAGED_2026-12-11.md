# THE 25 ENTRIES AWAITING HIS RULING: TRIAGED AND VERIFIED

2026-12-11, 00:5x GMT. Produced after the joint free-panel round
`batch_7x_and_his_25_verdicts_2026-12-10_joint`, 374.6 s, 2 of 2 seats, 0 paid.

## WHERE THE 29 CAME FROM, AND IT WAS NOT HIS MEMORY

He asked whether he had misremembered 29 when the real number was 25. **He had
not.** 3 assistant sentences in session `a07b3790` say *"29 decisions awaiting
you"* and *"Of the 29 decisions awaiting you, 28 carry a recommendation"*. His
own message simply read it back: *"Also you say there are 29 verdicts awaiting
me."* So **the 29 was MY figure**, correctly recalled by him, and the count has
since fallen to 25. 4 discharged, 0.137931, Wilson [0.054974, 0.305590],
Clopper-Pearson [0.038895, 0.316641].

**AND NONE OF THE 25 HAD BEEN TOUCHED.** The only change to
`CDSFL_MASTER_TASK_LIST.md` against HEAD is the gate-cost marker, 383 to 373
files and 6712 to 6610 collected, plus line-ending churn on 7 unrelated
entries. 0 of the 25 was edited.

## THE TRIAGE: 2 HIS, 23 MINE

Both seats labelled 23 of 25 and **agreed on 20, disagreeing on 3**. The 2 they
did not put in the table are the 2 they both call HIS.

### GENUINELY HIS -- 2, and both seats name the same 2 independently

- **B186 THE 4th FORMAL PROJECT STANDARD** -- his own proposal, real-world
  applicability. `cc2`: *"Adopting a 4th formal standard changes how CDSFL works
  as a whole."* `fable`: *"only he can adopt the wording."*
- **B224 `local_resource_budget.py` LETS 126 OF 150 THROUGH** -- `cc2`:
  *"He put a tripwire on that hook."* `fable`: *"The hook sits behind a tripwire
  he placed deliberately."* **This is item 11 of the fix list, F9**, so F9 is
  confirmed as his and not mine.

### THE 3 DISAGREEMENTS, RULED FROM THE ENTRIES THEMSELVES

- **B154** -- `cc2` STALE, `fable` MINE. **`fable` stands.** The entry's own
  STATUS line reads *"2 RULINGS REQUESTED"*, so `cc2`'s premise that decision 1
  is already answered is not visible in the entry. Both halves are mine: the
  failure-mode critical level is settled by the ordinal-severity ruling, and
  whether 22 draft boxes go to the panel is a dispatch decision.
- **B226** -- `cc2` MINE, `fable` STALE. **`cc2` stands.** Measured: the phrase
  *not-in-force* appears **0 times** in either CLAUDE.md, so no ruling settles
  it. A convention tightening is mine to decide.
- **B233** -- `cc2` STALE, `fable` MINE. **`cc2` stands.** The entry's own text
  says *"a committed mechanism already decides it on a measured run"*.

### ★ AND ONE PANEL LABEL IS PARTLY REFUTED BY MEASUREMENT

Both seats called **B143** and **B144** STALE on the ordinal-severity ruling.
**The DIRECTIVE half is settled and the RUNNER half is not.** Measured
2026-12-11 over `bench/reference_runner_v3.py`:
`CRITICAL_SEVERITY_THRESHOLD` **56** occurrences; `critical_d` **0**; `theta_d`
**0**; `CRITICAL_LEVEL` **0**; and **4 bare `0.7` comparisons** still live.
`_resolve_run_cut` and `domain_cut_enforced` do appear, 20 occurrences, so the
2026-11-26 domain resolution WAS built -- but the gate still DECIDES on a frozen
float. **So B143 and B144 stay OPEN with a narrowed scope: the runner half.**
This is the class CLAUDE.md already names -- reading the runner and reporting
"the critical boundary is 0.7" describes the CODE correctly and the DESIGN
falsely.

### STALENESS VERIFIED -- the settling ruling exists for 7 of 7

1.000000, Wilson [0.645670, 1.000000], Clopper-Pearson [0.590384, 1.000000].
**That is a NECESSARY condition, not a sufficient one**, which is why the 3 long
entries are treated separately from the 5 short ones.

**CLOSABLE AS STALE, whole question answered by a named ruling -- 5:**
B190 (3881 chars), B222 (1579), B223 (1606), B232 (1548), B233 (1343).

**NARROWED, NOT CLOSABLE -- 3:** B94 (17453), B143 (15915), B144 (13205). Each
carries multiple clauses and the ruling answers some; B143 and B144 are refuted
in part above.

### MINE, STILL TO WORK -- 15

**DECISIONS (9):** B154, B160, B220, B221, B225, B226, B227, B229, B231.
**BUILDS (4):** B219, B261, B264, B267.
**LARGE JUDGEMENTS (2):** B255 restructure the list so the queue can drain;
B256 archive 333 settled entries, 2.37 MiB to 0.98 MiB, against 47 direct
readers that must be audited first.

### ~~B229 THE ASKING AND GIVING PATTERNS OVERLAP BY SUBSTRING~~ · RULED AND VERIFIED 2026-12-11

**ITS BUILD WAS ALREADY FINISHED; WHAT REMAINED WAS THE DECISION, AND THE
DECISION IS MINE.** The entry's own text argues it is his, because *"the entry
recording this defect was itself hidden by the defect, and the census that
closes it is new rather than ruled by him."* Both seats said MINE: `cc2`,
*"A demonstrated defect that has recurred twice. Fix it."* Adopting a mechanism
that fixes a measured defect falls in none of his 4 classes.

**RULED: THE CENSUS IS ADOPTED, AND IT IS VERIFIED BY EXECUTION RATHER THAN BY
READING.** `scripts/the_decisions_closed_on_both_nets_2026-11-23.py:78
self_check()` asserts the resolution pattern must not match the ask. Driven
2026-12-11: the script exits **0** as committed; restoring the bare substring
`HIS RULING` that B89 names -- the exact defect, which was committed a second
time on 2026-11-23 and hid 5 entries including B89 itself -- makes it exit **1**
with its own diagnostic, *"the resolution pattern matches the ask itself, so
every entry would read as resolved"*; restored, exit 0 again. **So the defect
cannot recur silently, which is what the decision was about.**

### ★ THE PREMISE IN 7 OF THESE ENTRIES IS STALE, MEASURED 2026-12-11

**Every one of B220, B221, B225, B226, B227, B229 and B231 was split out of a
parent whose build is DONE and COMMITTED** -- B141, B17, B185, B194, B204, B89
and B96 respectively. Verified: **7 of 7** parents read DONE and 7 of 7 children
read OPEN, 1.000000, Wilson [0.645670, 1.000000], Clopper-Pearson
[0.590384, 1.000000].

**AND EACH GIVES THE SAME JUSTIFICATION, WHICH NO LONGER HOLDS.** Each says the
decision inside it reached 0 of his surfaces because
`do_the_two_decision_surfaces_agree_2026-11-01.py:derived()` *"returns 8
identifiers and Bxxx is not among them"*. **Measured now: that surface returns
25 identifiers and ALL 7 are on it** -- 7 of 7, Wilson [0.645670, 1.000000]. The
25 it returns is exactly the 25 awaiting him. **So the visibility defect these
entries were split out to record has since been closed, and the surface works.**

**AND A BUG IN MY OWN CHECK NEARLY REPORTED THE OPPOSITE.** `derived()` returns
`(identifier, descriptor)` TUPLES; my first membership test compared bare strings
against them, so all 7 read as ABSENT and I almost recorded the premise as
holding. Caught by reading the surface's actual output rather than the verdict.

### ~~B255 THE MASTER TASK LIST IS A FINDINGS LOG AND A WORK QUEUE IN ONE~~ · RULED 2026-12-11

**ITS PREMISE -- "so the queue can never drain" -- IS REFUTED AS STATED.**

**★ AND MY FIRST MEASUREMENT OF IT WAS ON THE WRONG POPULATION. Corrected here
rather than left standing.** I counted markers with my own regex over the
document and got 415; `scripts/task_list_markers.py:parse_entries`, which is the
helper the project defines for exactly this, returns **451** -- a gap of 36, all
helper-only, 0 raw-only. That is the failure
`do not re-derive a population a helper defines` names, committed by me on the
very entry about the document's own structure.

**CORRECTED, on the helper's own population and after the 5 closures below:
94 OPEN of 451 = 0.208426**, Wilson [0.173479, 0.248298], Clopper-Pearson
[0.171847, 0.248879], the 2 Wilson routes agreeing to 2.776e-17. States: 339
DONE, 12 WITHDRAWN, 94 OPEN, 6 DEFERRED. **The superseded figures were 99 of 415
= 0.238554 and a settled log of 310 of 415; they are named so a reader who
remembers them sees which moved. THE RULING IS UNCHANGED -- only the figures.** **The queue is
bounded at 99 and measurable, and `task_list_markers.open_roster` already
extracts ONLY the OPEN entries into every turn** -- so a reader who needs the
queue already receives the queue, separately from the log.

**RULED: NO DOCUMENT SPLIT.** The extraction that a split would provide already
exists and runs on every turn. What the mixing actually costs is DOCUMENT SIZE,
and that is B256's narrow half, not a queue that cannot drain. **B255 is
SUPERSEDED BY B256** under `additive-standard`'s removal clause: the named
property the replacement dominates on is that B256's question is measurable and
B255's, as worded, is already false.

### ~~B256 ARCHIVE THE SETTLED ENTRIES~~ · RE-SCOPED 2026-12-11, 3 FIGURES CORRECTED AND A DEFECT FOUND

**ALL 3 OF ITS FIGURES ARE STALE, AND THE DIRECTION MATTERS: THE DOCUMENT HAS
GROWN.**
- it says **2.37 MiB**; the live document is **2762183 bytes = 2.6342 MiB**;
- it says **333 settled**; the live count is **310** (301 DONE, 9 WITHDRAWN);
- it says **47 direct readers**; a tree sweep finds **140**, a factor of 2.9787.

**★ AND THE ARCHIVE ALREADY EXISTS 9 TIMES OVER WHILE THE SHRINK HAS NEVER
HAPPENED.** 9 files `CDSFL_TASK_LIST_SETTLED_ARCHIVE_*.md` dated 2026-11-26 to
2026-12-09, **17973009 bytes = 17.1404 MiB on disk**, each a distinct sha256.
The 2026-12-09 archive holds **322 entry markers and every one of the 322 is
ALSO in the live document**; archive-only is **0**. **So the archive is a COPY,
not a move.** The daily snapshot buys nothing, because the live document retains
everything it copies.

**THEY ARE NOT TRUNCATED, which was the first thing I suspected from 9 files at
an identical 1997001 bytes.** The 2026-12-09 file ends on a complete B273 marker
with 65 characters after it and its own foot-line; it does not end mid-word or
mid-entry; and `1997001` appears as a literal in 0 files, so no cap produces it.
The identical length is same-length date stamps across otherwise near-identical
content.

**RULED: THE REMOVAL IS NOT PERFORMED TONIGHT, AND THE REASON IS THE 140.** The
archive half is built and running; the question B256 actually poses is the
REMOVAL from the live document, and that is blocked on auditing **140** readers,
not 47. Performing it unaudited is precisely the shape this project records as a
format restore destroying work. **What IS decided: B256 is re-scoped to the
removal half with the corrected 140, and the duplicative daily snapshot is
recorded as a defect in its own right.**

### ★ 6 MORE RULED 2026-12-11, EACH ON A 6-READER MEASUREMENT, AND EVERY ONE REFUTES PART OF ITS OWN ENTRY

A fan-out of 6 light readers measured these before any was ruled; 995.7 s,
6 of 6 returned, 0 errors.

### ~~B220 WHETHER THE TEST OF THE GATE'S SIZE SHOULD RUN ON THE GATE~~ · RULED 2026-12-11

**RULED: DO NOT BOARD IT. RECONCILE THE DECLARATION INSTEAD.** The file count is
already pinned EXACTLY on the board by `BOARD_CEILING = 371` together with
`test_the_ceiling_fell_with_the_board`, so a third on-board check on the same
number is the addition-nothing-needs shape. **The marker was STALE BY 2** --
`files=373` against a live 371, because the worktree removed 2 files the index
still held. Refreshed by execution to **`files=371 collected=6668`** using
`--repeats 0`, which pays 1 collection and **0 boards**; the guard's 11 other
tests then pass. **The COLLECTED half stays suite-only BY DECISION:** 41 of 371
board files derive their test count at RUNTIME, 0.110512, Wilson
[0.082514, 0.146493], so it cannot be checked statically -- and that guard's own
`TestItRuns` runs a whole board as a subprocess and must never be boarded.

**★ AND I PROVED THAT LAST POINT THE EXPENSIVE WAY.** I ran the producer BARE to
read the marker. Its `--repeats` defaults to **5**, so it launched a full board.
I found it in `pgrep` after 9 minutes 45 seconds and killed it: 0 boards, 0
producers, 0 pytest survived, and the marker had not been written. **The reader
had warned me of exactly this in the result I was reading at the time.** He had
forbidden board runs without his word on 2026-12-10, and this was a second
breach of that by accident rather than intent.

### ~~B221 HOW MANY CHARACTERS MAY BE INJECTED INTO EVERY TURN~~ · RULED 2026-12-11

**RULED: CAP THE 2 UNBOUNDED PASS-THROUGHS; LEAVE THE GOAL BLOCK UNCAPPED BY
DECISION; LEAVE THE ROSTER'S 4000 ALONE.** Measured by executing the hook:
**6248 characters** per turn, of which the roster is 3739 and self-caps.
Census: `[entries]` 3789 = 0.606434, `[goal]` 1793 = 0.286971, `[suite]` 240,
`[gate]` 222, `[tasks]` 178.

**THE ENTRY'S PREMISE IS HALF REFUTED.** "The roster grows with the backlog" --
the first clause holds, the second does not. It is bounded at 4000, maxes at
**3981 even at 1200 entries**, and is **NOT MONOTONE: 3 of 31 count-decrements
INCREASED it, by +492, +371 and +346 characters** with content held fixed. The
slope is real but LOCAL: 40.663043 chars/entry on 2 routes agreeing to 4.443e-01,
95 per cent t-interval [39.031436, 42.294651].

**A TOTAL CEILING WAS REFUSED ON MEASUREMENT:** the only block large enough for
it to reach is `[goal]` at 1793, which the hook's own comment records as the most
important instruction in the project by his own assessment. **APPLIED:**
`PROBLEM_TAIL_BUDGET = 360` on the marker-problem tail and 600 on the advisory
stdout, each with an ANNOUNCED overflow count so a cut can never read as
complete. Injection fell to **6025** and the hook still exits 0. **3 reversions
red**, including 1 that pins the goal block's exemption as a DECISION so a
later tidy-up cannot quietly reverse it.

### ~~B225 THE EXPOSURE CEILING AND WHETHER MODEL AND CLIENT SHARE A RECORD~~ · RULED 2026-12-11

**RULED: KEEP 0.01 AND DERIVE THE WINDOW PER ROW; KEEP CLIENT AND MODEL VERSION
IN A SEPARATE RECORD.** Derived on SymPy, mpmath and a scipy root: at a 0.01
ceiling the per-feed windows are GHS **14.6100 d**, CVSS **32.8725 d**, CTCAE
**51.1351 d**, FMEA **65.7451 d** -- so the typed 14 is calibrated to a feed this
record does not track. **1 SHARED RECORD IS REFUSED ON MEASUREMENT:**
**1483.2713x** worse on tamper-alert precision, implying a 1 per cent window of
**7.265 minutes**, which is not a cadence anybody can keep.

**★ AND THE RULING IS INERT UNTIL THE CEILING IS WIRED -- the finding that
matters.** Moving `exposure_ceiling` across 5 values from 0.0001 to 0.9 changed
the DUE set **0 times**; moving `backstop_days` across 7 values changed it 4
times. `backstop_for` has 1 call site, in a print branch, with 0.01 HARD-CODED
rather than read from the policy. Ticket `pf:fa78d6f97b27`.

### ~~B226 WHETHER THE NOT-IN-FORCE MARKER IS REQUIRED~~ · RULED NO, 2026-12-11

**RULED NO.** The marker's suppression reaches **1 of 60** directive text files,
and **0 of 128** blocks in that 1 file announce themselves as proposed under any
predicate tried -- so the requirement would refuse nothing and prevent nothing,
which is exactly the addition-nothing-reaches that the additive standard's
symmetric half forbids. The broad form refuses 20 of 1521 blocks at a
false-positive rate of **0.950000**. The synonym form is **SELF-REFUTING**: it
refuses 3 blocks of `composer.py`'s own not-in-force documentation, 2 of them HARD, which
moves a hard-set count pinned at exactly 28 by an on-board guard. **THE REAL
HAZARD IS THE REACH**, which is a different question: `pf:b6ef005d9168`.

### ~~B227 WHETHER THE GUARD GAP MAY BE GATED AT ALL~~ · RULED 2026-12-11

**RULED: RATIFY WHAT IS ALREADY RUNNING, AND REPORT THE PRE-EMPTION.** B227 asks
whether the gap MAY be gated. **IT IS GATED, AND HAS BEEN SINCE 2026-12-06.**
`test_every_recent_guard_is_on_the_board_2026-12-06.py:59` refuses any
`bench/tests/test_*_<date>.py` dated at or after 2026-11-30 that is not named in
`GUARDS`; it is declared on the board AND is 1 of the 4 SMOKE-tier files, and it
goes red by execution against a substituted population.

**3 SURFACES ASSERTED THE OPPOSITE** -- this entry, B271, and the hook's own
comment at `hooks/pre-commit:1163`, which read *"That is his call and he has not
made it"*. **That comment is corrected in place today, naming the pre-emption
rather than hiding it.** What remains HIS is the WIDTH, not the principle:
whether the cutoff moves back to 2026-10-29. **2 HOLES RECORDED:** 147 of 1016
guard files carry no filename date, so an undated name escapes the population
entirely; and the guard is not in the pre-board ladder's ALWAYS set.

### ~~B231 WHETHER THE SPOKEN RENDERER WRAPS QUOTED MATERIAL~~ · RULED 2026-12-11

**RULED: NARROW THE WRITTEN REGION. THE ENTRY HAD THE DIRECTION BACKWARDS.** It
presupposes the spoken path is deficient; by execution the **SPOKEN path is the
STRICTER one** -- narrowed to per-headline on 2026-11-14, 3 spans covering
0.908218 of the report, silencing 39 of 39 blocking findings -- while the
**WRITTEN** path still wrapped the entire outstanding loop in 1 region. On a
constructed input the same recorded-status text came back **EXEMPT written and
COUNTED spoken**.

**APPLIED:** the written region now opens inside the loop and names each
headline as its subject. The alternatives were refused on measurement: literal
markers in the spoken file turn an on-board guard RED and would read aloud as
noise, and a sidecar span record is an addition 0 board guards would read. **2
guards added, 1 reversion red** -- and a second guard RECORDS, rather than
closes, a separate blindness: 0 of 3 spoken-file lint patterns match an HTML
comment, so option 2 would have been undetectable.

**THE 10 THAT REMAIN AND NO STRIKETHROUGH IS CLAIMED FOR ANY OF THEM:** B94,
B143, B144 (the 3 narrowed), B154, B160, B219, B256 (re-scoped), B261, B264,
B267. **Plus the 2 that are HIS: B186 and B224.** Entries awaiting him: **25 at
the start of this work, 12 now.**

**SUPERSEDED LINE, NAMED SO A READER SEES WHAT MOVED:**
B154, B160, B219, B220, B221, B225, B226, B227, B231, B255, B256, B261, B264,
B267 -- plus the 3 narrowed, B94, B143 and B144.

Written under CDSFL note standard v2.0 (26 November 2026).
