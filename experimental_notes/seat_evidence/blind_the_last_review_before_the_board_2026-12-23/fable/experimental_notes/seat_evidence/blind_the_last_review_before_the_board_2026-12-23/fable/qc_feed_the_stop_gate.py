# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 72f559b2e5c862e3657097f1d826ccaca97ecad91ca936b971a0b912aaa690e9
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable`. QUESTION C -- feed hooks/cy_monitor_gate.py a real Stop payload over
scratch pulse files. Its own switches point it at scratch (CDSFL_CY_LOGS, CDSFL_CY_STATE,
CDSFL_CY_PARKED) and turn off the process search (CDSFL_CY_NO_PGREP), so nothing in the
live repository is read or written. Exit 2 = the session may NOT stop; 0 = it may.
"""
import json, os, pathlib, subprocess, sys, tempfile, time
HOOK = sys.argv[1]
now = time.time()
dead = 2 ** 22 - 7                      # no such process
CASES = [  # label, pulse (None = no pulse), may the session stop?
 ("nothing running", None, True),
 ("experiment run alive, watch fresh", {"written_at": now, "pid": os.getpid(), "rounds": 1}, False),
 ("experiment run alive, watch silent 10 min", {"written_at": now - 600, "pid": os.getpid(), "rounds": 1}, False),
 ("experiment run ended (watch said so)", {"written_at": now, "pid": dead, "ended": True, "verdict": "CLEAN"}, True),
 ("experiment run PAUSED for him (exit 42), watch closed", {"written_at": now, "pid": dead, "ended": True, "verdict": "NO_SIGNAL"}, True),
 ("experiment run killed, watch not yet closed", {"written_at": now, "pid": dead, "rounds": 2}, False),
 ("experiment run alive, pulse from a watch with no written_at", {"pid": os.getpid(), "rounds": 1}, False),
 ("board paused at a failing chunk", {"written_at": now, "pid": dead, "state": "paused", "chunk": 7, "of": 62, "next": ["x"]}, False),
 ("board killed mid-chunk", {"written_at": now - 400, "pid": dead, "state": "running", "chunk": 7, "of": 62}, False),
 ("board finished", {"written_at": now, "pid": dead, "state": "finished", "chunk": 62, "of": 62}, True),
]
wrong = 0
for label, pulse, may_stop in CASES:
    d = pathlib.Path(tempfile.mkdtemp())
    if pulse is not None:
        (d / "logs" / "run").mkdir(parents=True)
        (d / "logs" / "run" / "cy_pulse.json").write_text(json.dumps(pulse))
    else:
        (d / "logs").mkdir()
    env = dict(os.environ, CDSFL_CY_LOGS=str(d / "logs"), CDSFL_CY_STATE=str(d / "state.json"),
               CDSFL_CY_PARKED=str(d / "parked"), CDSFL_CY_NO_PGREP="1")
    r = subprocess.run([sys.executable, HOOK], input=json.dumps(
        {"hook_event_name": "Stop", "session_id": "probe", "stop_hook_active": False}),
        capture_output=True, text=True, env=env, timeout=60)
    stops = r.returncode == 0
    bad = stops != may_stop
    wrong += bad
    print(f"{'WRONG' if bad else 'ok   '} exit {r.returncode}  {label:58s} {(r.stderr.strip().splitlines() or [''])[0][:60]}")
print(f"wrong: {wrong} of {len(CASES)}")
if wrong:
    print("FALSIFIED")
