# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9398863959db2b124774739c80e457ca1044a684b79d72cc6439b37e0da0620e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""fork_A: the added test must go RED when the archive rule is put back to the prefix rule (a later change)."""
import importlib.machinery, importlib.util, inspect, os, pathlib, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
import pytest
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path, loader=importlib.machinery.SourceFileLoader(name, str(path)))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
NEW = load("quiet_new", REPO / "bench/tests/test_the_quiet_run_is_seven_where_it_can_be_2026-10-17.py")
OLD = load("quiet_old", pathlib.Path(__file__).with_name("fork_A_before_test_the_quiet_run_is_seven.py.orig"))
exec(inspect.getsource(NEW.test_a_start_that_asked_nothing_is_not_a_run), OLD.__dict__)   # the new test, the OLD rule
for label, mod in (("new test on the OLD prefix rule", OLD), ("new test on the repaired rule", NEW)):
    mp = pytest.MonkeyPatch()
    try:
        mod.test_a_start_that_asked_nothing_is_not_a_run(pathlib.Path(tempfile.mkdtemp(prefix="forkA_tmp_")), mp); print(label + ": GREEN")
    except AssertionError as e:
        print(label + ": RED:", str(e)[:120])
    finally:
        mp.undo()
