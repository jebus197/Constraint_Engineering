# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d750ebc9badbead92f3225cd6ca7e4c8394404a8863ecc58d6dbdab24c227fa3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Fork Q6, D(c), FALSIFIER through the hook's own entry point: 2 sessions take turns to stop while 1
stand-in that merely NAMES the paid launcher is alive and nothing runs. 70 Stop events per session.

    python3 fork_Q6_hook_two_sessions.py <cy_monitor_gate.py>

Fails iff a session is refused more often than the gate's own limit for 1 activity (60). State, logs
and the parked marker are scratch paths; the stand-in is killed at the end."""
import json, os, pathlib, subprocess, sys, tempfile, time
GATE = pathlib.Path(sys.argv[1]).resolve()
scratch = pathlib.Path(tempfile.mkdtemp(prefix="q6_two_"))
(scratch / "logs").mkdir()
env = dict(os.environ, CDSFL_CY_STATE=str(scratch / "state.json"), CDSFL_CY_LOGS=str(scratch / "logs"),
           CDSFL_CY_PARKED=str(scratch / "NOT_PARKED"))
env.pop("CDSFL_CY_NO_PGREP", None)
stand_in = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)", "bench/launch_exp42.py"])
try:
    end = time.time() + 5
    while time.time() < end and str(stand_in.pid) not in subprocess.run(
            ["pgrep", "-f", "launch_exp42.py"], capture_output=True, text=True).stdout.split():
        time.sleep(0.1)
    refused = {"A": 0, "B": 0}
    last = {}
    t0 = time.time()
    for i in range(70):
        for s in ("A", "B"):
            r = subprocess.run([sys.executable, str(GATE)], input=json.dumps({"session_id": s}),
                               capture_output=True, text=True, env=env, timeout=60)
            refused[s] += r.returncode == 2
            last[s] = (r.returncode, (r.stderr.strip().splitlines() or [""])[-1][:150])
    print(f"gate: {GATE}")
    print(f"refused of 70 Stop events: {refused}   ({time.time() - t0:.0f} s for 140 calls of the hook)")
    for s, (rc, line) in last.items():
        print(f"   last Stop of session {s}: exit {rc} | {line}")
finally:
    stand_in.kill(); stand_in.wait(timeout=5)
assert max(refused.values()) <= 60, (
    f"FALSIFIED: with 2 sessions taking turns the hook refused {refused} of 70 Stop events each, "
    "above its own limit of 60 for 1 activity, while nothing ran")
print("NOT FALSIFIED: each session was let go at the gate's own limit")
