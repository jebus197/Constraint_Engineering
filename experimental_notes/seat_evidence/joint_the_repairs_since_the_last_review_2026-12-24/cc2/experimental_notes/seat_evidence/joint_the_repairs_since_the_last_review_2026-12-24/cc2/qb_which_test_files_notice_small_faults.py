# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a7a088d09e8913c6a6d33ee1554d50d8fb7fc87e70bf953d2f5fb2a7d4f522c7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question B(b): which hermetic test files notice the 14 small faults on bench/runner_core.py?

usage: python3 -B qb_which_test_files_notice_small_faults.py REPO TESTFILE [...]

NO PYTEST. The 14 faults are made by `faults()` of the brief's own
experimental_notes/evidence/repair_checks_2026-12-24/small_faults.py, picked exactly as it picks
them. For each fault the target is overwritten IN THIS COPY, put back in a `finally`, and in a fresh
interpreter every test function and method of each file that takes no argument but `self` is
called. A test raising anything counts as noticing; tests that need a fixture are not called and
are counted. A file that already fails unmodified is reported and not scored.
"""
import ast, json, pathlib, subprocess, sys

REPO = pathlib.Path(sys.argv[1]).resolve()
FILES = sys.argv[2:]
TARGET = REPO / "bench/runner_core.py"
SF = REPO / "experimental_notes/evidence/repair_checks_2026-12-24/small_faults.py"
src_sf = SF.read_text()
ns = {}
exec(compile(ast.Module([n for n in ast.parse(src_sf).body
                         if isinstance(n, (ast.Import, ast.FunctionDef))
                         or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "SWAP")],
                        []), "small_faults", "exec"), ns)
CALL = r'''
import importlib.util, inspect, json, sys, pathlib
sys.path[:0] = [sys.argv[1], sys.argv[1] + "/bench"]
out = {}
for f in sys.argv[2:]:
    ran = failed = needs = 0
    try:
        spec = importlib.util.spec_from_file_location("t_" + pathlib.Path(f).stem.replace("-", "_"), f)
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    except BaseException as e:
        out[f] = {"import_error": type(e).__name__}; continue
    calls = []
    for n, o in vars(m).items():
        if n.startswith("test_") and inspect.isfunction(o):
            calls.append((o, None))
        elif n.startswith("Test") and inspect.isclass(o):
            for mn, mo in vars(o).items():
                if mn.startswith("test_") and inspect.isfunction(mo):
                    calls.append((mo, o))
    for fn, cls in calls:
        params = [p for p in inspect.signature(fn).parameters if p != "self"]
        if params:
            needs += 1; continue
        ran += 1
        try:
            fn(cls()) if cls else fn()
        except BaseException as e:
            if type(e).__name__ in ("Skipped", "SkipTest"): ran -= 1; continue
            failed += 1
    out[f] = {"ran": ran, "failed": failed, "need_fixture": needs}
print(json.dumps(out))
'''
def call():
    r = subprocess.run([sys.executable, "-B", "-c", CALL, str(REPO), *FILES], capture_output=True,
                       text=True, timeout=600, cwd=str(REPO))
    return json.loads(r.stdout.strip().splitlines()[-1])

good = TARGET.read_text()
fs = ns["faults"](good); n = 14; step = max(1, len(fs) // n)
picked = fs[step // 2::step][:n]
base = call()
print("unmodified:", {pathlib.Path(k).name: v for k, v in base.items()})
noticed = {f: 0 for f in FILES}
rows = []
try:
    for label, text in picked:
        TARGET.write_text(text)
        res = call()
        hit = [f for f in FILES if res[f].get("failed", 0) > base[f].get("failed", 0)
               or "import_error" in res[f] and "import_error" not in base[f]]
        for f in hit: noticed[f] += 1
        rows.append((label, [pathlib.Path(f).name[:38] for f in hit]))
finally:
    TARGET.write_text(good)
for label, hit in rows:
    print(f"  {label[:44]:44s} noticed by {len(hit)}: {hit}")
print("per file, of", len(picked), "faults:")
for f in FILES:
    print(f"  {noticed[f]:2d}  {pathlib.Path(f).name}")
print("union of all files:", sum(1 for _, h in rows if h), "of", len(picked),
      "| target restored:", TARGET.read_text() == good)
