# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f630f4f54a37a07a7faced243bcbe14cb7f8e2a00ba6a9af04682a95096bbe24
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Q4, seat cc2: call every test of the 1st-commit version of
bench/tests/test_the_quiet_run_is_seven_where_it_can_be_2026-10-17.py by hand (no pytest), against the
1st-commit runner (runner_waiting.patch reverse-applied), in the scratch tree given as argv[1]."""
import importlib.util, inspect, os, pathlib, sys, tempfile
Q = pathlib.Path(sys.argv[1])
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="cc2_shadow_"))
sys.path[:0] = [str(Q), str(Q / "bench")]
T = Q / "bench/tests/test_the_quiet_run_is_seven_where_it_can_be_2026-10-17.py"
spec = importlib.util.spec_from_file_location("stop_rule_first", T)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

_MISSING = object()

class MP:
    def __init__(self): self.undo_ = []
    def setenv(self, k, v): self.undo_.append(("env", k, os.environ.get(k))); os.environ[k] = v
    def delenv(self, k, raising=True): self.undo_.append(("env", k, os.environ.get(k))); os.environ.pop(k, None)
    def setattr(self, obj, name, value=None, raising=True):
        if isinstance(obj, str):
            modname, attr = obj.rsplit(".", 1); value = name; obj = importlib.import_module(modname); name = attr
        self.undo_.append(("attr", obj, name, getattr(obj, name, None))); setattr(obj, name, value)
    def setitem(self, d, k, v): self.undo_.append(("item", d, k, d.get(k, _MISSING))); d[k] = v
    def chdir(self, p): self.undo_.append(("cwd", os.getcwd())); os.chdir(p)
    def undo(self):
        for u in reversed(self.undo_):
            if u[0] == "env":
                os.environ.pop(u[1], None) if u[2] is None else os.environ.__setitem__(u[1], u[2])
            elif u[0] == "attr": setattr(u[1], u[2], u[3])
            elif u[0] == "item":
                u[1].pop(u[2], None) if u[3] is _MISSING else u[1].__setitem__(u[2], u[3])
            else: os.chdir(u[1])

runner = inspect.unwrap(mod.runner)()
import bench.reference_runner_v3 as RR
print("runner under test:", RR.__file__)
ok = bad = 0
for name, fn in inspect.getmembers(mod, inspect.isfunction):
    if not name.startswith("test_"):
        continue
    params = inspect.signature(fn).parameters
    mp = MP(); kw = {}
    if "runner" in params: kw["runner"] = runner
    if "tmp_path" in params: kw["tmp_path"] = pathlib.Path(tempfile.mkdtemp(prefix="cc2_t_"))
    if "monkeypatch" in params: kw["monkeypatch"] = mp
    try:
        fn(**kw); ok += 1; print("  ok  ", name)
    except Exception as e:
        bad += 1; print("  FAIL", name, type(e).__name__, str(e)[:200])
    finally:
        mp.undo()
print(f"{ok} passed, {bad} failed")
