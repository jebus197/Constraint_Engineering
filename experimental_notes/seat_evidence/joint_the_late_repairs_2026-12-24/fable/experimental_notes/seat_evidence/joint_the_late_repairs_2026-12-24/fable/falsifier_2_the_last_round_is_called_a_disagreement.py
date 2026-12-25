# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3b6cd89f91674daa679d04ecb2f9df5a385eabb943ec466c1077ba4a4f326b98
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# FALSIFIER: a run that used its last round is logged as a disagreement between run and watch.
# usage: python3 -B <this file> [path of the cy_actuator to test]   (default: the real one)
import importlib.machinery, importlib.util, pathlib, sys
REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())      # run from the project, or from where it lies
ACT = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / "bench/tools/cy_actuator_2026-11-03.py"
loader = importlib.machinery.SourceFileLoader("cy_actuator_under_test", str(ACT))
A = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
sys.modules[loader.name] = A
loader.exec_module(A)                      # the REAL classify, nothing retyped
# What the watch writes for a run that played its last round and exited 0 (read_outcome: BAD).
pulse = {"pid": 2 ** 22 + 7, "ended": True, "verdict": "BAD",
         "detail": "status='INCOMPLETE' reason='UNRECORDED_STOP (the round loop exited by a path "
                   "that names no reason; see the run log)'"}
row = A.classify(0, pulse)
assert row["decision"] == "HOLD", row
assert "disagree" not in row["reason"], f"FALSIFIED: {row['reason']}"
print("clean: HOLD, and not called a disagreement")
