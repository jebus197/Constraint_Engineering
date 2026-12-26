# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8a92a45fff187a28ade8e79007df73cab9d903de61c7b8a6e7dd92ea399eee2b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Item 42: `test_a_killed_commit_check_is_not_written_down_as_a_pass` kills the hook's shell
0.4 s after starting it. If the shell has not reached `trap _cdsfl_on_exit EXIT` by then, which
a loaded 8 GiB machine can delay, the test goes red with nothing wrong in the hook. Shown by
giving the shell DELAY seconds instead of 0.4 (DELAY=0 stands for a shell 0.4 s late).

    python3 -B <this> DELAY [DELAY ...]
"""
import importlib.util, pathlib, sys, tempfile, time, traceback
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(REPO / "bench/tests")]
path = REPO / "bench/tests/test_cy_is_mechanical_2026-12-01.py"
spec = importlib.util.spec_from_file_location(path.stem, path); mod = importlib.util.module_from_spec(spec)
sys.modules[path.stem] = mod; spec.loader.exec_module(mod)
cls = next(v for k, v in vars(mod).items() if isinstance(v, type)
           and hasattr(v, "test_a_killed_commit_check_is_not_written_down_as_a_pass"))
real_sleep = time.sleep
for delay in map(float, sys.argv[1:]):
    for sig in ("SIGTERM", "SIGHUP", "SIGINT"):
        mod.time.sleep = lambda s, d=delay: real_sleep(d if s == 0.4 else s)
        try:
            cls().test_a_killed_commit_check_is_not_written_down_as_a_pass(
                pathlib.Path(tempfile.mkdtemp(prefix="cc2_k_")), sig)
            print(f"delay {delay:4.2f} s {sig}: PASS")
        except Exception as e:
            print(f"delay {delay:4.2f} s {sig}: RED  {type(e).__name__}: {str(e)[:150]}")
        finally:
            mod.time.sleep = real_sleep
