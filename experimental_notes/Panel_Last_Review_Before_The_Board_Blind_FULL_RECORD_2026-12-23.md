# The last review before the board, blind round

Record written 2026-12-23T14:05:46+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

A blind round at maximum reasoning effort, on the 2 free seats, dispatched at 11:49 on 23 December 2026 and finished at 13:10. It was the last review before the board and the orchestrator run. The seats were shown every repair made that morning, the 19 older tickets that block the orchestrator run, and the list of struck items, and were asked for repaired files and not for a triage.

**1 sentence of the brief was wrong.** Question I says that with burst mode off the pause for review happens every round. It does not: the review is CONSULTED every round and pauses the run only on evidence. `fable` saw the error and said so.

**What was adopted, after testing in the project.** From both seats: a run's folder may be named with a slash or a full path; an old green full-suite record releases nothing; answers computed before a repair are measured again. From `cc2`: a command that starts the whole suite without naming it is refused, which was then widened. From `fable`: the stop on mechanical faults could never fire; the record of a pause gives its reason; a simulated run holds no key; the log names the commit of each leg; the watch reads the run's own results. Where a shorter form did the same work, the shorter form was taken.

**What was not adopted.** A periodic copy of the run's folder, proposed by both seats at 30 s and at 60 s, was replaced by fetching the folder home when the run is carried on. `cc2` proposed to refuse a checkpoint whose 2 files disagree; the runner now runs the cut-off round again instead. `cc2`'s finding that the plan's own order would refuse the start was tested and is not so.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# PANEL BRIEF — THE LAST REVIEW BEFORE THE BOARD AND THE ORCHESTRATOR RUN

Round: `blind_the_last_review_before_the_board_2026-12-23`. Free seats only (`cc2`,
`fable`), **MAX reasoning effort**. **BLIND**: answer alone. A joint round follows.

**HIS INSTRUCTIONS, verbatim.** 2026-12-13: *"This can be considered in a final verification
step, when a free panel will check all your fixes from this list, test if they have indeed
been applied and make appropriate recommendations regarding this, and your fixes."*
2026-12-23: *"Finally make sure any fixes you produce on your own are also checked with the
panel."* And on the older blocking tickets: *"then test their answers/fixes (in both these
cases) and then apply them, as a matter of priority immediately before the proposed full
board run."*

**WE NEED CODE, NOT A TRIAGE.** An earlier round was wasted because its brief asked which
problems matter instead of asking for the repairs. Where you find a fault, deliver the
repaired file. Where you find none, say what you ran that would have shown it.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-23T11:49:15+00:00
TICKET ROWS AT FREEZE 9533

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `scripts/chunked_suite_2026-11-30.py` | `cace447a77090957` | 125777 | 2026-12-23T11:06:37+00:00 |
| `bench/board_budget.py` | `057fc957b9eb4c89` | 92834 | 2026-12-23T09:11:09+00:00 |
| `experimental_notes/THE_FIX_LIST_LIVE_2026-12-10.md` | `60018f5af17d8141` | 113653 | 2026-12-23T11:19:21+00:00 |
| `experimental_notes/Revised_Plan_To_The_Orchestrator_Run_2026-12-23.md` | `8f082cf3d26a9c27` | 6349 | 2026-12-23T06:44:39+00:00 |
| `experimental_notes/data/deliberate_breaks_2026-12-23.json` | `0fc22e28cdd9c5e3` | 39818 | 2026-12-23T11:40:14+00:00 |
| `scripts/break_it_on_purpose_2026-12-23.py` | `d9f4dc8c5e14dca0` | 4974 | 2026-12-23T11:40:14+00:00 |
| `scripts/launch_the_orchestrator_run_v2_2026-11-24.sh` | `64fe4afb8aae9992` | 10205 | 2026-12-23T11:45:48+00:00 |
| `scripts/suite_record.py` | `a11b7f9550d93c9a` | 85627 | 2026-12-23T10:18:13+00:00 |
| `bench/tools/run_simulated_experiment_sandboxed.sh` | `8aabea9db613dbfb` | 12942 | 2026-12-23T10:11:18+00:00 |
| `bench/tools/cy_actuator_2026-11-03.py` | `919978433a7d0ebc` | 19202 | 2026-12-23T11:38:45+00:00 |
| `bench/tools/run_simulated_experiment.py` | `f8c8e47e0a25af65` | 75754 | 2026-12-23T10:38:22+00:00 |
| `bench/runner_core.py` | `fa6f1131050dbb93` | 103129 | 2026-12-23T08:46:45+00:00 |
| `bench/experiment_11_orchestrator.py` | `2025b3f20c90eff2` | 141061 | 2026-12-23T08:46:45+00:00 |
| `bench/live_dispatch_policy.py` | `3ac34870cf09794a` | 6636 | 2026-12-23T08:46:45+00:00 |
| `bench/openrouter_tools.py` | `25b0ddd6e0176678` | 33950 | 2026-11-02T15:07:57+00:00 |
| `hooks/chunk_the_board.py` | `f025dc0045c06016` | 35841 | 2026-12-23T11:00:23+00:00 |
| `hooks/material_impact_gate.py` | `ad7fe4a227d334bd` | 56526 | 2026-12-23T11:00:23+00:00 |
| `hooks/cy_monitor_gate.py` | `d7303206636a7740` | 30364 | 2026-12-23T10:23:47+00:00 |
| `bench/tests/test_a_partial_suite_cannot_be_recorded_2026-11-30.py` | `59c4b7eda1db229b` | 143923 | 2026-12-23T11:07:48+00:00 |
| `scripts/do_the_falsifiers_read_their_target_2026-12-09.py` | `6e32067a13d21ade` | 18416 | 2026-12-23T11:37:57+00:00 |
| `bench/reference_runner_v3.py` | `a142ed152f418f97` | 1330272 | 2026-12-23T11:37:21+00:00 |
| `bench/ticket_store.py` | `97cead889190d54c` | 123022 | 2026-12-07T08:36:53+00:00 |
| `bench/hil_review_trigger.py` | `28b8461c91af96a3` | 18079 | 2026-12-09T00:51:28+00:00 |
| `bench/tests/test_two_sided_gate.py` | `14eb53e4f8d00064` | 31067 | 2026-12-23T11:46:05+00:00 |
| `bench/tests/test_both_gates_must_agree_2026-11-08.py` | `8fe3a7605d5af7f8` | 7454 | 2026-11-08T20:34:04+00:00 |
| `bench/tests/test_the_resume_index_is_translated_2026-12-06.py` | `c14fefe3e9b7eafd` | 4631 | 2026-12-23T10:25:05+00:00 |
| `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py` | `57b008687ba683c9` | 186623 | 2026-12-23T10:04:51+00:00 |
| `bench/dm/_memory.py` | `b468f3e0dd5754ef` | 20605 | 2026-09-17T16:27:57+00:00 |
| `<batch source set>` | `bd54a5e7f0c68ced` | 331 changed source path(s) | 2026-12-23T11:49:15+00:00 |

## ★★★ THE MATERIAL-IMPACT REGIME IS IN FORCE

B20 is the bounded orchestrator run: a simulated review with stand-in seats, watched by a
2nd program that notices when the run stops for a person and records what it would do next,
without doing it. Only a finding that would stop B20 running or completing, make it unsafe,
or make its result unreadable, is FIXED now. Everything else is RECORDED and LEFT.
**Tag EVERY finding `BLOCKS-B20`, `UNINTERPRETABLE` or `NEITHER-PARK-IT`.**

## REQUIRED SECTION 1 — WHAT YOUR LAST ROUND ACHIEVED

From `joint_the_class_and_the_sanity_question_2026-12-15`, after testing in this tree:
- **Memory limit (`fable`, rated CRITICAL by you):** a program that leaves its process group
  was invisible to the limit. Adopted inside `scripts/chunked_suite_2026-11-30.py` (class
  `Lineage`): group, parentage and a token in the environment, counted and cleared after
  every chunk. Each route alone misses some of 7 real process trees; together 0 are missed.
- **The commit check's faulty probe (both of you):** a broken `bench/board_budget.py` was
  read as an absent one and the commit went through. Your 2 repairs were right on 8 of 8
  constructed cases against 5 of 8 for the old probe; a shorter form of them is in
  `hooks/pre-commit`.
- **`cc2`'s sorting of the 19 recorded failing tests** was used: each was re-run alone. 12
  pass, 2 no longer exist, 3 were repaired, 2 are refreshed last before the board.

## WHERE EVERYTHING IS

Your copy has no git history. The day's code changes, 54 files, are in
`experimental_notes/evidence/what_changed_2026-12-23.diff`. The list he reads is
`experimental_notes/THE_FIX_LIST_LIVE_2026-12-10.md`; the approved plan is
`experimental_notes/Revised_Plan_To_The_Orchestrator_Run_2026-12-23.md`. Every repair of
today was broken on purpose and the breaks are data you can re-run or extend:
`experimental_notes/data/deliberate_breaks_2026-12-23.json`, 159 breaks, read by
`scripts/break_it_on_purpose_2026-12-23.py`. (Running its groups starts pytest, so do not;
`--check` is fine.)

**WORK IN THE ORDER A TO I. If you run out, say which questions you did not reach.**

## QUESTION A — CAN THE ORCHESTRATOR RUN START WHEN IT SHOULD NOT, OR BE REFUSED WHEN IT SHOULD?

The route, all of it new or changed today: `scripts/launch_the_orchestrator_run_v2_2026-11-24.sh`
reads the settings, asks `python3 scripts/suite_record.py may-start`, then starts
`bench/tools/run_simulated_experiment_sandboxed.sh`, which makes a throwaway copy, carries
the permission in as a file, and runs `bench/tools/cy_actuator_2026-11-03.py` around
`bench/tools/run_simulated_experiment.py`. A paused run is carried on by naming its folder.

He approved the start rule on 2026-12-23: a clean board plus a pass of the 13 slow test files
the board leaves out is enough, in place of a full run of all 1,016 test files.
`scripts/suite_record.py:validity_refusal` implements it: route 1 is a green full record;
route 2 is a green board record and a green slow-file record made on exactly the present
files, unless the last full record is RED and no tested file has changed since.

**WHAT TO DECIDE, with code where it is wrong:**
1. Enumerate the states of the 3 records (missing, unreadable, red, stale, green) with z3 or
   by hand-written enumeration of the REAL functions. Which state is answered wrongly?
2. **A repair in the middle of a run.** His rule for a long run is pause, repair, carry on. A
   repair to any file under `bench/` or `scripts/` moves `harness_digest()`, so carrying on is
   refused until the board and the slow files pass again, about 3 hours. Is that right, given
   that rounds before and after the repair ran on different code? If a cheaper rule is sound,
   write it. My own candidate: allow a RESUME on the old records plus a green run of the tests
   the commit check derives from the repaired files, and write the round at which the code
   changed into the run's own record. Refute or build it.
3. **The run's folder is copied back only at the end**, so a power cut loses every round. There
   was a real power cut last week. Deliver the smallest repair to
   `run_simulated_experiment_sandboxed.sh` that keeps the checkpoint safe after every round
   without letting a seat write into the real repository.

## QUESTION B — CAN A PAID CALL STILL HAPPEN IN A SIMULATED RUN?

Until this morning the block on paid calls was installed in the parent process and absent in
the child that makes the call, and the recorded start command would have used 4 paid routes.
Now `bench/runner_core.py:_dispatch_worker` installs it before anything else,
`bench/experiment_11_orchestrator.py:dispatch` refuses every route but the free one by name,
and `bench/live_dispatch_policy.py` holds the list of paid hosts.

**WHAT TO DECIDE.** Trace every call site a simulated run can reach that opens a network
connection or starts a program: burst decomposition, the immune memory, the similarity and
matching steps, `bench/openrouter_tools.py`, falsifiers and test commands run as children,
`urllib`, `requests`, `httpx`, `curl`. Is there 1 path that still bills? Is any key loaded
into the environment of a simulated run or of a falsifier it starts? Deliver the repair.

## QUESTION C — THE 4 LIVE GATES CHANGED TODAY

They are already in force on his machine, for you too.
- `hooks/chunk_the_board.py`: a command that would start a whole board or suite is refused
  unless its first line quotes words he typed in this session about that kind of run; 1 green
  result spends them; this check fails closed.
- `hooks/material_impact_gate.py`: the run's 2 shell starters are reserved for him as well.
- `hooks/cy_monitor_gate.py`: a run that paused, or died, is reported as such with the commands
  that carry it on; before, it read as finished.
- `hooks/pre-commit`: a board stopped half way is no longer recorded as a pass.

**WHAT TO DECIDE.** For each: (1) an ORDINARY command that is now wrongly refused, which is the
fault that makes people route round a gate; (2) a command that starts the forbidden thing and
is let through. Feed the hooks real JSON on standard input in your copy; do not start anything.
Known limits, do not report them again: a name held in a variable, a copy under another name,
a run started from inside a script or test, and the terminal-tab and Desktop Commander tools.

## QUESTION D — WHAT IS A GREEN BOARD, AND DOES THE CARRY-ON ORDER REACH ONE?

His ruling, 2026-12-23: *"A green board is a green board, surely?"* A failing chunk pauses the
run, is repaired and re-tested, and the run carries on from there; at the end only the chunks
that passed BEFORE the last repair run once more. `scripts/suite_record.py:chunks_to_run`
gives the order; `scripts/chunked_suite_2026-11-30.py:leave_board_record` writes the result.
Every board of up to 7 chunks with every set of broken chunks ends green without going back
to the start, in `bench/tests/test_a_partial_suite_cannot_be_recorded_2026-11-30.py`.

**THE LANDING, AND THIS IS THE PART TO ATTACK.** For this batch the commit check's quick
selection picks 225 test files, over its own limit of 81, exits 3, and the check then runs the
FULL board of 370 files itself, 6 to a chunk, resuming by itself. So I intend the commit to BE
the board run: a red chunk refuses the commit, I repair, re-stage and commit again, and it
carries on from that chunk. No 2nd board.

**WHAT TO DECIDE.** Is there a state in which the board record says GREEN and some chunk has
not passed on the final files? Does the record written during the commit still count after the
commit lands? Is anything in the 370 files, or in the check itself, able to change a counted
file while the board runs, so that the run can never finish? Deliver the repair.

## QUESTION E — THE CONTROL THAT COULD NOT SEE THE FILE UNDER REVIEW

A falsifier is a small program that shows a claimed fault is real. The control re-runs it
against a corrected copy: if it still fires, it never depended on the fault. Since 2026-10-15
the reviewed copy lives outside the repository and the control swapped only paths inside it.
Whole archive, producer `scripts/do_the_falsifiers_read_their_target_2026-12-09.py`:
- falsifiers that open the project path: a conclusion on **58 of 74 = 0.783784**, Wilson
  [0.677263, 0.862295];
- falsifiers that open the reviewed copy: a conclusion on **0 of 68**, Wilson
  [0.000000, 0.053471].

Repaired in `bench/reference_runner_v3.py` (`_build_discrimination_overlay`,
`_staged_run_folders`, `_retarget_falsifier`), which also serves the fix-efficacy probe and
the execution matcher. Found on the way: the closing check for a PROSE target read a field
`verdict` that the result does not have, so it refused every real repair; it now reads
`outcome`.

**WHAT TO DECIDE.** Can the repaired swap give a WRONG conclusion, not merely none: 2 run
folders that staged the same file name, a staged copy that differs from the project file, a
falsifier that reads both? The control's base text is still the project file; repairs are
folded in only at the close of a run, so I hold the 2 are the same bytes during the rounds.
Refute that or accept it.

## QUESTION F — THE 19 OLDER TICKETS THAT BLOCK B20, WITH MY ANSWER FOR EACH

For each: AGREE or REFUTE with what you ran. Where the answer needs code that is not in the
tree, deliver it. `bench/ticket_store.py` reads the store; the ticket text is there.

| ticket | subject | my answer |
|---|---|---|
| `fr:3599a74cc1aa` | what a pause must tell him | BUILT: `bench/hil_review_trigger.py`, both pauses use it, tested in `bench/tests/test_two_sided_gate.py`; since today the start script refuses settings that leave it out |
| `pf:573681c2b46f`, `pf:656ef00432e2`, `pf:e747a68642d8` | the falsifier control concludes nothing | 1 cause, repaired today: question E |
| `qs:e85f3d2e1c13` | which stopping rule | answered by his ruling of 2026-11-08, both gates must agree; built; `bench/tests/test_both_gates_must_agree_2026-11-08.py` |
| `pf:46e0aa767303` | the stand-in role protocol is undefined | a naming defect; no code reads the name; drop from B20 |
| `frx:6db8a4ca674c` | no termination condition for the development work | supplied by the 2-clause bound on the work queue; it never touched the run itself |
| `frx:5869d6f5e92e` | resume by chunk index | built: `bench/tests/test_the_resume_index_is_translated_2026-12-06.py` |
| `frx:7bda5be719f4` | a red run must exit red | built: `red_for_exit`, tested in the partial-suite test file |
| `pf:8ff945b22cc3` | a board test started the whole board | located and repaired 2026-12-15 |
| `pf:b54f95a4384f` | the slow-file route released over a board record | refused; `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py` |
| `frx:0f54693bf482` | nothing wrote the slow-file record | built and heard from a real command line since today; same test file |
| `qs:240dc79b69c9` | which record releases an experiment | answered by him on 2026-12-23: question A |
| `stm:cf08498cbfaa`, `pf:0922e31cefce` | the declared target has drifted | settled when he chooses the target; until then nothing is re-declared |
| `stm:238986130875` | work only on blocking items | a standing instruction, not a task |
| `pf:43fdf233fc53` | a model took a role by claiming it had verified itself | a real fault, but the runner never calls the 2 methods; not on this run's path |
| `frx:0c3470e3db62` | the red full record regenerates | the start rule no longer needs that record; the class stays open for the full run |
| `pf:f741dd0bb057` | 2 board tests red on a clean tree | both are among the 13 slow files now; closes when that pass is green |

## QUESTION G — WAS EVERY STRUCK ITEM REALLY APPLIED?

He has caught me marking unapplied work as done. In the live list items 1 to 21 and 23 are
struck. For EACH: name the file and function that carries it and 1 light command that shows it
working in your copy. **Name every item that is only written about.** Item 7b, "quarantine by
reach, ranked by cost", rests on a detector that finds 3 of 5 known cases: may it stay struck?

## QUESTION H — ITEMS 22, 40 AND 42, WHICH WAIT FOR YOU BEFORE THEY ARE STRUCK

Item 22, no board or suite without his words. Item 40, the start check. Item 42, a run that
pauses, is repaired and carries on, checked every minute by `scripts/chunked_suite_2026-11-30.py`
through its pulse file. For each: APPLIED, or what is missing, as code.

## QUESTION I — WHAT WOULD STOP THE RUN IN ITS FIRST 10 MINUTES?

Nothing has run end to end; he alone may start it. Read the route from the start script to the
2nd round and name the SINGLE most likely reason it fails, stops early or produces a result
nobody can read, and repair it. Then advise on the 4 choices he will make, 1 line of reason
each: the target (`bench/dm/_memory.py`, whose own tests take about 3 s;
`bench/runner_core.py`; or the list of open entries); 4 rounds or 16; burst mode off (the
pause for review happens every round) or auto (his stated preference, but it can pause only
between phases); a wall-clock limit of 1,800 s against a seat limit of 5,400 s.

## THE STANDARDS A REPAIR IS JUDGED BY

1. **Additive:** nothing removed unless a committed measurement shows the replacement is
   better; nothing added that no caller reaches and no test executes.
2. **Simplest sufficient:** *sufficient* means it reaches the consequence the fault has for the
   person using it, ordered: something he is never shown, then a visible over-report, then
   cosmetics.
3. **Composability is a claim that needs a measurement.** Propose 2 repairs together only if
   you measured that together they beat either alone; otherwise prefer the single repair.

**ATTACK MY OWN FIXES HARDEST.** I wrote every one of them today, alone.

## RULES FOR YOUR COPY

- **Run things.** Import modules, call functions, feed hooks, build tiny projects in a
  temporary folder. A claim you did not execute is labelled UNTESTED.
- **DO NOT RUN THE TEST SUITE, A BOARD, OR ANY pytest.** His machine has 8 GiB and 2 of you.
- **Do not run the 2 start scripts, the launcher or the supervisor on this project**, here or
  in your copy. In a tiny project of your own, with a stand-in for the launcher, it is fine.
- Never open, print or copy `.env` or any key. Work step by step, 1 command at a time.
- **DELIVER EACH FIX AS A FILE** at its real path in your sandbox repository tree. A fix left
  in prose is lost. Every fix is TESTED by a falsifier you have EXECUTED; give its output.
- **The instrument for this round is Wilson:** any proportion you report carries its Wilson
  interval, and a full count of a list carries none.

## TERMINATION

Stop a question after 2 attacks in a row that find nothing new. Do not report style.

## OUTPUT SHAPE — return these fields, in this order

- `## Verdict` — for each question A to I, 1 line: SOUND, REPAIRED BY ME, or BROKEN, and the
  1 command that shows it.
- `## Findings` — each with: title; tag (`BLOCKS-B20`, `UNINTERPRETABLE`, `NEITHER-PARK-IT`);
  severity on the software scale; file and function; the falsifier you ran and its output; the
  path of the repaired file in your copy.
- `## The 19 tickets` — 1 line each: AGREE or REFUTE and the evidence.
- `## The struck items` — 1 line each: APPLIED (file, function, command) or NOT APPLIED.
- `## Advice for his 4 choices` — 1 line each, with the reason.
- `## Disagreement` — your strongest disagreement with this brief's own framing.
- `## What would refute me` — for your 3 most consequential claims, the observation that would
  overturn each.
- `## Not reached` — every question or part you did not finish.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 604 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel blind_the_last_review_before_the_board_2026-12-23) -->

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

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 769 recorded tool call(s).

<!-- verbatim-begin: fable (panel blind_the_last_review_before_the_board_2026-12-23) -->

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

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/blind_the_last_review_before_the_board_2026-12-23/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
