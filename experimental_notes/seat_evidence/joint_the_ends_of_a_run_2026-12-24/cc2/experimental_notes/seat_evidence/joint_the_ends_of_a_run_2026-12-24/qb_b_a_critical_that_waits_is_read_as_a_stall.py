# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 110b4809498bb76eddf344a713b354b5be82bb7fe6cc1259f28ce4cf2497752f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B(b): what every_course.py leaves out -- a critical finding that waits for its verdict.
An UNCONFIRMED critical is left out of the settled series (so no curve, gamma_critical 0.0) and
blocks the gamma gate (mode a4_blocked), so `_gamma_side_met` is False and the pause rule reads the
0.0 as no progress, as it read every quiet run before 2026-12-24. The REAL gate and the REAL rule;
only the registry is a stand-in: 4 settled findings of severity 0.3 in rounds 0 and 1, and 1
critical waiting for its verdict.
usage: python3 -B <this file>      from the project folder; no model; seconds."""
import contextlib, io, os, pathlib, sys
ROOT = pathlib.Path.cwd()
for k in [k for k in os.environ if k.endswith(("_API_KEY", "_TOKEN"))]:
    del os.environ[k]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import reference_runner_v3 as runner
trigger = runner._hil_trigger
cfg = runner.RunnerConfig(models=list("abcdef"), max_rounds=6, extension_cap=6, earliest_stop_round=2,
                          consecutive_rounds_required=2, hardened_gate_enabled=True)
class Waiting:
    entries = {**{f"C{i:04d}": {"status": "CONFIRMED", "severity": 0.3, "open_since_round": i // 2}
                  for i in range(1, 5)},
               "C0005": {"status": "UNCONFIRMED", "severity": 0.9, "open_since_round": 1}}
    def unverified_critical_count(self, *_a, **_k): return 1
    def contested_count(self, *_a, **_k): return 0
history = []
for i in range(6):
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        met, why, state = runner._check_hardened_convergence(i, Waiting(), cfg, n_live=6)
    g = state.get("gamma_crit_settled", 0.0)
    history.append(g)
    side = met or state.get("mode") == "vacuous_curve_window_unmet"      # as the runner sets it
    v = trigger.assess(trigger.RunEvidence(
        round_idx=i, max_rounds=6, gamma_critical=g, gamma_critical_threshold=cfg.gamma_alt_threshold,
        gamma_critical_history=tuple(history), gamma_side_met=side, total_findings=5))
    print(f"round {i}: gate {state.get('mode')}, cum_critical {state.get('cum_critical')}, gamma {g} "
          f"| pause {v.should_pause} {v.clause or ''} {(v.reasons[0] if v.should_pause else '')[:90]}")
