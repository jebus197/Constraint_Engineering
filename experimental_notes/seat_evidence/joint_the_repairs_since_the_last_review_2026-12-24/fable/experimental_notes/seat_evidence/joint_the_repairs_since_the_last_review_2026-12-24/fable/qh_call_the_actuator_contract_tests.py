# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 7ad5cbbce1262389dca5e1ea2bc01afe55cb8204bfb4e613d6d0ce107148f782
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls every test of TestG2NeverResumesALiveRun and TestG4AnythingUnrecognisedHolds in
bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py directly (no pytest), and the
tests of the event channel and the scorer that take a classify() row, on the actuator as it
stands -- or on the file given as argv[1]."""
import importlib.util, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[4]
def load(path, name):
    import importlib.machinery
    spec = importlib.util.spec_from_file_location(
        name, path, loader=importlib.machinery.SourceFileLoader(name, str(path)))
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m
T = load(REPO / "bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py", "the_contract_tests")
A = load(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else T.ACT, "_actuator_guard")
passed = failed = 0
for cls in (T.TestG2NeverResumesALiveRun, T.TestG4AnythingUnrecognisedHolds):
    for name in sorted(n for n in dir(cls) if n.startswith("test_")):
        try:
            getattr(cls(), name)(A); passed += 1; print("PASSED", name)
        except (AssertionError, KeyError) as exc:
            failed += 1; print("FAILED", name, "--", type(exc).__name__, str(exc)[:160].replace("\n", " "))
print(f"{passed} passed, {failed} failed")
