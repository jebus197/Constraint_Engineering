# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 82efa5c196a18fd1c56d5fd2ee3daadbd678cdcd7778a8949b9c8d40882685fb
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, fork Q23. Calls `test_a_process_killed_while_it_writes_its_answer_is_a_failed_call` by hand
(no pytest run), as delivered and with each of the repair's 3 parts taken out IN MEMORY (no file edited):
  keeps-the-end : the parent does not close its write end
  no-catch      : EOFError/OSError around get_nowait() is not caught
  no-join       : no proc.join(timeout=5) before the exit code is read (called 30 times: it guards a race)"""
import importlib.util, os, pathlib, sys, time, types
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
from _pytest.monkeypatch import MonkeyPatch
import runner_core
GOOD = (REPO / "bench/runner_core.py").read_text(encoding="utf-8")
spec = importlib.util.spec_from_file_location("t", REPO / "bench/tests/test_panel_isolation.py")
t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
real = sys.modules["runner_core"]

NAME = "test_a_process_killed_while_it_writes_its_answer_is_a_failed_call"
def call(times=1):
    out = []
    for _ in range(times):
        mp = MonkeyPatch(); t0 = time.monotonic()
        try:
            getattr(t, NAME)(mp); out.append("passed")
        except (AssertionError, Exception) as e:
            out.append("FAILED: " + type(e).__name__ + " " + str(e)[:90])
        finally:
            mp.undo()
    return {k: out.count(k) for k in sorted(set(out))}, round(time.monotonic() - t0, 1)

def broken(old, new):
    assert GOOD.count(old) == 1, old
    m = types.ModuleType("runner_core"); m.__file__ = str(REPO / "bench/runner_core.py")
    sys.modules["runner_core"] = m
    exec(compile(GOOD.replace(old, new), m.__file__, "exec"), m.__dict__)

print("as delivered:", call(5))
broken("                proc.join(timeout=5)\n                ended = True", "                ended = True")
print("no-join (30 calls):", call(30))
broken("            except (EOFError, OSError):", "            except KeyboardInterrupt:")
print("no-catch:", call())
broken("        write_end.close()\n", "        pass\n")
print("keeps-the-end:", call())
sys.modules["runner_core"] = real
NAME = "test_a_process_whose_end_closes_before_it_is_gone_is_reported_with_its_exit_code"
if hasattr(t, NAME):
    print("THE NEW TEST, as delivered:", call(3))
    broken("                proc.join(timeout=5)\n                ended = True", "                ended = True")
    print("THE NEW TEST, no-join:", call(3))
    sys.modules["runner_core"] = real
sys.stdout.flush(); os._exit(0)
