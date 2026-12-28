# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 38178e994a4bf808c8f57e2e01fa739fb59b386ec914d12f761dc8faa7d5f020
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Q6, seat cc2: call the tests of bench/tests/test_the_cy_gate_releases_on_the_live_shape_2026-11-23.py
by hand (no pytest) against the repaired gate. That file scores the gate on the live board shape."""
import importlib.util, pathlib, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
T = REPO / "bench/tests/test_the_cy_gate_releases_on_the_live_shape_2026-11-23.py"
spec = importlib.util.spec_from_file_location("live_shape", T)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

class F:
    def mktemp(self, name): return pathlib.Path(tempfile.mkdtemp(prefix=f"cc2_{name}_"))
scored = m.scored.__wrapped__(F()) if hasattr(m.scored, "__wrapped__") else None
if scored is None:
    import inspect
    scored = inspect.unwrap(m.scored)(F())
ok = bad = 0
crits = m.test_each_admissibility_criterion_holds.pytestmark[0].args[1] if hasattr(m.test_each_admissibility_criterion_holds, "pytestmark") else []
for crit in crits:
    try:
        m.test_each_admissibility_criterion_holds(scored, crit); ok += 1; print("  ok  ", crit)
    except AssertionError as e:
        bad += 1; print("  FAIL", crit, str(e)[:120])
for name in ("test_the_live_shape_escapes_no_later_than_the_per_activity_budget",):
    try:
        getattr(m, name)(scored); ok += 1; print("  ok  ", name)
    except AssertionError as e:
        bad += 1; print("  FAIL", name, str(e)[:160])
try:
    m.test_this_guard_is_red_against_the_known_defective_form(pathlib.Path(tempfile.mkdtemp())); ok += 1
    print("  ok   test_this_guard_is_red_against_the_known_defective_form")
except AssertionError as e:
    bad += 1; print("  FAIL test_this_guard_is_red_against_the_known_defective_form", str(e)[:160])
print(f"{ok} passed, {bad} failed")
