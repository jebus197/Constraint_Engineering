# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f68506985639d17d9edd2b0b44e23319c474d08d6307168be78a4ee9c0687f0f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Fork Q1, seat `fable`. Calls the fixture-free tests of
bench/tests/test_the_hierarchical_mode_has_an_effect_path_2026-10-29.py by hand (no pytest is started).

    python3 fork_Q1_call_tests.py                      the runner as delivered
    python3 fork_Q1_call_tests.py --source PATH        another source text, run AS IF it stood at the runner's path
    python3 fork_Q1_call_tests.py --break read         the delivered runner with both READ texts emptied
    python3 fork_Q1_call_tests.py --break extended     the delivered runner with the EXTEND list emptied
    python3 fork_Q1_call_tests.py --break over         the delivered runner with the list by place emptied
A broken or other source is compiled under the real file name and put into sys.modules before the test
module is imported, so the tests call it and nothing on disk is changed.
"""
import importlib.util
import inspect
import os
import pathlib
import sys
import tempfile
import types

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "bench"))
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
REAL = ROOT / "bench" / "reference_runner_v3.py"
BREAKS = {
    "read": ('    telem.update(gamma_all_settled=round(g_all, 4), gamma_crit_settled=round(g_crit, 4), cum_critical=cum_crit, zero_crit_ok=zero_crit_ok,',
             '    _read = ""\n    telem.update(gamma_all_settled=round(g_all, 4), gamma_crit_settled=round(g_crit, 4), cum_critical=cum_crit, zero_crit_ok=zero_crit_ok,'),
    "extended": ("    _extended = [] if not zero_crit_ok else sorted(", "    _extended = [] if True else sorted("),
    "over": ("    _over = [] if quiet_series is None or not zero_crit_ok else sorted(", "    _over = [] if True else sorted("),
}
args = sys.argv[1:]
source, label = None, "the runner as delivered"
if args[:1] == ["--source"]:
    source, label = pathlib.Path(args[1]).read_text(encoding="utf-8"), f"source {args[1]}"
elif args[:1] == ["--break"]:
    old, new = BREAKS[args[1]]
    source = REAL.read_text(encoding="utf-8")
    assert source.count(old) == 1, f"the text to break occurs {source.count(old)} time(s)"
    source, label = source.replace(old, new), f"the delivered runner, broken: {args[1]}"
if source is not None:
    import bench                                                            # noqa: E402
    mod = types.ModuleType("bench.reference_runner_v3")
    mod.__file__, mod.__package__ = str(REAL), "bench"
    sys.modules["bench.reference_runner_v3"] = mod
    exec(compile(source, str(REAL), "exec"), mod.__dict__)
    bench.reference_runner_v3 = mod
import bench.reference_runner_v3 as R                                       # noqa: E402
R._log = lambda *a, **k: None
TEST_FILE = "test_the_hierarchical_mode_has_an_effect_path_2026-10-29.py"
if "--file" in args:                                                         # any other test file of bench/tests
    TEST_FILE = args[args.index("--file") + 1]
spec = importlib.util.spec_from_file_location("t_hier", ROOT / "bench/tests" / TEST_FILE)
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
passed, failed, needs_fixture = 0, [], 0
calls = [("", name, fn, ()) for name, fn in inspect.getmembers(T, inspect.isfunction)
         if name.startswith("test_") and fn.__module__ == "t_hier"]
for cname, cls in inspect.getmembers(T, inspect.isclass):
    if cname.startswith("Test") and cls.__module__ == "t_hier":
        calls += [(cname + ".", name, fn, (cls,)) for name, fn in inspect.getmembers(cls, inspect.isfunction)
                  if name.startswith("test_")]


def cases(fn):
    """The argument sets of 1 `parametrize` mark, by hand; None where that cannot be done here."""
    marks = [m for m in getattr(fn, "pytestmark", []) if m.name == "parametrize"]
    if not marks:
        return [{}]
    if len(marks) > 1:
        return None
    names, values = marks[0].args[0], marks[0].args[1]
    names = [x.strip() for x in names.split(",")] if isinstance(names, str) else list(names)
    out = []
    for v in values:
        v = getattr(v, "values", v)
        out.append({names[0]: v[0] if hasattr(v, "_fields") or (isinstance(v, tuple) and v is not None and names[1:] == [] and False) else v}
                   if len(names) == 1 else dict(zip(names, v)))
    return out


for prefix, name, fn, owner in calls:
    wanted = list(inspect.signature(fn).parameters)[len(owner):]
    sets = cases(fn)
    if sets is None or any(w != "R" and w not in sets[0] for w in wanted):
        needs_fixture += 1                                                  # another fixture: not called here
        continue
    for kw in sets:
        if "R" in wanted:
            kw = dict(kw, R=R)                                              # the module fixture of these files IS the runner
        try:
            fn(*(o() for o in owner), **kw)
            passed += 1
        except Exception as exc:                                            # noqa: BLE001
            failed.append(f"{prefix}{name}{kw if len(sets) > 1 else ''}: {type(exc).__name__}: {str(exc)[:160]}"[:300])
print(f"{TEST_FILE} | {label}: {passed} passed, {len(failed)} failed, {needs_fixture} not called (another fixture)")
for f in failed:
    print("  FAILED", f)
