# CDSFL Current State

Generated: 30 November 2026 23:51 GMT (2026-11-30T23:51:38+00:00)

---

## Git

> **SNAPSHOT TAKEN IMMEDIATELY BEFORE THE sv COMMIT — NOT CURRENT TRUTH.**
> This file is generated first and committed second, so it cannot describe
> the commit that carries it. Read the block below as follows:
> **"Last commit" is the PARENT** of the commit containing this file, and
> **the uncommitted list is the working tree at snapshot time — it is NOT
> that commit's file list.** The two differ in both directions: sv rewrites
> docs/CURRENT_STATE.md, resources/ONBOARDING.md and resources/RECOVERY.md
> *after* this snapshot, and it stages only whitelisted paths. For the
> commit this file actually lives in and its real contents, run
> `git log -1 --stat -- docs/CURRENT_STATE.md`.

- **Branch:** sim/shakedown-2026-09-29
- **Last commit (the PARENT of the commit containing this file):** `69a1c8ec` Run the suite in 83 chunks, fix 2 slow guards at root, and leave 2 ratchets honestly red
- **Committed:** 2026-11-30 08:26:14 +0000
- **Remote (as of the snapshot, before the sv push):** up to date with origin/sim/shakedown-2026-09-29
- **Working tree at snapshot time:** DIRTY — snapshot-time working tree listed below (NOT the sv commit's file list)

Uncommitted files at snapshot time — the working tree as it stood before the sv commit, NOT that commit's file list:
- `M  bench/confer_maths_panel_2026-09-05.py`
- `M  bench/directives/universal/section_p_shortfalls.json`
- `A  bench/tests/test_a_partial_suite_cannot_be_recorded_2026-11-30.py`
- `A  bench/tests/test_a_refusal_reports_the_live_roster_2026-11-30.py`
- `M  bench/tests/test_additive_standard_2026-09-07.py`
- `M  bench/tests/test_d9_d11_configs_valid_2026-09-05.py`
- `M  bench/tests/test_falsifier_C0036_C0054_conflict_topics_2026-09-10.py`
- `M  bench/tests/test_footline_is_read_from_the_footline_2026-09-17.py`
- `M  bench/tests/test_his_ruling_reaches_the_report_2026-10-19.py`
- `M  bench/tests/test_panel_refuses_a_red_suite_2026-09-20.py`
- `M  bench/tests/test_the_depth_limit_terminates_the_work_2026-11-26.py`
- `M  bench/tests/test_the_manifest_records_the_length_cap_cut_2026-10-14.py`
- `M  bench/tests/test_the_reminder_measurement_holds_2026-11-14.py`
- `M  bench/tests/test_this_batchs_producers_execute_2026-11-30.py`
- `M  bench/tickets/sv_completions.jsonl`
- … and 84 more, not shown (list capped at 15 of 99 — run `git status --porcelain` for the full set)

---

## Tests

**19510 tests collected** at 30 November 2026 23:51 GMT, HEAD `69a1c8ec` + uncommitted working tree (`python3 -m pytest bench/tests/ --co -q`)

This is a COLLECTION count, not a pass count, and it says nothing about whether the run was offline. Quote it only with the timestamp and commit above. The total is not stable: `bench/tests/test_immune_memory_consumption.py` parametrises over the timestamped run directories under `bench/logs/`, so it grows whenever an experiment archives, and new test files land between saves.

For a pass count, run the suite offline and record the result with its own date and command: `python3 -m pytest bench/tests/ -q --netguard-strict`. The suite is offline by default via `bench/tests/conftest.py`; see docs/REPRODUCING.md. Figures labelled "non-network" before 2026-07-31 were hand-curated exclusions and included live model dispatch — do not quote them as offline results.

---

## Latest Experiment

- **Experiment:** exp55_v3_control (#55)
- **Status:** INCOMPLETE
- **Topology:** star
- **Target:** `bench/cdsfl_registry/targets/control_two_distinct_defects.md`
- **Rounds:** 1
- **Total findings:** 10
- **Gamma:** 0.0000
- **Models:** CC2, ChatGPT, Codex, DeepSeek, Gemini
- **Per model:**
  - ChatGPT: 2
  - Gemini: 2
  - Codex: 2
  - DeepSeek: 2
  - CC2: 2
- **Logs:** `/Users/georgejackson/Developer_Projects/Constraint_Engineering/bench/logs/exp55_v3_control_20260823T153955Z`

---

## Recent Commits

- `69a1c8ec Run the suite in 83 chunks, fix 2 slow guards at root, and leave 2 ratchets honestly red`
- `eb9d1bf6 Answer the 4 blocking items with 1 on-path predicate, and pay 10 guards`
- `981159f2 Close the batch the closing board refused: 2 panel rounds rescued from an ignored directory, and the domain cut given a real effect record`
- `856dd3a6 Break the Stop loop, triage every open ticket, and land the launch route`
- `e6c55081 Clear the 10 guards that refused batch 17's board`
- `b968c85c batch 14+15: the durations retention block's first live pass, a free panel round whose findings were tested before adoption, and 6 entries closed across all 3 surfaces`
- `15e5f283 batch 13: the cy gate's live shape, the board-policy panel record, and the derived files that refused a board`
- `fa687fda batch 12: B212 closed at 0 of 837, and 2 panel proposals adopted after testing`
- `40b00160 batch 11: the joint panel round, and 2 of this project's own recorded claims refuted by it`
- `7e1cbb0b batch 9: B211 closed across all 3 surfaces`
