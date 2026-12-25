# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ad5c403b154ea3de4be8fd4a468d142a849ff524518ca59923f82e7f63f872df
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Item 42: `test_a_killed_commit_check_is_not_written_down_as_a_pass` against a shell that is
SLOW TO START, as on a loaded machine. Every `/bin/sh` the test starts is made to begin DELAY
seconds late; nothing in the hook changes. Prints FALSIFIED if the test goes red regardless.

    python3 -B <this> TESTFILE DELAY
"""
import importlib.util, pathlib, subprocess, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(REPO / "bench/tests")]
path = pathlib.Path(sys.argv[1]).resolve(); delay = float(sys.argv[2])
spec = importlib.util.spec_from_file_location(path.stem, path); mod = importlib.util.module_from_spec(spec)
sys.modules[path.stem] = mod; spec.loader.exec_module(mod)
cls = next(v for v in vars(mod).values() if isinstance(v, type)
           and hasattr(v, "test_a_killed_commit_check_is_not_written_down_as_a_pass"))
Real = subprocess.Popen
class Late(Real):
    def __init__(self, args, *a, **k):
        if isinstance(args, list) and args[:1] == ["/bin/sh"] and len(args) == 2:
            args = ["/bin/sh", "-c", f"sleep {delay}; exec /bin/sh '{args[1]}'"]
        super().__init__(args, *a, **k)
subprocess.Popen = Late
red = 0
for sig in ("SIGTERM", "SIGHUP", "SIGINT"):
    try:
        cls().test_a_killed_commit_check_is_not_written_down_as_a_pass(
            pathlib.Path(tempfile.mkdtemp(prefix="cc2_slow_")), sig)
        print(f"{sig}: PASS")
    except Exception as e:
        red += 1
        print(f"{sig}: RED  {type(e).__name__}: {str(e)[:140]}")
subprocess.Popen = Real
print(("FALSIFIED: " if red else "NOT FALSIFIED: ")
      + f"{red} of 3 red with the shell {delay} s late and the hook unchanged")
