# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d085426c1b3609ecad83750c5a7e856412e39e0a2d5f815bf64557948c0ba303
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""G for repair (3): a later change lets `pre_decompose_models` (the instruction that sends 1 reviewer
in parts) be honoured before `ask_whole`. Is it caught? By the test as delivered, and by the copy named
in argv[1]. In memory; no file of the tree is changed; launcher_core is cut, not imported."""
import ast, importlib.util, inspect, os, pathlib, sys, tempfile, types, typing

SCRATCH = pathlib.Path(tempfile.mkdtemp(prefix="D_exp52_p_"))
os.environ["CDSFL_SHADOW_LOG_DIR"] = str(SCRATCH / "shadow")
REPO = pathlib.Path(__file__).resolve().parents[4]
for p in (str(REPO / "bench"), str(REPO)):
    sys.path.insert(0, p)
import pytest
import bench
src = (REPO / "bench" / "launcher_core.py").read_text(encoding="utf-8")
cut = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "build_runner_config_from_dict")
stub = types.ModuleType("bench.launcher_core"); stub.__dict__["Any"] = typing.Any
exec(compile(ast.Module(body=[cut], type_ignores=[]), "cut", "exec"), stub.__dict__)
sys.modules["bench.launcher_core"] = stub; bench.launcher_core = stub
from bench import reference_runner_v3 as rr


def cases(path):
    spec = importlib.util.spec_from_file_location("t52_" + str(abs(hash(str(path)))), path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    t, failed = mod.TestEveryCellAsksInTheSameWay(), []
    for whole in (True, False):
        for first in (True, False):
            with pytest.MonkeyPatch.context() as mp:
                try:
                    t.test_nobody_is_asked_in_parts_then(whole, first, mp, pathlib.Path(tempfile.mkdtemp(dir=SCRATCH)))
                except AssertionError:
                    failed.append(f"whole={whole},first_route_answers={first}")
    return failed


delivered, repaired = REPO / "bench/tests/test_exp52_factor_switches.py", pathlib.Path(sys.argv[1])
real = rr.should_decompose_v2
print("no break: delivered test fails in", cases(delivered), "| repaired copy fails in", cases(repaired))
text = inspect.getsource(real)
old = '    if _ASK_WHOLE["enabled"]:\n        return False\n'
new = ('    if model_label in getattr(mgr.config, "pre_decompose_models", ()):\n        return True\n' + old)
assert text.count(old) == 1
ns = {}; exec(compile(text.replace(old, new), "broken on purpose", "exec"), rr.__dict__, ns)
rr.should_decompose_v2 = ns["should_decompose_v2"]
a, b = cases(delivered), cases(repaired)
rr.should_decompose_v2 = real
print("break (a named reviewer goes in parts although ask_whole is on): delivered test fails in", a, "| repaired copy fails in", b)
if not a:
    print("FALSIFIED: the delivered test does not catch it")
assert b, "the repaired copy must catch it"
