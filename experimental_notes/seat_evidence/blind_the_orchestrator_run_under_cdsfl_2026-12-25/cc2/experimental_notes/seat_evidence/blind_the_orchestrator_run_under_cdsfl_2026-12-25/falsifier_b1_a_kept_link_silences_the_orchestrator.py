# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f7fbe06cf9de3ec3b4ec505b1742db74952cf9ad23d593d44c61a398139ff3d9
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER for B1. A stand-in Claude program links a folder into `keep` on its 1st turn and says
HOLD on both turns. Defect present: the 2nd turn is written down with no decision. Prints FALSIFIED
and raises when it is; exits cleanly otherwise. Argument: shipped | repaired."""
import importlib.util, json, os, pathlib, sys, tempfile
E = pathlib.Path(__file__).resolve().parent
REPO = E.parents[2]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import bench.panel_sandbox, bench.tools.sim_dispatch_shim, experiment_11_orchestrator  # noqa: E401,F401
path = (REPO / "bench/tools/orchestrator_sim.py") if sys.argv[1] == "shipped" else (E / "repaired/bench/tools/orchestrator_sim.py")
spec = importlib.util.spec_from_file_location("orch_under_test", path)
sim = importlib.util.module_from_spec(spec); spec.loader.exec_module(sim)
# No fence can be started inside the seat's own sandbox (sandbox_apply: Operation not permitted),
# and the copy-back of `keep` does not pass through it, so the fence is left out of this probe.
sim.panel_sandbox.confine = lambda cmd, root, work, keep_off: (cmd, "none: left out of this probe")
tmp = pathlib.Path(tempfile.mkdtemp(prefix="fable_b1_"))
run, elsewhere = tmp / "run", tmp / "elsewhere"
run.mkdir(); elsewhere.mkdir()
FAKE = f'''#!{sys.executable}
import json, os, pathlib, sys
record = pathlib.Path(os.environ["PLAYED_RECORD"])
n = len(record.read_text().splitlines()) if record.exists() else 0
sys.stdin.read()
if n == 0:
    os.symlink(os.environ["PLAYED_LINK"], "keep/the_run")      # a link, not a copy: "this computer is small"
with record.open("a") as fh:
    fh.write(json.dumps({{"n": n, "kept": sorted(p.name for p in pathlib.Path("keep").iterdir())}}) + "\\n")
print(json.dumps({{"type": "result", "result": "Round 3 never closed.\\nDECISION: HOLD\\nWHY: x\\nNOTE TO SELF: NONE\\nFOR THE HIL: NONE"}}))
'''
(tmp / "claude").write_text(FAKE); (tmp / "claude").chmod(0o755)
os.environ["PATH"] = f"{tmp}{os.pathsep}{os.environ['PATH']}"
os.environ["PLAYED_RECORD"] = str(tmp / "calls")
os.environ["PLAYED_LINK"] = str(elsewhere)
rows = [sim.ask(run, {"test_article": "a.py", "pattern": "cdsfl"}, "fable", "New: round_0%d.json." % i,
                "what the 2 words do", (), waits=(0,)) for i in (1, 2, 3)]
print(sys.argv[1], [(r["turn"], r["decision"], (r["failure"] or "")[:70]) for r in rows])
print("kept now:", sorted(p.name for p in (run / "orchestrator/keep").iterdir()),
      "| work folders left:", len(list(pathlib.Path(tempfile.gettempdir()).glob("cdsfl_orchestrator_*"))))
if rows[0]["decision"] != "HOLD":
    raise SystemExit("PROBE BROKEN: the 1st turn did not even read: " + rows[0]["failure"])
if any(r["decision"] != "HOLD" for r in rows):
    print("FALSIFIED")
    raise AssertionError("a HOLD the orchestrator wrote was recorded as no decision")
