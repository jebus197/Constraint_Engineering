# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ae6bdb1bc0181eab1d58c55e6f32bf541f31cc3fe9c7b2982c132678ead764b8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Ticket pf:5f31a349111a says that 1 test file stays red on every tree that holds the run. Its functions are called directly here
(no pytest run), and the analysis is searched for the ticket. usage: the_file_that_stays_red.py TREE"""
import importlib.util, inspect, pathlib, sys
TREE = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(TREE)); sys.dont_write_bytecode = True
import pytest  # noqa: E402
name = "test_stated_gate_count_matches_measurement_2026-09-07.py"
spec = importlib.util.spec_from_file_location("stated", TREE / "bench/tests" / name)
m = importlib.util.module_from_spec(spec); sys.modules["stated"] = m; spec.loader.exec_module(m)
todo = [(n, f) for n, f in vars(m).items() if n.startswith("test_") and inspect.isfunction(f)]
for cn, c in vars(m).items():
    if cn.startswith("Test") and inspect.isclass(c):
        todo += [(f"{cn}.{n}", getattr(c(), n)) for n in vars(c) if n.startswith("test_")]
red = 0
for n, f in todo:
    if [p for p in inspect.signature(f).parameters if p != "self"]:
        print("not called (fixture):", n); continue
    try:
        f(); print("PASS", n)
    except AssertionError as e:
        red += 1; print("FAIL", n, "|", " ".join(str(e).split())[:260])
    except pytest.skip.Exception as e:
        print("SKIP", n, e)
note = (TREE / "experimental_notes/The_Orchestrator_Run_Analysis_2026-12-26.md").read_text()
print(f"red: {red} of {len(todo)} | the analysis names pf:5f31a349111a: {'5f31a349111a' in note} | it speaks of a red test: {'red' in note.lower().split()}")
assert red == 0 or "5f31a349111a" in note, "FALSIFIED: a test file is red on this tree and the analysis does not say so"
