# CDSFL Current State

Generated: 7 December 2026 16:56 GMT (2026-12-07T16:56:06+00:00)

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
- **Last commit (the PARENT of the commit containing this file):** `4298de2d` Close the disabled-refusal class, build C2, fix the compaction resume, and chunk the board
- **Committed:** 2026-12-07 13:17:50 +0000
- **Remote (as of the snapshot, before the sv push):** up to date with origin/sim/shakedown-2026-09-29
- **Working tree at snapshot time:** DIRTY — snapshot-time working tree listed below (NOT the sv commit's file list)

Uncommitted files at snapshot time — the working tree as it stood before the sv commit, NOT that commit's file list:
- `M  bench/tickets/sv_completions.jsonl`
- `M  bench/tickets/tickets.jsonl`
- `M  bench/tickets/tickets_searches.jsonl`
- `M  docs/CURRENT_STATE.md`
- `A  experimental_notes/Pre_B20_Landing_Board_2026-12-07.md`
- `M  experimental_notes/data/output_hashes.json`
- `M  resources/MEMORY_EXCLUSIONS.md`
- `M  resources/ONBOARDING.md`
- `M  resources/RECOVERY.md`

---

## Tests

**19979 tests collected** at 7 December 2026 16:56 GMT, HEAD `4298de2d` + uncommitted working tree (`python3 -m pytest bench/tests/ --co -q`)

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

- `4298de2d Close the disabled-refusal class, build C2, fix the compaction resume, and chunk the board`
- `7642735c Adopt the joint round's fix set: 7 B20 blockers closed, measured not judged`
- `31490832 Clear 26 suite failures, and record the joint round that refuted my own claim`
- `69a1c8ec Run the suite in 83 chunks, fix 2 slow guards at root, and leave 2 ratchets honestly red`
- `eb9d1bf6 Answer the 4 blocking items with 1 on-path predicate, and pay 10 guards`
- `981159f2 Close the batch the closing board refused: 2 panel rounds rescued from an ignored directory, and the domain cut given a real effect record`
- `856dd3a6 Break the Stop loop, triage every open ticket, and land the launch route`
- `e6c55081 Clear the 10 guards that refused batch 17's board`
- `b968c85c batch 14+15: the durations retention block's first live pass, a free panel round whose findings were tested before adoption, and 6 entries closed across all 3 surfaces`
- `15e5f283 batch 13: the cy gate's live shape, the board-policy panel record, and the derived files that refused a board`
