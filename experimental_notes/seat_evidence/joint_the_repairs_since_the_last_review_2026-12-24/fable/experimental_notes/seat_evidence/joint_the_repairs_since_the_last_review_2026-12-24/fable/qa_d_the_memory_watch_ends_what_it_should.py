# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0c5e512eec1b0be8626529844e7f6847cc375f99d96b4d992a4317dfb24c7a74
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A(d). `scripts/cy_watchdog_2026-10-02.py:end_a_runaway`, EXECUTED on 3 small programs.

    python3 -B qa_d_the_memory_watch_ends_what_it_should.py [REPO]

BELOW   holds 200 MiB and is a grandchild of the stand-in for the run   -> must be ended
BESIDE  holds 200 MiB and is NOT below the stand-in for the run         -> must be left alone
RUN     the stand-in for the run itself                                 -> must be left alone
The limit is 50 MiB. Prints FALSIFIED when the function does anything else.
"""
import importlib.util, os, pathlib, signal, subprocess, sys, time

REPO = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[4])
spec = importlib.util.spec_from_file_location("cy_watchdog", REPO / "scripts/cy_watchdog_2026-10-02.py")
W = importlib.util.module_from_spec(spec)
spec.loader.exec_module(W)

HOLD = "b = b'x' * (200 * 2**20); import time; time.sleep(120)"
RUN = subprocess.Popen([sys.executable, "-c",
                        "import subprocess, sys, time\n"
                        f"c = subprocess.Popen([sys.executable, '-c', {HOLD!r}])\n"
                        "print(c.pid, flush=True)\ntime.sleep(120)"],
                       stdout=subprocess.PIPE, text=True)
below = int(RUN.stdout.readline())
BESIDE = subprocess.Popen([sys.executable, "-c", HOLD])
time.sleep(3)                                   # both have filled their 200 MiB by now


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    # a program that was ended and not yet collected still answers: ask for its state
    try:
        done, _ = os.waitpid(pid, os.WNOHANG)
        return done == 0
    except ChildProcessError:
        import ctypes
        lib = ctypes.CDLL("/usr/lib/libproc.dylib")
        buf = (ctypes.c_uint64 * 64)()
        return lib.proc_pid_rusage(pid, 4, ctypes.byref(buf)) == 0 and buf[9] > 2**20


said = []
real_say = W.say
W.say = lambda kind, msg: (said.append((kind, msg)), real_say(kind, msg))
try:
    ended = W.end_a_runaway(RUN.pid, 50)
    time.sleep(1)
    state = {"BELOW": alive(below), "BESIDE": BESIDE.poll() is None, "RUN": RUN.poll() is None}
finally:
    for p in (below, BESIDE.pid, RUN.pid):
        try:
            os.kill(p, signal.SIGKILL)
        except ProcessLookupError:
            pass
print("ended, as the function reports:", ended)
print("still alive afterwards:", state)
wrong = []
if state["BELOW"]:
    wrong.append("a program holding 200 MiB below the run was NOT ended at a limit of 50 MiB")
if not state["BESIDE"]:
    wrong.append("a program that does NOT belong to the run was ended")
if not state["RUN"]:
    wrong.append("the run itself was ended")
print("FALSIFIED: " + "; ".join(wrong) if wrong else "NOT FALSIFIED: only the program below the run was ended")
sys.exit(1 if wrong else 0)
