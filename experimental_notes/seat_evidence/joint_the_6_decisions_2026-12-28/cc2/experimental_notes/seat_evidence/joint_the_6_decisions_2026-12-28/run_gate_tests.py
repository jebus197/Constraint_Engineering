# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a9b844c8cb8cabe2f9830b7ec91345d80b5954384f724c786152a32165b655fa
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 94b23e5a50db38a2c66dd8e34e4932c0cd4539695f389129bbf8a5fa990d4a98
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat cc2: calls every test of TestASecondSessionDoesNotRenewTheLimits (no pytest run) against a
gate loaded from the path given, with pytest's own MonkeyPatch and a scratch tmp_path."""
import importlib.util, inspect, pathlib, sys, tempfile
from _pytest.monkeypatch import MonkeyPatch
REPO = pathlib.Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("t", REPO / "bench/tests/test_a_shell_naming_the_runner_is_not_a_run_2026-11-08.py")
t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
gspec = importlib.util.spec_from_file_location("g", sys.argv[1])
gate = importlib.util.module_from_spec(gspec); gspec.loader.exec_module(gate)
cls = t.TestASecondSessionDoesNotRenewTheLimits
params = {"test_sessions_taking_turns_are_each_let_go_at_the_limit_of_1_activity": [{"sessions": ("A", "B")}, {"sessions": ("A", "B", "C")}],
          "test_a_damaged_state_starts_anew_and_does_not_switch_the_gate_off":
          [{"content": m.args[1]} for m in [] ] }
dam = [m for m in getattr(cls.test_a_damaged_state_starts_anew_and_does_not_switch_the_gate_off, "pytestmark", [])][0].args[1]
params["test_a_damaged_state_starts_anew_and_does_not_switch_the_gate_off"] = [{"content": c} for c in dam]
bad = 0
for name, fn in inspect.getmembers(cls, inspect.isfunction):
    if not name.startswith("test_"): continue
    for kw in params.get(name, [{}]):
        mp = MonkeyPatch()
        try:
            fn(cls(), gate=gate, tmp_path=pathlib.Path(tempfile.mkdtemp()), monkeypatch=mp, **kw)
            print("PASS", name, kw or "")
        except Exception as e:
            bad += 1; print("FAIL", name, kw or "", str(e)[:120])
        finally:
            mp.undo()
print("failures:", bad)
