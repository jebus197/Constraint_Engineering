# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b8a8fd51563180f7a42f48599074b2a4dfae24edbdb3bb3d48dc74abb6ac5eef
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls, without pytest, every test of `TestARepairBesideTheFieldMarks` with its parameters, on
the tree as it stands; with `fault` as 1st argument `bench/runner_core.py` is loaded as it was
before the guard (the copy kept in the scratch folder) and the new test must then fail.
Needs CDSFL_SHADOW_LOG_DIR."""
import importlib.util
import inspect
import os
import pathlib
import sys
import types

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "bench"))
if sys.argv[1:] == ["fault"]:
    before = pathlib.Path(os.environ["CDSFL_SHADOW_LOG_DIR"]) / "runner_core.before.py"
    for name in ("bench.runner_core", "runner_core"):
        mod = types.ModuleType(name)
        mod.__file__ = str(REPO / "bench/runner_core.py")
        sys.modules[name] = mod
    exec(compile(before.read_text(encoding="utf-8"), mod.__file__, "exec"), mod.__dict__)
    sys.modules["bench.runner_core"] = sys.modules["runner_core"] = mod
    import bench
    bench.runner_core = mod
spec = importlib.util.spec_from_file_location(
    "t_fix", REPO / "bench/tests/test_fix_application_contract.py")
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
cls = t.TestARepairBesideTheFieldMarks
passed = failed = 0
for name, fn in inspect.getmembers(cls, inspect.isfunction):
    if not name.startswith("test_"):
        continue
    sets = [m.args[1] for m in getattr(fn, "pytestmark", []) if m.name == "parametrize"]
    for arg in (sets[0] if sets else [None]):
        try:
            fn(cls()) if arg is None else fn(cls(), arg)
            passed += 1
        except AssertionError as exc:
            failed += 1
            print(f"  FAILS: {name}[{str(arg)[:50]!r}]: {str(exc)[:80]!r}")
print(f"TestARepairBesideTheFieldMarks: {passed} calls pass, {failed} fail")
