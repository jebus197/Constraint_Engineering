# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3ec15280f1019808ec0790f6ca9547b8ebd6e429ed343c753771030c70d08c40
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Item 42: the killed-check test, called with SIGHUP and SIGINT IGNORED in the calling process,
as `nohup cmd &` from a shell without job control leaves them (and as POSIX says a shell may not
trap a signal ignored on entry). Prints FALSIFIED if a case is red with the hook unchanged.

    python3 -B <this> TESTFILE
"""
import importlib.util, pathlib, signal, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(REPO / "bench/tests")]
path = pathlib.Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location(path.stem, path); mod = importlib.util.module_from_spec(spec)
sys.modules[path.stem] = mod; spec.loader.exec_module(mod)
cls = next(v for v in vars(mod).values() if isinstance(v, type)
           and hasattr(v, "test_a_killed_commit_check_is_not_written_down_as_a_pass"))
for s in (signal.SIGHUP, signal.SIGINT):
    signal.signal(s, signal.SIG_IGN)
red = 0
for sig in ("SIGTERM", "SIGHUP", "SIGINT"):
    try:
        cls().test_a_killed_commit_check_is_not_written_down_as_a_pass(
            pathlib.Path(tempfile.mkdtemp(prefix="cc2_ign_")), sig)
        print(f"{sig}: PASS")
    except Exception as e:
        red += 1
        print(f"{sig}: RED  {type(e).__name__}: {str(e)[:120]}")
print(("FALSIFIED: " if red else "NOT FALSIFIED: ") + f"{red} of 3 red with SIGHUP and SIGINT ignored by the caller")
