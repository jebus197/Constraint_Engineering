Round 2 is sound and the run can go on. The guard-word defect, on record as pf:93ec621daba0, has now cost a real finding a round of confirmation, and the candidate repair on record misses one of the six cases.

## Round 2 checks

- **Reviewers:** all 6 answered about `_memory.py` in 109 to 246 s. The 12 findings in `round_02.json` match registry entries `C0031`–`C0042` and the console's "12 novel / 12 raw, 42 total". No fix blocks were lost this round.
- **Falsifiers:** I re-ran the 12 as-filed falsifiers on a private copy and got 11 CONFIRMED and 1 ERROR, as the harness did. Its "12 CONFIRMED, 1 -> HIL" appears to count `C0011` again, the one entry left CONFIRMED rather than CLOSED. The discrimination control passed on 11 of 11.
- **Integrity:** the pristine target, working copy, panel copy and staged copy are byte-identical (00:34). CONTESTED is 0, there is no `*_hil_*.json`, and `hil_should_pause` is false.
- **Novelty, both counts as promised:** the harness reads [8, 1, 0] and the tool matrix [9, 5, 3]. For round 2 the tools find three distinct defects: `C0032`/`C0035`, `C0036` and `C0037`. Of the 12 round-2 co-discovery links, 8 are contradicted both ways. The immune log itself calls 12 of 12 duplicates "a broken discriminator, not depletion", then keeps all 12 locked. Rounds 0 to 2 lie before the earliest stop round, so none of this has entered the three-in-a-row window.
- **Feedback built on those links:** DeepSeek-SIM was told to differentiate or withdraw `C0035`, `C0036` and `C0038`, and to recalculate `C0037` on "z3: VERIFIED_FALSE: 312.0 > 0.5", where 312 is a line number. It withdrew all four in prose. Withdrawals are a metric only (`reference_runner_v3.py:17910-17974`), so nothing left the registry.

## The guard-word rule (`bench/falsifier_verify.py:1634-1636`)

- **What happened to `C0036`:** its assertion message reads "FALSIFIED: 'exp47 ' bypassed the duplicate guard", so the reader returned ERROR. The ladder then ran 6 rungs from 00:27:03 to 00:32:45 and resolved none. The entry was left UNCONFIRMED and "deferred (never assessed)", with `hil_reason` "the instrument never ran" — it had run.
- **What I can and cannot see of the ladder:** only the last rung's falsifier is kept (`reference_runner_v3.py:9213`, `:9234`). It also says "duplicate guard" and also read ERROR. Why the other 5 rungs failed is not on record.
- **Round 3 rescued it by the harness's own path:** all 6 seats sent a `FALSIFIER: C0036` block. The console says "cleared 3, no verdict 3; resolved in-round: C0036". My re-run agrees seat by seat: Fable, Codex and CC2 CONFIRMED; Gemini, DeepSeek and ChatGPT ERROR. Each of those three has "guard" on the AssertionError line and goes quiet on the corrected copy.
- **Census of this run:** 53 distinct falsifiers are on record and 6 hit the word rule. All 6 fire on the unchanged target and go quiet on a corrected copy; none was an environment guard. This is every hit in this run, not a sample, so it carries no interval. "guard" occurs 11 times in the target.

## Repair trial

I tried three repairs with the real `_read_verdict` on all 53 falsifiers, plus 6 falsifiers written to break them (`keep/turn_004_guard_repair_trial.py`).

| Repair | Real demonstrations corrected | Environment guards kept as ERROR (of 4) | How it breaks |
|---|---|---|---|
| A: FALSIFIED token on the assert line exempts (on record) | 5 of 6 | 3 | Misses ChatGPT-SIM's message, which has no token; confirms "FALSIFIED setup failed" |
| B: the word must lead the message | 6 of 6 | 1 | Confirms 3 of 4 environment guards — rejected |
| D: second look on the corrected copy | 6 of 6 | 4 | Confirms a falsifier that asserts its own patch text under a "setup" message |

D's sixth case is `C0017`, counted from turn 2's measurement rather than run in this trial. D's break is a class the discrimination control already passes today for any falsifier without the word.

## Round 3 so far

- All 6 seats replied in 71 to 169 s. Only DeepSeek-SIM filed findings, 2 of them (44 total).
- One of the two is a re-filing of `C0036` with a guard-word falsifier, registered as a new entry.
- The gate shows "1 -> HIL" again; I expect it is that re-filing but have not confirmed it. The ladder is two rungs down without a resolve.
- The watch's "corrected copy REFUSED C0036 from …" lines are harmless: the entry keeps DeepSeek-SIM's copy, which silences all 6 in-round falsifiers.
- Round 3's raw count is 2, so it cannot pass the gate on a count the tools put above the limit of 2.

DECISION: GO ON
WHY: All 6 reviewers answered about the file, my re-runs match the harness (11 CONFIRMED and 1 ERROR in round 2; 3 cleared and 3 no-verdict in round 3), the target copies are byte-identical, and nothing is contested or paused. The one finding the guard-word rule misread, `C0036`, was confirmed in round 3 on executed evidence, and no round inside the convergence window has yet been counted.
NOTE TO SELF: Read `keep/turn_004_notes.md` first and run the 6 probes listed at its top once `runner_state.json` shows `completed_round` 3. Check: (1) `C0036` is CONFIRMED in the state, and which of `C0043`/`C0044` is its twin, with its verdict and the ladder seconds spent; (2) round-3 novelty, harness against tools, `gate_history[3]`, and the "Convergence:" and "γ-alt:" lines; (3) whether the twin is re-filed again in round 4; (4) "withdrawn N" above 0 in the "in-round falsifiers EXECUTED" line (order hazard at `reference_runner_v3.py:17861`/`:17889`); (5) `cmp` of the 3 target copies and any `*_hil_*.json`. HOLD before round 5 ends if rounds 3 and 4 pass the gate on a count the tools put above 2.
FOR THE HIL: Repair proposed in place of the candidate on record as pf:93ec621daba0, to be made after this run. When `_read_verdict` returns ERROR through the word rule (`bench/falsifier_verify.py:1634-1636`) and the entry holds a corrected copy, run the same falsifier on that copy; quiet there means CONFIRMED, otherwise the ERROR stands. On this run it corrects 6 of 6 misread demonstrations and keeps 4 of 4 environment guards as ERROR, where the recorded candidate corrects 5 of 6 and confirms 1 guard. It breaks on a falsifier that asserts its own patch text under a "setup" message. It needs the reader to say why it returned ERROR, and it rests on this run's 6 cases, so it needs the archive before it is trusted.