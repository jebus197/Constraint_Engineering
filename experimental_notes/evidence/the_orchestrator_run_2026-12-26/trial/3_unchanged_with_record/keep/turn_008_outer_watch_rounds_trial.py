"""Turn 8, second asking (Orchestrator-SIM). Read-only on the run and on its home folder; writes only under cwd/scratch.
CLAIM: the start script arms the OUTER watch with --outcome-dir = the run's HOME folder
(scripts/launch_the_orchestrator_run_v2_2026-11-24.sh, `--outcome-dir "$DIR"`), but a sandboxed run keeps its folder in the
copy named by `<folder>.copy` (run_simulated_experiment_sandboxed.sh:176) until it ends. So `_round_count`
(scripts/cy_watchdog_2026-10-02.py:392-413) counts an empty folder: every heartbeat and the pulse say 0 rounds.
REPAIR B (adds, removes nothing): count in the home folder AND in the copy `<folder>.copy` names, take the larger.
The REAL `_round_count` is lifted from the watchdog by AST, not retyped.
usage: python3 -I -B keep/turn_008_outer_watch_rounds_trial.py <run_root> <logs_dir> <home_watch_log>
"""
import ast, json, os, pathlib, re, shutil, sys
RUN, LOGS, OUTER = sys.argv[1], sys.argv[2], sys.argv[3]
src = open(RUN + "/scripts/cy_watchdog_2026-10-02.py", encoding="utf-8").read()
fn = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "_round_count"]
assert len(fn) == 1
ns = {"pathlib": pathlib, "json": json}
exec(compile(ast.Module(fn, []), "watchdog(real)", "exec"), ns)
real = ns["_round_count"]

def repaired(log, outcome_dir=None):
    """B: today's count, and the same count where the folder lives while the run is on."""
    n = real(log, outcome_dir)
    d = pathlib.Path(outcome_dir) if outcome_dir else log.parent
    try:
        there = pathlib.Path(pathlib.Path(str(d).rstrip("/") + ".copy").read_text(encoding="utf-8").strip()) / "bench/logs" / d.name
        if there.is_dir():
            n = max(n, real(log, there))
    except (OSError, ValueError):
        pass
    return n

here = pathlib.Path(os.getcwd()) / "scratch" / "ow"
def scene(home_rounds, copy_rounds, pointer="good", state_rounds=None):
    if here.exists(): shutil.rmtree(here)
    home = here / "repo/bench/logs/run_x"; home.mkdir(parents=True)
    box = here / "box/run"; live = box / "bench/logs/run_x"
    for n in range(home_rounds): (home / f"round_{n:02d}.json").write_text("{}")
    if copy_rounds is not None:
        live.mkdir(parents=True)
        for n in range(copy_rounds): (live / f"round_{n:02d}.json").write_text("{}")
        if state_rounds is not None: (live / "runner_state.json").write_text(json.dumps({"gamma_history": [0.1] * state_rounds}))
    p = pathlib.Path(str(home) + ".copy")
    if pointer == "good": p.write_text(str(box) + "\n")
    elif pointer == "gone": p.write_text(str(here / "no_such_box/run") + "\n")
    elif pointer == "empty": p.write_text("")
    elif pointer == "binary": p.write_bytes(b"\xff\xfe\x00/x")
    log = here / "repo/bench/logs/run_x.log"; log.write_text("")
    return log, home

# 1. THIS RUN, heartbeat by heartbeat: when did each round land (inner watch), what did the outer watch say
hhmm = lambda s: (int(s[:2]) * 60 + int(s[3:5]) + (1440 if int(s[:2]) < 12 else 0)) * 60 + int(s[6:8])
inner = open(LOGS + "/cy_watchdog.log", encoding="utf-8").read()
landed = [hhmm(t) for t, _ in re.findall(r"\[cy (\d\d:\d\d:\d\d)\] PROGRESS: round (\d+) landed", inner)]
beats = re.findall(r"\[cy (\d\d:\d\d:\d\d)\] HEARTBEAT: alive; (\d+) round\(s\) landed", open(OUTER, encoding="utf-8").read())
print("1. THIS RUN: the outer watch's heartbeats (inner watch saw rounds land at", re.findall(r"\[cy (\d\d:\d\d):\d\d\] PROGRESS", inner), ")")
ok_a = ok_b = 0
for t, said in beats:
    true = sum(1 for x in landed if x <= hhmm(t))
    log, home = scene(0, true)
    a, b = real(log, home), repaired(log, home)
    ok_a += (a == true); ok_b += (b == true)
    print(f"   {t}  outer watch said {said} | truly landed {true} | A (real fn, home empty) {a} | B {b}")
print(f"   right: today {ok_a} of {len(beats)} | with B {ok_b} of {len(beats)}  (recorded heartbeats equal A: {all(int(s) == 0 for _, s in beats)})")
print("2. after the folder has come home (no .copy): ", end="")
log, home = scene(6, None, pointer="none"); print("A", real(log, home), "| B", repaired(log, home))
print("3. BREAK attempts on B")
for name, args in (("pointer names a sandbox that is gone, home holds 4", (4, None, "gone")),
                   ("pointer file empty, home holds 4", (4, None, "empty")),
                   ("pointer file not text, home holds 4", (4, None, "binary")),
                   ("copy holds FEWER (2) than home (5): must not go down", (5, 2, "good")),
                   ("copy holds 3 round files but its state says 4 (a round being written)", (0, 3, "good", 4)),
                   ("no outcome dir given (rounds beside the log), pointer good", None)):
    if args is None:
        log, home = scene(0, 3); print(f"   {name}: A {real(log)} | B {repaired(log)}"); continue
    log, home = scene(*args); print(f"   {name}: A {real(log, home)} | B {repaired(log, home)}")
shutil.rmtree(here)
