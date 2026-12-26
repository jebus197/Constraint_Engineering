## Turn 5: round 3 is judged and sound; round 4 is at the gate; one new defect found, not yet harmful

**The 5 watch lines are harmless.** In round 3 every seat was asked for a runnable falsifier for `C0036`, and 5 of them also offered a corrected copy. The harness kept the owner's copy (DeepSeek-SIM's) and refused the other 5. The same 5 refusals recurred at 00:53:12 for `C0043`, for the same reason.

**Round 3 functions as expected.**
- **Replies:** 6 of 6 answered in 71–169 s, all about `_memory.py`.
- **Agreement:** 2 findings, the same in `round_03.json`, the console ("2 novel / 2 raw, 44 total") and the registry (`C0043`, `C0044`).
- **Registry after round 3:** 40 CLOSED, 3 CONFIRMED, 1 UNCONFIRMED, 0 contested. No pause file. The 3 target copies were byte-identical at 00:54.
- **`C0036`:** now CLOSED on executed evidence.

**Both counts, as agreed (pf:cc082a478547).** The gate limit is 2.

| Round | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| Harness novelty | 8 | 1 | 0 | 0 |
| Tool-distinct defects | 9 | 5 | 3 | 1 |

The state gate passed round 3, the first of the 3 it needs, and the gamma gate already reads HARDENED_CONVERGED. The tools put round 3 at 1 (`C0044`, where `pi_mem("1")` misses the int key), so that pass is sound on either count.

**Round 4 so far.**
- **Replies:** 6 of 6 in 44–305 s, about the file. 3 raw findings, 47 total.
- **Novelty:** one of the 3 is DeepSeek-SIM re-filing the whitespace-id defect a third time (it will be `C0045`). The tool count therefore cannot exceed 2, and round 4 cannot pass on a wrong count.
- **Gate:** "5 CONFIRMED, 0 REFUTED, 0 -> HIL", so no ladder this round.
- **In-round falsifiers for `C0043`:** the harness cleared 3 and gave no verdict on 3; `C0043` is now CLOSED.
  - 2 of the no-verdicts are the guard-word rule again (`bench/falsifier_verify.py:1634`): Fable-SIM and ChatGPT-SIM wrote "bypassed duplicate guard" on the assert line, and both go quiet on the corrected copy. The census is now 8 hits, 8 real demonstrations.
  - The third is a fair ERROR. Codex-SIM's block opens `_memory.py` by relative path, which raises `FileNotFoundError` in an empty folder. I infer that the harness folder lacks the file; I did not run it there.

**The re-filing loop cost time, not correctness.** Asked for `FALSIFIER: C0036`, DeepSeek-SIM answered with a whole finding headed `FINDING_ID: C0036`, which the harness registered as new entry `C0043`. Its falsifier said "guard", so it got ERROR and a 6-rung ladder (00:40:11 to 00:45:13, 0 resolved). The harness links `C0043` to `C0036` and the tools support that link, so it never counted as new.

**New defect: one model's vote is passed with tool authority.**
- **Where:** `_verification_step`, `bench/reference_runner_v3.py:15452-15456`. It calls `registry.resolve(finding_id, "CONFIRMED", round_idx)`, which takes the default `adjudicator="tool"` (`:3839`). CONFIRMED is tool-only (`:2870-2873`). It then counts `confirmed += 1` without reading what `resolve` did.
- **Why it is live here:** this simulation switches the step on from round 2 (`bench/tools/run_simulated_experiment.py:998`).
- **What happened in this run:** CC2-SIM voted CONFIRM at 0.97 on `C0036` (round 2) and `C0043` (round 3). Both had a falsifier verdict of ERROR, so the equipment-failure guard inside `resolve` turned each vote into OPEN → UNCONFIRMED. No finding was confirmed by a vote.
- **Record disagreement:** `report_so_far` says `confirmed=1, total_resolved=1` for both rounds, where the registry has UNCONFIRMED.
- **Not reached so far:** my trial with the real `resolve` (`keep/turn_005_cc2v_vote_trial.py`) shows that any other verdict (none, REFUTED, INTEGRITY_VIOLATION, NON_DISCRIMINATING) lands as "CONFIRMED by tool". A critical finding whose own falsifier REFUTED it would stop being counted by `open_crit_high_count` (`:4044`) in the same round the gate is read. This run has no such entry: all 44 carry falsifier code, every gate line says 0 REFUTED, and both criticals are CLOSED on confirmed falsifiers.
- **Repair and its break:** passing `adjudicator="model"` always is the obvious fix, and it breaks. An ERROR entry then becomes CORROBORATED and is no longer offered under UNRESOLVED (`:4877`), the route that resolved `C0036` and `C0043` on executed evidence. The repair below keeps that route.

DECISION: GO ON
WHY: Round 3's gate pass is sound on either count (harness 0, tools 1, limit 2), and round 4 has 3 raw findings of which one is a known twin, so it cannot pass on a wrong count either. All 6 reviewers answered about the file in both rounds, the target copies are byte-identical, nothing is contested or paused, and the CC2v vote has confirmed nothing in this run.
NOTE TO SELF: Read `keep/turn_005_notes.md` first and be fast: the run can converge at the end of round 5, a few minutes after `round_04.json` lands. Run `keep/turn_003_tool_components_probe.py` then `keep/turn_005_cc2v_vote_trial.py` (any "ALARM" line in a round that counts toward the 3 in a row means HOLD). Count the raw findings in the `r5_*` replies: if raw ≤ 2, or ≤ 3 with one a re-filed twin, the pass is sound. Then check `gate_history[4]`, whether DeepSeek-SIM re-files again, "withdrawn N", `cmp` of the 3 target copies, and at convergence the closing sweep and the final report.
FOR THE HIL: Repair proposed for `_verification_step` (`bench/reference_runner_v3.py:15452-15456`), to be made after this run. Pass `adjudicator="model"` on a CC2v CONFIRM, so the vote lands as CORROBORATED, except where the entry's falsifier verdict is ERROR or UNTOOLABLE; there keep today's call, so the entry still lands UNCONFIRMED and is still offered under UNRESOLVED. Count confirmed, corroborated and unconfirmed from the status the entry holds after the call. On this run it changes no status and corrects the 2 report lines that say `confirmed=1`. Not trialled: what `_update_finding_statuses` then does with a vote-corroborated entry (`:6246`), and whether `test_cc2v_is_held_constant_across_arms_2026-09-09.py` pins today's status.