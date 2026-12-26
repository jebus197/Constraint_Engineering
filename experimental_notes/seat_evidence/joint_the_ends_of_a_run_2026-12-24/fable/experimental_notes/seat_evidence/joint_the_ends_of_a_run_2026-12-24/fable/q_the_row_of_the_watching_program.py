# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4901aa6dbc9e29d582e84ca5de3927bccd593716f98cdf64ff1246ba484bd8f4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The 4th record of a played run: what the watching program would write for it. The real
`read_outcome` (scripts/cy_watchdog_2026-10-02.py) and `classify` (bench/tools/cy_actuator_2026-11-03.py),
given the run's folder and the exit code of its last leg.
usage: python3 -B q_the_row_of_the_watching_program.py <run folder>=<exit code> [...]"""
import importlib.machinery, importlib.util, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve()
REPO = next(p for p in HERE.parents if (p / "bench/runner_core.py").is_file())


def load(path, name):
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    m = importlib.util.module_from_spec(importlib.util.spec_from_loader(name, loader))
    sys.modules[name] = m
    loader.exec_module(m)
    return m


W = load(REPO / "scripts/cy_watchdog_2026-10-02.py", "cy_watchdog_for_the_row")
A = load(REPO / "bench/tools/cy_actuator_2026-11-03.py", "cy_actuator_for_the_row")
for arg in sys.argv[1:]:
    folder, code = arg.rsplit("=", 1)
    run = pathlib.Path(folder)
    log = run / "no_such.log"
    verdict, detail = W.read_outcome(log, run)
    row = A.classify(int(code), {"pid": 2 ** 22 + 7, "ended": True, "verdict": verdict, "detail": detail})
    report = run / "played_report.json"
    said = json.loads(report.read_text()) if report.is_file() else {}
    print(f"{run.parent.name}/{run.name}, exit code {code}")
    print(f"   report : converged_at {said.get('converged_at')} | {str(said.get('stop_reason'))[:110]}")
    print(f"   watch  : {verdict} | {str(detail)[:150]}")
    print(f"   row    : {row['decision']} | {row['reason'][:230]}")
