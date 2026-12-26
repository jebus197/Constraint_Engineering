# Orchestrator-SIM, turn 3 (2026-12-26 00:16 -> 00:31 UTC) — round 1 judged; measured, not assumed
RUN=/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_sim.orchestrator_sim_20261225T234012Z/run
LOGS=$RUN/bench/logs/orchestrator_sim_20261225T234012Z
Run FIRST each turn, in this order (both light; the first caches by sha in keep/, so only new pairs run):
  python3 -I -B keep/turn_003_tool_components_probe.py $RUN $LOGS    # needs runner_state.json of the round just judged
  python3 -I -B keep/turn_003_repair_trial.py $RUN $LOGS             # needs the matrix file the first one writes
runner_state.json lands ~3-4 min AFTER round_NN.json. Check `completed_round` inside it before reading numbers.

## DEFECT C (new, the one that matters) — genuine new defects are counted as re-sightings; the state gate reads that count
- Console r1: "novelty (settled/genuine): all=1 ... (raw all=12, settled-only all=12)", "corroboration discounted 11
  registration(s) ... (option 3)", "rho RECOMPUTED 1.0000 -> 0.0833". runner_state novelty_counts = [8, 1].
- Chain: NK v2 marks a finding DUPLICATE of its most similar PRIOR finding when similarity >= tau_sim 0.50
  (bench/immune_agents.py:4749, default at :4714 / :6053; score = bench/dm/_similarity.py). -> record_codiscovery
  (reference_runner_v3.py:21809) -> _corroborated_discounts (:11658-11770) -> novel_this_round = _corr_all[round]
  (:22064) -> state gate `novel_this_round > cfg.max_novel_findings` (:10078, limit 2 at :1818) and rho's numerator.
- TOOL TEST (840 runs, 55 s): each entry's registry falsifier against every other entry's registry corrected copy.
  All 30 falsifiers CONFIRMED on the unchanged target. Round-1 links (11): 6 CONTRADICTED both ways
  (C0020,C0022->C0014; C0025->C0017; C0026,C0029->C0010; C0030->C0012), 2 SUPPORTED (C0021->C0014, C0024->C0018),
  3 contradicted one way with the other way untestable (C0019->C0008, C0023->C0016, C0028->C0009).
  Round-0 links (10): 6 supported, 1 contradicted both ways (C0012->C0006), 3 untestable.
  That is a census of this run's links, not a sample: no interval.
- Distinct defects per round: harness [8, 1]; tool-linked components [10, 5] (r0's 10 over-counts by up to 2: the three
  CUSUM-slack entries C0008/C0011/C0016 cannot be linked, they have no usable corrected copy).
- Similarity does not separate them: contradicted links sit at 0.51-0.60, supported at 0.58-0.75.
- NOT YET HARMFUL: gate cannot be assessed before round 3 and needs 3 consecutive passes -> earliest STATE stop is the
  end of round 5. Churn route needs round >= 12 (rho_earliest_round :1929); stall route needs round >= 15 and is
  disabled (:1931, :1942). Both gates must agree (B76, :10113+); the critical-count side is not fed by these links.
- Repair trial (real _corroborated_* functions, copy of the registry): today [8,1]; A (do not discount a link that
  tools contradict both ways, both falsifiers shown able to go quiet) [9,7]; A+B (A, plus tool links among the
  rescued entries of one round) [9,4]. A alone counts one defect seen by 3 seats 3 times. A can only raise a count.
- PLAN: each turn give harness count vs tool count for the new round. If the state gate PASSES in rounds 3 and 4 on a
  count the tool matrix puts above 2, decide HOLD before round 5 ends and settle with the HIL what the stop means.

## Round 1, the rest (do not re-investigate)
- 6/6 replied (139-368 s), all about _memory.py; 12 findings = round_01.json = C0019..C0030 = console. Targets identical (00:29).
- Gate: 11 CONFIRMED, 2 -> HIL. The 2 are ChatGPT-SIM_F101/F102 (C0029/C0030): their falsifiers do `sys.path.insert(0,'.')`
  + `from _memory import`, which only works with the target's folder as cwd. A fair ERROR, no guard word. Ladder fixed both.
- "MECHANICAL FAULT C0026": WRONG BLAME. Codex-SIM's fix has 2 sites (save + load); its CORRECTED_COPY held only the save
  half, so its (good) falsifier still fired. Ladder (CC2-SIM) wrote a new falsifier + copy; now discriminates.
- Defect B count, exact (new findings only): r0 2 blocks lost (C0008); r1 3 lost: ChatGPT-SIM_F101 (C0029) 1 of 2,
  Codex-SIM_F010 (C0026) 1 of 2, CC2-SIM_CC2R1_F101 (C0028) 1 of 1. The old probe's "lost=15" ALSO counts the 10
  re-sent CUSUM blocks below; do not quote 15.
- C0028 lost its WHOLE fix by a different door: the finding was minted from envelopes (runner_core.py:2050-2100) and a
  minted finding takes `proposed_fix` only from a PROPOSED_FIX envelope (:1916); CC2 wrote "FIX:" in prose. Its
  corrected copy was labelled F101 while the id is CC2R1_F101 -> "UNMATCHED". Still CONFIRMED, then CLOSED, with no fix.
- Reformat request with no intake: the harness told all 6 seats the fixes of C0011/C0016 were REJECTED and must be
  re-emitted (bench/dm/_sk_format.py:68-131, collected at reference_runner_v3.py:21152-21156). Both originals were a
  DELIBERATE "no patch" in prose. 6 seats sent 10 parseable blocks; 0 stored (an entry's proposed_fix is written only
  at registration, :3800). Asked once (list empty after r1). The CUSUM defect ends with no applicable fix on record.
- "CLOSED Cxxxx: verified fix" is hard-coded text (:6466) for mechanism verified_flag = falsifier confirmed the DEFECT.
  CLOSED with no curing fix on record so far: C0016, C0028 (none), C0008 (measured not to cure), C0026/C0029 (half).
  Known and left by ruling (fix efficacy is contributory, :6340-6360). Count them again for the end report.
- Withdrawals: seats wrote WITHDRAW for near-duplicate flags; round_withdrawals seen=0 both rounds. Nothing deleted. Watch it:
  the near-duplicate flags come from the same NK links, 7 of 21 contradicted by tools.
- "MERGE WITHHELD C0011 -> C0016" repeats every round; harmless. C0011 stays CONFIRMED (terminal for the gate).
- Gemini-SIM's r1 reply is headed "CC2-SIM findings"; the harness files by seat, no effect.
- Immune side unchanged: CT v2 0 verdicts again (79.6 s), "Fix NOT verified ... HARMFUL" again (see turn 2).
- Round 2 as last seen (00:29): 6/6 replied, 12 new (42 total), gate 12 CONFIRMED / 1 -> HIL, 11 discriminate.
