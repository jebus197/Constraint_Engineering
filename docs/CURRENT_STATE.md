# CDSFL Current State

Generated: 24 November 2026 10:58 GMT (2026-11-24T10:58:01+00:00)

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
- **Last commit (the PARENT of the commit containing this file):** `b968c85c` batch 14+15: the durations retention block's first live pass, a free panel round whose findings were tested before adoption, and 6 entries closed across all 3 surfaces
- **Committed:** 2026-11-24 02:31:08 +0000
- **Remote (as of the snapshot, before the sv push):** ahead of origin/sim/shakedown-2026-09-29 by 1
- **Working tree at snapshot time:** DIRTY — snapshot-time working tree listed below (NOT the sv commit's file list)

Uncommitted files at snapshot time — the working tree as it stood before the sv commit, NOT that commit's file list:
- `A  bench/tests/test_no_memory_is_unreachable_2026-11-24.py`
- `M  bench/tests/test_the_both_nets_census_decides_2026-11-23.py`
- `A  bench/tests/test_the_cited_key_producer_runs_2026-11-24.py`
- `A  bench/tests/test_the_index_heading_split_binds_2026-11-24.py`
- `A  bench/tests/test_the_out_of_tree_ladder_binds_2026-11-24.py`
- `A  bench/tests/test_the_split_originals_amendment_binds_2026-11-24.py`
- `M  bench/tickets/sv_completions.jsonl`
- `M  bench/tickets/tickets.jsonl`
- `M  bench/tickets/tickets_searches.jsonl`
- `M  docs/CURRENT_STATE.md`
- `A  experimental_notes/Batch16_The_Guard_That_Wrote_To_Its_Own_Subject_2026-11-24.md`
- `M  experimental_notes/CDSFL_MASTER_TASK_LIST.md`
- `A  experimental_notes/Panel_Round_B14_B17_JOINT_2026-11-24_FULL_RECORD.md`
- `A  experimental_notes/Panel_Round_Batch16_2026-11-24_FULL_RECORD.md`
- `M  experimental_notes/data/morning_report_decisions.json`
- … and 58 more, not shown (list capped at 15 of 73 — run `git status --porcelain` for the full set)

---

## Tests

**18699 tests collected** at 24 November 2026 10:58 GMT, HEAD `b968c85c` + uncommitted working tree (`python3 -m pytest bench/tests/ --co -q`)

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

- `b968c85c batch 14+15: the durations retention block's first live pass, a free panel round whose findings were tested before adoption, and 6 entries closed across all 3 surfaces`
- `15e5f283 batch 13: the cy gate's live shape, the board-policy panel record, and the derived files that refused a board`
- `fa687fda batch 12: B212 closed at 0 of 837, and 2 panel proposals adopted after testing`
- `40b00160 batch 11: the joint panel round, and 2 of this project's own recorded claims refuted by it`
- `7e1cbb0b batch 9: B211 closed across all 3 surfaces`
- `58aeab06 batch 8: B211's checker had a false positive on first use, now fixed`
- `a45ebbee batch 7: B208 closed -- its falsifier was RUN and it found a live defect`
- `99852130 batch 6: B211 built -- the pre-board evidence now knows if the tree moved`
- `2141c1a8 batch 5: B207 and B210 closed across all 3 surfaces, B211's status corrected`
- `41352fac sv: batches 1-4 landed, the panel chose B209's key, 5 instrument defects recorded`
