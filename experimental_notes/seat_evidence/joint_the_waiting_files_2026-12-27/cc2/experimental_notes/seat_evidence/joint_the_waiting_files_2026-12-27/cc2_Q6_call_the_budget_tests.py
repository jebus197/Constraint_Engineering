# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 72b002e53f7cecdee6c711c0944b35fd8d33c9fdc0cfa42e98049a1e52c39fda
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Q6, seat cc2: call every test of bench/tests/test_the_cy_refusal_budget_binds_2026-11-22.py by hand
(no pytest), against the gate named by CDSFL_CY_GATE_PATH (the file's own seam) or the live one.
xfail(strict) tests must FAIL; skipped classes are left out. Prints a line per test and a total."""
import importlib.util, inspect, os, pathlib, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
T = REPO / "bench/tests/test_the_cy_refusal_budget_binds_2026-11-22.py"
spec = importlib.util.spec_from_file_location("budget_tests", T)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
gate_fixture = mod.gate.__wrapped__ if hasattr(mod.gate, "__wrapped__") else None

class MP:
    def __init__(self): self.saved = {}
    def setenv(self, k, v): self.saved.setdefault(k, os.environ.get(k)); os.environ[k] = v
    def undo(self):
        for k, v in self.saved.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)

def make_gate():
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="cc2_q6t_"))
    mp = MP(); mp.setenv("CDSFL_CY_STATE", str(tmp / "state.json"))
    s = importlib.util.spec_from_file_location("cy_gate_under_test", mod.GATE)
    m = importlib.util.module_from_spec(s); sys.modules["cy_gate_under_test"] = m; s.loader.exec_module(m)
    return m, mp

passed = failed = 0
for cname, cls in inspect.getmembers(mod, inspect.isclass):
    if not cname.startswith("Test") or cls.__module__ != mod.__name__:
        continue
    if any(mk.name == "skip" for mk in getattr(cls, "pytestmark", [])):
        print(f"  skip  {cname}"); continue
    for fname, fn in inspect.getmembers(cls, inspect.isfunction):
        if not fname.startswith("test"):
            continue
        xfail = any(mk.name == "xfail" for mk in getattr(fn, "pytestmark", []))
        g, mp = make_gate()
        try:
            fn(cls(), g); ok = not xfail
        except AssertionError:
            ok = xfail
        finally:
            mp.undo()
        passed += ok; failed += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {cname}.{fname}{' (xfail strict)' if xfail else ''}")
print(f"gate under test: {mod.GATE}\\n{passed} as expected, {failed} not")
