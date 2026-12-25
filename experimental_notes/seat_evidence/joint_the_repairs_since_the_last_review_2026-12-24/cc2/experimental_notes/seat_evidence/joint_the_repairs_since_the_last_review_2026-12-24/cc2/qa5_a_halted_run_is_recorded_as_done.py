# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1168fb57a1ae9e5c947bf956836e6608467868d9331ea3cf278464f95cabf7e4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B20's 2nd program on a run the irreducible-queue alarm halted.

usage: python3 -B qa5_a_halted_run_is_recorded_as_done.py REPO ACTUATOR.py HALTED_RUN_DIR CONVERGED_RUN_DIR

Each run folder is one the rehearsal of qa1 left (exit 0 both times). The REAL watchdog
`read_outcome` judges each folder and its REAL `write_pulse` writes the pulse there, as at the end
of a watch; the actuator given on the command line then classifies exit 0 with that pulse. Prints
FALSIFIED when a halted run is recorded DONE, or when the reason says the watch agrees with it.
"""
import importlib.util, pathlib, sys

REPO, ACT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
cyw = load("cyw", REPO / "scripts/cy_watchdog_2026-10-02.py")
A = load("act", ACT)
bad = []
for label, d in (("halted", pathlib.Path(sys.argv[3])), ("converged", pathlib.Path(sys.argv[4]))):
    log = d / "console.log"; log.touch()
    verdict, detail = cyw.read_outcome(log, d)
    cyw.write_pulse(d / cyw.PULSE_NAME, log=log, pid=999999, rounds=1, last_size=0, ended=True,
                    verdict=verdict, detail=detail, interval=60)
    row = A.classify(0, A.read_pulse(d))
    print(f"  {label:9s} watch says {verdict:5s} -> {row['decision']:4s}: {row['reason'][:110]}")
    if label == "halted" and (row["decision"] == "DONE" or "agrees" in row["reason"]):
        bad.append("a halted run is recorded DONE, its watch said to agree")
    if label == "converged" and row["decision"] != "DONE":
        bad.append("a converged run is no longer DONE")
print("FALSIFIED: " + "; ".join(bad) if bad else "NOT FALSIFIED")
