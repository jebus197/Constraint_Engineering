# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 606c139cd5711c7a5a6798e387a52386af7fda95e19fd63e956fe399b6806257
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls directly (no pytest) every test function of the files that read
bench/tools/cy_actuator_2026-11-03.py and need only simple fixtures, to see that the repair
to its DONE row turned none of them red.  Fixtures given by hand: A / act / actuator (the
module), real_output, tmp_path, monkeypatch.  A test wanting anything else is listed as
NOT CALLED, never as passed."""
import importlib.util, inspect, pathlib, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[4]
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m
class Patch:
    def __init__(self): self.undo = []
    def setattr(self, obj, name, value, raising=True):
        self.undo.append((obj, name, getattr(obj, name, None))); setattr(obj, name, value)
    def setenv(self, k, v):
        import os; self.undo.append((os.environ, k, os.environ.get(k))); os.environ[k] = v
    def back(self):
        import os
        for obj, name, old in reversed(self.undo):
            if obj is os.environ:
                (os.environ.pop(name, None) if old is None else os.environ.__setitem__(name, old))
            else:
                setattr(obj, name, old)
FILES = ["bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py",
         "bench/tests/test_the_event_channel_reaches_the_actuator_2026-11-04.py",
         "bench/tests/test_b20s_status_instrument_measures_2026-11-04.py"]
total = {"PASSED": 0, "FAILED": 0, "NOT CALLED": 0}
for n, rel in enumerate(FILES):
    T = load(REPO / rel, f"called_{n}")
    given = {}
    def fixture(name):
        if name in given: return given[name]
        fn = getattr(T, name, None)
        raw = getattr(fn, "__wrapped__", None) or getattr(getattr(fn, "__pytest_wrapped__", None), "obj", None)
        if raw is None and hasattr(fn, "_get_wrapped_function"): raw = fn._get_wrapped_function()
        if raw is None: raise LookupError(name)
        given[name] = raw(*[fixture(p) for p in inspect.signature(raw).parameters]); return given[name]
    tests = [(None, f) for k, f in vars(T).items() if k.startswith("test_") and callable(f)]
    for k, c in vars(T).items():
        if k.startswith("Test") and inspect.isclass(c):
            tests += [(c, getattr(c, m)) for m in sorted(vars(c)) if m.startswith("test_")]
    for cls, fn in tests:
        params = [p for p in inspect.signature(fn).parameters if p != "self"]
        if getattr(fn, "pytestmark", None) and any(m.name == "parametrize" for m in fn.pytestmark):
            total["NOT CALLED"] += 1; print("NOT CALLED", fn.__name__, "(parametrised)"); continue
        patch = Patch(); args = []
        try:
            for p in params:
                args.append(pathlib.Path(tempfile.mkdtemp(prefix="qh_t_")) if p == "tmp_path"
                            else patch if p == "monkeypatch" else fixture(p))
        except LookupError as exc:
            total["NOT CALLED"] += 1; print("NOT CALLED", fn.__name__, f"(wants {exc})"); continue
        try:
            fn(*(([cls()] if cls else []) + args)); total["PASSED"] += 1
        except BaseException as exc:                       # a skip raises too: it is named
            kind = "NOT CALLED" if type(exc).__name__ in ("Skipped", "XFailed") else "FAILED"
            total[kind] += 1; print(kind, rel.split("/")[-1][:40], fn.__name__, "--", type(exc).__name__, str(exc)[:200].replace("\n", " "))
        finally:
            patch.back()
print(total)
