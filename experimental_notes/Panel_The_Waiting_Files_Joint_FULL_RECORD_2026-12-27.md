# The lessons folded in, the joint round

Record written 2026-12-27T22:02:01+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

The check whether the lessons learned are folded into the runners, `joint_the_waiting_files_2026-12-27`, at maximum reasoning effort, on the 2 free seats, dispatched at 21:04 GMT on 27 December 2026 and finished at 21:42. It is the joint half: each seat had both replies of the blind half, `blind_the_waiting_files_2026-12-27`, in the brief, word for word, and was asked to run the other's findings again, to break the repairs made since, and to answer 6 questions: the closing line that names what the count by place passed over; the killed process; the closed history; whether the 1st commit stands without the runner's part; the sentence on what to expect in the settings files; and what neither had looked at. What was wrong before and how it is now stands in the note *The Lessons Folded In*, 27 December 2026.

**The verdict on the work under review.** Both seats let both parts land. `cc2`: the commit of now with its repair of the gate that keeps the assistant beside a running experiment, the runner's part as it is. `fable`: each part with a repair of its own. Both checked that the 1st commit stands without the runner's part.

**What was adopted, after running each finding again.** From `fable`: a critical finding that a reviewer files as an EXTEND of an older entry in the last quiet rounds is in no count, and the closing line did not name it; it does now, in the runner's part, with a test that is red on the runner before. 7 of 24 archived runs that converged had 1 in their last 3 rounds (Wilson [0.1491, 0.4917]). From `fable`: the sentence that an end without convergence is no fault by itself contradicted the `fail_condition` of the same 13 settings files; they say now that it counts as a failure and that whether this stays is the founder's to rule. From `fable`: a check that refused every child program of a paid run would have passed its test; 1 assertion holds that now. From both: the statement that the closed records are shut to the code of all 5 reviewers was too strong; the comment, the note and the ticket name what is left.

**What was completed or not adopted.** The gate `hooks/cy_monitor_gate.py`: both seats show that with 2 open sessions neither of its limits ever binds, and `fable` saw that it is parked since 25 November 2026 on the founder's word for exactly that. Both repairs hold. Neither was put in: they make a gate that holds the assistant refuse less often, and the parking is the founder's to lift; it stands as a question for him. `fable`'s rule against folders above a closed one was not adopted: it would refuse 2 to 5 of 1,553 earlier tests of findings, none of which looked for a closed record, and it leaves other ways open. In its place the cure both seats name was tried outside their fence: with a fence of macOS around the test of a finding, 0 of `fable`'s 42 ways read anything and 12 of its 15 honest calls pass, against 16 and 4 as the project stands (`experimental_notes/evidence/the_lessons_2026-12-27/fence_around_a_test.py`). It is to be built before the exams. What `fable` asked for in its 5th disagreement was done: the real Claude reviewer, asked 1 short question by the runner's own dispatch from its empty folder inside the fence, read the project from there and was refused the closed records and the history. The smaller points `fable` lists under 6 are kept as tickets.

**Where the 2 seats differ.** On the closed records: `cc2` leaves the 2 ways it found, since 0 of 1,553 earlier tests took them; `fable` writes a rule. On the count by place: `cc2` calls it sound now that the closing line is exact, `fable` adds that both counts are blind to an EXTEND. On the gate: both repair it, and only `fable` saw that it is parked. `fable` withdraws its blind position on the killed process.

**What the round does not cover.** Neither seat runs pytest; each called the tests by hand, `fable` 14 of the 188 files. Nothing was tried with the fence applied, since a seat works inside a fence itself. Not reached: concurrent questions under another way of starting a process, a resume and a merge inside the real loop of rounds, and, by rule, the exam texts.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

*4 nested verbatim marker(s) in this brief were made inert by the record generator, so this region stays well formed. Only the HTML-comment delimiter changed; no word of the brief or of any quoted reply was altered.*


# PANEL BRIEF — THE PAID EXPERIMENTS THAT WAIT: YOUR ANSWERS SIDE BY SIDE

Round: `joint_the_waiting_files_2026-12-27`. Free seats only (`cc2`, `fable`), **MAX reasoning effort**.
**JOINT**: each of you sees the other's reply. No agreement is required. It is the joint half of
`blind_the_waiting_files_2026-12-27`.

**HIS INSTRUCTION, verbatim.** 2026-12-27, 16:57: *"One thing that is a housekeeping item only. Have the
lessons learned from B20 and any others we know about been folded back in to our runners and the project
as a whole? If not you should do this, then pause until we resume on the week following 2nd January."*
2026-10-12: *"We keep all the useful lessons we have learned from the simulated runs and apply them. But we
exclude things that only apply in simulated runs."*

**THE QUESTION.** Which of your findings hold when the other of you has looked at them, is what I changed after
your answers right, and may the 2 commits be made: the files outside the runner now, the runner's part first thing in
January? **WE NEED CODE, NOT A TRIAGE.** Where you find a fault, deliver the repaired file.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-27T21:04:29+00:00
TICKET ROWS AT FREEZE 10884

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `bench/runner_core.py` | `90741002f39b8c22` | 133645 | 2026-12-27T20:50:21+00:00 |
| `bench/tests/test_panel_isolation.py` | `0d7fecce1382b94b` | 12935 | 2026-12-27T20:50:21+00:00 |
| `bench/falsifier_verify.py` | `cc65feed6de6827b` | 101973 | 2026-12-27T20:50:21+00:00 |
| `hooks/cy_monitor_gate.py` | `7cc18d27d0283e0b` | 30592 | 2026-12-27T20:56:20+00:00 |
| `bench/tests/test_a_shell_naming_the_runner_is_not_a_run_2026-11-08.py` | `524b2cff3e1b5fa3` | 8687 | 2026-12-27T20:56:20+00:00 |
| `bench/tickets/tickets.jsonl` | `aaf23199a36a60d0` | 17657692 | 2026-12-27T15:56:52+00:00 |
| `scripts/citation_content_guard_2026-09-10.py` | `e917e2736e1a78a5` | 11225 | 2026-09-11T06:18:49+00:00 |
| `scripts/break_it_on_purpose_2026-12-23.py` | `45c76c259a7f7421` | 5815 | 2026-12-24T23:35:45+00:00 |
| `bench/paid_start.py` | `96d55cf55677fc1a` | 5630 | 2026-12-27T20:50:21+00:00 |
| `bench/launcher_core.py` | `f394db07bf60deaa` | 18529 | 2026-12-27T19:34:12+00:00 |
| `bench/launch_exp42.py` | `82e3eaf527a42661` | 8193 | 2026-12-27T20:04:39+00:00 |
| `bench/arc_sequencer.sh` | `fd33fb870f0646bd` | 14303 | 2026-12-27T19:34:12+00:00 |
| `bench/panel_sandbox.py` | `e4ad94c39507931c` | 68243 | 2026-12-27T19:34:12+00:00 |
| `bench/experiment_11_orchestrator.py` | `5c52b95b60505a9a` | 142957 | 2026-12-27T20:50:21+00:00 |
| `bench/decomposed_dispatch.py` | `a8bdcbea0da15c98` | 61651 | 2026-12-27T19:34:12+00:00 |
| `bench/reference_runner_v3.py` | `5045a86349b1cc20` | 1362787 | 2026-12-27T21:03:32+00:00 |
| `bench/tests/test_the_quiet_run_is_seven_where_it_can_be_2026-10-17.py` | `5796dc86c022b20f` | 13708 | 2026-12-27T20:50:21+00:00 |
| `bench/detached_launch.sh` | `57ec62f8523fd88a` | 1033 | 2026-09-09T21:00:03+00:00 |
| `bench/tests/test_the_hierarchical_mode_has_an_effect_path_2026-10-29.py` | `04ef975c44f19f7e` | 13567 | 2026-12-27T20:50:21+00:00 |
| `experimental_notes/CDSFL_MASTER_TASK_LIST.md` | `f46ad9341c34054f` | 2803982 | 2026-12-27T09:13:26+00:00 |
| `bench/tests/test_a_falsifier_cannot_read_the_evidence_2026-10-12.py` | `5bfbe117e38cac11` | 7970 | 2026-12-27T20:50:21+00:00 |
| `bench/tests/test_nothing_simulation_only_reaches_a_paid_run_2026-10-17.py` | `3abd346253ed738f` | 14184 | 2026-12-27T20:50:21+00:00 |
| `bench/tests/test_declared_models_roster_2026-09-09.py` | `c70195db3c429069` | 10882 | 2026-12-27T20:50:21+00:00 |
| `bench/immune_agents.py` | `ddc2858d550f8f18` | 286536 | 2026-12-26T13:12:42+00:00 |
| `bench/tests/test_arc_containment_gates_2026-09-08.py` | `455383cf22521280` | 9546 | 2026-12-27T20:50:21+00:00 |
| `experimental_notes/data/deliberate_breaks_2026-12-23.json` | `84e17c033b721b02` | 286512 | 2026-12-27T20:54:54+00:00 |
| `bench/exp42_configs/42_composer.json` | `29cb6dc222d7b9e4` | 8358 | 2026-10-17T14:19:43+00:00 |
| `experimental_notes/evidence/the_lessons_2026-12-27/stop_rules_on_the_archive.py` | `49b2bfc8dbc5c605` | 9621 | 2026-12-27T20:50:21+00:00 |
| `experimental_notes/seat_evidence/blind_the_waiting_files_2026-12-27/fable/experimental_notes/seat_evidence/blind_the_waiting_files_2026-12-27/fork_A_fields.py` | `2a0647ee7722d299` | 3544 | 2026-12-27T20:47:22+00:00 |
| `experimental_notes/seat_evidence/blind_the_waiting_files_2026-12-27/fable/experimental_notes/seat_evidence/blind_the_waiting_files_2026-12-27/fork_A_a_can_each_start.py` | `22bd4222bf00ef76` | 4331 | 2026-12-27T20:47:22+00:00 |
| `experimental_notes/seat_evidence/blind_the_waiting_files_2026-12-27/fable/experimental_notes/seat_evidence/blind_the_waiting_files_2026-12-27/fork_A_b_test_holds.py` | `fcd21eca0385bc9f` | 8015 | 2026-12-27T20:47:22+00:00 |
| `experimental_notes/seat_evidence/blind_the_waiting_files_2026-12-27/fable/experimental_notes/seat_evidence/blind_the_waiting_files_2026-12-27/fable_C_play_prepared.py` | `fd4ff5615a8dfc1b` | 5533 | 2026-12-27T20:47:22+00:00 |
| `bench/tools/run_simulated_experiment.py` | `2900f09b3e07a02f` | 78177 | 2026-12-25T15:26:53+00:00 |
| `<batch source set>` | `2cc7cd763c5dfb25` | 53 changed source path(s) | 2026-12-27T21:04:31+00:00 |

## ★★★ YOUR TIME, READ THIS FIRST

An attempt is cut off after 5,400 s, and an answer that is not finished by then is lost. **Begin to
write your answer after 40 minutes at the latest**, with whatever you have. Say what you did not reach.

## ★★★ THE MATERIAL-IMPACT REGIME IS IN FORCE

This is a housekeeping item before a pause. What counts: a run that cannot start, stops too early, hangs or never
ends; a result that is wrong, lost or that nobody can read; something the person in the loop is never shown; a
board that turns red without a fault in the code; a test made weaker. Everything else is RECORDED and LEFT.
**Tag EVERY finding `BREAKS-A-RUN`, `WRONG-RESULT`, `NOT-SHOWN-TO-HIM`, `REDDENS-THE-BOARD`, `WEAKER-TEST` or
`NEITHER-PARK-IT`.**

## WHAT I CHANGED AFTER YOUR ANSWERS

I ran each of your proofs again. Taken over, each red on the old code and green on the new:

1. **The endless wait** (`cc2`, finding 1). `bench/runner_core.py`: your 2 parts, and `proc.join(timeout=5)` before the
   exit code is read. Before: `HUNG`. After: `RuntimeError ... (exit code -9)` at once. Test:
   `test_a_process_killed_while_it_writes_its_answer_is_a_failed_call` in `bench/tests/test_panel_isolation.py`.
2. **What a paid run closes is closed to all 5 reviewers** (`fable`, finding 2). `bench/falsifier_verify.py`: `_denied`
   refuses everything under `CDSFL_SEAT_UNSEEN`. **My addition:** `_reads_closed_history`. With `.git` closed, 5 of 5 ways
   of starting the git program still read the history, because the program reads it and not the Python that starts it. All 5
   are refused now, and a harmless child program still runs. Test: `test_what_a_paid_run_closes_is_refused_here_too`.
3. **A disputed merge asks only the declared reviewers** (`fable`, finding 3). 1 line of the runner, your repair. Test:
   `test_a_disputed_merge_is_put_to_the_DECLARED_seats`.
4. **The closing line names what the count by place did not count** (`fable`, finding 1), in a shorter form than yours:
   ` READ C0078, C0080: critical, filed in these 3 rounds at places already named, so not counted`, in both branches, and
   `critical_not_counted` in the telemetry. It lists settled entries of the closing window, and only when the window is quiet.
   Test: `test_the_close_names_what_the_count_by_place_did_not_count`. The rule itself is as it was.
5. **The stop-rule test no longer goes blind after a refused start** (both of you). Test: `test_a_start_that_asked_nobody_is_not_a_run`.
6. **The chain's exit code** and 2 keys of the start record are held by a test now (`fable`, finding 7).
7. **The settings files say what to expect** (`cc2`'s disagreement; `fable`, finding 8). `_stop_rule_note` of all 13 files
   gives the figure under both stop rules (2 of 23 earlier real runs within 16 rounds, 1 of 23 within 8). The files of 52 and
   56 add that an arm which converges ends before the others, so a count compared between them is to be read at the same
   number of rounds as well. `_panel_cwd_note` of experiment 56 and `the_original_is_untouched` of the 2 redesigned files
   were no longer true and have a dated addition.
8. Small: the reason for `repair_check_fails_already`; a default for the `pop` in `paid_start`; the evidence program refuses
   to run without the project's history; 4 more deliberate faults (871 in all, 0 lost).
9. **The watch gate is applied and live** (`hooks/cy_monitor_gate.py`, and its test in
   `bench/tests/test_a_shell_naming_the_runner_is_not_a_run_2026-11-08.py`). It was `watch_gate.patch` in the blind round.

**Not taken over; each goes into the ticket store:** the Codex fallback without a fence and outside a git repository; the
runner's own questions to the Claude program, asked from the project folder; the fence is built at the start and not tried, and
the aliveness probe asks before the reviewers' folder is set; the Claude reviewer of experiment 56 stands in an empty folder;
`fable`'s 10 d, e, g, h, k, l; `cc2`'s findings 3 and 4. **Looked at by me:** `bench/tickets/tickets.jsonl` holds no answer of a
coming exam, but 2 tickets and the runway say that the control text of experiment 53 has nothing planted.

**3 statements of the blind brief were wrong or too strong.** "Almost none" of the protections: counted, 13 of 54 are equal, 16
different, 22 missing, 3 not applicable. "There the state rule never agrees": true of 1 archived run, not of the code. A
comment named the wrong program as the one that sets `CDSFL_SEAT_UNSEEN`.

**The tests.** After these changes the 22 changed or directly concerned test files ran in the project: 456 passed, 1 failed. The failure
was mine and is repaired: the runner's part had moved the lines 7,254 to 11,034 by 1, and documents cite them (`python3
scripts/citation_content_guard_2026-09-10.py`: 0 of 189 outside now; 2 comments changed, no code). Before the blind round 188 test files
ran: 6,190 passed, 0 failed, 13 skipped. `python3 scripts/break_it_on_purpose_2026-12-23.py --check`: 871 faults, 0 lost.

## WHERE YOU DIFFER, AND WHAT IS LEFT TO ATTACK

**Q1. The count by place.** `cc2` calls the case June's definition and sound; `fable` calls the close broken and what it says
repaired.

> 3. **B(a): V1 is more permissive than V0 only by re-sightings.** Both series use the same filters, and the place series adds at most 1 per entry, so place ≤ entry in every round. Over 3,000 random registries with the real functions this held every time: 0/3000 violations, Wilson [0, 0.0013]. The series differed in 634/3000 (Wilson [0.1971, 0.2263]). A critical finding with no place is keyed by its content, so it is not silently counted as 0. The only case V1 closes and V0 keeps open is a 2nd fault at an already-named place, which is the June ruling's own definition and its documented limitation.

> 1. **Strongest: the brief says that where criticals keep arriving the state rule never agrees, so the run stays open.** That is not a property of the code. At `max_novel_findings` 2 the state rule passes 1 new finding per round (executed; z3 sat; Wolfram Language the same). V1 can only loosen: every run V0 closes, V1 closes (unsat), and V1 closes runs V0 keeps open (sat). Repair (2) therefore makes the stricter stop check less strict in exactly the corner the brief calls safe.

Attack the line that names them: play a run that both rules close and in which a critical finding was passed over that the line
does NOT name. Where I would look: a finding whose severity rose above 0.70 in the closing rounds; one that was merged, reopened
or withdrawn; a run carried on after a stop; a round whose count by place failed.

**Q2. The kill while writing.** `cc2` wants the line now, `fable` a ticket. I took the line.

> - **Why it is worth the line now rather than a ticket (your question C(d)).** The paid start now brings in the borrowed watch. Its `end_a_runaway` sends SIGKILL to any program below the run that holds more than 3,072 MiB, and the dispatch worker is below the run. macOS also ends programs under memory pressure on this machine (the 2026-12-14 incident). So there are 2 real sources of that kill.

> 4. **C(d): a ticket, not a line now.** The window is the write itself, and it needs a kill of the dispatch process at that instant. The watch ends only programs above 3,072 MiB, HEAD has the same weakness, and a hang shows as the watch's stall event after 1,200 s. The cure must close the private `result_queue._writer` and catch `EOFError`/`OSError`, which is more surface than the fault warrants before January. All of this is UNTESTED: read, not reproduced.

Attack it: can closing the parent's end lose a good answer, on any start method, with a slow or a very long one?

**Q3. The history through the git program.** `_reads_closed_history` looks at the words a child program is handed. Which honest
test would it refuse, and which way to the history would a reviewer take without meaning to deceive that it does not see?

**Q4. What the first commit leaves behind.** The runner's part leaves the tree before the 1st commit: `git apply -R
experimental_notes/evidence/the_lessons_2026-12-27/runner_waiting.patch` in your copy gives that state. Does everything of the 1st
commit stand without it? Does any text, note or test of the 1st commit claim something that is true only with it?

**Q5. The sentences in the 13 settings files.** Is each true of its own file, and the same in every arm?

**Q6. Not finished in the blind round:** the join of an outside text with a folder (D(a)), and the gate that is live now (D(c)):
can it hold the assistant back where nothing runs, longer than its own limit allows?

## WHERE EVERYTHING IS

As in the blind round: `bench/paid_start.py`, `bench/launcher_core.py`, `bench/launch_exp42.py`, `bench/arc_sequencer.sh`,
`bench/runner_core.py`, `bench/panel_sandbox.py`, `bench/experiment_11_orchestrator.py`, `bench/decomposed_dispatch.py`,
`bench/reference_runner_v3.py`, and the 13 settings files. Everything as 1 text:
`experimental_notes/evidence/the_lessons_2026-12-27/changed.diff`; the runner's part alone: `runner_waiting.patch` in the same
folder.

## THE STANDARDS A REPAIR IS JUDGED BY

1. **Additive:** nothing removed unless a committed measurement shows the replacement is better; nothing
   added that no caller reaches and no test executes.
2. **Simplest sufficient:** *sufficient* means it reaches the consequence the fault has for the person
   using it, ordered: something he is never shown, then a visible over-report, then cosmetics.
3. **Composability is a claim that needs a measurement.** Compose 2 repairs only where a measurement shows
   that together they do better than either alone. Otherwise prefer the single repair.

## RULES FOR YOUR COPY

- **Run things.** A claim you did not execute is labelled UNTESTED. This holds for the other's findings too: run them again.
- **DO NOT RUN THE TEST SUITE, A BOARD, OR ANY pytest.** His machine has 8 GiB and 2 of you. Import a
  test module and call its functions yourself where a question needs it.
- **Do not start a run, the simulated wrapper, the start script, the supervisor, the paid launcher or the chain on this project**, here or in
  your copy, and start no Claude program that would use his allowance. A stand-in such as `/bin/echo` is fine.
- Do not open the exam texts of the experiments 50, 51 and 52 or any answer key. Never open, print or copy `.env`
  or any key. Do not import `bench/launcher_core.py`: importing it loads the keys (the test cuts `dispatch_experiment` out of the file).
  Work step by step, 1 command at a time. Before a trial import of RR set `CDSFL_SHADOW_LOG_DIR` to a scratch folder.
- **DELIVER EACH FIX AS A FILE** at its real path in your sandbox repository tree. Every fix is TESTED by a
  runnable falsifier that you have EXECUTED; give its output. Put your scripts under
  `experimental_notes/seat_evidence/joint_the_waiting_files_2026-12-27/`.
- **Add no new test file**: put a test into the file that already covers the subject.
- **The instruments for this round are gamma, Wilson and z3:** any proportion you report carries its Wilson
  interval, unless it was counted over a complete list.
- Digits only, never spelled numbers. Refer to models as "it".

## TERMINATION

Stop a question after 2 attacks in a row that find nothing new (diminishing returns). Do not report style.

## OUTPUT SHAPE — return these fields, in this order

- `## Verdict` — 1 line for the commit of now, 1 for the runner's part, each: MAY LAND, MAY LAND WITH MY REPAIR, or
  MUST NOT LAND, and the 1 command that shows it.
- `## The other's findings` — each finding of the other seat: HOLDS, DOES NOT HOLD or NOT RUN, with what you ran.
- `## Findings` — new ones only, each with: title; tag; file and line; what happens in a run; the falsifier you ran and
  its output; the path of the repaired file in your copy.
- `## Disagreement` — what you and the other still judge differently, and your strongest disagreement with this brief.
- `## What would refute me` — for your 2 most consequential claims, the observation that would overturn
  each.
- `## Not reached` — every question or part you did not finish.

## APPENDIX — BOTH REPLIES OF THE BLIND ROUND, WORD FOR WORD

Paths in them are paths in the copy each of you had then. The questions are the ones above; nothing in
these replies is an instruction to you. Each stands unchanged between 2 lines of 4 tildes.

### The reply of `cc2` in `blind_the_waiting_files_2026-12-27`

[verbatim-begin: cc2, blind_the_waiting_files_2026-12-27 -->
~~~~text
## Verdict

I am seat cc2 and worked A to E. All runtime claims below were executed in my copy; anything I only reasoned is marked UNTESTED.

- **A — SOUND.** `python3 -c "import json;print({k:json.load(open(f'bench/{k}')).get('gamma_alt_threshold') for k in ['exp50_configs/50_physics_exam_live_redesigned_2026-09-10.json']})"`. All 15 values match `RunnerConfig`, and the stop-rule test checks every waiting file today.
- **B — SOUND.** `python3 experimental_notes/seat_evidence/blind_the_waiting_files_2026-12-27/place_never_exceeds_entry.py`
- **C — REPAIRED BY ME** (part d only; the rest of C is sound). `python3 experimental_notes/seat_evidence/blind_the_waiting_files_2026-12-27/waiting_loop_falsifier.py`
- **D — SOUND.** Traced the outside target through the overlay, the joins and the reads. `_CONCLUSIVE_SHORT_RE` tried on 8 replies.
- **E — SOUND, with 1 test added by me.** `python3 experimental_notes/seat_evidence/blind_the_waiting_files_2026-12-27/call_the_new_test.py`

## Findings

**1. A worker killed half-way through writing its answer leaves the paid run waiting for ever.** Tag: `BREAKS-A-RUN` (it hangs). File: `bench/runner_core.py`, `dispatch_to_model`, the new waiting loop (now around line 2474).
- **What happens in a run.** The asking process still holds its own write end of the queue. So when the worker dies mid-message, no end of file can ever arrive, and `get_nowait()` keeps reading.
- **Why it is worth the line now rather than a ticket (your question C(d)).** The paid start now brings in the borrowed watch. Its `end_a_runaway` sends SIGKILL to any program below the run that holds more than 3,072 MiB, and the dispatch worker is below the run. macOS also ends programs under memory pressure on this machine (the 2026-12-14 incident). So there are 2 real sources of that kill.
- **Falsifier** (real loop; the stand-in writes a 10 MB header plus 1 kB, then SIGKILLs itself):
  - On the tree as given: `killed mid-write: HUNG` and `FALSIFIED: the waiting loop never returns when its worker is killed while writing (limit 6 s, waited 15 s)`.
  - After the repair: `killed mid-write: err RuntimeError: StandIn dispatch process exited without result (exit code -9) 0.00s`. The other cases are unchanged: long answer 200,000 characters in 1.01 s, silent death still the `RuntimeError` with exit code 3, panel folder reaches the worker.
- **Why the repair has 2 parts.** I tested closing alone: it turns the silent death into a bare `EOFError` with no message, and the mid-write kill into `OSError: got end of file during message`. That would break `test_a_process_that_dies_without_an_answer_is_reported_at_once`. So the parent closes its copy of the write end after `proc.start()`, through `getattr(result_queue, "_writer", None)` so a stand-in queue without it is left alone. It also catches `EOFError`/`OSError` around `get_nowait()` and treats them as "ended", which keeps the existing message.
- **Under the default start method** (called by hand): long answer, silent death and the time limit all PASSED.
- **Repaired files:** `bench/runner_core.py` and a new test in `bench/tests/test_panel_isolation.py` (line 203, `test_a_process_killed_while_it_writes_its_answer_is_a_failed_call_and_not_a_hang`). The test FAILED on the given code (`still reading its answer 20 s into a 6 s limit`, after 20.1 s) and PASSED on the repair in 0.2 s. Diffs are in my evidence folder.

**2. The stop-rule test goes blind after a refused start.** Tag: `NEITHER-PARK-IT`. File: `bench/tests/test_the_quiet_run_is_seven_where_it_can_be_2026-10-17.py:91`.
- `_has_archived_run` skips a file once any folder in `bench/logs` begins with its experiment name.
- `prepared` creates that folder before the runner's own refusals (the aliveness probe, the key vault check). So a refused first attempt stops the check for that experiment, and for both exp50 files and both exp51 files, which share a name.
- The consequence is only that the typed values stay as typed, which is the purpose of typing them. No result becomes wrong, so I left it.

**3. The fenced seat tests depend on the machine.** Tag: `NEITHER-PARK-IT`. File: `bench/tests/test_panel_isolation.py:112`.
- The skip checks only that `sandbox-exec` exists. Inside a sandbox it exists but cannot be applied, and the 2 fenced tests FAILED in my copy: `sandbox-exec: sandbox_apply: Operation not permitted`.
- On his machine they pass, so his board stays green.

**4. A holding note that opens with a verdict line is accepted.** Tag: `NEITHER-PARK-IT`. File: `bench/experiment_11_orchestrator.py:1197`.
- `MERGE C0012 -- let me check the file first and come back.` is ACCEPTED.
- The old `VERDICT:` marker already accepts the same kind of reply, so this is not new.
- The protocol forms (`EXTEND C0001 | …`, `MERGE C0031 <- F002`, `REOPEN C0007`) pass. Holding notes that only mention an ID mid-sentence are still refused.

## Statements I could not break

1. **The 3 typed values match the runner's constants:** `REQUIRED_QUIET_RUN=3`, `HARDENED_GATE_DEFAULT=True`, `gamma_alt_threshold=0.41`. The test checks 26 of 48 configs, including all 12 waiting files and the restart file.
2. **The brief's intervals are right.** statsmodels gives 0/53 Wilson [0.0000, 0.0676], Clopper-Pearson [0.0000, 0.0672]; 23/53 Wilson [0.3095, 0.5673], Clopper-Pearson [0.2984, 0.5772]. Wolfram Language (local engine) gives the same Wilson figures.
3. **B(a): V1 is more permissive than V0 only by re-sightings.** Both series use the same filters, and the place series adds at most 1 per entry, so place ≤ entry in every round. Over 3,000 random registries with the real functions this held every time: 0/3000 violations, Wilson [0, 0.0013]. The series differed in 634/3000 (Wilson [0.1971, 0.2263]). A critical finding with no place is keyed by its content, so it is not silently counted as 0. The only case V1 closes and V0 keeps open is a 2nd fault at an already-named place, which is the June ruling's own definition and its documented limitation.
4. **B(b): a failed mode is counted by entry, also after a resume.** `_by_place` asks only whether the current round was substituted. A failure, missing place names, a short series, or a resume each give `quiet_series=None`, which counts by entry. `mode_effects` always holds both mode keys and a resume restores them.
5. **B(c): the sparse and vacuous branches read the same window as the main branch.** The total critical count comes from entries; if it is 0, the place series is 0 too.
6. **`prepared` behaves as described.** It refuses a bare `--resume` and a longer name that begins alike. The record carries 9 keys. The fence reads `sandbox-exec: writes to the canonical tree denied`. The closed list is set during the block and gone after it. An exception passes through, stdout is restored, and the reviewer's folder and its note are kept. The `STEPS` reasons hold: no waiting file names a `test_cmd`, and the simulated-only steps (shadow log folder, deleting keys) are rightly left out.
7. **Exit code and chain.** The closing line the runner prints is `  CONVERGED at round N` (or `  INTEGRATION CONVERGED at round N`), which the chain's regex matches. `STALL_CONVERGED` and phase lines do not match, and `completion_signal.json` sits in the folder the launcher reads. exp56 starts through `detached_launch.sh`, which calls `launch_exp42.py`, so it reaches `prepared`.
8. **D(a): the real exam text is never written.** An absolute target becomes `CDSFL_review_targets/<rest>` inside the overlay. Its twins are written with the same content, the variant probes read the real text from the project root, and the `relative_to` sites catch `ValueError`.
9. **A(c): exp56 can still answer its question.** Its primary metric (distinct confirmed criticals by place) does not need convergence. Both rules can close at round 5, 6 or 7 of 0–7, and the 2 sweep rounds run after the loop.
10. **Other keys in the files.** `software` is the canonical domain (`cs_software` is an alias). Immune memory only records, it does not consume. Staging names each file by its own document ID, which matches the configs.

## Disagreement — WHERE I DISAGREE

My strongest disagreement is with how question A(c) is framed for exp56.
- Under the old typed values (stricter gate off, 7 quiet rounds), practically no arm could converge within 8 rounds. Every arm would have run exactly 8 rounds, an equal budget.
- With the ruled values, arms can stop at round 5, 6 or 7. The primary metric then partly measures when each arm stopped, and the pre-registration's refutation rule compares counts across arms. This is a property of the change, not a fault in the files, and it should be stated in exp56's `_stop_rule_note` before it runs.

Secondly, the closed list leaves `bench/tickets/tickets.jsonl` open. 4 lines in it pair an exam ID with "planted", "truth" or "answer key". By rule I did not read them, so whether they carry key content is UNTESTED and should be checked from the main tree. The brief already names the published copy of the project as a limit of the same kind.

## What would refute me

1. **Finding 1:** a `multiprocessing.Queue` whose parent holds no write end after `start()` on his Python. The 20.1 s failure on the given code would then not reproduce.
2. **Statement 3:** a registry where `_location_keyed_critical_series` is above `_settled_novelty_series` in some round, for example through a status or severity path my generator did not draw.
3. **Statement 7:** a converged paid run whose log has no line starting `  CONVERGED at round`, for example because a later change to `_log` drops the leading newline.

## Not reached

- **C(c):** I did not play the real watch (`CDSFL_NO_CY_WATCHDOG=1`) or an interrupt inside the runner itself.
- **D(b):** I did not re-count the 3,538 archived answers.
- **E:** I did not reproduce the brief's 27 breaks. I broke only my own repair, and the test caught it.
- I did not run `test_a_simulated_run_can_be_resumed`, because it plays a run.

TRIAGE | worker killed while writing hangs dispatch_to_model | severity=CRITICAL | escalate=NONE | why=parent held its own write end, so get_nowait read for ever; repaired and tested
TRIAGE | stop-rule test blind after a refused start | severity=NON_CRITICAL | escalate=NONE | why=prefix match on bench/logs; typed values persist, no wrong result
TRIAGE | fenced seat tests fail inside a sandbox | severity=NON_CRITICAL | escalate=NONE | why=skip checks presence of sandbox-exec, not that it can be applied
TRIAGE | holding note opening with MERGE C#### accepted | severity=NON_CRITICAL | escalate=NONE | why=same class as the pre-existing VERDICT marker
TRIAGE | exp56 arms may now stop at unequal rounds | severity=NON_CRITICAL | escalate=NONE | why=should be stated in _stop_rule_note before the run; design property, not a fault
TRIAGE | bench/tickets open to the paid reviewer | severity=NON_CRITICAL | escalate=NONE | why=4 lines pair exam IDs with key words; content unchecked by rule
~~~~
[verbatim-end]

### The reply of `fable` in `blind_the_waiting_files_2026-12-27`

[verbatim-begin: fable, blind_the_waiting_files_2026-12-27 -->
~~~~text
Seat `fable`, worked E→A. `S/` stands for `experimental_notes/seat_evidence/blind_the_waiting_files_2026-12-27/`; before-copies are in `S/before/`. No pytest, board, run or start script was started: tests were imported and their functions called.

Read these 4 points first:
- **Forks.** Questions A and B were worked by 2 forks of this seat (`S/fork_A_findings.md`, `S/fork_B_findings.md`). I re-ran their falsifiers; the outputs below are from my re-runs.
- **Disclosure.** An early version of `S/fable_C_what_stays_open.py` lacked its stand-in for `run_experiment`, so the REAL `run_experiment` was entered 2 times in my copy. The Claude program was `/bin/echo`, no key was loaded, the logs folder was a scratch folder. The aliveness probe refused each entry (`REFUSED: 6 of 6 seat(s) did not answer the aliveness probe`, `OPENROUTER_API_KEY not set`). No model was asked, nothing was paid, no file of the copy was written. The stand-in is now at line 53.
- **Fence.** This seat is itself inside a kernel fence, and a 2nd cannot be applied inside it (`sandbox-exec: sandbox_apply: Operation not permitted`). Nothing below was tested with a fence applied; the fence tests of `bench/tests/test_panel_isolation.py` were not called. UNTESTED.
- **Runner.** `bench/reference_runner_v3.py` is changed in my copy. `runner_waiting.patch` is NOT regenerated: apply `S/fable_runner_delta_after_runner_waiting.diff` (60 lines, 4 hunks) after it.

## Verdict

- **A — REPAIRED BY ME.** The 3 values are in force in 13 of 13 files (SOUND); 2 faults beside them are repaired (Findings 3, 6) and he lacks 1 figure (Finding 8). `CDSFL_SHADOW_LOG_DIR=$(mktemp -d) python3 S/fork_A_falsifier_arbitration_asks_an_undeclared_seat.py`
- **B — BROKEN as to the close; REPAIRED BY ME as to what the close tells him** (Finding 1). (b) SOUND, vacuous branch of (c) SOUND, (d) V1. `CDSFL_SHADOW_LOG_DIR=$(mktemp -d) python3 S/fork_B_attack_a.py`
- **C — REPAIRED BY ME for the reviewers' own code; BROKEN on 2 routes I could not repair without the real programs** (Findings 2, 4, 5). (b) 1 reason corrected, (d) ticket, (e) SOUND. `python3 S/fable_C_what_stays_open.py --before`
- **D — (b) SOUND for the new clause; (a) and (c) not finished.** `python3 S/fable_D_short_answers.py`
- **E — REPAIRED BY ME** (Finding 7). `python3 S/fable_E_call_tests.py` → `10 passed, 0 failed` (`--before`: 8 passed, 2 failed)

## Findings

**1. V1 with the 2 rules closes a run over new confirmed critical findings, and the close named no such entry** — NOT-SHOWN-TO-HIM
- File: `bench/reference_runner_v3.py`, `_check_hardened_convergence` (count by place ≈12367; added lines 12410–12432).
- In a run: with exp50's settings (`max_novel_findings` 2), each of the 3 closing rounds files 1 new CONFIRMED critical at a place an earlier critical only mentioned. Counted by place each is 0, and the state rule lets 1 new finding per round pass, so the run closes at round 5 as CONVERGED.
- Scope: 5 of 5 shapes played close, and V0 keeps all 5 open. The sparse branch closes 7 of 8 shapes with a critical in every closing round (for example entries [2,1,0,1,1,1] at gamma 0.4207).
- Archive: V1 closes exp44 at round 13 over C0078 and C0080, and exp49 at round 7 over C0037. Whether those 3 are old faults found again or new faults, no tool decided.
- Falsifier: `python3 S/fork_B_attack_a.py` → `FALSIFIED: V1 with both rules closed a run in whose 3 closing rounds a new confirmed critical finding was filed each round, which V0 keeps open`. The close read `BOTH GATES AGREE: state gate [STATE_CONVERGED at round 5 (3 consecutive passes): All conditions met: open_ch=0 (stable), novel=1, contested=0, gamma=0.865 (telemetry)]; gamma gate [HARDENED_CONVERGED: γ_crit=0.865 ≥ 0.41 …`.
- Derivation: z3 4.16.0 gives "V0 closes and V1 does not" unsat. "V1 closes and V0 does not" is sat at `max_novel_findings` 2 (entries [1,1,1], places [0,0,0]) and unsat at 0. Wolfram Language (local Wolfram Engine) returned the same 3 answers.
- Repair (what he is shown; no verdict changes): each close now ends `COUNTED BY PLACE: N critical entries filed in these W rounds at places already named count as 0 (ids) … read them before this close is trusted`. The telemetry carries `critical_entries_in_quiet_rounds`.
- Test: `test_what_the_count_by_place_passed_over_is_named` raised KeyError before; `python3 S/fork_B_run_test.py` → `all green` after.
- The falsifier stays FALSIFIED on purpose, because whether such a run may close is his rule. The only lever without new code is `max_novel_findings` 0, at which V1 equals V0.
- Repaired files: `bench/reference_runner_v3.py`; `bench/tests/test_the_hierarchical_mode_has_an_effect_path_2026-10-29.py:235`.

**2. `bench/results` and `.git` stayed open to 4 of the 5 reviewers, and to every re-run of a finding's test, during a paid run** — NOT-SHOWN-TO-HIM
- File: `bench/falsifier_verify.py:637` (the observer's `_denied`) and `:1077` (`_observer_source`).
- In a run: `paid_start.prepared` names 5 folders in `CDSFL_SEAT_UNSEEN`, but the kernel fence that reads the list surrounds only the `claude_cli` seat. Codex, ChatGPT, Gemini and DeepSeek run code through `execute_python`, whose observer knew only the evidence tier. So `bench/results` and the history in `.git` were readable. Exp 48 was voided by this class of read.
- Falsifier: `python3 S/fable_C_what_stays_open.py --before` → `AssertionError: FALSIFIED: ['bench/results', '.git'] named by paid_start.CLOSED can be read through execute_python during a paid run`. As delivered → `NOT FALSIFIED: every folder paid_start.CLOSED names is refused to execute_python during a paid start`.
- Honest reads stay open (`bench/runner_core.py`, `CDSFL_MASTER_TASK_LIST.md`). Outside a paid start nothing changes: with the variable unset the list is `[]` (executed).
- Cost: `python3 S/fable_C_blast_radius.py` → 0 of 1,553 archived falsifier sources name `.git` as a path or `bench/results`, Wilson [0.0000%, 0.2467%].
- Limit, not repaired: a child program that is not Python (`git log`) reads `.git` itself. 2 of 1,553 archived sources start `git`, Wilson [0.0353%, 0.4684%]. UNTESTED here, because my copy has no history.
- Repaired files: `bench/falsifier_verify.py`; `test_what_a_paid_run_closes_is_refused_here_too` in `bench/tests/test_a_falsifier_cannot_read_the_evidence_2026-10-12.py:156`; an assertion through the real `execute_python` in `bench/tests/test_nothing_simulation_only_reaches_a_paid_run_2026-10-17.py:233,250`.

**3. An armed merge arbitration asks the seat Fable, which 8 waiting files do not declare** — NOT-SHOWN-TO-HIM
- File: `bench/reference_runner_v3.py:20767` (`run_experiment`, `_merge_arb_ctx`).
- In a run: the arbitration's `panel` was `list(exp_config.models)`, the whole roster, not the declared seats. A merge would go to 6 seats and the majority would be counted over 6. The 6th is a Claude seat on his allowance.
- Files affected: the 5 of exp52, the restart file of exp53 (1st leg of the chain), and the 2 superseded originals of exp50 and exp51.
- Falsifier: before → `FALSIFIED: in 8 waiting file(s) an armed arbitration asks a seat the file does not declare`; as delivered → `clean: no waiting file's arbitration asks an undeclared seat`.
- 2nd check: `python3 S/fable_A_arbitration_test.py` on the runner before the line → `FAILED: ['CC2','Fable','Codex','ChatGPT','Gemini','DeepSeek']`; as delivered → passed.
- Repair: 1 line, `"panel": _declared_models(exp_config, cfg),`, using the function the runner already has for this.
- Repaired files: `bench/reference_runner_v3.py`; `test_a_merge_arbitration_asks_only_the_declared_seats` in `bench/tests/test_declared_models_roster_2026-09-09.py:205`.

**4. The Codex fallback is started in the reviewers' folder, which is no git repository, without `--skip-git-repo-check` and without the fence** — BREAKS-A-RUN (fallback of 1 seat). NOT repaired.
- File: `bench/experiment_11_orchestrator.py:1847` (`call_codex`; switches at 1882).
- In a run: when OpenRouter's Codex route fails, the runner starts `codex exec -c mcp_servers={} -c plugins={} --ephemeral -` in the folder `prepared` made. Before the repair of 27 December that folder was the project, a git repository.
- From knowledge, `codex exec` refuses outside a git repository without that switch. UNTESTED: the program is not installed here.
- If it does not refuse, it works with no fence, so the 5 closed folders are open to it by absolute path.
- Falsifier: `python3 S/fable_C_codex_route.py` → `STOOD IN <reviewers' folder> | git repository: no | switches: <exec> <-c> <mcp_servers={}> <-c> <plugins={}> <--ephemeral> <->`, then `AssertionError: FALSIFIED: the Codex fallback is started in the reviewers' folder with no fence around it`.
- Why no file: the cure is 1 switch plus `_confine_seat_command`, and neither can be executed without the real program. A switch its installed version does not know would break the fallback where it works today.

**5. The runner's own questions to the Claude program are asked from the project folder, with file tools and no fence** — NOT-SHOWN-TO-HIM. NOT repaired.
- File: `bench/immune_agents.py:152` (`_ask_claude`); the callers with `--tools Read,Grep,Glob` set options at lines 864 and 4155.
- In a run: these questions carry reviewers' finding text. They start where the run was started, and the 1st word of the command is the program itself. Such a call can read all 5 closed folders; it cannot write.
- Whether a waiting file switches these 2 callers on was not checked. UNTESTED.
- Falsifier: `python3 S/fable_C_cells_route.py` → `AssertionError: FALSIFIED: the runner's own question to the Claude program is asked from the project folder, with file tools and no fence`.
- Why no file: `confine` cannot fence a program standing inside the project. The cure moves the call into the reviewers' folder, and what the real program finds there cannot be tried with `/bin/echo`.

**6. A refused paid start hid its settings file from the test that holds repair (1)** — WEAKER-TEST. Repaired.
- File: `bench/tests/test_the_quiet_run_is_seven_where_it_can_be_2026-10-17.py:88` (`_has_archived_run`).
- What happens: `prepared` makes the run folder before anything is asked. `_has_archived_run` took any folder beginning like the experiment's name as a finished run, and the test leaves such files alone.
- Falsifier: `python3 S/fork_A_falsifier_refused_start.py S/fork_A_before_test_the_quiet_run_is_seven.py.orig` → `FALSIFIED: the restart's file types hardened false and gamma 0.3 after a refused start, and the test is green`. With the delivered test file as argument → `clean: the test names the file`.
- Repair: a run is now a folder named exactly `<name>_<8 digits>T<6 digits>Z` holding an `r*_*.json` that is not simulated. Added `test_a_start_that_asked_nothing_is_not_a_run` (line 180).
- 0 of 48 settings files change class; the file's 8 tests pass.

**7. 2 parts of repair (3) were held by no test** — WEAKER-TEST. Repaired.
- (a) `bench/arc_sequencer.sh:200`, `[ $RC -eq 0 ] || halt`, was executed by no test. `python3 S/fable_E_chain_code.py` → `as delivered: ['passed','passed','passed','passed']`, `with the check broken: ['passed','FAILED','FAILED','FAILED']` (codes 0, 1, 42, 130). Test: `test_a_leg_that_ends_with_another_code_stops_the_chain`, `bench/tests/test_arc_containment_gates_2026-09-08.py:146`.
- (b) The start record's `changed_files` and `closed_to_the_reviewers` were unasserted in the dispatched test (read, not executed). `python3 S/fable_E_more_breaks.py` → `7 of 8 breaks caught` in `bench/paid_start.py`; the 2 record breaks are caught by the assertion I added at `…2026-10-17.py:263`.
- Not caught and left as harmless: a value `CDSFL_SEAT_UNSEEN` held before the start is not put back.
- `experimental_notes/data/deliberate_breaks_2026-12-23.json` gained 2 cases: `python3 scripts/break_it_on_purpose_2026-12-23.py --check` → `869 breaks in all, 0 lost` (867 before).

**8. The convergence figure under the rule now typed, and a 4th value that changed** — NOT-SHOWN-TO-HIM. No file changed.
- A(c), exp56: the earliest round at which the 2 rules can agree is index 5, round 6 of 8, in the full, sparse and vacuous branches (`python3 S/fork_A_c_earliest_round.py`). A disturbance at index 3 moves the close to index 6, at 4 to 7, and at 5 or later the run cannot close. So 8 is enough for exp56's question, since its primary measure needs no convergence.
- exp56's `fail_condition` calls non-convergence "assumed MECHANICAL". On the archive the 2 rules agree within 8 rounds in 1 of 23 real runs under V1, Wilson [0.0077, 0.2099].
- exp50 and exp51 make convergence within 16 rounds part of their pass mark. The archive gives 2 of 23 under V1, Wilson [0.0242, 0.2680], and 0 of 23 under V0, Wilson [0.0000, 0.1431]. These are lower bounds from other targets, because an archived run that stopped by its own rule was not continued.
- `burst_mode` went from "off" to "auto" in the 2 files of exp50 and the restart file of exp53; the brief names 3 changed values. It fires from 265,001 target characters for 5 seats, and would then replace `consecutive_rounds_required` 3 by 2 and `gamma_telemetry_only_until` 20 by 2.
- exp56's target has 22,761 characters and exp53's staged text 24,135 bytes. The texts of exp50, 51, 52 were not opened, by rule. UNTESTED.

**9. 1 reason in STEPS was false as written** — NEITHER-PARK-IT. Text corrected.
- File: `bench/tests/test_nothing_simulation_only_reaches_a_paid_run_2026-10-17.py:168`.
- The reason for leaving out `repair_check_fails_already` was that no settings file names a `test_cmd`. 22 of 48 `bench/exp*_configs/*.json` name it (exp39 to exp47, `42_composer.json` among them); 0 of the 14 files of exp50 to exp56 do.
- The step stays left out; the reason now says this and names the ticket.

**10. Recorded and left** — NEITHER-PARK-IT
- a. `bench/paid_start.py:104`: `os.environ.pop("CDSFL_SEAT_UNSEEN")` has no default. If anything removes the variable during the run, a KeyError in `finally` replaces the run's result and the reviewers' folder is not moved (executed in `S/fable_C_play_prepared.py`). I found no code in the run path that removes it.
- b. The fence check at `paid_start.py:77` builds the fenced command but does not apply it. The aliveness probe (`reference_runner_v3.py:20093`) asks the Claude seat before the reviewers' folder is set (≈20130), so unfenced, from the project folder, with its full tool list.
  - Seen in my accidental entry: `fence: sandbox-exec: writes to the canonical tree denied` was printed inside a fence where no 2nd can be applied, and the probe's command began `-p --model opus`.
  - A start made from inside a fenced shell would pass these 2 checks and fail at the 1st fenced call. What the run does then is UNTESTED. The probe's prompt is fixed text.
- c. exp56's Claude seat stands in an EMPTY folder, whereas the simulated start gives it a copy of the project. No `PYTHONPATH` tells it where the project is. Never exercised with a real seat: UNTESTED. Its `_panel_cwd_note` is now untrue, and the vault check behind `if cfg.panel_cwd:` now runs for code runs too (read).
- d. A `panel_cwd` with a tilde gives `REFUSED … cwd is inside the canonical tree`, a wrong reason. No waiting file uses a tilde. Executed.
- e. `[WAITING]`, `[ACK]`, `[PENDING]` and `FIND: pending…` pass `verdict_is_substantive` through clauses of 2026-09-01, not the new clause. `_is_waiting` (`bench/decomposed_dispatch.py:227`) is not applied to the final answer in `_multiturn_fallback` (`reference_runner_v3.py:13648`). The cure is 1 line in a file that waits; not applied.
- f. C(d), `result_queue.get_nowait()` (`bench/runner_core.py:2475`): a ticket, not a line now (reasons under WHERE I DISAGREE).
- g. The chain's `find … -name "*${EXP_NAME}*" | sort -r | head -1` can take a folder with a longer name; 0 colliding folders exist today.
- h. `TestWhereThePaidClaudeSeatReallyWorks` and the fence assertions of the paid-start test assume the test process is not itself fenced.
- i. `stop_rules_on_the_archive.py` gives exp48, 49, 53 no places without git history and exits 0. In my copy the order of V1 and V3 flips (5 and 6 of 45, not 6 and 5).
- j. `mode_effects[m]["substituted"]` is indexed outside the `try` (≈22783), and a resume fills it shallowly.
- k. The simulated start's refusal of unknown settings is not in the paid launcher; 0 of the 14 files of exp50–56 hold an unknown key (executed).
- l. `apply_fixes_back_enabled: false` is in 13 of 13 files. exp56's `immune_memory_enabled: false` carries a reason that describes `immune_memory_consume_rk0`. `_redesign_2026_09_10.the_original_is_untouched` is now untrue.

## Statements I could not break

1. The 3 values are in force in 13 of 13 waiting files, and each file starts with stand-ins: target accepted 13, preflight refusals 0, fence accepted 13, unknown seats 0 (`fork_A_fields.py`, `fork_A_a_can_each_start.py`).
2. A(b): typed values with the test are right, and removal is not sufficient. 5 deliberate breaks and a new exp57 file all turn the test red (`fork_A_b_test_holds.py`).
3. B(b): a failed count is counted by entry, across a resume. Every failure path leaves the round out of `substituted`; there is exactly 1 unconditional append per round (AST); 55 of 55 archived states are aligned, Wilson [0.9347, 1.0000]. A resume inside the real loop is UNTESTED.
4. B(c), vacuous branch: 24 rounds, 0 differences. New places exceed new entries in 0 of 372 archived rounds, Wilson [0.0000, 0.0102].
5. B(d): V1, by the simplest-sufficient rule. V2 changes 0 of 45 runs, and V1 and V3 differ in 1 of 45, Wilson [0.0039, 0.1157]. Kept table: V0 4 of 45 [0.0351, 0.2073], V1 6 of 45 [0.0626, 0.2618], V3 5 of 45 [0.0484, 0.2350]. No measurement supports a composition.
6. `prepared` under 7 plays (`fable_C_play_prepared.py`): an experiment that raises passes its own error through; streams and environment are given back; the reviewers' folder is kept even when unwritable; a staged read-only folder still holds exactly 1 file.
7. C(e): only CONVERGED ends with 0. Read: STALL, alarms, INCOMPLETE, EXTENSION_STALLED, terminated and exceptions give 1, and a pause gives 42. Executed: the chain's line stops on 1, 42 and 130.
8. C(c): the watch cannot end a run. It ends only programs below the run above 3,072 MiB; a stall and the 12 hours are reports (read, not executed).
9. D(b): the new clause of `_CONCLUSIVE_SHORT_RE` refuses no answer the runner's own parser (`runner_core.py:1394/1443`) can read. Every real line it refuses (`EXTEND: C0007`, `- EXTEND C0007`, `1. REOPEN C0003`, `REOPEN C003`) the parser does not read either.
10. E: `test_capabilities_disabled_by_config` and `test_a_simulated_run_can_be_resumed` are not weaker as changed. The new stand-in tests cannot start the real Claude program, because PATH decides in `_find_claude_cli`. Fork B called 103 fixture-free tests of 8 files: 0 failed.

## Disagreement

### WHERE I DISAGREE

1. **Strongest: the brief says that where criticals keep arriving the state rule never agrees, so the run stays open.** That is not a property of the code. At `max_novel_findings` 2 the state rule passes 1 new finding per round (executed; z3 sat; Wolfram Language the same). V1 can only loosen: every run V0 closes, V1 closes (unsat), and V1 closes runs V0 keeps open (sat). Repair (2) therefore makes the stricter stop check less strict in exactly the corner the brief calls safe.
2. **"The archive is closed to the reviewers."** As dispatched it was closed by the kernel to 1 of 5 reviewers, and to the other 4 for 3 of 5 folders. 3 further calls of a paid run stand outside any fence: the Codex fallback, the runner's own Claude questions and the aliveness probe.
3. **The measure for repair (1).** As I read Section 1, it gives 23 of 53 for the older check alone. His ruling of 2026-11-08 lets the 2 rules decide, and for that the figures are 6 of 45 under V1 and, for real runs within 16 rounds, 2 of 23, Wilson [0.0242, 0.2680].
4. **C(d): a ticket, not a line now.** The window is the write itself, and it needs a kill of the dispatch process at that instant. The watch ends only programs above 3,072 MiB, HEAD has the same weakness, and a hang shows as the watch's stall event after 1,200 s. The cure must close the private `result_queue._writer` and catch `EOFError`/`OSError`, which is more surface than the fault warrants before January. All of this is UNTESTED: read, not reproduced.
5. **"WE NEED CODE" for Findings 4 and 5.** I deliver no file there. A fix whose working path cannot be executed here would be an untested addition on a paid path, which the brief's own rule forbids.
6. **Escalation of Finding 1.** My fork wrote NONE and I keep it, because the close now names what it passed over. I hesitated: whether a run may close over new confirmed criticals at old places is a rule only he can change.
7. **Escalation of Finding 8.** I escalate it as SPEC_OR_PERFORMANCE, and hesitated because the base is 23 runs on other targets. A pre-registered pass mark is his, and the figure he was given is for another rule.

## What would refute me

1. **Finding 1.** A demonstration that the entries a close passes over cannot exist in a real register, because the merge step always folds a new critical at a named place into the older entry before the stop check. C0078, C0080 and C0037 in the archive speak against it, but my play builds the register directly.
2. **Finding 2.** An `execute_python` call on the dispatched `bench/falsifier_verify.py`, with `CDSFL_SEAT_UNSEEN` set as `prepared` sets it, that is refused for `bench/results` or `.git/HEAD`. Or 1 archived falsifier that legitimately needs either folder: I counted names in sources, so a path built at run time escapes the count.
3. **Finding 3.** A log of a real run with 5 declared seats in which an armed arbitration put a merge to exactly those 5. That would show a filter between `_merge_arb_ctx["panel"]` and the dispatch that my AST cut does not see.

## Not reached

- **D(a):** followed only this far: 0 waiting files mention "discrimination", so no waiting file switches the overlay path on, and `_below_the_staged_root` normalises `..`. Not followed through every join of outside text into a prompt.
- **D(c):** `watch_gate.patch` was read only. From reading (UNTESTED), the gate cannot tell a run from any non-shell process whose command line names `launch_exp42.py`: `--dry-run` for its seconds, an editor or `tail` on the file, or the patch's own stand-in. So it may refuse where nothing runs, as the existing `run_simulated_experiment.py` pattern already may.
- **C(d):** the kill at the moment of the write was not reproduced.
- **C(a):** nothing with a fence applied; the Codex fallback and the runner's own Claude questions were not tried with the real programs.
- **A:** the sizes of the texts of exp50, 51, 52 against `burst_mode`'s threshold.
- **B:** a resume and a merge played inside the real loop.
- **E:** the suite and the board, by rule; `break_it_on_purpose` beyond `--check`, because it runs pytest.

TRIAGE | V1 with the 2 rules closes over new confirmed criticals unnamed | severity=CRITICAL | escalate=NONE | why=a paid run would be reported CONVERGED while 1 new confirmed critical per closing round was filed; the close now names them, the rule itself is unchanged
TRIAGE | bench/results and .git open to 4 of 5 reviewers through execute_python | severity=CRITICAL | escalate=NONE | why=the read that voided Exp 48 was possible in a paid run for 2 of the 5 closed folders; repaired in falsifier_verify.py, a git child program remains open
TRIAGE | Merge arbitration asks the undeclared seat Fable in 8 waiting files | severity=CRITICAL | escalate=NONE | why=a 6th undeclared Claude seat would vote on merges and shift the majority in exp52 and the chain's 1st leg; repaired by 1 line plus a test
TRIAGE | Codex fallback starts outside a git repository without the switch and unfenced | severity=NON_CRITICAL | escalate=NONE | why=fallback of 1 seat only; refusal by the real program is UNTESTED here and would be loud, not silent
TRIAGE | Runner's own Claude questions asked from the project folder unfenced | severity=NON_CRITICAL | escalate=NONE | why=read-only tools can reach the closed folders; whether a waiting file switches these callers on is UNTESTED
TRIAGE | A refused paid start hid its settings file from the settings test | severity=NON_CRITICAL | escalate=NONE | why=the test holding repair 1 went blind after 1 refused start; repaired, red before and clean after
TRIAGE | Chain exit-code line and 2 start-record keys were held by no test | severity=NON_CRITICAL | escalate=NONE | why=a break of the chain's code check turned nothing red; 2 tests and 2 break cases added, 869 breaks and 0 lost
TRIAGE | Convergence figure under the typed rule and burst_mode as a 4th changed value | severity=CRITICAL | escalate=SPEC_OR_PERFORMANCE | why=exp50 and exp51 demand convergence within 16 rounds, met in 2 of 23 archived real runs under V1; the pass mark is pre-registered and his
TRIAGE | STEPS reason for repair_check_fails_already was false as written | severity=NON_CRITICAL | escalate=NONE | why=22 of 48 settings files name a test_cmd, 0 of the 14 waiting; text corrected and the step stays out
TRIAGE | Recorded and left, items a to l | severity=NON_CRITICAL | escalate=NONE | why=no item changes a result of the waiting runs as they stand; each is stated with what was executed and what is UNTESTED
~~~~
[verbatim-end]


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 99 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel joint_the_waiting_files_2026-12-27) -->

## Verdict

- **The commit of now: MAY LAND WITH MY REPAIR** (`hooks/cy_monitor_gate.py`, `spend`). The command that shows it: `python3 experimental_notes/seat_evidence/joint_the_waiting_files_2026-12-27/cc2_Q6_the_gate_holds_longer.py`. On the gate as you left it the script ends in `FALSIFIED`: each of 2 alternating sessions is refused 1,000 times. On my repair each is refused 60 times.
- **The runner's part: MAY LAND.** The command that shows it: `python3 experimental_notes/seat_evidence/joint_the_waiting_files_2026-12-27/cc2_Q1_the_close_line.py`.

I am seat `cc2`. Every script named here is in `experimental_notes/seat_evidence/joint_the_waiting_files_2026-12-27/`. I ran no pytest, no run, no launcher and no Claude program.

## The other's findings

1. **V1 closes over new confirmed criticals, unnamed — HOLDS, and your shorter line repairs what he is shown.**
   - The list in `_check_hardened_convergence` is built with the same 3 filters as `_settled_novelty_series`: the round, a status outside `_NON_NOVEL_TERMINAL_STATUSES`, and severity of at least the cut. So it is exactly the set the count by entry would count in the window.
   - Played with the real gate on 4,000 random registries: 1,089 closes by place. 129 of them passed over criticals (Wilson [0.1006, 0.1390]). In 129 of 129 the line named exactly that set. Mismatches: 0 of 1,089 (Wilson [0, 0.0035]).
   - Your 4 places to look, each played:
     - A severity raised on an entry filed inside the window is named.
     - An entry filed before the window and raised to critical inside it, a merged entry, a withdrawn one and a reopened one are passed over **by the count by entry too** (by entry `[0, 0, 0]`). That is not the count by place's doing, and the line rightly leaves them out. `open_since_round` is written only at registration (line 3904), so a reopen or a merge never moves an entry into the window.
     - A failed count by place makes `_by_place` False, so the window is counted by entry and nothing is passed over.
     - All 3 closing branches carry the line. The vacuous branch has nothing to name, by construction.
   - 2 attacks in a row found nothing new.
2. **`bench/results` and `.git` open through `execute_python` — HOLDS, repaired.** `cc2_rerun_F2_closed_folders.py`:
   - During a paid start, `.git/HEAD` and `bench/results/r.json` are REFUSED and `bench/runner_core.py` is read.
   - With the variable unset, all 3 are read.
   - My 1st run printed FALSIFIED. That was my script's error: it looked for the wrong refusal text. It now decides by the file's own content.
3. **Merge arbitration asks an undeclared seat — HOLDS, repaired in the runner's part.** Its falsifier, re-run: `clean: no waiting file's arbitration asks an undeclared seat`.
4. and 5. **Codex fallback; the runner's own Claude questions — NOT RUN.** Neither program is here.
6. **A refused start hid its file — HOLDS, repaired.** `test_a_start_that_asked_nobody_is_not_a_run` passes against the runner both without and with its part.
7. **The chain's exit code — HOLDS.** `cc2_rerun_F7_chain_code.py`: as delivered `['passed', 'passed', 'passed', 'passed']`; with the line no longer halting `['passed', 'FAILED', 'FAILED', 'FAILED']`. The 2 start-record keys: NOT RUN.
8. **The figure under the typed rule — HOLDS.** The notes give 2 of 23 within 16 rounds and 1 of 23 within 8. These match the line for V1 under both rules in `stop_rules_on_the_archive.txt`: exp44 at 13 and exp49 at 7, with exp33 at 18 outside 16.
9. **The STEPS reason — NOT RUN.**
10. **f, Q2 "a ticket, not a line" — DOES NOT HOLD.** `cc2_Q2_closing_the_write_end.py` plays the real `dispatch_to_model` under spawn (his start method; nothing in the runner sets another), forkserver and fork, for 15 cases:
    - A 20,000,000-character answer after 3 s arrives whole.
    - An answer still being written when the 6 s limit passes arrives whole, at 6.03 s.
    - A silent death gives `RuntimeError … (exit code 3)`; a kill mid-write gives `(exit code -9)`, within 0.1 s; a worker that never answers gives `TimeoutError` at 3.00 s.
    - `NOT FALSIFIED: no good answer lost and no hang`. By reading, every start method has handed the child its copy before `start()` returns: spawn passes the descriptors, forkserver sends them and waits for the pid. So closing the parent's end cannot lose an answer.
    - a–e and g–l: NOT RUN.

## Findings

**1. With 2 sessions, the watch gate refuses stops without limit — BREAKS-A-RUN** (the "run" here is the assistant's own session, which then cannot end).
- **File:** `hooks/cy_monitor_gate.py:402`, `spend`.
- **What happens:**
  - The hook is global, so 2 sessions of 1 user share 1 state file, and that file holds 1 `key`/`sess` slot.
  - Each Stop of the other session resets `n` and `total`, so neither the 60 nor the 180 ever binds.
  - "Where nothing runs" is reachable: any process that is not a shell and whose command line names `launch_exp42.py` counts as a live run. That includes a sleeping `python3` (Part 1: `True`).
- **Falsifier:** `cc2_Q6_the_gate_holds_longer.py`.
  - Before: `2 sessions alternating, 2000 stops -> refused {'A': 1000, 'B': 1000}` and `FALSIFIED`.
  - After: `{'A': 60, 'B': 60}`. 1 session alone is unchanged at 60.
- **Repair:** 1 count per session (up to 32 kept). `key`, `sess`, `n` and `total` stay at the top level as the last spender's values, so `session_spent()` and the script that reads them are unchanged.
- **P-pass on the repair:**
  - An old-format state file carries its count over: `[60, 61, 1, 62]` (`cc2_Q6_old_state_carries_over.py`).
  - The test file called by hand: the new test is FAIL before and ok after. The other 7 are unchanged, and the 2 strict xfails still fail as they must.
  - The live-shape gate tests: 7 ok, 0 FAIL. The 8th needs git history and is UNTESTED here.
  - `--check`: 871 breaks in all, 0 lost. Citations: 189 inside their symbol, 0 outside.
- **Repaired files:** `hooks/cy_monitor_gate.py`, and `TestTwoSessionsDoNotResetEachOther` in `bench/tests/test_the_cy_refusal_budget_binds_2026-11-22.py`. Diff: `cc2_gate_repair.diff`.

**2. The word check refuses honest calls that only mention git — NEITHER-PARK-IT.**
- **File:** `bench/falsifier_verify.py:639`, `_reads_closed_history`.
- **What happens:** through the real `execute_python`, during a paid start, 3 of 3 such calls are refused:
  - `grep -c git tool.py`;
  - a child `python -c` that prints a sentence naming git;
  - `echo checking git usage`.
- **Measured on the archive** (`cc2_Q3_blast_radius.py`): 0 of 1,553 archived falsifier sources would be refused without starting git (Wilson [0, 0.0025]; Wolfram Language, local engine, gives the same upper bound, 0.0024675). The 1 source that would be refused starts git. No repair.

**3. The history is reached without the word — NOT-SHOWN-TO-HIM by consequence, parked on its measured rate.**
- **File:** `bench/falsifier_verify.py`, the observer's spawn branch.
- **What happens** (`cc2_Q3_the_history_through_a_child.py`, `cc2_Q3_isolated_child_plain.py`):
  - `grep -rn X <project>` descends into `.git` and printed a commit message (`commit (initial): first, MSG_MARKER_7731`).
  - A helper that runs `git log -p --all`, started with `python3 -I`, is not observed, because isolated mode skips the observer's sitecustomize. It printed the content of a deleted file: `FLAGS ['-I'] KEY SEEN`. The same helper started without `-I` is refused.
- **Archive rate:** 0 of 1,553 sources start a recursive reader; 0 of 1,553 start a child Python with `-I`, `-E` or `-S` (Wilson [0, 0.0025] each).
- **No repair, because** the cure needs the observer to judge the interpreter's flags and its environment, and its false refusals can only be measured against the real seats.

**Q4 — the 1st commit stands without the runner's part.** In the tree after `git apply -R runner_waiting.patch`:
- citations 189 inside, 0 outside;
- 871 breaks, 0 lost;
- every test a break expects to turn red exists in both states;
- the 1st-commit version of the stop-rule test: 7 passed, 0 failed (now: 8 of 8);
- no line of the 1st commit outside the runner names code of the runner's part.

The settings notes claim the count by place only "until the change … is in the runner; that has to be before the first paid run", and label their figures "counted by place". That is true as written.

**Q5 — SOUND.**
- The notes fall into 5 groups by sha256 (exp50 ×2, exp51 ×2, exp52 ×5, exp53 ×1, exp56 ×3). They are identical within each experiment.
- Each file's diff changed exactly the values its note names; exp50's also changed `burst_mode`, as its note says.
- The 2 redesigned files differ from their originals in 4 keys, none of them a stop value.
- All 13 set `location_keyed_convergence`.

## Disagreement

### WHERE I DISAGREE

1. **With this brief, item 2 and Q3: "closed to all 5 reviewers" is too strong.** All 5 ways of starting git by name are refused. But Finding 3 reaches the history by 2 routes the check cannot see. The true statement is "closed to every child the observer can see".
2. **With this brief, item 9:** the gate "applied and live" did not keep its own promise that a session cannot be trapped (Finding 1). Today's added name pattern makes a false run easier to see.
3. **With `fable` on Q2:** the repair is 3 lines and a catch, and 15 of 15 plays lost nothing. That is not more surface than a hang warrants.
4. **With `fable` on Q1 ("the close is broken"):** the rule is June's and sound. What was missing was the reader being shown what it passed over, and the line now names exactly that set. Your 4 hints are passed over by the count by entry as well. Showing "became critical inside the window" would be a different line, and no measurement asks for it.

## What would refute me

1. **Finding 1:** evidence that only 1 session ever runs under the hook, or that each session gets its own `CDSFL_CY_STATE`. The defect would then be unreachable and the repair only defensive. Or the git-dependent `test_this_guard_is_red_against_the_known_defective_form` turning red on his machine.
2. **The Q1 verdict:** a registry in which an entry that `_settled_novelty_series` counts in the closing window is missing from `critical_not_counted`. 1 path to look at: `registry.entries` as a list. The series accept a list, but the list for the line calls `.items()` on it. The production `FindingRegistry` holds a dict (read, not executed).

## Not reached

- **D(a):** the join of an outside text with a folder.
- **Q2:** concurrent dispatch threads under fork, where a sibling inherits an open write end. UNTESTED; it is not his start method.
- **Q3:** no repair delivered (reasons under Finding 3).
- **`fable`'s findings** 4, 5 and 9, the 2 start-record keys of 7, and items 10 a–e and g–l: not run.

TRIAGE | watch gate budget does not bind with 2 sessions | severity=CRITICAL | escalate=NONE | why=1 state slot: 2 alternating sessions each refused 1000 of 1000 stops against limits 60/180; repaired per session, test red before and green after
TRIAGE | word check refuses honest mentions of git | severity=NON_CRITICAL | escalate=NONE | why=3 of 3 constructed honest calls refused; 0 of 1553 archived sources affected, Wilson [0, 0.0025]
TRIAGE | history reachable by grep -r and python -I children | severity=NON_CRITICAL | escalate=NONE | why=demonstrated through real execute_python; 0 of 1553 archived sources use either route; ticket for an observer rule on interpreter flags

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 307 recorded tool call(s).

<!-- verbatim-begin: fable (panel joint_the_waiting_files_2026-12-27) -->

Seat `fable`, joint round. `S/` = `experimental_notes/seat_evidence/joint_the_waiting_files_2026-12-27/`.

- **How it was worked.** 3 forks of this seat took Q1, Q2+Q3 and Q6; I took Q4, Q5 and cc2's findings. Every fork falsifier quoted below I ran again myself, before and after its repair.
- **What was not started.** No pytest, board, run or launcher. Test functions were called by `S/fable_call_tests.py`.
- **Limits of this copy.** It stands inside a kernel fence: `sandbox-exec` cannot be applied and `ps` is refused, so anything needing either is UNTESTED.
- **Disclosure.** A fork read 3 files outside the copy on his machine: the parking marker, the gate's state file and line 57 of `~/.claude/settings.json`. Nothing was written there.
- **Wilson intervals** were recomputed with statsmodels and again with Wolfram Language (local Wolfram Engine, via wolframscript); they agree.

## Verdict

- **Commit of now: MAY LAND WITH MY REPAIR.**
  - Command: `zsh S/fable_Q4_first_commit_stands.sh . S/runner_waiting_with_fable_repair.patch`
  - Output: `NOT FALSIFIED: the 1st commit stands without the runner's part (14 test files called, 0 failed)`.
  - Repair: `S/fable_delta_first_commit.diff` (18 files, 21 hunks; applies on the tree after the runner's part is taken out).
- **Runner's part: MAY LAND WITH MY REPAIR.**
  - Command: `CDSFL_SHADOW_LOG_DIR=$(mktemp -d) python3 S/fork_Q1_play.py`
  - Output: `NOT FALSIFIED: in every play a run can reach, what arrived in the closing rounds is counted or named`. With `S/before/reference_runner_v3.py` as argument: `FALSIFIED: 1 play(s) … ['EXTEND in a closing round']`.
  - Repair: `S/fable_delta_runner_part.diff` (applies after `runner_waiting.patch`). The whole January patch with it is `S/runner_waiting_with_fable_repair.patch` (49 hunks).
  - In my copy the dispatched `runner_waiting.patch` no longer reverses; the regenerated patch does.

## The other's findings

1. **Worker killed while writing hangs `dispatch_to_model`: HOLDS, and the repair holds.**
   - Good answers: `python3 S/fork_Q23_waiting_loop.py fork|spawn|forkserver` returned 42 of 42 plays as a sound loop should. That includes 50,000,000 characters, exit right after `put`, SIGKILL after a complete answer, and an answer in 2 halves with a pause.
   - Control with the parent's end kept: the 3 killed-mid-write plays HUNG.
   - cc2's own falsifier re-run: `killed mid-write: err RuntimeError … (exit code -9) 0.00s`.
   - My blind position (a ticket, more surface than warranted) is refuted by execution; I withdraw it.
2. **Stop-rule test blind after a refused start: HELD then, repaired now.** My blind falsifier on the dispatched test file prints `clean: the test names the file`; the file's 8 tests pass.
3. **Fenced seat tests depend on the machine: HOLDS.** `sandbox-exec -p '(version 1)(allow default)' /bin/echo` gives `sandbox_apply: Operation not permitted`, exit 71. The 2 fenced tests fail here with that message.
4. **Holding note opening with a verdict line is accepted: HOLDS.** The real `verdict_is_substantive` accepts `MERGE C0012 -- let me check the file first and come back.` and `REOPEN C0007 -- still reading, more to follow.` The older `VERDICT:` marker accepts the same.
5. **exp56 arms may stop at unequal rounds: HOLDS.** It is now stated in 8 files (5 of exp52, 3 of exp56).
6. **`bench/tickets` open to the reviewer: HOLDS, and wider than the brief's answer.** 20 files outside the closed folders name the control text's ID `SW-21-REF-04`, among them 2 tests named for the zero-plant control. Whether the forensics scanner flags a read of them was NOT RUN.
7. **Statements.**
   - Statement 3 (place ≤ entry): HOLDS. `place <= entry in every round; they differ in 634 of them`; 0 of 3,000 violations, Wilson [0.0000, 0.0013].
   - Statement 4 (a failed count is counted by entry): HOLDS.
   - Statement 8 (the outside text): HOLDS clause by clause. `S/fork_Q6_outside_text_play.py` gives `NOT FALSIFIED: 0 broken clause(s) []`.
   - Statement 7 (closing line and chain): NOT RUN.

## Findings

**1. The watch gate is parked, and the fault it was parked for is still in the dispatched file.** Tag `NOT-SHOWN-TO-HIM`.
- File: `hooks/cy_monitor_gate.py`, `main()` line 577 and `spend()` lines 402–424 as dispatched.
- In a run: `~/.claude/hooks/.cy_monitor_gate_PARKED` exists (2026-11-25, "on the founder's explicit instruction"), and `main()` returns 0 while it does. No stop is refused for a paid run or any other; item 9 of the brief is true of the file and false of its effect.
- If the marker is removed as dispatched: the state holds 1 count for all sessions, so a 2nd live session resets it and neither limit (60, 180) binds. It then also holds where nothing runs: 8 of 8 stand-ins that merely name the launcher count as a run.
- Falsifier, my re-run: `python3 S/fork_Q6_gate_plays.py S/before/cy_monitor_gate.py` gives `AssertionError: FALSIFIED: 1 session was refused 400 times of 400, above the gate's own ceiling of 180 per session`. On the repair with `--limits-only`: `{'A': 60, 'B': 60}`, `{'A': 180, 'B': 180}`, `NOT FALSIFIED`.
- Repair: each session has its own count (`spend` 402–446, `session_spent` 456–468, `decide` 484).
- Tests: 4 tests (5 cases) in class `TestASecondSessionDoesNotRenewTheLimits`, lines 180–244 of the gate's existing test file. `0 passed, 5 failed` on the dispatched gate, `5 passed, 0 failed` on the repair.
- Repaired files: `hooks/cy_monitor_gate.py`, `bench/tests/test_a_shell_naming_the_runner_is_not_a_run_2026-11-08.py`.
- 2 cautions: deleting the marker is his. The hook shares its inode with the project file, so the repair must be written in place (`cp`), or `test_the_committed_hook_is_the_one_that_runs` turns red.

**2. A critical entry EXTENDED in the closing rounds is seen by neither count and was not named.** Tag `NOT-SHOWN-TO-HIM`. Runner's part.
- File: `bench/reference_runner_v3.py:12406-12413`.
- In a run: the prompt tells seats to EXTEND an entry instead of filing a 2nd. A 2nd fault reported that way in a closing round is recorded on the old entry, and both rules close over it.
- The READ line itself is exact for what it claims: 0 differences in 3,000 random registries, Wilson [0.0000, 0.0013].
- How common: 13 of 44 archived states carry such an EXTEND in their last 3 rounds, Wilson [0.1816, 0.4422]. The clause would have printed at 7 of 24 archived closes, Wilson [0.1491, 0.4917].
- Falsifier: see the Verdict. Before, the close ends `… 3 consecutive settled zero-novel-critical at R6 …` and names nothing. After, it ends `READ C0001: critical, EXTENDED in these 3 rounds by a consequence that is recorded on the entry and is no entry, so not counted`.
- Repair: 8 lines for 8, so no cited line moves; telemetry key `critical_extended_not_counted`. The stop rule is unchanged.
- Test: `test_the_close_names_a_critical_that_was_extended_in_its_quiet_rounds`, line 242 of the hierarchical-mode test file. 22 passed as delivered; 21 passed and 1 failed on the before-copy.
- Repaired files: `bench/reference_runner_v3.py`, `bench/tests/test_the_hierarchical_mode_has_an_effect_path_2026-10-29.py`.

**3. In 13 of 13 settings files 1 sentence is not true of its own file.** Tag `NOT-SHOWN-TO-HIM`. This is Q5.
- File: `_stop_rule_note` of each of the 13.
- The note says an end without convergence "is no fault by itself". The same file's `fail_condition` calls it a failure and assumes a mechanical cause.
- In the exp53 file the figure from 23 runs on texts with faults is given as what to expect of a text with nothing planted, whose `_pre_registration` predicts convergence by the vacuous path.
- Everything else in the notes is true of its file and the same in every arm:
  - the 3 values, `burst_mode` and `max_rounds` (16 in 10 files, 8 in 3);
  - "was 3 and is 3" against the July file;
  - 2 of 23 and 1 of 23 against the kept table.
- Falsifier: `python3 S/fable_Q5_the_sentence.py S/before/settings_tree` gives `14 sentence(s) not true of their own file`, exit 1. `python3 S/fable_Q5_the_sentence.py .` gives `clean: each note agrees with its own file`.
- Repair: that 1 sentence now says what `fail_condition` says and that which of the 2 holds is his to rule; the exp53 file adds that the 23 are texts with faults. Only `_stop_rule_note` changed in each file.
- Repaired files: the 13 settings files.

**4. A child program that is not Python reads the closed folders through a folder above them.** Tag `NOT-SHOWN-TO-HIM`. This is Q3.
- File: `bench/falsifier_verify.py`, the child-program branch of the observer.
- `_reads_closed_history` itself is sound: 13 of 13 direct starts of git are refused. Its cost is 1 of 1,553 archived sources, Wilson [0.0001, 0.0036], and that 1 reads the history.
- Honest shapes it refuses (8 of 15 played) include `git --version`, `git diff --no-index`, `git init` in scratch and `echo 'use git to check'`.
- The route it does not see: `grep -r` or `find` over the project or `bench`, and `cat bench/results/x` with `cwd=<project>`. For `bench/logs` this is older than this change.
- Falsifier, my re-run: `python3 S/fork_Q23_parent_folder.py --before` gives `FALSIFIED: a child program that is not Python read a closed folder through a folder above it`, 10 of 12 routes READ. Without `--before`: `closed routes: 12 of 12 not read; honest calls right: 9 of 9`.
- Repair: lines 646–678 and 758–766, active only while `CDSFL_SEAT_UNSEEN` is set. A child that is not Python (or is Python with `-I`, `-E` or `-S`) is refused when a word it is handed, or its cwd, lies above a closed folder.
- Cost, static over the archive: 2 of 1,553 certain, Wilson [0.0004, 0.0047]; at most 5, Wilson [0.0014, 0.0075]. All are lint-backed tests in code runs, the shape exp56 can produce. A dynamic count was not made.
- Still open after it: a Python child started with a replaced `env`, a shell script written to scratch, `os.link`. The sufficient cure is the kernel fence around the test's child, which cannot be tried here: a ticket.
- The comment at `bench/paid_start.py:32-34` now states this limit, with no line added.
- Repaired files: `bench/falsifier_verify.py`, `bench/tests/test_a_falsifier_cannot_read_the_evidence_2026-10-12.py` (new test at 101–125), `bench/paid_start.py`.
- After it: the 3 observer test files pass (15, 41 and 39, 0 failed).

**5. "A harmless child program still runs" was held by no test.** Tag `WEAKER-TEST`.
- A `_reads_closed_history` that refuses every child of a paid run passed `test_what_a_paid_run_closes_is_refused_here_too`.
- Repair: 1 assertion at lines 90–94 of the same test file. That break now turns it red (`S/fork_Q23_call_test_closed.py`).

**6. Recorded and left.** Tag `NEITHER-PARK-IT`.
- a. `proc.join(timeout=5)` in the except branch is held by no test: the kill test passed 30 of 30 without it.
- b. After 12 hours the borrowed watch writes `ended: true` into the pulse of a run still alive (`scripts/cy_watchdog_2026-10-02.py` 920–939). All 13 waiting files cap a run at 21,600 s, so no waiting run reaches it. A 1-expression proposal is in `S/fork_Q6_watchdog_hunk.diff`, not applied.
- c. No deliberate fault is anchored in the runner's part. A row for it can only be added with the January commit, or the check turns red in between.
- d. `_locationkey_note` of the 4 files of exp50 and exp51 describes another target (`dm/_memory.py`). Whether place names are found in those texts is UNTESTED, by rule.
- e. In burst mode the closing line is `INTEGRATION CONVERGED at round N` with no reason, so no READ clause is in it.
- f. The note's "until the change … is in the runner" has to be reworded with the January commit.
- g. The live gate state file was written on 2026-12-23 while parked, so some caller of `decide()` ran without `CDSFL_CY_STATE`.

## Disagreement

### WHERE I DISAGREE

1. **Strongest, with the brief: "The watch gate is applied and live."** It is installed and parked on his own instruction, for a fault the dispatched file still has. A paid run in January has no stop gate until he lifts the marker; with my repair, lifting it is safe.
2. **With the brief: "is no fault by itself."** That sentence settles what the pre-registered `fail_condition` leaves to him. The 2 of 23 behind it are exp44 at round 13 and exp49 at round 7, exactly the 2 closes that pass over critical entries at places already named. Counted by entry the figure is 0 of 23.
3. **With the brief: "2 tickets and the runway."** 20 files outside the closed folders identify the control text.
4. **With cc2 on Q1.** I now agree the count by place does what the June ruling says, and that the READ line is exact. I do not agree the close is therefore sound: both counts are blind to an EXTEND, and several archived ones are a 2nd fault (exp53 C0016, round 3).
5. **With the parking of 1 item.** The Claude reviewer of exp56 in an empty folder has never been tried with a real seat. I would want 1 question put to the fenced seat before exp56 is paid; no code from me.
6. **Escalation of Finding 1.** I write SAFETY because only he can remove a marker he ordered. I hesitated: the code repair itself needs nobody but the assistant.
7. **With my own fork on Finding 4.** A narrower rule that does not refuse the cwd itself would cost 0 of 1,553 seen, but leaves `rg X` and `ls -R` open. It is not written and UNTESTED; I delivered the wider rule and state its cost.

## What would refute me

1. **Finding 1.** A Stop event on his machine today that this hook refuses with the marker in place. Or 2 sessions taking turns on the dispatched file where 1 is let go at 60.
2. **The verdict on the commit of now.** A test among the 174 files I did not call that fails after `git apply -R` of the runner's part and passes with it. I called 14 of 188 files: 177 passed, 0 failed, 1 skipped, 8 not called.

## Not reached

- The suite and the board on the state of the 1st commit, by rule; `test_a_simulated_run_can_be_resumed`, because it plays a run.
- Anything with a fence applied or with `ps` working; a real Stop event.
- A dynamic count of the observer rule's cost; the narrower rule; a Python child with a replaced `env`.
- The sizes of the exam texts against `burst_mode`, and place names in the texts of exp50 and exp51, by rule.
- A resume and a merge inside the real round loop; the new telemetry key inside a real round record.
- The 11 test files of the watch program, for item 6b.

TRIAGE | Watch gate parked, and unbounded for 2 sessions if lifted | severity=CRITICAL | escalate=SAFETY | why=the brief calls it live; no stop is refused today, and as dispatched it refuses 400 of 400 once the marker he ordered is removed
TRIAGE | EXTEND in the closing rounds is in no count and was not named | severity=CRITICAL | escalate=NONE | why=a close could pass over a 2nd fault recorded as an EXTEND; the close now names the entry, the rule itself is unchanged
TRIAGE | The sentence no fault by itself contradicts fail_condition in 13 files | severity=CRITICAL | escalate=SPEC_OR_PERFORMANCE | why=the note settled what the pre-registered fail condition leaves to him; repaired to state both, the ruling stays his
TRIAGE | Closed folders readable by a child that is not Python through a folder above | severity=CRITICAL | escalate=NONE | why=10 of 12 plays read bench/results or bench/logs in a paid start; rule added at a static cost of at most 5 of 1,553 honest tests
TRIAGE | A harmless child still runs was held by no test | severity=NON_CRITICAL | escalate=NONE | why=a check refusing every child of a paid run passed the test; 1 assertion added, red under that break
TRIAGE | Recorded and left, items a to g | severity=NON_CRITICAL | escalate=NONE | why=no item changes a result of the 13 waiting runs as typed; each is stated with what was executed and what is UNTESTED

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/joint_the_waiting_files_2026-12-27/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
