# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8d99895d19b84c065365c374b47a9d188e04edfce749ab796493902c0c581a39
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Fork Q6: the watch program on a stand-in that ENDS (2 s). The pulse must say ended=True either way.
    python3 fork_Q6_watch_normal_end.py <watch program>"""
import json, pathlib, subprocess, sys, tempfile
run = pathlib.Path(tempfile.mkdtemp(prefix="q6_end_")) / "exp00_standin_20261227T000000Z"; run.mkdir()
console = run / "console.log"; console.write_text("stand-in\n")
stand_in = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(2)"])
w = subprocess.Popen([sys.executable, sys.argv[1], "--log", str(console), "--pid", str(stand_in.pid),
                      "--outcome-dir", str(run), "--interval", "1", "--max-hours", "1"],
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
stand_in.wait()                      # reaped, so the pid is really gone (ps cannot be asked inside this fence)
try:
    out, _ = w.communicate(timeout=40)
except subprocess.TimeoutExpired:
    w.kill(); out, _ = w.communicate(); print("the watch did not notice the end within 40 s")
pulse = json.loads((run / "cy_pulse.json").read_text())
print(f"watch exit {w.returncode} | pulse: ended={pulse.get('ended')} pid_alive={pulse.get('pid_alive')} verdict={pulse.get('verdict')}")
assert pulse.get("ended") is True, "FALSIFIED: a run that ended is not said to have ended"
print("NOT FALSIFIED")
