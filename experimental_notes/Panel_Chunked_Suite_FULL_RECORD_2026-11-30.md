# The free panel on the chunked suite, the pronoun producer and the live-tree mutation harnesses

Record written 2026-11-30T18:55:17+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

WHAT WAS REVIEWED. The blind round on the batch that split the full suite into 83 chunks, fixed 2 slow guards at root, and proposed a lint exemption for the English pronoun "one". Seats cc2 and fable, 0 paid, PANEL_ONLY unset.

WHY. The batch changed what a live gate records, so it went to a free panel before landing, per the standing goal of 2026-11-21.

WHAT THE SEATS FOUND, AND WHAT WAS DONE WITH IT. Both seats independently reported that the pronoun producer silences every occurrence of the token rather than only the pronominal ones, and fable reported that its headline figure did not reproduce in a sandbox. Both findings were accepted. cc2 further reported that 15 mutation harnesses hardcode the founder's live repository path, so a seat running one would mutate the live tree rather than its own sandbox copy; that is entry B293, 9 scripts mutate the tree merely by being imported, and 8 of the 9 were wrapped behind a main guard on 2026-11-30.

WHAT WAS NOT ADOPTED. The lint exemption itself. The joint round that follows this one established that the measurement behind refusing it was an artefact of the probe's location, so the route is neither refuted nor vindicated; the fix actually applied rewords the source prose instead, and is recorded as entry B296.

THE LIMIT OF THIS ROUND. A panel sandbox is a repository clone without git history, so note dating fails inside it and the note lint applies Rule 27 in full. Both seats' baseline figures carry that inflation. fable identified the cause itself and labelled its figure inferred rather than observed.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# PANEL BRIEF — chunking the full suite, and 3 fixes that were refuted by their own tests

**0 PAID SEATS.** `cc2` and `fable` only, both free on the Max subscription.

This is a BLIND round. Answer without seeing the other seat.

**Your task is to find what is WRONG, not to confirm what is right.**


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `scripts/which_8_guards_carry_the_board_2026-11-30.py` | `eff0d05e5b9ab663` | 7266 | 2026-11-30T01:55:08+00:00 |
| `scripts/a_pronominal_one_is_not_a_count_2026-11-30.py` | `0c11fd541dc27759` | 6881 | 2026-11-30T05:14:55+00:00 |
| `scripts/the_line_caps_were_never_his_2026-11-06.py` | `8108ab92981fe8d0` | 8956 | 2026-11-30T01:17:10+00:00 |
| `bench/tests/test_cdsfl_recover_repairs.py` | `883168f1364f3c1f` | 47752 | 2026-11-29T13:57:47+00:00 |
| `scripts/the_line_cap_guard_mutations_2026-11-06.py` | `6a7bbb3c72f45d9f` | 5341 | 2026-11-30T01:15:42+00:00 |
| `scripts/the_failed_load_mutations_2026-11-24.py` | `ca810fc84d73517f` | 2885 | 2026-11-30T02:16:05+00:00 |
| `experimental_notes/data/morning_report_decisions.json` | `6cb454f77312940d` | 405547 | 2026-11-30T05:39:30+00:00 |
| `bench/tests/test_operational_scripts.py` | `d98de9dc3400be60` | 90842 | 2026-11-22T16:26:40+00:00 |
| `bench/tests/test_his_ruling_reaches_the_report_2026-10-19.py` | `f28fb5c97615dcd5` | 13395 | 2026-11-04T09:03:02+00:00 |
| `scripts/suite_record.py` | `02f9d50e7c0e5969` | 17590 | 2026-11-30T10:35:37+00:00 |
| `bench/reference_runner_v3.py` | `fe87bb1d573e1802` | 1298488 | 2026-11-30T00:58:43+00:00 |
| `scripts/chunked_suite_2026-11-30.py` | `3f9018cd188063c8` | 26789 | 2026-11-30T10:35:37+00:00 |
| `bench/tests/test_a_partial_suite_cannot_be_recorded_2026-11-30.py` | `ae6418647567dede` | 20486 | 2026-11-30T10:35:20+00:00 |
| `scripts/the_partial_suite_mutations_2026-11-30.py` | `38b308ab393fdb8a` | 5944 | 2026-11-30T10:32:20+00:00 |
| `resources/suite_record.json` | `f468103c0d5d4b5c` | 2934 | 2026-11-30T10:34:50+00:00 |
| `scripts/the_note_standard_leak_2026-11-30.py` | `a93dcf9df9365324` | 8167 | 2026-11-30T10:45:02+00:00 |

## REQUIRED SECTION 1 — The question

**The founder asked for the full test suite to be run in CHUNKS, and said the
delay in being told it was possible had cost the project a great deal of time.**
His words, verbatim: *"But, in real terms you have measured only across 1 or 2
board runs. Added up over the almost year of this project, you could probably
count the amount of wasted time in repeating unneeded full board runs in terms of
months, rather than just hours or weeks. I didn't know this 'chunking' was
possible before. It took a long time for you to tell me!"* And, when the unit was
quibbled: *"I mean a lot of time has been wasted. 'Weeks', months', or however you
want to frame it. It has been a lot."*

He then gave a priority: *"Fix the 8 slow guards first when it lands, then carry
on."*

**WHAT WAS BUILT.** A chunked suite runner. It splits 996 test files into 83
chunks of 12, runs each as its OWN pytest process, and records each chunk's tail
separately. It derives its wall-clock cap from the project's own banked chunk
durations rather than a typed constant, samples process-group RSS against a
ceiling computed from live headroom, and writes child stdout to a FILE rather
than a pipe. A `CDSFL_CHUNK_ONLY` selector runs a named subset and prints
`★ PARTIAL RUN ... This is NOT a full-suite record and must never be recorded as
one.`

**THE CENTRAL CLAIM YOU ARE TO BREAK: that a chunked run is an acceptable
substitute for a single-process full suite.** It is NOT offered as a commit-gate
substitute — this project already measured that a diff-derived ladder selects
**0 of 4** guards that actually refused a board, and the standing rule forbids
describing any cheap layer as a board substitute. The claim is narrower: that for
FINDING failures, 83 separate processes see what 1 process sees.

**WHERE THAT CLAIM IS WEAKEST, stated for you rather than hidden.** Per-process
isolation changes behaviour: module-level state, import order, fixture scope and
`sys.path` all reset at every chunk boundary. A test that passes only because an
earlier test in the same process already imported something will pass in 1
process and fail in 83 — or the reverse. No measurement has been taken of how
many of this suite's 18,419 tests are order-dependent.

<!-- figure: the share of board cost carried by 8 guard files, lower bound | scripts/which_8_guards_carry_the_board_2026-11-30.py | 0.538513 -->
<!-- figure: the share of board cost carried by 8 guard files, upper bound | scripts/which_8_guards_carry_the_board_2026-11-30.py | 0.728143 -->
<!-- figure: those 8 as a fraction of all board guard files | scripts/which_8_guards_carry_the_board_2026-11-30.py | 0.021978 -->
<!-- figure: spelled-number findings the pronoun exemption silences | scripts/a_pronominal_one_is_not_a_count_2026-11-30.py | 0.449102 -->
<!-- figure: the observed-only point that must not be quoted alone | scripts/which_8_guards_carry_the_board_2026-11-30.py | 0.715404 -->

**THE 8 SLOW GUARDS, derived rather than recalled.** From 22 retained board
duration tables, 8 of 364 guard files carry between 0.538513 and 0.728143 of all
attributed board cost. The interval is censoring-aware: the tables keep only the
25 slowest entries per board, so a file absent from a board is bounded above by
that board's 25th place. The observed-only point declared above was quoted to the founder and sits in
the upper region of the envelope; the envelope is the honest form. Check that.

**2 of the 8 are now fixed and the root cause was NOT in either guard.**
`scripts/the_line_caps_were_never_his_2026-11-06.py` had **0** occurrences of
`__main__`, so its whole measurement — a glob of about 16,682 paths, roughly
5,978 file reads, and a subprocess running a 68 s reader — fired on every
IMPORT, and 2 guards `exec_module` every script defining `_iv`, one of them 12
times per run. Separately, `_responses_label()` was called 17 times in 1 guard
file, and its per-call cost summed past the suite's global timeout, which ABORTED
the whole suite with no FAILED summary — so the run looked finished. The per-call
cost and the total sit in the comment at
`bench/tests/test_cdsfl_recover_repairs.py`; MEASURE them, do not quote them.

## REQUIRED SECTION 2 — Use the harness

Run things. Do not describe them. Reproduce every figure above with its named
producer before accepting or rejecting it, and say which you ran.

- `python3 scripts/which_8_guards_carry_the_board_2026-11-30.py`
- `python3 scripts/a_pronominal_one_is_not_a_count_2026-11-30.py`
- `python3 scripts/the_line_cap_guard_mutations_2026-11-06.py` (5 mutations)
- `python3 scripts/the_failed_load_mutations_2026-11-24.py` (3 mutations)

## REQUIRED SECTION 3 — Produce a fix, and test it

**3 further items, 2 of which were REFUTED BY THEIR OWN TESTS tonight. Say
whether a sound repair exists, and test what you propose.**

**ITEM 1 — A LIVE GATE CHANGE, NOT YET LANDED.** 9 generated report files refuse
the suite through the note standard's rules 27 and 28. Every one of the 47 hits
is the single token `one` in 3 casings; there are **0** rule-28 hits. Reading the
clauses splits them: most are PRONOUNS — "what can overturn one", "until one
does", "has been given one" — where the guard accuses correct English. A minority
are genuine COUNTS — "One seat", "ONE call", "one rule", "One real condition" —
which the founder's `no-word-numbers` ruling requires in digits. The 4 counts are
authored in `experimental_notes/data/morning_report_decisions.json` and are
FIXED there. The proposed lint change silences 75 of 167 findings across 805
notes, silences `one` and **0** other tokens, leaves `five`, `two`, `seven one`
and `ten thousand million million` standing, and clears 13 files.
**Does it hide a real count anywhere? Construct a sentence where it does.**

**ITEM 2 — REFUTED TWICE, AND THE HAZARD IS OBSERVED, NOT HYPOTHESISED.** 9
scripts perform their writes at MODULE level and 7 are mutation harnesses.
`bench/tests/test_operational_scripts.py` loads all 893 scripts, so importing
them mutates the working tree; a run killed between a mutation and its restore
STRANDS it. That happened on 2026-11-30 to 4 tracked files, and every measurement
taken afterwards was taken against a tree that was not HEAD. 2 repairs were
built and both failed:
  - deferring the body from the first side-effecting statement left `line`, `rc`
    and `red` bound in BOTH scopes, so every run died with `UnboundLocalError`;
  - deferring everything below the imports ran clean — `--help` exit 0, run exit
    0, subject restored byte-identically — but the harness's verdict went from
    **3 of 3 mutations red to 0 of 3**, so the fix silenced the detection it was
    meant to preserve.
**Is there a sound mechanical repair, or must this be per-file? Name the
mechanism behind the 3-of-3 to 0-of-3 collapse.**

**ITEM 3.** `bench/tests/test_his_ruling_reaches_the_report_2026-10-19.py::test_no_two_live_decisions_restate_the_same_measurement`
fails because `_figures()` tokenises bare ISO dates, so 2 unrelated entries
collide above its Jaccard threshold on nothing but date fragments. Stripping
`\b20\d\d-\d{2}-\d{2}\b` before tokenising leaves the anti-vacuity fixture's
value unchanged and removes every colliding pair. MEASURE both, do not take
them from this brief.
**Is stripping dates the right repair, or does it blind the check to a real
restatement that differs only by date?**

**THE 3 STANDARDS ANY FIX YOU PROPOSE IS JUDGED BY.** ADDITIVE: it adds to
reliability and is wired to a caller and executed by a test; an addition nothing
reaches is not additive, and removal needs a committed measurement showing the
replacement dominates on a named property. SIMPLEST SUFFICIENT: the smallest
change addressing the root cause and its traced consequences. COMPOSABILITY:
compose 2 fixes ONLY on a demonstrated advantage over each fix alone, where the
demonstration is a MEASUREMENT and not a judgement — and where a single fix
performs as well, the single fix is PREFERRED.

**DELIVER THE FIX AS A FILE.** Write it INTO the sandbox repository tree at its
real path, not into prose and not into scratch space, which is destroyed at
teardown. Then RUN a falsifier against it — a test or a mutation harness — and
paste that command's actual output into your reply. A fix with no executed
falsifier output is a hypothesis and will be recorded as one.

## REQUIRED SECTION 4 — What would refute you

State, for each position you take, the concrete observation that would overturn
it. A position with no such observation is not a finding.

## REQUIRED SECTION 5 — Output shape

Return, field by field:
1. `VERDICT` on the central claim of Section 1: is a chunked run sound for
   FINDING failures? CONFIRMED, REFUTED or UNDECIDED, with what you ran.
2. `ORDER_DEPENDENCE` — your strongest concrete mechanism by which 83 processes
   and 1 process disagree, and how to measure it cheaply.
3. `ITEM_1` / `ITEM_2` / `ITEM_3` — for each, your position and the test you ran.
4. `STRONGEST_FALSIFICATION` — the single best objection you have to anything
   above, including the figures.
5. `## Disagreement` — a real body, stating plainly where this brief is wrong:
   its central claim, its 3 standards, its figures, or the framing of any of the
   3 items. Kept as information and never reconciled with the other seat.

6. `TRIAGE | <title> | severity=... | escalate=... | why=...` for every finding
   you report. Severity is ORDINAL: name the domain's CRITICAL LEVEL, never a
   frozen number. `escalate` is one of SAFETY, LEGAL_ETHICAL, IRREDUCIBLE,
   FUNDAMENTAL, SPEC_OR_PERFORMANCE, or empty when the item is mine to settle.
   A hard or contested judgement is NOT grounds to escalate.

## REQUIRED SECTION 6 — Termination

Stop when you have run the producers, taken a position on the central claim and
on all 3 items, and stated what would refute each. Do not pad. Disagreement with
the other seat is kept as information, not smoothed to consensus.

## AMENDMENT, 2026-11-30 10:45 GMT — APPENDED, NOT REWRITTEN

This brief was written at 02:20 and validated at 05:00. 3 things changed between
then and dispatch, and they are added here rather than edited into the sections
above so the record shows what the seats were originally asked.

**A1 — THE CENTRAL CLAIM OF SECTION 1 IS WITHDRAWN BY ITS AUTHOR.** A chunked
run will NOT be recorded as the full-suite record. 2 reasons, both found this
morning: `scripts/suite_record.py:record` stamps every record with the
MONOLITHIC command string, so recording a chunked log misattributes it; and the
order-dependence gap Section 1 names is unmeasured, so equivalence is unproven.
The monolithic command the record already claims will be run instead.
**Section 5 field 1 is still wanted** — the verdict now bears on whether chunking
is sound as a DIAGNOSTIC that selects which files to re-run, which is a weaker
claim than the one withdrawn. Say if the weaker claim fails too.

**A2 — A NEW LIVE GATE CHANGE, LANDED IN THE WORKING TREE AND NEEDING YOUR
REVIEW.** The partial-run warning Section 1 quotes was prose a human reads while
the machine recorded the opposite. Confirmed by execution: a run of chunks 80 to
83 emitted the summed tail `48 passed in 45.00s`, `suite_record.parse()` read it
as failed=0 and derived exit code 0, and **48 tests of about 18,400 would have
been recorded as a GREEN FULL SUITE**. The preflight at
`bench/reference_runner_v3.py` refuses an experiment on a non-green record and
its only override is forbidden here, so that record is the single gate between a
partly-verified harness and a run whose result must be discarded.

The repair is in 2 halves, and it is offered as a COMPOSITION, which under the
standard in Section 3 requires a measurement rather than a judgement:
  - PRODUCER: `scripts/chunked_suite_2026-11-30.py:aggregate_lines` emits no
    pytest-shaped tail on a partial run;
  - RECORDER: `scripts/suite_record.py:record` refuses any log carrying
    `PARTIAL_SENTINEL`, defined once in the recorder and IMPORTED by the runner.
The claimed named property is: *a partial chunked run cannot be recorded as a
full suite even if exactly one half is reverted.*
`bench/tests/test_a_partial_suite_cannot_be_recorded_2026-11-30.py` reverts each
half in turn and carries a control in which both are reverted and the false green
returns. `scripts/the_partial_suite_mutations_2026-11-30.py` reports 6 of 6.

**BREAK THIS, specifically:** (a) is the composition genuinely better than the
recorder half alone, or is the producer half decoration? (b) name a partial log
this does NOT defend — a `-k` filtered run, a `--lf` re-run, a hand-truncated
tail — and say whether leaving those undefended is honest or negligent; (c) the
sentinel is a STRING in a log, so name a way a partial run loses it.

**AND A SELF-INFLICTED FAILURE THAT BELONGS IN YOUR REVIEW.** The first version
of that guard wrote the false green into the LIVE record. 3 of 7 `record()` call
sites relied on `pytest.raises(SystemExit)` to stop before the write, so under a
mutation removing the refusal, `record()` ran to completion against the real
path; `resources/suite_record.json` read `exit_code: 0, passed: 48` at HEAD until
it was restored from git. An autouse fixture now redirects the path for the whole
module. **Is redirecting sufficient, or should `record()` itself refuse to write
when it detects it is running under pytest?**

**A3 — THE FAILURE SET MOVED, AND HALF OF IT IS A LEAK RATHER THAN A BACKLOG.**
Re-running the formerly-failing files at HEAD gives **22 failed, 601 passed**.
<!-- figure: the note-standard share of current suite failures | scripts/the_note_standard_leak_2026-11-30.py | 0.500000 -->
11 of the 22 are Item 1's rules 27 and 28 on GENERATED report files, 2 of them
dated today, accruing at a mean of 1.833333 per day over a 7-day span,
95 per cent t-interval [1.404903, 2.261764], with a scipy exact Poisson rate
interval of [0.784451, 2.811720] per day on 11 events. So Item 1 is not 1 of 3
items of equal weight: it is half the suite's current failures AND it grows while
undecided. **Does that change your position on Item 1? Say so if it does not.**

## AMENDMENT 2, 2026-11-30 10:52 GMT — THE DISPATCHER REFUSED THIS BRIEF, CORRECTLY

The first dispatch attempt was REFUSED on 4 declared figures, and the refusal was
right: none of the 4 reproduced. Re-running both producers gave different numbers,
and the brief's were left over from 02:20.

  board-cost envelope : [0.550993, 0.723578] -> [0.538513, 0.728143]  (19 -> 22 tables)
  observed-only point : 0.712515 -> 0.715404
  pronoun exemption   : 62 of 154 = 0.402597 -> 75 of 167 = 0.449102  (800 -> 805 notes)
  files going clean   : 11 -> 13

**WHY EACH MOVED, because the reasons are themselves evidence.** The envelope
widened because this morning's board added duration tables, so the censoring
bound has more data. **The pronoun figure moved for exactly the reason Amendment
A3 calls a leak**: today's 2 new generated reports added findings to both the
numerator and the denominator. The share ROSE, so the exemption now clears MORE
than when it was first measured, and 13 files would go fully clean against 11
currently-failing parametrised cases.

**THIS IS NOT A CORRECTION OF THE ITEMS, IT IS EVIDENCE FOR ITEM 1.** A figure
that moves twice in 9 hours is a figure about a moving object. Treat every number
above as current-as-of-dispatch and RE-RUN the producers yourself, which Section 2
already requires. If your run disagrees with these, YOUR RUN WINS and say so.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 30 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel batch_the_chunked_suite_2026-11-30) -->

# Panel review, seat `fable`: chunked suite, Items 1–3, and amendment A2

Three things you should know first:

- **Item 1's producer measures nothing.** It silences every `one`, not only the pronouns.
- **15 mutation harnesses write to your live tree.** Each one hardcodes `/Users/georgejackson/Developer_Projects/Constraint_Engineering`, and that path is reachable from this sandbox.
- **I overwrote the sandbox's `resources/suite_record.json` once.** One of my own mutations did it: the test guarding against that write wrote it before it asserted. I restored it by reading the live copy, which matched the dispatch stamp `f468103c0d5d4b5c`, and confirmed the hash again at the end.

## What I ran

**`which_8_guards`** reproduces the brief: 22 tables, envelope [0.538513, 0.728143], observed-only point 0.715404, 8 of 364 = 0.021978.

**`the_note_standard_leak`** reproduces: 11 of 22, 1.833333 per day, t-interval [1.404903, 2.261764], Poisson [0.784451, 2.811720].

**`a_pronominal_one`** does not reproduce. My run gave **509 of 1014 = 0.501972, 14 files**, against the brief's 75 of 167 and 13 files. My run wins. That figure is also an artefact of a bug in the producer (Item 1 below). After my fix it reads **162 of 1014 = 0.159763, Wilson [0.138502, 0.183593], 8 files clear**.

**`the_line_cap_guard_mutations`** gave 5 of 5 red, subject restored byte-identically. `the_line_caps_were_never_his` now has 3 `__main__` occurrences.

**`the_failed_load_mutations` (original) was NOT run, deliberately.** Its `ROOT` is your live tree, so running it from here would have mutated your working copy. I ran my repaired version instead (Item 2).

**`the_partial_suite_mutations` was NOT run** for the same reason: `REPO` is hardcoded at line 27. Its "6 of 6" describes your live tree, not the staged copy. I ran its guard test directly: 23 passed.

**Not measured by me:** the `_responses_label()` per-call cost and total that the brief asked to be measured. I did not time it, so that claim is still unverified.

## 1. VERDICT: UNDECIDED for the withdrawn claim; CONFIRMED-with-limits for the diagnostic claim

As a diagnostic that picks which files to re-run, chunking is sound in one direction. A failure seen inside one chunk process is a real failure under some test order, and re-running it monolithically settles it. Where it is not sound is in clearing files. A green chunk does not show the file is green in one process. The cause is test pollution: an earlier file in the single process leaves state behind that later files then depend on. A chunk boundary removes that state, so chunking can miss these failures.

I ran no chunk-versus-monolith comparison, so equivalence is unmeasured, not refuted. **Refuted by:** the cheap measurement below finding 0 disagreements across several runs.

## 2. ORDER_DEPENDENCE

**Strongest mechanism:** state shared through `sys.modules`. Of the files I read:

- 2 guards `exec_module` scripts that define `_iv`.
- `test_operational_scripts.py` loads all 893 scripts.
- The `test_a_failed_load` guard exists precisely because a failed load leaves a half-built module in `sys.modules`.

In one process, whichever file loads a script first decides which module object every later test sees. In 83 processes, each chunk loads its own. Module-level writes (Item 2) are the same thing: in one process, a write from an earlier file is visible to every later file.

**Cheap measurement:** run `test_operational_scripts.py` together with each chunk in one process, then each chunk alone, and diff the FAILED sets. That is 83 small runs, not a board. Alternatively, run pytest with `-p random_order` on two seeds over the 22 failing files and diff the results.

## 3. Items 1–3

### ITEM 1: the producer is broken, and the candidate does hide real counts

**The bug.** `CANDIDATE.match(t)` tests the regex against the bare token `t`. The regex's lookahead (it checks what follows `one`) then sees only end-of-string, so every `one` matches. I checked this: `CANDIDATE.match("one")`, `("One")` and `("ONE")` all return `True`. So "silences `one` and 0 other tokens" was true only because the producer silenced every `one`; it never tested pronoun against count.

**The fix, in the file.** I added `_in_context(sentence)` to `scripts/a_pronominal_one_is_not_a_count_2026-11-30.py`. It applies the candidate at the token's position in its sentence. Re-run: 162 silenced (not 509), and only 8 files clear (not 14).

**Yes, it hides counts.** These are hits it silences in the live corpus:

- "**ON 2 … GROUNDS.** One is EPISTEMIC" — `CDSFL_MASTER_TASK_LIST.md`
- "ONE IS BUILT, ONE IS MEASURED" — `CDSFL_MASTER_TASK_LIST.md`
- "All 122 now satisfy at least one." — `PARKED_FOR_THE_FOUNDER.md`

Sentences I constructed that it would also silence: "Of the 6 seats, one was paid." (a count followed by an auxiliary) and "one or three runs" (the candidate's `or` alternative is wider than the existing `one or (two|more|the other)` allowance).

**On A3: no change of position.** That the hits accrue daily argues for fixing the generators, which already author these sentences, not for widening the lint so it also hides counts. The context-corrected candidate clears 8 of the 11 failing generated files, not all of them. I did not land a lint change. **Refuted by:** the context-applied candidate silencing 0 count sentences in a hand-labelled sample of the 162.

### ITEM 2: a sound mechanical repair exists, and I tested it

**Why 3 of 3 became 0 of 3.** Moving the body into `main()` by re-indenting every line also re-indents the inside of the triple-quoted `FIXED` and `MUTATIONS` strings. That changes their values, so the anchor no longer occurs in the subject file and every mutation SKIPs. The harness still prints "0 of 3" and exits 0.

Measured with `ast`: anchor count is 1 with the original literal and **0 with the re-indented one**.

**The repair** is in `scripts/the_failed_load_mutations_2026-11-24.py`:

- Indent using `tokenize`, never touching lines inside a multi-line string.
- Derive `ROOT` from `__file__`.
- Return non-zero unless `red == len(MUTATIONS)`, so a missed anchor fails loudly.

Results:

- The `FIXED` literal compares equal before and after the transform.
- Importing the file runs no body.
- `python3 scripts/the_failed_load_mutations_2026-11-24.py` printed `RED` ×3, `subject restored byte-identically: True`, `3 of 3 mutations turned the guard red`, `rc=0`.
- The subject's sha256 was `1e08200e340e5cd0` before and after.

**Limits.**

- The same transform applies mechanically to the other 8 module-level writers, but I applied it to 1. The other 8 are unverified.
- The hardcoded live path is in 15 harnesses and needs fixing in each file.
- I did not run `test_operational_scripts.py`.

**Refuted by:** any of the remaining 8 scripts dropping to a lower red-count after the same transform.

### ITEM 3: stripping dates is the right repair, but `\b20\d\d-\d{2}-\d{2}\b` is incomplete

**The colliding pair.** `task:B222` / `task:B227` scored 0.75 on `['11', '2026', '24.']`.

**Stripping does not blind the check; it makes it more sensitive.** A restatement that differs only by its date scores 0.5 raw and 1.0 stripped, because a differing date only ever added to the union, never to the shared set. The anti-vacuity fixture scores 0.6364 both ways. Its docstring says 0.6000; that is a separate small error.

**The gap.** The trailing `\b` leaves `2026-11-30T10:45` and `2026-11-30_GENERATED` unstripped, because `T` and `_` are word characters. I removed the trailing `\b` and added `test_a_shared_date_is_not_a_shared_measurement` to `bench/tests/test_his_ruling_reaches_the_report_2026-10-19.py`.

| Run | Result |
|---|---|
| Fixed | 13 passed |
| Mutation: date strip removed | 2 failed (the new test and the live-data test) |
| Mutation: trailing `\b` restored | 1 failed (the new test) |

**Remaining defect, not fixed:** `_FIG` captures `24.` with its trailing full stop as its own token.

**Refuted by:** a live pair whose only real shared measurement is a date-shaped figure.

## A2: break attempts

**(a) The producer half is close to decoration.** Each chunk line the runner writes ends in a pytest-shaped tail, e.g. `rc=0  12 passed in 9.10s`. With the recorder half reverted, `parse()` takes the last such line, so the producer half's suppression does not decide the outcome. I built that exact log: what refused it was `parse()` rejecting the unknown word `MiB`, which is an accident of the line's format. No measurement shows the composition beats the recorder half alone, so by the brief's own standard it is not justified.

**(b) Undefended until now:** a `-k` run, a `--lf` re-run, a hand-truncated tail, and any log that lost the sentinel. Leaving these open was negligent, not honest. The fix is cheap and does not depend on a marker: a coverage floor in `record()` (fix below).

**(c) How the sentinel gets lost:**

- `tail -n 20 log > x` drops it, because the sentinel is written above the summary.
- Copying only the summary line drops it.
- A run killed before `aggregate_lines` executes never writes it.

**My fix, in `scripts/suite_record.py`:**

- **Coverage floor.** Refuse when the executed total is below 0.95 of the last record's total.
- **Deselection check.** Refuse when anything was deselected.
- **Write guard.** Refuse to write the default `RECORD` path while `PYTEST_CURRENT_TEST` is set.

This answers the redirect question: redirecting in one test module is not enough. The guard must sit in `record()`, where it covers every caller. I proved that on myself: my first version of the write-guard test used the real path, and under its mutation it wrote `exit_code 0, passed 18400` into the sandbox record. The test now uses a stand-in file.

The falsifier is `bench/tests/test_an_unmarked_partial_log_cannot_be_recorded_2026-11-30.py`:

| Run | Result |
|---|---|
| Fixed | 6 passed |
| Mutation A: floor call removed | 3 failed |
| Mutation B: write guard off | 1 failed |
| Mutation C: deselection check off | 1 failed |
| Existing guard `test_a_partial_suite_cannot_be_recorded_2026-11-30.py` | 23 passed |
| Control: recorder half reverted, 48-pass log | REFUSED by the floor |
| `resources/suite_record.json` | `f468103c0d5d4b5c` before and after |

**Refuted by:** a legitimate full run whose executed count falls more than 5% below the previous record, e.g. a mass deletion of tests, which the floor would wrongly refuse.

## 4. STRONGEST_FALSIFICATION

Hardcoded live-tree paths in 15 `*_mutations_*.py` scripts. At least one, `the_failed_load_mutations`, has no `__main__` guard, and `test_operational_scripts.py` loads every script. So a suite run from any checkout or sandbox mutates the founder's live tree, and a kill strands the change. That fits the 2026-11-30 incident where 4 tracked files were left mutated. Every "N of N" these harnesses report is also a measurement of the live tree, not of the staged artefact.

## Disagreement

**Item 1's headline is wrong.** "Silences `one` and 0 other tokens, clears 13 files" is a reading of a producer that tested the bare token. The comparable figures are 162 silenced and 8 files cleared, and the candidate does hide counts.

**A3 overweights Item 1 as a reason to change the lint.** Half the failures being one recurring finding is an argument to fix the generators.

**A2 asserts a composition without the measurement its own standard requires.** The producer half's apparent defence in a full log is the accidental `MiB` refusal.

**Section 2 is unsafe to run blind.** Running two of its listed producers would have written to the founder's live tree.

**Item 3's proposed regex is too narrow.** Without the fix above, datetime-form and underscore-suffixed dates still collide.

TRIAGE | Mutation harnesses hardcode live repo path; module-level writers mutate founder tree on import | severity=CRITICAL | escalate=NONE | why=Fifteen harnesses write the live tree from any checkout and their verdicts describe the wrong tree
TRIAGE | Pronoun-one producer tests bare token, so silences every 'one' including counts | severity=CRITICAL | escalate=NONE | why=Live gate change judged on a vacuous measurement; real counts are hidden by the candidate
TRIAGE | suite_record.record accepts unmarked partial logs (-k, --lf, truncated tail) | severity=CRITICAL | escalate=NONE | why=A partial run can still be recorded as a green full suite and pass the experiment preflight
TRIAGE | Producer half of the partial-run composition is not shown to add anything | severity=NON_CRITICAL | escalate=NONE | why=Per-chunk lines are pytest-shaped and only an accidental MiB refusal stops them
TRIAGE | Re-indent deferral changes multi-line string literals; harness reports 0/N with exit 0 | severity=CRITICAL | escalate=NONE | why=Explains the 3/3 to 0/3 collapse; a missed anchor read as a silent pass
TRIAGE | Proposed date-strip regex misses ISO datetimes and underscore-suffixed dates | severity=NON_CRITICAL | escalate=NONE | why=Trailing word boundary leaves 2026-11-30T10:45 and _GENERATED dates as figures
TRIAGE | Chunked green does not clear a file of order-dependent failure | severity=NON_CRITICAL | escalate=NONE | why=Per-process isolation hides failures caused by state left by earlier files; unmeasured

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 15 recorded tool call(s).

<!-- verbatim-begin: fable (panel batch_the_chunked_suite_2026-11-30) -->

## 1. VERDICT

**UNDECIDED for equivalence; the weaker diagnostic claim holds in 1 direction only.** A chunk that reports a failure is a sound reason to re-run that file. A chunked all-clear is not a sound reason to skip a file, because order dependence is still unmeasured and I did not measure it either. The chunked runner also has a recordable false green of its own (see A2 (c)).

What I ran:

| Producer | Result |
|---|---|
| `which_8_guards_carry_the_board` | Reproduces: 22 tables, envelope [0.538513, 0.728143], point 0.715404, 8 of 364 = 0.021978. |
| `a_pronominal_one_is_not_a_count` | Does **not** reproduce here: 509 of 1014 = 0.501972 and 14 files, against the brief's 75 of 167 and 13. |
| `the_line_cap_guard_mutations` | 5 of 5 red, subject restored byte-identical (8956 bytes). |
| `the_failed_load_mutations` | **Not run, deliberately**: its `ROOT` is hard-coded to `/Users/georgejackson/Developer_Projects/Constraint_Engineering`, so it would mutate the live tree, not my sandbox. |
| `_responses_label()` | 66.60 s per call here (comment says 65.87 s); ×17 = 1132.2 s; 5 calls in 1 test exceed the 300 s cap in `pytest.ini`. |

The pronoun figure most likely differs because the sandbox is not a git repository, so `note_first_seen` falls back to filename dates and holds undated notes such as `README.md` to rule 27. That cause is inferred, not isolated.

## 2. ORDER_DEPENDENCE

Strongest mechanism: `bench/tests/test_operational_scripts.py` `exec_module`s all 893 scripts, and those scripts do `sys.path.insert(0, scripts)` at import. In 1 process, every later test inherits that `sys.path` and whatever the scripts registered. In 83 processes, only the chunk containing that file does. A test that imports a `scripts/` module without its own path insert passes monolithic and fails chunked. [SPECULATIVE: mechanism read from code, no such test identified.]

Cheapest measurement: A1 says the monolithic run happens anyway. Emit `--junitxml` from it and from each chunk, then diff the `nodeid → outcome` maps. The set difference is the order-dependent population, at 0 extra suite runs.

## 3. ITEMS

### ITEM_1 — do not land the candidate on this measurement; A3 does not change that

**The producer does not measure the candidate.** It calls `CANDIDATE.match(t)` where `t` is the bare token, and the lookahead's `$` branch matches any bare `one`:

```
CANDIDATE.match('one') on the bare token: True True True
CANDIDATE in context 'One seat failed': False
corpus: findings=1014 token-is-one=509 (what the producer reports) ; in-context upper bound=171 ; one-findings NOT in candidate position=338
files cleared: producer's token rule=14 ; in-context upper bound=8
```

So "silences `one` and 0 other tokens" is true by construction, and the reported share is "findings whose token is `one`", genuine counts included. Applied in sentence context, the regex exempts at most 171 of 509 here and clears 8 files, not 14. The 6 it does not clear include `Morning_Report_2026-11-24`, `Morning_Report_2026-11-29` and `Decisions_Awaiting_You_2026-11-29`.

**It hides real counts.** Through the real lint, each of these is reported today and would be exempted:
- "Of the 6 seats, one did not answer."
- "The number of failing chunks is one."
- "Chunks reverted: one, and the guard went red."

**A pre-existing hole it widens:** the bare-number check uses `.search`, so only the first number word per sentence is judged. "The suite ran 83 chunks and this one failed while five others timed out." returns `[]` today — `five` is already hidden behind an exempt `one`.

**On A3:** the leak raises the cost of landing a gate change whose effect was not measured, because the 11 failing cases may not clear. The sound order is:
1. Make the producer apply the regex at the match position in the sentence.
2. Switch the lint's bare check to `finditer`.
3. Re-measure, then decide.

I did not edit the producer or the lint.

### ITEM_2 — a sound mechanical repair exists; delivered

**Mechanism of 3-of-3 → 0-of-3:** textual indentation also indents the continuation lines of multi-line string literals. In a mutation harness those literals are the anchors. Measured on the real pair:

```
ITEM2 anchor count in subject: original 1  after naive textual indent 0
```

Every mutation then takes the `SKIP` branch and writes nothing, so "restored byte-identically" is trivially true and the harness exits 0 on "0 of 3". That exit code is a second defect: a skip counts in the denominator and nothing fails.

**Repair:** `scripts/guard_a_module_level_body_2026-11-30.py`.
- It wraps the body in `if __name__ == "__main__":`, which opens no new scope, so the `UnboundLocalError` cannot occur.
- It leaves lines that start inside a string token unindented.
- It refuses to write unless `ast.dump` of the guarded body equals the original's.

Applied to `scripts/the_failed_load_mutations_2026-11-24.py`:

```
GUARDED scripts/the_failed_load_mutations_2026-11-24.py: body is syntax-tree-identical
.....                                                                    [100%]
5 passed in 0.17s
import of guarded harness ran no body: True | subject untouched: True
```

The test file `bench/tests/test_a_guarded_body_keeps_its_anchors_2026-11-30.py` carries the naive indent as a control (anchor lost, `red == 0`).

Limits: I did not run the guarded harness end to end (live `ROOT`), and I did not apply the tool to the other 8 scripts. It refuses any script that already tests `__name__`.

### ITEM_3 — stripping dates is right, and it sharpens the check

```
  BEFORE (0.75, 'task:B222', 'task:B227', ['11', '2026', '24.'])
  AFTER []
  fixture J 0.8181818181818182   (unchanged before and after)
  same measurement, 2 dates: before 0.7143 ; after 1.0
```

A restatement differing only by date scores higher after the strip, not lower. A pair whose evidence is only dates becomes an empty union and is skipped, which is correct.

Landed in `bench/tests/test_his_ruling_reaches_the_report_2026-10-19.py` with 2 new tests. Falsifier output:

```
14 passed in 12.59s
# mutation: date strip removed
FAILED ...::test_a_restatement_differing_only_by_date_is_still_caught
FAILED ...::test_no_two_live_decisions_restate_the_same_measurement
2 failed, 12 passed in 12.68s
```

After that mutation I tightened the fixture of the third test (`test_two_entries_sharing_only_a_date_are_not_a_restatement`) so it would also go red; it passes in the 18-passed run that followed, but I did not re-run the mutation against it.

Residual, not fixed: `_FIG` keeps trailing punctuation (`839,` and `24.`), so `839,` and `839` are different tokens.

### A2 — the partial-suite guard

`bench/tests/test_a_partial_suite_cannot_be_recorded_2026-11-30.py`: 23 passed. I did not run `the_partial_suite_mutations` (live `REPO`).

**(a) Composition.** The producer half is not decoration. A partial log that loses its sentinel line but keeps a pytest-shaped tail is recorded green (`RECORDED GREEN exit_code=0 passed=48 <- sentinel line lost by tail -n 1`). Only the producer's non-pytest tail closes that.

**(b) Undefended partial logs**, each executed against `record()` with the path redirected:

```
RECORDED GREEN exit_code=0 passed=48  <- -k filtered (48 passed, 18371 deselected)
RECORDED GREEN exit_code=0 passed=22  <- --lf re-run
RECORDED GREEN exit_code=0 passed=48  <- single file
```

All are stamped with the monolithic `COMMAND`. Leaving these open is negligent, not honest: `--lf` after a red run is the ordinary next step. The single repair that covers all of them is in the recorder: refuse when the counted total falls far below the previous record's 18,455. Not implemented, so it is a hypothesis.

**(c) Losing the sentinel.** An interrupted run is refused, but by accident: `parse()` rejects the chunk line's unknown words. The real hole is the opposite one. The runner sets `partial=bool(_ONLY) or START > 1`, which ignores `aborted`, `hung` and `membound`:

```
RECORDED exit_code=0 passed=16000 <- COMPLETE sentinel, but 3 chunks ABORTED with no summary
```

The runner's own exit code 1 does not reach the record in this probe; `record()` derived 0 from the counts. `record()` never requires `COMPLETE_SENTINEL`.

**Redirect or refuse under pytest?** Redirecting is not sufficient. The autouse fixture protects 1 module, and 8 test files contain a `.record(` call (by grep; not all confirmed to be this function). `record()` should refuse when `PYTEST_CURRENT_TEST` is set and `RECORD` is still the live path. Not implemented.

## 4. STRONGEST_FALSIFICATION

The Item 1 figures (75 of 167, 0 other tokens, 13 files) are not a measurement of the proposed regex. They are the output of a rule that exempts every bare `one`, so the panel was asked to judge a change that the evidence does not describe.

## What would refute me

- **Verdict:** a junit diff between monolithic and chunked showing 0 differing node outcomes.
- **Item 1:** the producer, corrected to match in context, still clearing all 11 failing cases, with no count-shaped sentence among those silenced.
- **Item 2:** a script where `guard()` writes and the run's output differs from the unguarded run.
- **Item 3:** 2 live entries that are genuinely the same question and share only dates.
- **A2 (c):** a `PYTEST_EXIT=` line in the chunked log that I missed.

## Disagreement

- **Section 2 told seats to run a harness that writes to the live tree.** `the_failed_load_mutations`, `the_partial_suite_mutations` and `chunked_suite` hard-code the founder's repository path. Two blind seats running the first concurrently could each "restore" the other's mutated bytes. That is Item 2's stranding hazard, issued by the brief. [SPECULATIVE: not executed, for that reason.]
- **"YOUR RUN WINS" is wrong for the pronoun figure.** My 509 of 1014 comes from a different population, not a better measurement. The figure depends on git history, which the producer never declares.
- **The leak rate's Poisson interval** treats daily generated reports as independent events. They re-emit the same authored sentences, so they are 1 population replicated. I did not test this.
- **A1 withdrew the recording claim, but `record()` still accepts a `COMPLETE` chunked log** and stamps it with the monolithic command. The withdrawal is prose; the code is unchanged.
- **Amendment 2 reads the figure moving as evidence for Item 1.** It is equally evidence that the instrument counts tokens.

TRIAGE | Pronoun producer applies CANDIDATE to the bare token, not the sentence | severity=CRITICAL | escalate=NONE | why=verification-integrity: the figures offered to justify a live gate change measure a different rule from the one proposed
TRIAGE | Candidate exempts genuine counts such as "Of the 6 seats, one did not answer" | severity=NON_CRITICAL | escalate=NONE | why=hides a rule-27 breach in prose only; no computed result changes
TRIAGE | Bare-number check judges only the first number word per sentence | severity=NON_CRITICAL | escalate=NONE | why=pre-existing; an exempt `one` already hides a later `five`, executed through the real lint
TRIAGE | Chunked run with aborted chunks emits COMPLETE sentinel and records green | severity=CRITICAL | escalate=NONE | why=false green on the record the experiment preflight reads; executed against record() with the real aggregate_lines
TRIAGE | record() accepts -k, --lf and single-file logs as a full suite | severity=CRITICAL | escalate=NONE | why=same false-green class as A2 on an ordinary path; 3 cases executed and stamped with the monolithic command
TRIAGE | Mutation harnesses hard-code the live repository path | severity=CRITICAL | escalate=NONE | why=a sandboxed seat following Section 2 mutates the live tree; concurrent seats could strand a mutation
TRIAGE | Textual indent of a harness body destroys multi-line anchors | severity=NON_CRITICAL | escalate=NONE | why=mechanism confirmed (anchor count 1 to 0); AST-checked repair delivered with 5 passing tests
TRIAGE | Mutation harness exits 0 when every mutation is skipped | severity=NON_CRITICAL | escalate=NONE | why=a harness that tested nothing reports a verdict and a clean exit; read from the code, not fixed
TRIAGE | ISO dates tokenised as figures in _figures | severity=NON_CRITICAL | escalate=NONE | why=false duplicate accusation B222 against B227; fixed, with mutation showing 2 tests go red
TRIAGE | record() can write the live record under pytest | severity=NON_CRITICAL | escalate=NONE | why=autouse redirect covers 1 module only; refusal at the write site proposed, not implemented
TRIAGE | Pronoun figure depends on undeclared git state | severity=NON_CRITICAL | escalate=NONE | why=irreproducible in a git-less sandbox (509 of 1014 against 75 of 167); cause inferred, not isolated

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/batch_the_chunked_suite_2026-11-30/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
