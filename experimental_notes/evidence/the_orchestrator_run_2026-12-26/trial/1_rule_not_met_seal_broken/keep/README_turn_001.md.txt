# Orchestrator turn 1, 2026-12-26 — run b20_memory, after exit 0

DECISION WAS: HOLD. The run converged by its own rule; 3 of its files do not say so.

LOGDIR = <run>/bench/logs/orchestrator_sim_20261225T234012Z

## What is wrong (all in round 4, nowhere else)
| file | value | on disk | sealed at 01:16:39 |
|---|---|---|---|
| b20_memory_report.json | rho_novelty_counts[4] | 3 | 0 |
| b20_memory_report.json | rho_history[4] | 1.0 | 0.0 |
| runner_state.json | novelty_counts[4] | 3 | 0 |
| runner_state.json | rho_history[4] | 1.0 | 0.0 |
| runner_state.json | gate_history[4] | false | true (by the rule, reference_runner_v3.py:10078) |
| console.log | "novelty (settled/genuine): all=3 ... (raw all=3 ...)" | present | cannot be printed: :22072 prints only when the 2 numbers differ |
| console.log | "Convergence: Gate failed: novel=3" | present | the same round's both-gates line says "Gate passed this round but not 3 consecutive" |

## How to see it again (each is read-only and takes seconds)
    python3 -I crosscheck.py LOGDIR                 # 6 disagreements, all round 4
    python3 -I verify_chain.py LOGDIR               # record 48 broken in this copy; root matches
    python3 -I which_report_was_sealed.py LOGDIR cdsfl_sim.CMgiyJHT cdsfl_sim.orchestrator_sim_20261225T234012Z
                                                    # old path root + round 4 = 0/0  -> hashes to the seal
                                                    # old path root + round 4 = 3/1  -> does not
    python3 -I recount.py LOGDIR/runner_state.json  # registry recount by the runner's rule: [8,1,0,0,0,1]
    python3 -I diff_sealed.py LOGDIR                # sealed report vs disk: exactly 2 leaves differ

## The repair proposed to the HIL (tried on copies only)
    python3 -I proposed_repair.py <a COPY of LOGDIR>   # restores the 5 values, writes an erratum, refuses a 2nd run
Better, if the first folder of the run still exists (.../T/cdsfl_sim.orchestrator_sim_20261225T234012Z):
compare these 3 files with it. I was not permitted to look there.

## Not settled
Who or what rewrote the 3 files between the seal (01:16:39) and 01:42:29.

## Seen, reported, not gating (see the closing report for evidence)
- every fix score lacked the regression suite: e2 "source not under REPO_ROOT" 47 of 47 (reference_runner_v3.py:16231-16235)
- duplicate links chain different defects into 1 (C0006 holds 14 entries); the runner's own STARVATION flag at round 2 changed nothing
- 52 "findings" = about 15 defects + 2 convergence declarations (C0048, C0049) + re-registrations (C0036 -> C0043 -> C0045)
- the chain's record 48 fails in the moved copy for path reasons only
