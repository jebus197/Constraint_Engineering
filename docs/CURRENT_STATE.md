# CDSFL Current State

Generated: 26 December 2026 11:47 GMT (2026-12-26T11:47:35+00:00)

---

## Git

> **NOT CURRENT TRUTH ONCE ANYTHING IS COMMITTED.** This file was written
> without a commit of its own, after `a7761e96`, the "Last commit"
> below, and it still describes that one when a later commit carries it.

- **Branch:** sim/shakedown-2026-09-29
- **Last commit:** `a7761e96` docs: the merge to main is marked as done, and 2 tests follow the new shape of the history
- **Committed:** 2026-12-26 11:21:18 +0000
- **Remote:** up to date with origin/sim/shakedown-2026-09-29
- **Working tree:** DIRTY — uncommitted changes present

Uncommitted files:
- `M experimental_notes/data/output_hashes.json`
- `M resources/MEMORY_EXCLUSIONS.md`
- `M resources/RECOVERY.md`

---

## Tests

**21230 tests collected** at 26 December 2026 11:47 GMT, HEAD `a7761e96` + uncommitted working tree (`python3 -m pytest bench/tests/ --co -q`)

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

- `a7761e96 docs: the merge to main is marked as done, and 2 tests follow the new shape of the history`
- `b769ac2b Merge branch 'sim/shakedown-2026-09-29': the simulated experiments are complete`
- `c20b2850 batch: the orchestrator run B20 is complete and analysed, and what it found waits as a list of repairs`
- `13251a8c evidence: the orchestrator run B20 is stored whole, with the scripts behind its analysis`
- `f56f3c40 batch: the orchestrator run works under CDSFL alone, and every reviewer's test reaches its own finding`
- `8e84af8e suite: the approved full suite run is green, and 7 test files were repaired before it`
- `f562687e batch: a board that carries on, tests that fail only for a fault, and a run that survives a stop`
- `91debdb8 sv: handover before the restart, and the recovery documents brought up to date`
- `3b74d49d batch: bound the board, fix C1's churn digest, and adopt a free panel's ratchet`
- `97a8ff35 Make the board's exit code honest, then stop paying for a resume that cannot record`
