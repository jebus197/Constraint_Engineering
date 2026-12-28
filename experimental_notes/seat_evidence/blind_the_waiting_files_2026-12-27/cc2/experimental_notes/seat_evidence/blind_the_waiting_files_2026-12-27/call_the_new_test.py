# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 18b521b143e9aadfbdbbb8289827479637af7b492e2f8c2c343f578e06b26502
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls the new test function of test_panel_isolation.py by hand (no pytest run), with pytest's own MonkeyPatch."""
import importlib.util, os, sys, time
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path[:0] = [REPO, os.path.join(REPO, "bench")]
from _pytest.monkeypatch import MonkeyPatch
spec = importlib.util.spec_from_file_location("tpi", os.path.join(REPO, "bench/tests/test_panel_isolation.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
mp_ = MonkeyPatch(); t0 = time.monotonic()
try:
    m.test_a_process_killed_while_it_writes_its_answer_is_a_failed_call_and_not_a_hang(mp_)
    print(f"PASSED in {time.monotonic()-t0:.1f}s")
except AssertionError as e:
    print(f"FAILED in {time.monotonic()-t0:.1f}s: {e}")
finally:
    mp_.undo()
sys.stdout.flush(); os._exit(0)
