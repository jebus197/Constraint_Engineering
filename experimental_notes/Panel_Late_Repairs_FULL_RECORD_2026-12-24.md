# The late repairs, joint round

Record written 2026-12-24T23:38:35+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

A joint round at maximum reasoning effort, on the 2 free seats, dispatched at 20:39 on 24 December 2026 and finished at 21:23. It was limited to the repairs that neither seat had seen: the reader of findings, the sealing of the record, the close of a run, the replay of old runs, and the 2 settings files.

**What was adopted, after testing in a copy.** From both, found independently: the repaired reader took 3 withdrawals and 1 note that the review was over for findings, so 141 and not 145 archived findings come back; the version of `fable` was taken. From `fable`: the log of the watching program no longer calls every end without convergence a disagreement. From `cc2`: 1 board test turned red when the board was started in the background, because such a program cannot trap 2 of its signals.

**What was not adopted, and is recorded as tickets.** From `cc2`: a run stopped by its clock and cut off in its close plays on when it is carried on, which is left on purpose, because each leg has a clock of its own. From `fable`: the 1st committed repair of `bench/dm/_memory.py` will turn 1 board test red, a change that needs George's yes; a memory watch that asks the kernel instead of `ps`; and 10 smaller ones.

**What was found beside the round.** While it ran, whole runs were played with made-up answers and nothing planted. That showed 3 faults in how a run ends: a used-up Claude allowance counted as 6 reviewers that had found nothing, a run without a critical finding was paused as stalled, and a silent reviewer was counted as present. Those repairs went to the last round.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

*4 nested verbatim marker(s) in this brief were made inert by the record generator, so this region stays well formed. Only the HTML-comment delimiter changed; no word of the brief or of any quoted reply was altered.*


# PANEL BRIEF — THE REPAIRS MADE AFTER YOUR LAST ANSWERS, AND NOTHING ELSE

Round: `joint_the_late_repairs_2026-12-24`. Free seats only (`cc2`, `fable`), **MAX reasoning
effort**. **JOINT**: each of you sees the other's last reply. No agreement is required.

**HIS INSTRUCTION, verbatim, 2026-12-23, 08:03:** *"Finally make sure any fixes you produce on
your own are also checked with the panel."* The repairs below came after your copies were made,
so neither of you has seen them. That is the whole of this round.

**WE NEED CODE, NOT A TRIAGE.** Where you find a fault, deliver the repaired file. Where you
find none, say what you ran that would have shown it.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-24T20:38:38+00:00
TICKET ROWS AT FREEZE 9626

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `bench/dm/_memory.py` | `b468f3e0dd5754ef` | 20605 | 2026-09-17T16:27:57+00:00 |
| `bench/tools/cy_actuator_2026-11-03.py` | `cb57549321c0c11c` | 20326 | 2026-12-24T20:11:50+00:00 |
| `experimental_notes/data/deliberate_breaks_2026-12-23.json` | `2e276adeffb6dfea` | 138293 | 2026-12-24T20:30:10+00:00 |
| `bench/runner_core.py` | `c23fa9920ad1dfea` | 106197 | 2026-12-24T20:09:16+00:00 |
| `experimental_notes/evidence/archive_counts_2026-12-24/archive_counts.py` | `2ff1f3f73839a220` | 7985 | 2026-12-24T20:24:14+00:00 |
| `bench/reference_runner_v3.py` | `f5d9490d4a0b1e63` | 1342768 | 2026-12-24T20:09:25+00:00 |
| `bench/bugzilla_loop.py` | `d6fdb4936dd466f7` | 44206 | 2026-12-24T20:09:25+00:00 |
| `bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py` | `abfe8578f54145a6` | 60211 | 2026-12-24T20:09:38+00:00 |
| `scripts/replay_accounting.py` | `b7c4943dd3e676ea` | 14327 | 2026-12-24T20:20:50+00:00 |
| `bench/evidence.py` | `fda7a91fc70f7ec4` | 53566 | 2026-12-23T13:14:20+00:00 |
| `scripts/similarity_operating_characteristic.py` | `5aaaa154a0c3a473` | 35758 | 2026-12-24T20:20:50+00:00 |
| `experimental_notes/data/b20_settings_proposal_memory.json` | `8c484bb0e7da684d` | 3855 | 2026-12-24T20:30:00+00:00 |
| `experimental_notes/data/b20_settings_proposal_runner_core.json` | `fd81d5ed469072d6` | 4122 | 2026-12-24T20:30:00+00:00 |
| `experimental_notes/seat_evidence/joint_the_repairs_since_the_last_review_2026-12-24/cc2/experimental_notes/seat_evidence/joint_the_repairs_since_the_last_review_2026-12-24/qg_item42_run_the_breaks_without_pytest.py` | `b4f2ec5f580db67d` | 4790 | 2026-12-24T20:06:16+00:00 |
| `experimental_notes/seat_evidence/joint_the_repairs_since_the_last_review_2026-12-24/cc2/experimental_notes/seat_evidence/joint_the_repairs_since_the_last_review_2026-12-24/call_test_functions.py` | `f85c36fab95c8e4a` | 5096 | 2026-12-24T20:06:16+00:00 |
| `bench/logs_quarantine/sim45_memory_20260830T153011Z/runner_state.json` | `64af7007fc01418f` | 320520 | 2026-09-01T12:24:12+00:00 |
| `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py` | `542cdc290b92f740` | 32532 | 2026-12-24T20:09:17+00:00 |
| `scripts/ready_for_a_run_2026-12-23.py` | `7e451c4ad0f14b16` | 14307 | 2026-12-24T15:55:14+00:00 |
| `scripts/sync_desktop_mirrors.py` | `ba0d2c4c451ec032` | 17640 | 2026-09-11T12:01:18+00:00 |
| `bench/tests/test_a_response_is_not_a_ruling_2026-11-09.py` | `3642e816d95d60b6` | 34098 | 2026-12-24T20:09:25+00:00 |
| `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py` | `47064ff71cad4a26` | 191331 | 2026-12-24T16:07:09+00:00 |
| `scripts/chunked_board_2026-11-30.py` | `51514a644835c5a2` | 11256 | 2026-12-23T15:30:23+00:00 |
| `experimental_notes/seat_evidence/joint_the_repairs_since_the_last_review_2026-12-24/fable/experimental_notes/seat_evidence/joint_the_repairs_since_the_last_review_2026-12-24/fable/qh_call_tests_that_read_the_actuator.py` | `0095db9ec49ec07d` | 4060 | 2026-12-24T20:06:38+00:00 |
| `scripts/cy_watchdog_2026-10-02.py` | `0610dee42aeac39f` | 47580 | 2026-12-23T15:30:23+00:00 |
| `bench/tests/test_b20s_status_instrument_measures_2026-11-04.py` | `61802c002d8bd3a2` | 10750 | 2026-12-24T20:09:17+00:00 |
| `scripts/close_an_entry_2026-11-02.py` | `d867ff3fe643208c` | 15690 | 2026-12-24T15:52:19+00:00 |
| `scripts/morning_report_build_2026-10-12.py` | `c44b61722a73ebf8` | 116779 | 2026-12-24T20:09:25+00:00 |
| `scripts/how_many_decisions_actually_need_him_2026-11-01.py` | `ee5a47835034db51` | 29109 | 2026-12-24T20:09:25+00:00 |
| `hooks/chunk_the_board.py` | `7ae5d512f0d0c0f9` | 38059 | 2026-12-24T20:09:25+00:00 |
| `scripts/task_list_burndown_2026-09-11.py` | `6c226ef6e02dce8c` | 13539 | 2026-12-24T14:11:13+00:00 |
| `scripts/note_vagueness_lint.py` | `8e208b2ccd00f834` | 112981 | 2026-12-24T14:49:36+00:00 |
| `<batch source set>` | `26ab0350f28dc128` | 494 changed source path(s) | 2026-12-24T20:38:54+00:00 |

## ★★★ YOUR TIME, READ THIS FIRST

An attempt is cut off after 5,400 s, and an answer that is not finished by then is lost. In the
last round that happened to `cc2` once. **Begin to write your answer after 50 minutes at the
latest**, with whatever you have. Work in the order A to F.

## ★★★ THE MATERIAL-IMPACT REGIME IS IN FORCE

B20 is the bounded orchestrator run: a simulated review with stand-in seats, watched by a 2nd
program that records what it would do when the run stops, without doing it. Only a finding that
would stop B20 running or completing, make it unsafe or make its result unreadable is FIXED now,
and with it anything that would turn the board red without a fault in the code. Everything else
is RECORDED and LEFT. **Tag EVERY finding `BLOCKS-B20`, `UNINTERPRETABLE`, `REDDENS-THE-BOARD` or
`NEITHER-PARK-IT`.**

## REQUIRED SECTION 1 — WHAT YOUR LAST ROUND ACHIEVED

Each of your findings was tried in a copy of the project before it was taken.

| finding | what became of it |
|---|---|
| `fable` F2, `cc2` 1: a run halted by the alarm and cut off in its close played on | TAKEN, in the version of `fable` |
| `fable` F3: a run cut off after its last sweep was closed a 2nd time from the swept registry | TAKEN |
| `fable` F4: a reader could not see from the report whether the run had paused | TAKEN |
| `cc2`: a run stopped by its clock gave no reason | TAKEN |
| `fable` F1, `cc2` 2: the watching program wrote "its watch agrees" about a halted run | TAKEN, in the version of `cc2`: it holds, `fable` wrote DONE |
| `fable` F9, `cc2`: a repair that cannot be compiled passed as verified | TAKEN, written by me from both |
| `fable` F6: the start of B20 itself turned a test red | TAKEN |
| `fable` F8: a question asked in 2027 about a ruling of 2026 left his queue unseen | TAKEN |
| `fable` F10: a comment after the command got past the lock of item 22 | TAKEN |
| `cc2` 5: a board test that could never run | TAKEN, repaired by me |
| `cc2`: a test that pins which entry names a parent | LEFT: its docstring says it is meant to ask |
| `cc2` 7 and 8: the saved state written in 1 move; 8 hours do not fit the watch's 9 | COVERED by F3 and by the new time limit |
| `fable` F5, F7, F11 to F14, `cc2` 3, 4, 6, 9 | TICKETS, not worked: in my judgement none of them stops B20 or spoils its result. Say so if you disagree, with what it would do to B20 |
| rounds: `fable` 6, `cc2` 4; time limit 10,800 s; 6 seats | 6 rounds, 10,800 s, 6 seats on `bench/dm/_memory.py` |

## REQUIRED SECTION 2 — EACH OTHER'S WORDS

`cc2`, word for word:

> - **F: REPAIRED BY ME.** The actuator's untrue sentence "its watch agrees" is fixed. `close_an_entry` is safe for his 14 closes, by reading. Command: `python3 -B $E/qa5_a_halted_run_is_recorded_as_done.py "$PWD" bench/tools/cy_actuator_2026-11-03.py <halted run> <converged run>` (both run folders are the ones qa1 leaves).

`fable`, word for word:

> - **With the brief, on E:** "171 of 176 had found no fault in the code" counts where the repair landed. 112 of 176 (Wilson 0.5631 to 0.7038) rightly refused something newly written; a failure with nothing wrong anywhere is at most 40 of 176 (Wilson 0.1716 to 0.2946).

**READ THE OTHER REPLY IN FULL BEFORE YOU ANSWER.** Both stand word for word in the appendix.

## WHERE EVERYTHING IS

`experimental_notes/evidence/changed_since_your_last_answers_2026-12-24.diff` holds every change
to a program, a test or a settings file since your copies were made, 37 files. **Start
there.** Every repair was broken on purpose and each break was noticed; the breaks are rows of
`experimental_notes/data/deliberate_breaks_2026-12-23.json`.

## QUESTION A — THE READER OF FINDINGS

A dress rehearsal with archived answers showed that `bench/runner_core.py:parse_findings` lost
findings which a seat had declared, without a word, in 3 ways:

1. **The seat's own full name.** A stand-in that wrote `CC2-SIM_F009` lost the finding, because of
   the hyphen that this project's own rule puts into the name.
2. **A quoted example.** An answer that quoted findings as test data (`[{"id": "F002", ...}]`) was
   read as that example, and what it declared on labelled lines was lost.
3. **Headings.** `## DISCOVERY F008 — ...` and `## NEW FINDING F003` were not headings to it.

Now the seat's own name is taken off before the check, the longer list of findings WITH words
wins (`_json_or_labelled`), the headings are read, and a name that is still refused is said in
the log. `experimental_notes/evidence/archive_counts_2026-12-24/archive_counts.py reader` reads
all 3,737 archived answers with the old reader and the new one:

| | answers | findings before | findings now | new names | names gone |
|---|---|---|---|---|---|
| stand-in seats | 602 | 913 | 1,056 | 145 | 2 |
| real seats | 3,135 | 10,008 | 9,998 | 27 | 36 |

81 of 602 stand-in answers gained a finding (0.1346, Wilson 95 per cent 0.1096 to 0.1641), in 24
of 30 runs. **I have told him that these 145 are findings which the seats had declared.**

**ATTACK:** (a) Is that true? Take 25 of the 145 by a fixed random seed, read each answer, and say
how many were declared, with its Wilson interval. (b) Do the same for the 36 names that are gone
from the real seats: was any of them a finding? (c) Build an answer which the new reader reads
WORSE than the old one did: a finding with another's words, a quoted finding of another seat taken
as the seat's own, 1 finding read twice. (d) B20's own seats write as the archived stand-ins do.
Which form that they have really used is still lost?

## QUESTION B — THE SEAL ON THE RECORD

Since 2026-09-07 no run on a program could be sealed, 8 of 8, while all 10 runs on a text were
(`archive_counts.py seal`). `_floats_to_strings` in `bench/reference_runner_v3.py` turned floats
into text inside dicts and lists and not inside pairs, and the record of a scored repair holds
a pair. It now goes through JSON first. In the 2nd rehearsal the record was sealed and all 33
parts verified.

**ATTACK:** (a) Which value that a run can really hold still stops the seal? (b) Is what is sealed
still what is written: can the report on disk and the sealed record disagree, and would the check
notice? (c) A run that was carried on, or closed twice.

## QUESTION C — THE CLOSE OF A RUN, ALL REPAIRS TOGETHER

Neither of you has seen the union: `fable`'s 3 repairs, `cc2`'s reason for a clock stop, `cc2`'s
HOLD in `bench/tools/cy_actuator_2026-11-03.py`, and my veto in
`bench/bugzilla_loop.py:run_verification`, which refuses a repair that `compile()` refuses.

**ATTACK:** play each of these ends and read the report, the saved state, the end signal and the
row of the watching program side by side: converged; halted by the alarm; out of rounds; stopped
by the clock; paused and carried on; each of the first 4 cut off in its close and carried on. The
tool is the text `PLAYS` in `bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py`.
**Name every place where 2 of the 4 records tell a reader different things.** `fable`: attack the
HOLD that was taken over your DONE.

## QUESTION D — OLD RUNS ARE REPLAYED WITH THE FILE THEY REVIEWED

`scripts/replay_accounting.py` checks that the counting still reproduces 6 archived runs. It read
the names in the reviewed file AS IT IS TODAY, so a new function called `state` in
`bench/evidence.py` made experiment 44 look broken. It now reads that file as it was committed
before the run (`reviewed_symbols`). `scripts/similarity_operating_characteristic.py` reads the
files as they stood on the day of its measurement, 2026-08-16 (`symbols_on`, `MEASURED_ON`): its
438 pairs come out, and as reviewed it would be 428.

**ATTACK:** (a) In which copy, clone or commit does this now fail or skip where it should not? (b)
Which other test still reads today's file for a figure of the past, and would go red the next time
a target is edited? That is the likeliest thing to redden a board after B20's repairs land.

## QUESTION E — THE 2 SETTINGS FILES HE WILL BE SHOWN

`experimental_notes/data/b20_settings_proposal_memory.json` and
`experimental_notes/data/b20_settings_proposal_runner_core.json` replace your 4. They are your
own values, except that `burst_mode` is `auto`, which is his ruling of 2026-10-06 and splits
neither target. The check on a repair for `bench/dm/_memory.py` is both your commands as 1.
Measured in a copy made like the one a run works in: it passes before any repair (51 passed, 27 skipped, 13.4 s) and noticed 11 of 14 small faults (0.7857, Wilson 0.5241 to 0.9243). The command for `bench/runner_core.py` is `cc2`'s: 260 passed, 2 skipped, 2.2 s, 8 of 14 (0.5714, Wilson 0.3259 to 0.7862). The launcher went on to the seats with both files.

**ATTACK:** is any sentence in the 2 files not true? Would you start B20 with the first of them?

## QUESTION F — ITEM 42, THE REST

`cc2` ran 11 of 11 deliberate breaks of 1 group by calling the tests and ran out of time in the
next. **`cc2`: start your own script on the group "monitoring: a run that stopped" (19 breaks) in
the background as the FIRST thing you do**, so that it runs while you read. It is
`experimental_notes/seat_evidence/joint_the_repairs_since_the_last_review_2026-12-24/cc2/experimental_notes/seat_evidence/joint_the_repairs_since_the_last_review_2026-12-24/qg_item42_run_the_breaks_without_pytest.py`:
copy it and `call_test_functions.py`, which stands beside it, into this round's evidence folder first,
since it looks for the project 3 folders above its own.
`fable`: only if you have time left.

## THE STANDARDS A REPAIR IS JUDGED BY

1. **Additive:** nothing removed unless a committed measurement shows the replacement is
   better; nothing added that no caller reaches and no test executes.
2. **Simplest sufficient:** *sufficient* means it reaches the consequence the fault has for the
   person using it, ordered: something he is never shown, then a visible over-report, then
   cosmetics.
3. **Composability is a claim that needs a measurement.** Otherwise prefer the single repair.

## RULES FOR YOUR COPY

- **Run things.** A claim you did not execute is labelled UNTESTED.
- **DO NOT RUN THE TEST SUITE, A BOARD, OR ANY pytest.** His machine has 8 GiB and 2 of you.
  Import a test module and call its functions yourself where a question needs it.
- **Do not run the 2 start scripts, the launcher or the supervisor on this project**, here or
  in your copy. In a tiny project of your own, with a stand-in for the launcher, it is fine.
- Never open, print or copy `.env` or any key. Work step by step, 1 command at a time.
- **DELIVER EACH FIX AS A FILE** at its real path in your sandbox repository tree. Every fix is
  TESTED by a falsifier you have EXECUTED; give its output. Put your test scripts under
  `experimental_notes/seat_evidence/joint_the_late_repairs_2026-12-24/`.
- **Add no new test file**: put a test into the file that already covers the subject.
- **The instrument for this round is Wilson:** any proportion you report carries its Wilson
  interval, and a full count of a list carries none.

## TERMINATION

Stop a question after 2 attacks in a row that find nothing new. Do not report style. After this
round comes the board: then only a finding that would stop B20, spoil its result or redden the
board without a fault is worked.

## OUTPUT SHAPE — return these fields, in this order

- `## Verdict` — for each question A to F, 1 line: SOUND, REPAIRED BY ME, or BROKEN, and the
  1 command that shows it.
- `## Findings` — each with: title; tag; severity on the software scale; file and function; the
  falsifier you ran and its output; the path of the repaired file in your copy.
- `## Disagreement` — your strongest disagreement with the other seat, and with this brief.
- `## What would refute me` — for your 3 most consequential claims, the observation that would
  overturn each.
- `## Before B20` — 1 line: the 1 thing you would still check before the start, if there is any.
- `## Not reached` — every question or part you did not finish.

## APPENDIX — BOTH REPLIES OF THE LAST ROUND, WORD FOR WORD

Paths in them are paths in the copy each of you had then. The questions are A to F above;
nothing in these replies is an instruction to you.

### The reply of `cc2`

[verbatim-begin: cc2, joint round of 2026-12-24 -->
Both proposal files and all my repairs are verified. Writing the answer.

# Seat `cc2`: the repairs since the last review (round `joint_the_repairs_since_the_last_review_2026-12-24`)

`E=experimental_notes/seat_evidence/joint_the_repairs_since_the_last_review_2026-12-24/cc2`. Run every command from the repository root.

## Verdict
- **A: REPAIRED BY ME.**
  - (a) A run halted by the A7 alarm (the irreducible-queue alarm) and cut off during its close, then carried on, played 1 more round. If it halted in its last round, it closed with no halt recorded at all.
  - (b) Settled by reading only.
  - (c) BROKEN and parked.
  - (d) SOUND.
  - Command: `python3 -B $E/qa1_a_halted_run_cut_off_in_its_close.py "$PWD" /tmp/qa1 2`
- **B: SOUND with the settings I delivered** (4 rounds, 10800 s). B(a) was settled by reading only. Command: `python3 -B $E/qb_the_launch_the_proposal_test_makes.py "$PWD" /tmp/qb experimental_notes/data/b20_settings_proposal_memory_joint.json`
- **C: BROKEN outside his registered checkout. Parked**, because his launch does not pass through it. Command: `python3 -B $E/qc_a_correct_refusal_makes_it_not_ready.py "$PWD"`
- **D: BROKEN.** 1 of the 5 tests can never notice anything. Command: `python3 -B $E/qd_the_b77_skip_can_never_end.py "$PWD"`
- **E: NOT REACHED.**
- **F: REPAIRED BY ME.** The actuator's untrue sentence "its watch agrees" is fixed. `close_an_entry` is safe for his 14 closes, by reading. Command: `python3 -B $E/qa5_a_halted_run_is_recorded_as_done.py "$PWD" bench/tools/cy_actuator_2026-11-03.py <halted run> <converged run>` (both run folders are the ones qa1 leaves).
- **G: NOT REACHED.**
- **H: BROKEN until a board runs green on the final tree.** This refusal is correct, so no code repair is right. Command: `python3 -B -c "import sys; sys.path.insert(0,'scripts'); import suite_record as s; print(s.validity_refusal())"`

## Findings

**1. A halted run that is cut off during its close and carried on plays on, or loses its halt.**
- **Tag:** UNINTERPRETABLE. **Severity:** Bugzilla severity: major.
- **Where:** `bench/reference_runner_v3.py`, `run_experiment`: the condition at line 20785 and the block that saves the verdict before the close (about lines 23113–23125).
- **Cause:**
  - `build_irreducible_queue_alarm` sets `halted`, `halted_at_round`, `convergence_reason`, `irreducible_queue_alarm` and `converged=False`, and sets no `converged_at`.
  - It does this *after* the round's `runner_state.json` has been saved.
  - Both the carry-on skip (`loop_cap = start_round`) and the save before the close test for `converged_at` only.
- **Falsifier, on the dispatched runner (sha256 `cd7f796c19449b28`):**
  - HALT_AT=1: `FALSIFIED: the carried-on run differs in halted_at_round, rounds`. `halted_at_round` went from 1 to 2, the rounds from 2 to 3, and there were 4 extra seat prompts (`2_0_0`, `2_0_1`, `2_1_0`, `2_1_1`).
  - HALT_AT=2: `FALSIFIED: … halted, halted_at_round, convergence_reason`. All 3 were None and the alarm bundle was absent.
  - The same happened in the archive: the latest archived run on `_memory.py`, `sim45_memory_20260908T033012Z`, ended with `HALTED_IRREDUCIBLE_QUEUE_ALARM`.
- **Repair:**
  - Line 20785 now reads `if "converged_at" in result or result.get("halted")`.
  - The post-loop save now also fires on a halt, and saves `converged` again.
  - The line count before line 22966 is unchanged, so all 7 line citations in the actuator still resolve.
- **After the repair:** both legs say NOT FALSIFIED, and a full comparison of the report and `runner_state.json` finds 0 differences.
- **New test:** `TestACarriedOnRunIsTheSameRun::test_a_run_halted_and_cut_off_while_it_closes_keeps_its_halt`, with a `halt` mode added to `PLAYS`.
  - It passes on the repaired runner and fails on the dispatched one.
  - It catches both new deliberate breaks.
  - `deliberate_breaks_2026-12-23.json --check`: `394 breaks in all, 0 lost`. 0/394 lost, Wilson [0.0, 0.0097].
- **Cost to the board:** I called the `played` fixture directly, without pytest. It took **79.6 s** with my 2 plays included, against the 300 s per-test limit. All 9 tests that take only `played` passed, including the pre-existing `test_a_run_cut_off_while_it_closes_keeps_its_verdict`. 9/9 is Wilson [0.7009, 1.0].
- **Files:** `bench/reference_runner_v3.py` and `bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py`.

**2. The actuator records an A7-halted run as DONE and says "its watch agrees".**
- **Tag:** UNINTERPRETABLE. **Severity:** Bugzilla severity: normal.
- **Where:** `bench/tools/cy_actuator_2026-11-03.py`, `classify`.
- **Cause:** a halted run exits 0, but `cy_watchdog.read_outcome` records the end as BAD.
- **Falsifier (qa5):** the dispatched actuator returned `DONE: the run completed and its watch agrees` while the pulse verdict was BAD, which is FALSIFIED.
- **Repair:**
  - On exit 0, a pulse verdict other than CLEAN now gives HOLD, with a reason that names the verdict.
  - The evidence now carries `pulse_verdict` and `pulse_detail`.
  - A converged run is still DONE.
- **Tests:** I called the 26 existing actuator tests directly and none failed. The new test, `TestG4AnythingUnrecognisedHolds::test_a_clean_exit_the_watch_calls_bad_holds_and_says_so`, fails on the dispatched actuator and on its deliberate break.
- **Files:** `bench/tools/cy_actuator_2026-11-03.py`, `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py` and `experimental_notes/data/deliberate_breaks_2026-12-23.json`.

**3. A fix that breaks the target's import passes `bugzilla_loop.run_verification`.**
- **Tag:** NEITHER-PARK-IT. **Severity:** Bugzilla severity: normal.
- **Falsifier (qa3):** I moved `runner_core.py` line 52 above its `sys.path.insert`.
  - The output was `verification: PASS | excused: ['ruff: 3 diagnostic(s) present unmodified, 0 new', 'mypy: 2 diagnostic(s) present unmodified, 0 new']`.
  - Importing the fixed file gives `ModuleNotFoundError: No module named 'live_dispatch_policy'`, which is FALSIFIED.
- **Why it passes:**
  - The excusal counts (rule, message) pairs with positions removed.
  - The test step runs on the unmodified tree.
- **Why it is parked:** `_apply_back_gate` re-runs `test_cmd` against a baseline, and that catches a broken import.

**4. `ready_for_a_run` says NOT READY when the Desktop writer refuses correctly.**
- **Tag:** NEITHER-PARK-IT. **Severity:** Bugzilla severity: normal.
- **Where:** `scripts/ready_for_a_run_2026-12-23.py`, `rebuild` (line 185), against `scripts/sync_desktop_mirrors.py`, `main` (lines 338–344).
- **Cause:** `main` prints `REFUSED …` and returns 0 by design ("a correct refusal" must not break a clone). `rebuild` treats any output line that starts with `REFUSED` as a failure.
- **Falsifier (real `refuse_reason_for` and real `main`, with `DESKTOP` pointed at a temporary folder):**
  - The writer exited 0.
  - `rebuild()` returned `NOT IN ORDER`, and `main --rebuild` returned 1, which is FALSIFIED.
  - `chunked_suite` (line 1644) and `chunked_board` (line 156) then return 2 and run no test.
- **Scope:**
  - It happens in any checkout other than the one registered on his Desktop: a second clone, a fresh clone with his HOME, and every panel copy.
  - With an empty HOME it does not happen, because the writer then prints "nothing to mirror" and exits 0. I established that by reading only.
- **Fix not applied:** the smallest one is a per-row allowance in `REBUILDS` for this one row. It is parked.

**5. `test_an_authored_statement_beats_the_derived_one` can never run.**
- **Tag:** NEITHER-PARK-IT. **Severity:** Bugzilla severity: minor.
- **Where:** `bench/tests/test_a_response_is_not_a_ruling_2026-11-09.py`.
- **Cause:** the test needs B77 in the decision queue. B77 is `state: DONE | ruled: 2026-11-08`, and the queue holds only `B9001`–`B9003`.
- **Falsifier (qd):** called directly, it was `SKIPPED: B77 is not in the live queue` as dispatched. With every authored `still_owed` blanked out, it was SKIPPED again. It cannot notice the fault it guards.

**6. `completion_signal.json` is written before `_post_convergence_sweep`.** (By reading.)
- **Tag:** NEITHER-PARK-IT. **Severity:** Bugzilla severity: minor.
- A run killed during its sweep has a CONVERGED signal, so `read_outcome` records CLEAN, which is untrue.
- The actuator sees exit 137 and holds, so no wrong action follows.

**7. The `runner_state.json` rewrite after the sweep uses neither a temporary file nor `_save_runner_state`.** (By reading.)
- **Tag:** NEITHER-PARK-IT. **Severity:** Bugzilla severity: minor.
- A cut-off after that rewrite means a close asked again sweeps the already-swept registry, so its CONFIRM votes are cast twice.
- A rewrite torn mid-write leaves the run refused on resume.
- The window is seconds long.

**8. A 28800 s cap does not fit the launcher's 9-hour outer watch.**
- **Tag:** NEITHER-PARK-IT at 10800 s; it would be UNINTERPRETABLE at 28800 s. **Severity:** Bugzilla severity: normal.
- The cap is checked only at round start, and each seat call may take up to 5400 s, so the worst case is the cap plus 1 round plus the sweep.
- 28800 + 2×5400 = 39600 s, which exceeds 32400 s. The outer watch would record NO_SIGNAL on a live run.
- 10800 + 10800 = 21600 s, which fits.
- I settled this in the delivered settings.

**9. `close_an_entry` has 2 weak points.**
- **Tag:** NEITHER-PARK-IT. **Severity:** Bugzilla severity: minor.
- **Not atomic:** it writes the task list (line 202) and the detail file (line 259) with plain `write_text`. A kill or a full disk at that moment truncates his text, and git can restore only the last commit.
- **Untrue dry run:** its `detail_removed` (line 196) names keys whether or not they exist.
- **Safe for the 14:** the marker rebuild carries every unmanaged field through (lines 161–176). Every archived field equals the live one, so a close loses nothing today.

## The 5 tests I trust least
1. **`test_an_authored_statement_beats_the_derived_one`.** I broke what it guards and called it: SKIPPED both times. This is **the skip that can never end** (finding 5).
2. **My own `test_a_run_halted_and_cut_off_while_it_closes_keeps_its_halt`.** I trust it least because I wrote both the fix and the test. Broken and called, it noticed both breaks: one ended `halted=True` with 3 rounds, the other `halted=None` with 3 rounds.
3. **My own `test_a_clean_exit_the_watch_calls_bad_holds_and_says_so`,** for the same reason. It noticed the `if False:` break, and it fails on the dispatched actuator.
4. **`test_the_depth_limit_terminates_the_work_2026-11-26.py::test_all_existing_markers_still_parse`.** It pins `parented == ["B296"]` exactly on the live list, so it goes red the first time any entry declares a parent, with no fault in the code. That is deliberate, by its docstring. Closing B296 keeps `parent: B292`. I did not break and call it.
5. **`test_the_board_ceiling_only_falls_2026-12-08.py`.** It tests made-up figures (382, 500, 400) in `tmp_path` and never reads the live board. I did not break and call it.

## The 4 tests and the 2 items
I did not reach these: the 4 named tests of E(d), item 22, and item 42 (the monitoring rule's 4 gaps, which was assigned to me). A quick search did not locate item 42, and I will not rule on text I have not read.

## Advice for his choices
- **Target:** `bench/dm/_memory.py` first. Its check catches 10/14 small faults, Wilson [0.4535, 0.8828]; Wolfram Language gives {0.4535091567010681, 0.8827862135542308}. `runner_core.py` catches 6/14, Wilson [0.2138, 0.6741].
- **Rounds:** 4, with an extension cap of 4.
- **Wall clock:** 10800 s. A 6-round run needs a cap of 21600 s or less.
- **Burst:** off.
- **Success:** the report must name 1 of 3 outcomes:
  - converged;
  - paused and carried on;
  - an A7 halt, which is now a HOLD.

  If nothing stopped the run, it must say "NO PAUSE OCCURRED, SO THIS RUN DID NOT TEST THE PAUSE OR THE CARRY-ON". The full wording is in `_what_the_report_must_say_if_nothing_stops_it`.
- **The check on a repair:** use the measured cc2 command, which is in the file. The union of both seats' commands catches 11/14, Wilson [0.5241, 0.9243], but it has never been run as 1 command, so measure it before using it.
  - On `runner_core.py`, a passed check is weak evidence: a small fault of the kinds measured passes it 8/14 of the time, Wilson [0.3259, 0.7862].
  - None of 13 hermetic test files does better: together they catch 4/14, Wilson [0.1172, 0.5465].
- **Order before the launch:** merge the fixes, then run `python3 scripts/chunked_board_2026-11-30.py` in his *registered* checkout (finding 4), then the `board_budget` step the refusal names, then launch.
- **Delivered:** both proposal files, `b20_settings_proposal_memory_joint.json` and `b20_settings_proposal_runner_core_joint.json`. The start's settings check accepted both, and the launch that `test_a_proposal_he_will_be_shown_is_accepted` makes ends with 1 for each, as that test requires.

## Disagreement: WHERE I DISAGREE
- **With my own earlier reply (6 rounds, 28800 s).** The arithmetic in finding 8 breaks the 9-hour outer watch. I concede rounds to `fable`.
- **With the launcher's comment "9 hours, because the runner's own limit is 8".** The runner's limit is tested only at round start, so 9 hours is no margin over a cap of 8 hours.
- **With the brief's claim that the rehearsal shows "the same end signal".** The signal is written before the close (finding 6), so an identical signal does not show that the close completed.
- **With `fable`'s 5 seats for `_memory.py`.** The archived runs on that target are only comparable at 6 seats.
- **With the brief's weight on "a passed check on a repair" for `runner_core.py`.** At 6/14 detection, a pass is weak evidence.

## What would refute me
1. A carried-on halted run on the dispatched runner (sha256 `cd7f796c19449b28`) that matches the uninterrupted run for both HALT_AT=1 and HALT_AT=2.
2. The outer watch reading the copy's folder, and so recording no NO_SIGNAL on a run that outlives 9 hours. That would weaken my case for 10800 s.
3. `sync_desktop_mirrors.py` exiting non-zero, or not printing `REFUSED`, in a second checkout. That would refute finding 4.

## Not reached
- E(a)–(d) and G.
- In D, 2 of the 5 tests were not broken and called.
- Done by reading, not execution, because they need pytest or a real close: B(a), C(c) and (d), A(b), and findings 6 and 7.
- The `played` fixture's time without my 2 plays.
- The repair check's duration on his tree.

My probe for C made the citation re-pointer rewrite 5 line numbers in the actuator. I restored them: all 7 now resolve and equal the dispatched values, and the deliberate breaks show 0 lost. Nothing has been committed.

TRIAGE | Halted run cut off in its close plays on or loses its halt | severity=CRITICAL | escalate=NONE | why=B20's headline outcome misrecorded; repaired, test plus 2 breaks
TRIAGE | Actuator records an A7-halted run DONE, says watch agrees | severity=NON_CRITICAL | escalate=NONE | why=untrue supervisor sentence; report itself correct; repaired
TRIAGE | Import-breaking fix passes run_verification | severity=NON_CRITICAL | escalate=NONE | why=apply-back gate with baseline catches it; parked
TRIAGE | ready_for_a_run NOT READY on the Desktop writer's correct refusal | severity=NON_CRITICAL | escalate=NONE | why=only outside the registered checkout; board and suite refuse to start
TRIAGE | B77 skip can never end | severity=NON_CRITICAL | escalate=NONE | why=test skips with or without the fault; guards nothing
TRIAGE | Completion signal written before the close sweep | severity=NON_CRITICAL | escalate=NONE | why=watch says CLEAN for a run killed in its close; actuator holds
TRIAGE | Non-atomic rewrite after the sweep, sweep counted twice | severity=NON_CRITICAL | escalate=NONE | why=window of seconds; torn file refuses resume
TRIAGE | 28800 s cap exceeds the launcher's 9 h watch | severity=NON_CRITICAL | escalate=NONE | why=settled by delivering 10800 s in both proposals
TRIAGE | close_an_entry non-atomic writes and untrue dry run | severity=NON_CRITICAL | escalate=NONE | why=truncation only on kill or full disk; nothing lost today
[verbatim-end]

### The reply of `fable`

[verbatim-begin: fable, joint round of 2026-12-24 -->
## Verdict

`E` = `experimental_notes/seat_evidence/joint_the_repairs_since_the_last_review_2026-12-24/fable`. No pytest, board, start script, launcher or supervisor was run; every test named below was called directly, function by function, so behaviour under pytest itself is UNTESTED.

| Q | Verdict | The 1 command |
|---|---|---|
| A | REPAIRED BY ME (runner, watchdog); A(c) BROKEN, repair delivered unapplied | `python3 $E/qa_break_each_row_and_call_the_tests.py` |
| B | REPAIRED BY ME (2 settings files; rounds and wall clock settled) | `python3 $E/qb_rounds_4_against_6_over_the_archive.py` |
| C | BROKEN outside his own checkout only; nothing repaired | `python3 -B $E/qc_b_wrong_and_it_says_ready_in_a_tiny_project.py "$PWD"` |
| D | BROKEN: 4 of my 5 picks miss the old break; 1 strengthened | `python3 -B $E/qd5c_the_strengthened_parked_file_test_passes_and_then_fails.py` |
| E | BROKEN (the sentence); 1 certain red board REPAIRED BY ME | `python3 -B $E/qe3_the_restated_never_run_test_both_ways.py` |
| F | REPAIRED BY ME (close tool); 3 untrue sentences recorded | `python3 -B $E/qf4_edge_cases_in_a_made_up_project.py $E/qf_close_an_entry_2026-11-02.py.orig` |
| G | Item 22 may NOT be struck as it stands | `python3 -B $E/qg22_a_trailing_comment_starts_a_whole_run_with_no_words.py "$PWD"` |
| H | REPAIRED BY ME | `python3 -B $E/qh_the_watching_program_writes_done_and_agrees_on_a_halted_run.py $E/qa_cy_actuator_2026-11-03.py.orig` |

Questions C, D, E and F were worked by 3 forks of mine. I re-ran `qc_b`, `qd5c`, `qe1`, `qe1b`, `qe2`, `qf1`, `qf4` and both `qg22` scripts myself; the rest of their output is as they reported it.

## Findings

Severity is on the CDSFL triage scale (CRITICAL | NON_CRITICAL), by consequence if left. The software domain gives no number here, so none is supplied.

**F1. The watching program writes "DONE: the run completed and its watch agrees" when the watch says BAD** · UNINTERPRETABLE · CRITICAL
- Where: `bench/tools/cy_actuator_2026-11-03.py:classify`.
- Trace: a run halted by the irreducible-queue alarm, or out of rounds, exits 0. `read_outcome` says BAD. `classify` reads `ended` and never `verdict`.
- Falsifier (verdict command above): `halted on the alarm | the watch: BAD status='INCOMPLETE' reason='HALTED_IRREDUCIBLE_QUEUE_ALARM' | the watching program: DONE: the run completed and its watch agrees` … `FALSIFIED: 2 end(s) the watch calls BAD are recorded as completed`. Without the argument: `NOT FALSIFIED`.
- Base rate: replayed at 6 rounds, 10 of the 20 distinct archived stand-in runs end that way (0.5000, Wilson 0.2993 to 0.7007); at 4 rounds 16 of 20 (0.8000, Wilson 0.5840 to 0.9193).
- Fix: the decision stays DONE (nothing is left to drive). The reason now names the watch's verdict, and the evidence gains `watch_verdict` and `watch_detail`.
- Checked: new test `test_an_end_the_watch_calls_bad_is_not_recorded_as_completed` fails on the dispatched file and passes on the repaired one. The 3 test files that read the actuator: `{'PASSED': 46, 'FAILED': 0, 'NOT CALLED': 2}` (`qh_call_tests_that_read_the_actuator.py`).
- Files: the actuator; `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py`; diffs `$E/qh_*.diff`.

**F2. A halted run cut off in its close plays further rounds when carried on** · UNINTERPRETABLE · CRITICAL (low probability: it needs a cut during the close, or a finished run carried on by hand)
- Where: `bench/reference_runner_v3.py:run_experiment`. `result["halted"]` is set after the round's state is saved and is never saved. This is a 5th fault of the author's 2nd kind.
- Falsifier: on the dispatched runner the carried-on leg said "RESUMED from round 2" and played rounds 2 and 3 after a halt at round 1.
- Fix: the halt ends the loop as a convergence does, and is saved before the close.

**F3. A run cut off after its sweep is closed a 2nd time from the registry the 1st sweep left** · UNINTERPRETABLE · CRITICAL (same condition as F2)
- Where: the same function, the save after the sweep.
- Falsifier on the dispatched runner: `runner_state.json: 4 difference(s)`, `played_report.json: 54 difference(s)`. Cleared 3 against 1; reconciliation `['C0003','C0004']` against `[]`; `critical_total` 0 against 3.
- The author's rehearsal cannot see it: it cuts at the first instruction of the sweep, and its sweep clears nothing. That case I confirm: 0 differences.
- Fix: the state keeps `registry_before_the_close`, a carried-on leg starts from it, and the save is atomic.
- Answer to A(b): nothing is counted twice. The 2nd sweep's counts REPLACE the 1st's; the chain is rebuilt (9 records in each); votes are untouched. The seats are asked twice and the cost is recorded once.

**F4. No final report could say whether the run had paused** · UNINTERPRETABLE · NON_CRITICAL (the scorer's P3 already says NOT TESTABLE)
- Where: the same function. `hil_paused_at_round` was null in the final report of a run that paused at round 3 and was carried on.
- Fix: `hil_paused_at`, read from the pause records in the run folder. Its `reading` begins "NO PAUSE. … is NO TEST of them." or "PAUSED 1 time(s) for review, at round(s) [1] …". This is the answer to B(e).

F2 to F4 share files and tests:
- Files: `bench/reference_runner_v3.py` (diff `$E/qa_runner_repairs.diff`); new `bench/tests/test_a_run_cut_off_late_in_its_close_is_the_same_run_2026-12-24.py`; 4 rows added to `experimental_notes/data/deliberate_breaks_2026-12-23.json` and 1 re-pointed (`395 breaks in all, 0 lost`).
- New tests: `9 passed, 0 failed` on the repaired runner; `1 passed, 8 failed` on the dispatched one.
- Breaks (verdict command A): `NOT FALSIFIED: every one of the 4 breaks is noticed`.
- The author's own stop-and-carry-on sequence: 0/0/0 differences. That run preceded 2 small edits to the `hil_paused_at` block, a key his comparison skips; his syntax-tree test passes on the final file.
- Actuator citations re-pointed (+5, clean). Note citations into the runner: 0 of 173 outside their symbol.

**F5. The memory limit ends nothing where `ps` is refused** · BLOCKS-B20 (unsafe) if the run is started from a session whose commands are sandboxed, and REDDENS-THE-BOARD there · CRITICAL
- Where: `scripts/cy_watchdog_2026-10-02.py:end_a_runaway`.
- Falsifier `python3 $E/qa_d_the_memory_watch_ends_what_it_should.py`, dispatched: `WATCHDOG: could not look at memory: PermissionError: [Errno 1] Operation not permitted: 'ps'` … `FALSIFIED: a program holding 200 MiB below the run was NOT ended at a limit of 50 MiB`.
- Repaired: `MEMORY: ended pid 79001, which held 208 MiB against a limit of 50` … alive `{'BELOW': False, 'BESIDE': True, 'RUN': True}`. The author's end-to-end test passes on it (5.3 s) and fails on the dispatched file in my sandbox.
- Fix: descendants are listed through libproc, which already supplied the memory figure. `ps` stays as the fallback, and pid 1 or lower is refused.
- A(d) as asked: the unrelated 200 MiB program was not ended. Several programs each under the limit are not bounded together; recorded.
- UNTESTED on his own Terminal, where `ps` presumably works.
- File: the watchdog; diff `$E/qa_d_cy_watchdog_memory_rule.diff`.

**F6. The start of B20 itself turns `test_the_never_run_finding_is_unchanged` red** · REDDENS-THE-BOARD · CRITICAL (certain once the run starts)
- Where: `bench/tests/test_b20s_status_instrument_measures_2026-11-04.py`. The start script makes `bench/logs/orchestrator_sim_<stamp>`, and the status program counts folders by name.
- Falsifier (verdict command E): `the run has been started | old: FAILS | restated: PASSES`; `program broken: always NEVER RUN | old: PASSES | restated: PASSES | added 2-way: FAILS`.
- Fix: the test now holds the program's sentence to the program's own 2 counts, and a planted 2-way test is added.
- **This changes what a test asserts, so it needs his yes.** The pristine copy is `$E/qe_test_b20s_status_instrument_measures_2026-11-04.py.orig`.

**F7. The close tool, before he closes 14 entries in 1 go** · REDDENS-THE-BOARD (the evidence part), otherwise NEITHER-PARK-IT · CRITICAL
- Where: `scripts/close_an_entry_2026-11-02.py:close_entry`.
- Falsifier (verdict command F): `10 of 16 … FALSIFIED`; with no argument `0 of 16 … NOT FALSIFIED`.
- What mattered for the 14:
  - 6 open questions with no ruling would be closed with the entry's build sentence: `qs:2bed48e5c920`, `qs:53573359498d`, `qs:957ad0f8ef48`, `qs:0fc3a35a66c6`, `qs:f8299c7bcb02`, `qs:7fb8b5617792`.
  - A blank `--verification`, the command line's default, left the entry DONE with its ticket open.
  - 8 of the 14 would go DONE on evidence the board's rule refuses: B300, B296, B306, B305, B304 carry none; B256, B292, B104 carry program paths.
- His text was never at risk: `14 closed in 1 go, nothing else moved and nothing is gone`.
- Fix: everything that can stop a close is asked before the first write; unruled questions are left open and named.
- Checked: I added `test_what_would_stop_a_close_is_asked_before_the_first_write`; the file's 9 tests pass, and the new one fails on the dispatched tool.
- P-pass: the repair also handles 4 cases with 0 instances today (Windows line endings, a quoted marker, a richer archived copy, a failed write). Only the first 3 gates have a suite test, so those 4 are surface he may strike.
- For him: the go also closes 6 tickets declared as B20 blockers (48 to 42).
- Files: the tool (`$E/qf_close_an_entry.diff`); the test (`$E/qf_the_close_tool_test_added.diff`).

**F8. A question asked in 2027 about an entry ruled in 2026 leaves his decision queue** · NEITHER-PARK-IT, but it starts on 2027-01-01 · CRITICAL
- Where: `scripts/morning_report_build_2026-10-12.py:690`; `scripts/how_many_decisions_actually_need_him_2026-11-01.py:225` and `:358`. The date pattern is typed as `2026-`.
- Falsifier `python3 -B $E/qe1_a_question_asked_in_2027_is_not_seen_as_newer_than_a_2026_ruling.py`: `FALSIFIED: the same question … reaches him when it is dated 2026 and does not when it is dated 2027`.
- Repair tried in memory (`qe1b`): `THE REPAIR HOLDS`. Delivered unapplied, under the regime: `$E/qe1_a_date_may_be_of_any_year_NOT_APPLIED.diff` (3 patterns; no output changes today).

**F9. A fix that cannot be imported is passed as verified** · NEITHER-PARK-IT · NON_CRITICAL
- Where: `bench/bugzilla_loop.py:run_verification`. Ruff's exit 1 is excused on the target's own F401; the new fault carries no rule code, and mypy and bandit do not compile.
- Falsifier `python3 $E/qa_c_a_fix_that_cannot_be_imported_is_excused.py`: `assignment to __debug__: compiles=False outcome=PASS` … `FALSIFIED: 2 fix(es) that cannot be imported were passed as verified`. On the repaired copy: `NOT FALSIFIED`, control still PASS.
- Unapplied: `$E/qa_c_the_fixed_file_must_compile_NOT_APPLIED.diff`, a `compile()` veto recorded in `vetoes_run` so the 2 tests that pin `checks_run` stay green.

**Recorded and left (all NEITHER-PARK-IT, NON_CRITICAL):**

| # | What | Where | Evidence |
|---|---|---|---|
| F10 | Item 22: a trailing comment after a runner starts a whole board with no words (`16 of 16 … allowed`). His words are also judged by local clock, dormant until 2027-03-28. | `hooks/chunk_the_board.py:414` | 1-line repair holds on 65 commands; `$E/qg22_…_NOT_APPLIED.diff` |
| F11 | The ready step counts an exit-0 `REFUSED` line as not in order, says "in order" when all rules skip (12 of 48 can) or git cannot answer, and takes a failed collection's count. | `scripts/ready_for_a_run_2026-12-23.py` | `qc_a`, `qc_b`; half-written files and 2 runs at once are SOUND |
| F12 | Growth sentence says "growing" while open entries fall; a 1-commit history raises `ValueError`. | `scripts/task_list_burndown_2026-09-11.py` | `qf8`; `$E/qf_task_list_burndown_NOT_APPLIED.diff` (it moves a figure he hears, so it is his) |
| F13 | Report says "made from its records as they are" after the register moved; decisions file names the parent commit. | `morning_report_build…:sources`, `build_decisions_file…` | `qf9`, `qf10` |
| F14 | The clock restarts in every carried-on leg; the immune-memory record is made in the copy and deleted with it while the report says `recorded: True`. | `run_experiment` | by reading and rehearsal |

`task_list_markers.py:body_bounds` (452 entries, 0 differ), `note_vagueness_lint.py` (802 notes, 0 differ) and `raise_an_entry` are SOUND.

## The 5 tests I trust least

1. `test_every_authored_heading_is_rendered_or_pinned`: every ruled decision moved out of section 1 unasked. MISSED (seen only by another test on a made-up list).
2. `test_the_decision_queue_is_the_measured_size`: section 1 emptied. MISSED; the old `1 <= n` caught it.
3. `test_task_list_burndown` after `test_the_process_is_subcritical` was deleted: a growing list (R = 3.0) is MISSED by design, with his yes on record; an inverted ratio is NOTICED.
4. `test_the_typed_depth_limit_matches_what_the_producer_derives`: `on_path_now` returns 0. MISSED; the old one failed. No recorded yes found.
5. `test_every_item_survives_a_real_apply`: the program's own-line pattern widened, 94 lines of his gone. MISSED by all 10 functions; strengthened in place, now NOTICED.

The skip that can never end: `test_the_runway_is_measured_against_its_own_refusal_2026-11-08.py::test_the_constants_still_match_the_installed_binary`.

## The 4 tests and the 2 items

- `test_the_never_run_finding_is_unchanged`: KEEP, restated as delivered (F6), with his yes.
- `test_the_hash_chain_covers_a_minority`: show the figure and drop; it asserts on his home store and its name says the opposite. UNTESTED by me.
- `test_the_scan_returns_timestamped_rows_in_both_arms`: a permanent `xfail`; say once that it is historical, and drop.
- `test_the_wide_subset_does_not_pay_at_a_measured_catch_rate`: drop the wide half, keep the 2-route arithmetic; its margin fell from 0.252212 to 0.057948.
- Item 22: not to be struck as it stands (F10).
- Item 42: `cc2`'s to run; not run by me.

## Advice for his choices

- **Target:** `bench/dm/_memory.py` first; its ends and times are measured on archived runs.
- **Rounds:** 6. A pause is equally likely under 4 and 6 (2 of 20, Wilson 0.0279 to 0.3010). A run ends on a verdict of its own within 4 rounds in 8 of 20 (Wilson 0.2188 to 0.6134) and within 6 in 14 of 20 (Wilson 0.4810 to 0.8545).
- **Wall clock:** 10,800 s. A 6th round would have started in 8 of 8 archived runs (not started 0 of 8, Wilson 0 to 0.3244). 28,800 s cannot bind at 6 rounds, so it bounds nothing.
- **Burst:** off.
- **Success:** either a pause with RESUME recorded and not acted on, or no pause. Only the 1st tests the pause, and 18 of 20 replays (Wilson 0.6990 to 0.9721) never pause.
- **The check on a repair:** `cc2`'s command for each target. It notices 10 of 14 small faults on `_memory.py` (Wilson 0.4535 to 0.8828) and 6 of 14 on `runner_core.py` (Wilson 0.2138 to 0.6741), so a repair folded into `runner_core.py` needs reading by a person.

Both settings files are delivered: `experimental_notes/data/b20_settings_proposal_memory_joint.json` and `…_runner_core_joint.json`. Each is `cc2`'s with 1 value changed.

B(a): under the seat environment `python3` is the same interpreter with pytest 9.0.3 (executed). By reading, a carried-on copy's own run folder un-skips nothing. No test runs a real proposal's command through the new refusal.

The Wilson intervals agree across the closed form, statsmodels and 1 call computed with Wolfram Language (largest difference 1.11e-16).

## Disagreement

### WHERE I DISAGREE

- **With my own last round:** I said 4 rounds. The replay moves me to `cc2`'s 6.
- **With `cc2`:** 28,800 s is a cap that never binds at 6 rounds. 10,800 s loses no archived round and holds a leg to about 4.2 h.
- **With the brief, on E:** "171 of 176 had found no fault in the code" counts where the repair landed. 112 of 176 (Wilson 0.5631 to 0.7038) rightly refused something newly written; a failure with nothing wrong anywhere is at most 40 of 176 (Wilson 0.1716 to 0.2946).
- **With the brief, on A(b):** it asks what the 2nd close counts twice. It counts less, which is harder to see.
- **With the author's rehearsal as evidence:** "a carried-on run is the same run" held only for a cut before the sweep's save, with a sweep that clears nothing.
- **With the regime's tags:** they have no place for a fault with a date. F8 is NEITHER-PARK-IT and must not wait for B20.
- **With B20 as a test of the pause:** about 1 run in 10 pauses. The planted pause in the rehearsal tests it; B20 mostly will not.
- **With my own measurement:** this replay gives 2 of 20; my last round's file says 4 of 21. I could not reproduce the earlier figure.

## What would refute me

1. **F1's rate.** A real pulse after a halted run on his machine that carries no `verdict` (my branch would never fire), or stand-in runs that converge within 6 rounds far more often than the archive, whose own caps were 8 to 16.
2. **F2 and F3.** Any cut point in the close, other than my 2, at which a carried-on run differs from the uninterrupted one. Most likely with `apply_fixes_back_enabled=True`, which B20 has on and my rehearsal had off.
3. **6 rounds at 10,800 s.** A B20 run whose first 5 rounds take 10,800 s or more; the slowest archived 6 rounds took 10,629 s.

## Not reached

- Item 42.
- A: a pause and a convergence in the same round; apply-back after a late cut.
- B: the 4 real commands through the start refusal (needs pytest).
- C: his own checkout; the gate-cost step.
- D: 3 of the 10 vanished test names; picks 1 to 4 were not re-run by me.
- H, expected and not faults: the harness changed, so a board must run before the start; the new test file changes the board's size, which the ready step rebuilds; a by-hand board leaves the tree dirty, and the start script then refuses until he commits.

TRIAGE | Watching program records DONE and watch agrees on a BAD end | severity=CRITICAL | escalate=NONE | why=about half of replayed runs end halted or out of rounds and the decision log would call them completed; repaired and tested
TRIAGE | Halted run cut off in its close plays further rounds | severity=CRITICAL | escalate=NONE | why=the run's verdict is lost silently after a cut in the close; low probability; repaired with a test and 2 break rows
TRIAGE | Second close after the sweep starts from the swept registry | severity=CRITICAL | escalate=NONE | why=54 report fields differ including the critical census after a late cut; low probability; repaired with a test
TRIAGE | Final report could not say whether the run paused | severity=NON_CRITICAL | escalate=NONE | why=a run nothing stopped could be read as a test of the pause; hil_paused_at added and the scorer already says NOT TESTABLE
TRIAGE | Memory limit ends nothing where ps is refused | severity=CRITICAL | escalate=NONE | why=the 2026-12-14 freeze class is unguarded in a sandboxed session and the author's test fails there; repaired through libproc
TRIAGE | B20's own start turns the never-run test red | severity=CRITICAL | escalate=NONE | why=certain red board with no fault once the run starts; restated test delivered, and changing a test's assertion needs his yes
TRIAGE | Close tool closes 6 unruled questions and half-applies on defaults | severity=CRITICAL | escalate=NONE | why=he is about to close 14 entries; repaired, 0 of 16 cases now fail and the 14-entry rehearsal is byte-exact
TRIAGE | Date pattern typed as 2026 drops a re-asked ruling from his queue in 2027 | severity=CRITICAL | escalate=NONE | why=starts 2027-01-01 and is silent; 3-pattern repair holds in memory and is delivered unapplied under the regime
TRIAGE | Fix verifier passes a fix that cannot be imported | severity=NON_CRITICAL | escalate=NONE | why=later gates run the tests with the fix in place and stand-in seats are unlikely to write one; compile veto delivered unapplied
TRIAGE | Item 22 a trailing comment starts a whole run with no words | severity=NON_CRITICAL | escalate=NONE | why=the item's text is untrue of the code on this form so it cannot be struck; 1-line repair delivered unapplied
TRIAGE | Ready step misreads refusals skips and a missing git | severity=NON_CRITICAL | escalate=NONE | why=arises only in a copy, a second checkout or a folder without git; his checkout and B20 are not touched
TRIAGE | Burn-down growth sentence and 1-commit crash | severity=NON_CRITICAL | escalate=NONE | why=the repair moves a figure he hears so it is left unapplied for him to choose
TRIAGE | Report says current after the register moved and decisions file names the parent commit | severity=NON_CRITICAL | escalate=NONE | why=2 untrue sentences shown in made-up projects; each repair is a design choice and is recorded only
TRIAGE | Clock restarts per leg and memory record is deleted with the copy | severity=NON_CRITICAL | escalate=NONE | why=recorded by reading and rehearsal; neither changes a B20 verdict at the chosen settings
TRIAGE | Four changed tests no longer notice the break the old ones caught | severity=NON_CRITICAL | escalate=NONE | why=3 are seen elsewhere or have his yes on record; the parked-file test was strengthened and tested both ways
TRIAGE | The 171 of 176 sentence counts where the repair landed | severity=NON_CRITICAL | escalate=NONE | why=112 failures rightly refused something new so failures with nothing wrong are at most 40 of 176
[verbatim-end]


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 128 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel joint_the_late_repairs_2026-12-24) -->

I'm answering as `cc2` (this copy's environment says `CDSFL_SEAT=opus`; I took the `cc2` part and started item 42 first). `E=experimental_notes/seat_evidence/joint_the_late_repairs_2026-12-24`; run every command from the repository root. I ran no pytest, board, launcher or supervisor: each test named below was called function by function, so how it behaves under pytest itself is UNTESTED. Every repaired program keeps its dispatched line count (`runner_core.py` 2140 lines, `reference_runner_v3.py` 24254), so no line citation moves. The deliberate-break check, `python3 -B scripts/break_it_on_purpose_2026-12-23.py --check`, gives `426 breaks in all, 0 lost`.

## Verdict
- **A: REPAIRED BY ME.** "These 145 are findings the seats had declared" is untrue for 4 of the 145.
  - Command: `python3 -B $E/qa_c_answers_the_new_reader_reads_worse.py`. On the repaired reader, cases 3 and 4 say NOT FALSIFIED.
  - Given a folder that holds the dispatched `bench/runner_core.py`, the same command says FALSIFIED for all 4 cases.
- **B: BROKEN, parked.** Command: `python3 -B $E/qb_what_the_seal_does_not_hold.py`
- **C: REPAIRED BY ME** (the clock stop). Command: `QC_ONLY=clock python3 -B $E/qc_the_4_records_of_each_end.py`
- **D: BROKEN, parked.** Command: `python3 -B $E/qd_a_past_figure_from_todays_file.py`
- **E: REPAIRED BY ME** (1 sentence in each file). I would start B20 with the first file. Command: `python3 -B $E/qe_the_sentences_of_the_2_settings_files.py`
- **F: REPAIRED BY ME** (1 test and my own instrument). All 19 of 19 breaks are now caught. Command: `python3 -B $E/qg_an_ignored_signal_turns_the_killed_check_red.py bench/tests/test_cy_is_mechanical_2026-12-01.py`

## Findings

**F1. A run stopped by its clock, cut off in its close and carried on, plays more rounds and loses its reason.**
- **Tag:** UNINTERPRETABLE. **Severity:** Bugzilla major.
- **Where:** `bench/reference_runner_v3.py`, `run_experiment`, lines 20809 and 23145.
- **Cause:** this is the halt fault of the last round, for the clock. `WALL_CLOCK_CAP` was saved neither in the skip that leaves only the close nor in the save made before the close. A carried-on leg starts a clock of its own.
- **Falsifier:** I played the test's own `PLAYS`, adding a clock stop that is cut off in its close.
  - Dispatched runner: 3 rounds and `UNRECORDED_STOP`, where the uninterrupted run gives 1 round and `WALL_CLOCK_CAP`. The uninterrupted run's saved state also says reason `None` while its report says `WALL_CLOCK_CAP`.
  - Repaired runner: 1 round, `carried_on_at [1]`, `WALL_CLOCK_CAP` in all 4 records.
- **Repair:** both conditions also test `convergence_reason.startswith("WALL_CLOCK_CAP")`. No line is added, and ruff E9/F reports 34 diagnostics before and 34 after.
- **New test:** `test_a_run_whose_time_is_up_and_is_cut_off_while_it_closes_stays_stopped`, with a `clockclose` play added to `PLAYS` and to the fixture.
  - Dispatched runner: `FAIL … AssertionError: [1]`.
  - Repaired runner: `TestACarriedOnRunIsTheSameRun` gives `{'PASS': 28, 'FAIL': 0}`.
  - I added 2 deliberate-break rows for it but did not run them 1 by 1, because each needs the fixture.
- **Probability:** low. It needs the clock to bind and a cut during the close. I repaired it because the same fault for the halt (F2) was TAKEN.
- **Files:** `bench/reference_runner_v3.py` and `bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py`.

**F2. The repaired reader turns a convergence declaration and a withdrawal into findings.**
- **Tag:** NEITHER-PARK-IT. **Severity:** Bugzilla normal. This is a regression: the old reader read none of these 4.
- **Where:** `bench/runner_core.py`, `_apply_field_envelopes` and the heading arm of `_parse_findings_core`.
- **Two forms:**
  - `<<<CDSFL_FIELD field=DESCRIPTION id=CC2-SIM-CONVERGE>>>` became the finding `CC2-SIM_CONVERGE`.
  - `### DeepSeek-SIM_F301 — WITHDRAWN` and `### Codex-SIM_F201 (C0022) — WITHDRAWN` (and `F202`) were read as new severity-0.5 findings.
- **Consequence:** each one adds to that round's count of new findings, which feeds rho.
- **A(a):** I rebuilt the old reader by reversing the diff's `runner_core` hunk. It reproduces the brief's counts exactly: 913→1056, 145 new, 2 gone; 10008→9998, 27 new, 36 gone.
  - In a sample of 25 (seed 20261224), 24 were declared: 0.96, Wilson 0.8046 to 0.9929. Wolfram Language gives {0.80456, 0.99290}.
  - The one that was not is the F301 withdrawal. 2 of the 24 restate the seat's own registered findings (C0008, C0052).
  - Full count over the 145: 141 declared; 3 withdrawals; 1 convergence declaration.
- **A(b):** 0 of the 36 names gone were findings that are now lost.
  - 31 were rows with no words, from quoted arrays; 2 were `_UNSTRUCTURED` blobs; 1 was the verdict `CONFIRM C0042`.
  - 2 were renamed. `Gemini_F004_WITHDRAW` (severity 0.0) is now `Gemini_F004`, which is the name of the finding it withdraws. That is on a real seat, so I parked it.
- **A(c):** all 4 constructed answers are read worse (FALSIFIED):
  1. The seat's own JSON findings are replaced by 3 quoted findings of another seat.
  2. One finding is read twice under 1 name.
  3. The CONVERGE envelope is minted as a finding.
  4. The withdrawal is read as a finding.
- **Repair (3 and 4 only):** a name admitted only once the seat's name is taken off must be `[A-Z0-9_]*F\d{2,4}`, and a heading titled `WITHDRAWN` is skipped.
  - Over all 3,737 archived answers it removes exactly those 4 names and adds none.
  - The reader's test files: 114+24 PASS, 0 FAIL.
  - The new test `test_what_a_seat_writes_under_its_own_name_that_is_no_finding_mints_none` gives 2/2 FAIL on the dispatched reader and 2/2 PASS on the repaired one.
  - 3 break rows are each noticed.
  - Cases 1 and 2 are recorded and parked: the archive holds no instance (stand-in duplicates 4→4).
- **A(d):** the forms that are still lost (`CC2-SIM-R1-CONVERGE`, `…-CONVERGE-R4`, `CONV-R2`) are not findings. Both stand-in names that are gone were empty `C0001` rows.
- **Files:** `bench/runner_core.py` and `bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py`.

**F3. The killed-check test goes red when the board is started with SIGHUP or SIGINT ignored.**
- **Tag:** REDDENS-THE-BOARD. **Severity:** Bugzilla normal.
- **Where:** `test_cy_is_mechanical_2026-12-01.py::TestARunThatStoppedIsNotLeftBehind::test_a_killed_commit_check_is_not_written_down_as_a_pass`
- **Cause:** `nohup`, or a background job of a shell without job control, hands both signals down as ignored. A shell may not trap a signal that was ignored when it started.
- **Seen:** my item-42 run, started with `nohup … &`, had exactly 2 of 3 cases red before any break, on 3 asks in a row. In the foreground all 3 pass.
- **Falsifier, with both signals ignored by the caller:**
  - Dispatched test: `FALSIFIED: 2 of 3 red`, with `'exit': 0, 'why': ''`.
  - Repaired test: `NOT FALSIFIED: 0 of 3`.
- **Repair:** the test's `/bin/sh` starts with SIGHUP and SIGINT at their defaults (`preexec_fn`). The hook and the assertions are unchanged.
  - The file gives 50 PASS and 2 FAIL, and the 2 are sandbox-only (no `.git`, the same on the dispatched file).
  - Whether his board is ever started that way: [VERIFY:current].
- **Withdrawn:** I first blamed the 0.4 s sleep. Injecting a 0.6 s delay in the shell's start turns it red, but the signals are the shown cause, so I delivered only the signal repair.
- **File:** `bench/tests/test_cy_is_mechanical_2026-12-01.py`.

**F4. Item 42, and my own instrument.**
- **Tag:** NEITHER-PARK-IT. **Severity:** minor.
- **The fault in my instrument:** my last round's `qg_item42…` counted a test that was already red before a break as having caught it. 5 of the 19 first "caught" verdicts were empty.
- **Fixed in `$E`:** the instrument now asks a red test again twice, and such a test cannot catch a break.
- **Result:** the dispatched test, started in the background, gives 14 caught and 5 undecided. With F3's repair it gives `{'caught': 19, 'MISSED': 0, 'UNDECIDED': 0}`.

**F5. An out-of-rounds end says it has no reason.**
- **Tag:** NEITHER-PARK-IT for the code. **Severity:** normal.
- **The records:** the report and the end signal say `UNRECORDED_STOP (the round loop exited by a path that names no reason…)`, and `stop_reason_recorded` is False. The saved state says `None`, the watch says BAD, and the watching program says HOLD.
- **Same end:** paused, carried on, then out of rounds.
- **How often:** with 6 rounds, about 6 of 20 replayed runs end this way (0.30, Wilson 0.1455 to 0.5190; the count is from `fable`'s replay).
- **Why I did not change the code:** this wording was chosen on 2026-10-15 and is held by 4 tests, and the exhaustion advisory is in the log only. So I changed the sentence he will read instead (E).

**C, the 4 records side by side.** I played 9 ends. 2 of the 4 records disagree only in these places:
- The clock ends on the dispatched runner (F1): the saved state against the report.
- The out-of-rounds ends (F5): every record says "no reason" while the report's list of rounds says it ran out.

In the converged, halted and paused ends, cut off or not, all 4 agree. The halted ends are HOLD in all 4.

**F6. B, the seal.**
- **Tag:** NEITHER-PARK-IT. **Severity:** normal.
- **(a)** A dict keyed by a pair stops the seal: `TypeError: keys must be str…`, because `default=str` does not apply to keys. Whether a run really holds one is UNTESTED.
- **(b)** The report on disk and the sealed record can disagree, and no check notices.
  - 9 parts are written after the seal, including `stop_reason`, `stop_reason_recorded` and `hil_paused_at`, which are B20's readings.
  - `verify_chain` checks only the chain.
  - `.6g` seals 0.41383412 and 0.41383449 as the same record (that is the original specification).
- **(c)** By reading only: the answers of cut-off legs in `*_cut_off/` are not sealed, and an unreadable answer is skipped without a word.

**F7. D, figures of the past.**
- **Tag:** NEITHER-PARK-IT. **Severity:** minor.
- **(b)** `test_convergence_location.py::test_exp42_location_keyed_convergence_round7` computes the June figures with today's `composer.py`. Adding `def composer()` to that file turns it red (`FALSIFIED: 1 of 3`), and it passes again once restored. B20 does not edit that file. I found no such test for B20's own targets, though the search was not exhaustive.
- **(a)** In any copy without `.git` the replays skip. That includes the copy `break_it_on_purpose` makes (`.git` is in `NOT_COPIED`); here `test_combined_identity_rule.py` gave 30 SKIP. By reading, a shallow clone also skips.

**F8. E, the 2 settings files.**
- **True, checked against the archive:**
  - 8 runs: 6 converged after 4 to 7 rounds, 2 halted.
  - 6 seats.
  - 489 and 2140 lines.
  - 0 earlier runs on `runner_core.py`.
  - p = 0.4197.
- **Untrue:** "the watching program's log says what happened" (false for the last-round end), and "its report… is sealed" (3 of its parts are not).
- **Changed:** 1 sentence in each file; no setting moved.

## Disagreement — WHERE I DISAGREE
- **With the brief (A):** 141 of the 145 were declared, not 145. The 4 that were not would enter B20's count of new findings.
- **With the brief's framing of C:** it treats "out of rounds" as an end that names itself. It reports "no reason", and that is B20's second most likely end.
- **With the decision of 2026-10-15:** I agree with the 4 guards' logic. I disagree with the result for B20: the round cap is named only in the log.
- **With my own last round:** 5 of my 19 "caught" verdicts were empty, and my background launch caused the red I was measuring.
- **With `fable`'s DONE:** HOLD agrees with all 4 records in both halted plays, so I would keep it.
- **On the tickets:** I agree that `cc2` 3, 4, 6 and 9 do not stop B20. For 6, the signal and the report agree in all 9 ends I played.

## What would refute me
1. A clock-stopped run on the dispatched runner, cut off in its close and carried on, that ends after 1 round with `WALL_CLOCK_CAP`.
2. The dispatched killed-check test passing with SIGHUP and SIGINT ignored, or proof that his boards are only ever started in a foreground Terminal.
3. An archived `### <seat>_Fnnn — WITHDRAWN` heading that opens a real new finding.

## Before B20
Merge, run `--check` (0 lost), then run 1 board from a foreground Terminal in his registered checkout.

## Not reached
- **A(c):** the tuple format.
- **B(a):** whether a real run ever holds a pair key.
- **B(c):** checked by reading only.
- **C:**
  - An uninterrupted converged end on its own: my `agree` play converges on 1 gate only, and the test already covers the cut and carried-on case.
  - The 2 clock break rows, one at a time.
  - Apply-back switched on.
  - The fixture's added time.
- **D(a):** shallow and rebased clones, by reading only.
- **E:** the pytest figures (51/27 and 260/2).
- **F:** the dispatched test in the foreground, with the breaks.

TRIAGE | Clock stop cut off in its close plays on when carried on | severity=CRITICAL | escalate=NONE | why=carried-on run gave 3 rounds and no reason where the clock allowed 1; repaired, test fails on dispatched
TRIAGE | Reader mints CONVERGE declarations and withdrawals as findings | severity=NON_CRITICAL | escalate=NONE | why=4 of 145 new names are not findings; repair removes exactly those 4 over 3737 answers
TRIAGE | Killed-check test red when signals arrive ignored | severity=NON_CRITICAL | escalate=NONE | why=2 of 3 cases red with nohup or background start; hook unchanged; repaired in the test
TRIAGE | Item-42 instrument counted a test red before the break as a catch | severity=NON_CRITICAL | escalate=NONE | why=5 of 19 verdicts were empty; rule fixed, 19 of 19 now caught
TRIAGE | Out-of-rounds end reported as UNRECORDED_STOP | severity=NON_CRITICAL | escalate=NONE | why=deliberate wording held by 4 guards; the sentence he reads is corrected
TRIAGE | Seal covers neither stop reason nor pause reading; pair key stops it | severity=NON_CRITICAL | escalate=NONE | why=9 parts written after the seal and verify_chain checks only the chain
TRIAGE | exp42 test pins June figures with today's composer | severity=NON_CRITICAL | escalate=NONE | why=adding def composer() turns it red; B20 does not edit that file
TRIAGE | JSON findings displaced by quoted labelled ones; finding read twice | severity=NON_CRITICAL | escalate=NONE | why=constructed answers read worse; no archived instance; parked

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 394 recorded tool call(s).

<!-- verbatim-begin: fable (panel joint_the_late_repairs_2026-12-24) -->

## Verdict

`E` = `experimental_notes/seat_evidence/joint_the_late_repairs_2026-12-24/fable`. No pytest, board, launcher or supervisor was run; tests were called as functions (`$E/call_tests.py`).

- **A — REPAIRED BY ME.** 141 of the 145 new names are declared findings; 4 are not, and are now refused. `python3 -B $E/falsifier_1_a_withdrawal_is_read_as_a_finding.py $E/qa_runner_core.py.orig` raises; without the argument it is clean.
- **B — SOUND.** `python3 -B $E/qb_which_value_still_stops_the_seal.py "$PWD"` (run by a fork of mine).
- **C — REPAIRED BY ME** for the row's sentence; the close itself and the `compile()` veto are SOUND. `python3 -B $E/falsifier_2_the_last_round_is_called_a_disagreement.py $E/qc5_cy_actuator_2026-11-03.py.orig` raises; without the argument it is clean.
- **D — (a) SOUND with full history, BROKEN without it (parked); (b) REPAIRED BY ME, needs his yes.** `python3 -B $E/qd_b1_the_first_committed_repair_of_the_memory_target_turns_a_test_red.py "$PWD/$E/scratch/d4_as_dispatched"` prints FALSIFIED; with `"$PWD"` it prints NOT FALSIFIED.
- **E — REPAIRED BY ME.** 3 sentences corrected in both files, all 19 settings unchanged. I would start B20 with the first. `python3 -B $E/qe_every_sentence_of_the_two_settings_files.py` (fork).
- **F — SOUND for what I ran.** All 28 dispatched break rows of the late repairs I could call were noticed. `python3 -B $E/qf_break_the_late_repairs_without_pytest.py "$PWD" "<group>"`.

Nine project files are changed in my tree (originals and diffs in `$E`):

| file | sha256, first 16 | original in `$E` |
|---|---|---|
| `bench/runner_core.py` | `f10acd91ea44a41f` | `qa_runner_core.py.orig` |
| `bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py` | `2536591c18f60adc` | `qa_test_the_vendor_prefix.py.orig` |
| `bench/tools/cy_actuator_2026-11-03.py` | `b6e88037ebd84edc` | `qc5_cy_actuator_2026-11-03.py.orig` |
| `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py` | `5efa95b7309dd1da` | `qc5_test_…py.orig` |
| `scripts/target_mutation_blast_radius_2026-09-10.py` | `38ea0a9f37941b3f` | `qd_b1_target_…py.orig` |
| `bench/tests/test_target_mutation_blast_radius_2026-09-10.py` | `86e46606677b8050` | `qd_b1_test_…py.orig` |
| `experimental_notes/data/b20_settings_proposal_memory.json` | `8cc65f703d72b97a` | `qe_b20_settings_proposal_memory.json.orig` |
| `experimental_notes/data/b20_settings_proposal_runner_core.json` | `e7fafe92c93fbff7` | `qe_…runner_core.json.orig` |
| `experimental_notes/data/deliberate_breaks_2026-12-23.json` | `5fd968e280e5b483` | `qf_deliberate_breaks_2026-12-23.json.orig` |

`break_it_on_purpose_2026-12-23.py --check` now prints `427 breaks in all, 0 lost` (was 422). I added 5 rows and re-pointed 1 whose anchor the reader repair moved. No new test file.

## Findings

Severity is given as (value, Bugzilla severity scale).

### 1. A withdrawal, or a declared convergence, is read as a new finding — UNINTERPRETABLE — (major, Bugzilla) — REPAIRED

- **Where:** `bench/runner_core.py`, heading arm of `_parse_findings_core` and the mint gate of `_apply_field_envelopes`.
- **Premises:** the late repair lets `_MD_HDR` accept a heading that opens with the seat's own name. Stand-in seats head a withdrawal exactly so: `### Codex-SIM_F201 (C0022) — **WITHDRAWN**`.
- **Trace:** archived answer `commissioning_arm3_contrast_20260922T025824Z/r5_codex-sim` gave 0 findings before the late repair and `Codex-SIM_F201`, `Codex-SIM_F202` as dispatched. Likewise `DeepSeek-SIM_F301`, and the envelope `id=CC2-SIM-CONVERGE` became `CC2-SIM_CONVERGE`.
- **Count:** the fixed-seed sample (`random.Random(20261224)`, 25 names) gave 24 of 25 declared (0.9600, Wilson 0.8046 to 0.9929). The full count is 141 of 145. So 78 of 602 stand-in answers really gained a finding (0.1296, Wilson 0.1051 to 0.1588), not 81.
- **Follow:** the round loop would register each as a new finding. That was worked out by mirroring lines 21119–21260 on the archived registries; no run was played with these answers.
- **Fix:** a heading whose title begins with `WITHDRAWN` is skipped; an envelope owner has the seat's name taken off only before a finding number. Two tests added in the existing vendor-prefix file, two break rows.
- **P-pass:** the archive re-read goes 11,054 → 11,050 findings, the names gone are exactly the 4, and 0 are new. I re-ran 119 + 24 + 78 tests, 0 failed; the fork called all 7 files of the repair check (266 pass, 0 fail, 2 skip). The reader's break group is 12 of 12 on the final tree. One limit: the guard is case-sensitive and silent, so a real finding titled with the capital word WITHDRAWN would be dropped unsaid (0 in the archive).

FALSIFIER: (run with `python3 -B`; this session has no `execute_python` tool)
```python
# FALSIFIER: a withdrawal headed with the seat's own name is read as a new finding.
# usage: python3 -B <this file> [path of the runner_core.py to test]   (default: the real one)
import contextlib, importlib.machinery, importlib.util, io, json, pathlib, sys
REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())      # run from the project, or from where it lies
CORE = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / "bench/runner_core.py"
sys.path[:0] = [str(REPO), str(REPO / "bench")]
loader = importlib.machinery.SourceFileLoader("runner_core_under_test", str(CORE))
R = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
sys.modules[loader.name] = R
loader.exec_module(R)                      # the REAL reader, nothing retyped
# An archived stand-in answer: it withdraws F201 and F202 under `### Codex-SIM_F201 (C0022) -- **WITHDRAWN**`.
answer = json.loads(sorted((REPO / "bench/logs").glob(
    "commissioning_arm3_contrast_20260922T025824Z*/r5_codex-sim*.json"))[0].read_text(encoding="utf-8"))
assert "WITHDRAWN" in answer["response"], "the archived answer is not the one this was written for"
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    read = [f.finding_id for f in R.parse_findings(answer["model_label"], 5, answer["response"])]
withdrawn = [i for i in read if i.endswith(("_F201", "_F202"))]
assert not withdrawn, f"FALSIFIED: a withdrawal is read as a finding: {withdrawn}"
print(f"clean: {len(read)} finding(s) read, none of them a withdrawal")
```
```
as dispatched: AssertionError: FALSIFIED: a withdrawal is read as a finding: ['Codex-SIM_F201', 'Codex-SIM_F202']
as repaired:   clean: 0 finding(s) read, none of them a withdrawal
```

### 2. HOLD is logged for 3 different ends; the row called each a disagreement and the settings named the alarm only — UNINTERPRETABLE — (normal, Bugzilla) — REPAIRED

- **Where:** `bench/tools/cy_actuator_2026-11-03.py:classify`; `_what_counts_as_success` in both settings files.
- **Premises:** `read_outcome` says CLEAN only for a signal that says CONVERGED. A run that plays its last round, is stopped by the clock, or is halted by the alarm exits 0 with status INCOMPLETE. `classify` wrote "so the two disagree" for all three, and the settings said HOLD is the alarm.
- **Measured:** over 25 distinct archived stand-in ends, the real `read_outcome` and `classify` give 15 DONE and 10 HOLD (0.4000, Wilson 0.2340 to 0.5926). In 0 of 25 does the row's decision contradict the report (Wilson 0 to 0.1332). So the decision is right and the sentence was wrong for every HOLD at exit 0.
- **Fix:** for verdict BAD the row now says the end "is not a convergence… so this is not by itself a fault". For NO_SIGNAL or UNREADABLE at exit 0 it still says "the two disagree", because that is one. The settings now name 5 ends and 3 words, with the reason in the same row. Decision logic is untouched.
- **P-pass:** my first wording said "not by itself a fault" for NO_SIGNAL as well, which was wrong; I made it depend on the verdict and extended the same test. After that: actuator contract 31, event channel 8, status instrument 10, dry-run scorer 16, supervisor 3, settings-proposal test 2, all passed. The archive's decisions are unchanged, and the watch's break group is 4 of 4.

FALSIFIER:
```python
# FALSIFIER: a run that used its last round is logged as a disagreement between run and watch.
# usage: python3 -B <this file> [path of the cy_actuator to test]   (default: the real one)
import importlib.machinery, importlib.util, pathlib, sys
REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())      # run from the project, or from where it lies
ACT = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / "bench/tools/cy_actuator_2026-11-03.py"
loader = importlib.machinery.SourceFileLoader("cy_actuator_under_test", str(ACT))
A = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
sys.modules[loader.name] = A
loader.exec_module(A)                      # the REAL classify, nothing retyped
# What the watch writes for a run that played its last round and exited 0 (read_outcome: BAD).
pulse = {"pid": 2 ** 22 + 7, "ended": True, "verdict": "BAD",
         "detail": "status='INCOMPLETE' reason='UNRECORDED_STOP (the round loop exited by a path "
                   "that names no reason; see the run log)'"}
row = A.classify(0, pulse)
assert row["decision"] == "HOLD", row
assert "disagree" not in row["reason"], f"FALSIFIED: {row['reason']}"
print("clean: HOLD, and not called a disagreement")
```
```
as dispatched: AssertionError: FALSIFIED: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='UNRECORDED_STOP (…)'), so the two disagree; a run that stopped without converging is the human's to read
as repaired:   clean: HOLD, and not called a disagreement
```

### 3. The first committed repair of `bench/dm/_memory.py` turns the board red — REDDENS-THE-BOARD — (normal, Bugzilla) — REPAIRED, NEEDS HIS YES

- **Where:** `TestTheAnswerToB::test_the_file_has_only_the_sizes_its_record_accounts_for` asserts exactly 2 committed sizes over all history; `committed_sizes` in the script.
- **Falsifier (mine, re-run both ways in a made-up repository with the real test method):** dispatched pair → `after 1 commit of a repair to the target ([20565, 20605, 20652]): FAILS … FALSIFIED`; repaired → `PASSES … NOT FALSIFIED`.
- **Fix:** `committed_sizes(rel, before=None)`; the test asks for history up to `ACCOUNTED_UNTIL = "2026-12-24T23:59:59Z"`. One test added in the same file (passes by direct call) and one break row (noticed).
- **It narrows what an existing test asserts, so it needs his yes.** The two `.orig` files undo it.
- **Limits:** B20 itself edits no target in his tree, so this bites only at merge. A commit to the file before midnight UTC tonight would still redden it. UNTESTED on his real history; in this copy 9 tests of the file pass and the 3 marked `needs_git` cannot run.

### 4. Where `ps` is refused, the memory watch ends nothing — BLOCKS-B20 (unsafe) only if the starting shell refuses `ps` — (critical, Bugzilla, under that condition) — NOT APPLIED

- **Where:** `scripts/cy_watchdog_2026-10-02.py:end_a_runaway`. This is my parked F5, re-run on today's tree.
- **Repair:** `$E/qs1_the_memory_watch_asks_the_kernel_NOT_APPLIED.diff`. I left it unapplied because last round ruled it a ticket and one command decides whether it matters.

FALSIFIER:
```python
# FALSIFIER: where `ps` is refused, the memory watch ends nothing, whatever a program holds.
# usage: python3 -B <this file> [path of the cy_watchdog to test]   (default: the real one)
import importlib.machinery, importlib.util, os, pathlib, subprocess, sys, time
REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())      # run from the project, or from where it lies
WATCH = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / "scripts/cy_watchdog_2026-10-02.py"
loader = importlib.machinery.SourceFileLoader("cy_watchdog_under_test", str(WATCH))
W = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
sys.modules[loader.name] = W
loader.exec_module(W)                      # the REAL end_a_runaway, nothing retyped
child = subprocess.Popen([sys.executable, "-c",
                          "import time; x = bytearray(200 * 2**20); x[::4096] = b'1' * len(x[::4096]); time.sleep(60)"])
try:
    time.sleep(3)                          # let it take its 200 MiB
    ended = W.end_a_runaway(os.getpid(), 50.0)
    time.sleep(1)
    assert child.poll() is not None, (
        f"FALSIFIED: a program holding 200 MiB below the run was NOT ended at a limit of 50 MiB "
        f"(end_a_runaway returned {ended})")
    print(f"clean: the program was ended: {ended}")
finally:
    if child.poll() is None:
        child.kill()
```
```
as dispatched, in this session: AssertionError: FALSIFIED: a program holding 200 MiB below the run was NOT ended at a limit of 50 MiB (end_a_runaway returned [])
with the unapplied repair (scratch copy): clean: the program was ended: [(67229, 207.92…)]
```

### Parked findings (recorded and left)

| # | finding | tag | severity (Bugzilla) | where | what I ran | repair |
|---|---|---|---|---|---|---|
| 5 | The watch writes the pulse twice at a run's end; a look between the writes logs `DONE … its watch agrees` for a halted run | NEITHER-PARK-IT | minor | watchdog `main`; actuator `settled_pulse` | `qc1…py`, `qc1b…py`, `qc1c…py`: FALSIFIED; window 0.53 to 3.51 ms against 1 look a second | `qc1_…NOT_APPLIED.diff` (1 more look; 31 + 3 tests pass on a scratch copy) |
| 6 | A stall stop has status INCOMPLETE but reason `STALL_CONVERGED`, so the watch says CLEAN and the row DONE | NEITHER-PARK-IT | minor | `read_outcome` | fork: `qc_a_stalled_run_is_recorded_as_done_and_agreed.py`, FALSIFIED on a made-up signal; 0 of 58 archived signals; off by default | none applied |
| 7 | `hil_paused_at` misses a phase pause record, and sits outside the seal with 8 other report keys | NEITHER-PARK-IT | minor | `run_experiment` | `qc4…py`: FALSIFIED; the planner splits neither target (fork called `should_burst`) | `qc4_…NOT_APPLIED.diff` |
| 8 | Carried-on records that differ (rows 2, 3, 5, 6 below), and `_differs` skips `converged_at` | NEITHER-PARK-IT | minor | runner close; test helper | fork: 17 played run folders | none |
| 9 | 11 declared findings in 6 of 602 stand-in answers are still lost (0.0100, Wilson 0.0046 to 0.0216), one silently at severity 0.95; 3 made-up forms read worse, 0 archived | NEITHER-PARK-IT | normal | `parse_findings` | fork: `qa_d_what_is_still_lost.py`, `qa_c_…py` | none; older than the late repair |
| 10 | `_parse_flaw_class` ends in the salted built-in `hash()`, so an unlisted class label gets another class in another process | NEITHER-PARK-IT | normal | `bench/runner_core.py:_parse_flaw_class` | `qa_the_flaw_class_differs_between_processes.py`: `[5, 6, 3]`, `[4, 2, 8]`, `[2, 7, 2]`, FALSIFIED | none; no start path sets `PYTHONHASHSEED` |
| 11 | Without history, `replay_accounting --verify` skips 6 of 8 runs and still prints "All archived series reproduce exactly"; `test_operating_characteristic.py` errors instead of skipping | NEITHER-PARK-IT | minor | `scripts/replay_accounting.py` | fork: `qd_a_the_replay_in_made_up_repositories.py` | two `qd_…NOT_APPLIED.diff` |
| 12 | A merged repair of the drift detector turns one of 3 `test_i31_slackless_cusum` tests red, by design | REDDENS-THE-BOARD after the merge, left | minor | that test file | fork: `qd_b2…py`, 3 of 3 plausible repairs | none is right; tell him beforehand |
| 13 | Settings: "copy it" also needs a commit; "4.2 hours at the longest" is the longest seen (about 6 h is allowed) | NEITHER-PARK-IT | minor | both settings files | fork: made-up project, real start script | corrected in the same edit as finding 2 |
| 14 | 3 constructed whole-run command forms pass `hooks/chunk_the_board.py` with no words | NEITHER-PARK-IT | minor | `verdict` | `qg22…py`; none seen in use | none |

### Every place where 2 of the 4 records tell a reader different things

A fork of mine played 17 run folders with the test's own `PLAYS` driver and the real watch and actuator functions.

| # | end | what differs |
|---|---|---|
| 1 | last round, clock, alarm (exit 0) | report and signal gave the reason; the row said "the two disagree". Repaired (finding 2). |
| 2 | clock stop, carried on | the first leg's row says `WALL_CLOCK_CAP`; the final report holds no word of the clock, only `carried_on_at`. |
| 3 | pause in a leg after a finished leg | report, signal and watch still tell the earlier end; only the row says RESUME. |
| 4 | every pause | the watch says NO_SIGNAL, "the run recorded no verdict at all", now copied into the RESUME row's evidence. |
| 5 | a run closed twice | the report says `immune_memory.recorded: false` with an error; the memory keeps the first close. |
| 6 | every end | saved state and signal hold `converged`; no report does. |
| 7 | stall stop (off by default) | signal INCOMPLETE; watch CLEAN; row DONE. |
| 8 | cut in the close | the signal is already written, there is no report; the row (HOLD, exit 137) is right every time. |
| 9 | between the watch's 2 writes | finding 5. |
| 10 | phase pause (only if the planner splits) | the report says NO PAUSE beside a pause record. |

### What I ran where I found no fault

- **The close:** converged, halted in round 1, halted in the last round, out of rounds, closed twice, and paused-then-carried-on, each cut in its close and carried on, gave 0 differences in report, state and signal against the uncut run. The same held with a fix really folded back. All 17 final reports were sealed and every chain verified (fork). I called all 27 tests of `TestACarriedOnRunIsTheSameRun` on the dispatched tree: 27 passed.
- **The seal:** 41 kinds of value went through the real `_floats_to_strings` and chain; the 8 that still stop the seal also stop the report file being written. 0 sealed keys differ from the report in 17 of 17. `verify_chain()` does not read the report, as it never did (fork).
- **The `compile()` veto (`qc2…py`, mine):** a fix that compiles closes with `vetoes_run == ['compile() of the fixed file']`; 2 that do not are refused; 4000-deep nesting is refused, not raised. A SyntaxWarning passes under default filters, and the veto does not cover `cc2`'s import-order case.
- **Break rows:** 22 of 22 in the 7 light late groups and 6 of 6 in the 2 played groups were noticed, plus my 5 new rows and the re-pointed one.
- **Wilson intervals:** nine intervals by statsmodels agree to 4 places with Wolfram Language (local Wolfram Engine, exit 0, no message).

## Disagreement

### WHERE I DISAGREE

1. **With the brief's "these 145 are findings which the seats had declared" and "81 of 602".** It is 141 and 78. The other 4 were a regression of the late repair itself.
2. **With the "TICKETS, not worked" ruling on my F5.** In my session `ps` is refused and the memory limit protects nothing (finding 4). If the assistant starts B20 from a session restricted the same way, B20 runs on an 8 GiB machine with no memory limit. I wrote `escalate=NONE` because one command settles it, but I hesitated over SAFETY.
3. **With `cc2`'s sentence, not `cc2`'s decision.** HOLD over my DONE is right: my DONE would have written "completed and its watch agrees" for 10 of 25 archived ends. But the comment "the same disagreement as the one above" is untrue of a BAD end.
4. **With the author's measurement.** His "same name, other content" figures reproduce only under `PYTHONHASHSEED=0`. The seed hides a real process-dependence of the flaw class (row 10), which no start path removes.
5. **With Question D(b)'s framing.** Nothing reddens during B20, because apply-back works on a staged copy. The redness comes at the merge, and for the drift detector it is wanted.
6. **With my own work.** My last-round `hil_paused_at` repair misses phase pauses. My harness cached function-scoped fixtures and reported 2 false failures until I fixed it. A fork of mine briefly had a second form of the envelope gate at the real path (21:04Z to 21:07Z) while another fork played runs; the final form is the first, and I re-ran everything on it.
7. **On the other tickets:** I do not contest that F7, F11–F14 and `cc2` 6 do not stop B20. `cc2` 6 was executed (the row was right at every cut); F7 was not re-run. I did not re-examine `cc2` 3, 4 and 9.

## What would refute me

1. **"A run cut in its close and carried on is the same run."** One cut point in a real B20 leg whose carried-on report differs from the uncut one in a key `_differs` reads, or in `converged_at`, which it skips.
2. **"The reader repair loses no declared finding."** One answer, archived or new, where a real finding's title begins with the capital word WITHDRAWN, or where an envelope owner of the form `<seat>-<WORD>` without a finding number was meant as a finding.
3. **"F5 matters only where `ps` is refused."** `ps -axo pid=,ppid=,command=` printing rows in the shell that starts B20 makes it a ticket again; a refusal there makes it a blocker.

## Before B20

Run `ps -axo pid=,ppid=,command= | head -1` in the shell that will start B20 (if refused, apply `$E/qs1_the_memory_watch_asks_the_kernel_NOT_APPLIED.diff` first), then copy `b20_settings_proposal_memory.json` to `b20_run_settings.json` and commit it.

## Not reached

- Anything under pytest, and anything on his real history: the 6 replay matches, the 438 pairs, and the size test in his checkout are UNTESTED.
- A live B20, and a round loop played with a withdrawal answer (mirrored only).
- `cc2`'s 19-row group "monitoring: a run that stopped" and the 2-row group that needs git history.
- A re-run of F7, and the rest of item 42.
- Whether a carried-on leg re-reads kept answers, so that row 10 changes a registry between legs.
- The settings sentences giving pass counts and times ("51 passed, 27 skipped", "260 passed, 2 skipped") are not on record in the folder they name; the reader repair adds 2 tests to the second.
- I did not re-run the fork results myself for the 17 played folders, the 41 seal values, the made-up repositories of D(a), or the sentence table of E.

TRIAGE | Withdrawal or declared convergence read as a new finding | severity=CRITICAL | escalate=NONE | why=4 of 145 new names are not findings and would be registered in B20; repaired and tested
TRIAGE | HOLD row called every non-converged end a disagreement and settings named the alarm only | severity=CRITICAL | escalate=NONE | why=10 of 25 archived ends take this branch and the reader was told of a fault; repaired
TRIAGE | First committed repair of the memory target reddens the committed-sizes test | severity=NON_CRITICAL | escalate=NONE | why=reddens only at merge; repair narrows a test assertion so it needs his yes
TRIAGE | Memory watch ends nothing where ps is refused | severity=CRITICAL | escalate=NONE | why=unsafe on 8 GiB only if the starting shell refuses ps; one command decides, diff is ready
TRIAGE | Supervisor can read the pulse between the watch's two writes | severity=NON_CRITICAL | escalate=NONE | why=window of 0.5 to 3.5 ms per run end; tested diff left unapplied
TRIAGE | Stall stop is logged DONE while its signal says INCOMPLETE | severity=NON_CRITICAL | escalate=NONE | why=stall termination is off by default and neither settings file enables it
TRIAGE | hil_paused_at misses phase pauses and is outside the seal | severity=NON_CRITICAL | escalate=NONE | why=the planner splits neither proposed target, so B20 cannot meet it
TRIAGE | Carried-on records differ and _differs skips converged_at | severity=NON_CRITICAL | escalate=NONE | why=each difference is readable from the decision log; no decision is wrong
TRIAGE | 11 declared findings in 6 of 602 stand-in answers still lost | severity=NON_CRITICAL | escalate=NONE | why=older than the late repair; rate 0.0100 with Wilson 0.0046 to 0.0216
TRIAGE | Flaw class of an unlisted label depends on the process | severity=NON_CRITICAL | escalate=NONE | why=salted hash() makes per-class figures differ between processes; hesitated, it is unreproducibility
TRIAGE | Replay says all series reproduce while skipping runs without history | severity=NON_CRITICAL | escalate=NONE | why=his checkout has the history; misleading only in a copy or after a rewrite
TRIAGE | Drift-detector tests redden on a merged repair by design | severity=NON_CRITICAL | escalate=NONE | why=the test file says it is wanted; he should be told before the merge
TRIAGE | Settings sentences on copying and on leg duration were incomplete | severity=NON_CRITICAL | escalate=NONE | why=start refuses an uncommitted copy and 4.2 hours was the longest seen; corrected
TRIAGE | Three constructed command forms pass the chunk-the-board hook | severity=NON_CRITICAL | escalate=NONE | why=made-up forms only, none seen in use in this project

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/joint_the_late_repairs_2026-12-24/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
