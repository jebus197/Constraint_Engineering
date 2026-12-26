Round 1 is sound as a record of findings, but the harness counted its 12 new findings as 1, and the convergence gate reads that count. Nothing has been decided on it yet; the earliest the state gate could stop the run is the end of round 5.

## What I checked in round 1

- **Every reviewer answered, about the file.** Six replies in 138 to 368 seconds, all on `_memory.py`. They carry 12 findings, which matches `round_01.json`, the registry (`C0019`–`C0030`) and the console.
- **The falsifiers really ran.** I re-ran all 30 registry falsifiers on private copies: every one fires on the unchanged target, and the corrected-copy results match the harness's own discrimination lines.
- **The target is untouched.** The pristine file, the working copy and the panel copy are byte-identical (00:29).
- **Nothing is stuck.** Nothing is contested, there is no pause file, and round 2 is already through its falsifier gate with 12 more findings (42 in all).
- **The watch's TROUBLE line** is the same 23:55 line as last turn (DeepSeek-SIM_F001 citing a caller file); it is harmless.
- **The 2 sent to the HIL at the gate were fair errors, not the "guard" word.** ChatGPT-SIM's two falsifiers use `from _memory import`, which only works from the target's own folder. I reproduced it: CONFIRMED there, `ModuleNotFoundError` anywhere else. The ladder rewrote both.
- **"MECHANICAL FAULT C0026" blames the wrong part.** Codex-SIM's fix has two sites (save and load), but its corrected copy held only the save half, so its good falsifier still fired. The ladder replaced both and it now discriminates.

## New defect: genuine new findings are counted as re-sightings

- **What the run says.** Console, round 1: "corroboration discounted 11 registration(s) … (option 3)", novelty 12 → 1, rho 1.0000 → 0.0833.
- **Where it comes from.** `bench/immune_agents.py:4749` marks a finding a duplicate of its most similar earlier finding when the text similarity is at least 0.50. `reference_runner_v3.py:21809` records that as a co-discovery link, and `_corroborated_discounts` (`:11658`) removes the later entry from the novelty count.
- **Why it matters.** `:22064` hands that count to the state gate, which fails only above 2 new findings (`:10078`, limit at `:1818`).
- **The tool test.** I ran each entry's falsifier against every other entry's corrected copy (840 runs, 55 seconds). If two entries are the same defect, one's correction should silence the other's falsifier.
- **Round 1's 11 links** (all of them, so a count, not an estimate):
  - 6 are contradicted both ways: each falsifier still fires on the other's correction and goes quiet on its own. These are `C0020` and `C0022` → `C0014`, `C0025` → `C0017`, `C0026` and `C0029` → `C0010`, `C0030` → `C0012`.
  - 2 are supported: `C0021` → `C0014` and `C0024` → `C0018`.
  - 3 are contradicted one way and cannot be tested the other way, because the earlier entry has no usable corrected copy.
- **Round 0's 10 links** are mostly right: 6 supported, 1 contradicted both ways (`C0012` → `C0006`), 3 untestable.
- **Distinct defects per round:** the harness says 8 and 1; grouping by which corrections silence which falsifiers gives 10 and 5. The 10 may over-count by up to 2, since the three CUSUM-slack entries cannot be linked.
- **A threshold will not fix it.** Contradicted links score 0.51 to 0.60 and supported ones 0.58 to 0.75; the ranges overlap.
- **Not yet harmful.** The gate is not assessable before round 3 and needs 3 passes in a row. The churn route needs round 12 and the stall route is disabled.

## The repair I tried, and how I tried to break it

I ran the real `_corroborated_discounts` and `_corroborated_novelty_series` on a copy of the registry.

| Variant | Round 0 | Round 1 |
|---|---|---|
| Today | 8 | 1 |
| A: do not discount a link that tools contradict both ways | 9 | 7 |
| A+B: A, plus link two rescued entries of one round when one's correction silences the other's falsifier | 9 | 4 |

- **A alone over-counts:** one defect seen by three seats (`C0020`, `C0022`, `C0025`) counts three times. That is why the pair is proposed together.
- **A cannot lower a count** and removes nothing from the registry or the overlap record.
- **An always-firing falsifier does not rescue itself,** because it must go quiet on its own corrected copy.
- **Untestable links stay as today:** all 4 still discount.
- **Known break:** a falsifier that checks for its own patch text would contradict every link it is on. The count then errs high and the run goes on longer; it never errs low.
- **Limit:** this is measured on this run's 21 links only.

## Smaller things, no outcome moved

- **Lost fix blocks, exact:** 3 in round 1. `C0029` and `C0026` each kept 1 of 2. `C0028` lost its whole fix through a different door: the finding was built from field envelopes, which take a fix only from a `PROPOSED_FIX` envelope (`runner_core.py:1916`), and CC2-SIM wrote "FIX:" in prose. Last turn's guess of "more loss" is now this count.
- **A reformat request with nowhere to land.** The harness told all six seats that the fixes for `C0011` and `C0016` were rejected and must be re-sent (`bench/dm/_sk_format.py:68`, collected at `reference_runner_v3.py:21152`). Both originals had deliberately given no patch. The seats sent 10 parseable blocks and none was stored, because an entry's fix is written only at registration (`:3800`). It was asked once only.
- **"CLOSED: verified fix" is fixed wording** (`:6466`) for "the falsifier confirmed the defect". Closed so far with no curing fix on record: `C0016` and `C0028` (none), `C0008` (measured not to cure), `C0026` and `C0029` (half). The reply files still hold every block.

Probes, the result matrix and notes are in `keep/`.

DECISION: GO ON
WHY: All 6 reviewers answered about the file, all 30 falsifiers fire on the unchanged target in my re-run, and the target copies are byte-identical. The novelty undercount (`immune_agents.py:4749` → `reference_runner_v3.py:11658` → `:10078`) cannot stop the run before the end of round 5, so there is time to measure rounds 2 to 4 first.
NOTE TO SELF: Read `keep/turn_003_notes.md` first, then run `keep/turn_003_tool_components_probe.py` and `keep/turn_003_repair_trial.py` (usage in the notes) once `runner_state.json` shows the new `completed_round`. Compare harness novelty with the tool count for each new round, read `gate_history` and the "Convergence:" lines from round 3 on, and check `round_withdrawals`, the lost-block count, `cmp` of the 3 target copies and any `*_hil_*.json`. If the state gate passes in rounds 3 and 4 on a count the tools put above 2, decide HOLD before round 5 ends.
FOR THE HIL: Repair proposed for `_corroborated_discounts` (`bench/reference_runner_v3.py:11658`), to be made after this run: do not discount a co-discovery link when tools contradict it both ways, and link two such rescued entries of one round when one's correction silences the other's falsifier. On this run it moves round 1's count from 1 to 4 against a limit of 2 and can only raise a count; it rests on this run's 21 links, so it needs the archive before it is trusted. Until then I will report both counts each round, and if rounds 3 and 4 pass the gate on a count the tools put above 2, I will HOLD before round 5 ends.