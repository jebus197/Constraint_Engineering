# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 27fcfaf7a5b6cb952197db495b472e5779112727b3954379d6f7eafcd6c784c0
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION G. How long do the test files a `test_cmd` names take, WITHOUT running pytest?

The seat may not run pytest. This imports each named test file in a fresh interpreter and calls
every test in it that needs nothing pytest would have to supply (no fixture, no parametrize),
timing the import and each call. It is a LOWER bound on the file's own work and says how many
tests it could not call, so the reader can see how much of the file the figure covers.
1 file per process, 1 process at a time, nothing written.

    python3 -B qg_time_the_named_test_files_without_pytest.py FILE [FILE ...]
"""
import json
import subprocess
import sys

ONE = r'''
import importlib.util, inspect, json, sys, time, pathlib, os
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "bench")]
path = sys.argv[1]
t0 = time.perf_counter()
spec = importlib.util.spec_from_file_location(pathlib.Path(path).stem.replace("-", "_"), path)
mod = importlib.util.module_from_spec(spec); sys.modules[spec.name] = mod
spec.loader.exec_module(mod)
t_import = time.perf_counter() - t0
ran = failed = needs = 0; slowest = (0.0, "")
def call(fn, name):
    global ran, failed, slowest
    t = time.perf_counter()
    try:
        fn()
    except BaseException as e:
        if type(e).__name__ not in ("Skipped", "XFailed"):
            failed += 1
    d = time.perf_counter() - t
    ran += 1
    if d > slowest[0]: slowest = (d, name)
def plain(fn, skip=0):
    if getattr(fn, "pytestmark", None):
        return False
    ps = list(inspect.signature(fn).parameters.values())[skip:]
    return all(p.default is not inspect._empty for p in ps)
t1 = time.perf_counter()
for name, obj in list(vars(mod).items()):
    if name.startswith("test_") and inspect.isfunction(obj):
        if plain(obj): call(obj, name)
        else: needs += 1
    elif name.startswith("Test") and inspect.isclass(obj) and obj.__module__ == mod.__name__:
        inst = obj()
        for m, f in inspect.getmembers(obj, inspect.isfunction):
            if m.startswith("test_"):
                if plain(f, 1): call(getattr(inst, m), f"{name}.{m}")
                else: needs += 1
print(json.dumps({"file": path, "import_s": round(t_import, 2), "called": ran, "raised": failed,
                  "not_callable_without_pytest": needs,
                  "calls_s": round(time.perf_counter() - t1, 2),
                  "slowest": [round(slowest[0], 2), slowest[1]]}))
'''
total = 0.0
for f in sys.argv[1:]:
    r = subprocess.run([sys.executable, "-B", "-c", ONE, f], capture_output=True, text=True,
                       timeout=280)
    line = (r.stdout.strip().splitlines() or ["{}"])[-1]
    try:
        d = json.loads(line)
    except ValueError:
        print(f"{f}: could not be measured: {(r.stderr or r.stdout)[-300:]}")
        continue
    total += d["import_s"] + d["calls_s"]
    print(json.dumps(d))
print(f"TOTAL import + calls: {total:.1f} s over {len(sys.argv) - 1} file(s)")
