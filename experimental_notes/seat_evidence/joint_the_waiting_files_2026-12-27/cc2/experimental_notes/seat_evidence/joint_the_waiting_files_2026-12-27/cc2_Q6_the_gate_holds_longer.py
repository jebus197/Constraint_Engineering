# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d9eb99eb605973086e3eae8b9ebce7d0746ea6c43f406c3a1c640a34b87e979e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Q6 / D(c), seat cc2: can the live gate `hooks/cy_monitor_gate.py` hold the assistant back where nothing
runs, longer than its own limit (MAX_REFUSALS per activity, MAX_REFUSALS_PER_SESSION per session) allows?

Part 1, where nothing runs: a stand-in process (python3 sleeping) whose command line merely NAMES
bench/launch_exp42.py is found by the REAL `runner_processes()`.
Part 2, longer than its limit: the REAL `decide()` on 1 scratch state file, for 1 session alone and for
2 sessions whose Stop events alternate (2 terminals of 1 user, both under the global hook).
Prints FALSIFIED when the refusals exceed MAX_REFUSALS_PER_SESSION per session.
"""
import importlib.util, os, pathlib, subprocess, sys, tempfile, time
REPO = pathlib.Path(__file__).resolve().parents[3]
scratch = pathlib.Path(tempfile.mkdtemp(prefix="cc2_q6_"))
os.environ.update(CDSFL_CY_STATE=str(scratch / "state.json"), CDSFL_CY_LOGS=str(scratch / "logs"),
                  CDSFL_CY_PARKED=str(scratch / "not_parked"))
(scratch / "logs").mkdir()
spec = importlib.util.spec_from_file_location("gate", REPO / "hooks/cy_monitor_gate.py")
gate = importlib.util.module_from_spec(spec); spec.loader.exec_module(gate)

# Part 1
stand_in = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(20)", "bench/launch_exp42.py"])
time.sleep(0.5)
try:
    found = gate.runner_processes()
finally:
    stand_in.kill()
print(f"part 1: a sleeping python3 that only names launch_exp42.py is a live run: {str(stand_in.pid) in found}")

# Part 2
def stops(sessions, n_events):
    gate.state_path().unlink(missing_ok=True)
    refused = {s: 0 for s in sessions}
    for i in range(n_events):
        s = sessions[i % len(sessions)]
        r, used, total = gate.decide({"session_id": s}, [], [], ["424242"])
        refused[s] += bool(r)
    return refused
one = stops(["A"], 400)
two = stops(["A", "B"], 2000)
print(f"limits: {gate.MAX_REFUSALS} per activity, {gate.MAX_REFUSALS_PER_SESSION} per session")
print(f"part 2: 1 session, 400 stops -> refused {one}")
print(f"        2 sessions alternating, 2000 stops -> refused {two}")
if max(two.values()) > gate.MAX_REFUSALS_PER_SESSION:
    print(f"FALSIFIED: with 2 sessions alternating, each is refused {max(two.values())} times, above the "
          f"per-session ceiling {gate.MAX_REFUSALS_PER_SESSION} and the per-activity budget {gate.MAX_REFUSALS}")
