# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d0d80dd5673f0df21ea6ba6fb989b80d6d21163a2c36ae0612132ca35a787270
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls, without pytest, every test function of the class that holds the new test of the single
credit, on the tree as it stands; with `fault` as 1st argument the repair is taken out in memory
first and the new test must then fail. Needs CDSFL_SHADOW_LOG_DIR."""
import importlib.util
import inspect
import pathlib
import sys
import types

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "bench"))
RR = REPO / "bench/reference_runner_v3.py"
if sys.argv[1:] == ["fault"]:
    src = RR.read_text(encoding="utf-8")
    good = '''                if _judged in entry.get("sk_credited", ()):
                    R_new = R_old
                else:
                    entry.setdefault("sk_credited", []).append(_judged)
'''
    assert src.count(good) == 1
    mod = types.ModuleType("bench.reference_runner_v3")
    mod.__file__ = str(RR)
    sys.modules["bench.reference_runner_v3"] = sys.modules["reference_runner_v3"] = mod
    exec(compile(src.replace(good, ""), str(RR), "exec"), mod.__dict__)
spec = importlib.util.spec_from_file_location(
    "t_rk", REPO / "bench/tests/test_rk_carries_forward_across_rounds_2026-10-31.py")
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
cls = [v for v in vars(t).values() if isinstance(v, type)
       and hasattr(v, "test_a_new_test_does_not_bring_the_same_repair_a_2nd_credit")][0]
passed = failed = 0
for name, fn in inspect.getmembers(cls(), inspect.ismethod):
    if not name.startswith("test_"):
        continue
    params = [p for p in inspect.signature(fn).parameters]
    calls = [(True,), (False,)] if params == ["late"] else [()] if not params else None
    if calls is None:
        print(f"  not called (needs {params}): {name}")
        continue
    for args in calls:
        try:
            fn(*args)
            passed += 1
            print(f"  passes: {name}{list(args) or ''}")
        except AssertionError as exc:
            failed += 1
            print(f"  FAILS : {name}{list(args) or ''}: {str(exc)[:90]}")
print(f"{cls.__name__}: {passed} pass, {failed} fail")
