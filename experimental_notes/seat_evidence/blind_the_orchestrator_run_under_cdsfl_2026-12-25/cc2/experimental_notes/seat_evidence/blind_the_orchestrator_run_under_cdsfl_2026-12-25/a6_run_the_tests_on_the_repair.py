# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: bef23c5ac2f2884b62ce0e08219ba4c88a6766ef89a4a766c67c52703e030565
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Runs, without pytest, every test of TestEveryTestReachesItsOwnFinding (repaired test file) and
the A1 falsifier against the REPAIRED runner_core, then the same tests against the SHIPPED one."""
import importlib.util, inspect, io, json, pathlib, sys, contextlib, itertools
E = pathlib.Path(__file__).resolve().parent
REPO = E.parents[2]
which = sys.argv[1]                       # "repaired" or "shipped"
bench = E / "repaired" / "bench" if which == "repaired" else REPO / "bench"
sys.path[:0] = [str(bench), str(REPO / "bench"), str(REPO)]
import runner_core as rc
assert pathlib.Path(rc.__file__).resolve() == (bench / "runner_core.py").resolve(), rc.__file__
rc._log = lambda *a, **k: None
spec = importlib.util.spec_from_file_location("t", E / "repaired/bench/tests/test_falsifier_described_block_2026-09-09.py")
t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
spec2 = importlib.util.spec_from_file_location("w", REPO / "scripts/where_each_test_went_2026-12-25.py")
w = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(w)
cls = t.TestEveryTestReachesItsOwnFinding
passed, failed = 0, []
for name, fn in inspect.getmembers(cls, inspect.isfunction):
    if not name.startswith("test_"): continue
    marks = [m for m in getattr(fn, "pytestmark", []) if m.name == "parametrize"]
    params = inspect.signature(fn).parameters
    if "report" in params:
        if name == "test_the_script_counts_a_known_case_rightly":   # needs tmp_path/monkeypatch/capsys
            continue
        cases = [dict(report=w)]
    elif marks:
        argnames = [a.strip() for a in marks[0].args[0].split(",")]
        cases = [dict(zip(argnames, v if len(argnames) > 1 else (v,))) for v in marks[0].args[1]]
    else:
        cases = [{}]
    for kw in cases:
        try:
            fn(cls(), **kw); passed += 1
        except Exception as exc:
            failed.append((name, kw if "report" not in kw else "report", repr(exc)[:200]))
print(which, "passed", passed, "failed", len(failed))
for f in failed: print("  FAILED", f)
# the module-level tests of the same file
for name, fn in inspect.getmembers(t, inspect.isfunction):
    if name.startswith("test_") and not inspect.signature(fn).parameters:
        fn()
print(which, "module-level tests without parameters: all ran")
