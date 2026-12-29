# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f7ff1ea5e58a1ea336112b898d89c44a6050e0b497e9f063544cf8e5ffa5d124
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""login_kept() of bench/experiment_11_orchestrator.py with stand-ins for the Claude program (no Claude program is started):
1. a program that never answers: how long does the start of a run or a panel wait, and does the look outlive the end;
2. a failure whose words change with every look (a request id): how many lines in capitals;
3. a program that prints its failure and ends with code 0: is anything said;
4. the first look takes 70 s (played 100 times faster): how far apart are 2 looks, against the 5 minutes in which the login can be renewed."""
import io, os, pathlib, stat, sys, tempfile, threading, time, contextlib
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
import experiment_11_orchestrator as O
import subprocess

scratch = pathlib.Path(tempfile.mkdtemp(prefix="fable_login_"))
lines = []
O._log = lambda s: lines.append((time.monotonic(), s))


def stand_in(name, body):
    p = scratch / name; p.write_text("#!/bin/sh\n" + body + "\n"); p.chmod(0o755); return str(p)


# 1. never answers. The time limit of a look is 120 s in the program; it is played with 2 s by giving subprocess.run that limit.
real_run = subprocess.run
O.subprocess.run = lambda *a, **k: real_run(*a, **{**k, "timeout": 2})
O.CLAUDE_CLI = stand_in("hangs", f'echo $$ >> "{scratch}/pids"; sleep 600')
O._LOGIN_EVERY_S = 0.5
t0 = time.monotonic()
with O.login_kept():
    waited = time.monotonic() - t0
    time.sleep(0.2)
left = time.monotonic()
time.sleep(4)
pids = (scratch / "pids").read_text().split()
alive = [p for p in pids if real_run(["kill", "-0", p], capture_output=True).returncode == 0]
print(f"1. a program that never answers: the start waited {waited:.1f} s of a limit of 2 s (120 s in the program); looks begun: {len(pids)}; "
      f"lines in capitals: {sum('FAILED' in s for _, s in lines)}; lines written after the end of the run: {sum(t > left for t, _ in lines)}; "
      f"stand-ins still alive 4 s after the end: {len(alive)}")
for p in alive:
    real_run(["kill", "-9", p])

# 2. the words of the failure change
lines.clear()
O.subprocess.run = real_run
O.CLAUDE_CLI = stand_in("changes", 'echo "API Error: 401 OAuth access token has expired (request_id=req_$$)"; exit 1')
O._LOGIN_EVERY_S = 0.05
with O.login_kept():
    time.sleep(1.0)
print(f"2. a failure with a request id in it: {sum('FAILED' in s for _, s in lines)} lines in capitals for 1 failure that lasts")

# 3. failure with exit code 0
time.sleep(0.6)
late = len(lines)
lines.clear()
O.CLAUDE_CLI = stand_in("zero", 'echo "API Error: 401 OAuth access token has expired"; exit 0')
with O.login_kept():
    time.sleep(0.3)
print(f"3. the failure printed and exit code 0: lines written: {len(lines)}  {[s[:60] for _, s in lines]}")
time.sleep(0.6)

# 4. the distance between 2 looks when a look is slow: wait 2.40 s (240 s), a look of 0.70 s (70 s)
lines.clear()
began = []
O.CLAUDE_CLI = stand_in("slow", f'python3 -c "import time; print(time.time())" >> "{scratch}/began"; sleep 0.7; echo Yes')
O._LOGIN_EVERY_S = 2.4
with O.login_kept():
    time.sleep(7.5)
began = [float(x) for x in (scratch / "began").read_text().split()]
gaps = [b - a for a, b in zip(began, began[1:])]
print(f"4. looks of 70 s (played at 1/100): from the begin of 1 look to the begin of the next {[round(g * 100) for g in gaps]} s; the login can be renewed "
      f"in its last 300 s only")
