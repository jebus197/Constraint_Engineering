# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d7ade87d07b4c8ae5a15df5d671bff6f8743dde40b1ef91f1d5d651b99e07c2b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A(d). The author's own END-TO-END test of the memory rule, CALLED DIRECTLY (no pytest):
bench/tests/test_the_watchdog_probe_contract_holds_2026-11-03.py::test_a_runaway_program_is_ended_and_the_run_goes_on

    python3 -B qa_d_call_the_authors_end_to_end_test.py [path of a watchdog file to test instead]

With a path, the test is pointed at that file (the pristine copy kept beside this script)."""
import importlib.util, pathlib, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[4]
spec = importlib.util.spec_from_file_location(
    "t", REPO / "bench/tests/test_the_watchdog_probe_contract_holds_2026-11-03.py")
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
if len(sys.argv) > 1:
    # the watchdog loads chunked_suite from beside itself: give the copy the same neighbours
    box = pathlib.Path(tempfile.mkdtemp())
    for name in ("chunked_suite_2026-11-30.py",):
        (box / name).write_bytes((REPO / "scripts" / name).read_bytes())
    (box / "cy_watchdog_2026-10-02.py").write_bytes(pathlib.Path(sys.argv[1]).read_bytes())
    t.WATCHDOG = box / "cy_watchdog_2026-10-02.py"
try:
    t.test_a_runaway_program_is_ended_and_the_run_goes_on(pathlib.Path(tempfile.mkdtemp()))
except AssertionError as e:
    print("FALSIFIED: the author's test FAILS here:", str(e)[:300].replace("\n", " | "))
    sys.exit(1)
print("NOT FALSIFIED: the author's test passes here")
