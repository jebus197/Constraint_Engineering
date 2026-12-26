# CDSFL Current State

Generated: 25 December 2026 08:31 GMT (2026-12-25T08:31:06+00:00)

---

## Git

> **NOT CURRENT TRUTH ONCE ANYTHING IS COMMITTED.** This file was written
> without a commit of its own, after `f562687e`, the "Last commit"
> below, and it still describes that one when a later commit carries it.

- **Branch:** sim/shakedown-2026-09-29
- **Last commit:** `f562687e` batch: a board that carries on, tests that fail only for a fault, and a run that survives a stop
- **Committed:** 2026-12-25 02:02:48 +0000
- **Remote:** up to date with origin/sim/shakedown-2026-09-29
- **Working tree:** DIRTY — uncommitted changes present

Uncommitted files:
- `M bench/tests/test_cy_is_mechanical_2026-12-01.py`
- `M bench/tests/test_recovery_and_saving_are_mechanical_2026-10-11.py`
- `M bench/tests/test_sim_naming_and_integrity_directive.py`
- `M bench/tests/test_the_board_and_suite_are_chunked_2026-11-30.py`
- `M bench/tests/test_the_on_path_partition_binds_2026-11-29.py`
- `M bench/tickets/tickets.jsonl`
- `M bench/tickets/tickets_searches.jsonl`
- `M docs/CURRENT_STATE.md`
- `M experimental_notes/CDSFL_Agent_Operational_Plan.md`
- `M experimental_notes/THE_FIX_LIST_LIVE_2026-12-10.md`
- `M experimental_notes/The_Batch_Before_The_Orchestrator_Run_2026-12-24.md`
- `M experimental_notes/The_Target_Of_The_Orchestrator_Run_2026-12-24.md`
- `M experimental_notes/data/deliberate_breaks_2026-12-23.json`
- `M experimental_notes/data/output_hashes.json`
- `M resources/ONBOARDING.md`
- … and 5 more, not shown (list capped at 15 of 20 — run `git status --porcelain` for the full set)

---

## Tests

**21113 tests collected** at 25 December 2026 08:31 GMT, HEAD `f562687e` + uncommitted working tree (`python3 -m pytest bench/tests/ --co -q`)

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

- `f562687e batch: a board that carries on, tests that fail only for a fault, and a run that survives a stop`
- `91debdb8 sv: handover before the restart, and the recovery documents brought up to date`
- `3b74d49d batch: bound the board, fix C1's churn digest, and adopt a free panel's ratchet`
- `97a8ff35 Make the board's exit code honest, then stop paying for a resume that cannot record`
- `19e69295 sv: the post-landing save, and this board is the pre-B20 launch board`
- `4298de2d Close the disabled-refusal class, build C2, fix the compaction resume, and chunk the board`
- `7642735c Adopt the joint round's fix set: 7 B20 blockers closed, measured not judged`
- `31490832 Clear 26 suite failures, and record the joint round that refuted my own claim`
- `69a1c8ec Run the suite in 83 chunks, fix 2 slow guards at root, and leave 2 ratchets honestly red`
- `eb9d1bf6 Answer the 4 blocking items with 1 on-path predicate, and pay 10 guards`
