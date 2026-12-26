# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6f88e176d1b3dec38897e02a9587d7b346439d3f793e946365c83b281aef8146
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B: what the seal refuses, and what the report on disk holds that the seal does not.

Takes the REAL `_floats_to_strings` out of bench/reference_runner_v3.py (by its syntax tree, so
the 1.3 MB runner is not imported) and the REAL VerificationChain. Prints FALSIFIED per claim.

    python3 -B <this> [PROJECT]
"""
import ast, json, pathlib, sys
from typing import Any
REPO = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
src = (REPO / "bench/reference_runner_v3.py").read_text(encoding="utf-8")
tree = ast.parse(src)
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_floats_to_strings")
ns = {"json": json, "Any": Any}
exec(compile(ast.Module([fn], []), "reference_runner_v3._floats_to_strings", "exec"), ns)
F = ns["_floats_to_strings"]
from bench.verification_chain import VerificationChain

# 1. a key that JSON cannot write: `default=str` is not asked about keys
try:
    F({"pairs": {("CC2-SIM", "Fable-SIM"): 0.5}})
    print("NOT FALSIFIED: a tuple key is sealed")
except TypeError as e:
    print(f"FALSIFIED: a dict keyed by a pair stops the seal: TypeError: {e}")

# 2. 2 reports that differ on disk, 1 sealed record
a, b = {"r_k": 0.41383412}, {"r_k": 0.41383449}
print(("FALSIFIED: " if F(a) == F(b) else "NOT FALSIFIED: ")
      + f"{a} and {b} seal to the same record {F(a)}")
ch = VerificationChain()
ch.append_record(artifact_type="experiment_report", payload=F(a), recorded_by="x", metadata={})
ch.seal_epoch()
print("   the chain verifies:", ch.verify_chain()[0], "| and nothing in it can tell the 2 apart")

# 3. what the report on disk gains after the seal: the order of the assignments in run_experiment
run = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "run_experiment")
seal_line = next(n.lineno for n in ast.walk(run) if isinstance(n, ast.Call)
                 and getattr(n.func, "attr", "") == "append_record"
                 and any(k.arg == "artifact_type" and getattr(k.value, "value", "") == "experiment_report"
                         for k in n.keywords))
write_line = next(n.lineno for n in ast.walk(run) if isinstance(n, ast.Call)
                  and getattr(n.func, "id", "") == "_write_report_json")
after = set()
for n in ast.walk(run):
    if not (seal_line < getattr(n, "lineno", 0) < write_line):
        continue
    if isinstance(n, ast.Assign):
        for t in n.targets:
            if isinstance(t, ast.Subscript) and getattr(t.value, "id", "") == "result":
                after.add(getattr(t.slice, "value", "?"))
    if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "update" and getattr(n.func.value, "id", "") == "result":
        after.add("result.update(" + ast.unparse(n.args[0])[:40] + ")")
print(f"   the report is sealed at line {seal_line} and written at line {write_line}")
print(("FALSIFIED: " if after else "NOT FALSIFIED: ")
      + f"{len(after)} part(s) of the report are written after its seal: {sorted(after)}")
