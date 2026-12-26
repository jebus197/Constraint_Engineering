# Orchestrator-SIM, turn 4 (2026-12-26 00:33 -> 00:45 UTC) — round 2 judged, round 3 replies in; measured, not assumed
RUN=/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_sim.orchestrator_sim_20261225T234012Z/run
LOGS=$RUN/bench/logs/orchestrator_sim_20261225T234012Z
Run each turn, AFTER runner_state.json shows the new completed_round (it lands ~3 min after round_NN.json):
  python3 -I -B keep/turn_003_tool_components_probe.py $RUN $LOGS      # harness novelty vs tool-linked defects (cached, ~50 s)
  python3 -I -B keep/turn_003_repair_trial.py $RUN $LOGS               # novelty repair A / A+B on a registry copy
  python3 -I -B keep/turn_004_guard_word_ladder_probe.py $RUN $LOGS    # entries not CONFIRMED: is it the guard word?
  python3 -I -B keep/turn_004_inround_reattach_probe.py $RUN $LOGS <round>   # the in-round FALSIFIER: Cnnnn blocks of a round
  python3 -I -B keep/turn_004_guard_repair_trial.py $RUN $LOGS         # repairs A / B / D of the guard-word rule, all falsifiers on record
  python3 -I -B keep/turn_002_fix_truncation_probe.py $RUN $LOGS       # blocks lost (its total also counts re-sent CUSUM blocks)

## Round 2 (do not re-investigate)
- 6/6 replied (109-246 s), all about _memory.py; 12 findings = round_02.json = C0031..C0042 = console. No blocks lost in r2.
- Gate "12 CONFIRMED, 1 -> HIL": 11 new + C0011 (still CONFIRMED, re-gated every round, that is why the tally is 13 for 12).
  My re-run of the 12 as-filed falsifiers: 11 CONFIRMED, 1 ERROR = harness. Discrimination 11 of 11.
- Targets identical 00:34 (pristine == working == panel == staged). CONTESTED 0. No *_hil_*.json. hil_should_pause false.
- Novelty, harness vs tools: harness [8, 1, 0]; tool-linked components [9, 5, 3]; repair A [9, 7, 7]; A+B [9, 4, 3].
  r2 tool-distinct: {C0032, C0035} failed ingest mutates counts; C0036 whitespace id; C0037 blended_prior at zero evidence.
  r2 links: 8 contradicted both ways, 3 supported, 1 one-way. NK called 12 of 12 r2 findings DUPLICATE; the immune log itself
  says "A duplicate rate this total is a broken discriminator, not depletion" (RT v2 AUTOIMMUNE), then keeps all 12 locked.
  Rounds 0-2 are before earliest_stop_round, so none of this has entered the 3-in-a-row window yet.
- Feedback built on those links told DeepSeek-SIM to "differentiate or withdraw" C0035/C0036/C0038 and "RECALCULATE" C0037
  ("REFUTED by z3: VERIFIED_FALSE: 312.0 > 0.5" — 312 is a LINE NUMBER in the finding text). It withdrew all 4 in r3 prose.
  Withdrawals are a metric only (reference_runner_v3.py:17910-17974, and the regex needs "WITHDRAW Cnnnn:"), so nothing left
  the registry. Check C0035/C0037/C0038 still CLOSE.

## DEFECT A HAS NOW COST SOMETHING — guard-word rule, bench/falsifier_verify.py:1634-1636
- C0036 (DeepSeek-SIM_F006, sev 0.4): assert message "FALSIFIED: 'exp47 ' bypassed the duplicate guard" -> ERROR.
  Ladder: 6 rungs (5 others + self-rung), 37-75 s each, 00:27:03 -> 00:32:45, 0 resolved -> "1 deferred (never assessed)",
  status UNCONFIRMED, error_routed True (no further ladder turn), hil_reason "the instrument never ran" (it ran).
  Only the LAST ladder falsifier is kept (reference_runner_v3.py:9213, :9234): it too says "duplicate guard" -> ERROR.
  The other 5 rungs' falsifiers are not on record: UNKNOWN why they failed.
- Round 3: the UNRESOLVED section (:5023-5059) asked for "FALSIFIER: C0036"; all 6 seats sent one. Harness: "EXECUTED: 6 ->
  cleared 3, no verdict 3; resolved in-round: C0036". My re-run agrees exactly: Fable/Codex/CC2 CONFIRMED; Gemini/DeepSeek/
  ChatGPT ERROR, all three with "guard" on the AssertionError line, all three quiet on C0036's corrected copy.
- Census of this run: 53 distinct falsifiers on record, 6 hit the word rule, 6 of 6 are real demonstrations (fire on the
  unchanged target, quiet on a corrected copy). 0 were an environment guard. "guard" occurs 11 times in _memory.py.
- Repair trial (keep/turn_004_guard_repair_trial.py):
  A (FALSIFIED token on the assert line exempts; = pf:93ec621daba0): corrects 5 of 6, MISSES ChatGPT's (no token in the
    message), and confirms the abuse case "FALSIFIED setup failed".
  B (word must lead the message): corrects 6 of 6 but confirms 3 of 4 environment guards I wrote. Rejected.
  D (second look: a word-rule ERROR becomes CONFIRMED only if the same falsifier goes quiet on the entry's corrected copy):
    corrects 5 of 5 that had a copy in the trial (+ F001/C0017, measured in turn 2 = 6 of 6), keeps 4 of 4 environment guards
    ERROR. Break: a falsifier asserting its own PATCH TEXT with a "setup" message flips to CONFIRMED — the class the
    discrimination control (:7752, baseline must be CONFIRMED at :7879) already passes for any falsifier without the word.
    Needs a corrected copy; without one today's rule stands. Needs the reader to say WHY it returned ERROR (it returns a
    bare string today) — that is the plumbing cost. Call sites of the reader: :8268 gate, :9893 sweep, :17869 in-round,
    routing.py:778/:810 ladder.

## Round 3 as last seen (00:42) — CHECK FIRST NEXT TURN
- 6/6 replied in 71-169 s (short replies, 6.7-13.9 k chars). Only DeepSeek-SIM filed findings: 2 (raw 2, 44 total = C0043, C0044).
  One is a RE-FILING of C0036 under "FINDING_ID: C0036" with the guard-word falsifier -> registered as a new entry.
  Gate r3: "3 CONFIRMED, 1 -> HIL" -> ladder running again (Codex-SIM 74 s seen). Expect the guard word again.
  Gemini-SIM and CC2-SIM wrote CONVERGED.
- To check: (1) C0036 in the state: CONFIRMED, resolved_in_round, which falsifier_code it ended with; (2) which of
  C0043/C0044 is the C0036 twin, its verdict, ladder calls and seconds spent, whether it is discounted or counted novel;
  (3) novelty r3 harness vs tools, gate_history[3], the "Convergence:" and "γ-alt:" lines; (4) does the twin come back
  again in r4 (a loop: ERROR -> ladder x6 -> UNRESOLVED -> 6 in-round blocks -> re-filed)?
  (5) ORDER HAZARD, not seen live: :17861 skips only MERGED/CLOSED/REFUTED/DUPLICATE, so after one seat's block CONFIRMS an
  entry a later seat's REFUTED block on the same id would resolve it REFUTED (:17889-17894) if sub-critical. Watch
  "withdrawn N" in the "in-round falsifiers EXECUTED" line; N > 0 means read that entry.
  (6) closing sweep (:9893) retires sub-critical residuals on a withdrawal; any UNCONFIRMED guard-word entry is exposed there.
  (7) which series feeds gamma_all (0.252 at r2 does not look like [8,1,0]).
- HOLD rule stands: if the state gate passes on a count the tools put above 2, in rounds that count toward the 3 in a row
  (3, 4, 5), HOLD before round 5 ends. Round 3 raw is 2, so round 3 cannot be such a round.
- prompt_length 203 in every r*_ file is the shim's stub; metadata.prompt_chars_full (139651 in r3) is the real size.
- Watch "TROUBLE ... corrected copy REFUSED C0036 from Fable/Codex/CC2/ChatGPT-SIM: not the owner of the falsifier under
  control (DeepSeek-SIM)" (00:39:55, 5 refused) = HARMLESS, already read: the seats that sent an in-round falsifier for C0036
  also offered a corrected copy; the entry keeps DeepSeek-SIM's copy, and my probe shows that copy silences all 6 in-round
  falsifiers. Only oddity: the falsifier now on C0036 is whichever seat's CONFIRMED block ran last, not DeepSeek's.
- 00:43: round-3 ladder on the "1 -> HIL" item already 2 rungs down without a resolve (Codex 74 s, CC2 66 s).
