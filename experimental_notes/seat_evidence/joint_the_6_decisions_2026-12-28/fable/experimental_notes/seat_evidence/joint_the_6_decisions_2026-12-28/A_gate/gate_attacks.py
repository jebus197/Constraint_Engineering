# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a566d8e34f9eb44761c51b96478af9005d411da4d2e5b50e3b7e0a6b563f74b2
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, joint round 2026-12-28: attacks on the gate AS IT STANDS (cc2's form).

Played on a COPY whose home paths are turned to a scratch folder; the live state is never touched.
Run from the project: python3 -B experimental_notes/seat_evidence/joint_the_6_decisions_2026-12-28/A_gate/gate_attacks.py [gate.py]
"""
import copy
import importlib.util
import json
import os
import pathlib
import random
import subprocess
import sys
import tempfile
import time

REPO = pathlib.Path(__file__).resolve().parents[4]
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "hooks" / "cy_monitor_gate.py"
own = pathlib.Path(tempfile.mkdtemp(prefix="fable_gate_"))
(own / "logs").mkdir()
STATE = own / "state.json"
text = SRC.read_text(encoding="utf-8")
assert "pathlib.Path.home()" in text
COPY = own / "gate_copy.py"
COPY.write_text(text.replace("pathlib.Path.home()", f"pathlib.Path({str(own)!r})"), encoding="utf-8")
os.environ.update(CDSFL_CY_STATE=str(STATE), CDSFL_CY_LOGS=str(own / "logs"),
                  CDSFL_CY_PARKED=str(own / "PARKED"), CDSFL_CY_NO_PGREP="1")
spec = importlib.util.spec_from_file_location("gate_copy", COPY)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
assert gate.state_path() == STATE and str(own) in str(gate.PARKED)
real = time.time
H = 3600.0
WINDOW = gate.MAX_PULSE_AGE_HOURS * H
CEIL = gate.MAX_REFUSALS_PER_SESSION


def worst_window(times):
    """Most refusals inside any closed stretch of 36 h."""
    times, worst, lo = sorted(times), 0, 0
    for hi, t in enumerate(times):
        while t - times[lo] > WINDOW:
            lo += 1
        worst = max(worst, hi - lo + 1)
    return worst


def play(schedule):
    """schedule: (time, session, activity). Returns refusal times and let-go-though-silent stops per session."""
    STATE.unlink(missing_ok=True)
    held, last_refusal, wrongly_free = {}, {}, 0
    try:
        for at, sess, act in schedule:
            gate.time.time = lambda at=at: at
            refused = bool(gate.decide({"session_id": sess}, [], [], act)[0])
            if refused:
                held.setdefault(sess, []).append(at)
                last_refusal[sess] = at
            elif at - last_refusal.get(sess, -1e18) > WINDOW:
                wrongly_free += 1        # silent for more than 36 h and still let go
    finally:
        gate.time.time = real
    return held, wrongly_free


# ---- 1. the ceiling, 1 session, every 10 minutes for 14 days, a new run at every stop
t0 = 1_800_000_000.0
sched = [(t0 + 600 * i, "A", [f"run{i}"]) for i in range(14 * 24 * 6)]
held, free = play(sched)
print(f"1. 1 stop every 10 min for 14 days, new run each time: refused {len(held['A'])} of {len(sched)}, "
      f"worst 36 h holds {worst_window(held['A'])}, let go after 36 h of silence: {free}")

# ---- 2. random schedules: gaps from seconds to 50 h, 1 to 4 sessions, runs that change or stay
rng = random.Random(20261228)
worst_all, free_all, n_sched = 0, 0, 60
for _ in range(n_sched):
    sessions = [f"s{k}" for k in range(rng.randint(1, 4))]
    at, sched, run = t0, [], 0
    for _i in range(rng.randint(600, 1500)):
        gap = rng.choice((1, 5, 30, 600, 3600, 6 * H, 12 * H, 35.99 * H, 36 * H, 36.01 * H, 50 * H))
        at += (gap if rng.random() < 0.04 else rng.choice((1, 5, 30, 240))) * (rng.random() if gap < 35 * H else 1)
        if rng.random() < 0.3:
            run += 1
        sched.append((at, rng.choice(sessions), [f"run{run}"]))
    held, free = play(sched)
    worst_all = max([worst_all] + [worst_window(v) for v in held.values()])
    free_all += free
print(f"2. {n_sched} random schedules, 1 to 4 sessions: worst 36 h for any session {worst_all} (ceiling {CEIL}), "
      f"stops let go after more than 36 h without a refusal: {free_all}")

# ---- 3. damaged state files: does decide() fall over, and is a NEW session still held?
base = {"act": ["dir:r"], "epoch": 3, "key": "A|e3", "n": 61, "sess": "A", "total": 181,
        "by_session": {"A": {"key": "A|e3", "n": 61, "total": 181, "at": t0}}}
junk = [None, True, False, 0, -1, 1e999, -1e999, float("nan"), "x", "", [], [1], {}, {"a": 1}, 4e9, 1e300, "1e999"]


def mutated():
    st = json.loads(json.dumps(base))
    for _k in range(rng.randint(1, 3)):
        where = rng.choice(("top", "book", "rec"))
        if where == "top":
            st[rng.choice(("act", "epoch", "key", "n", "sess", "total", "by_session"))] = copy.deepcopy(rng.choice(junk))
        elif where == "book" and isinstance(st.get("by_session"), dict):
            st["by_session"][rng.choice(("A", "B", ""))] = copy.deepcopy(rng.choice(junk))
        elif isinstance(st.get("by_session"), dict) and isinstance(st["by_session"].get("A"), dict):
            st["by_session"]["A"][rng.choice(("key", "n", "total", "at"))] = copy.deepcopy(rng.choice(junk))
    return st


fell, new_not_held, a_free_for_good, shapes = 0, 0, [], 1500
gate.time.time = lambda: t0 + 60
try:
    for _ in range(shapes):
        st = mutated()
        raw = json.dumps(st)
        STATE.write_text(raw)
        try:
            gate.note_idle()
            STATE.write_text(raw)
            new = gate.decide({"session_id": "NEW"}, [], [], ["pid:1"])[0]
            gate.decide({"session_id": "A"}, [], [], ["pid:1"])
            new_not_held += not new
            # is A let go for good?  37 h later, beside a run, A must be held again
            gate.time.time = lambda: t0 + 60 + 37 * H
            if not gate.decide({"session_id": "A"}, [], [], ["pid:1"])[0]:
                a_free_for_good.append(raw)
            gate.time.time = lambda: t0 + 60
        except Exception as exc:                                  # noqa: BLE001
            fell += 1
            print("   FELL OVER:", type(exc).__name__, raw[:160])
finally:
    gate.time.time = real
print(f"3. {shapes} damaged states: fell over {fell}, a new session not held {new_not_held}, "
      f"session A still let go 37 h later: {len(a_free_for_good)}")
for raw in sorted(set(a_free_for_good), key=len)[:3]:
    print("   e.g.", raw[:200])

# ---- 4. a crash in the middle of a write: os.replace fails once
STATE.unlink(missing_ok=True)
gate.decide({"session_id": "A"}, [], [], ["pid:1"])
before = STATE.read_text()
real_replace = gate.os.replace
gate.os.replace = lambda *a, **k: (_ for _ in ()).throw(OSError("crash"))
try:
    during = gate.decide({"session_id": "A"}, [], [], ["pid:1"])
    untouched = STATE.read_text() == before
finally:
    gate.os.replace = real_replace
after = gate.decide({"session_id": "A"}, [], [], ["pid:1"])
print(f"4. write fails once: stop let through {not during[0]}, state untouched {untouched}, "
      f"next stop refused {after[0]} with count {after[1]}; part files left: {len(list(own.glob('.state.json.*.part')))}")


# ---- 5. the real entry point, main(), in its own process
def run_main(payload='{"session_id": "M"}'):
    out = subprocess.run([sys.executable, "-B", str(COPY)], input=payload, capture_output=True, text=True,
                         env=dict(os.environ), timeout=60)
    return out.returncode, out.stderr.strip().splitlines()[-1][:110] if out.stderr.strip() else ""


STATE.unlink(missing_ok=True)
print("5a. nothing runs:", run_main())
live = own / "logs" / "run1"
live.mkdir()
(live / "cy_pulse.json").write_text(json.dumps({"written_at": real(), "pid": os.getpid(), "rounds": 1}))
codes = [run_main()[0] for _ in range(62)]
print(f"5b. 1 live run, 62 stops of 1 session: refused {codes.count(2)}, then let go {codes[60:]}; last line:", run_main()[1])
print("5c. another session beside the same run:", run_main('{"session_id": "N"}')[0])
other = own / "logs" / "run0_damaged"
other.mkdir(exist_ok=True)
for name, bad in (("null", "null"), ("a list", "[1]"), ("written_at a word", '{"written_at": "x", "pid": 1}'),
                  ("cut off", '{"written_at": 17')):
    (other / "cy_pulse.json").write_text(bad)
    STATE.unlink(missing_ok=True)
    code, line = run_main('{"session_id": "P"}')
    print(f"5d. a damaged pulse ({name}) beside the live run: exit {code} | {line}")
    if code != 2:
        print("    FALSIFIED: 1 damaged pulse file lets the session go beside a live run")
(other / "cy_pulse.json").unlink()
other.rmdir()
(live / "cy_pulse.json").unlink()
print("5e. the run is over:", run_main())
