# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 60b15ea33b7dc4f3b54e29a260dc20cd006ddade658d4c985bdf490030f37c7b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat cc2: calls every test of bench/tests/test_the_cy_refusal_budget_binds_2026-11-22.py (no pytest
run) with its own `gate` fixture body, which loads hooks/cy_monitor_gate.py on a tmp state file."""
import importlib.util, inspect, pathlib, sys, tempfile
from _pytest.monkeypatch import MonkeyPatch
REPO = pathlib.Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("tb", REPO / "bench/tests/test_the_cy_refusal_budget_binds_2026-11-22.py")
t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
fixture = t.gate.__wrapped__ if hasattr(t.gate, "__wrapped__") else t.gate.__pytest_wrapped__.obj
bad = n = 0
for cname, cls in inspect.getmembers(t, inspect.isclass):
    if not cname.startswith("Test"): continue
    for name, fn in inspect.getmembers(cls, inspect.isfunction):
        if not name.startswith("test_"): continue
        mp = MonkeyPatch(); tmp = pathlib.Path(tempfile.mkdtemp()); n += 1
        try:
            g = fixture(tmp, mp)
            g = next(g) if inspect.isgenerator(g) else g
            sig = inspect.signature(fn).parameters
            fn(cls(), **{k: v for k, v in (("gate", g), ("tmp_path", tmp), ("monkeypatch", mp)) if k in sig})
        except Exception as e:
            bad += 1; print("FAIL", cname, name, type(e).__name__, str(e)[:150])
        finally:
            mp.undo()
print(f"ran {n}, failures {bad}")
