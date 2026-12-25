# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8d64a9135cd86dd14864b9ecff53f7767251d2d302a4d1c8fae31be30ac1aa09
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(c): from round 2 on, the 2nd seat answers honestly and briefly, `NO NEW FINDINGS` (exit 0).
The substance test refuses it on both routes (15 chars, and the marker it knows is `NO FINDINGS`),
so what does the run do? The test's own PLAYS and CLAUDE, changed in 1 place each: a way `terse`.
usage: python3 -B <this file>      from the project folder; asks no model; about 30 s."""
import importlib.util, json, os, pathlib, subprocess, sys, tempfile
REPO = pathlib.Path.cwd()
spec = importlib.util.spec_from_file_location(
    "resumed", REPO / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
plays = T.PLAYS
for old, new in (('("fewer", "none", "again", "steady")', '("fewer", "none", "again", "steady", "terse")'),
                 ('"fewer", "none",\n                           "steady"', '"fewer", "none",\n                           "steady", "terse"')):
    assert plays.count(old) == 1, old
    plays = plays.replace(old, new)
claude = T.CLAUDE
old = 'if rnd > 1 and (how == "none" or how == "fewer" and seat):'
assert claude.count(old) == 1
claude = claude.replace(old, 'if rnd > 1 and how == "terse" and seat:\n    print("NO NEW FINDINGS")\n'
                             '    raise SystemExit(0)\n' + old)
tmp = pathlib.Path(tempfile.mkdtemp(prefix="qa_c_terse_"))
(tmp / "driver.py").write_text(plays)
(tmp / "bin").mkdir()
(tmp / "bin" / "claude").write_text(f"#!{sys.executable}\n{claude}")
(tmp / "bin" / "claude").chmod(0o755)
env = {**os.environ, "PATH": f"{tmp / 'bin'}{os.pathsep}{os.environ['PATH']}"}
run = subprocess.run([sys.executable, "-B", str(tmp / "driver.py"), str(REPO), str(tmp / "terse"), "terse"],
                     capture_output=True, text=True, env=env, timeout=900)
said = run.stdout + run.stderr
(tmp / "said.txt").write_text(said)
rep = json.loads((tmp / "terse" / "played_report.json").read_text())
print("exit code", run.returncode)
print("answered per round:", [len(r["models_responded"]) for r in rep["rounds"]])
print("n_live per round:", [(r.get("hardened_gate_telemetry") or {}).get("n_live") for r in rep["rounds"]])
print("converged_at", rep.get("converged_at"), "| reason ends:", (rep.get("convergence_reason") or rep.get("stop_reason") or "")[-60:])
print("refusals logged:", sum("answered without answering" in l for l in said.splitlines()),
      "| e.g.", next((l.strip()[:150] for l in said.splitlines() if "answered without answering" in l), None))
