# The lessons folded in, the blind round

Record written 2026-12-27T22:02:01+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

The check whether the lessons learned are folded into the runners, `blind_the_waiting_files_2026-12-27`, at maximum reasoning effort, on the 2 free seats, dispatched at 20:10 GMT on 27 December 2026 and finished at 20:46. It is the blind half: each seat worked alone. The brief asked 5 questions: the stop values in the settings files of the experiments that have not run yet; the count of quiet rounds by place in the stricter stop check; the start of a paid run; the smaller repairs beside it; and whether each changed test is as strict as it was. What was wrong before and how it is now stands in the note *The Lessons Folded In*, 27 December 2026.

**The verdict on the work under review.** `cc2` calls 4 of the 5 parts sound and repaired a fault in the 5th, the start of a paid run. `fable` calls the stop values right in 13 of 13 files and repaired 2 faults beside them; it calls the count by place broken in what the closing line tells the reader, and repaired that; it repaired the start of a paid run for the code that reviewers write, and left 2 side routes open; it repaired 2 tests.

**What was adopted, after running each finding again.** From `cc2`: a reviewer's process that is killed while it writes its answer left the run waiting for ever. From `fable`: during a paid run 2 of the 5 closed places, `bench/results` and the project's history, stayed open to the code of 4 of the 5 reviewers; a disputed merge would have been put to a 6th reviewer that 8 of the settings files do not name; both stop rules together can end a run although a new critical finding arrived at a place already named, and the closing line did not say so; no test looked at the exit code by which the chain of experiments stops; 3 statements in settings files and in a test were no longer true. From both: the test that holds the settings files to the rulings went blind once a start had been refused. From `cc2`'s disagreement: arms that are compared with one another can now end at different rounds, which their settings files say now.

**What was completed or not adopted.** The closed history could still be read through the git program, in 5 of 5 ways that were tried; all 5 are refused now. The closing line names the findings in a shorter form than `fable`'s, and only where the quiet rounds are complete. Not adopted, and kept as tickets: the backup route of the Codex and the ChatGPT reviewer, which would start without a fence in a folder that is no git repository; the harness's own questions to the Claude program, which are asked from the project folder with reading tools; the fence, which is built at the start and not tried; and the smaller points `fable` lists under 10. `fable` delivered no repair for the first 2, because neither can be tried without the real programs.

**Where the 2 seats differ.** On the count by place: `cc2` calls the case above the definition of June 2026 and its known limit, `fable` calls the close broken. The rule stays, and the closing line names what it did not count. On the killed process: `cc2` wants the repair now, `fable` a ticket, because the moment is short and nothing in the archive shows it. It was repaired, since `cc2` had shown it by running it.

**What the round does not cover.** Neither seat runs pytest; each called the tests by hand. Nothing was tried with the fence applied, because a seat works inside a fence itself and a 2nd cannot be put into it. `fable` did not finish the question how a text from outside the project is joined with a folder, nor the change of the gate that watches a running experiment; both went into the joint round.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# PANEL BRIEF — DO THE PAID EXPERIMENTS THAT WAIT FOLLOW THE LESSONS?

Round: `blind_the_waiting_files_2026-12-27`. Free seats only (`cc2`, `fable`), **MAX reasoning
effort**. **BLIND**: answer alone. 1 joint round follows.

**HIS INSTRUCTION, verbatim.** 2026-12-27, 16:57: *"One thing that is a housekeeping item only. Have the
lessons learned from B20 and any others we know about been folded back in to our runners and the project
as a whole? If not you should do this, then pause until we resume on the week following 2nd January."*
2026-10-12: *"We keep all the useful lessons we have learned from the simulated runs and apply them. But we
exclude things that only apply in simulated runs."*
2026-12-23: *"Finally make sure any fixes you produce on your own are also checked with the panel."*

**THE QUESTION.** The answer to his question was no in 3 places: the settings files of the experiments that wait,
the stricter stop check, and the way a PAID run starts. All 3 are repaired in the tree you have; nothing is
committed. Are the repairs right, does one of them let a run stop too early or keep a good one from starting,
and is there another lesson without which a paid result would be invalid, lost or unreadable? **WE NEED CODE,
NOT A TRIAGE.** Where you find a fault, deliver the repaired file. Where you find none, say what you ran that
would have shown it.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-27T20:10:15+00:00
TICKET ROWS AT FREEZE 10884

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `bench/exp53_configs/53_control_zero_restart_2026-12-27.json` | `ed38a94c04149b11` | 12610 | 2026-12-27T19:34:11+00:00 |
| `bench/launch_exp42.py` | `82e3eaf527a42661` | 8193 | 2026-12-27T20:04:39+00:00 |
| `bench/launcher_core.py` | `f394db07bf60deaa` | 18529 | 2026-12-27T19:34:12+00:00 |
| `bench/decomposed_dispatch.py` | `a8bdcbea0da15c98` | 61651 | 2026-12-27T19:34:12+00:00 |
| `bench/reference_runner_v3.py` | `957ba4585793d5cb` | 1362594 | 2026-12-27T19:34:13+00:00 |
| `bench/paid_start.py` | `93a3841423390b11` | 5593 | 2026-12-27T20:06:23+00:00 |
| `bench/arc_sequencer.sh` | `fd33fb870f0646bd` | 14303 | 2026-12-27T19:34:12+00:00 |
| `bench/runner_core.py` | `ae8f71527d4d6584` | 133057 | 2026-12-27T19:34:11+00:00 |
| `bench/panel_sandbox.py` | `e4ad94c39507931c` | 68243 | 2026-12-27T19:34:12+00:00 |
| `bench/experiment_11_orchestrator.py` | `9cfa9f5af7e4fb74` | 142951 | 2026-12-27T19:34:12+00:00 |
| `experimental_notes/evidence/the_lessons_2026-12-27/stop_rules_on_the_archive.py` | `a05175271528e831` | 9405 | 2026-12-27T19:34:13+00:00 |
| `hooks/cy_monitor_gate.py` | `d7303206636a7740` | 30364 | 2026-12-23T10:23:47+00:00 |
| `bench/tests/test_nothing_simulation_only_reaches_a_paid_run_2026-10-17.py` | `76151b1b9b7566cc` | 13553 | 2026-12-27T20:08:20+00:00 |
| `experimental_notes/data/deliberate_breaks_2026-12-23.json` | `e8091f88d5a774ed` | 285296 | 2026-12-27T20:06:23+00:00 |
| `<batch source set>` | `856697b6ddede18f` | 49 changed source path(s) | 2026-12-27T20:10:16+00:00 |

## ★★★ YOUR TIME, READ THIS FIRST

An attempt is cut off after 5,400 s, and an answer that is not finished by then is lost. **Begin to
write your answer after 50 minutes at the latest**, with whatever you have. **`cc2` works from A to E,
`fable` from E to A.** Say what you did not reach.

## ★★★ THE MATERIAL-IMPACT REGIME IS IN FORCE

This is a housekeeping item before a pause. What counts: a run that cannot start, stops too early, hangs or never
ends; a result that is wrong, lost or that nobody can read; something the person in the loop is never shown; a
board that turns red without a fault in the code; a test made weaker. Everything else is RECORDED and LEFT.
**Tag EVERY finding `BREAKS-A-RUN`, `WRONG-RESULT`, `NOT-SHOWN-TO-HIM`, `REDDENS-THE-BOARD`, `WEAKER-TEST` or
`NEITHER-PARK-IT`.**

## REQUIRED SECTION 1 — WHAT WAS FOUND

**(1) 12 settings files overrule his rulings.** The experiments 50, 51, 52 and 56 have not run. Each of their
12 files typed `hardened_gate_enabled` false, `gamma_alt_threshold` 0.3 and
`gamma_alt_consecutive_zero_crit` 7, against his rulings of 2026-10-05 (*"Then this should also be on, by
default in all our runners."*) and 2026-10-27 (0.41 and 3). The constants in the runner had been corrected in
October, and the commit said that no live file was affected. That was wrong for these 12. Asked over the archive, each
run once: with the values as typed the older check would have stopped 0 of 53 runs, Wilson [0.0000, 0.0676],
Clopper-Pearson [0.0000, 0.0672]; with the ruled values 23 of 53, Wilson [0.3095, 0.5673], Clopper-Pearson
[0.2984, 0.5772]. The pass mark of 50 and 51 demands that the run converges. The control without planted faults (53)
had run twice with the old values; its restart has a file of its own, `53_control_zero_restart_2026-12-27.json`.

**(2) The stricter stop check does not count by place.** Since June a critical finding is new only when it names
a PLACE in the target that no earlier one named (`_location_keyed_critical_series`), and since 2026-10-19
there is a finer form (`hierarchical_novelty_series`). Each mode writes its series into `novel_critical_history`
"to gate". `_check_gamma_alt_convergence` reads that; `_check_hardened_convergence`, the default since
2026-10-17, builds its own series from the register and counts ENTRIES. So a fault that is found again in
other words, and filed as an entry of its own, kept a run open, whatever the 2 modes said, and the log
still wrote that the count by place "FEEDS" the stop rule.

**The repair, called V1:** the 3 quiet rounds are counted by the mode's own series in every round in which it was
put in; the curve (gamma) stays on the entries, because the threshold 0.41 was measured on that curve. Asked over the
45 archived runs of 4 rounds or more, each once, with the ruled values, 23 of them real experiments:

| variant | quiet rounds | curve | stricter check alone | real | both stop rules together | real |
|---|---|---|---|---|---|---|
| V0, before | entries | entries | 14 | 1 | 4 | 1 |
| **V1, in your tree** | places | entries | 17 | 4 | 6 | 3 |
| V2 | places | places | 18 | 5 | 6 | 3 |
| V3 | the finer form | entries | 16 | 3 | 5 | 2 |

His ruling of 2026-11-08 lets a run end only when both rules agree, so the right-hand columns decide. V1 adds exactly 2 real
runs there, exp44 at round 13 and exp49 at round 7, and both did end at that round. The orchestrator run of 25 December
comes out at round 6 in all 4, where it ended. The known weakness is real: in 1 run of exp42 the stricter check alone
would close at round 7, and at least 6 later serious entries (C0055, C0060, C0062, C0064, C0065, C0067) look like
OTHER faults at places that were already named. There the state rule never agrees, so the run stays open.

**(3) The start of a paid run had almost none of what the simulated runs taught.** `bench/launch_exp42.py` and
`bench/launcher_core.py` go straight to `run_experiment`; the lessons stood in the simulated start and in its throwaway
copy. Played with a stand-in program for each reviewer, on the unrepaired files:

- The reviewer with a shell (CC2) worked in the LIVE project folder without a fence, while the report named the private
  folder: the timeout wrapper starts a fresh process, and the folder is a value of the thread that is not inherited.
- An answer longer than the pipe (65,536 bytes) was lost, and the call ended as a timeout.
- The split route (`decomposed_dispatch.py`) started that reviewer with the operator's own instructions, in the project
  folder, without a fence, and took a holding note, an error text or half an answer for the review.
- The records of earlier runs, the reviews and the git history, in which old answer keys stand, were open to it.
- `--resume` with nothing to go on with began a new paid run; a longer name that begins alike was taken for the run.
- Nobody watched the run; its settings, commit and console text were not written down.
- The launcher's exit code was 0 for every ending that has a name, also for an alarm or a stall, and the chain goes on
  when it is 0; the chain took the state gate's own note for the end of the run; `--help` started the chain; 2 of its 3 legs named the
  exam files that were superseded on 10 September.
- 10 of the 14 settings files of exp50 to exp56 (all of exp50 to exp53) could not start at all: `repo_relative_target` has refused every text outside the
  project since 2026-09-01, and the exam texts are staged there on purpose.

## WHAT LANDS NOW AND WHAT WAITS

Everything outside `bench/reference_runner_v3.py` is committed after this round. The runner's part (V1, the outside text,
the split route's test of substance, and comments that had become untrue) is kept as a patch and applied first thing
in January, before the first paid run, because the runner needs a whole board, and that needs his word. **So judge the files of (1) also in the
state in which the runner still counts by entry.** No paid run can start without his word.

## WHERE EVERYTHING IS

- RR = `bench/reference_runner_v3.py`: `_check_hardened_convergence`, `both_gates_agree`, `_location_keyed_critical_series`,
  the caller in `run_experiment` (search `_by_place`); `repo_relative_target`, `_below_the_staged_root`,
  `_build_discrimination_overlay`, `_discrimination_mirror_except`; `_multiturn_fallback`.
- The start of a paid run: `bench/paid_start.py` (new), `bench/launcher_core.py` (`dispatch_experiment`), `bench/launch_exp42.py`,
  `bench/arc_sequencer.sh`. The seats: `bench/runner_core.py` (`_dispatch_worker` and the waiting loop),
  `bench/panel_sandbox.py` (`confinement_rules`, `confine`), `bench/experiment_11_orchestrator.py` (`_confine_seat_command`,
  `_CONCLUSIVE_SHORT_RE`), `bench/decomposed_dispatch.py`.
- The settings files: `bench/exp50_configs/` (2), `bench/exp51_configs/` (2), `bench/exp52_configs/` (5),
  `bench/exp56_configs/` (3), `bench/exp53_configs/` (the restart). Each has a new key `_stop_rule_note`.
- **Everything as 1 text:** `experimental_notes/evidence/the_lessons_2026-12-27/changed.diff`; the runner's part alone:
  `runner_waiting.patch` in the same folder; the program behind the figures: `stop_rules_on_the_archive.py`.
- **NOT applied, because it is live at once:** `watch_gate.patch` in the same folder, 1 more name for the gate
  `hooks/cy_monitor_gate.py`, so that it also sees a paid run.

## QUESTION A — THE SETTINGS FILES

(a) Is each of the 3 values what he ruled, and does any OTHER key in these files undo a ruling or a lesson so that the
result would be invalid, unreadable or never come? Name the key, the file and the consequence, and show it.
(b) The values stay typed, and a test holds them to the constants. The alternative is to remove the 3 keys. My reason for
typing: 1 experiment has several files that run on different days; if a constant changes in between, a missing key would
let the later arm run under another rule without a word, while a typed value turns the test red. Right, or is removal the
simpler sufficient repair? (c) exp56 has `max_rounds` 8, and both rules together need 6. Can it still answer its question?

## QUESTION B — THE STRICTER STOP CHECK

(a) Try to make V1, with both rules, close a run that V0 keeps open and that should NOT close. (b) A round in which the mode's own
count failed is counted by entry. Is that so in every way it can fail, also after a resume? (c) The sparse and the vacuous
branch read the quiet rounds too. Is V1 right there? (d) V1, V2 or V3: which is best on a measured property, and on which?

## QUESTION C — THE START OF A PAID RUN

(a) Play it: `prepared` in `bench/paid_start.py` with a stand-in for the experiment, and each route of a reviewer with a stand-in program.
Where can a reviewer still reach what is closed, write into the project, or work without a fence unseen? (b) What does the
simulated start, its throwaway copy or its shim still give that a paid run lacks and needs? `STEPS` in
`bench/tests/test_nothing_simulation_only_reaches_a_paid_run_2026-10-17.py` lists the start's own steps with my reasons: is a
reason wrong? (c) Can the new steps themselves stop, hang or spoil a good run: the fence, the borrowed watch, the console log, the
move of the reviewer's folder at the end, an exception or an interrupt at any point? (d) The waiting loop now reads the queue
while the process runs. A process that is killed WHILE it writes a long answer leaves `get_nowait` waiting for ever: I made it
happen with 60 MB and a kill signal. The code at HEAD had the same weakness, and the time in which it can happen is that of the
writing itself. Closing the parent's own writing end after the start cures it (then an `OSError` comes), but the end is a private
attribute and a stand-in of the tests lacks it. Is that worth a line now, or a ticket? (e) Is the exit code right for every ending, and does the chain read the right line?

## QUESTION D — THE OUTSIDE TEXT, THE SPLIT ROUTE AND THE SHORT ANSWER

(a) A text below the staged folder stays an absolute path. Follow it through the whole runner: every place that joins, opens, copies,
shows or compares the target. Does each check that opens the target see the corrected copy, and is the real text never written?
(b) `_multiturn_fallback` holds the paid split route to both tests of the direct one. `_CONCLUSIVE_SHORT_RE` now also knows
EXTEND, MERGE and REOPEN with a finding's number: over 3,538 archived answers, 47 are refused by the old form, and exactly 1 of
those is freed, a real one. Does a holding note pass now, or is a real answer still refused?
(c) `watch_gate.patch`: may it refuse where nothing runs?

## QUESTION E — THE TESTS

Break each repair on purpose, in the way a later change would, and see whether a test catches it. I broke 27 places and found
1 gap, which is closed; the 15 ways for the start of a paid run stand in `experimental_notes/data/deliberate_breaks_2026-12-23.json`,
in the last group. The 188 test files that name a changed file were green in this tree: 6,190 passed, 0 failed, 13 skipped. Is any test weaker than before, does one depend on this machine, on the time or on the archive, and does one start or
pay for anything?

## KNOWN AND LEFT AS TICKETS (do not spend time on them)

What a reviewer executes is kept by no run; money is neither counted nor limited; no record names the exact model; a severity written with its
scale's name; findings under headings; verdicts in JSON; staging removes other folders; the health check of the simulated start;
what reviewers are told about small findings (his decision); whether a paid start is locked behind his word (his decision).

## THE STANDARDS A REPAIR IS JUDGED BY

1. **Additive:** nothing removed unless a committed measurement shows the replacement is better; nothing
   added that no caller reaches and no test executes.
2. **Simplest sufficient:** *sufficient* means it reaches the consequence the fault has for the person
   using it, ordered: something he is never shown, then a visible over-report, then cosmetics.
3. **Composability is a claim that needs a measurement.** Compose 2 repairs only where a measurement shows
   that together they do better than either alone. Otherwise prefer the single repair.

## RULES FOR YOUR COPY

- **Run things.** A claim you did not execute is labelled UNTESTED.
- **DO NOT RUN THE TEST SUITE, A BOARD, OR ANY pytest.** His machine has 8 GiB and 2 of you. Import a
  test module and call its functions yourself where a question needs it.
- **Do not start a run, the simulated wrapper, the start script, the supervisor, the paid launcher or the chain on this project**, here or in
  your copy, and start no Claude program that would use his allowance. A stand-in such as `/bin/echo` is fine.
- Do not open the exam texts of the experiments 50, 51 and 52 or any answer key. Never open, print or copy `.env`
  or any key. Do not import `bench/launcher_core.py`: importing it loads the keys (the test cuts `dispatch_experiment` out of the file).
  Work step by step, 1 command at a time. Before a trial import of RR set `CDSFL_SHADOW_LOG_DIR` to a scratch folder.
- **DELIVER EACH FIX AS A FILE** at its real path in your sandbox repository tree. Every fix is TESTED by a
  runnable falsifier that you have EXECUTED; give its output. Put your scripts under
  `experimental_notes/seat_evidence/blind_the_waiting_files_2026-12-27/`.
- **Add no new test file**: put a test into the file that already covers the subject.
- **The instruments for this round are gamma, Wilson and z3:** any proportion you report carries its Wilson
  interval, unless it was counted over a complete list.
- Digits only, never spelled numbers. Refer to models as "it".

## TERMINATION

Stop a question after 2 attacks in a row that find nothing new (diminishing returns). Do not report style.

## OUTPUT SHAPE — return these fields, in this order

- `## Verdict` — for each question A to E, 1 line: SOUND, REPAIRED BY ME, or BROKEN, and the 1 command
  that shows it.
- `## Findings` — each with: title; tag; file and line; what happens in a run; the falsifier you ran and
  its output; the path of the repaired file in your copy.
- `## Statements I could not break` — what you attacked and with what, at most 10.
- `## Disagreement` — your strongest disagreement with this brief.
- `## What would refute me` — for your 3 most consequential claims, the observation that would overturn
  each.
- `## Not reached` — every question or part you did not finish.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 126 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel blind_the_waiting_files_2026-12-27) -->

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

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 274 recorded tool call(s).

<!-- verbatim-begin: fable (panel blind_the_waiting_files_2026-12-27) -->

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

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/blind_the_waiting_files_2026-12-27/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
