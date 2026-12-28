# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f1afacf69e2420784d8b3addf6391b203636c83de2168315e8311002c067aba4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, question A: the gate played on a COPY, with a state file of its own (never the live one).
  1  1 session, 400 stops: the 2 ceilings.
  2  a session that used its 180 and then stops once every 24 h beside a live run, for 30 days.
  3  the clock set forward 37 h and back again.
  4  2 and 4 sessions stopping AT THE SAME MOMENT in processes of their own (the hook is 1 process a stop).
Run: python3 -B experimental_notes/seat_evidence/blind_the_6_decisions_2026-12-28/A_the_gate_played.py [path of a gate file]
"""
import importlib.util, json, multiprocessing as mp, os, pathlib, shutil, sys, tempfile, time
REPO = pathlib.Path(__file__).resolve().parents[3]
SOURCE = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "hooks" / "cy_monitor_gate.py"
own = pathlib.Path(tempfile.mkdtemp(prefix="fable_gate_"))
STATE = own / "state.json"
os.environ["CDSFL_CY_STATE"] = str(STATE)
os.environ["CDSFL_CY_PARKED"] = str(own / "no_such_park_file")
COPY = own / "gate_copy.py"
shutil.copy(SOURCE, COPY)

def load():
    spec = importlib.util.spec_from_file_location("gate_copy", COPY)
    g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
    assert g.state_path() == STATE
    return g

def worker(session, stops, out, go):
    g = load()
    held = 0
    go.wait()                                  # all sessions begin at the same moment
    for i in range(stops):
        held += bool(g.decide({"session_id": session}, [], [], [f"{session}-{i}"])[0])   # a new run each time
    out.put((session, held))

if __name__ == "__main__":
    g, real = load(), time.time
    STATE.unlink(missing_ok=True)
    one = sum(bool(g.decide({"session_id": "A"}, [], [], ["4242"])[0]) for _ in range(400))
    STATE.unlink(missing_ok=True)
    new = sum(bool(g.decide({"session_id": "A"}, [], [], [str(i)])[0]) for i in range(400))
    print(f"1  1 session, 400 stops: held {one} times beside 1 run, {new} beside a new run each time "
          f"(ceilings {g.MAX_REFUSALS} and {g.MAX_REFUSALS_PER_SESSION})")
    try:
        held = []
        for day in range(1, 31):
            g.time.time = lambda d=day: real() + 86400 * d
            held.append(bool(g.decide({"session_id": "A"}, [], [], [f"run of day {day}"])[0]))
        print(f"2  the same session, 1 stop every 24 h beside a new live run for 30 days: held {sum(held)} of 30")
        g.time.time = lambda: real() + 86400 * 30 + 37 * 3600
        again = bool(g.decide({"session_id": "A"}, [], [], ["after 37 h of silence"])[0])
        print(f"   and after 37 h without a counted stop: held again {again}")
        STATE.unlink(missing_ok=True)
        g.time.time = real
        for i in range(200):
            g.decide({"session_id": "B"}, [], [], [str(i)])
        g.time.time = lambda: real() + 37 * 3600
        forward = sum(bool(g.decide({"session_id": "B"}, [], [], [f"f{i}"])[0]) for i in range(200))
        g.time.time = real
        back = sum(bool(g.decide({"session_id": "B"}, [], [], [f"b{i}"])[0]) for i in range(200))
        g.time.time = lambda: real() + 36 * 3600
        later = sum(bool(g.decide({"session_id": "B"}, [], [], [f"c{i}"])[0]) for i in range(3))
        print(f"3  180 used, the clock 37 h forward: held {forward} more; the clock back again: {back} more, "
              f"and 36 h of real time later (its count now stands 37 h ahead): {later} of 3")
    finally:
        g.time.time = real
    for sessions in (2, 4):
        worst = 0
        for trial in range(3):
            STATE.unlink(missing_ok=True)
            out, go = mp.Queue(), mp.Event()
            ps = [mp.Process(target=worker, args=(f"s{k}", 2000, out, go)) for k in range(sessions)]
            [p.start() for p in ps]; time.sleep(1.5); go.set()
            got = dict(out.get(timeout=200) for _ in ps); [p.join() for p in ps]
            worst = max(worst, *got.values())
        print(f"4  {sessions} sessions at the same moment, 2000 stops each, 3 trials: the most 1 session was held is {worst} "
              f"({'FALSIFIED: above the ceiling of ' + str(g.MAX_REFUSALS_PER_SESSION) if worst > g.MAX_REFUSALS_PER_SESSION else 'within the ceiling'})")
