# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 578ac16e7a90099142ead6078b8f93fb656bb3eb1b66671fc6ff8ec09d9ee201
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B(a): a run in which nothing critical is ever found, but both seats find something new and small
(severity 0.3) in EVERY round, and its test shows it is real, so the state gate cannot agree. The test's own PLAYS and CLAUDE,
changed in 1 place each: a way `busy` in which the seats' small finding goes on after round 1.
usage: python3 -B <this file>      from the project folder; asks no model; about 30 s."""
import importlib.util, json, os, pathlib, subprocess, sys, tempfile
REPO = pathlib.Path.cwd()
spec = importlib.util.spec_from_file_location(
    "resumed", REPO / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
plays = T.PLAYS
for old, new in (('("fewer", "none", "again", "steady")', '("fewer", "none", "again", "steady", "busy")'),
                 ('"fewer", "none",\n                           "steady"', '"fewer", "none",\n                           "steady", "busy"')):
    assert plays.count(old) == 1, old
    plays = plays.replace(old, new)
claude = T.CLAUDE
old = 'if (seat == 0) if how == "steady" else rnd < 2:'
assert claude.count(old) == 1
claude = claude.replace(old, 'if (seat == 0) if how == "steady" else (rnd < 2 or how == "busy"):')
# ...and its test shows that it is real, so it is not refuted: confirmed, and not critical.
old = '(0.9, "FALSIFIED") if how == "steady" else (0.3, "NOT FALSIFIED")'
assert claude.count(old) == 1
claude = claude.replace(old, '(0.9, "FALSIFIED") if how == "steady" else (0.3, "FALSIFIED" if how == "busy" else "NOT FALSIFIED")')
tmp = pathlib.Path(tempfile.mkdtemp(prefix="qb_a_busy_"))
(tmp / "driver.py").write_text(plays)
(tmp / "bin").mkdir()
(tmp / "bin" / "claude").write_text(f"#!{sys.executable}\n{claude}")
(tmp / "bin" / "claude").chmod(0o755)
env = {**os.environ, "PATH": f"{tmp / 'bin'}{os.pathsep}{os.environ['PATH']}"}
run = subprocess.run([sys.executable, "-B", str(tmp / "driver.py"), str(REPO), str(tmp / "busy"), "busy"],
                     capture_output=True, text=True, env=env, timeout=900)
(tmp / "said.txt").write_text(run.stdout + run.stderr)
print("exit code", run.returncode, "| folder", tmp / "busy")
rep = json.loads((tmp / "busy" / "played_report.json").read_text())
sig = json.loads((tmp / "busy" / "completion_signal.json").read_text())
for i, r in enumerate(rep["rounds"]):
    g = r.get("hardened_gate_telemetry") or {}
    print(f"round {i}: novel {r.get('novel_this_round', r.get('novel'))}, gamma gate mode {g.get('mode')}")
print("report: converged_at", rep.get("converged_at"), "| stop_reason", (rep.get("stop_reason") or "")[:120])
print("report: hil_paused_at", rep.get("hil_paused_at", {}).get("rounds"), "| hil_measured",
      {k: (rep.get("hil_measured") or {}).get(k) for k in ("converged", "gamma_side_met", "gamma_critical")})
print("report: last hil reasons", [x[:110] for x in (rep.get("hil_reasons") or [])][:3])
print("signal:", sig.get("status"), "|", str(sig.get("reason"))[:120])
