# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8a7036f3fc5d0ced5b8d6f9e3df2f8d0b5f847d880e4d4126ba67513bd9bc06f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(d) and C(c): only the `fable` share of the allowance is used up, so 2 of 6 seats fall silent
after round 1. The test's own driver (PLAYS) and stand-in Claude program (CLAUDE) are taken from
the real test module and changed in 3 places only: 6 seats instead of 2, a role for each, and a
way `fable` in which seats 4 and 5 (Fable-SIM and DeepSeek-SIM, the 2 `fable` seats of
DEFAULT_LADDER) print the limit notice and exit 1 from round 2 on. Nothing else is steered.
usage: [QUIET=2] python3 -B <this file> [6|5|full]   (5: a 3rd seat falls silent in round 2 only, then answers)
from the project folder; asks no model; about 1 minute."""
import importlib.util, json, os, pathlib, subprocess, sys, tempfile
REPO = pathlib.Path.cwd()
MODE = sys.argv[1] if len(sys.argv) > 1 else "6"
spec = importlib.util.spec_from_file_location(
    "resumed", REPO / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
SIX = '["CC2-SIM", "Codex-SIM", "ChatGPT-SIM", "Gemini-SIM", "Fable-SIM", "DeepSeek-SIM"]'
plays = T.PLAYS
for old, new in (('["CC2-SIM", "Codex-SIM"]', SIX),
                 ('("fewer", "none", "again", "steady")', '("fewer", "none", "again", "steady", "fable")'),
                 ('("player_manager", "participant")', '("player_manager",) + ("participant",) * 5'),
                 ('"fewer", "none",\n                           "steady"', '"fewer", "none",\n                           "steady", "fable"')):
    assert plays.count(old) == 1, old
    plays = plays.replace(old, new)
# B20's own settings files say consecutive_rounds_required 2; the test's plays use 3.
K = os.environ.get('QUIET', '3')
assert plays.count('consecutive_rounds_required=3') == 1
plays = plays.replace('consecutive_rounds_required=3', f'consecutive_rounds_required={K}')
claude = T.CLAUDE
old = 'if rnd > 1 and (how == "none" or how == "fewer" and seat):'
assert claude.count(old) == 1
gone = {'5': '(seat >= 4 or seat == 2 and rnd == 2)', 'full': 'False'}.get(MODE, 'seat >= 4')
claude = claude.replace(old, f'if rnd > 1 and how == "fable" and {gone}:\n'
                             '    print("You\'ve hit your session limit \\u00b7 resets 3am (Europe/London)")\n'
                             '    raise SystemExit(1)\n' + old)
tmp = pathlib.Path(tempfile.mkdtemp(prefix="qa_d_six_"))
(tmp / "driver.py").write_text(plays)
(tmp / "bin").mkdir()
(tmp / "bin" / "claude").write_text(f"#!{sys.executable}\n{claude}")
(tmp / "bin" / "claude").chmod(0o755)
env = {**os.environ, "PATH": f"{tmp / 'bin'}{os.pathsep}{os.environ['PATH']}"}
run = subprocess.run([sys.executable, "-B", str(tmp / "driver.py"), str(REPO), str(tmp / "fable"), "fable"],
                     capture_output=True, text=True, env=env, timeout=900)
print("exit code", run.returncode, "| folder", tmp / "fable")
(tmp / "said.txt").write_text(run.stdout + run.stderr)
d = tmp / "fable"
def load(name):
    p = d / name
    return json.loads(p.read_text()) if p.is_file() else None
rep, sig = load("played_report.json"), load("completion_signal.json")
state = next((json.loads(p.read_text()) for p in sorted(d.glob("*state*.json"))), None)
if rep:
    for i, r in enumerate(rep["rounds"]):
        g = r.get("hardened_gate_telemetry") or {}
        print(f"round {i}: answered {len(r.get('models_responded') or [])}, n_live {g.get('n_live')}, "
              f"roster {g.get('roster')}, window {g.get('required_quiet_run', g.get('W'))}, mode {g.get('mode')}")
    print("report: converged_at", rep.get("converged_at"), "| stop_reason", (rep.get("stop_reason") or "")[:150])
    print("report: convergence_reason", (rep.get("convergence_reason") or "")[:300])
    print("report: hil_paused_at", rep.get("hil_paused_at"), "| hil_clause", rep.get("hil_clause"))
    print("report: hil_measured", {k: (rep.get("hil_measured") or {}).get(k) for k in ("converged", "gamma_side_met", "gamma_critical")})
print("signal:", sig and {k: sig.get(k) for k in ("status", "reason", "converged")})
print("state files:", [p.name for p in sorted(d.glob("*.json"))][:20])
print("log lines about failures:", [l.strip()[:160] for l in (run.stdout + run.stderr).splitlines()
                                    if "exit code 1" in l or "ALL MODELS FAILED" in l or "DEGRADED" in l][:6])
