# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 154f64542eb92615604bdb74ff4b249b20cca862f0a996efdaca84165e8a90d3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Question D (a): which trees does the orchestrator's fence close? Asks the REAL
`orchestrator_sim.ask` and reads what it hands `panel_sandbox.confine`; nothing is started.
   python3 D_orchestrator_fence.py [path of an orchestrator_sim.py to ask instead]"""
import importlib.util, pathlib, sys, tempfile

# A copy kept as `.py.txt` beside these scripts has no loader of its own: give it the one of a source file.
import importlib.machinery as _machinery
_spec_of = importlib.util.spec_from_file_location
importlib.util.spec_from_file_location = lambda name, path, **kw: _spec_of(
    name, path, **{"loader": _machinery.SourceFileLoader(name, str(path)), **kw})
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
spec = importlib.util.spec_from_file_location("_orch_d", sys.argv[1] if len(sys.argv) > 1 else REPO / "bench/tools/orchestrator_sim.py")
sim = importlib.util.module_from_spec(spec); spec.loader.exec_module(sim)
sim.ROOT = REPO   # a copy asked from another folder would otherwise name that folder's own root as the project
closed = []
def confine(cmd, repo, cwd, also=(), unseen=()):
    closed.extend([str(repo), *(str(t) for t in also)])
    raise RuntimeError("seen")
sim.panel_sandbox.confine = confine
run = pathlib.Path(tempfile.mkdtemp(prefix="d_fence_"))
row = sim.ask(run, {}, "fable", "x", "y", ("/the/project",))
staged = sim.R._staged_root()
print("the turn stopped at:", row["failure"])
print("closed to the orchestrator:", closed)
print("the copies under review are staged below:", staged)
assert row["failure"] == "RuntimeError: seen", row["failure"]
if staged not in closed:
    print("FALSIFIED: the orchestrator can write into the copy the reviewers are handed")
    sys.exit(1)
print("held")
