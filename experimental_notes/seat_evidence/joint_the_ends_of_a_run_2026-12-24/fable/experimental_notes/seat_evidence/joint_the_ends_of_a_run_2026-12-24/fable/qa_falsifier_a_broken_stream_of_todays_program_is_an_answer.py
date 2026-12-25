# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b6455330811d93ff554c2845a1a62ad2d3b9d8ca2a115fea646d95f78a190df5
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# FALSIFIER: a partial answer that ends in what Claude Code 2.1.346 says of a broken stream is
# returned as the seat's answer (exit code 0), on the first route and on the backup route.
# usage: python3 -B <this file> [path of the experiment_11_orchestrator.py to test]  (default: the real one)
import contextlib, importlib.machinery, importlib.util, io, pathlib, subprocess, sys, types
REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())      # run from the project, or from where it lies
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(REPO / "bench/tools")]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    if len(sys.argv) > 1:                  # the module that holds the stall test, as it was
        loader = importlib.machinery.SourceFileLoader(
            "experiment_11_orchestrator", str(pathlib.Path(sys.argv[1]).resolve()))
        O = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        sys.modules[loader.name] = O
        loader.exec_module(O)
    import sim_dispatch_shim as S          # the REAL shim, nothing retyped
import experiment_11_orchestrator as O
assert S.stalled_mid_stream is O.stalled_mid_stream, "the shim does not use the module under test"
S.time.sleep = lambda *_a: None            # the 20 s and 40 s between attempts
BROKEN = ("FINDING_ID: F1\nSEVERITY: 0.6\nDESCRIPTION: the store keeps a record it promised to drop\n\n"
          "FINDING_ID: F2\nSEVERITY: 0.\n\n"
          "API Error: The response stopped arriving. The response above may be incomplete.")
GOOD = "FINDING_ID: F1\nSEVERITY: 0.6\nDESCRIPTION: " + "a whole answer " * 20
calls = []
def run(*a, **k):
    calls.append(1)
    return subprocess.CompletedProcess(a, 0, stdout=BROKEN if len(calls) == 1 else GOOD, stderr="")
S.subprocess.run = run
MC = types.SimpleNamespace(label="CC2-SIM", api="sim")
shim = S.make_shim(model="opus", timeout=60)
with contextlib.redirect_stdout(io.StringIO()):
    first, _ = shim(MC, "p", "c", require_substance=True)
    calls.clear()
    backup, _ = S.make_multiturn_shim(shim)(MC, "p", "c", "code", 3, "pattern", None)
taken = [route for route, text in (("first route", first), ("backup route", backup))
         if "may be incomplete" in text]
assert not taken, (f"FALSIFIED: the broken stream was returned as the seat's answer on the {' and the '.join(taken)}, "
                   f"its 2nd finding cut off in mid-line")
print("clean: the broken stream was asked again on both routes and the whole answer came back")
