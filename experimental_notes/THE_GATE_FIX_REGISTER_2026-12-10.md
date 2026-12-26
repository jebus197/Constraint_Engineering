# THE COMMIT-GATE FIX REGISTER — 2026-12-10

**WHY THIS FILE EXISTS.** His instruction of 2026-12-10: *"enumerate each fix
proposed by you and/or the panel, and we will work through applying one fix at a
time. The hope is that by applying fixes sequentially in this way, you won't tell
me (or simply narrate) what a fix is, without actually applying it."*

**HIS CRITICISM IS CORRECT AND IT IS MEASURED, NOT CONCEDED.** Across the session
of 2026-12-10 up to 15:10 GMT, **0 tracked files were modified** — checked by
`git diff --name-only HEAD` filtered on modification time after the session start.
Every individual reason was defensible (he had said `d`; my own candidate
instrument failed its validation) and the net outcome was still nothing applied to
the tree on the project's primary blocker. The sequencing he proposes closes that
directly.

---

## THE ONE AMBIGUITY IN HIS INSTRUCTION, NAMED RATHER THAN SILENTLY RESOLVED

*"one fix at a time"* supports 2 readings that differ by **16.4 hours of his
machine**, so it is named here under `orchestrate-the-founder-too` rather than
guessed at. Producer: `one_fix_at_a_time_cost_20261210.py`.

- **READING A — apply 1 fix, COMMIT it, then the next.** The gate is paid per fix.
  Measured over 185 determinate ledger rows: mean pass **2730.605405 s =
  45.5101 min**, 95 per cent t-interval [2463.579388, 2997.631423] s; refusal rate
  **108 of 185 = 0.583784**, Wilson [0.511754, 0.652405], Clopper-Pearson
  [0.509183, 0.655655]. So **E[passes to land 1 commit] = 2.402597** (NumPy and
  SymPy agreeing exactly) = **1.822374 h**, Wilson-derived [1.553523, 2.182141] h.
  **10 fixes = 18.2237 h.**
- **READING B — apply 1 fix, VERIFY it with its own targeted check, then the next; 1 commit for the agreed batch.** **1.8224 h**, rising only to **2.0623 h** even
  if all 10 targeted checks are as heavy as the single heaviest gate file measured
  (86.37 s).

**READING B IS ADOPTED, because his own ruling selects it.**
`commit-after-a-batch-not-after-a-fix`, 2026-11-10, verbatim: *"The biggest time
saving will come from running a commit after an agreed batch of work has been
completed, rather than after every fix."* Reading B delivers exactly what he asked
for — each fix APPLIED and VERIFIED in turn, never narrated — at 1 tenth the cost.
**If he wants Reading A anyway, that is his call and it will be followed; the
16.4 h is stated so the choice is informed.**

---

## THE PREDICAMENT, IN ONE PARAGRAPH

The commit gate is 373 declared check files, 6610 tests, run in 63 chunks of 6
under an RSS watchdog. It takes **108.89 min** when it completes and **refuses
0.583784 of the time**. On 2026-12-09 it was paid 9 times for 1 landed commit:
**0.690855 of all gate time that day bought nothing** (318.8 of 461.5 min) and 203
of 287 chunk executions were re-runs. A repair invalidates every banked chunk at
once, because the validity key is a single global digest. And the watchdog decides
on a quantity that does not track real memory demand, so it kills healthy chunks.
**Nothing about the project's science is broken. The instrument that certifies it
is.**

---

## THE REGISTER

Status values: **READY** (can be applied now), **BLOCKED** (waits on a named
answer), **VERIFY-FIRST** (its premise may be stale).

### F1 — THE CEILING'S BASE IS A VOLATILE SNAPSHOT · READY · apply first

**Defect.** `cap = min(RSS_FRACTION * head, founder_quota_ceiling(head))` with
`head = free + inactive` from `vm_stat`. That base is pages the OS has not yet
reclaimed, not what it can reclaim. It moved **1.288296x** between 2 passes 2 hours
apart on identical files.

**Evidence it bites.** Pass 11: head 1732.5 -> cap 1039.5 MiB, worst demand 943.4,
63 of 63 chunks complete. Pass 12: head 1344.8 -> cap **806.9 MiB, genuinely below
the 943.4 MiB worst demand**, 5 chunks killed, commit refused. Measured against the
allocatable pool (`hw - wired - non-gate RSS` = 3718.2031 MiB), the formula
under-reads by **3.849632x**.

**Fix.** Derive the base from the allocatable pool rather than from `free +
inactive`, keeping his reserve subtracted. Under his authorisation of 2026-12-10 the
split is gate **1946.0 MiB** (2x worst measured demand) and his share **3466.0 MiB**
(8.0586x his measured need of 430.1 MiB), z3 `sat`, arithmetic cross-checked.

**His reserve was never the binding constraint:** on pass 12 the fraction gave
806.9 and his quota gave 914.7, so his share was slack by 107.8 MiB and is 0.052502
of the machine. Raising the ceiling costs him nothing.

**Targeted check.** A new case asserting the derived cap exceeds the worst recorded
demand at both recorded bases, plus a reversion that puts the old base back and
goes red. **Falsified if** the pool-derived base is itself unstable across passes —
measure it twice before adopting.

**Blast radius, traced.** `founder_quota_ceiling` has 3 call sites in
`bench/tests/test_cy_is_mechanical_2026-12-01.py` (:331, :337, :361);
`hooks/pre-commit:1632` comments on the chunker exiting 2 when the ceiling sits
below the expected peak. `test_the_board_ceiling_only_falls_2026-12-08.py` is
**NOT** implicated — its `BOARD_CEILING = 382` counts guard FILES, not memory.

---

### F2 — THE WATCHDOG DECIDES ON A MIS-MEASURING INSTRUMENT · BLOCKED on panel Q1

**Defect.** `group_rss_mib` (`scripts/chunked_suite_2026-11-30.py:841`) sums
`ps rss` across the process group. macOS charges a shared page to every process
mapping it, so the sum grows at about **106 MiB per child** for children with
identical imports while real commitment does not.

**3 instruments disagree by 2.196x on 1 file:** `/usr/bin/time -l` peak
**443.0 MiB**, summed RSS **621.8 MiB**, summed `ri_phys_footprint`
**973.0 MiB**. The gate killed that file at a summed-RSS reading of 846.0 MiB.

**MY CANDIDATE FIX FAILED ITS OWN VALIDATION AND IS NOT PROPOSED.** A group
footprint instrument beat summed RSS on a light file (error 0.052784 against
0.558563) and LOST on the heavy one (1.196584 against 0.403639), because I
validated it against `peak`, which is itself blind to children.

**Blocked on:** which quantity is a chunk's real demand, and how it is measured
live against a ground truth that is not itself question-begging. This is panel
Question 1 and nothing else in F2 can be built until it is answered.

---

### F3 — `peak` IS PARENT-ONLY AND NOTHING SAYS SO · READY · zero risk

**Defect.** The runner records `/usr/bin/time -l`'s "peak memory footprint" as
`peak`. Tested directly: a child allocating 600 MiB moved that figure by
**+0.0 MiB**. And **151 of 373 gate files spawn subprocesses = 0.404826**, Wilson
[0.356227, 0.455365], Clopper-Pearson [0.354601, 0.456573].

**Consequence already realised.** I read `peak` as "true peak" and told him twice
that a kill was spurious and that a ticket was mislabelled. Both **withdrawn**. The
field's name invited the error and nothing in the code warned against it.

**Fix.** Rename or annotate the field so it reads as parent-only, and say so in the
emitted log line. Purely additive, no behaviour change, and it stops the next
reader repeating my mistake.

**Targeted check.** Assert the emitted line names the limitation, with a reversion
that removes it and goes red.

---

### F4 — THE RESUME'S VALIDITY KEY IS ONE GLOBAL SCALAR · BLOCKED on panel Q3

**Defect.** `scripts/suite_record.py:545 source_digest()` returns 1 16-hex value
over HEAD plus every changed path's content plus every out-of-tree input. Every
banked chunk outcome is keyed to it, so a repair invalidates all 63 at once.
`resume_is_recordable()` (`scripts/chunked_suite_2026-11-30.py:601`, consumed at
:1162) then correctly discards a resume above chunk 1.

**A diff-derived key is refuted, measured:** **54 of 63 chunks = 0.857143**, Wilson
[0.750254, 0.922981], Clopper-Pearson [0.746059, 0.932537], hold a check that builds
its subject set at RUNTIME, so no diff can say which are unaffected. Committed
producer: `scripts/can_a_resumed_suite_be_recorded_2026-12-06.py`.

**An OBSERVED read-set key is not defeated by that** and z3 returns `sat` for it.

**HARD CONSTRAINT FOUND BY TRACING, AND IT CHANGES THE FIX.** `source_digest` is
not the gate's private key: `bench/confer_maths_panel_2026-09-05.py` uses it for
`stale_stamps`, the C1 churn bound, and 3 committed checks assert on it.
**A per-chunk key must be ADDED beside it, never replace it.** Had I not traced
this I would have silently changed what bounds churn.

**Blocked on:** whether an observed read-set is sound and what breaks it. Panel
Question 3.

---

### F5 — CHUNKS ARE FIXED GROUPS OF 6, IGNORING COST · READY · low value

**Defect.** `chunks = [files[i:i + CHUNK] for i in range(0, len(files), CHUNK)]`
(`scripts/chunked_suite_2026-11-30.py:1131`). **No test is ever cut in half — the
unit is a whole file** — but per-file cost is extremely unequal: of 23 files
measured individually, median 65.1 MiB and max **812.8 MiB**, max/median
**12.485407**, Gini 0.501035. Chunk 42 held 5 files at 54.8 to 109.2 MiB in the
same process as one at 812.8 MiB.

**Fix.** Bin-pack by measured per-file cost instead of by count. `chunk_size_for_peak`
already exists and feeds the previous chunk's peak forward.

**Honest value, which is why this is not first.** Best possible ceiling reduction is
**1.160679x = 13.8435 per cent**, and the ceiling must still clear the worst single
file whatever the packing. **STATED LIMIT:** only 23 of 373 files are measured
individually, so 812.8 MiB is a FLOOR on the true worst file and 13.84 per cent is
an UPPER bound on the gain.

---

### F6 — BOOKKEEPING CHECKS EXECUTE PRODUCERS OVER THE LIVE RECORD · READY · biggest win

**Defect.** Gate cost is extremely concentrated — Gini **0.876650**, with 50 per
cent of attributed time in **8 of 308 listed files = 0.025974**. **7 of those 8 are
project bookkeeping**, not experimental machinery:

| s | file |
|---|---|
| 1040.28 | `test_the_census_counts_only_his_writing_2026-11-04.py` |
| 549.90 | `test_the_parked_file_regenerates_without_losing_him_2026-10-17.py` |
| 405.34 | `test_no_ruling_is_dropped_for_being_short_2026-10-17.py` |
| 311.40 | `test_his_annotations_arrive_with_their_context_2026-11-06.py` |
| 305.66 | `test_the_census_producer_actually_runs_2026-11-04.py` |
| 231.39 | `test_tonights_two_producers_run_2026-11-09.py` |
| 200.11 | `test_a_response_is_not_a_ruling_2026-11-09.py` |

Together **3044.08 s = 50.7347 min**, **0.482044** of attributed time and
**0.465935** of wall-clock. **0.249034 of their cost is pytest `setup`** — producers
shelling out over the whole live corpus.

**Fix.** `P2 IMPACT-ANALYSIS-ON-SEALED-FIXTURES` from
`bench/development_standard.py`: these read FIXTURES, not the living record. Plus
`P5 BOOKKEEPING-IS-A-LINTER`. Both already named in that module and both
**UNENFORCED**.

**What it buys.** A pass falls from **108.89 min to 58.15 min**, speedup
**1.872432x**.

**NOTHING IS DELETED.** Every assertion stays in the collection, which is what the
additive standard requires.

---

### F7 — THERE IS NO MILESTONE LANE · READY · enables F6 cleanly

`P4 QUARANTINE-NEVER-DELETE` is named in `bench/development_standard.py` and
UNENFORCED. A slow check moves to a separate lane, stays in the full collection, and
stops being paid for on every commit. A separate lane is what makes his question
answerable **without culling anything**.

---

### F8 — THE PER-CHECK COST TABLE · VERIFY-FIRST · its premise may be stale

Entry **B218 THE BOARD'S PER-GUARD COST GROWS** records that the gate's own
`--durations` table is generated and deleted on every pass, so per-check cost cannot
be attributed. **Measured 2026-12-10: 11 tables survive in TMPDIR and 27 are
retained in `.cdsfl_tmp`, 38 in total.** The retention B218 asks for may already be
built. **Verify before working it.**

---

### F9 — THE RESOURCE HOOK REFUSES BRIEFS THAT FORBID THE THING IT GUARDS · READY · small

`~/.claude/hooks/local_resource_budget.py` refused this round's workflow brief 3
times. Diagnosed by running its own predicate: it matches a NOUN
(`board`/`guards`/`suite`) with an IMPERATIVE within 60 characters after, and my
data-field label *"...on the complete board of 2026-12-09), subprocess (count of
subprocess call sites)"* put `board` within 60 characters of `call`. Pure incidental
adjacency in a descriptive label.

**Note the hook already records this class of defect in its own comments, and its
`_NEGATION` list holds `cannot` and `can't` but not `could not`, `couldn't`,
`would not` or `will not`.** My first 2 diagnoses of the trigger were wrong and the
hook's own predicate corrected me both times.

**This touches a safety gate, so it does not get changed without his word.**

---

### F10 — THE FFAFP GATE ATTRIBUTES SENTINELS IT CANNOT CLASSIFY · HYPOTHESIS

The FFAFP Stop gate refused 3 times on a turn whose only writes were scratchpad
files. Its message names `<heredoc-write>` and `<in-place>` — **sentinels, not
paths** — which never reach `classify_path`. Verified that `classify_path` itself is
sound: it returns `transient` for `/private/tmp/claude-501/.../scratchpad/` paths, so
the `/private` prefix is handled and my first hypothesis there was **refuted**.
Candidate mechanism only. Priority 3, recorded not worked.

---

## THE ORDER, DERIVED

| # | fix | status | what it buys |
|---|---|---|---|
| 1 | **F1** ceiling base | READY | removes the class that refused pass 12 |
| 2 | **F3** label `peak` | READY | zero risk; stops the error I made twice |
| 3 | **F7** milestone lane | READY | the mechanism F6 needs |
| 4 | **F6** bookkeeping to fixtures | READY | **1.872432x**, 108.89 -> 58.15 min |
| 5 | **F5** bin-packing | READY | 13.8435 per cent upper bound |
| 6 | **F8** durations retention | VERIFY-FIRST | may already be built |
| 7 | **F2** live instrument | BLOCKED | panel Q1 |
| 8 | **F4** per-chunk key | BLOCKED | panel Q3 |
| 9 | **F9** resource hook | READY | needs his word: safety gate |
| 10 | **F10** FFAFP sentinels | HYPOTHESIS | Priority 3 |

F1 before F6 because F1 addresses why the gate REFUSES and F6 addresses how long it
TAKES, and a fast gate that still refuses spuriously has not solved the blocker.

**PANEL FIXES ARE NOT YET IN THIS REGISTER.** The free round
`batch_the_gate_is_the_blocker_2026-12-10` was dispatched at 15:00 GMT to `cc2` and
`fable`. `cc2` landed at 15:07 (12888 characters, 10 tool calls, 390.8 s); `fable`
was still working when this file was written. Their fixes are appended as F11
onward once both land and each has been TESTED here — a panel's proposal is a
hypothesis, not a fix.

Written under CDSFL note standard v2.0 (26 November 2026).

---

# PANEL ROUND LANDED — 2026-12-10 15:10 GMT

Round `batch_the_gate_is_the_blocker_2026-12-10`, free seats only. `cc2` 12888
chars / 10 tool calls / 390.8 s; `fable` 14131 chars / 19 tool calls / 550.1 s.
Round wall 570.1 s. 8 files edited in the sandboxes; diffs at
`bench/logs/batch_the_gate_is_the_blocker_2026-12-10/seat_proposals.diff`.
**Both seats delivered TESTED fixes with reversions going red.**

## WHAT THE PANEL OVERTURNED IN MY OWN ANALYSIS

**1. MY INSTRUMENT DIAGNOSIS WAS WRONG IN BOTH DIRECTIONS, AND BOTH SEATS PROVED
IT THE SAME WAY — BY CONSTRUCTING A GROUND TRUTH RATHER THAN COMPARING
INSTRUMENTS.** k children each hold a known X MiB, so the answer is known by
construction. `fable`'s table, at 120 MiB per child:

| workload | true per-child slope | summed RSS | summed `ri_phys_footprint` |
|---|---|---|---|
| bare interpreter | — | 8.1 | 7.8 |
| private `os.urandom` | bare + 120 | 13.6 (**error −114.5**) | 130.4 (error +2.6) |
| one file mapped by every child | bare + 0 | 136.6 (**error +128.6**) | 7.9 (error +0.1) |
| imports numpy, scipy, sympy | not asserted | 65.1 | 52.7 |

`cc2` independently: footprint error +0.0020, +0.0030, +0.0033 and −0.0016 across
k = 1, 3, 6 and an incompressible-pages case — **within 0.33 per cent** — while
summed RSS **missed 100 per cent** of a known 600 MiB child allocation.

**So summed RSS is wrong in BOTH directions and the error depends on the machine's
state.** It under-counts private memory because swapped and compressed pages leave
RSS but stay in footprint (`fable` measured `kern.memorystatus_vm_pressure_level`
2 with 4797.56 MiB swapped; `cc2` measured 5131.88 MiB swapped and
1526351 compressor pages). It over-counts purely shared mappings. **And the
under-count is INTERMITTENT** — `fable` saw RSS catch the private memory at a 0.5 s
settle.

**My shared-page claim was right about the mechanism and wrong about the case I
used to show it.** `fable`: with identical heavy imports, 52.7 of 65.1 MiB per
child is PRIVATE footprint — 0.810. So my ~106 MiB per child was mostly real
demand, not inflation. My probe failed to subtract a baseline; both seats' designs
do, and that is the methodological lesson.

**2. MY WITHDRAWALS WERE CORRECT, AND `fable` SAYS SO EXPLICITLY.** On the real
file it read `time -l` 440.9, summed RSS 708.4, summed footprint **1037.5 MiB**,
reproducing my 443.0 / 621.8 / 973.0 ordering. Its verdict: the file's demand is
about 1 GiB, **so ticket `32d9a14dc18f` — 1 test file memory-bound alone — was
RIGHT and the defect was the ceiling.**

**3. "RAISING THE CEILING COSTS HIM NOTHING" IS NOT ESTABLISHED, and I overclaimed
it.** `fable`: slack against a 430.1 MiB reserve on a machine holding 4.8 GiB in
swap is not a measurement of his experience. **The honest statement is that the
ceiling was never what protected him.**

**4. MY SPLIT ARITHMETIC IS DEFECTIVE.** `the_sane_split_20261210.py` treats
`hw − wired − Claude − need` as available and **ignores the 2.3 to 3.5 GiB held by
the compressor**. The 3466.0 MiB figure I gave him is inflated and must be
recomputed before it is quoted again.

**5. "EVERY PRODUCER TRAVELS WITH THIS BRIEF" WAS FALSE AND IS NOW PROVEN SO.**
`.gitignore:48` carries `bench/logs/**`, so all 17 artefacts I placed in the round
directory were invisible: `producers/` exists and is EMPTY in both sandboxes. The
brief's text reached the seats only because the dispatcher copies it into the
prompt (23,197 chars). **Both seats re-derived everything independently, which is
why the round was good — but that was luck, not design.**

**6. THE KERNEL PRESSURE SIGNAL IS RULED OUT as a kill criterion**, closing one of
my own candidates: `cc2` measured `kern.memorystatus_vm_pressure_level` reading
**1 (normal) while 5.1 GB was swapped out**.

**7. MY 5-BUCKET TAXONOMY IS THE WRONG INSTRUMENT, and both seats say so
independently.** `cc2`: the criterion should be whether B20's run path or reporting
path REACHES the code under check, measurable by an import or call trace from the
B20 entry point rather than judged from the check's subject. `fable`: PROVENANCE
and BOOKKEEPING are separable only by a test — does the check read an artefact B20
writes or cites? **And META_BOARD collapses: `test_a_partial_suite_cannot_be_recorded_2026-11-30.py`
guards whether a recorded result is HONEST, which is validity.** Both are right and
the classification workflow's output must be re-scored against the traced criterion.

## WHERE THE SEATS DISAGREE — AND `fable` WINS ON EVIDENCE

**THE RESUME KEY.** `cc2`: sound IF it hashes directory listings, child reads via
`sitecustomize`, and env vars — and it verified with `sys.addaudithook` that
listings ARE observable (`glob.glob`, `open`, `os.scandir`, `subprocess.Popen`).
`fable`: **UNSOUND, because the only root-free observer has holes.**
`sys.addaudithook` raised **no event for 3 of 6 dependency kinds** — `os.path.exists`,
`os.stat().st_mtime` and `Path.is_file`. Its producer exits 1 with
`FALSIFIED: an audit-hook read-set is incomplete; a key built on it is unsound`.

**`fable` is decisive because `cc2` tested a different 6 kinds and never tested the
3 that fail**, and staleness checks such as
`test_the_spoken_copy_is_not_older_than_its_record_2026-11-13.py` depend on mtime
BY THEIR SUBJECT — so the key would report UNCHANGED when the input moved.
**F4 IS REFUTED. DO NOT BUILD IT.** `fable`'s alternative is better and cheaper:
shrink the pass and stop refusing at 0 failures, and whole-pass invalidation stops
mattering.

**THE CEILING.** `cc2` recommends re-deriving the base from
`hw.memsize − wired_at_start − 430.1` and marks it **[SPECULATIVE]**, declining to
switch the kill decision until 1 pass has logged the new field. `fable` delivered
a **monotone floor** instead: `cap = gate_ceiling(min(0.60 × head, quota))` with
`GATE_CEILING_FLOOR_MIB = 2075.0` (2 × 1037.5), so **the volatile snapshot can now
only RAISE the ceiling, never lower it**, plus `floor_fits_machine` refusing to
start unless floor + 430.1 + wired ≤ `hw.memsize`. SymPy puts the limit on wired memory at
5686.9 MiB against about 1700 now; z3 returns unsat for a violation below it.

**`fable`'s floor is the better fix** because it needs no new base and is monotone,
which is exactly the property my volatile-base diagnosis called for. **And `fable`
measured the volatility better than I did: sampled every 2 s for 300 s,
`free + inactive` ranged 1107.5 to 2298.8 MiB — a factor of 2.076, not my 1.288.**

**BOTH SEATS AGREE ON 1 SEQUENCING POINT I MISSED, AND IT MATTERS:** the kill
decision must NOT switch to footprint under the current ceiling, because footprint
reads HIGHER than RSS and would cause MORE kills. The ceiling must be fixed first.
That inverts part of my ordering.

## THE PANEL'S DELIVERED FIXES

### F11 — `group_footprint_mib` VIA libproc · DELIVERED BY BOTH SEATS · TESTED

Both independently added a group footprint instrument reading
`proc_listpgrppids` + `proc_pid_rusage`, which also removes 1 `ps` fork per poll.

- `cc2`: returns summed current AND summed `ri_lifetime_max_phys_footprint`, takes
  the larger as `footprint_max_mib`; falsifier
  `test_the_watchdog_sees_known_demand_2026-12-10.py` — fixed `2 passed in 1.74s`,
  reverted `2 failed in 0.20s`, restored `2 passed in 1.74s`.
- `fable`: adds `group_demand_mib` which falls back to `group_rss_mib` so nothing is
  removed, and returns an `instrument` key naming what it decided on; falsifier
  `test_the_watchdog_reads_commitment_and_the_ceiling_has_a_floor_2026-12-10.py` —
  `9 passed in 10.94s`, Reversion A `2 failed, 7 passed`, Reversion C
  `2 failed, 7 passed`.

**`fable`'s version is preferred** on the additive standard: it keeps the old path
as a fallback and names the instrument in the record. **`cc2`'s lifetime-max is
worth grafting** — it caught a moment polling missed, since
`bytearray(os.urandom(n))` briefly holds 2 copies.

### F12 — THE CENSUS PRODUCER IS PAID TWICE BECAUSE OF CHUNK PLACEMENT · READY · verified here

`fable` found the duplicated run: 310.21 s and 305.66 s of setup for 1 script,
`scripts/the_census_counts_what_the_reader_excludes_2026-11-04.py`.

**VERIFIED HERE, AND THE MECHANISM IS CHEAPER TO FIX THAN `fable` PROPOSED.**
`census_producer_run` in `bench/tests/conftest.py:914` is `scope="session"`, so it
runs once per pytest PROCESS. The gate runs 63 processes, and the 2 files sit in
**chunk 22 and chunk 32** — so each pays it in full. **Co-locating them in one
chunk saves 305.66 s** = 0.046785 of wall-clock, speedup 1.049081x, with **zero
code changed in either test and nothing removed.**

**AND IT IS A CLASS, NOT A ONE-OFF: 44 of 274 producers are named by more than 1
subprocess-running gate file = 0.160584**, Wilson [0.121852, 0.208702],
Clopper-Pearson [0.119170, 0.209517]. Worst: the census producer at 758.07 s across
2 files, then `read_founder_responses_2026-10-11.py` at 455.47 s across **9 files**.

**This supersedes F5.** Chunking must pack by cost AND by shared-fixture affinity,
and the composed version has the measurement the project's standard demands:
co-location delivers 305.66 s that neither bin-packing nor result-sharing alone
delivers at that price.

### F13 — FIXTURE-BACKING IS REFUTED, QUARANTINE ALONE IS THE FIX · both seats, independently

A check against a fixture **cannot catch a defect in the live record**, so fixtures
make a check DIFFERENT, not faster — and possibly weaker. No measurement shows the
pair dominates quarantine alone, so this project's own composability standard
selects quarantine only. **My F6 as written is withdrawn.**

### F14 — THE LAUNCH PREDICATE MUST GATE QUARANTINE · both seats · CRITICAL per `fable`

Before anything is quarantined, make a recorded green full-collection pass at the
launch HEAD — quarantine lane included — a CONJUNCT of the B20 launch predicate.
**This ADDS a condition and weakens nothing**, and it is the control that makes a
wrong quarantine detectable BEFORE launch rather than after. Neither seat checked
whether the predicate already requires it. **That check is the first thing to do.**

### F15 — THE NEW FALSIFIERS ARE NOT ON THE GATE'S DECLARED LIST · `fable` · housekeeping

Both new test files run in the full collection only until added to the `GUARDS`
string in `hooks/pre-commit`.

### F16 — UNTRACKED ARTEFACTS DO NOT REACH PANEL SANDBOXES · my defect · READY

`.gitignore:48` `bench/logs/**` means anything staged for seats in a round
directory is invisible to them. Either commit such artefacts, place them on a
tracked path, or stop claiming they travel. **Proven by inspecting both sandboxes.**

## REVISED ORDER, AFTER THE PANEL

| # | fix | status | why here |
|---|---|---|---|
| 1 | **F14** launch predicate gates quarantine | CHECK FIRST | adds a condition; the control for everything after |
| 2 | **F11** footprint instrument, `fable` base + `cc2` lifetime-max | READY, tested | the measurement everything else rests on |
| 3 | **F1'** `fable`'s monotone ceiling floor | READY, tested | removes the refusal class; snapshot can only raise |
| 4 | **F2'** switch the kill decision to footprint | AFTER 2 and 3 | both seats: switching before the ceiling is fixed causes MORE kills |
| 5 | **F12** co-locate shared-fixture files | READY, verified | 305.66 s, zero risk, nothing changed in any test |
| 6 | **F3** label `peak` parent-only | READY | zero risk; stops the error I made twice |
| 7 | **F7** quarantine by measured seconds | AFTER 1 | about 50 per cent of gate time, nothing deleted |
| 8 | **F15** add the new falsifiers to the declared list | READY | housekeeping |
| 9 | **F16** stop staging artefacts under `bench/logs/**` | READY | my own briefing defect |
| 10 | **F13** re-score the taxonomy by traced reachability | READY | replaces judgement with measurement |
| — | **F4** observed read-set key | **REFUTED** | `fable`: 3 of 6 dependency kinds unobservable |
| — | **F6** fixture-backing | **WITHDRAWN** | both seats: a different check, not a faster one |
| — | **F5** bin-packing alone | **SUPERSEDED** by F12 | affinity beats cost-packing at 1/4 the complexity |
| — | **F9** resource hook | HIS WORD | safety gate |
| — | **F10** FFAFP sentinels | HYPOTHESIS | Priority 3 |

**4 CRITICAL triage lines between the 2 seats:** the RSS watchdog blind to
swapped and compressed demand (both), the ceiling base refusing commits at 0
failures (both), and the launch predicate needing to require a full-collection pass
before quarantine (`fable`).

Written under CDSFL note standard v2.0 (26 November 2026).
