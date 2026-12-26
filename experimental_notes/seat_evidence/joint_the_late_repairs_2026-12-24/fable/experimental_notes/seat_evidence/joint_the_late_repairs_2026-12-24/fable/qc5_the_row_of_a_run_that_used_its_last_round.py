# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ce1ca7cb0eeffbb73fbe564aa9864ec68da7780a7d8445d23dbdc46cc0856db1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION C, finding C1: what the watching program writes when a run simply used its last round.

The end signal is the one fork B's played 3-round run wrote (`whole`: INCOMPLETE, the runner's
UNRECORDED_STOP, kept on purpose for a round-cap exit); the watch's verdict is made by the REAL
read_outcome; the row by the REAL classify of the actuator file given.

usage: python3 -B qc5_...py <REPO> [<actuator file>]
Prints FALSIFIED iff the row of such a run says that the run and its watch DISAGREE.
"""
import importlib.machinery, importlib.util, json, pathlib, sys, tempfile
REPO = pathlib.Path(sys.argv[1]).resolve()
ACT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else REPO / "bench/tools/cy_actuator_2026-11-03.py"


def load(path, name):
    spec = importlib.util.spec_from_loader(name, importlib.machinery.SourceFileLoader(name, str(path)))
    mod = importlib.util.module_from_spec(spec); sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


W, A = load(REPO / "scripts/cy_watchdog_2026-10-02.py", "watch"), load(ACT, "act")
ENDS = {
    "used its last round": {"status": "INCOMPLETE", "reason": "UNRECORDED_STOP (the round loop exited by a "
                            "path that names no reason; see the run log)"},
    "ran out of time": {"status": "INCOMPLETE", "reason": "WALL_CLOCK_CAP: 10805 s had passed, of 10800 s "
                        "allowed, before round 5 could start"},
    "halted by the alarm": {"status": "INCOMPLETE", "reason": "HALTED_IRREDUCIBLE_QUEUE_ALARM"},
    "converged": {"status": "CONVERGED", "reason": "CRITICAL_QUIESCENCE_CONVERGED"},
}
bad = []
for name, signal in ENDS.items():
    d = pathlib.Path(tempfile.mkdtemp(prefix="qc5_"))
    (d / "completion_signal.json").write_text(json.dumps(signal))
    verdict, detail = W.read_outcome(d / "console.log", d)
    row = A.classify(0, {"written_at": 1e9, "pid": 999999, "ended": True, "verdict": verdict, "detail": detail})
    print(f"{name:20s} watch {verdict:6s} -> {row['decision']}: {row['reason']}\n")
    if name != "converged" and (row["decision"] != "HOLD" or "disagree" in row["reason"]):
        bad.append(name)
    if name == "converged" and row["decision"] != "DONE":
        bad.append(name)
print(f"FALSIFIED: the row calls {bad} a disagreement between the run and its watch (or a "
      f"convergence is not DONE)" if bad else
      "NOT FALSIFIED: every end that is no convergence is HOLD and none is called a disagreement")
