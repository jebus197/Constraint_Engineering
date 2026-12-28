# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 04bb207e3310f872f69c934b07c235ae8a885d92f88b41d5d788555eee7aa47e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D(b) and G for repair (3): the failure of a whole question, and 4 deliberate breaks.

Nothing is started: `dispatch_to_model` and `_multiturn_fallback` are stand-ins. `bench/launcher_core.py`
is NOT imported (it loads the keys); the 1 function the test file needs is cut out of its text.
Every break is made in memory or on a copy under a scratch folder; no file of the tree is changed.
"""
import ast, importlib.util, inspect, json, os, pathlib, shutil, sys, tempfile, types, typing

SCRATCH = pathlib.Path(tempfile.mkdtemp(prefix="D_exp52_"))
os.environ["CDSFL_SHADOW_LOG_DIR"] = str(SCRATCH / "shadow")
REPO = pathlib.Path(__file__).resolve().parents[4]
for p in (str(REPO / "bench"), str(REPO)):
    if p not in sys.path:
        sys.path.insert(0, p)

import pytest                                                    # only for MonkeyPatch; no test run
import bench                                                     # the package, not the launcher
src = (REPO / "bench" / "launcher_core.py").read_text(encoding="utf-8")
cut = next(n for n in ast.parse(src).body
           if isinstance(n, ast.FunctionDef) and n.name == "build_runner_config_from_dict")
stub = types.ModuleType("bench.launcher_core")
stub.__dict__.update({"Any": typing.Any})
exec(compile(ast.Module(body=[cut], type_ignores=[]), "launcher_core.py (1 function cut out)", "exec"),
     stub.__dict__)
sys.modules["bench.launcher_core"] = stub
bench.launcher_core = stub

from bench import reference_runner_v3 as rr                      # 1 import
spec = importlib.util.spec_from_file_location("t52", REPO / "bench/tests/test_exp52_factor_switches.py")
t52 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t52)
T = t52.TestEveryCellAsksInTheSameWay()


def in_parts_tests():
    """The 4 cases of test_nobody_is_asked_in_parts_then; the names of those that fail."""
    failed = []
    for whole in (True, False):
        for first in (True, False):
            tmp = pathlib.Path(tempfile.mkdtemp(dir=SCRATCH))
            with pytest.MonkeyPatch.context() as mp:
                try:
                    T.test_nobody_is_asked_in_parts_then(whole, first, mp, tmp)
                except AssertionError:
                    failed.append(f"whole={whole},first_route_answers={first}")
    return failed


def files_test(paths):
    failed = []
    for path in paths:
        try:
            T.test_all_5_files_ask_whole_on_both_ways_in(path)
        except AssertionError:
            failed.append(path.name)
    return failed


print("0. as delivered: in-parts cases failing:", in_parts_tests(), "| files failing:", files_test(T.FILES))

# ── D(b): both routes of a reviewer fail while ask_whole is on ───────────────────────────────
calls, parts = [], []


def down(mc, prompt, system, **_):
    calls.append((mc.model_id, len(prompt)))
    raise TimeoutError("no answer in 900 s")


with pytest.MonkeyPatch.context() as mp:
    mp.setattr(rr, "dispatch_to_model", down)
    mp.setattr(rr, "_multiturn_fallback", lambda mc, *a, **k: parts.append(mc.label) or ("in parts", 0.1))
    mp.setitem(rr._ASK_WHOLE, "enabled", True)
    rr._persistent_empty_flags.clear()
    for label, second in (("CC2", ("b", "second")), ("DeepSeek", (None, None))):
        who = rr.ModelConfig(label=label, model_id="first", api="a", role="participant",
                             system_prompt_path="", secondary_api=second[0], secondary_model_id=second[1])
        nobody = types.SimpleNamespace(config=types.SimpleNamespace(pre_decompose_models=set()))
        out = rr._dispatch_single_model(who, nobody, "Q" * 200_000, "", "", 4, "cdsfl", "cs_software",
                                        pathlib.Path(tempfile.mkdtemp(dir=SCRATCH)))
        print(f"1. {label}: returned findings={out[0]!r}, text={out[1][:60]!r}")
    print("   routes asked (model_id, characters):", calls, "| asked in parts:", parts)
    print("   persistent_empty_flags:", json.dumps(rr._persistent_empty_flags)[:400])
    saved = sorted(p.name for p in SCRATCH.rglob("*") if p.is_file() and "r4" in p.name)
    print("   files saved for round 4 of the failed reviewer:", saved)

# ── G: deliberate breaks, in memory ───────────────────────────────────────────────────────────
real_v2, real_inner = rr.should_decompose_v2, rr._dispatch_single_model_inner


def redefine(fn, old, new):
    text = inspect.getsource(fn)
    assert text.count(old) == 1, (fn.__name__, text.count(old))
    ns = {}
    exec(compile(text.replace(old, new), f"{fn.__name__} (broken on purpose)", "exec"), rr.__dict__, ns)
    return ns[fn.__name__]


rr.should_decompose_v2 = redefine(real_v2, '    if _ASK_WHOLE["enabled"]:\n        return False\n', "")
print("2. break: the setting has no effect -> caught by:", in_parts_tests())
rr.should_decompose_v2 = real_v2

rr._dispatch_single_model_inner = redefine(
    real_inner, 'fallback = None if _ASK_WHOLE["enabled"] else _multiturn_fallback(',
    "fallback = _multiturn_fallback(")
print("3. break: a failed whole question goes on in parts -> caught by:", in_parts_tests())
rr._dispatch_single_model_inner = real_inner

# a later change: the 2nd route is asked a shortened question when the 1st failed
rr._dispatch_single_model_inner = redefine(
    real_inner, "secondary_mc, prompt, model_cdsfl,", "secondary_mc, prompt[:80_000], model_cdsfl,")
print("4. break: the 2nd route gets the question cut to 80,000 -> caught by:", in_parts_tests())
rr._dispatch_single_model_inner = real_inner

# a later change: the mirror is read under another key, so the setting of the file never arrives
copy = SCRATCH / "cells"
shutil.copytree(REPO / "bench" / "exp52_configs", copy)
c = copy / "52_factorial_cell_C.json"
c.write_text(c.read_text(encoding="utf-8").replace('  "ask_whole": true,\n', '  "ask_whole": false,\n'),
             encoding="utf-8")
print("5. break on a copy: cell C says false -> caught by:", files_test([copy / f.name for f in T.FILES]))
c.write_text(c.read_text(encoding="utf-8").replace('  "ask_whole": false,\n', '  "ask_whole": "false",\n'),
             encoding="utf-8")
print("6. break on a copy: cell C says the text \"false\" (bool() of it is True) -> caught by:",
      files_test([copy / f.name for f in T.FILES]),
      "| the runner would read it as", bool(getattr(rr.RunnerConfig.from_dict(json.loads(c.read_text())), "ask_whole")))

# the wiring from the settings to the mirror: does this test file reach run_experiment at all?
body = (REPO / "bench/tests/test_exp52_factor_switches.py").read_text(encoding="utf-8")
print("7. calls of run_experiment in test_exp52_factor_switches.py:", body.count("run_experiment("),
      "| places that set the mirror from the settings in the runner:",
      inspect.getsource(rr).count('_ASK_WHOLE["enabled"] = '))
print("as delivered again:", in_parts_tests(), files_test(T.FILES))
