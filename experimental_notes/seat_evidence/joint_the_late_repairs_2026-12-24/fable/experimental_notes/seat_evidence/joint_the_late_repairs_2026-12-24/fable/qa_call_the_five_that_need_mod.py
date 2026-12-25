# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: de4a0ff7541c13553ee54f92d047f1d87ce1d5bc71bb69aba9e98900a212aa23
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The 5 tests of TestTheMeasurementIsReDerivedNotRemembered need the class fixture `mod`, which the
caller without pytest does not supply. Called here with that fixture made by the class's own method."""
import importlib.util, inspect, pathlib, sys, traceback
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT), str(ROOT / "bench"), str(ROOT / "bench" / "tests")]
import os; os.chdir(ROOT)
from _pytest.monkeypatch import MonkeyPatch
p = ROOT / "bench/tests/test_field_envelope_2026-10-04.py"
spec = importlib.util.spec_from_file_location(p.stem, p); m = importlib.util.module_from_spec(spec)
sys.modules[p.stem] = m; spec.loader.exec_module(m)
import runner_core
cls = m.TestTheMeasurementIsReDerivedNotRemembered
self = cls()
fx = cls.__dict__["mod"]
make = getattr(fx, "_get_wrapped_function", None)
make = make() if make else fx.__wrapped__
mod = make(self)
if inspect.isgenerator(mod):
    mod = next(mod)
n = {"PASS": 0, "FAIL": 0}
for name, fn in vars(cls).items():
    if not name.startswith("test"):
        continue
    kw = {"mod": mod}
    if "monkeypatch" in inspect.signature(fn).parameters:
        kw["monkeypatch"] = MonkeyPatch()
    try:
        fn(self, **kw); n["PASS"] += 1; print("PASS", name)
    except Exception:
        n["FAIL"] += 1; print("FAIL", name); traceback.print_exc(limit=2)
    finally:
        if "monkeypatch" in kw:
            kw["monkeypatch"].undo()
print(n, "| reader:", runner_core.__file__)
