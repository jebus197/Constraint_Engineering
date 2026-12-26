# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 39eb3551aab11f54f78b0dc873263f3d93a07fe74d2167ef2deeea58750a306a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# FALSIFIER: where `ps` is refused, the memory watch ends nothing, whatever a program holds.
# usage: python3 -B <this file> [path of the cy_watchdog to test]   (default: the real one)
import importlib.machinery, importlib.util, os, pathlib, subprocess, sys, time
REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())      # run from the project, or from where it lies
WATCH = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / "scripts/cy_watchdog_2026-10-02.py"
loader = importlib.machinery.SourceFileLoader("cy_watchdog_under_test", str(WATCH))
W = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
sys.modules[loader.name] = W
loader.exec_module(W)                      # the REAL end_a_runaway, nothing retyped
child = subprocess.Popen([sys.executable, "-c",
                          "import time; x = bytearray(200 * 2**20); x[::4096] = b'1' * len(x[::4096]); time.sleep(60)"])
try:
    time.sleep(3)                          # let it take its 200 MiB
    ended = W.end_a_runaway(os.getpid(), 50.0)
    time.sleep(1)
    assert child.poll() is not None, (
        f"FALSIFIED: a program holding 200 MiB below the run was NOT ended at a limit of 50 MiB "
        f"(end_a_runaway returned {ended})")
    print(f"clean: the program was ended: {ended}")
finally:
    if child.poll() is None:
        child.kill()
