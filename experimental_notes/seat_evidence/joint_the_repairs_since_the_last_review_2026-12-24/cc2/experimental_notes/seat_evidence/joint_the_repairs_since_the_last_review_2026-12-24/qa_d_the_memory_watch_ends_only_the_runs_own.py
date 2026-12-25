# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 92a5f0a5f4409cf4cf3663b4e415567cd982aa598e1954dd89a7ab8ddd8583f7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(d): can `scripts/cy_watchdog_2026-10-02.py:end_a_runaway` end a program that does
not belong to the run?  150 MiB holders against a limit of 100 MiB.

`ps` is refused inside this seat's sandbox (`PermissionError: Operation not permitted`,
a setuid binary), so the process TABLE is a stand-in built from the processes started
here, with their real parent pids; the MEMORY readings are real (`proc_pid_rusage`
through the watch's own `_pids_footprint_mib`), and so is the kill.

  CHILD (150) and GRAND (150, below a middle that stays) must be ended;
  SMALL (10) below the run, the RUN itself and an OUTSIDER (150) must live.
Prints FALSIFIED otherwise.
"""
import importlib.util, os, signal, subprocess, sys, time, types
from pathlib import Path
H = Path(__file__).with_name("qa_d_helpers")
spec = importlib.util.spec_from_file_location("cyw", Path("scripts/cy_watchdog_2026-10-02.py"))
cyw = importlib.util.module_from_spec(spec); sys.modules["cyw"] = cyw; spec.loader.exec_module(cyw)
cyw.say = lambda tag, msg: print(f"  [{tag}] {msg}")

def hold(n): return subprocess.Popen([sys.executable, str(H / "hold.py"), str(n)])
run = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])   # the RUN
child, small, outsider = hold(150), hold(10), hold(150)
middle = subprocess.Popen([sys.executable, str(H / "middle.py"), str(H / "hold.py"), "150", "stay"],
                          stdout=subprocess.PIPE, text=True)
grand = int(middle.stdout.readline())
time.sleep(3)
#: the stand-in table: who is below the run is what the run started
parent = {run.pid: os.getpid(), child.pid: run.pid, small.pid: run.pid, middle.pid: run.pid,
          grand: middle.pid, outsider.pid: os.getpid(), os.getpid(): 1}
table = "\n".join(f"{p} {pp} stand-in command for {p}" for p, pp in parent.items())
real_run = subprocess.run
cyw.subprocess = types.SimpleNamespace(
    run=lambda cmd, **k: (types.SimpleNamespace(stdout=table) if cmd[:2] == ["ps", "-axo"]
                          else real_run(cmd, **k)),
    SubprocessError=subprocess.SubprocessError)
ended = cyw.end_a_runaway(run.pid, 100)
time.sleep(1)
def alive(p):
    try:
        os.kill(p, 0); return os.waitpid(p, os.WNOHANG) == (0, 0) if p in (child.pid, small.pid, outsider.pid, run.pid, middle.pid) else True
    except ChildProcessError:
        return True
    except OSError:
        return False
print("ended:", [(p, round(m)) for p, m in ended])
#: a killed grandchild stays a zombie until its own parent reaps it, so `kill(pid, 0)` still
#: succeeds; read its memory instead, which a zombie no longer holds
def holds(p):
    return (cyw.sys.modules["chunked_suite_for_memory"]._pids_footprint_mib([p]) or 0.0) > 100
state = {"run": alive(run.pid), "child": alive(child.pid), "small": alive(small.pid),
         "grand": holds(grand), "outsider": alive(outsider.pid) and holds(outsider.pid)}
print("pids:", {"run": run.pid, "child": child.pid, "small": small.pid, "middle": middle.pid,
                "grand": grand, "outsider": outsider.pid})
print("alive after:", state)
wrong = [k for k, v in state.items() if v != (k in ("run", "small", "outsider"))]
for p in (run.pid, child.pid, small.pid, outsider.pid, middle.pid, grand):
    try: os.kill(p, signal.SIGKILL)
    except OSError: pass
print(f"FALSIFIED: wrong for {wrong}" if wrong else "NOT FALSIFIED: only the run's own programs above the limit were ended")
