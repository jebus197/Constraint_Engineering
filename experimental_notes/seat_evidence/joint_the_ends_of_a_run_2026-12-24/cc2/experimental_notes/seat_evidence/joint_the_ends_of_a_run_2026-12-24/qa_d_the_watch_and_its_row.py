# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 72d666559d4a3e109e933efec87b9f19e56d859633a8325907115d25a08272ff
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The watch's verdict and the watching program's row for a played run folder, by the REAL
read_outcome (scripts/cy_watchdog_2026-10-02.py) and classify (bench/tools/cy_actuator_2026-11-03.py).
usage: python3 -B <this file> <run folder> <exit code of the run>"""
import importlib.machinery, importlib.util, pathlib, sys
REPO = pathlib.Path.cwd()
def load(rel, name):
    loader = importlib.machinery.SourceFileLoader(name, str(REPO / rel))
    m = importlib.util.module_from_spec(importlib.util.spec_from_loader(name, loader))
    sys.modules[name] = m
    loader.exec_module(m)
    return m
W = load("scripts/cy_watchdog_2026-10-02.py", "watch_under_test")
A = load("bench/tools/cy_actuator_2026-11-03.py", "actuator_under_test")
run, code = pathlib.Path(sys.argv[1]), int(sys.argv[2])
verdict, detail = W.read_outcome(run / "no_such.log", run)
print("watch:", verdict, "|", str(detail)[:220])
row = A.classify(code, {"pid": 2 ** 22 + 7, "ended": True, "verdict": verdict, "detail": detail})
print("row:", row["decision"], "|", row["reason"][:300])
