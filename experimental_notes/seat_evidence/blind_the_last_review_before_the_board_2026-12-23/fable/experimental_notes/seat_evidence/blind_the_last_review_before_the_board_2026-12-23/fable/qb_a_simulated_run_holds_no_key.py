# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 04b0457982b23477adb038c884e7d2327fac8331d9bb242f0848d0ccd524dd94
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable`. QUESTION B -- does a simulated run hold a vendor key it was started with?

Imports the REAL bench/tools/run_simulated_experiment.py (or the file given), puts a
DUMMY key in the environment the way an exported shell variable would arrive, runs
the steps `main()` runs before its first dispatch, and then asks the REAL
`immune_agents._verify_deepseek_formal` -- the 1 call site that reaches a vendor
without the seam -- what it would do.

No network either way: the paid-host block is installed first and no proxy is set,
so an attempted call is refused at the name lookup.

FALSIFIED is printed iff the run still holds the key at its first dispatch.
usage: qb_a_simulated_run_holds_no_key.py [path to run_simulated_experiment.py]
"""
import ast, importlib.util, os, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[4]
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "bench/tools/run_simulated_experiment.py"
for p in (str(REPO), str(REPO / "bench")):
    sys.path.insert(0, p)
for k in ("HTTPS_PROXY", "https_proxy", "ALL_PROXY", "all_proxy", "HTTP_PROXY", "http_proxy"):
    os.environ.pop(k, None)
os.environ["DEEPSEEK_API_KEY"] = "dummy-not-a-key"
os.environ["GITHUB_TOKEN"] = "dummy-not-a-token"
os.environ["FABLE_HARMLESS"] = "stays"

spec = importlib.util.spec_from_file_location("rse_under_test", SRC)
RSE = importlib.util.module_from_spec(spec); sys.modules["rse_under_test"] = RSE
spec.loader.exec_module(RSE)

# what main() does before its first dispatch, read from main() itself
tree = ast.parse(SRC.read_text(encoding="utf-8"))
main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
calls = [n.func.id for n in ast.walk(main) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
order = [c for c in calls if c in ("install_paid_tripwire", "hold_no_vendor_key")]
lines = {c: min(n.lineno for n in ast.walk(main) if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Name) and n.func.id == c) for c in set(order)}
shim = min(n.lineno for n in ast.walk(main) if isinstance(n, ast.Call)
           and ast.unparse(n.func) == "SHIM.install")
print("main() calls, by line:", lines, "| SHIM.install at", shim)
RSE.install_paid_tripwire()
if "hold_no_vendor_key" in lines and lines["hold_no_vendor_key"] < shim:
    print("removed:", RSE.hold_no_vendor_key())
else:
    print("main() removes nothing before its first dispatch")

import immune_agents
v = immune_agents._verify_deepseek_formal("2 + 2 = 4")
print("the specialist said:", v.evidence[:110])
held = [k for k in ("DEEPSEEK_API_KEY", "GITHUB_TOKEN") if k in os.environ]
print("still held:", held, "| harmless variable kept:", os.environ.get("FABLE_HARMLESS") == "stays")
if held or "not set" not in v.evidence:
    print("the run holds a key at its first dispatch, and the specialist tried to call the vendor")
    print("FALSIFIED")
