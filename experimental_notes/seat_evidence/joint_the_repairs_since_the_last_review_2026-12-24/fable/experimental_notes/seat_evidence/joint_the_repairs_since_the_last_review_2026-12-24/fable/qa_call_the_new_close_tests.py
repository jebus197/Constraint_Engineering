# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6b49ed63794f538108e6c1b1a581477a8213b7a651875abd689aecc011c99f1d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls every test of bench/tests/test_a_run_cut_off_late_in_its_close_is_the_same_run_2026-12-24.py
directly, with no pytest (the brief forbids it on his machine).  With a 2nd project root as
argv[1] the legs are played by THAT project's runner: the overlay `as_dispatched` holds the
runner as it was dispatched, which is the break these tests are there to notice."""
import importlib.util, pathlib, sys, tempfile, time
REPO = pathlib.Path(__file__).resolve().parents[4]
spec = importlib.util.spec_from_file_location(
    "the_new_close_tests",
    REPO / "bench/tests/test_a_run_cut_off_late_in_its_close_is_the_same_run_2026-12-24.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
repo = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO
tmp = pathlib.Path(tempfile.mkdtemp(prefix="qa_close_tests_"))
t0 = time.time()
try:
    record = T.play_them(tmp, repo)
except AssertionError as exc:
    print("THE LEGS DID NOT END AS THE TEST EXPECTS:", str(exc)[-600:]); print("FAILED: the fixture"); sys.exit(1)
print(f"legs played in {time.time() - t0:.0f} s by the runner of {repo}")
case = T.TestARunCutOffLateInItsCloseIsTheSameRun()
calls = [(n, (f,)) for n in ("test_a_halted_run_cut_off_in_its_close_stays_halted",
                              "test_a_run_cut_off_after_its_sweep_records_the_same") for f in T.FILES]
calls += [(n, ()) for n in ("test_the_halted_run_plays_no_round_after_its_halt",
                            "test_the_sweep_cleared_something_and_the_cut_came_after_it",
                            "test_the_report_says_whether_the_run_ever_paused")]
failed = 0
for name, args in calls:
    try:
        getattr(case, name)(record, *args); print("PASSED", name, *args)
    except (AssertionError, KeyError) as exc:
        failed += 1; print("FAILED", name, *args, "--", type(exc).__name__, str(exc)[:260].replace("\n", " "))
print(f"{len(calls) - failed} passed, {failed} failed")
