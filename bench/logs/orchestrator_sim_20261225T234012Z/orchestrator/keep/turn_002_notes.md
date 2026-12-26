# Orchestrator-SIM, turn 2 (2026-12-25 23:55 -> 2026-12-26 00:10 UTC) — round 0 judged; measured, not assumed
RUN=/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_sim.orchestrator_sim_20261225T234012Z/run
LOGS=$RUN/bench/logs/orchestrator_sim_20261225T234012Z
Re-run both probes each turn (light, read-only on the run, run from my own folder):
  python3 -I -B keep/turn_002_fix_truncation_probe.py $RUN $LOGS     # blocks written vs kept, per round
  python3 -I -B keep/turn_002_guard_word_probe.py $RUN $LOGS         # section C counts guard-word asserts (round 0 only; extend)

## Round 0 is sound where it matters
- 6/6 seats answered (121-567 s, none near the 900 s limit), all about _memory.py. 2+3+3+2+5+3 = 18 findings =
  round_00.json finding_count = registry entries C0001..C0018 = console "18 novel / 18 raw".
- Falsifiers really ran: gate 17 CONFIRMED + 1 -> HIL (C0017), then C0017 CONFIRMED by the routing ladder (Codex-SIM).
  I re-ran C0001, C0013, C0004 and C0017's ORIGINAL on private copies: same behaviour the harness recorded.
- Target untouched: pristine == logs/working == panel copy == ~/CDSFL_review_targets/<run> (cmp, 00:10).
- No leftover cdsfl_disc_* / endocrine_fix_* folders from this run (39 old ones, newest Dec 25 19:44, not ours).
- CONTESTED = 0. All 18 were CONFIRMED+verified after round 0 and CLOSED at the start of round 1 (by design:
  reference_runner_v3.py:6373-6386 closes on CONFIRMED + verified + falsifier CONFIRMED; it does NOT read fix_efficacy).
- Convergence still reachable: state gate (reference_runner_v3.py:10020-10110) needs round >= 3, open crit/high <= 5,
  novel <= 2, contested == 0, gamma ok, 3 rounds running; CONFIRMED/CLOSED entries do not count as open.
- Round file vs registry: `verified`/`falsifier_verdict` in round_NN.json are the per-reply Finding flags and stay
  empty; the verdicts live in runner_state.json registry entries. Not a disagreement. Do not re-investigate.
- runner_state.json is written ~4 min AFTER round_NN.json (immune pipeline runs in between). Wait for it.

## Watch line "TROUBLE ... Skin barrier (v2): 17 passed, 1 failed" = harmless to the registry
- DeepSeek-SIM_F001 cited the consumer `bench/reference_runner_v3.py:23691`; the barrier resolves citations only
  against the target (immune_agents.py:3853-3896), so it logged "Cited file not found" (the file exists).
- Effect: that finding skipped the immune pipeline only (immune_agents.py:6108-6112). It IS in the registry (C0017).
  Side effect: no dedup against its twin C0012, so novelty counted it as new (conservative direction).

## DEFECT A — a real demonstration read as ERROR because of the word "guard"  (bench/falsifier_verify.py:1634-1636)
- `_read_verdict` returns ERROR when the AssertionError line contains setup|precondition|guard. DeepSeek-SIM_F001's
  message: "FALSIFIED: ... the duplicate guard accepted exp47 again" -> ERROR -> "1 -> HIL" -> ladder call (105 s).
  "guard" is this target's own vocabulary (duplicate-ingestion guard). Probe: real reader ERROR on original, REFUTED
  on corrected, i.e. the falsifier discriminates. 1 of 18 round-0 falsifiers. That is a count of ALL of round 0 (a census), so it carries no interval;
  it is not an estimate of the rate in later rounds.
- Absorbed this time. Hazard: a critical whose ladder also fails -> UNCONFIRMED -> irreducible queue (halts above 2).
- Candidate repair tested in the probe: skip the guard-word rule when the AssertionError line itself carries the
  literal FALSIFIED token (not NOT FALSIFIED). Break found: "AssertionError: FALSIFIED setup failed" flips
  ERROR -> CONFIRMED (the availability-probe rule still catches exists()/is_file() asserts).

## DEFECT B — intake keeps only the FIRST SEARCH/REPLACE block of a finding  (bench/runner_core.py:1092, 1160-1167)
- `re.search` (first match) builds proposed_fix. CC2-SIM_F002 (C0008) wrote 3 blocks; 1 kept (adds an unused
  parameter). Nothing logged. S_k scored the remnant 1.000 ADMISSIBLE (R 0.263 -> 0.194); round 1 measured
  FIX_DOES_NOT_CURE_ITS_OWN_FALSIFIER and CLOSED it as "verified fix" in the same step.
- Round 0: 2 blocks lost, 1 finding of 16 fix-bearing. Round 1 replies carry 3-5 blocks for 1-3 findings each and
  at least 5 of 6 have a 2-hunk fix -> expect more loss. MEASURE with the probe when round_01.json exists.
- Full repair (finditer + join) parses 3/3, applies 3/3 with the REAL parser/applier, slack defined and used.
  BUT it breaks: apply_fix_blocks is all-or-nothing, so a repeated block or an ALTERNATIVE fix (section 18 asks for
  one) on the same lines makes the whole fix fail (0 applied, 'search_not_found') where today 1 applies.
  Also picks up a block quoted inside a falsifier string. Not ready as written.
- C0008's own falsifier is inverted (asserts when the alarm is GONE), so even the full fix would read "does not
  cure". Two independent causes; do not attribute the outcome to truncation alone.
- At the close, apply-back (reference_runner_v3.py:14105-14160) promotes CLOSED fixes gated on the test suite
  (13742+). That IS where test_cmd runs; S_k's e2 is unavailable all run ("source not under REPO_ROOT",
  reference_runner_v3.py:16231-16235) because the working copy is staged outside the repo. So sk=1.000 here means
  "ruff and bandit clean" (+ e1 when probed). R_k is not read by the convergence gate.

## Other instruments that are not telling the truth, no outcome moved so far
- Immune Stage 4 "Fix NOT verified ... HARMFUL" 7 of 7: endocrine.py:477-560 sandbox holds only the target, then
  immune_agents.py:6465 runs `pytest bench/tests/` there -> rc 4 (reproduced) -> tests_passed False -> HARMFUL.
  Denial-only; registry `verified` comes from the falsifier gate instead.
- CT v2: 0 verdicts in 101 s (cause NOT traced; raw CLI reply is not logged). RT v2 AUTOIMMUNE fail-open, macrophage
  "gates may not be functioning" are consequences. The immune pipeline contributed dedup only.
- Seat identity (turn 1): CORRECTION, it has a SECOND consumer. bench/routing.py:561-617 pools falsification
  evidence per model identity, all 6 seats pool to 1, so the ladder order is DEFAULTED every round. Said so in log.
- NK dedup paired Fable-SIM_F001 (corrupt file -> fresh start, 0.70) with Codex-SIM_F003 (missing key -> KeyError)
  at cosine 0.57 and told Fable-SIM to differentiate or withdraw. Different defects. Both canonicals kept (C0012, C0006).

## Round 1 as last seen (00:10): 6/6 replied, 12 new (30 total), gate 11 CONFIRMED / 2 -> HIL, ladder running.
  First MECHANICAL FAULT: C0026 (fires on corrected copy; recorded, not blocking). C0025 nondeterministic, C0027 error.
  "corrected copy UNMATCHED from CC2-SIM: no finding answers to id 'F101'" — check it.
  Seats re-emitted fixes for C0011/C0016 after both were CLOSED — check where those blocks went.
