# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 838ecb8e6d780c6e4f1f7936737a33767232c437eac73d6e75f98d86187d2dcd
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat cc2, blind round 2026-12-28, question A. Plays the SAME Stop events on 4 forms of
hooks/cy_monitor_gate.py, each loaded from a scratch copy, with a state file of this program's own
and a clock this program sets (never his live state):
  head  = the committed form (1 count for all sessions), rebuilt by reversing lands_now.diff's hunk
  fable = fable's 27-Dec repair applied to head
  cc1   = the form in the tree
  mine  = cc1 with `at` renewed only by a REFUSED stop (the candidate repair)
"""
import importlib.util, json, os, pathlib, sys, tempfile, time
HERE = pathlib.Path(__file__).resolve().parent
own = pathlib.Path(tempfile.mkdtemp(prefix="cc2_gate_"))
STATE = own / "state.json"
os.environ.update(CDSFL_CY_STATE=str(STATE), CDSFL_CY_LOGS=str(own / "logs"),
                  CDSFL_CY_PARKED=str(own / "absent"), CDSFL_CY_NO_PGREP="1")
real = time.time
CLOCK = [real()]
H = 3600.0

def load(name):
    spec = importlib.util.spec_from_file_location(f"g_{name}", HERE / "forms" / f"{name}_form.py")
    g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
    assert g.state_path() == STATE
    return g

def stop(g, s, act):
    time.time = lambda: CLOCK[0]
    try:
        return bool(g.decide({"session_id": s}, [], [], act)[0])
    finally:
        time.time = real

def fresh():
    STATE.unlink(missing_ok=True); CLOCK[0] = real()

def exhaust(g, s="A", k=200):
    for i in range(k):
        stop(g, s, [f"x{i}"]); CLOCK[0] += 1

def p_alternate(g, n, churn):
    fresh(); who = [f"s{i}" for i in range(n)]; held = dict.fromkeys(who, 0)
    for i in range(400):
        for s in who:
            held[s] += stop(g, s, [str(50000 + i)] if churn else ["4242"]); CLOCK[0] += 1
    return sorted(set(held.values()))

def p_silence(g, hours):
    fresh(); exhaust(g); CLOCK[0] += hours * H
    return stop(g, "A", ["new"])

def p_weeks(g, every_h, days=14):
    """A lone session used its 180, then stops beside a live run every `every_h` hours."""
    fresh(); exhaust(g); n = held = 0
    while CLOCK[0] < real() + days * 24 * H:
        CLOCK[0] += every_h * H; n += 1; held += stop(g, "A", ["4242"])
    return f"{held} of {n}"

def p_window(g, minutes=10, days=14):
    """Worst 36-h window of refusals, 1 stop every `minutes` and a new activity each time."""
    fresh(); t0 = CLOCK[0]; times = []
    for i in range(int(days * 24 * 60 / minutes)):
        CLOCK[0] = t0 + i * minutes * 60
        if stop(g, "A", [f"y{i}"]): times.append(CLOCK[0])
    best = j = 0
    for i, t in enumerate(times):
        while times[j] < t - 36 * H: j += 1
        best = max(best, i - j + 1)
    return best, len(times)

def p_jump(g, hours):
    """Clock jumps forward after the 180 are used; refusals in the next REAL hour."""
    fresh(); exhaust(g); CLOCK[0] += hours * H; held = 0
    for i in range(300):
        held += stop(g, "A", [f"z{i}"]); CLOCK[0] += 1
    return held

def p_damaged(g):
    fell = []
    for text in ("{broken", '{"by_session": {"A": 5}}', '{"by_session": [1]}',
                 '{"sess": "A", "key": "A|e0", "n": "x", "total": null}',
                 json.dumps({"by_session": {"A": {"key": "A|e0", "n": 1, "total": 1e999, "at": real()}}}),
                 '{"act": 5}', '{"epoch": "x"}'):
        fresh(); STATE.write_text(text)
        try: stop(g, "A", ["1"])
        except Exception as e: fell.append(type(e).__name__)
        else: fell.append("ok")
    return fell

for name in ("head", "fable", "cc1", "mine"):
    g = load(name)
    print(name)
    print(f"  400 stops each, 1 run:     1/2/33 sessions -> {[p_alternate(g, n, False) for n in (1, 2, 33)]}")
    print(f"  400 stops each, new runs:  1/2/33 sessions -> {[p_alternate(g, n, True) for n in (1, 2, 33)]}")
    print(f"  180 used, held again after 35 h: {p_silence(g, 35)}, after 37 h: {p_silence(g, 37)}")
    print(f"  180 used, then a stop beside a run every 12 h / 24 h / 35 h for 14 days, refused: "
          f"{p_weeks(g, 12)} / {p_weeks(g, 24)} / {p_weeks(g, 35)}")
    print(f"  worst 36-h window, 1 stop per 10 min for 14 days, new activity each: {p_window(g)} (window max, all)")
    print(f"  clock +37 h right after the 180: refusals in the next 300 s: {p_jump(g, 37)}")
    print(f"  damaged states: {p_damaged(g)}")
