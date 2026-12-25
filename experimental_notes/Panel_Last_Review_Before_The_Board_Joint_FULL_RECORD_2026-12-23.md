# The last review before the board, joint round

Record written 2026-12-24T23:38:30+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

A joint round at maximum reasoning effort, on the 2 free seats, dispatched at 14:10 on 23 December 2026 and finished at 15:17. It followed the blind round of the same day: each seat was shown both replies in full, the repairs made since, the 8 tickets on which the 2 had disagreed, and the list of struck items.

**What was adopted, after testing in the project.** From `fable`: a run stopped in its last round crashed when it was carried on; the part of its repair that worked 1 series out again gave other figures in a test, so that series is saved and read back instead. From `cc2`: the check that decides whether a fix is verified refused every fix on both likely targets, because it blamed the fix for faults the target already had; the message of the start script now names the settings proposals; and the record no longer says that a fix was tested by a command that runs on the unmodified target. After the 2 disagreed on memory, a limit of 3 eighths of the machine's memory for any single program of the run was built.

**What was not adopted, and is recorded as tickets.** From `cc2`: a relay that loses directed messages when a run is killed, a carried-on run in burst mode that keeps the prompt of its first phase, old falsifiers run again against the sandbox of an earlier leg, 7 unusual forms of the command that the lock on whole runs lets through, and the 3 to 5 minutes that 1 part of the repair score adds to each round. From `fable`: 5 more such forms, burst mode with stand-in seats, and 15 start states.

**What the round got wrong.** 2 of the 4 settings that the seats proposed name a test command that fails before any repair in the kind of copy a run works in. `cc2` had named exactly that as what would refute its reply, and it was refuted on 24 December.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

*4 nested verbatim marker(s) in this brief were made inert by the record generator, so this region stays well formed. Only the HTML-comment delimiter changed; no word of the brief or of any quoted reply was altered.*


# PANEL BRIEF — THE JOINT ROUND OF THE LAST REVIEW BEFORE THE BOARD AND THE ORCHESTRATOR RUN

Round: `joint_the_last_review_before_the_board_2026-12-23`. Free seats only (`cc2`, `fable`),
**MAX reasoning effort**. **JOINT**: each of you now sees the other's reply. No agreement is
required; a disagreement you can support is worth more than a compromise.

**HIS INSTRUCTIONS, verbatim.** 2026-12-13: *"This can be considered in a final verification
step, when a free panel will check all your fixes from this list, test if they have indeed
been applied and make appropriate recommendations regarding this, and your fixes."*
2026-12-23: *"Finally make sure any fixes you produce on your own are also checked with the
panel."* And: *"the thing to look back for is anything that may only be listed as 'partially'
or half done and tackle those first before moving on to the rest."*

**WE NEED CODE, NOT A TRIAGE.** Where you find a fault, deliver the repaired file. Where you
find none, say what you ran that would have shown it.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-23T14:10:47+00:00
TICKET ROWS AT FREEZE 9626

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `experimental_notes/Panel_Last_Review_Before_The_Board_Blind_FULL_RECORD_2026-12-23.md` | `994ddb16756a7378` | 67454 | 2026-12-23T14:05:46+00:00 |
| `experimental_notes/THE_FIX_LIST_LIVE_2026-12-10.md` | `6fde447584569350` | 116562 | 2026-12-23T14:03:25+00:00 |
| `experimental_notes/data/deliberate_breaks_2026-12-23.json` | `a5ac33fd99536fa2` | 59262 | 2026-12-23T14:03:25+00:00 |
| `bench/reference_runner_v3.py` | `6863c742c356756b` | 1336742 | 2026-12-23T13:36:18+00:00 |
| `bench/insect_brain.py` | `3214fe2d73536913` | 71143 | 2026-12-23T13:14:20+00:00 |
| `bench/evidence.py` | `fda7a91fc70f7ec4` | 53566 | 2026-12-23T13:14:20+00:00 |
| `experimental_notes/evidence/rehearsal_2026-12-23/rehearse_pause.py` | `571688a74a44f23e` | 8826 | 2026-12-23T14:05:24+00:00 |
| `experimental_notes/evidence/rehearsal_2026-12-23/compare_runs.py` | `f358a37d0836bf1c` | 2388 | 2026-12-23T14:05:24+00:00 |
| `scripts/suite_record.py` | `58eb1fb851ae9364` | 86420 | 2026-12-23T13:22:43+00:00 |
| `bench/board_budget.py` | `6c159aad34df619b` | 92740 | 2026-12-23T13:22:43+00:00 |
| `hooks/chunk_the_board.py` | `b7440c407e282e39` | 38004 | 2026-12-23T13:59:31+00:00 |
| `hooks/material_impact_gate.py` | `8b247d4a5d442fb7` | 58264 | 2026-12-23T13:53:25+00:00 |
| `bench/dm/_memory.py` | `b468f3e0dd5754ef` | 20605 | 2026-09-17T16:27:57+00:00 |
| `bench/runner_core.py` | `fa6f1131050dbb93` | 103129 | 2026-12-23T08:46:45+00:00 |
| `bench/b20_configs/b20_dry_run_arm.json` | `e39e14b83d4dab85` | 5144 | 2026-12-23T11:46:05+00:00 |
| `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py` | `d6d3c288367a8406` | 188307 | 2026-12-23T13:51:15+00:00 |
| `bench/tools/run_simulated_experiment_sandboxed.sh` | `30d9cd9bfd7cb624` | 13310 | 2026-12-23T13:33:02+00:00 |
| `scripts/launch_the_orchestrator_run_v2_2026-11-24.sh` | `bd21d49c6e503b11` | 10883 | 2026-12-23T13:29:26+00:00 |
| `bench/logs_quarantine/sim45_memory_20260830T153011Z/runner_state.json` | `64af7007fc01418f` | 320520 | 2026-09-01T12:24:12+00:00 |
| `bench/falsifier_verify.py` | `954d48bbdf66155c` | 94490 | 2026-11-10T03:05:56+00:00 |
| `bench/tests/test_the_board_and_suite_are_chunked_2026-11-30.py` | `3549e913bbf44374` | 59731 | 2026-12-23T13:59:31+00:00 |
| `bench/tests/test_discrimination_control.py` | `c4583d10bbaa7aa8` | 45985 | 2026-12-23T13:37:04+00:00 |
| `scripts/break_it_on_purpose_2026-12-23.py` | `562f6b3efa1f8aaf` | 5345 | 2026-12-23T14:03:25+00:00 |
| `bench/hil_review_trigger.py` | `b0f11bb87e3b3f03` | 18035 | 2026-12-23T13:36:18+00:00 |
| `bench/tools/run_simulated_experiment.py` | `3dad8789a11aec2c` | 76074 | 2026-12-23T13:36:41+00:00 |
| `experimental_notes/seat_evidence/blind_the_last_review_before_the_board_2026-12-23/fable/experimental_notes/seat_evidence/blind_the_last_review_before_the_board_2026-12-23/fable/qd_the_record_and_the_commit.py` | `01da1e21dfb287f1` | 3264 | 2026-12-23T13:11:16+00:00 |
| `hooks/cy_monitor_gate.py` | `d7303206636a7740` | 30364 | 2026-12-23T10:23:47+00:00 |
| `scripts/does_the_lane_reach_the_run_path_2026-12-11.py` | `e870b04b4115d7d3` | 11556 | 2026-12-11T00:39:04+00:00 |
| `scripts/which_peak_field_sees_the_children_2026-12-10.py` | `871a846a38614b19` | 8182 | 2026-12-23T13:51:15+00:00 |
| `hooks/local_resource_budget.py` | `eac63d88fe4f2497` | 21419 | 2026-12-14T23:23:59+00:00 |
| `hooks/ffafp_audit.py` | `a361b7a4ab593557` | 87850 | 2026-12-12T04:46:05+00:00 |
| `hooks/bash_heavy_budget.py` | `28fd2c63d6022925` | 47385 | 2026-12-15T07:11:41+00:00 |
| `bench/tests/test_the_runner_core_lookups_announce_2026-10-29.py` | `94c793a78796e6b4` | 8296 | 2026-10-29T21:06:58+00:00 |
| `<batch source set>` | `888d660b1490b6ed` | 339 changed source path(s) | 2026-12-23T14:10:50+00:00 |

## ★★★ THE MATERIAL-IMPACT REGIME IS IN FORCE

B20 is the bounded orchestrator run: a simulated review with stand-in seats, watched by a
2nd program that notices when the run stops for a person and records what it would do next,
without doing it. Only a finding that would stop B20 running or completing, make it unsafe,
or make its result unreadable, is FIXED now. Everything else is RECORDED and LEFT.
**Tag EVERY finding `BLOCKS-B20`, `UNINTERPRETABLE` or `NEITHER-PARK-IT`.**

## REQUIRED SECTION 1 — WHAT YOUR LAST ROUND ACHIEVED

Your 2 replies of today were tested in the project, 1 finding at a time. What came of each:

- **Adopted from both of you, in a shorter form:** a run's folder may be typed with a slash or
  in full (`cc2` F2, `fable` 2); an out-of-date green full record releases nothing (`cc2` F1,
  `fable` 10); an answer of the falsifier control computed by older code is measured again
  (`cc2` F5).
- **Adopted from `cc2`:** a command that starts the whole suite without naming its folder is
  refused (F6). It was then widened to 8 more forms: question C.
- **Adopted from `fable`:** the stop on mechanical faults could never fire (5); the record of a
  pause says why (6); a simulated run deletes every key it was started with (7); the log names
  the commit of each leg (8); the watch reads the run's own results (3); `api.moonshot.ai` is
  on the list of paid hosts.
- **Adopted, and it turned out far larger than either of you reported:** a carried-on run
  forgot 3 saved series (`fable` 4), and a run cut off in mid-round lost that round's findings
  (`cc2` F4). Tracing it further found 7 more things a carried-on run dropped: question A.
- **Found right, and the item reopened:** 7b was struck and is not built; 8 had a producer that
  no test ran; 18 accepted an invented quotation. Question F.
- **NOT adopted:** a copy of the run's folder every 30 s or 60 s (question A2); refusing a
  checkpoint whose 2 files disagree (question A3); `cc2` F8, that the plan's own order would
  refuse the start. F8 was tested and is not so: the board and slow-file records are matched on
  the CONTENT of the tested files, not on the commit, and `fable` ran the case of a commit
  landing after the record was written.
- **MY OWN ERROR, corrected here.** Question I of the first brief said that with burst mode off
  the pause for review happens every round. It does not. The review is CONSULTED every round
  and stops the run only on evidence. `fable` caught it.

## REQUIRED SECTION 2 — EACH OTHER'S WORDS

`cc2`, word for word:

> - **With A2's candidate:** the commit check's diff-derived tests cannot select the 68 of 332 guards that depend on runtime state (a full count). 149 of 170 chunks hold at least one such guard, and the 2026-11-23 failures were 4 of 4 of this kind. F5 shows "old records" carrying answers from code that has since been repaired.

`fable`, word for word:

> **With the brief's framing of B20.** It says that with burst mode off "the pause for review happens every round". It does not: the gate is consulted every round and pauses only on evidence. Until today 1 of its 2 clauses was dead, and the other cannot fire before the last round at 4 rounds. As proposed, B20 would most likely end on the wall-clock limit after 3 rounds with no pause, and the watching program would record `DONE`. That answers nothing about what it would do at a pause. The 4 choices offered do not include the 2 settings that decide this.

**READ THE OTHER REPLY IN FULL BEFORE YOU ANSWER.** Both stand word for word in the appendix at
the end of this brief. The first brief is in
`experimental_notes/Panel_Last_Review_Before_The_Board_Blind_FULL_RECORD_2026-12-23.md`.

## WHERE EVERYTHING IS

Your copy has no git history. What changed SINCE you were asked the first time, 26 files, is in
`experimental_notes/evidence/what_changed_since_the_blind_round_2026-12-23.diff`: **this is the
part nobody but me has read, so start there.** The whole day's changes, 62 files, are in
`experimental_notes/evidence/what_changed_2026-12-23.diff`. The list he reads is
`experimental_notes/THE_FIX_LIST_LIVE_2026-12-10.md`. Every repair was broken on purpose; the
breaks are rows of `experimental_notes/data/deliberate_breaks_2026-12-23.json`, 216 of them.

**WORK IN THE ORDER A TO H. If you run out, say which questions you did not reach.**

## QUESTION A — IS A CARRIED-ON RUN THE SAME RUN AS ONE THAT WAS NEVER STOPPED?

This is the largest change of the day and I made it alone, after your replies. In
`bench/reference_runner_v3.py`, `bench/insect_brain.py` and `bench/evidence.py`:

1. **What was wrong, reproduced with canned answers.** A run of 3 rounds holds 6 findings. Cut
   off while round 1 was being judged and carried on, it held 4, while its report said 3 rounds
   and 6 findings. After an ordinary PAUSE the registry was right, but the seats were sent a
   thinner prompt than in an uninterrupted run, and the final report covered only the rounds
   after the pause.
2. **What it does now.** A round whose judging never finished is run again
   (`_keep_only_judged_rounds`); its files are moved aside and kept. Everything a round hands to
   the next is saved and restored, and the report is one report. For all 3 kinds of stop
   (between rounds, during the answers, during the judging) the prompts, the saved state and the
   report are now equal to those of an uninterrupted run.

**A1. ATTACK IT.** The rehearsal tool is yours to use in your own copy:
`experimental_notes/evidence/rehearsal_2026-12-23/rehearse_pause.py`, with `compare_runs.py`
beside it. It drives the real round loop with canned answers, no key, no model and no network;
it is not a start script. Find a state in which the carried-on run still differs: burst mode,
the relay topology, a stop in round 0, 2 stops in 1 run, a run in the RICH mode with votes and
withdrawals. I hold that 1 difference remains and matters little: in the relay topology with
directed messages a kill during the answers loses the messages of the last finished round. B20
uses the star topology. Refute that or accept it.

**A2. THE POWER CUT.** Both of you copy the run's folder home while it runs. I do not. The
throwaway copy survives a power cut on the disk, so the start script now notes where it is
(`<run folder>.copy`) and fetches the run's folder home when he carries it on. That is 3 lines,
with no loop running beside the experiment and no half-written pair to reason about. Its
weakness: macOS clears temporary files that nothing has opened for 3 days, so after 3 days away
the rounds are gone. **Decide between the 2, with a measurement, or say what mine loses that
matters.**

**A3. RE-RUN OR REFUSE.** `cc2` refuses a checkpoint whose 2 files disagree. I run the cut-off
round again, and refuse only when the gap is more than 1 round. Which is right, and is there a
pair of files on which mine re-runs a round it should have refused?

## QUESTION B — THE START RULE, 2 STATES LEFT

`scripts/suite_record.py:validity_refusal` and `bench/board_budget.py:launch_precondition`,
both changed since your replies. `cc2`'s enumeration, re-run: 0 wrong of 432 (5 before).
`fable`'s, re-run: 25 of 504 against its own oracle, of 2 kinds.
- **15 states:** the full suite is GREEN on exactly these files while the board or the slow-file
  record is RED on exactly these files, and the start is ALLOWED. 2 records contradict each
  other. Should the red one win? My answer: yes in principle, but the state cannot arise unless
  a test is unstable, so it is recorded and left (`qs:1ee2f1a29847`).
- **10 states:** an old green suite, the 13 slow files green, the board missing, unreadable,
  stale or red. Mine REFUSES; the oracle allows it. I hold that refusing is right, because
  nothing has tested the 370 board files as they are now.

Decide both. If either answer is wrong, deliver the function.

## QUESTION C — THE LIVE GATES, CHANGED AGAIN SINCE YOUR REPLIES

They are in force on his machine now.
- `hooks/chunk_the_board.py:_whole_suite` judges a test command by what it is POINTED AT, after
  following `cd`, options that only leave files out, patterns, substitutions and comments.
  Replayed over the 16,948 distinct test commands in the saved sessions: 744 refused by both
  rules, 90 newly refused, 0 newly allowed; the 90 all collect the whole folder.
- `hooks/material_impact_gate.py:_never_typed`: a sentence quoted as his agreement in a write to
  a CLAUDE.md is looked up in every saved session and refused when he never typed it. It fails
  closed. It costs 0.1 s to 4.7 s, paid only by such a write.

**WHAT TO DECIDE.** (1) An ordinary command either rule now refuses wrongly. (2) A whole run, or
an invented agreement, that still passes. (3) `fable` found 8 wrong answers of 25 in the rule
that reserves the start of the run for him: 4 let through (a start script piped into a shell,
the launcher started with `-m`, `runpy`), 4 harmless ones refused. I recorded them
(`pf:6ab8f103f5d7`, the launch reservation misses 4 forms) and left them, since only I run
commands here and I am bound by his word in any case. Is that right, or is 1 of them worth
closing before the run?

## QUESTION D — THE STOP ON MECHANICAL FAULTS IS ALIVE NOW. WHAT WILL IT DO TO B20?

`bench/reference_runner_v3.py:_hil_count_mechanical` walked the keys of the registry and always
returned 0. Repaired, a run may now stop for him in ANY round, the first included, once it holds
at least 6 findings and at least half carry the mechanical-fault stamp. `fable`: *"It is the one
repair that changes what B20 does"*. In 73 archived runs the highest share is 2 of 13, but the
control that writes the stamp concluded almost nothing before today.

**WHAT TO DECIDE.** With the repaired control, is a FALSE stop likely in round 0 or 1 of a run on
`bench/dm/_memory.py` or `bench/runner_core.py` with stand-in seats? Take real falsifiers of
earlier simulated runs from the archive, run the repaired control over them, and say what share
is stamped. If a healthy run would stop, say which of the 2 numbers is wrong, and why.

## QUESTION E — THE TICKETS ON WHICH YOU 2 DISAGREE

You gave opposite answers on 7 of the 19. Read the other's evidence, run what settles it, and
say who was right:

| ticket | subject | `cc2` | `fable` |
|---|---|---|---|
| `pf:573681c2b46f` | the falsifier control concludes nothing on 13 archived falsifiers | refute | agree |
| `pf:e747a68642d8` | the corrected copy never reaches a target staged outside the repository | refute: a baseline-confinement cause has no repair | agree |
| `pf:46e0aa767303` | the stand-in role protocol is undefined | refute: keep for B20 | agree: drop |
| `frx:6db8a4ca674c` | no termination condition for the development work | refute: none exists | agree |
| `stm:238986130875` | work only on blocking items | refute: close it as acted on | agree: standing |
| `frx:0c3470e3db62` | the red full record regenerates | refute: a fresh red record would still block both routes | agree |
| `pf:43fdf233fc53` | a model took a role by claiming it had verified itself | agree | refute in part: the runner's own parser marks a self-claim as verified |

On `pf:656ef00432e2` you both refuted me: 4 archived cases fail for another cause (2 on an
integrity refusal, 2 on a file opened by its bare name). **Does that cause touch B20?** If yes,
deliver the repair in `bench/reference_runner_v3.py`; if no, say what shows it.

## QUESTION F — THE STRUCK ITEMS, RE-WORDED AFTER YOUR REPLIES

`experimental_notes/THE_FIX_LIST_LIVE_2026-12-10.md` now says: 7b is NOT struck, partly built, not
needed for B20; 7 names what became of its 4 children; 8 has its 4th producer reached; 9 has its
2 stale status lines corrected; 14 dates its count; 18 looks the quoted words up. **For each: is
the wording now true? And may items 22 (no board without his words), 40 (the start check) and 42
(a run that pauses, is repaired and carries on) be struck?** Answer APPLIED, or name what is
missing, as code.

## QUESTION G — THE SETTINGS HE WILL BE SHOWN

He chooses the target together with me; nothing is chosen yet. You disagreed: `cc2` advised
`bench/dm/_memory.py`, 4 rounds and a short limit; `fable` advised `bench/runner_core.py`, 6 or 8
rounds and at least 7,200 s. 3 facts bear on it. A stalled run can stop only from the 4th round
on, and with 4 rounds that is after the last one. The proposal in
`bench/b20_configs/b20_dry_run_arm.json` defines success as REACHING a stop, while a healthy run
on a small file may never need 1. And the proposal's text says the gamma threshold is 0.30 while
the runner's default is 0.41.

**DELIVER, as 2 files:** `experimental_notes/data/b20_settings_proposal_memory.json` and
`experimental_notes/data/b20_settings_proposal_runner_core.json`, each complete enough that the
start script would accept it (it checks the keys; `hil_interaction` is required), with a
`test_cmd` that names test files, covers what the run may repair and fits the 300 s and 120 s
limits. Then 1 line each: how many rounds; which wall clock; burst on or off; **what should count
as success if nothing stops the run**; and whether the run needs a watch on its memory first
(`pf:82125699d9da`: 1 program reached 9,858 MiB and froze his machine on 14 December; nothing on
this route limits memory).

## QUESTION H — THE FIRST 10 MINUTES, AGAIN

With all of the above in place: read the route once more from the start script to the 2nd round
and name the SINGLE most likely reason it still fails, stops early or produces a result nobody
can read. Repair it.

## THE STANDARDS A REPAIR IS JUDGED BY

1. **Additive:** nothing removed unless a committed measurement shows the replacement is
   better; nothing added that no caller reaches and no test executes.
2. **Simplest sufficient:** *sufficient* means it reaches the consequence the fault has for the
   person using it, ordered: something he is never shown, then a visible over-report, then
   cosmetics.
3. **Composability is a claim that needs a measurement.** Propose 2 repairs together only if
   you measured that together they beat either alone; otherwise prefer the single repair.

**ATTACK MY OWN FIXES HARDEST.** `cc2` put it well: deliberate breaks prove only the breaks
someone thought of.

## RULES FOR YOUR COPY

- **Run things.** Import modules, call functions, feed hooks, use the rehearsal tool, build tiny
  projects in a temporary folder. A claim you did not execute is labelled UNTESTED.
- **DO NOT RUN THE TEST SUITE, A BOARD, OR ANY pytest.** His machine has 8 GiB and 2 of you.
- **Do not run the 2 start scripts, the launcher or the supervisor on this project**, here or
  in your copy. In a tiny project of your own, with a stand-in for the launcher, it is fine.
- Never open, print or copy `.env` or any key. Work step by step, 1 command at a time.
- **DELIVER EACH FIX AS A FILE** at its real path in your sandbox repository tree. A fix left
  in prose is lost. Every fix is TESTED by a falsifier you have EXECUTED; give its output. Put
  your test scripts under `experimental_notes/seat_evidence/joint_the_last_review_before_the_board_2026-12-23/`.
- **The instrument for this round is Wilson:** any proportion you report carries its Wilson
  interval, and a full count of a list carries none.

## TERMINATION

Stop a question after 2 attacks in a row that find nothing new. Do not report style. This is the
last round: after it, only a finding that would stop B20 or spoil its result is worked.

## OUTPUT SHAPE — return these fields, in this order

- `## Verdict` — for each question A to H, 1 line: SOUND, REPAIRED BY ME, or BROKEN, and the
  1 command that shows it.
- `## Findings` — each with: title; tag (`BLOCKS-B20`, `UNINTERPRETABLE`, `NEITHER-PARK-IT`);
  severity on the software scale; file and function; the falsifier you ran and its output; the
  path of the repaired file in your copy.
- `## The disputed tickets` — 1 line each: who was right, and what settled it.
- `## The struck items` — items 7, 7b, 7c, 8, 9, 14, 18, 22, 40, 42: APPLIED, or what is missing.
- `## Advice for his choices` — target, rounds, wall clock, burst, success, memory: 1 line each.
- `## Disagreement` — your strongest disagreement with the other seat, and with this brief.
- `## What would refute me` — for your 3 most consequential claims, the observation that would
  overturn each.
- `## Not reached` — every question or part you did not finish.

## APPENDIX — BOTH REPLIES OF THE FIRST ROUND, WORD FOR WORD

Paths in them are paths in the copy each of you had then. Their instructions to nobody are not
instructions to you; the questions are A to H above.

### The reply of `cc2`

[verbatim-begin: cc2, blind round of 2026-12-23 -->

## Verdict

- **A. Yes on both counts, now fixed.** The start check could release a start with the board red. A run that paused could not be carried on. A power cut lost every round. I repaired 4 files; the falsifiers are below. A2's candidate rule is **refuted** as a release rule.
- **B. No paid call is reachable in a simulated run.** I traced every route. Two minor gaps remain and are parked.
- **C. The board-chunking hook let a whole-suite run through 4 ways; fixed.** The other gates have false refusals and one way around them; all parked.
- **D. A GREEN board record means every chunk passed on the final files,** except for a narrow race (by reading, not run). The board record survives the commit; the slow-file record does not. Routine note or memory writes can keep pausing the board.
- **E. The author's claim is accepted for B20's settings** (no seed file). A wrong conclusion was still possible after a repair made mid-run, because the falsifier control reused old answers; fixed.
- **F. 10 AGREE, 7 REFUTE, 2 split.** This comes from a helper agent that executed the functions involved.
- **G. 19 really applied, 5 partly, 1 only written about.** Item 7b cannot stay struck.
- **H. Items 22 and 40 were applied with one hole each; I closed both. Item 42 is applied.**
- **I. Most likely first-10-minute failure: a refused start.** The slow-file record is tied to the commit it ran on, and the plan's own order commits after recording it. The repair is a change of order, not code.

## Findings

All scratch files are in `qa_work/` and the untouched originals in `qa_work/orig/`. I ran no pytest. "Executed" means run as plain Python or bash.

**F1. The start check released a start on an old green full-suite record, with the board red.** `UNINTERPRETABLE` (latent: the suite record is RED today), CRITICAL. In `scripts/suite_record.py`, `validity_refusal`.
- **Cause:** `launch_precondition`'s slow-file branch returns before its staleness check.
- **Falsifier:** `enum_A.py` drives the real function over 432 states.
  - Before: 5 states released wrongly. In each, the green record predates a code change, the 13 slow files pass, and the board is missing, unreadable, red, stale or incomplete.
  - After: those 5 are refused, and no other state changed.
- `falsify_A1.py`: original "17 cases, 2 wrong … FALSIFIED", repaired "17 cases, 0 wrong".
- **Repair:** a green full-suite record now counts only if no file it tested has changed since, and only if git can say so. If git cannot, the record does not count and the board-plus-slow-files route decides.
- **Test:** added 4 cases to `TestTheTwoRoutesToAStart` in `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py`. Replayed with its own stubs (`replay_routes.py`): original 2 of 18 failing, repaired 0 of 21.

**F2. The run's checkpoint lived only in the throwaway copy, and folder names broke both ways.** `BLOCKS-B20`, CRITICAL. In `bench/tools/run_simulated_experiment_sandboxed.sh` and `scripts/launch_the_orchestrator_run_v2_2026-11-24.sh`.
- `falsify_A3_names.sh` on the original:
  - A trailing slash: exit 2, "no checkpoint.json", so the run could not be carried on.
  - An absolute path: exit 0, and the real checkpoint went from `{"completed_round": 1}` to `{"completed_round": 0}`.
- `falsify_A3_powercut.sh` kills the whole process group with SIGKILL and deletes the copy:
  - Original: 3 rounds done, no checkpoint at home. FALSIFIED.
  - Repaired: checkpoint at round 2, with that round's response file. Clean.
- **Repair:**
  - Both scripts accept only `bench/logs/<name>`, with trailing slashes stripped. The launcher's block, run in a stand-in, behaves correctly on 9 of 9 inputs.
  - The wrapper copies the named folder home every 60 s, regular files only, with an EXIT trap to stop the copy.

**F3. I broke my own first version of F2's copy, twice. Both were caught and fixed before delivery.** NON_CRITICAL, because it never shipped.
- **Mixed-round checkpoints.** The runner writes `checkpoint.json` at the end of a round's model calls (line 21332). It writes `runner_state.json` (the registry) only after verification (line 22555). My first copy sometimes paired the two from different rounds.
  - Home held a mixed pair in 96 of 125 samples (0.768, Wilson [0.686687, 0.833332]), and the resume ran on it.
  - Repaired: the pair is read first and put in place last, only when `completed_round + 1 == len(novelty_counts)`. Result: 0 of 123 mixed (Wilson [0, 0.030286]).
  - Intervals computed with statsmodels and cross-checked with Wolfram Language (local engine).
- **The copy loop outlived a SIGKILLed wrapper.** FALSIFIED. Repaired with `kill -0 "$$"`, so the loop stops when the wrapper is gone; now clean for SIGTERM and SIGKILL.
- My first comment in the wrapper also stated the write order backwards; corrected.

**F4. The runner resumed silently on a mixed checkpoint pair (this predates today).** `UNINTERPRETABLE`, CRITICAL. In `bench/reference_runner_v3.py`: new `_checkpoint_pair_refusal`, called in the resume block.
- A crash during round K's verification resumed at round K+1, with a registry that never saw round K.
- **Evidence from the archive:** of the 26 version-stamped checkpoint pairs in `bench/logs` (a full count, so no interval), 25 match and 1 is mixed.
  - The mixed one is `study_run1_2026-10-03_*`, whose console log ends inside round 1's verification.
  - Every orderly exit (both pause sites, both convergence sites) comes after the state write. So only a crash produces a mixed pair.
- `falsify_A3_runner_pair.py`: original "0 call(s) … FALSIFIED"; repaired, 4 of 4 cases correct.

**F5. The falsifier control reused answers computed by code from before a repair.** `UNINTERPRETABLE`, CRITICAL. In `bench/reference_runner_v3.py`, `_apply_discrimination_control` and the new `_disc_code_sha`.
- Its cache was keyed only on the falsifier, the corrected copy and the target.
- So after a pause, a repair to the control (tickets 2–4) or to `falsifier_verify.py`, and a resume, the old answers survived, vetoes included.
- `falsify_E_cache.py`: original "control run 0 time(s) FALSIFIED"; repaired "1 time", and still 0 when the code is unchanged.
- **Repair:** the cache key now also includes a hash of the code that computed the answer.

**F6. `hooks/chunk_the_board.py` let a whole-suite run in one process through.** `BLOCKS-B20` (8 GiB machine beside a live run), CRITICAL. In `verdict`.
- Allowed before: `--ignore=<file>`, `--deselect <file>`, a test file named in another command on the same line, and `cd bench && pytest tests/`. Each exited 0 with real hook JSON on stdin.
- **Repair:** a named file only exempts the run when it is named in the same command and is not being left out; `cd bench` gets its own pattern.
- **Tests:** added 4 rows to `MUST_REFUSE_AND_WAS_MISSED` and 2 to `MUST_ALLOW` in `bench/tests/test_the_board_and_suite_are_chunked_2026-11-30.py`. Run through that file's own helper: 7, 18 and 14 rows, 0 wrong.
- **How the tests were placed:** my first test file would have turned the board red. `test_every_recent_guard_is_on_the_board` requires dated files to be on the board, and the board is at its 370-file ceiling. So I deleted that file. The two runner tests went into `test_discrimination_control.py`, which is undated and off the board; both pass when executed directly.

**F7. Knock-on effect of my own edits, now handled.** My edits had left 4 of the deliberate break-on-purpose cases without their target text.
- Re-pointed in `experimental_notes/data/deliberate_breaks_2026-12-23.json`; `--check` now reports "159 breaks in all, 0 lost".
- Each re-pointed mutant still fails its check: the two `suite_record` mutants by replaying the test, the wrapper mutant by a stand-in (exit 0 instead of 42).

**F8. The plan's order refuses the start.** `BLOCKS-B20`, NON_CRITICAL.
- The slow-file record is tied to the commit it ran on (a different commit counts as a failure). The plan records it at step 8, then commits ticket closures and the settings file at step 9.
- Executed parts: the helper agent ran the record check ("wrong commit" returns False). My 432-state run refused every start after a notes-only commit when the slow files had not passed since.
- The end-to-end sequence is UNTESTED.
- **Repair (order, not code):**
  1. Commit the settings file.
  2. Record the 13 slow files on a clean tree.
  3. Launch with nothing written in between.

**Parked** (all `NEITHER-PARK-IT`):
- **P1.** `PAID_HOSTS` is missing `api.moonshot.ai`. It is unreachable while the shim is in place.
- **P2.** The DNS tripwire cannot see a paid host behind an HTTPS proxy. It matters only if his shell exports a key.
- **P3.** `chunk_the_board` refuses a `git commit -m` whose message quotes `pytest bench/tests/`.
- **P4.** `material_impact_gate` refuses a `grep` or `echo` that merely quotes a launch line. It refused all 6 real launch forms I tried.
- **P5.** `material_impact_gate` does not inspect `MultiEdit`, and accepts an invented `CLAUDE-MD-AGREED` quote. This is the helper agent's executed evidence.
- **P6.** The board pauses on any change to the wider set of files it watches during a run, which includes notes, `resources/` and the memory folder. By reading.
- **P7.** There is a race between the board's last digest check and the write of its record. By reading.

**B, in detail (no fix needed):**
- The shim patches the 3 model-call functions every runner call site uses.
- `.env` cannot be in the copy, which is a git worktree at HEAD, and the simulated runner never calls `source_env()`.
- Seat, falsifier and apply-back `test_cmd` children all get the scrubbed `_seat_environment()`.
- `deepseek_formal` calls DeepSeek directly, but runs in a thread, where the tripwire refuses the host.

## The 19 tickets

Gathered by a helper agent that executed the functions involved. Where its work overlaps mine (tickets 2–4, 13, 18), I checked it against my own results. Its summary said 9/6; its per-ticket list gives 10/7.

| # | ticket | verdict | why |
|---|---|---|---|
| 1 | fr:3599a74cc1aa | AGREE | the specification exists and is reached from both pause sites |
| 2–4 | pf:573681c2b46f, 656ef00432e2, e747a68642d8 | REFUTE | not one cause: the baseline-confinement cause has no repair (F5 is a third) |
| 5 | qs:e85f3d2e1c13 | AGREE | `both_gates_agree` is wired; the ruling is stm:242654930c65 |
| 6 | pf:46e0aa767303 | REFUTE | it is kept for B20 under his own criterion; the role is undefined |
| 7 | frx:6db8a4ca674c | REFUTE | no termination condition exists; B274 is still PROPOSED |
| 8–12 | frx:5869d6f5e92e, 7bda5be719f4, pf:8ff945b22cc3, b54f95a4384f, frx:0f54693bf482 | AGREE | each verified by execution |
| 13 | qs:240dc79b69c9 | AGREE | both routes implemented; caveat: a one-letter yes, no `ruled` date |
| 14–15 | stm:cf08498cbfaa, pf:0922e31cefce | split | nothing was re-declared (true), but no start reads the declaration, so choosing the target does not settle it |
| 16 | stm:238986130875 | REFUTE | it was acted on: close it as acted on, not "not a task" |
| 17 | pf:43fdf233fc53 | AGREE | caveat: a self-claimed VERIFIED still reaches `mark_verified` |
| 18 | frx:0c3470e3db62 | REFUTE | a fresh red full record would still block both routes |
| 19 | pf:f741dd0bb057 | AGREE | caveat: 2 files over 300 s are still on the board |

## The struck items

Audited by a helper agent that executed each check.
- **Applied:** 1–6, 10–21, and 7a and 7d.
- **Partly applied:**
  - 7: rests on 7b.
  - 8: `which_peak_field_sees_the_children` is run by 0 tests.
  - 9: its own producer reports 2 decisions he owes, B143 and B186.
  - 23: `b20_dry_run_arm.json` still sets the whole suite as `test_cmd`.
- **Only written about:** 7c.
- **7b cannot stay struck.** The detector finds 3 of 5 known cases (0.6, Wilson [0.230724, 0.882379]; I re-checked this with statsmodels and Wolfram). "0 of 13 reach the run path" is a negative result, and a sensitivity whose lower bound is 0.23 cannot carry it.

## Advice for his 4 choices

- **Target: `bench/dm/_memory.py`.**
  - The open-entries list is prose, where the falsifier control currently concludes nothing (tickets 2–4), and its declaration has drifted (tickets 14–15).
  - `runner_core.py` is the run's own infrastructure, so folding fixes into it moves the board's code fingerprint for the next start.
- **Rounds: 4.** The time limit is checked only when a round starts (line 20700), so 16 rounds cannot fit in 1800 s. The limit, not the round count, would end the run.
- **Burst mode: off.** Burst adds a decomposition plan and phase-transition pauses to a run that is being characterised for the first time.
- **1800 s against 5400 s:** the worst case is about 1800 + 5400 = 7200 s, because a round started at 1799 s runs to the seat limit. If he wants a real 30-minute bound, set the seat limit well below 1800 s. Otherwise read 1800 as "start no round after 30 minutes".

## Disagreement

- **With item 40's "24 of 24 deliberate breaks caught" and item 22's "refuses any command that would start a whole suite":** a set of deliberate breaks proves only the breaks someone thought of. F1 and F6 were outside both sets.
- **With A2's candidate:** the commit check's diff-derived tests cannot select the 68 of 332 guards that depend on runtime state (a full count). 149 of 170 chunks hold at least one such guard, and the 2026-11-23 failures were 4 of 4 of this kind. F5 shows "old records" carrying answers from code that has since been repaired.
- **With the author on E:** I accept the base-text claim, but only because B20 sets no seed file. "The control cannot give a wrong conclusion" was false through its cache (F5).
- **With the helper agent's own summary counts:** they are wrong (9/6); its per-ticket list says 10/7.
- **With my own first version of F2:** recorded in F3.

## What would refute me

1. A finished run with a version stamp whose `len(novelty_counts) != completed_round + 1` after an orderly exit would mean F4 refuses legitimate resumes. In the archive, the only one fails because it stopped mid-verification.
2. A `pytest bench/tests/ --ignore=X` that collects anything less than the rest of the directory would make F6 a false refusal.
3. A tested file that `tested_files_changed_since_the_suite` reports as changed when it has not would mean F1 refuses starts it should release.

## Not reached

- **A2's per-run-segment record of which harness ran which rounds:** not built.
- **C:** `hooks/pre-commit` not probed; `cy_monitor_gate` read but not fed JSON.
- **B:** traced by reading and static search, not on a live simulated run.
- **D:** board tests that start producers as child processes were not traced; P6 and P7 are by reading only.
- **H:** item 42 parts 2–4 by reading.
- **Tests:** nothing ran under pytest (forbidden). The wrapper's copy-home has no committed test, only my stand-in falsifiers in scratch.
- **Side effect:** the helper agents' imports left gitignored `__pycache__` folders in the copy.

TRIAGE | Route 1 releases a start on an old green suite record | severity=CRITICAL | escalate=NONE | why=board red plus a code change still released a start: 5 of 432 driven states
TRIAGE | Checkpoint only in the copy; folder names break resume | severity=CRITICAL | escalate=NONE | why=power cut loses the run; an absolute path rewrote the real checkpoint
TRIAGE | My first copy home mixed checkpoint rounds and outlived the wrapper | severity=NON_CRITICAL | escalate=NONE | why=caught by my own falsifiers before delivery; replaced
TRIAGE | Resume runs silently on a mixed-round checkpoint pair | severity=CRITICAL | escalate=NONE | why=registry misses a round after a crash; archive instance study_run1
TRIAGE | Falsifier control reuses answers from pre-repair code | severity=CRITICAL | escalate=NONE | why=vetoes computed by defective code survive their repair on resume
TRIAGE | Board-chunking hook lets a whole-suite run through 4 ways | severity=CRITICAL | escalate=NONE | why=a whole-suite run in one process beside B20 on 8 GiB; item 22's consent rule bypassed
TRIAGE | 4 deliberate-break targets lost by my edits | severity=NON_CRITICAL | escalate=NONE | why=re-pointed; check reports 159 breaks, 0 lost
TRIAGE | Slow-file record tied to its commit; plan commits after it | severity=NON_CRITICAL | escalate=NONE | why=start refused loudly; repair is an order of operations
TRIAGE | PAID_HOSTS lacks api.moonshot.ai | severity=NON_CRITICAL | escalate=NONE | why=unreachable while the shim is in place; one-line defence in depth
TRIAGE | DNS tripwire blind behind an HTTPS proxy | severity=NON_CRITICAL | escalate=NONE | why=needs a proxy plus a key exported by his own shell
TRIAGE | Hook refuses a commit message quoting the suite path | severity=NON_CRITICAL | escalate=NONE | why=false refusal; rephrasing avoids it
TRIAGE | Material-impact gate refuses a grep or echo of a launch line | severity=NON_CRITICAL | escalate=NONE | why=false refusal of read-only commands
TRIAGE | Material-impact gate misses MultiEdit and invented consent quotes | severity=NON_CRITICAL | escalate=NONE | why=CLAUDE.md rule writes can pass; helper agent's executed evidence
TRIAGE | Board pauses on any watched-file change during a run | severity=NON_CRITICAL | escalate=NONE | why=note or memory writes can repeatedly pause the 2 h board
TRIAGE | Race between the last digest check and the board record write | severity=NON_CRITICAL | escalate=NONE | why=narrow window; by reading, not executed
TRIAGE | Item 7b struck on a detector that finds 3 of 5 | severity=NON_CRITICAL | escalate=NONE | why=Wilson lower bound 0.23 cannot support a negative result
TRIAGE | Item 23: dry-run arm still uses the whole suite as test_cmd | severity=NON_CRITICAL | escalate=NONE | why=start refused unless his settings choose a narrower command
TRIAGE | Item 9 says 0 decisions owed; its producer finds 2 | severity=NON_CRITICAL | escalate=NONE | why=B143 and B186 still carry a live ruling request

[verbatim-end]

### The reply of `fable`

[verbatim-begin: fable, blind round of 2026-12-23 -->

## Verdict

`E/` below is `experimental_notes/seat_evidence/blind_the_last_review_before_the_board_2026-12-23/fable/`. Five existing files are repaired in my copy; `python3 -B scripts/break_it_on_purpose_2026-12-23.py --check` ends `159 breaks in all, 0 lost` on the final files. No pytest, board, real launcher or key file was touched.

| Q | Verdict | The 1 command that shows it |
|---|---|---|
| A | REPAIRED BY ME (A.3 and carry-on; A.2 refuted, its record part built; A.1 has 2 latent wrong answers, parked) | `bash E/qa3_power_cut.sh <tiny project> <wrapper> <label>` |
| B | REPAIRED BY ME | `python3 E/qb_a_simulated_run_holds_no_key.py` |
| C | BROKEN, parked (3 of 4 gates fed; `hooks/pre-commit` not fed) | `python3 E/qc_feed_a_gate.py hooks/chunk_the_board.py E/qc_cases_chunk_the_board.json` |
| D | SOUND, with 1 operating hazard parked | `python3 E/qd_the_record_and_the_commit.py` |
| E | SOUND: I accept "same bytes during rounds", with 3 stated exceptions | `python3 E/qe_the_control_swap.py` |
| F | 17 AGREE, 1 REFUTE, 1 split | see the table |
| G | 4 struck items are only partly applied (7b, 8, 9, 18); 7c is written about only | see the table |
| H | 22 built with holes; 40 and 42 work with gaps | see the table |
| I | BROKEN: 1 start refusal he must settle in the settings file; the pause is unreachable under the proposed bounds | `python3 E/qi_which_rounds_can_pause.py` |

## Findings

Severity is on the CDSFL software triage scale (CRITICAL above NON_CRITICAL).

**1. A power cut loses every round.** BLOCKS-B20, CRITICAL. `bench/tools/run_simulated_experiment_sandboxed.sh`, the end-of-run copy-back.
- Original: `samples holding a pair: 0`, `nothing to carry on -- every round is lost`, `FALSIFIED`.
- Repaired (final file): `samples holding a pair: 23, inconsistent: 0`; after the cut the real folder holds `{"current_round": 1}` with 2 registry rounds, and the launcher carried on from round 2.
- The repair copies the run folder every 30 s, only when `runner_state.json` is not older than `checkpoint.json`. Without that rule a control published a mismatched pair in 8 of 21 samples, Wilson [0.2075, 0.5912], against 0 of 18, Wilson [0, 0.1759] (statsmodels and mpmath agree; Wolfram Language gives {0.20751, 0.59121} and {0, 0.17588}).
- A seat cannot use it to write into the repository: `python3 E/qa3_keeper_cannot_be_used_to_write.py` ends `no write outside the run folder, no link kept, no half round published`.
- The run folder must now be `bench/logs/<name>`; anything else is refused.

**2. A paused run is destroyed or refused depending on how its folder is typed.** BLOCKS-B20, CRITICAL. `scripts/launch_the_orchestrator_run_v2_2026-11-24.sh` and the wrapper. `bash E/qa_carry_on_by_folder_name.sh`:
- Trailing slash (tab completion): `NOT carried on`, exit 2, log hidden inside the folder.
- Absolute path: no `--resume`, a new run from round 0 overwrote the paused checkpoint (`{"current_round": 1}` became `{"current_round": 0}`).
- Repaired: both `carried on from round 2 and finished`. The original guard line is kept, so the board test's `holds no checkpoint.json` message and the planted break both still work.

**3. The launcher's watchdog reported a finished run as nothing.** UNINTERPRETABLE, NON_CRITICAL. Same launcher, watchdog arming.
- Before: `CLOSED: watchdog exiting; 0 round(s) landed; outcome=NO_SIGNAL` for a run that had finished rounds.
- After adding `--outcome-dir "$DIR"`: `OUTCOME CLEAN ... 4 round(s) landed`.
- Shown by running the stand-in project (`E/tiny_project.sh`) and reading `<run>.watch.log`; there is no separate falsifier script.
- A paused run still reads `NO_SIGNAL`: the watchdog has no notion of a pause. Left.

**4. A carried-on run forgets 3 series its last round saved.** UNINTERPRETABLE, CRITICAL. `bench/reference_runner_v3.py`, resume block of `run_experiment`. `python3 E/qi_resume_restores_what_was_saved.py`:
- Original: `gamma_critical_history saved 2 restored 0`, same for `round_withdrawals` and `round_falsifier_reattachments`, `FALSIFIED`.
- Repaired: `every saved series is restored`.
- Consequence of the repair: a run that is still stalled after a carry-on can pause again after its next round. Before, it could not pause on that round at all.
- Not repaired: the final report's `rounds` list holds only the rounds after the carry-on, and no field says it was resumed. The earlier rounds are in `<name>_hil_rNN.json` in the same folder.

**5. The pause gate's mechanical-fault clause could never fire.** UNINTERPRETABLE, CRITICAL. `bench/reference_runner_v3.py:_hil_count_mechanical`. `python3 E/qi_the_mechanical_clause_can_fire.py`:
- Original: `entries stamped: 8; the counter returned: 0`, `FALSIFIED`. It iterated the registry's keys.
- Repaired: `8`, `assess -> True MECHANICALLY_BROKEN`.
- This changes what B20 can do: it may now pause in any round, including round 0, when 6 or more findings exist and half carry the stamp. The falsifier control that writes the stamp is on in simulated runs.
- Past evidence: 0 of 65 archived final registries meet the clause (most stamped: 2 of 13). That is a lower bound, because the control concluded almost nothing before today's repair.
- If he wants B20 unchanged, leave this hunk out; the clause then stays dead.

**6. The pause record gives no reason.** UNINTERPRETABLE, NON_CRITICAL. `bench/hil_review_trigger.py:interaction_record`. `python3 E/qf_the_pause_record_says_why.py`:
- Original: `verdict: Verdict(should_pause=True, ... (893 characters)`, `reason: ''`, `FALSIFIED`.
- Repaired: `verdict: STALLED_AND_OUT_OF_ROOM`, reason filled from the verdict's own reasons.

**7. A simulated run can still bill if a key and a proxy are both in its environment.** BLOCKS-B20 (unsafe), CRITICAL by consequence, needs 2 conditions. `bench/tools/run_simulated_experiment.py`, new `hold_no_vendor_key` called in `main` beside the paid-host block.
- `python3 E/qb_a_proxy_carries_a_paid_host_past_the_block.py`: with `HTTPS_PROXY` set, the local stand-in proxy was handed `CONNECT api.deepseek.com:443` and the block was never asked, `FALSIFIED`. Nothing left the machine.
- One call site reaches a vendor without the seam: `immune_agents._verify_deepseek_formal`, whenever `DEEPSEEK_API_KEY` is set.
- `python3 E/qb_a_simulated_run_holds_no_key.py`: original, the specialist attempted the call and the key was still held, `FALSIFIED`; repaired, `removed: [...]`, `DEEPSEEK_API_KEY not set — specialist skipped`.
- What already holds: the sandbox copy has no `.env`; neither start script loads one; seats and falsifier children already get an environment stripped by `seat_environment`. So a key arrives only if his shell exported one.
- Parked: `api.moonshot.ai` is named by loaded code and is not in `PAID_HOSTS`; no simulated-run caller reaches it.

**8. Nothing said which commit a leg ran on.** UNINTERPRETABLE, NON_CRITICAL. Wrapper, 1 added `echo`. `bash E/qa2_each_leg_says_its_commit.sh`: original `the log names 0 commit(s) for 2 legs`, `FALSIFIED`; repaired, 2 commits with `RESUMED from round 2` between them.

**9. A.2: CC1's candidate is refuted as a validity rule.**
- A repair moves the content digest, and the board record is then refused by construction (`qd_the_record_and_the_commit.py` case 3: `record ok=False`).
- The commit-check tests cannot stand in for the board: the project's own figure in `suite_record.py` is that 150 of 170 chunks build their subject set at runtime (UNTESTED by me).
- A carry-on with no repair needs no board, because the digest is unchanged.
- The part worth building was the record, and finding 8 builds it.
- The ~3 h is the honest cost of running on repaired code; a paused run now loses nothing by waiting.

**10. The start rule gives 17 wrong answers in 504 enumerated states.** NEITHER-PARK-IT, NON_CRITICAL today. `scripts/suite_record.py:validity_refusal`. `python3 E/qa1_enumerate_start_states.py`:
- All 17 are ALLOWED where the approved rule refuses: a GREEN suite record alongside a board or lane record that is RED on these exact files.
- Separately, a RED suite record stamped on a dirty tree is read as "files changed since" and allowed.
- Both are latent: the live record is RED, clean and old, and both start scripts refuse a dirty tree.

**11. The three gates fed.** NEITHER-PARK-IT, NON_CRITICAL.
- `hooks/chunk_the_board.py`, 5 wrong of 22:
  - Let through: `pytest bench/tests/.`, `pytest bench`, `pytest bench/tests/test_*.py`, and `cd bench/tests && pytest`.
  - Wrongly refused: a `git commit` whose message names `CDSFL_SKIP_LADDER=1`.
- `hooks/material_impact_gate.py`, 8 wrong of 25:
  - Let through: `cat <start script> | bash`, `echo <start script> | xargs bash`, `python3 -m bench.tools.run_simulated_experiment`, and `runpy.run_module`.
  - Wrongly refused: parsing, byte-compiling or linting the runner with `python3`, and any `python3` script given the runner's path as an argument.
- `hooks/cy_monitor_gate.py`, 8 of 10 as expected (`python3 E/qc_feed_the_stop_gate.py hooks/cy_monitor_gate.py`): a killed experiment run does not hold the session, and a pulse with no `written_at` is ignored (the current watchdog always stamps it).

**12. D.**
- The record written during the commit still counts after it lands: `record ok=True` before and after, `harness digest same=True`.
- No green over an unpassed chunk: `python3 E/qd_the_carry_on_order_reaches_green.py 2` gives `broken: {'P1': 0, 'P2': 0, 'P3': 0}` over 343 ledgers. Depths 3 and 4 did not finish in my time.
- Hazard, parked: editing any note, doc or `resources/` file while the board runs moves the chunk-coverage digest but not the record's (`chunk-coverage digest moved=True board-record digest moved=False`). Chunks already run are then run again, up to a whole extra board. Touch nothing while it runs.
- A property to know: a GREEN board record means every chunk passed on the final harness files. It survives later edits to notes, docs and `resources/`, which some board guards read.
- UNTESTED: whether any board test writes a counted file mid-chunk.

**13. E.**
- The fold of fixes into the staged copy has 1 call site, after the round loop, so staged and project bytes match during rounds.
- 2 run folders with the same file name both get the same stand-in.
- Exceptions: a seed file; a repair between legs that touches the target; and a falsifier that reaches the staged copy without writing its folder out. The last then holds 2 different texts of 1 file in 1 arm (executed for the swap; the wrong stamp that would follow is inferred, UNTESTED).

**14. Small, recorded.** NEITHER-PARK-IT. The proposal says `gamma_alt_threshold` is "left at the project default of 0.30"; `RunnerConfig()` gives 0.41.

## The 19 tickets

Executed by a helper I briefed, under the same hard rules. I re-executed only the first, which became finding 6.

| Ticket | Verdict | Evidence |
|---|---|---|
| `fr:3599a74cc1aa` | AGREE | Record is built 4 lines before each `sys.exit(42)`; its reason was empty until finding 6. The start script accepts 1 of 3 elements or the string "yes". |
| `pf:573681c2b46f` | AGREE | 13 of 13 archived not-intercepted falsifiers now give DISCRIMINATES; its own 2 ERROR baselines are unchanged. |
| `pf:656ef00432e2` | REFUTE | 4 of 4 archived INDETERMINATE_BASELINE are still that today; 2 fail on an integrity refusal, 2 on a bare-name `open`. Not "1 cause". |
| `pf:e747a68642d8` | AGREE | DISCRIMINATES with the staged swap, INDETERMINATE_NOT_INTERCEPTED without it. |
| `qs:e85f3d2e1c13` | AGREE (built) | `both_gates_agree` is a logical AND; the ticket's `ruled` field is empty and the runner still writes `ruling_owed`. |
| `pf:46e0aa767303` | AGREE | 0 hits for the name on the route; the lead's own 12-08 dry run still keeps the ticket. |
| `frx:6db8a4ca674c` | AGREE | `reopen_required` gives 0 rows frozen at 9533, 37 at 0; neither function is on the run's route. |
| `frx:5869d6f5e92e` | AGREE | `translate_chunk(9, 6, 12)` is 5; the translated rule skips files in 0 of 216,000 cases, index reuse in 104,430. |
| `frx:7bda5be719f4` | AGREE | `red_for_exit(0, {'passed': 60, 'failed': 1})` is 1, exit 1. |
| `pf:8ff945b22cc3` | AGREE | With `--time-sample 2` it would start a collect-only over 370 files and a run of 2; the timing claim was not checked. |
| `pf:b54f95a4384f` | AGREE | `launch_precondition()` refuses a green record of scope `board`. |
| `frx:0f54693bf482` | AGREE | `record_lane(files=[])` raises; with no git it refuses to write. The success path needs pytest, not run. |
| `qs:240dc79b69c9` | AGREE | Green board plus green lane with no suite record releases the start; `ruled` is empty. |
| `stm:cf08498cbfaa` | AGREE | `verify()` returns 2, DRIFT (`B224`, `B269`); the board guard was changed today to pass on DRIFT. |
| `pf:0922e31cefce` | AGREE | Same run, same caveat. |
| `stm:238986130875` | AGREE | OPEN, CRITICAL, blocks B20; 35 tickets block B20. |
| `pf:43fdf233fc53` | AGREE on the 2 methods, REFUTE on "not on this run's path" | 0 calls on the route, but `parse_findings` returns `verified=True` for a self-claim and it is the runner's own parser. |
| `frx:0c3470e3db62` | AGREE | Released once board and lane are re-recorded; a RED record on unchanged files refuses both routes. |
| `pf:f741dd0bb057` | AGREE | Both files are in `QUARANTINE` (13 entries); 2 further slow files are still on the board. |

## The struck items

Executed by the second helper (scratch drivers; nothing in the copy modified by it).

| Item | Status | File and function; what ran |
|---|---|---|
| 1 | APPLIED | `bench/board_budget.py:QUARANTINE`, `check`; re-boarding 1 panel guard gives `THE BOARD GREW from 370 ... to 371`. |
| 2 | APPLIED | `chunked_suite:gate_ceiling`; `gate_ceiling(806.9) = 4096.0`. |
| 3 | APPLIED | `chunked_suite:group_footprint_mib`; rise of 96.1 MiB against a constructed 96.0. |
| 4 | APPLIED | `chunked_suite:run_files`; `rc -9, breached True` against a 48 MiB cap. |
| 5 | APPLIED | `hooks/pre-commit` GUARDS order; both census guards land in 1 chunk. |
| 6 | APPLIED | `chunked_suite:peak_demand`, `breach_report`; `peak_children_mib 112.3`. |
| 7 | record only | No code of its own; its body says 7a to 7d are applied, which is not true of 7b and 7c. |
| 7a | APPLIED | `board_budget.launch_precondition`; stale green refused. |
| 7b | NOT APPLIED as struck | `scripts/does_the_lane_reach_the_run_path_2026-12-11.py`; detail below. |
| 7c | NOT APPLIED (written about only) | 0 hits for its figures in any code file. |
| 7d | APPLIED | `suite_record.validity_refusal`; green at HEAD may start. |
| 8 | PARTLY | 2 of 3 producers are executed by a test; `which_peak_field_sees_the_children_2026-12-10.py` is named on 0 code lines. |
| 9 | PARTLY | Generator `--check` exits 0, but `classify()` returns `OWED: ['B143', 'B186']`: 23 of 25 closed. |
| 10 | APPLIED | `panel_brief_validate.named_paths_a_sandbox_cannot_see`; 2 findings, 4 controls clean. |
| 11 | APPLIED | `board_budget.check`: `board 370 of 370`; `lane_check`: 13 files. |
| 12 | APPLIED | `hooks/local_resource_budget.py`; 8 of 8 cases as designed. |
| 13 | APPLIED | `hooks/ffafp_audit.py:classify_path`, `audit`. |
| 14 | APPLIED | Triage data; its "0 UNTRIAGED" headline is stale (9 rows dated today). |
| 15 | APPLIED | `why_the_resume_never_recorded`; an empty arm is reported, not silent. |
| 16 | APPLIED | `FOUNDER_AUTHORISED_FLOOR_MIB = 4096.0`; a 9000 request is clamped. |
| 17 | APPLIED | `suite_record.chunks_to_run`; after a repair: `[4..10, 1, 2, 3]`. |
| 18 | PARTLY | `material_impact_gate._claude_md_verdict` refuses an untokened edit, but accepts `CLAUDE-MD-AGREED: "zzzz ..."`; the quote is compared with nothing he typed. |
| 19 | APPLIED | `chunked_suite:group_lifetime_max_mib`; `missed_breach True` on a spike between polls. |
| 20 | APPLIED | `hooks/bash_heavy_budget.py`; `--self-check: 85/85`. |
| 21 | APPLIED | `precommit_gate_cost:main --time-sample`. |
| 23 | APPLIED | `reference_runner_v3.apply_back_command_fits_timeout`; the whole-directory command is refused before the first child process. |

**7b may not stay struck.**
- The detector finds 3 of 5 known cases, Wilson [0.2307, 0.8824].
- It reads 10 of the 13 lane files as importing nothing, so its "0 of 13 reach the run path" is not a measurement for those.
- One stated reason for a miss is false: that file has a plain `import reference_runner_v3`.
- Nothing ranks by cost.
- A wider read by the helper finds 2 lane files reaching the start set.
- Honest wording: partly built, a static probe that detects 3 of 5.

**H.**
- Item 22: built in `hooks/chunk_the_board.py`. 12 of 12 must-refuse cases refuse. Beyond finding 11, the helper got 9 of 9 further probes through, including `--only 1,2,...,62`, a loop over `--only $i`, a trailing comment containing `bench/tests/test_`, and his own prohibition quoted as agreement.
- Item 40: works. The gaps are finding 10, and a severed copy that accepts any non-empty release file (by design).
- Item 42: works. A paused pulse 37 h old is silent; the stop is allowed after 60 refusals; the carry-on command it prints is itself refused by item 22's gate in a session without his words.

## Advice for his 4 choices

1. **Target:** `bench/runner_core.py`, as proposed. `_memory.py` is the only target the wrapper's canary seeding supports, but seeding is off unless asked for.
2. **Rounds:** neither 4 nor 16 as offered. At 4, a stalled run can pause only after the last round, leaving 0 rounds to carry on; at 16, not before round index 8. 6 or 8 gives a pause with rounds left (arithmetic from the gate's 0.5 round-fraction and earliest round 3; not run through the script).
3. **Burst mode:** off. With burst on, the per-round gate is skipped.
4. **Wall clock:** not 1,800 s. The limit is checked when a round starts, so at the 624–845 s per round I noted from the brief (not re-measured), round index 3 never starts. It is also shorter than 1 seat's 5,400 s limit. Use 7,200 s or more.

**The single most likely stop in the first 10 minutes:** the settings file copied from the proposal.
- The launcher requires a `test_cmd`; the proposal's is `python3 -m pytest bench/tests/ -q --tb=line`; the runner refuses that with exit 2 (`gate_config:UNSCOPED_SUITE_CANNOT_FIT ... 11273.03 s, against a 300 s timeout`).
- I did not change the proposal: a board test pins it as the live refused case, and the settings file is his.
- Write this line instead, accepted by the runner's own predicate: `"test_cmd": "python3 -m pytest bench/tests/test_the_runner_core_lookups_announce_2026-10-29.py -q --tb=line"`.

## Disagreement — WHERE I DISAGREE

**With the brief's framing of B20.** It says that with burst mode off "the pause for review happens every round". It does not: the gate is consulted every round and pauses only on evidence. Until today 1 of its 2 clauses was dead, and the other cannot fire before the last round at 4 rounds. As proposed, B20 would most likely end on the wall-clock limit after 3 rounds with no pause, and the watching program would record `DONE`. That answers nothing about what it would do at a pause. The 4 choices offered do not include the 2 settings that decide this.

**With CC1's A.2 candidate**, as finding 9 sets out.

**With striking 7b**, as above.

**With my own finding 5 being applied silently.** It is the one repair that changes what B20 does, not only what it records. I would apply it, but it should be his call.

## What would refute me

1. **Finding 1.** A real round in which `runner_state.json` is written before `checkpoint.json` for the same round, or the real runner taking longer than a keeper pass between the two writes in a way the stand-in (early checkpoint, late state) does not model. The keeper would then publish a mismatched pair or never publish.
2. **Finding 7.** Evidence that some part of a simulated run needs a secret-named variable in the runner process. My scan of the loaded modules found only the 5 vendor key names, but it matched literal `environ.get("NAME")` reads only.
3. **The pause-reachability claim.** A measured round under 600 s on the chosen target, or a setting of `gamma_alt_earliest_round` in the final settings file, would move which rounds can pause. I used 624–845 s from memory of the brief, not a measurement of mine.

## Not reached

- **C:** `hooks/pre-commit` was not fed or run; I read only its board and ladder comments.
- **D:** the carry-on enumeration stopped at ledgers of 2 rows (343); whether a board test changes a counted file mid-chunk is untested.
- **E:** the full control was not run on the mixed-path case; only the swap was.
- **F, G, H:** executed by 2 helpers, not by me, except ticket `fr:3599a74cc1aa`. Their NOT CHECKED parts stay unchecked, notably live hook registration and anything needing pytest.
- **A.1:** no repair delivered for the 2 latent start-rule faults.
- **Stand-in limit:** the real `run_experiment` was never run end to end. Findings 4 and 5 were executed against the real resume block and the real functions, not a whole run.

**Repaired files, at their real paths in my copy** (sha256, first 16):
- `bench/tools/run_simulated_experiment_sandboxed.sh` `86c75618524a4035`
- `scripts/launch_the_orchestrator_run_v2_2026-11-24.sh` `6ee1f34c63150964`
- `bench/reference_runner_v3.py` `776fbbf5c1d8bd10`
- `bench/tools/run_simulated_experiment.py` `1125421082ca83cb`
- `bench/hil_review_trigger.py` `e845c904d57c8c48`

TRIAGE | Power cut loses every round of the run | severity=CRITICAL | escalate=NONE | why=BLOCKS-B20: the run folder returned only at the end; repaired in the wrapper and shown by a kill -9 test
TRIAGE | Carry-on by slash or absolute path refuses or overwrites the paused run | severity=CRITICAL | escalate=NONE | why=BLOCKS-B20: an absolute path restarted at round 0 over the paused checkpoint; repaired in launcher and wrapper
TRIAGE | Launcher watchdog reports a finished run as 0 rounds NO_SIGNAL | severity=NON_CRITICAL | escalate=NONE | why=UNINTERPRETABLE: it read the wrong folder; repaired by passing the outcome directory
TRIAGE | Carried-on run drops 3 saved series including the gate's own | severity=CRITICAL | escalate=NONE | why=UNINTERPRETABLE: report and pause gate lose pre-pause rounds; resume block repaired and executed
TRIAGE | Mechanical-fault counter returns 0 for every real registry | severity=CRITICAL | escalate=SPEC_OR_PERFORMANCE | why=UNINTERPRETABLE: repair makes an early pause possible in B20, which changes what the run does, so it is his to accept
TRIAGE | Pause record carries an empty reason | severity=NON_CRITICAL | escalate=NONE | why=UNINTERPRETABLE: field names did not match the Verdict; repaired, old names still read first
TRIAGE | Simulated run can bill when a key and a proxy are in its environment | severity=CRITICAL | escalate=NONE | why=BLOCKS-B20 as unsafe: name-lookup block is bypassed by a proxy; run now removes secret-named variables
TRIAGE | No record of which commit each leg ran on | severity=NON_CRITICAL | escalate=NONE | why=UNINTERPRETABLE after a repair between legs; one line per leg added to the run log
TRIAGE | Proposal test_cmd is refused by the runner at start | severity=CRITICAL | escalate=NONE | why=BLOCKS-B20: exit 2 in the first seconds if the settings copy the proposal; a scoped command is given
TRIAGE | Pause unreachable under 4 rounds and an 1800 s limit | severity=CRITICAL | escalate=SPEC_OR_PERFORMANCE | why=UNINTERPRETABLE: B20 would end with no pause; rounds and wall-clock limit are his choices to change
TRIAGE | Start rule allows 17 of 504 states the approved rule refuses | severity=NON_CRITICAL | escalate=NONE | why=NEITHER-PARK-IT: latent today because the live suite record is red, clean and old
TRIAGE | Board gate passes 4 respellings of the whole suite | severity=NON_CRITICAL | escalate=NONE | why=NEITHER-PARK-IT: item 22 gate is narrower than its rule; recorded with a runnable battery
TRIAGE | Material-impact gate passes 4 launch spellings and refuses 4 read-only commands | severity=NON_CRITICAL | escalate=NONE | why=NEITHER-PARK-IT: module-form start of the runner is not seen; recorded with a runnable battery
TRIAGE | Stop gate does not hold a session for a killed experiment run | severity=NON_CRITICAL | escalate=NONE | why=NEITHER-PARK-IT: the launcher watchdog still closes the run; recorded only
TRIAGE | Note edits during the board void chunk coverage but not the record | severity=NON_CRITICAL | escalate=NONE | why=NEITHER-PARK-IT: costs reruns, never a false green; operating rule is to touch nothing meanwhile
TRIAGE | Falsifier control mixes texts when the staged path is not written out | severity=NON_CRITICAL | escalate=NONE | why=NEITHER-PARK-IT: swap executed, the wrong stamp is inferred and untested; rare path form
TRIAGE | Final report after carry-on lists only later rounds | severity=NON_CRITICAL | escalate=NONE | why=UNINTERPRETABLE in part: earlier rounds are in the pause report beside it; recorded, not repaired
TRIAGE | Item 7b is struck but only partly built | severity=NON_CRITICAL | escalate=NONE | why=NEITHER-PARK-IT: detector finds 3 of 5 and reads 10 of 13 lane files as importing nothing
TRIAGE | Items 8, 9 and 18 are struck but partly applied | severity=NON_CRITICAL | escalate=NONE | why=NEITHER-PARK-IT: 1 producer unexecuted, 2 decisions still owed, agreement quote is unchecked
TRIAGE | Ticket pf:656ef00432e2 answer refuted | severity=NON_CRITICAL | escalate=NONE | why=NEITHER-PARK-IT: 4 of 4 baseline-indeterminate falsifiers are still indeterminate, from 2 causes
TRIAGE | Ticket pf:43fdf233fc53 self-claim defect is on the route | severity=NON_CRITICAL | escalate=NONE | why=NEITHER-PARK-IT: the runner's parser marks a self-claim verified; downstream effect was read, not run
TRIAGE | api.moonshot.ai is missing from PAID_HOSTS | severity=NON_CRITICAL | escalate=NONE | why=NEITHER-PARK-IT: no caller in a simulated run reaches it; one-string addition when convenient
TRIAGE | Proposal states gamma_alt_threshold 0.30 but the runner default is 0.41 | severity=NON_CRITICAL | escalate=NONE | why=NEITHER-PARK-IT: the B20 record would misstate its own gate setting; correct the note

[verbatim-end]


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 265 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel joint_the_last_review_before_the_board_2026-12-23) -->

## Verdict

- **A — SOUND for B20 as configured (star topology, burst off). The author's one remaining difference is real but wider than he states.** A carried-on run matched a never-stopped run for a stop in round 0, 2 stops in 1 run, and RICH mode: 13 of 13 prompts equal, 0 differences in `runner_state.json`, and the report differed only in its Merkle root. In relay, a kill at any point between the `runner_state.json` write and the next `persist` loses the last judged round's directed messages, not only a kill during the answers. B20 is star, so this is parked. Burst was not executed. Command: `python3 -B experimental_notes/seat_evidence/joint_the_last_review_before_the_board_2026-12-23/qa1_relay_messages_after_a_kill.py` → `FALSIFIED: 1 message(s) of the last judged round are lost`.
  - A2: the author's `.copy` note plus fetch-home is sound. On his machine `$TMPDIR` holds files more than 3 days old that dirhelper did not remove across the 17 December reboot, so the stated "after 3 days the rounds are gone" weakness did not occur.
  - A3: re-running is right. I found no pair of files on which the author's code re-runs where it should refuse.
- **B — SOUND.** The author is right on both classes. Both are latent while `resources/suite_record.json` is RED, and route 2 decides. Command: `python3 -B experimental_notes/seat_evidence/blind_the_last_review_before_the_board_2026-12-23/fable/experimental_notes/seat_evidence/blind_the_last_review_before_the_board_2026-12-23/fable/qa1_enumerate_start_states.py` → 504 states, 25 wrong = 15 + 10, each matching the author's ruling.
- **C — BROKEN, parked.** It is a commit gate and B20 does not pass through it. Command: `python3 -B experimental_notes/seat_evidence/joint_the_last_review_before_the_board_2026-12-23/qc_feed_the_whole_suite_rule.py` → 8 of 15 answers wrong.
- **D — SOUND.** No false mechanical-fault stop is expected on `_memory.py`. Command: `python3 -B .../qd_replay_the_control_on_memory.py bench/logs/sim45_memory_20260908T033012Z/runner_state.json <repo-copy>` → `stamped 2 of 61`, and MECHANICALLY_BROKEN does not fire by the end of round 0 or round 1.
- **E — settled per ticket below.** `pf:656ef00432e2`'s other cause does not touch B20, so I made no change to `bench/reference_runner_v3.py`.
- **F — mostly APPLIED.** 7b's body overstates; 22 can only be struck in a narrowed form.
- **G — DELIVERED, both files.** Command: `python3 -B .../qg_would_the_start_accept_the_settings.py experimental_notes/data/b20_settings_proposal_*.json bench/b20_configs/b20_dry_run_arm.json` → both proposals `accepted`; the dry-run arm `FALSIFIED`.
- **H — REPAIRED BY ME** in `bench/bugzilla_loop.py`. Command: `python3 -B .../qh_the_fix_verifier_blames_the_fix_for_the_baseline.py` → before the repair `FALSIFIED: ['A1 …_memory.py', 'A2 …runner_core.py']`; after it `clean`.

## Findings

**F1 (question H). The fix verifier refuses every fix on both B20 targets, citing faults the targets already have.** Tag UNINTERPRETABLE (the closure record). File `bench/bugzilla_loop.py`, `run_verification`, called by `attempt_close`.

- **The defect.** The verifier closes a finding only if ruff, mypy and bandit pass on the patched copy. Both targets fail those tools before any fix is applied (`qg_the_fix_verifier_on_the_unmodified_targets.py`):
  - `_memory.py`: `ruff=False`, F401 `dataclasses.field` imported but unused.
  - `runner_core.py`: `ruff=False`, E402; `mypy=False`, `Name "_cap_identity" already defined (by an import)`.
  - The script prints `FALSIFIED`.
- **What that means.** Every close attempt on either target is refused whatever the fix does, and the log records it as the fix's failure. Across the archived `_memory.py` runs, 0 of 37 attempts verified (Wilson 95% [0, 0.094058]). By the project's own precedent this is the uninterpretable case: the apply-back gate's 34/34 refusals were cured the same way on 2026-11-02.
- **Falsifier before the repair.**
  - A neutral fix (a trailing comment) on each real target gave `closed=False`, with the target's own F401 or E402 as the reason.
  - The new-type-error control was also refused, but blamed on ruff F401 instead of its own mypy error.
- **The repair** (+90/−14 lines; diff at `seat_evidence/.../h_bugzilla_loop_baseline_repair.diff`):
  - `_STATIC_CMDS`: one table of commands, used for both the verdict and the comparison.
  - `_tool_diagnostics`: reads each tool's full output, because `_run_tool` keeps only 1000 characters. It counts (rule, message) pairs with paths and positions removed, and returns None when the tool reached no verdict.
  - When `baseline_path` is a Python file, each failing tool is re-run on a same-named copy of the unmodified target. The tool is excused only if the fix added no diagnostic; otherwise the failure names only what is new.
  - A new `VerificationResult.baseline_excused` field carries what was excused, and the PASS reason states it.
- **Falsifier after the repair.**
  - A1: `closed=True  verified by ruff, mypy, bandit; not the fix's, present unmodified: ruff: 1 diagnostic(s) present unmodified, 0 new`.
  - A2: closed, with `ruff: 4 …; mypy: 2 … 0 new`.
  - B (new unused import): refused, `new since unmodified: F401 \`os\` imported but unused`.
  - C (new type error): refused, naming its mypy `attr-defined` errors.
  - E (a second copy of the baseline's F401): refused.
  - D (mypy not installed): refused.
- **Attacking my own repair.**
  - A missing or timed-out tool still fails (control D), as the pinned test `test_an_unavailable_tool_is_a_fail_not_a_free_pass` requires.
  - Nothing changes for a caller that passes no `baseline_path`.
  - I re-evaluated the 3 source-pinning conditions in the tests directly: all True.
  - The patched module is ruff- and mypy-clean. The original's only ruff finding was an unused `shutil` import, which the repair now uses, so nothing was removed.
  - **UNTESTED:** I did not run pytest on the 6 test files that drive the verifier, as the brief forbids it.
  - The module is inside the harness digest, so a board must run before B20. The batch needs one anyway.

**F2. The dry-run arm cannot start, and its bounds would end the run before a pause is possible.** Tag BLOCKS-B20 if used. File `bench/b20_configs/b20_dry_run_arm.json`; the launcher's refusal message still points to it (`scripts/launch_the_orchestrator_run_v2_2026-11-24.sh:138`).

- `apply_back_command_fits_timeout` returns `False -- gate_config:UNSCOPED_SUITE_CANNOT_FIT`, so `main()` returns 2 at start.
- `wall_clock_cap_s` 1800 is checked at the start of each round (`reference_runner_v3.py:20778`). Across the 8 distinct archived 6-seat `_memory.py` runs:
  - round 0 alone exceeded 1800 s in 3 of 8 (Wilson [0.136844, 0.694258]);
  - rounds 0 and 1 together exceeded it in 4 of 8 (Wilson [0.215216, 0.784784]).
- The review pause for a stalled run cannot fire before round 3, so under this cap it is practically unreachable.
- The file's text says `gamma_alt_threshold` is 0.30; RunnerConfig reads 0.41.
- Repaired by substitution, not by editing `bench/`: the 2 G files replace it.

**F3. Nothing on the B20 route caps the memory of a single process.** Tag BLOCKS-B20 (unsafe), judged by consequence rather than measured probability. Not repaired; see Not reached.

- Searching `bench/`, `scripts/` and `hooks/` for `setrlimit` / `RLIMIT` gives 0 hits.
- `~/.claude/hooks/bash_heavy_budget.py` treats only pytest, `git commit` and a few named scripts as heavy. A SymPy command is not heavy.
- Re-run falsifiers are bounded by their 30 s timeout. From the two macOS memory-kill (Jetsam) reports in `pf:82125699d9da`, growth was at least 20.6 MiB/s up to 4503 MiB, then 5355 MiB in 230 s = 23.3 MiB/s. At that rate a falsifier reaches about 0.7 GiB before it is killed.
- Commands run by the stand-in seats are not bounded at all, and every seat is instructed to use SymPy.

**F4. Relay topology: directed messages are lost on a resume.** Tag NEITHER-PARK-IT. Functions: `InsectBrain.persist`, and the `runner_state.json` write in `run_experiment`.

- The runner order is `persist 21410 < extract 21941 < runner_state 22782`.
- `qa1` output: the uninterrupted brain holds 2 messages; the carried-on brain holds 1, `[0]`.
- One-line repair, not delivered: call `brain._save_checkpoint()` after the `runner_state.json` write.

**F5. Burst mode: a carried-on run keeps phase 0's code and prompt.** Tag NEITHER-PARK-IT. `full_code` is built at line 20045 and never rebuilt on resume. Found by reading only (UNTESTED). B20 runs with burst off.

**F6. A carried-on run in a new sandbox re-runs old falsifiers against the previous sandbox's files.** Tag NEITHER-PARK-IT.

- 29 of 1202 archived falsifiers hold a `cdsfl_sim` absolute path (Wilson [0.016850, 0.034435]), in 6 of 42 runs (Wilson [0.067160, 0.278411]).
- `_retarget_falsifier` substitutes only the current repository root.
- The downstream effect is UNTESTED; it matters only if the target is repaired between legs.

**F7. `hooks/chunk_the_board.py:_whole_suite` lets 7 whole-suite forms through and refuses 1 ordinary command.** Tag NEITHER-PARK-IT.

- Forms allowed through:
  - a directory together with a file;
  - `$(echo bench/tests)`;
  - a shell variable naming the directory;
  - `"$PWD"`;
  - `xargs`;
  - `/usr/bin/env python3 -m pytest`;
  - `python3 -X dev -m pytest`.
- Ordinary command refused: `--rootdir .`.

**F8. The verifier's test step runs on the unmodified tree, and its docstring promises a baseline check that does not exist.** Tag NEITHER-PARK-IT. `run_verification` calls `_run_tool(test_cmd.split())` with no sandbox and the process's own working directory, so the result cannot depend on the fix.

**F9. B20 is the first run on this route with a test command set, which activates S_k's `e2_regression` check.** Tag NEITHER-PARK-IT; recorded so the results are read correctly.

- Each finding, each round, costs a whole-repository copy: measured 8.71 s and 11.03 s (`qg_per_finding_sandbox_cost.py`). At 19–27 findings per round that is about 3–5 minutes per round before any pytest time.
- S_k scores therefore change relative to the archive, which affects comparisons with archived runs.

## The disputed tickets

- **`pf:573681c2b46f` — both seats partly right.** The 9 outcomes are 2 INDETERMINATE_BASELINE + 7 NOT_INTERCEPTED, so cc2 is right that this is not 1 cause. fable is right that the NOT_INTERCEPTED part is repaired: 13/13 DISCRIMINATES in fable's run, and in my replay 36 of 54 DISCRIMINATES with 0 NOT_INTERCEPTED. Settled by execution.
- **`pf:e747a68642d8` — fable is right.** Settled by executing the staged swap.
- **`pf:46e0aa767303` (B260) — a naming gap.** 95 anchors carry the concept and no code reads the name, so fable and CC1 are right about the code. cc2 is right that the record should carry the formal name, "Layer 1 — Structured Certificates". Settled by search.
- **`frx:6db8a4ca674c` — cc2 is right on substance.** `bench/on_path.py`'s own docstring says "NOT YET SHOWN TO TERMINATE", and B274 is still marked PROPOSED. CC1's "supplied" overstates. It does not touch the run.
- **`stm:238986130875` — both partly right.** It is a standing instruction (fable and CC1 are right on its nature), and cc2 is right that it should not count as an OPEN blocker.
- **`frx:0c3470e3db62` — both partly right.** cc2 is right on the wording: by `suite_record.py:1503–1505`, a fresh RED record on unchanged files refuses both routes. fable is right on the effect today: the live record is RED and changed since, so route 2 decides.
- **`pf:43fdf233fc53` — fable is right in part.** The self-claim is on the route:
  - `runner_core.py:450` asks seats for VERIFIED;
  - the registry copies it, and the Bugzilla check is skipped when an entry is verified (`reference_runner_v3.py:6269`);
  - 320 of 1497 archived closures are self-claimed + falsifier CONFIRMED + no Bugzilla check (Wilson [0.193740, 0.235247]);
  - the role-reassignment methods have 0 callers.
  - Parked for B20.
- **`pf:656ef00432e2`, its other cause.** Confinement refuses the control's directory scans of `bench/logs` and `experimental_notes`, which yields INDETERMINATE_BASELINE.
  - In my replay this was 5 of 54 (Wilson [0.040201, 0.199099]): 2 with baseline INTEGRITY_VIOLATION and 3 with baseline REFUTED. None was stamped, and CONFIRMED stands, flagged.
  - In B20 the falsifier gate applies the same confinement, so such a falsifier is refused at the gate before the control sees it.
  - It does not touch B20, so I made no repair.

## The struck items

- **7 — APPLIED.** 7a and 7d are applied, 7c is withdrawn, 7b is partly built.
- **7b — the heading is APPLIED; the body is not.** Its "0 of 13 reach" (Wilson [0, 0.228095]) is overstated. The detector reports a first-party closure of 0 modules for 10 of 13 lane files (Wilson [0.497436, 0.918205]), yet those files hold 5–39 import or spawn lines. Missing: a closure that follows imports. B20 does not need it.
- **7c — APPLIED.** The figures `430.47` and `118 overturned` appear only in the fix list.
- **8 — APPLIED.** The script prints `is BLIND to children : True` and `SEES children : True` in 4.55 s.
- **9 — APPLIED.** `classify()` returns MINE 78, GRANTED 4, HIS_DEFERRAL 4, OWED [].
- **14 — APPLIED as dated** ("0 UNTRIAGED ON 2026-12-12").
- **18 — APPLIED.** The lookup is built and the relevance residual is acknowledged.
- **22 — NOT strikeable as worded (F7).** Strike it only if it is narrowed to the forms actually closed and the 7 that pass are recorded. Or, in code: let the positional-argument analysis decide whenever `_PYTEST` matches.
- **40 — may be struck.** B is SOUND; only latent classes remain.
- **42 — UNTESTED by me.** fable's execution stands.

## Advice for his choices

- **Target:** `bench/dm/_memory.py` first. It has 8 archived comparator runs, 1 at today's sha256. `runner_core.py` has never been run under stand-in seats.
- **Rounds:** 6. The review pause for a stalled run needs round 3 or later and at least half the rounds done. With 4 rounds that is only the last round; with 6 it is rounds 3–5, leaving room to carry on.
- **Wall clock:** cap at 28800 s. Expect roughly 5–7 hours. The slowest archived 4-round run took 11,949 s, and B20 adds the S_k copies. If the archived times did not already include it, the falsifier control adds about 33 s per newly CONFIRMED finding (1790 s for my 54 replays).
- **Burst:** off.
- **Success if nothing stops the run:** exit 0; the run ends by convergence or at max_rounds; every round carries `hil_measured`; `carried_on_at == []`; no pause record; no RESUME in the watcher's decision log. Report this as "no pause was needed". It is the expected outcome: 7 of 8 archived `_memory.py` runs were at or above 0.41 by round 3 (Wilson [0.529112, 0.977583]).
- **Memory watch:** needed (F3). It must sample often enough to matter: at 23.3 MiB/s a 60 s interval admits about 1.4 GiB of growth between checks.

## Disagreement — WHERE I DISAGREE

- **With the author on A1:** the relay loss is not confined to "a kill during the answers". Any kill in the window `runner_state.json` write → next `persist` loses those messages; qa1 shows it.
- **With the dry-run arm's definition of success** ("reaches a HIL review pause and exits 42"): the archive predicts no pause on `_memory.py` in 7 of 8 runs. Judged by that definition, a healthy B20 would read as a failure.
- **With the brief's framing of H as a first-10-minutes failure:** with my G files I found nothing that fails in the first 10 minutes. The certain defect (F1) corrupts a reading rather than stopping the run. The most consequential one (F3) has no measured probability. I chose F1 because it is certain, and I say so rather than inflate it.
- **With CC1 on `frx:6db8a4ca674c`:** "supplied" overstates what exists.
- **With fable's first-round 7b body:** "0 of 13 reach" is overstated (above).
- **With cc2's first-round position on A3:** re-running is right, and I found no pair of files on which it re-runs wrongly.

## What would refute me

1. The F1 repair excuses a genuinely new fault: for example, a fix whose new diagnostic has exactly the same rule and message as one it removes, or any of the 6 test files that drive the verifier going red under pytest, which I could not run.
2. Either G `test_cmd` fails at baseline in the B20 sandbox, or takes more than 120 s there. Its timing is UNTESTED; the file choices rest on static checks only.
3. A B20 round 0 or 1 on `_memory.py` stamps at least half of 6 or more findings as `mechanical_fault`. My D replay covers 1 archived run. With thin rounds: P(at least 3 of 6) = 0.0215771 at q = 0.111895 (SciPy; the same value computed with Wolfram Language, local Wolfram Engine).

## Not reached

- A memory watch: neither built nor tested.
- D on `runner_core.py`: no archived run with seat-supplied corrected copies exists.
- Burst resume executed.
- Downstream effect of old-sandbox falsifiers after a carry-on (F6).
- Timing of either `test_cmd` (pytest forbidden).
- The launcher's pointer to the dry-run arm (F2).
- Re-executing item 42.

TRIAGE | Fix verifier refuses every fix on both B20 targets | severity=NON_CRITICAL | escalate=NONE | why=certain on both targets; corrupts the closure record, not the pause question; repaired in bugzilla_loop.py
TRIAGE | Dry-run arm cannot start and caps out before a pause | severity=NON_CRITICAL | escalate=NONE | why=start refusal is immediate and loud; replaced by the 2 delivered settings files
TRIAGE | No per-process memory ceiling on the B20 route | severity=CRITICAL | escalate=NONE | why=one SymPy process froze his 8 GiB machine on 14 Dec; seats are unbounded; watch not built
TRIAGE | Relay resume loses last judged round's messages | severity=NON_CRITICAL | escalate=NONE | why=confirmed by execution; B20 runs star topology
TRIAGE | Burst resume keeps phase 0 code and prompt | severity=NON_CRITICAL | escalate=NONE | why=found by reading only, untested; B20 runs burst off
TRIAGE | Carried-on falsifiers read the previous sandbox | severity=NON_CRITICAL | escalate=NONE | why=29 of 1202 archived falsifiers; matters only if the target is repaired between legs
TRIAGE | Whole-suite rule lets 7 forms pass, refuses 1 | severity=NON_CRITICAL | escalate=NONE | why=commit gate, not on the B20 path; 8 of 15 answers wrong by execution
TRIAGE | Verifier test step ignores the fix; docstring false | severity=NON_CRITICAL | escalate=NONE | why=the test result cannot depend on the patch; decisions rest on the apply-back gate
TRIAGE | S_k regression check activates for the first time in B20 | severity=NON_CRITICAL | escalate=NONE | why=about 3-5 min per round of repository copies; S_k not comparable with archive

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 184 recorded tool call(s).

<!-- verbatim-begin: fable (panel joint_the_last_review_before_the_board_2026-12-23) -->

## Verdict

`E/` = `experimental_notes/seat_evidence/joint_the_last_review_before_the_board_2026-12-23/fable/`

- **A — REPAIRED BY ME.** 14 of 15 rehearsed stop-and-carry-on cases match the uninterrupted run; the 15th, a pause at the last round, crashed. `python3 -B E/qa1_a_run_paused_at_its_last_round_is_carried_on.py /tmp/w`
- **B — SOUND.** His refusal on the 10 states is right and my oracle was wrong. On the 15 the red record should win, but leaving it is acceptable. `FABLE_SRC=$PWD python3 -B <my blind-round qa1_enumerate_start_states.py>` (504 states, 25 differences from my oracle).
- **C — BROKEN in part, parked.** `hooks/chunk_the_board.py:_whole_suite` lets 5 whole-or-most-of-suite forms through; no ordinary command was refused. `python3 -B E/qc_feed_the_board_hook.py` (exits 1).
- **D — SOUND on `bench/dm/_memory.py`.** 2 of 54 archived findings are stamped; no data exists for `bench/runner_core.py`. `python3 -B E/qd_the_repaired_control_over_archived_falsifiers.py bench/logs/sim45_memory_20260908T033012Z bench/dm/_memory.py OUT`
- **E — none of the 8 tickets stops B20**; 3 of those answers are UNTESTED this round (below).
- **F — 18, 40 APPLIED; 22 not yet; 7, 7b, 7c, 8, 9, 14, 42 not reached.**
- **G — DELIVERED, both accepted by the start route's own checks.** `python3 -B E/qg_the_settings_files_are_accepted.py experimental_notes/data/b20_settings_proposal_memory.json experimental_notes/data/b20_settings_proposal_runner_core.json`
- **H — REPAIRED BY ME.** Started from the file the start script points to, the launcher ends in its first seconds. `python3 -B E/qg_the_settings_files_are_accepted.py bench/b20_configs/b20_dry_run_arm.json` (REFUSED).

## Findings

**1. A run that pauses at its last round cannot be carried on. BLOCKS-B20. Critical.**
- **Where:** `bench/reference_runner_v3.py:run_experiment`. The carried-on leg plays no round, and the closing stage reads `round_idx`, `converged` and `conv_reason`, which only the loop sets.
- **Why it matters at 4 rounds:** the stall clause cannot fire before round 3, so the last round is the only place a stall pause can happen.
- **Falsifier on the original runner** (sha `6863c742c356756b`, run through a `REHEARSE_REPO` overlay):
  ```
  leg 1: exit 42; ...STALLED_AND_OUT_OF_ROOM
  leg 2, carried on: exit 1; UnboundLocalError: cannot access local variable 'converged' ...
  FALSIFIED: the carried-on leg did not end 0; no final report was written
  ```
- **Same falsifier on the repaired runner:**
  ```
  leg 2, carried on: exit 0
  final report: 4 rounds; carried_on_at [4]; location_crit_series [1, 2, 2, 1]
  NOT FALSIFIED
  ```
- **Repair (+17 lines):** the 3 names are set before the loop, the verdict is saved in `runner_state.json` (`converged`, `conv_reason`), and `location_crit_history` is recomputed when no round is played.
- **Against the uninterrupted run:** `runner_state.json` has 0 differences and the 3 closing-stage prompts are identical.
- **Other checks:** his static check, lifted unchanged and run without pytest, passes (`E/qa1_the_authors_own_static_check_without_pytest.py`). `scripts/break_it_on_purpose_2026-12-23.py --check` reports 216 breaks, 0 lost.
- **Files:** `bench/reference_runner_v3.py` (sha `fb7a8eb350344628`); `bench/tools/cy_actuator_2026-11-03.py` (6 cited line numbers moved, 9 of 9 resolve, sha `bc54bdcce518c9e5`).
- **Gap I leave:** no pytest test executes this path, because I may not run pytest. The case to add is "pause at the last round" in `TestACarriedOnRunIsTheSameRun`.

**2. The proposal's `test_cmd` is refused at the start. BLOCKS-B20. Critical.**
- **Where:** `bench/b20_configs/b20_dry_run_arm.json`; refused by `bench/tools/run_simulated_experiment.py:688`.
- **Output:** `REFUSED ... UNSCOPED_SUITE_CANNOT_FIT ... 11273.03 s, against a 300 s timeout`.
- **Repair:** the 2 settings files (question G).

**3. A 1800 s wall clock ends the run before the only round that can pause it. UNINTERPRETABLE. Critical.**
- The cap is read only when a round starts.
- Over 17 distinct archived stand-in runs (5 or 6 seats, 4 or more rounds), the first 3 rounds took 1133 s at least, 2278 s at the median, 7622 s at most.
- Under 1800 s the 4th round starts in 5 of 17 (0.294, Wilson [0.133, 0.531]). Under 10800 s it starts in 17 of 17.
- **Repair:** `wall_clock_cap_s: 10800` in both files.

**4. The proposal defines success as a pause, and the archive says a pause is the exception. UNINTERPRETABLE. Not critical.**
- Replayed through `bench/hil_review_trigger.py:assess`, the stall clause would have paused 4 of 21 archived stand-in runs within 4 rounds (0.190, Wilson [0.077, 0.400]); with 5 or 6 seats, 2 of 17.
- Recorded in each file's `_what_counts_as_success` note. No code change.

**5. `_whole_suite` lets 5 forms through. NEITHER-PARK-IT. Not critical.**
- `pytest $(ls bench/tests/test_*.py)`
- `find bench/tests -name 'test_*.py' | xargs python3 -m pytest`
- `ls bench/tests/test_*.py | xargs pytest`
- two globs that together name every file
- `bench/tests/test_the_*.py` (275 of 1016 files)
- 13 of 18 such forms are refused; 12 of 12 ordinary commands are allowed.
- No repair delivered: the hook is live on every command of his session and I cannot run its 26 deliberate breaks.

**6. Nothing puts a memory ceiling on the run. NEITHER-PARK-IT, with a condition.**
- `scripts/cy_watchdog_2026-10-02.py` has no ceiling; the one that exists is scoped to `scripts/chunked_suite_2026-11-30.py`.
- What the runner starts is time-bounded: 30 s per falsifier, 120 s and 300 s per test leg.
- A seat call is bounded only at 5400 s. See the memory line under advice.

**7. `burst_mode: "on"` ends a stand-in run in 2 s. NEITHER-PARK-IT.**
- `OverflowError: cannot convert float infinity to integer` at `bench/burst_planner.py:344`; stand-in seats have no context limit recorded.
- Under `auto`, `should_burst` answers False for both targets. Carry-on under burst is therefore UNTESTED.

**8. Small differences that remain after a carry-on. NEITHER-PARK-IT.**
- The 5 `hil_measured` / `hil_reasons` fields are one round stale in `report_so_far`, and in the final report of a run paused at its last round.
- `budget_extended` is missing from that report. A run with `extension_cap > max_rounds` paused at its last budgeted round would lose its extension (UNTESTED).
- The wall clock restarts on every leg (by reading; UNTESTED).

**9. His rehearsal tool mislabels a leg that plays no round. NEITHER-PARK-IT.**
- `rehearse_pause.py` starts `CURRENT["round"]` at 0 in every process, so such a leg gets round-0 canned answers and overwrites the saved round-0 prompts.
- That shows as 6 state and 16 report differences that are the tool's, not the runner's.
- `E/qa1_rehearse_with_the_round_label_kept.py` changes that one line and nothing else.

**10. The control calls 8 of 54 archived falsifiers nondeterministic. NEITHER-PARK-IT.**
- 0.148, Wilson [0.077, 0.266]. Cause not established. These end indeterminate and set no stamp.

**11. 14 files named `.env` sit in old `cdsfl_panel_*` / `cdsfl_disc_*` temp copies. NEITHER-PARK-IT.**
- Names only; nothing opened. He should delete them.

**Question A in detail**
- **A1.** Prompts were equal in every case (17 of 17, or 13 of 13 under relay).
  - Cases: pause at round 0 and 1; cut at 0, 1 and 3; kill during answers at 1 and 3; 4 two-stop sequences; relay pause, cut and kill.
  - Report differences: the chain's root, plus 1 record when the pause report is sealed. That happens only because the rehearsal's name begins with `r`; `b20_dry_run_arm` does not.
  - 3 cases were compared across original and repaired code; they differ only by the 2 keys the repair adds.
  - His remaining relay difference: my relay kill showed none, but I did not check that the canned answers carry directed messages. By reading, `load_checkpoint(keep_rounds)` does not trim `directed_messages`. I accept his claim; B20 uses star.
  - Default mode: the only differences I examined were my own harness's folder names in the prompt. The state comparison was not normalised, so that is UNTESTED.
- **A2. His 3-line pointer.**
  - The temp folder holds 18 entries born before the last boot (2026-12-17), the oldest from 2024-04-16, and 82,513 files untouched for more than 3 days.
  - Neither a restart nor the 3-day cleaner has removed anything here, so I withdraw my periodic copy.
  - What his loses is common to both designs: `runner_state.json` is not fsynced.
- **A3. His rule.**
  - A gap of exactly 1 round is what a cut between the 2 writes produces. Refusing it refuses the case the route exists for.
  - 4 cut cases re-ran the round and matched. I found no pair it should have refused; a pair from 2 different runs is UNTESTED.

**Question D in detail**
- Of 54: 35 DISCRIMINATES, 2 NO_DISCRIMINATION, 17 indeterminate.
- Stamped: 2 of 54 = 0.037, Wilson [0.010, 0.125].
- The clause needs at least 6 findings and at least half stamped. P(3 or more of 6) is 0.0010 at the measured share and 0.031 at the upper bound (computed on the 53 then in; the 54th was a DISCRIMINATES).
- Wolfram Language (local engine) agrees: [0.0104, 0.1275], 0.000986, 0.0308.
- Neither number is shown wrong. Independence across seats is assumed.
- Result file: `E/qd_result_sim45_memory_20260908T033012Z.jsonl`.

## The disputed tickets

I judge each ticket on its substance; I do not restate who held which side.

- `pf:573681c2b46f` — no longer true on this target: 37 of 54 determinate (0.685, Wilson [0.553, 0.793]). Does not block.
- `pf:e747a68642d8` — UNTESTED this round; my run used the in-repo path. If still present the outcomes are indeterminate: no stamp, no stop. Does not block.
- `pf:46e0aa767303` — a naming matter. Does not block.
- `frx:6db8a4ca674c` — the material-impact regime is a termination rule in force; the run is bounded by rounds and clock. Does not block.
- `stm:238986130875` — a standing instruction, not a defect. It should not carry `blocks: B20`.
- `frx:0c3470e3db62` — concerns the suite record. The board plus 13 slow files route needs no suite. Does not block B20; it bears on item 44.
- `pf:43fdf233fc53` — not re-executed. It changes which stand-in holds a role, not whether the run pauses or can be read. Does not block B20; stays critical for runs compared across seats.
- `pf:656ef00432e2` — the other cause does not touch B20, so no repair. 2 integrity refusals reproduced (C0038, C0047) and 3 falsifiers error on the corrected copy; all end indeterminate. 0 of 54 came out `INDETERMINATE_NOT_INTERCEPTED`, the outcome the ticket was raised on.

## The struck items

- **7** — not reached.
- **7b** — its heading now says PARTLY BUILT; not re-measured.
- **7c** — not reached.
- **8** — not reached.
- **9** — not reached.
- **14** — not reached.
- **18** — APPLIED on what I ran: `_never_typed` answered 9 of 9 cases correctly (`E/qc_an_invented_agreement_is_refused.py`). An agreement only a tool result or the assistant wrote is refused, and it fails closed with no session record. MultiEdit not re-tested.
- **22** — not yet. Its text says every whole-suite command is refused; 5 are not. What is missing, as code, is the 5 `refuse` rows that `E/qc_feed_the_board_hook.py` marks WRONG. Either close them or add them to the item's "what it does not see".
- **40** — APPLIED. The launcher asks `validity_refusal` itself (line 711), so the direct routes are covered. The 15 states stay on `qs:1ee2f1a29847`.
- **42** — not examined. It is about the board runner, which I ran nothing on.

## Advice for his choices

- **Target:** `bench/dm/_memory.py`.
  - Its test command is the only one the archive measured: inside 120 s in about 315 readings (my tally by its 55-test count), and inside 300 s 19 of 19 times after the files' last edit.
  - It is the only target with a measured stamp share.
  - For `bench/runner_core.py`, 42 of the 48 named tests ran and passed in 1.0 s when called without pytest; the fit under pytest is UNTESTED.
  - Experiment 39-0's own check on `runner_core.py` timed out 16 of 16.
- **Rounds:** 4, with `extension_cap` 4. This requires the repair in finding 1.
- **Wall clock:** 10800 s. The median archived 4 rounds took 2886 s; the worst 11949 s.
- **Burst:** off.
- **Success if nothing stops it:** exit 0, 4 rounds in the report, chain sealed, a decision log showing a finished run and no action. That passes the run and says nothing about pauses. Expect it in roughly 4 runs of 5.
- **Memory:** no watch is needed first, provided the run is the only heavy thing on the machine: no board, suite, panel round or ad-hoc computing while it is live.
  - The 14 December process grew about 20 MiB/s, so a 30 s falsifier reaches about 0.6 GiB.
  - The exposure is a seat's own tool use.
  - The kill reports from the archived runs' dates are no longer on disk, so "no stand-in run ever froze the machine" is an absence of record, not a measurement.

## Disagreement

**WHERE I DISAGREE**

- **With cc2, and with my own blind-round position, on A2.** The periodic copy home answers a loss this machine has not shown.
- **With cc2 on A3.** Refusing a mismatched pair refuses the 1-round gap every cut in the judging window produces.
- **With the brief on B ("deliver the function").** I hold today's answer on the 15 states wrong in principle and still deliver nothing. Those states need a green full suite on the present files, which nothing before B20 produces, and I cannot run the start rule's 24 deliberate breaks.
- **With the proposal on three points.**
  - A success definition that needs a pause is unmet in about 4 runs of 5 through no fault of the run.
  - 1800 s is not "a bounded arm that completes"; it is an arm cut at round 2 or 3 in 12 of 17.
  - Its note gives the gate threshold as 0.30; the code default is 0.41.
- **With item 22's wording,** as above.
- **With my own measurement.** D is 1 archived run on 1 target, and I ran rehearsals at the same time as it, which may account for 1 "clone failed" error.

## What would refute me

1. **The repair.** A last-round pause whose carried-on leg differs from the uninterrupted run in `runner_state.json`, or in the report beyond the 8 fields named (`budget_extended`, 5 stale HIL fields, chain root and count). Most likely with `extension_cap > max_rounds`, which I did not run.
2. **The wall clock.** B20's own first 3 rounds finishing inside 1800 s. The archive is 17 runs from August to November on other targets.
3. **No false stop.** A registry of 6 or more with half stamped in round 0 or 1. Plausible if bad falsifiers cluster by seat, or on `runner_core.py`.

## Not reached

- Items 7, 7c, 8, 9, 14 and 42; 7b not re-measured.
- The 4 launch forms of `pf:6ab8f103f5d7`, not re-fed to `hooks/material_impact_gate.py`. By reading, they reach a launcher that asks the start rule itself, so I would leave them.
- Carry-on under burst.
- A normalised default-mode comparison.
- A kill -9 carry-on in a tiny project.
- A checkpoint pair from 2 different runs.
- `pf:43fdf233fc53` and `pf:e747a68642d8` by execution.
- The cause of the 8 nondeterministic falsifiers.
- A pytest test for finding 1.

Side effect in my copy: the rehearsal tool writes `bench/zz_rehearsal_target.py` and fingerprints under `bench/fingerprints`.

TRIAGE | Last-round pause cannot be carried on | severity=CRITICAL | escalate=NONE | why=the only reachable stall pause at 4 rounds ended on UnboundLocalError with no report; repaired and run both ways
TRIAGE | Proposal test_cmd refused at start | severity=CRITICAL | escalate=NONE | why=launcher exits 2 in the first seconds on the file the start script points to; 2 accepted settings files delivered
TRIAGE | Wall clock 1800 s ends the run before the pausing round | severity=CRITICAL | escalate=NONE | why=4th round would start in 5 of 17 archived runs; 10800 s in both files; hesitated because the bound is his choice
TRIAGE | Success defined as a pause the archive rarely shows | severity=NON_CRITICAL | escalate=NONE | why=stall clause pauses 4 of 21 archived runs; already among his listed choices so not escalated
TRIAGE | Board hook passes 5 whole-suite forms | severity=NON_CRITICAL | escalate=NONE | why=substitution, xargs and split globs pass _whole_suite; unusual forms, parked on the existing ticket
TRIAGE | No memory ceiling on the orchestrator run | severity=NON_CRITICAL | escalate=NONE | why=runner children are time-bounded and a seat call is not; hesitated over SAFETY, no record ties a run to a freeze
TRIAGE | burst_mode on crashes with stand-in seats | severity=NON_CRITICAL | escalate=NONE | why=OverflowError in plan_phases within 2 s; settings say off and auto answers False
TRIAGE | Stale HIL fields and missing budget_extended after carry-on | severity=NON_CRITICAL | escalate=NONE | why=report cosmetics only; the pause record holds the true values; extension loss untested
TRIAGE | Rehearsal tool round label restarts at 0 | severity=NON_CRITICAL | escalate=NONE | why=makes a no-round leg look different from the whole run; tool artefact, wrapper delivered
TRIAGE | Control calls 8 of 54 falsifiers nondeterministic | severity=NON_CRITICAL | escalate=NONE | why=lowers the control's yield, sets no stamp, cause not established
TRIAGE | Key-file copies in old temp sandboxes | severity=NON_CRITICAL | escalate=NONE | why=14 files named .env outside the repository's protections; names only, he should delete them

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/joint_the_last_review_before_the_board_2026-12-23/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
