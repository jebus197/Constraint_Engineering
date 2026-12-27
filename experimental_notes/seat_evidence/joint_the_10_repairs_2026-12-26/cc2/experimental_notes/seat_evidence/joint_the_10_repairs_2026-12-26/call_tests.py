# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 06d9f5fed447ddf580236647143025473ac4c52e2acbd2c9563259154dd94f5e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Call test functions of 1 test module by hand (no pytest): `call_tests.py <module path> [name ...]`.

Methods of classes are called on a fresh instance; parametrised ones are called once per value of
their parametrize mark; a test that needs a fixture other than tmp_path or monkeypatch is reported
NOT CALLED. Prints PASS/FAIL per function and a total."""
import importlib.util, inspect, os, sys, pathlib, tempfile, traceback
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow")
path = pathlib.Path(sys.argv[1]).resolve()
REPO = path.parents[2]
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(path.parent)]
spec = importlib.util.spec_from_file_location(path.stem.replace("-", "_"), path)
mod = importlib.util.module_from_spec(spec); sys.modules[spec.name] = mod; spec.loader.exec_module(mod)
want = set(sys.argv[2:])
import pytest
_print = print
def print(*a, **k):
    k.setdefault("file", sys.__stdout__)
    _print(*a, **k, flush=True)
res = {"PASS": 0, "FAIL": 0, "NOT CALLED": 0}
def calls(fn):
    marks = getattr(fn, "pytestmark", [])
    params = [m for m in marks if m.name == "parametrize"]
    if params:
        names, values = params[0].args[0], params[0].args[1]
        names = [n.strip() for n in names.split(",")] if isinstance(names, str) else list(names)
        for v in values:
            v = v.values if hasattr(v, "values") else v
            yield dict(zip(names, v if len(names) > 1 else [v]))
    else:
        yield {}
class MP:
    def __init__(self): self.undo = []
    def setattr(self, target, name, value=None, raising=True):
        if isinstance(target, str):
            mod_name, attr = target.rsplit(".", 1); value = name; target = importlib.import_module(mod_name); name = attr
        self.undo.append((target, name, getattr(target, name, None))); setattr(target, name, value)
    def setenv(self, k, v): self.undo.append((os.environ, k, os.environ.get(k))); os.environ[k] = v
    def delenv(self, k, raising=True): self.undo.append((os.environ, k, os.environ.get(k))); os.environ.pop(k, None)
    def done(self):
        for t, n, v in reversed(self.undo):
            if t is os.environ:
                os.environ.pop(n, None) if v is None else os.environ.__setitem__(n, v)
            else:
                setattr(t, n, v)
import io, contextlib, types
import collections
CaptureResult = collections.namedtuple('CaptureResult', 'out err')
class Capsys:
    """Stand-in for pytest's capsys: what was written to stdout/stderr since the last read."""
    def __init__(self):
        self.out, self.err = io.StringIO(), io.StringIO()
        self._o, self._e = sys.stdout, sys.stderr
        sys.stdout, sys.stderr = self.out, self.err
    def readouterr(self):
        o, e = self.out.getvalue(), self.err.getvalue()
        self.out.seek(0); self.out.truncate(); self.err.seek(0); self.err.truncate()
        return CaptureResult(o, e)
    def done(self):
        sys.stdout, sys.stderr = self._o, self._e
items = []
for name, obj in vars(mod).items():
    if name.startswith("test") and callable(obj) and not inspect.isclass(obj):
        items.append((name, None, obj))
    elif inspect.isclass(obj) and name.startswith("Test"):
        for m, f in vars(obj).items():
            if m.startswith("test") and callable(f):
                items.append((f"{name}.{m}", obj, f))
for label, cls, fn in items:
    if want and not any(w in label for w in want):
        continue
    for kw in calls(fn):
        sig = [p for p in inspect.signature(fn).parameters if p != "self" and p not in kw]
        extra, mp = {}, MP()
        try:
            for p in sig:
                if p == "tmp_path": extra[p] = pathlib.Path(tempfile.mkdtemp(prefix="cc2_"))
                elif p == "monkeypatch": extra[p] = mp
                elif p == "capsys": extra[p] = Capsys()
                else: raise LookupError(p)
        except LookupError as e:
            print(f"NOT CALLED  {label} (fixture {e})"); res["NOT CALLED"] += 1; continue
        try:
            (fn(cls(), **kw, **extra) if cls else fn(**kw, **extra))
            print(f"PASS  {label} {kw or ''}"); res["PASS"] += 1
        except pytest.skip.Exception as e:
            print(f"NOT CALLED  {label} (skip: {e})"); res["NOT CALLED"] += 1
        except Exception as e:
            print(f"FAIL  {label} {kw or ''}: {type(e).__name__}: {str(e)[:300]}"); res["FAIL"] += 1
        finally:
            mp.done()
            if "capsys" in extra:
                extra["capsys"].done()
print(res)
