# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3afc3dd81175e3daa33d615cebaf502ec27930032f6f41df8949763097d89e71
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Fork Q6, D(c): the REAL watch program (scripts/cy_watchdog_2026-10-02.py) played against a stand-in that
stays alive, in a scratch folder, with its give-up time set to about 1 s (a paid start sets 12 h). Then
the gate's own `live_runs()` and `runner_processes()` read what the watch left. No run is started.
    python3 fork_Q6_watch_gives_up.py <cy_monitor_gate.py> [<watch program, default the project's>]"""
import importlib.util, json, os, pathlib, subprocess, sys, tempfile, time
REPO = pathlib.Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("gate_w", sys.argv[1]); gate = importlib.util.module_from_spec(spec); spec.loader.exec_module(gate)
logs = pathlib.Path(tempfile.mkdtemp(prefix="q6_watch_"))
run = logs / "exp00_standin_20261227T000000Z"; run.mkdir()
console = run / "console.log"; console.write_text("PAID RUN stand-in\n")
os.environ.update(CDSFL_CY_LOGS=str(logs), CDSFL_CY_STATE=str(logs / "state.json"), CDSFL_CY_PARKED=str(logs / "NOT_PARKED"))
os.environ.pop("CDSFL_CY_NO_PGREP", None)
stand_in = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)", "bench/launch_exp42.py"])
try:
    w = subprocess.run([sys.executable, sys.argv[2] if len(sys.argv) > 2 else str(REPO / "scripts" / "cy_watchdog_2026-10-02.py"), "--log", str(console),
                        "--pid", str(stand_in.pid), "--outcome-dir", str(run), "--interval", "1",
                        "--stall-seconds", "1200", "--heartbeat-minutes", "25", "--max-hours", "0.0003"],
                       capture_output=True, text=True, timeout=120)
    print("watch exit code:", w.returncode)
    for line in (w.stdout or "").strip().splitlines()[-4:]:
        print("   watch said:", line[:170])
    pulse = json.loads((run / "cy_pulse.json").read_text())
    alive = stand_in.poll() is None
    print(f"stand-in still alive: {alive} | pulse: ended={pulse.get('ended')} pid={pulse.get('pid')} pid_alive={pulse.get('pid_alive')} verdict={pulse.get('verdict')}")
    live, unwatched = gate.live_runs()
    pids = gate.runner_processes()
    print(f"gate.live_runs(): live={len(live)} watch-dead={len(unwatched)} | gate.runner_processes() names the stand-in: {str(stand_in.pid) in pids}")
    if not (live or unwatched):
        print("   what the gate would say:", gate.message(live, unwatched, pids).splitlines()[1][:190] if pids else "nothing (silent)")
    assert not (alive and pulse.get("ended") and not unwatched), (
        "FALSIFIED: the watch gave up on a run that is still alive and wrote ended=True into its pulse, so the "
        "gate's WATCH DEAD line cannot be said for it")
    print("NOT FALSIFIED")
finally:
    stand_in.kill(); stand_in.wait(timeout=5)
