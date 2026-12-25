# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5873d64af7b6defa05d9ebaf2c84f16d175bb5fc48827be6a9c36ff4ed402259
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Calls tests of class TestARunStartsOnlyInAThrowawayCopy of the resume guard file by hand,
without pytest: the real wrapper and the real supervisor in a tiny git project, with a made-up
launcher and a made-up orchestrator.   python3 E_wrapper_by_hand.py [test name ...]"""
import importlib.util, pathlib, sys, tempfile, traceback
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
spec = importlib.util.spec_from_file_location("_resume_guard", REPO / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
cls = T.TestARunStartsOnlyInAThrowawayCopy
names = sys.argv[1:] or ["test_it_runs_in_the_copy_and_the_result_comes_back",
                         "test_a_paused_run_is_recorded_and_carries_on_in_a_new_copy",
                         "test_a_run_cut_off_while_its_copy_is_made_can_be_started_again",
                         "test_the_orchestrator_carries_a_paused_run_on_in_the_same_copy"]
failed = 0
for name in names:
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="wrapper_by_hand_"))
    try:
        getattr(cls(), name)(T.Project(tmp))
        print("passed   ", name)
    except Exception:
        failed += 1
        print("FAILED   ", name, "\n", traceback.format_exc()[-1500:])
print(f"{len(names) - failed} passed, {failed} failed")
sys.exit(1 if failed else 0)
