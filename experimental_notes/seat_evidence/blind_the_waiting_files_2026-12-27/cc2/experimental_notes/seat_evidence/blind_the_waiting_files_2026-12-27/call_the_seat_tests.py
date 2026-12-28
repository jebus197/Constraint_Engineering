# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e376f6c1a869910c0e245d334176206afed0ac09175957ec7827a07576388ce6
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls the existing tests of TestWhereThePaidClaudeSeatReallyWorks by hand, driving the `seat` fixture."""
import importlib.util, os, sys, tempfile, time, pathlib, shutil
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path[:0] = [REPO, os.path.join(REPO, "bench")]
from _pytest.monkeypatch import MonkeyPatch
def _load():
    spec = importlib.util.spec_from_file_location("tpi", os.path.join(REPO, "bench/tests/test_panel_isolation.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m
def main():
    m = _load()
    C = m.TestWhereThePaidClaudeSeatReallyWorks
    print("sandbox-exec:", shutil.which("sandbox-exec"))
    cases = [("test_a_long_answer_comes_back_whole_and_at_once", {}),
             ("test_a_process_that_dies_without_an_answer_is_reported_at_once", {}),
             ("test_an_answer_that_never_comes_is_ended_at_the_limit", {}),
             ("test_it_works_in_the_folder_of_the_run_and_is_fenced", {"thread": "main"}),
             ("test_it_works_in_the_folder_of_the_run_and_is_fenced", {"thread": "of its own"}),
             ("test_with_no_folder_set_it_works_where_the_run_does", {})]
    for name, kw in cases:
        mp_ = MonkeyPatch(); tmp = pathlib.Path(tempfile.mkdtemp(prefix="cc2_t_"))
        inst = C(); gen = C.seat.__wrapped__(inst, mp_, tmp) if hasattr(C.seat, "__wrapped__") else None
        if gen is None:
            import inspect
            fn = inspect.unwrap(C.seat); gen = fn(inst, mp_, tmp)
        seat = next(gen); t0 = time.monotonic()
        try:
            getattr(inst, name)(seat, **kw); r = "PASSED"
        except BaseException as e:
            r = f"FAILED {type(e).__name__}: {str(e)[:160]}"
        finally:
            try: next(gen)
            except StopIteration: pass
            mp_.undo()
        print(f"{name}{kw or ''}: {r} ({time.monotonic()-t0:.1f}s)", flush=True)
    sys.stdout.flush(); os._exit(0)

if __name__ == "__main__":
    main()
