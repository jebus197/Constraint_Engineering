# Orchestrator-SIM, turn 5 (2026-12-26 00:46 -> 00:56 UTC) — round 3 judged, round 4 replies in; measured, not assumed
RUN=/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_sim.orchestrator_sim_20261225T234012Z/run
LOGS=$RUN/bench/logs/orchestrator_sim_20261225T234012Z
BE FAST NEXT TURN: the state gate passed in round 3 (1 of 3); the gamma gate already says HARDENED_CONVERGED. If rounds 4 and 5
pass, the run converges at the END OF ROUND 5, about 5-10 min after round_04.json lands. Do these 3 first, in this order:
  python3 -I -B keep/turn_003_tool_components_probe.py $RUN $LOGS    # last line "per round": harness novelty vs tool-distinct
  python3 -I -B keep/turn_005_cc2v_vote_trial.py $RUN $LOGS          # bottom lines: any "ALARM" = a vote stood as a tool verdict
  grep -n "Convergence:\|convergence HELD\|γ-alt\|in-round falsifiers\|falsifier gate\|routing:" $LOGS/console.log | tail -12
Other probes (only if time): turn_004_guard_word_ladder_probe.py, turn_004_inround_reattach_probe.py <round>,
turn_004_guard_repair_trial.py, turn_002_fix_truncation_probe.py, turn_003_repair_trial.py (usage in turn_004_notes.md).
pgrep -fl prints 85 KB (the prompts are in the command lines) and `pgrep -f reference_runner_v3` matches my own shell, so it
proves nothing. Runner alive = cy_pulse.json "pid_alive": true (pid 59404, watch 59609) + console.log still growing.
SHORTCUT FOR THE HOLD RULE: count the new findings in the r5_*.json replies (FINDING_ID lines / "DISCOVERY" sections, and the
console "Registry: N novel / N raw" line). If raw <= 2, or raw <= 3 with one a re-filed twin, the tool-distinct count cannot
exceed the limit 2 and the round's pass is sound on either count: no HOLD needed for the novelty undercount. Round 3 raw 2, round 4 raw 3
(one the twin). Round 4 gate line 00:54:02: "5 CONFIRMED, 0 REFUTED, 0 -> HIL" (no ladder this round).

## Round 3 (do not re-investigate)
- 6/6 replied (71-169 s), all about _memory.py. 2 findings (both DeepSeek-SIM) = round_03.json = C0043, C0044 = console "2 raw, 44 total".
- State after r3: 40 CLOSED, 3 CONFIRMED (C0011, C0041, C0044), 1 UNCONFIRMED (C0043). CONTESTED 0. No *_hil_*.json. Targets identical 00:46.
- Novelty per round: harness [8, 1, 0, 0]; tool-distinct [9, 5, 3, 1]; repair A [9, 7, 7, 1]; A+B [9, 4, 3, 1].
  r3 tool-distinct = C0044 (pi_mem("1") misses the int key), discounted on a link to C0014 that tools contradict both ways.
  Tool count 1 <= limit 2, so ROUND 3's GATE PASS IS SOUND ON EITHER COUNT. gate_history [F, F, F, T].
  "Convergence: Gate passed this round but not 3 consecutive"; "γ-alt: HARDENED_CONVERGED ..."; "convergence HELD OPEN".
- C0043 = the re-filing of C0036 ("FINDING_ID: C0036" in DeepSeek's r3 reply -> new entry, alias DeepSeek-SIM_C0036). Its falsifier
  said "duplicate guard" -> ERROR (word rule) -> ladder 6 rungs, 00:40:11 -> 00:45:13 (302 s), 0 resolved -> UNCONFIRMED.
  The harness links it to C0036 (sim 0.67) and tools SUPPORT that link. Not gating (residual queue, RK-PROOF advisory).
- Feedback told DeepSeek-SIM that C0044 (its F009) duplicates Fable-SIM_F003; in r4 it wrote "WITHDRAW" for it in prose (no
  "WITHDRAW Cnnnn:" form, so nothing recorded). C0044 is tool-CONFIRMED, which the closing sweep protects (:9989-9993). Check it stays.
- Lost fix blocks, new findings only: r3 0. (The probe's r3 "lost" rows are fixes re-offered for C0036, which already has one.)

## NEW DEFECT D — the CC2v step passes one model's vote with TOOL authority; its report counts what did not happen
- bench/reference_runner_v3.py:15452-15456 (`_verification_step`): `registry.resolve(finding_id, "CONFIRMED", round_idx)` takes the
  default adjudicator="tool" (:3839). CONFIRMED is tool-only (:2870-2873), and resolve's own comment (:3875-3881) says a caller
  relaying an attestation passes adjudicator="model". The DUPLICATE branch of the same function was fixed for "NO VOTING" (:15467);
  CONFIRM and REJECT were not. Then `confirmed += 1` (:15456) without reading what resolve did.
- This sim turns the step on from round 2 (bench/tools/run_simulated_experiment.py:998, default 6 at :2001) "so the stage is exercised".
- IN THIS RUN: 2 calls (the "[CC2-SIM] 585 chars, 26s" and "165 chars, 19s" console lines after "[feedback]"). r2: CONFIRM C0036 @0.97;
  r3: CONFIRM C0043 @0.97. Both entries had falsifier verdict ERROR, so the equipment-failure guard inside resolve (:3922-3934) turned
  the vote into OPEN -> UNCONFIRMED "by runner" and wrote the hil_reason "the instrument never ran". NO finding was confirmed by a vote.
  The record disagrees with the registry 2 of 2: report_so_far.rounds[n].verification says confirmed=1, total_resolved=1.
- Side effect that HELPED: UNCONFIRMED is the only status build_summary offers under UNRESOLVED (:4877), and the gate itself leaves an
  ERROR'd sub-critical OPEN (:8429-8434). So the "FALSIFIER: C0036 / C0043" ask that resolved both on executed evidence was reached
  only through this vote. A repair must not remove that.
- Trial keep/turn_005_cc2v_vote_trial.py (real resolve + constants, by AST; entry C0043 reset to OPEN):
    falsifier verdict ERROR/UNTOOLABLE : today UNCONFIRMED | R1 CORROBORATED | R2 UNCONFIRMED
    '' (no falsifier), NON_DISCRIMINATING, INTEGRITY_VIOLATION, REFUTED, TIMEOUT : today CONFIRMED by tool | R1, R2 CORROBORATED
    A critical its own falsifier REFUTED stays OPEN after the gate (:8400-8436) and blocks via open_crit_high_count (:4044);
    today a CC2v CONFIRM makes it CONFIRMED, which that count does not see, in the same round the gate is read. R2: CORROBORATED, counted.
  R1 = always adjudicator="model": BREAKS — an ERROR entry becomes CORROBORATED and is no longer offered under UNRESOLVED.
  R2 = adjudicator="model" except when the entry's falsifier verdict is an equipment failure (today's call kept), and count
       confirmed/corroborated/unconfirmed from the status the entry holds after the call. Not trialled: _update_finding_statuses on a
       CORROBORATED entry (:6246, :6274, :6406) — a vote-corroborated entry with a fix can go on to CLOSED there; that path exists
       today for panel CONFIRM votes, R2 does not add it. test_cc2v_is_held_constant_across_arms_2026-09-09.py may pin today's status.
- NOT REACHED in this run so far: all 44 entries carry falsifier code, every gate line says "0 REFUTED", the 2 criticals (C0012,
  C0017) are CLOSED on CONFIRMED falsifiers. It would need a critical with a REFUTED falsifier, or a finding with no falsifier.
  WATCH each round with the trial's bottom lines. If an ALARM line appears in a round that counts toward the 3 in a row -> HOLD.

## Round 4 as last seen (00:53) — CHECK FIRST NEXT TURN
- 6/6 replied (44-305 s), all about _memory.py. Registry "3 novel / 3 raw, 47 total": DeepSeek-SIM re-filed the twin AGAIN
  ("FINDING_ID: C0043", this time with a word-free falsifier), CC2-SIM F001 (load() drops _check_count's coerced value; console
  "ID REUSE, DIFFERENT DEFECT ... is not C0007 ... registering it" = right), ChatGPT-SIM 1.
  Raw 3 with one a known twin -> tool-distinct can be at most 2 -> round 4 cannot be a pass on a count the tools put above 2.
- "in-round falsifiers EXECUTED: 6 -> cleared 3, withdrawn 0, no verdict 3; resolved in-round: C0043" then "CLOSED C0043".
  My re-run: Gemini, DeepSeek, CC2 CONFIRMED; Fable and ChatGPT ERROR by the guard word ("bypassed duplicate guard" on the
  AssertionError line; both quiet on the corrected copy); Codex CONFIRMED in MY cwd but its block opens "_memory.py" by relative
  path, which the harness cwd does not hold -> a fair ERROR there (inferred from the code, not run in the harness cwd).
  Guard-word census now: 8 hits, 8 real demonstrations, 0 environment guards.
- To check: (1) the 3 new entries (C0045-C0047): verdicts, which is the twin, discounted or not; (2) r4 novelty harness vs tools,
  gate_history[4]; (3) CC2v in r4: skipped ("no open findings") or a vote; (4) does DeepSeek re-file a third time in r5;
  (5) "withdrawn N" > 0; (6) cmp of the 3 target copies; any *_hil_*.json; (7) at convergence: the closing sweep (:9893) and the
  final *_report.json — count entries CLOSED with no curing fix (list in turn_003_notes.md), UNCONFIRMED residuals, and state
  plainly that harness novelty [8,1,0,0,..] undercounts the tool-distinct [9,5,3,1,..].
- HOLD rule (agreed with the HIL, pf:cc082a478547): HOLD before round 5 ends if rounds that count toward the 3 in a row pass on a
  count the tools put above 2. Round 3: tools 1 -> sound.
