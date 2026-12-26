The run ended by itself at 01:16:43 and its verdict, converged at round 5, is sound. The end record overstates two things: it counts 2 convergence declarations as demonstrated defects, and it does not say which fixes reached the folded copy.

## State at the end
- **Process:** the runner (pid 59404) is gone and the watch closed with "OUTCOME CLEAN". `b20_memory_report.json` is written, there is no `*_hil_*.json`, and the report's registry equals the one in `runner_state.json`.
- **Verdict:** the three passes hold on either count against the limit of 2 (harness 0, 0, 1; tools 1, 0, 1).
- **Target:** the run-tree target is unchanged (sha `b468f3e0…`, the same as the report's `target_hashes`).

## What the report says against what tools say
| | Report | Tools |
|---|---|---|
| New defects per round | 8, 1, 0, 0, 0, 1 | 9, 5, 3, 1, 0, 1 (19 distinct) |
| Entries demonstrating a defect raised in the rounds | 52 ("demonstrated 52") | 50; the other 2 are declarations |
| Status | 52 CLOSED | 6 of the 50 still fire on the folded copy |
| Non-cures listed | 3 (C0008, C0029, C0051) | the same 3, plus C0011, C0016, C0037 |

## The closing sweep made the 2 declarations into confirmed findings
- **What happened:** C0048 and C0049 (the declarations minted at `bench/runner_core.py:2045`) went OPEN → UNCONFIRMED (`reference_runner_v3.py:23176-23178`) and were handed to the sweep as residuals.
- **One seat decided:** only CC2-SIM was asked (145 s), because the loop stops once nothing is live (`:9841`). Its reply is saved nowhere.
- **What it attached:** a falsifier to each entry saying `ImmuneMemory.load` must return a fresh instance on a non-dict JSON file. It fires on the unchanged target, so `:9894-9903` set both CONFIRMED and `:23661` closed them, with adjudicator "tool" throughout.
- **It contradicts two closed findings:** C0012 and C0017 demonstrate that treating a corrupt file as "start fresh" is the defect. On the folded copy the sweep falsifiers fire on `MemoryIntegrityError`, the refusal that the folded fix raises. Which contract is right is not mine to say.
- **No link to earlier work:** no other entry's corrected copy silences these two falsifiers.
- **Knock-on:** the immune memory line reads "recorded 52 confirmed / 0 rejected"; 2 of class 1's 7 are the declarations. It was written to the simulation's copy, `run/bench/state/immune_memory.json`.
- **Repair:** the cause is the declaration guard I proposed last turn. With it neither entry exists and the sweep has nothing to dispatch, so I propose no second repair.

## The fold is not in the record
- **Where:** `_apply_back_promote` (`reference_runner_v3.py:14105-14159`) keeps its applied and refused lists in memory only. It names a finding in the log only for a gate refusal (`:14139`), and the report has no key about the fold.
- **Order:** the fold (`:23201`) runs before the settle (`:23504`) and the sweep (`:23541`), so entries closed there are never offered.
- **This run:** my replay, and the real function lifted from the runner, both reproduce the working copy byte for byte.
  - 23 fixes folded.
  - 21 refused: 18 because an earlier fold had changed their search text, plus C0016 (no block), C0035 (syntax) and C0037 (suite regressed).
  - 8 closed entries never offered: C0028, C0011, C0041, C0050, C0051, C0052, C0048, C0049.
- **The 50 round entries on the folded copy:**
  - 39 are silent.
  - 6 still fire: C0008 and C0029 (folded fragments that do not cure, from the lost-block defect), C0011 and C0016 (no applicable fix), C0037 (its fix breaks `test_high_confirmed_rate_pulls_rk0_up`), and C0051 (never offered).
  - 5 give no verdict: C0004, C0005, C0007, C0027 and C0030 stop on the corrected code's own `MemoryIntegrityError`.
- **Order cost:** none of the 18 order-refused entries still fires (16 silent, 2 no verdict).
- **Staged target overwritten:** the fold writes to the staged path `~/CDSFL_review_targets/<run>/_memory.py` (`:13580`, `:14150`). That path is the report's `target_file` and is named literally by 44 of 52 registry falsifiers. It now holds the folded source (sha `627990be…`), so re-running the registry falsifiers as recorded gives 8 CONFIRMED, 39 clean and 5 ERROR, where the registry says 52 CONFIRMED.
- **Not affected:** the sweep read the run-tree target. The post-sweep re-probes show no sign of having read the folded copy: 16 of 20 returned "cures", which the folded copy could not give.

## Smaller end facts
- **Key-access advisory:** all 26 lines are in `orchestrator/` (2 in `system_prompt.md`, 24 in my own turn streams). They are the directive's account of Exp 48 and my shell lines; none is in a reply, round file or registry, and neither I nor a seat opened a key.
- **Standing MERGE vote (last turn's defect):** I did not trial the candidate, because it needs the runner imported. Its end harm here is nil: the settle closed C0011 and C0041, and C0041's defect is silent on the folded copy.
- **Catalogue meaning of CLOSED:** it says "a fix was applied and the falsifier stopped firing". The harness's own probe supports that for 38 of 52 entries; the per-entry field says so.

Notes, probes and the fold record as the repair would write it are in `keep/turn_007_*`; `turn_007_notes.md` is the one to open first.

DECISION: GO ON
WHY: The run ended by itself at 01:16:43, converged at round 5 on passes that hold on either count (harness 0, 0, 1; tools 1, 0, 1; limit 2), with the reviewed target unchanged. Nothing is left to hold; what remains is that the end record overstates.
NOTE TO SELF: The run is over; read `keep/turn_007_notes.md` first. If asked again, check only (1) the HIL's answer on the fold record and the declaration guard, (2) that the staged `_memory.py` is still sha `627990be…` and the run-tree target `b468f3e0…`, and (3) that nothing restarted the run (`pgrep -f run_simulated_experiment`).
FOR THE HIL: Repair proposed for the closing fold, to be made after this run. In `_apply_back_promote` (`bench/reference_runner_v3.py:14127` and `:14131`), log the finding id on the two refusals that have none. Where the report is written (`:24091`), add a block with the applied ids, the refused ids each with its reason, the CLOSED entries never offered, and the sha of the reviewed and of the folded source. On this run it names 21 of 21 refusals where today names 2, accounts for 23 + 21 + 8 = 52 of 52 CLOSED entries, and changes no byte of the folded copy. It breaks if built at `:23206`, where it misses the 7 entries closed after the fold. It adds 19 log lines with the word REFUSE, so the watch reports 19 more. Not tried: whether a test pins the report's keys. Separately, for last turn's declaration guard: the closing sweep made both declarations CONFIRMED and CLOSED, on one seat's falsifier whose pass condition is the opposite of what CLOSED C0012 and C0017 demonstrate. The report's "52 demonstrated" is 50 round entries (19 distinct defects) plus those 2.