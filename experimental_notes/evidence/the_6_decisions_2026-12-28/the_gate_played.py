"""The gate that keeps the assistant beside a running experiment, before and after 28 December 2026.

It may refuse to let a session stop 60 times for 1 activity and 180 times for 1 session. This plays
the same stops on both versions and counts the refusals, with a state file of its own.

Run from the project: python3 -B experimental_notes/evidence/the_6_decisions_2026-12-28/the_gate_played.py
"""
import importlib.util
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time

REPO = pathlib.Path(__file__).resolve().parents[3]
BEFORE = "dc45c0e6"                       # the last commit with the old count
own = pathlib.Path(tempfile.mkdtemp(prefix="gate_state_"))
STATE = own / "state.json"
os.environ["CDSFL_CY_STATE"] = str(STATE)
real = time.time


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    gate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gate)
    assert gate.state_path() == STATE     # never the live count
    return gate


def stops(gate, sessions, turns, activity):
    """How often each session is refused when they stop in turn."""
    STATE.unlink(missing_ok=True)
    held = dict.fromkeys(sessions, 0)
    for i in range(turns):
        for s in sessions:
            held[s] += bool(gate.decide({"session_id": s}, [], [], activity(i))[0])
    return sorted(set(held.values()))


def after_the_limit(gate, hours, days=14):
    """A session uses up its 180 and goes on beside a run, 1 stop every so many hours: how many are held?"""
    STATE.unlink(missing_ok=True)
    start, held = real(), 0
    try:
        for i in range(200):
            gate.decide({"session_id": "A"}, [], [], [str(i)])
        for n in range(1, days * 24 // hours + 1):
            gate.time.time = lambda at=start + 3600 * hours * n: at
            held += bool(gate.decide({"session_id": "A"}, [], [], ["new"])[0])
    finally:
        gate.time.time = real
    return f"{held} of {days * 24 // hours}"


DAMAGED = ("{broken", '{"by_session": {"A": 5}}', '{"by_session": [1]}', '{"act": 5}', '{"epoch": "x"}',
           json.dumps({"sess": "A", "key": "A|e0", "n": "x", "total": None}),
           '{"by_session": {"A": {"key": "A|e9", "n": 1, "total": 1e999, "at": 4e9}}}')


def damaged(gate):
    """How many of the damaged state files make it fall over (it then lets every stop through)."""
    fell = 0
    for text in DAMAGED:
        STATE.write_text(text)
        try:
            gate.decide({"session_id": "A"}, [], [], ["1"])
        except Exception:                 # noqa: BLE001
            fell += 1
    return fell


old = own / "old.py"
old.write_text(subprocess.run(["git", "show", f"{BEFORE}:hooks/cy_monitor_gate.py"], cwd=REPO, check=True,
                              capture_output=True, text=True).stdout)
same, new_each_time = (lambda i: ["4242"]), (lambda i: [str(50000 + i)])
for name, gate in (("before", load(old, "old")), ("after", load(REPO / "hooks" / "cy_monitor_gate.py", "new"))):
    print(name)
    for sessions in (1, 2, 33):
        who = [f"s{i}" for i in range(sessions)]
        print(f"  {sessions:2d} session(s) stopping in turn, 400 stops each: refused {stops(gate, who, 400, same)} times "
              f"beside 1 run, {stops(gate, who, 400, new_each_time)} beside a new run each time")
    print("  a session that has used up its 180 goes on for 14 days beside runs. Stops held at 1 stop every "
          + ", ".join(f"{h} h: {after_the_limit(gate, h)}" for h in (1, 12, 40)))
    print(f"  damaged state files that switch it off: {damaged(gate)} of {len(DAMAGED)}")
sys.stdout.flush()
