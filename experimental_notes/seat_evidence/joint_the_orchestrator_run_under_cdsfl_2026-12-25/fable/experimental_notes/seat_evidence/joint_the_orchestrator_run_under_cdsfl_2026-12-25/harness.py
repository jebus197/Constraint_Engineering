# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: cc12a891ea4d875d14ec49a42ca3745c415e4a363c70da3f9a75b40acfaaf686
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Shared by the scripts of this folder: the REAL actuator and the REAL orchestrator module, loaded
by path, and the scripted run of the guard file (`PLAY`, `_Scripted`), imported from that file.
No pytest is started: the guard file is imported and its pieces are called by hand.

    load(actuator_path=None)  ->  (A, sim, T)      T is the guard module
    play(A, sim, T, where, legs, answers=("GO ON",), hil=None, **times)
"""
import importlib.util
import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[3]
for p in (str(REPO), str(REPO / "bench"), str(REPO / "bench" / "tools")):
    if p not in sys.path:
        sys.path.insert(0, p)


def _by_path(name, path):
    import importlib.machinery                      # a kept copy ends in .txt
    spec = importlib.util.spec_from_file_location(
        name, path, loader=importlib.machinery.SourceFileLoader(name, str(path)))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def load(actuator_path=None, sim_path=None):
    A = _by_path("_actuator_seat", actuator_path or REPO / "bench/tools/cy_actuator_2026-11-03.py")
    sim = _by_path("_orchestrator_seat", sim_path or REPO / "bench/tools/orchestrator_sim.py")
    T = _by_path("_guard_seat", REPO / "bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py")
    return A, sim, T


def play(A, sim, T, where, legs, answers=("GO ON",), hil=None, orch=None, **times):
    where = pathlib.Path(where)
    here = where / f"run{len(list(where.iterdir()))}"
    here.mkdir()
    for name, text in (("legs.json", json.dumps(legs)), ("play.py", T.PLAY), ("turns", "0")):
        (here / name).write_text(text)
    orch = orch or T._Scripted(sim, answers, hil or {})
    code = A.conduct([sys.executable, str(here / "play.py"), str(here)], here, here, orch,
                     "fable", **{"look_s": 0.1, "alerts_s": 0, "quiet_s": 60,
                                 "hil_s": 0.5, "settle_s": 0, **times})
    read = lambda name: [json.loads(x) for x in (here / name).read_text().splitlines()]  # noqa: E731
    return code, read("calls.jsonl"), orch.told, read("actuator_decisions.jsonl"), here
