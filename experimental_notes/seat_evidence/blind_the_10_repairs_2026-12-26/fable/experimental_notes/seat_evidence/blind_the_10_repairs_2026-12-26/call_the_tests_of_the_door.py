# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8716989dca8448a689df583d5278527835427cbcc8d49d83a3a8f54abfbc3d6b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls, without pytest, the 2 test classes on what may close a finding, with the module's own
`rr3` fixture. Run: CDSFL_SHADOW_LOG_DIR=/tmp/fable_shadow python3 <this file>"""
import importlib.util, inspect, os, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_shadow")
spec = importlib.util.spec_from_file_location(
    "t_door", ROOT / "bench/tests/test_a_models_word_does_not_close_a_finding_2026-11-03.py")
T = importlib.util.module_from_spec(spec); sys.modules["t_door"] = T; spec.loader.exec_module(T)
fx = T.rr3
rr3 = (getattr(fx, "__wrapped__", None) or getattr(fx, "_fixture_function", None)
       or fx.__pytest_wrapped__.obj)()
ok = bad = 0
for cls in (T.TestTheModelsWordAloneDoesNotClose, T.TestExecutionBackedClosuresStillHappen):
    for name in [n for n in vars(cls) if n.startswith("test_")]:
        fn = getattr(cls, name)
        if list(inspect.signature(fn).parameters) != ["self", "rr3"]:
            print(f"not called (other fixtures): {name}"); continue
        try:
            fn(cls(), rr3); ok += 1; print(f"passed  {cls.__name__}.{name}")
        except BaseException as exc:                                  # noqa: BLE001
            bad += 1; print(f"FAILED  {cls.__name__}.{name}: {type(exc).__name__}: {str(exc)[:240]}")
print(f"{ok} passed, {bad} failed")
