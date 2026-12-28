# The protections of the simulated runs, compared with a paid run

27 December 2026, read at commit `ffa0f57d`, BEFORE the repairs of the same day. 1 independent reader made it by reading the
code and by playing each way to a reviewer with a stand-in program. No model was called and no run was started. What was
repaired afterwards stands in `experimental_notes/The_Lessons_Folded_In_2026-12-27.md`, what was left in the ticket store.

**Counts.** 54 protections: 15 equal, 16 different, 20 missing, 3 not applicable. Of the 36 gaps, 12 could make a paid
result invalid, 4 could lose it, 4 could leave it hard to read afterwards, 4 are for the founder to decide, 11 cost
comfort or money, 1 has no effect today.

**3 rows were corrected by later readers, who tried to refute them.** Row 33: the gate is parked since 25 November 2026 on the
founder's word, so it is in force for neither kind of run. Row 21: DeepSeek takes the way in several turns first
in 2 of the 4 cells of experiment 52 only; elsewhere it is the way out after a failed direct call. Row 26: the last turn
does carry both system prompt and model, so the row counts as equal. (The record of the 2nd panel round still says 22
missing: it was written before the rows 33 and 26 were corrected.)

Short names: RUN = bench/reference_runner_v3.py; CORE = bench/runner_core.py; E11 = bench/experiment_11_orchestrator.py; DEC = bench/decomposed_dispatch.py; FV = bench/falsifier_verify.py; SAND = bench/panel_sandbox.py; SHIM = bench/tools/sim_dispatch_shim.py; WRAP = the simulated wrapper in bench/tools (run_simulated_experiment); BOX = the script that makes the throwaway copy, bench/tools (…_sandboxed.sh); START = the start script of the orchestrator experiment in scripts/ (version 2 of 2026-11-24).

| no. | protection | simulated path | paid path | verdict | what the gap can do | remark |
|---|---|---|---|---|---|---|
| 1 | Throwaway copy of the repository without the archive and the notes | BOX:52-115 (copy, leak count, refusal) | none: detached_launch.sh:6 and arc_sequencer.sh:24 work in the live repository | missing | invalid | exp56: 8 archived runs with 326 findings on its very target lie in reach of CC2, see finding 3 |
| 2 | No git history within reach of a reviewer | BOX:116-155 | none | missing | invalid | the history of the exam targets lies within reach |
| 3 | Refusal of a start with uncommitted changes | BOX:24-30; START:161-167 | in part: the check before a run (`validity_state`) compares the content of the harness files with what was tested (suite_record.py:1454-1522, board_budget.py:614-654) | different | unreadable | an untested edit refuses the start; a tested but uncommitted one passes and no record names it |
| 4 | A folder of their own for the reviewers | WRAP:1166-1230, used at SHIM:359-361 | set in the runner's process (RUN:14561-14563), not handed to the seat's new process (CORE:2361-2381, 2451-2456) | missing | invalid | shown by executing code; the report says the opposite (RUN:20906-20913) |
| 5 | Refusal to start without such a folder | WRAP:1208-1213 | arc_sequencer.sh:71-72 checks the setting, not the seat; launch_exp42.py and detached_launch.sh start without | different | invalid |  |
| 6 | Kernel protection against writing (repository, hooks and settings of the operator) | SHIM:277-289 | asked for (E11:670-684, 1665), but not given: no folder arrives (SAND:1189-1190), and an exam folder is read-only, so the profile cannot be written (SAND:1200-1203; stage_targets.sh:102-103) | missing | invalid | shown by executing code |
| 7 | Earlier runs and the original repository closed to reading | SHIM:286-289 | CC2: `confine` is called without `unseen` (E11:680); programs of an API seat: closed (FV:595-631) | different | invalid | shown by executing code: in 1 panel CC2 can read what the other seats cannot |
| 8 | Validity gate: was this harness tested | WRAP:739-744; START:168-169 | launcher_core.py:351-386 | equal | none |  |
| 9 | Health check of 8 points before the start | WRAP:583-612, 1246-1252; scripts/preflight_health_check_2026-10-06.py:614-633 | none | missing | invalid | the routes are covered by the next row, the other 7 points are not |
| 10 | Every seat answers once before round 1 | RUN:19814-19877 (shared) | the same, and arc_sequencer.sh:121-143 for CC2 | equal | none |  |
| 11 | Unknown names in the settings refuse the start | WRAP:704-710 | launcher_core.py:342-346 leaves them out without a word | missing | comfort | 0 of 14 files affected today |
| 12 | Needed settings are asked for (target, test command, rounds, seats, words for a pause) | START:141-150 | none | missing | comfort |  |
| 13 | The command that tests repairs is tried before the start | WRAP:677-696, 718-721, 749-753 | none | missing | none | no waiting file names such a command |
| 14 | The CDSFL text must be there | WRAP:819-824 | launcher_core.py:84-98 | equal | none |  |
| 15 | No 2nd start while the run is still running | START:96-99 | none | missing | comfort | 2 paid runs at once cost twice |
| 16 | The right settings file is started | START:124-140 (1 file, chosen with the owner) | arc_sequencer.sh:227-229 names files by hand; for exp50 and exp51 the superseded ones | different | invalid | the redesigned files say `supersedes`; the chain is 2 days older than they are |
| 17 | Paid calls blocked, keys taken out of the environment | WRAP:1093-1098 | a paid run needs its keys; a Claude seat gets none in its environment (E11:1426-1461) | not applicable | none | but while CC2 works in the live repository a file .env stands in its folder (name only, not opened) |
| 18 | Exit code other than 0 is a failure, so a notice of a used-up allowance is no answer | SHIM:377-388 | E11:1746-1763; DEC:1069-1071 | equal | none |  |
| 19 | Asked again after a broken connection | SHIM:74-76, 422-505 (3 attempts, 20 s and 40 s apart) | API seats 3 to 5 attempts; CC2 and Fable 1 (E11:189-324), then the multi-turn route, then another model (RUN:14731-14810) | different | comfort | for CC2 the last step is a paid model over OpenRouter |
| 20 | Substance test of a direct answer | SHIM:479-491 | CORE:2485-2496; RUN:14713-14715 | equal | none |  |
| 21 | Substance test of a multi-turn answer | SHIM:532-540 | none (RUN:13645-13657, 14676-14692, 14742) | missing | invalid | shown by executing code; rare: 4 of 1,491 kept real multi-turn answers, 2 of them no answers at all; DeepSeek takes this route first in 2 of the 4 cells of experiment 52 |
| 22 | A review of half the material is not accepted | everything goes over in 1 call (SHIM:532-540) | a part that fails only ends the delivery, the review goes on (DEC:1011-1018, 1029-1041) | missing | invalid | rare: 1 of 1,281 kept records, in April |
| 23 | Whole CDSFL specification as system prompt in the review call | SHIM:259-274 | word for word for 6 of 6 seats | equal | none | shown by composing all 6 |
| 24 | End of the domain text and the review pattern | SHIM:592-593 (nothing cut) | composer.py:140-192 cuts by seat | different | owner decides | the limits are a ruling of 14 October; what they do to the review pattern is in finding 12 |
| 25 | CDSFL text in the calls beside the review (test writers, sweep, check of findings, arbitration) | SHIM:266-274 | short texts of their own or none at all (RUN:8679-8701, 9132-9138, 15664-15665, 20726-20740) | missing | owner decides |  |
| 26 | System prompt and model name in the last turn of a multi-turn answer | SHIM:532-540 (1 call) | DEC:1041-1053 | equal | none | corrected: the Claude program keeps both when a session is carried on |
| 27 | The operator's private instructions kept away from a reviewer | SHIM:259-263 | direct call: E11:1614; multi-turn: missing (DEC:982-996, 1041-1053) | different | invalid | ruling of 31 August at E11:1596-1613 |
| 28 | Stored memory and attachments of the Claude program switched off | SHIM:227-230 | none | missing | comfort | weight unknown |
| 29 | Whole question and whole answer kept | RUN:13579-13607; E11:2594-2619 (shared) | the same; every turn of a multi-turn answer too (DEC:1330-1359) | equal | none |  |
| 30 | An answer of any length arrives | SHIM (same process) | above 65,536 bytes it is lost after the whole waiting time (CORE:2457-2482) | different | lost | shown by executing code |
| 31 | List of every call with time, length, failure and protection | SHIM:83-99; WRAP:1324 | log lines only; no token counts and no cost anywhere | missing | comfort |  |
| 32 | Watch at 60 s, alarm at a standstill, memory limit | WRAP:514-540, 767; START:185-205 | none; bench/tail_until_done.sh only follows the log | missing | lost |  |
| 33 | Stop hook that keeps the assistant at a running experiment | parked since 25 November 2026 (hooks/cy_monitor_gate.py) | parked as well; it did not know launch_exp42.py either | equal | none | in force for neither, on the founder's word |
| 34 | Log of the console in the run's folder | WRAP:543-580, 763-766 | arc_sequencer.sh:186 in /tmp; detached_launch.sh:5-8 where the caller says | different | lost | /tmp is emptied at a restart |
| 35 | Orchestrator that is woken at every event | BOX:238-243 | none | missing | owner decides |  |
| 36 | State saved after each round, a half-finished last round refused | RUN:20582-20622 (shared) | the same | equal | none |  |
| 37 | Only the named run is carried on; without a checkpoint nothing starts | START:92-107; WRAP:757-760 | RUN:19782-19792 takes the newest folder of that name, or makes a new one without a word | missing | invalid | shown by executing code: 12 of 14 files would start afresh, exp53 would carry on the run of 1 August |
| 38 | Pause for a person | START:178-180 | only through a field hil_review in the settings; launch_exp42.py:70-77 has no switch | different | owner decides | 0 of 14 files have the field; a pause (exit code 42) halts the chain (arc_sequencer.sh:196) |
| 39 | Time limit of a run | 28,800 s (b20_run_settings.json) | 21,600 s in the waiting files | different | lost | 2 of 19 older paid folders ran past 6 h without a verdict |
| 40 | Time limit of an answer | 3,600 s (WRAP:300) | 900 s and 300 s (E11:189-324) | different | comfort |  |
| 41 | Record of the settings in force | WRAP:646-672, 1316-1318 (all 103) | RUN:20888-21010 and later: 29 of 103 by name | different | unreadable | counted from the runner's text |
| 42 | Record of the commit | BOX:169-174 | only the version text v3.2 (RUN:926, 20895), typed on 30 August; 158 later commits changed the runner | missing | unreadable |  |
| 43 | Exact model versions behind `opus` and `fable` | b20_run_settings.json, `_seats_answered_by` (written by hand) | none | missing | unreadable |  |
| 44 | End signal with its reason | RUN:23377-23410 (shared) | the same | equal | none |  |
| 45 | Seal of the report | RUN:24137-24199 (shared) | the same | equal | none | what is added after the seal is outside it on both paths |
| 46 | `Rounds used up` as an ending of its own, verdict saved before the closing work | RUN:23441-23456 (shared) | the same | equal | none |  |
| 47 | Environment of the test programs | FV:1219-1309, 1384-1510 (shared) | the same, but a registered target is not visible to an API seat's own programs | different | comfort | shown by executing code |
| 48 | Exam keys out of reach | not needed | arc_sequencer.sh:50; RUN:20130-20155 | not applicable | none | the paid path has its own |
| 49 | Labels with -SIM | SHIM:78-80; WRAP:1323 | real names are right here | not applicable | none |  |
| 50 | A refused start leaves nothing behind | START:109-120, 175-176; BOX:32-35 | an empty run folder (RUN:20025-20026); exam documents stay stowed until the next start (arc_sequencer.sh:166-177) | different | comfort |  |
| 51 | What the seats wrote is fetched before anything is deleted | WRAP:1264-1294; BOX:248-289 | nothing is fetched and nothing deleted | missing | comfort |  |
| 52 | Clear words for a refused start | WRAP:708, 720, 743, 758 | launch_exp42.py:153-155 says `(likely wall-clock)` for a refusal too | different | comfort |  |
| 53 | Target compared after each round | RUN:21755-21992 (shared) | the same; it warns and does not stop | equal | none | in the copy a change hurts 1 run, in the live repository it hurts the project |
| 54 | Search for traces of the key after the run | RUN:24335-24349 (shared) | the same, and arc_sequencer.sh:199-221 | equal | none | sees reply texts only; the commands of CC2 are kept nowhere |

Written under CDSFL note standard v2.0 (26 November 2026).
