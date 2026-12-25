# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b4e26beb3402161e6060fe45e65f95ea5e18472bb57b4307eaf80d1c2fc5f613
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""C(b): the count taken at the moment of the end fails once (a read error in the waiting
thread only). What does `conduct` of bench/tools/cy_actuator_2026-11-03.py do? Real module, the
test file's played run and scripted orchestrator; no Claude program."""
import importlib.util, json, pathlib, sys, tempfile, threading
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
rel_t = "bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py"
spec = importlib.util.spec_from_file_location("the_tests", REPO / rel_t)
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
act = importlib.util.spec_from_file_location("_act", REPO / "bench/tools/cy_actuator_2026-11-03.py")
A = importlib.util.module_from_spec(act); sys.modules["_act"] = A; act.loader.exec_module(A)
s = importlib.util.spec_from_file_location("_sim", REPO / "bench/tools/orchestrator_sim.py")
sim = importlib.util.module_from_spec(s); s.loader.exec_module(sim)
with tempfile.TemporaryDirectory() as tmp:
    here = pathlib.Path(tmp)
    legs = [[("turn", 1), ("exit", 1)], [("exit", 0)]]
    for name, text in (("legs.json", json.dumps(legs)), ("play.py", T.PLAY), ("turns", "0")):
        (here / name).write_text(text)
    orch = T._Scripted(sim, ("GO ON",), {})
    real_rows = orch.rows
    def rows(folder, name):           # fails in the thread that counts at the end, once
        if threading.current_thread() is not threading.main_thread():
            raise OSError("a read that failed at the moment of the end")
        return real_rows(folder, name)
    orch.rows = rows
    try:
        code = A.conduct([sys.executable, str(here / "play.py"), str(here)], here, here, orch, "fable",
                         look_s=0.1, alerts_s=0, quiet_s=60, hil_s=0.5, settle_s=0)
        print("conduct returned", code, "| turns", len(orch.told))
    except Exception as exc:  # noqa: BLE001
        rec = [json.loads(x) for x in (here / "actuator_decisions.jsonl").read_text().splitlines()]
        print(f"conduct DIED: {type(exc).__name__}: {exc} | turns {len(orch.told)} | "
              f"rows of the supervisor {[(r['decision'], r['acted']) for r in rec]} | "
              f"the orchestrator was not told of the end: {not any('has ended' in t for t in orch.told)}")
