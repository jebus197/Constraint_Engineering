# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 304ed7935030f9b18dbfee8caf87cb1e121e8dd470be5721f599ac2ce1c2f8e3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Fork Q6, D(c): planted pulse files in a scratch logs folder, read by the gate's own `live_runs()`.
Nothing runs in any of these rows. Usage: python3 fork_Q6_gate_pulses.py <cy_monitor_gate.py>"""
import importlib.util, json, os, pathlib, subprocess, sys, tempfile, time
spec = importlib.util.spec_from_file_location("gate_pulses", sys.argv[1])
gate = importlib.util.module_from_spec(spec); spec.loader.exec_module(gate)
logs = pathlib.Path(tempfile.mkdtemp(prefix="q6_pulses_"))
os.environ["CDSFL_CY_LOGS"] = str(logs)
dead = subprocess.Popen([sys.executable, "-c", "pass"]); dead.wait()
now, H = time.time(), 3600
rows = [
    ("paid run and its watch both killed: pid gone, never said ended", {"pid": dead.pid, "written_at": now - 600}),
    ("the pid was given to another program since (here: this script's own pid), 10 s old", {"pid": os.getpid(), "written_at": now - 10}),
    ("the same, pulse 35 h old", {"pid": os.getpid(), "written_at": now - 35 * H}),
    ("the same, pulse 37 h old", {"pid": os.getpid(), "written_at": now - 37 * H}),
    ("no pid in the pulse, 35 h old", {"pid": None, "written_at": now - 35 * H}),
    ("clock stepped: written_at 400 days AHEAD, pid of another program", {"pid": os.getpid(), "written_at": now + 400 * 24 * H}),
    ("board run killed: state running, pid gone, 35 h old (by design since 2026-12-23)", {"pid": dead.pid, "written_at": now - 35 * H, "state": "running", "chunk": 3, "of": 9}),
    ("run that said ended", {"pid": os.getpid(), "written_at": now - 10, "ended": True}),
]
held = 0
for i, (label, pulse) in enumerate(rows):
    for old in logs.glob("*/cy_pulse.json"):
        old.unlink()
    d = logs / f"run{i}"; d.mkdir()
    (d / "cy_pulse.json").write_text(json.dumps(pulse))
    live, unwatched = gate.live_runs()
    verdict = ("HOLDS: " + ("WATCH DEAD" if unwatched else (live[0].get("stopped") or "LIVE"))) if (live or unwatched) else "silent"
    held += bool(live or unwatched)
    print(f"   {verdict:18} | {label}")
print(f"   -> {held} of {len(rows)} planted pulses hold a stop although nothing runs (complete list, no interval)")
