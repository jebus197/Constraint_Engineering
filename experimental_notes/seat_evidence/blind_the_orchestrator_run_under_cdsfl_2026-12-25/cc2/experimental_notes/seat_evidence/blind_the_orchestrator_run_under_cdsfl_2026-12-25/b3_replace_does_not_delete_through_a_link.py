# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5b3d8efe09b34c46271cc456be401d83a8425cc35bbd737987fddc4cc2a239cd
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""P-pass of the B1 repair: replacing `keep` must not delete what a kept link points to."""
import importlib.util, json, os, pathlib, sys, tempfile
E = pathlib.Path(__file__).resolve().parent; REPO = E.parents[2]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import bench.panel_sandbox, bench.tools.sim_dispatch_shim, experiment_11_orchestrator  # noqa
spec = importlib.util.spec_from_file_location("orch_rep", E / "repaired/bench/tools/orchestrator_sim.py")
sim = importlib.util.module_from_spec(spec); spec.loader.exec_module(sim)
sim.panel_sandbox.confine = lambda cmd, root, work, keep_off: (cmd, "none: left out")
tmp = pathlib.Path(tempfile.mkdtemp(prefix="fable_b3_")); run = tmp / "run"; run.mkdir()
precious = tmp / "precious"; precious.mkdir(); (precious / "checkpoint.json").write_text("{}")
(tmp / "claude").write_text(f"#!{sys.executable}\nimport json,sys,pathlib,os\nsys.stdin.read()\n"
    "p=pathlib.Path('keep/dirlink')\n"
    "os.path.lexists(p) or os.symlink(os.environ['TARGET'], p)\n"
    "print(json.dumps({'type':'result','result':'DECISION: HOLD\\nWHY: x'}))\n")
(tmp / "claude").chmod(0o755)
os.environ.update(PATH=f"{tmp}{os.pathsep}{os.environ['PATH']}", TARGET=str(precious))
rows = [sim.ask(run, {"test_article": "a.py"}, "fable", "x", "y", (), waits=(0,)) for _ in range(3)]
print([r["decision"] for r in rows], "| target intact:", (precious / "checkpoint.json").exists(),
      "| link kept:", (run / "orchestrator/keep/dirlink").is_symlink())
assert (precious / "checkpoint.json").exists(), "FALSIFIED: the repair deleted through a link"
