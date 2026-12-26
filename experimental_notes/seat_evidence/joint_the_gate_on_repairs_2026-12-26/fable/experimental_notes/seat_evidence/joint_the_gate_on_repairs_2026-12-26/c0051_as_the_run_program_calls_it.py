# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ae78bbbd8ad940531c33216fd36c475fe91e3799475546f6257f7341f59ea145
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""C0051's whole repair adds a parameter `n_obs` that defaults to None. The run program's
only call is `_mem.update_drift(_fc, _c / _seen)` (bench/reference_runner_v3.py), with no
`n_obs`. So: called as the run program calls it, does the file with both parts behave
differently from the reviewed file at all?

usage: python3 -B c0051_as_the_run_program_calls_it.py <tree>
"""
import importlib.util, json, logging, pathlib, random, re, shutil, sys, tempfile
logging.disable(logging.CRITICAL)
TREE = pathlib.Path(sys.argv[1]).resolve()
sys.dont_write_bytecode = True
x = json.loads((TREE / "bench/logs/orchestrator_sim_20261225T234012Z/b20_memory_report.json").read_text())["registry"]["entries"]["C0051"]
calls = [l.strip() for l in (TREE / "bench/reference_runner_v3.py").read_text().splitlines() if re.search(r"\.update_drift\(", l)]
print("calls of update_drift in the run program:", calls, "| with n_obs:", sum("n_obs" in c for c in calls))
tmp = pathlib.Path(tempfile.mkdtemp(prefix="fable_joint_c0051b_"))
try:
    mods = {}
    for name, text in (("mem_given", (TREE / "bench/dm/_memory.py").read_text()), ("mem_whole", x["corrected_copy"])):
        p = tmp / f"{name}.py"; p.write_text(text)
        spec = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(spec)
        sys.modules[name] = m; spec.loader.exec_module(m); mods[name] = m
    same = diff = 0
    alarms = {"mem_given": 0, "mem_whole": 0}
    for n in (1, 4, 20, 200):
        for rep in range(101):
            rng = random.Random(1000 * n + rep)
            series = [sum(rng.random() < 0.5 for _ in range(n)) / n for _ in range(300)]
            out = {}
            for name, M in mods.items():
                m = M.ImmuneMemory(drift_threshold=2.0)
                out[name] = [bool(m.update_drift(7, r)) for r in series]      # as the run program calls it
                alarms[name] += any(out[name])
            same += out["mem_given"] == out["mem_whole"]; diff += out["mem_given"] != out["mem_whole"]
    print(f"404 series of 300 steps, called without n_obs: the 2 files answer alike in {same}, differently in {diff}")
    print("series with an alarm:", alarms)
    assert diff, "called as the run program calls it, both parts of C0051's repair change nothing"
finally:
    shutil.rmtree(tmp, ignore_errors=True)
