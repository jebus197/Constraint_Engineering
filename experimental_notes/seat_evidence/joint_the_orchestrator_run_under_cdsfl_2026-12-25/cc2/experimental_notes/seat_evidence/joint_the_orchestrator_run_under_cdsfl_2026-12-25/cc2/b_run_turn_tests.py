# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f642eb53e5b8a099f9919b94d6e0cea07fbf3e4d998bf34f457ca31a0e510e64
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Run tests of TestATurnOfTheOrchestrator without pytest, on the SHIPPED or REPAIRED
orchestrator_sim.py. The test module is the repaired copy (it holds the new test).
The fence is left out (sandbox-exec cannot be applied inside this seat's own sandbox); the
copy-back under test runs in the supervising program, not behind the fence.
python3 b_run_turn_tests.py shipped|repaired test_name ..."""
import importlib.util, inspect, pathlib, sys, tempfile
import pytest
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
which, names = sys.argv[1], sys.argv[2:]
rel_t = "bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py"
spec = importlib.util.spec_from_file_location("the_tests", HERE / "repaired" / rel_t)
T = importlib.util.module_from_spec(spec); T.__file__ = str(REPO / rel_t)
src = (HERE / "repaired" / rel_t).read_text()
exec(compile(src, str(REPO / rel_t), "exec"), T.__dict__)
rel = "bench/tools/orchestrator_sim.py"
def load_sim():
    path = HERE / "repaired" / rel if which == "repaired" else REPO / rel
    s = importlib.util.spec_from_file_location("_orchestrator_guard", path)
    m = importlib.util.module_from_spec(s); m.__file__ = str(REPO / rel)
    exec(compile(path.read_text(), str(REPO / rel), "exec"), m.__dict__)
    m.panel_sandbox.confine = lambda cmd, *a, **k: (cmd, "none: left out by this probe")
    return m
def raw(fx):
    return getattr(fx, "__wrapped__", None) or fx._get_wrapped_function()
print("orchestrator_sim:", which)
failed = 0
for name in names:
    sim = load_sim()
    mp = pytest.MonkeyPatch()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        inst = T.TestATurnOfTheOrchestrator()
        try:
            turn = raw(T.TestATurnOfTheOrchestrator.turn)(inst, sim, tmp, mp)
            fn = getattr(inst, name)
            kw = {"turn": turn, "sim": sim, "tmp_path": tmp, "monkeypatch": mp}
            fn(**{k: kw[k] for k in inspect.signature(fn).parameters})
            print("PASSED", name)
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print("FAILED", name, type(exc).__name__, str(exc)[:300])
        finally:
            mp.undo()
            for p in tmp.rglob("*"):
                try: p.chmod(0o755)
                except OSError: pass
print(f"{len(names) - failed} passed, {failed} failed")
