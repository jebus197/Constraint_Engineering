# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e45d52ae20d6d7d7a666122cf528666cb46ba8bd4012151355e114e06e1d07bb
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat cc2, joint round 2026-12-28, question A: attack the committed gate as it stands.

Plays ONLY a copy of hooks/cy_monitor_gate.py whose state, logs and park file are in a scratch
folder of this program's own; asserts that before the first Stop. Never the live state.

  python3 -B gate_attacked.py [path-of-gate]        (default: the committed hooks/cy_monitor_gate.py)

  W  random stop schedules (1-4 sessions, gaps of 1 s to 60 h, idle spells, new and same activities):
     the most refusals of 1 session in any closed 36 h window, and whether a session is let go for
     good (not held on a new run 37 h after the schedule).
  F  damaged state files: every field of the state and of a session record replaced by 13 JSON values;
     does a Stop crash (the hook then lets every stop through), is the session let go for good?
  C  2 and 4 processes stopping at once on 1 state file: the most refusals any session gets.
  M  the real entry point main(): a planted live pulse refuses (exit 2), nothing running is silent (0).
  L  pre-existing: let-through stops are counted in `total`, so a 2nd run can find the ceiling spent.
"""
import importlib.util, io, json, os, pathlib, random, shutil, subprocess, sys, tempfile, time, contextlib, hashlib

REPO = pathlib.Path(__file__).resolve().parents[4]
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "hooks/cy_monitor_gate.py"
WORKER = len(sys.argv) > 2 and sys.argv[2] == "--worker"
own = pathlib.Path(tempfile.mkdtemp(prefix="cc2_gate_"))
STATE, LOGS, PARK = own / "state.json", own / "logs", own / "parked"
LOGS.mkdir()
os.environ.update({"CDSFL_CY_STATE": str(STATE), "CDSFL_CY_LOGS": str(LOGS),
                   "CDSFL_CY_PARKED": str(PARK), "CDSFL_CY_NO_PGREP": "1"})
if WORKER:
    os.environ["CDSFL_CY_STATE"] = sys.argv[3]
copy = own / "gate_copy.py"
shutil.copy(SRC, copy)
spec = importlib.util.spec_from_file_location("gate_copy", copy)
G = importlib.util.module_from_spec(spec)
spec.loader.exec_module(G)
assert str(G.state_path()).startswith(tempfile.gettempdir().rstrip("/")[:8]) or "cc2_gate_" in str(G.state_path()) or WORKER
assert G.logs_dir() == LOGS and G.parked_path() == PARK
assert ".claude" not in str(G.state_path())
REAL = time.time
H = 3600.0

if WORKER:
    held = 0
    sess = sys.argv[5]
    for i in range(int(sys.argv[4])):
        held += bool(G.decide({"session_id": sess}, [], [], [f"{sess}{i}"])[0])
    pathlib.Path(sys.argv[6]).write_text(str(held))
    shutil.rmtree(own, ignore_errors=True)
    sys.exit(0)


def window_max(times):
    times, best, j = sorted(times), 0, 0
    for i, t in enumerate(times):
        while times[j] < t - 36 * H:
            j += 1
        best = max(best, i - j + 1)
    return best


def attack_w(trials=240, seed=7):
    rng = random.Random(seed)
    worst, free, crashes = 0, 0, 0
    gaps = [1, 30, 600, 1800, 3 * H, 12 * H, 30 * H, 35.9 * H, 36 * H, 36.01 * H, 40 * H, 60 * H]
    for _ in range(trials):
        STATE.unlink(missing_ok=True)
        clock = [REAL()]
        G.time.time = lambda: clock[0]
        sessions = [f"s{k}" for k in range(rng.randint(1, 4))]
        refusals = {s: [] for s in sessions}
        act = ["a0"]
        try:
            for i in range(rng.randint(150, 500)):
                g = rng.choice(gaps)
                clock[0] += g * rng.random() if rng.random() < .5 else g
                r = rng.random()
                if r < .15:
                    act = [f"a{i}"]
                elif r < .2:
                    G.note_idle()
                    continue
                s = rng.choice(sessions)
                if G.decide({"session_id": s}, [], [], act)[0]:
                    refusals[s].append(clock[0])
            for s in sessions:
                worst = max(worst, window_max(refusals[s]))
            clock[0] += 37 * H
            for s in sessions:
                if not G.decide({"session_id": s}, [], [], ["fresh-run"])[0]:
                    free += 1
        except Exception as exc:                         # noqa: BLE001
            crashes += 1
            print("   crash:", type(exc).__name__, exc)
        finally:
            G.time.time = REAL
    return worst, free, crashes, trials


VALUES = [None, True, -1, 0, 1e308, float("inf"), float("nan"), "x", "", [], {}, [1], {"a": 1}]


def damaged_states():
    base = {"key": "A|e0", "n": 3, "act": ["pid:4242"], "epoch": 0, "sess": "A", "total": 3,
            "by_session": {"A": {"key": "A|e0", "n": 3, "total": 3, "at": REAL()}}}
    for field in ("key", "n", "act", "epoch", "sess", "total", "by_session"):
        for v in VALUES:
            yield f"top.{field}={v!r}", {**base, field: v}
    for field in ("key", "n", "total", "at"):
        for v in VALUES:
            yield f"rec.{field}={v!r}", {**base, "by_session": {"A": {**base["by_session"]["A"], field: v}}}
    for v in VALUES:
        yield f"rec={v!r}", {**base, "by_session": {"A": v}}
    for text in ("{broken", "[]", "null", "5", '"s"', ""):
        yield f"text={text!r}", text


def attack_f():
    crashed, let_go = [], []
    for name, st in damaged_states():
        STATE.write_text(st if isinstance(st, str) else json.dumps(st))
        clock = [REAL()]
        G.time.time = lambda: clock[0]
        try:
            G.decide({"session_id": "A"}, [], [], ["4242"])
            G.note_idle()
            late = False
            for h in range(1, 200):
                clock[0] += H
                if G.decide({"session_id": "A"}, [], [], [f"r{h}"])[0] and h > 37:
                    late = True
            if not late:
                let_go.append(name)
        except Exception as exc:                         # noqa: BLE001
            crashed.append(f"{name}: {type(exc).__name__}")
        finally:
            G.time.time = REAL
    return crashed, let_go, sum(1 for _ in damaged_states())


def attack_c(procs, n=400):
    st = own / f"conc_{procs}.json"
    outs = [own / f"out_{procs}_{k}" for k in range(procs)]
    ps = [subprocess.Popen([sys.executable, "-B", __file__, str(SRC), "--worker", str(st), str(n), f"P{k}", str(outs[k])])
          for k in range(procs)]
    for p in ps:
        p.wait()
    book = json.loads(st.read_text())["by_session"]
    return [int(o.read_text()) for o in outs], {s: r["total"] for s, r in sorted(book.items())}


def attack_m():
    def run(payload):
        err = io.StringIO()
        sys.stdin = io.StringIO(json.dumps(payload))
        with contextlib.redirect_stderr(err):
            code = G.main()
        sys.stdin = sys.__stdin__
        return code, err.getvalue()
    STATE.unlink(missing_ok=True)
    quiet = run({"session_id": "M"})
    d = LOGS / "run1"
    d.mkdir()
    (d / "cy_pulse.json").write_text(json.dumps({"written_at": REAL(), "pid": os.getpid(), "rounds": 2, "log": "x.log"}))
    held = run({"session_id": "M"})
    PARK.write_text("parked")
    parked = run({"session_id": "M"})
    PARK.unlink()
    shutil.rmtree(d)
    return quiet, held, parked


def attack_l(let_through):
    STATE.unlink(missing_ok=True)
    clock = [REAL()]
    G.time.time = lambda: clock[0]
    try:
        for _ in range(60 + let_through):
            clock[0] += 60
            G.decide({"session_id": "L"}, [], [], ["run1"])
        held2 = 0
        for _ in range(60):
            clock[0] += 60
            held2 += bool(G.decide({"session_id": "L"}, [], [], ["run2"])[0])
        return held2
    finally:
        G.time.time = REAL


print(f"gate under attack: {SRC.name} sha256 {hashlib.sha256(SRC.read_bytes()).hexdigest()[:16]}; state {STATE}")
w = attack_w()
print(f"W  {w[3]} random schedules: most refusals of 1 session in any 36 h = {w[0]} (ceiling {G.MAX_REFUSALS_PER_SESSION}); "
      f"sessions not held on a new run 37 h later = {w[1]}; crashes = {w[2]}")
crashed, let_go, total = attack_f()
print(f"F  {total} damaged states: crashed {len(crashed)} {crashed[:6]}; never held after 37 h over 8 days {len(let_go)} {let_go[:8]}")
for k in (2, 4):
    held, totals = attack_c(k)
    print(f"C  {k} processes at once, 400 stops each, a new run every stop: refusals per session {held}; totals on file {totals}")
quiet, held, parked = attack_m()
print(f"M  nothing running: exit {quiet[0]}, {len(quiet[1])} characters | live pulse: exit {held[0]}, "
      f"'{held[1].strip().splitlines()[-1]}' | parked: exit {parked[0]}, {len(parked[1])} characters")
print("L  pre-existing: run 2's refusals after 60 refusals and N let-through stops beside run 1:",
      {n: attack_l(n) for n in (0, 60, 119, 120, 200)})
shutil.rmtree(own, ignore_errors=True)
