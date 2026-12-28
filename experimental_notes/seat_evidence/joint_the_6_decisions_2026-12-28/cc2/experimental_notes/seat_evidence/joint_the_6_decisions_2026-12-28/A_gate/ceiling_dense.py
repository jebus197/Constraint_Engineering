# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ddab65d7ad8734dc0aaebea3f0cc2fe952e0a781e3cca15a98c38ed169352bf4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat cc2, joint 2026-12-28: dense random schedules against the committed gate's 36 h ceiling.
1 to 3 sessions, gaps drawn mostly short (1 s to 20 min) with bursts of silence of 35.9 h, 36 h,
36.01 h and 37 h, a new run on 30 per cent of stops. Scratch state only.
  python3 -B ceiling_dense.py"""
import importlib.util, os, pathlib, random, shutil, tempfile, time
REPO = pathlib.Path(__file__).resolve().parents[4]
own = pathlib.Path(tempfile.mkdtemp(prefix="cc2_dense_"))
os.environ.update({"CDSFL_CY_STATE": str(own / "s.json"), "CDSFL_CY_NO_PGREP": "1",
                   "CDSFL_CY_LOGS": str(own), "CDSFL_CY_PARKED": str(own / "p")})
shutil.copy(REPO / "hooks/cy_monitor_gate.py", own / "g.py")
spec = importlib.util.spec_from_file_location("g", own / "g.py"); G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
assert ".claude" not in str(G.state_path())
H, REAL, rng, worst, total_refused = 3600.0, time.time, random.Random(11), 0, 0
for trial in range(60):
    (own / "s.json").unlink(missing_ok=True)
    clock = [REAL()]; G.time.time = lambda: clock[0]
    ss = [f"s{k}" for k in range(rng.randint(1, 3))]; ref = {s: [] for s in ss}; act = "a"
    for i in range(1500):
        clock[0] += rng.choice([1, 5, 60, 600, 1200]) if rng.random() < .97 else rng.choice([35.9, 36, 36.01, 37]) * H
        if rng.random() < .3:
            act = f"a{i}"
        s = rng.choice(ss)
        if G.decide({"session_id": s}, [], [], [act])[0]:
            ref[s].append(clock[0])
    for s in ss:
        t = sorted(ref[s]); j = 0; total_refused += len(t)
        for i, x in enumerate(t):
            while t[j] < x - 36 * H: j += 1
            worst = max(worst, i - j + 1)
G.time.time = REAL
print(f"60 dense schedules, {total_refused} refusals in all: most refusals of 1 session in any closed 36 h window = {worst} "
      f"(ceiling {G.MAX_REFUSALS_PER_SESSION})")
shutil.rmtree(own, ignore_errors=True)
