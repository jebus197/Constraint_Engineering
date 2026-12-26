# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 974e75584354228fca50aacc36d39754eaf0c013ec7d3d8aaf921f060b29d872
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION B 1. `cc2` found: both parts of C0051's repair silence its test only by a
false alarm in 101 of 101 series without drift. I could not break "together they
cure" in the last round. Here I try to break cc2's result instead: other seeds, other
sizes of n, and the question whether the alarms were there before the repair.

The reviewed file and the stored `corrected_copy` of C0051 are loaded as they are
(the copy is written to a temporary folder outside the tree, and removed).

usage: python3 -B c0051_tried_to_break.py <tree>
"""
import importlib.util, json, pathlib, random, shutil, statistics, sys, tempfile
TREE = pathlib.Path(sys.argv[1]).resolve()
sys.dont_write_bytecode = True
x = json.loads((TREE / "bench/logs/orchestrator_sim_20261225T234012Z/b20_memory_report.json").read_text())["registry"]["entries"]["C0051"]
tmp = pathlib.Path(tempfile.mkdtemp(prefix="fable_joint_c0051_"))

def load(name, text):
    p = tmp / f"{name}.py"
    p.write_text(text)
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m)
    return m

try:
    given = load("mem_given", (TREE / "bench/dm/_memory.py").read_text())
    whole = load("mem_whole", x["corrected_copy"])

    def steps(M, n, seed, takes_n, reps=101, cap=300):
        rng = random.Random(seed); out = []
        for _ in range(reps):
            m = M.ImmuneMemory(drift_threshold=2.0); t = cap + 1
            for i in range(1, cap + 1):
                rate = sum(rng.random() < 0.5 for _ in range(n)) / n
                if (m.update_drift(7, rate, n_obs=n) if takes_n else m.update_drift(7, rate)):
                    t = i; break
            out.append(t)
        return sum(t <= cap for t in out), statistics.median(out)

    print("series without drift (true rate 0.5 = the memory's own expectation), 101 each, alarm within 300 steps")
    print(f"{'seed':>5} {'n':>4} | reviewed file: alarms, median step | both parts: alarms, median step")
    worst_whole, n200_given = 101, 0
    for seed in (1, 2, 3):
        for n in (1, 4, 20, 200):
            a, am = steps(given, n, seed, False)
            b, bm = steps(whole, n, seed, True)
            worst_whole = min(worst_whole, b)
            n200_given += a if n == 200 else 0
            print(f"{seed:>5} {n:>4} | {a:>3} of 101, {am:>5} | {b:>3} of 101, {bm:>5}")
    print("\nfewest alarms with both parts, over 12 settings:", worst_whole, "of 101")
    print("alarms of the reviewed file at n = 200, over 3 seeds:", n200_given, "of 303")
    # is it the standardising alone?  a CUSUM of z-scores with no slack passes ANY threshold in about h*h steps
    for h in (2.0, 5.0, 10.0):
        rng = random.Random(9); out = []
        for _ in range(101):
            m = whole.ImmuneMemory(drift_threshold=h); t = 301
            for i in range(1, 301):
                if m.update_drift(7, sum(rng.random() < 0.5 for _ in range(200)) / 200, n_obs=200):
                    t = i; break
            out.append(t)
        print(f"both parts, threshold {h}: alarms {sum(t <= 300 for t in out)} of 101, median step {statistics.median(out)}")
    assert worst_whole < 101, "cc2's result stands: with both parts every series without drift raises the alarm"
finally:
    shutil.rmtree(tmp, ignore_errors=True)
