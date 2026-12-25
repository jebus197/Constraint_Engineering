# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f85c36fab95c8e4ab82baf3ac621599545f2843e185002f7d9cad502a58980d1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5aa4251841f737482234aaa3d17bc3ebcf3c3c6976357acc7482e4f4dd2eb26a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Call a test module's functions directly, WITHOUT a pytest session.

The brief forbids running pytest. This imports the module and calls each test
function or method itself, supplying only `tmp_path` and `monkeypatch` (pytest's own
MonkeyPatch class, used as a plain object) and expanding `parametrize` marks.
Anything needing another fixture is reported UNRUN, never counted as a pass.

    python3 -B <this file> <test file> [<name substring> ...] [!<name substring to leave out> ...]
"""
import importlib.util, inspect, itertools, sys, tempfile, traceback
from pathlib import Path

REPO = Path.cwd()
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(REPO / "bench" / "tests")]
from _pytest.monkeypatch import MonkeyPatch  # noqa: E402
import pytest  # noqa: E402

path = Path(sys.argv[1]); only = [a for a in sys.argv[2:] if not a.startswith("!")]
leave_out = [a[1:] for a in sys.argv[2:] if a.startswith("!")]   # like pytest's --deselect
spec = importlib.util.spec_from_file_location(path.stem, path)
mod = importlib.util.module_from_spec(spec); sys.modules[path.stem] = mod
spec.loader.exec_module(mod)


def cases(fn):
    marks = [m for m in getattr(fn, "pytestmark", []) if m.name == "parametrize"]
    if not marks:
        yield {}
        return
    grids = []
    for m in marks:
        names = m.args[0]; names = [n.strip() for n in names.split(",")] if isinstance(names, str) else list(names)
        rows = []
        for v in m.args[1]:
            v = v.values if hasattr(v, "values") and hasattr(v, "marks") else v
            v = v if len(names) > 1 else (v,)
            rows.append(dict(zip(names, v)))
        grids.append(rows)
    for combo in itertools.product(*grids):
        d = {}
        for part in combo:
            d.update(part)
        yield d


class _Factory:
    def mktemp(self, name, numbered=True):
        return Path(tempfile.mkdtemp(prefix=f"cc2_{name}_"))


_CACHE = {}
def resolve(name, mp, seen=()):
    """A module-level fixture, by calling the function it wraps (its params resolved the
    same way). Generator fixtures yield once and are left open. None when it cannot."""
    if name == "tmp_path":
        return Path(tempfile.mkdtemp(prefix="cc2_call_"))
    if name == "tmp_path_factory":
        return _Factory()
    if name == "monkeypatch":
        return mp
    if name in _CACHE:
        return _CACHE[name]
    fx = getattr(mod, name, None)
    if fx is None or name in seen:
        return None
    get = getattr(fx, "_get_wrapped_function", None)
    fn = get() if get else getattr(fx, "__wrapped__", None)
    if fn is None:
        return None
    kw = {}
    for p in inspect.signature(fn).parameters:
        v = resolve(p, mp, seen + (name,))
        if v is None:
            return None
        kw[p] = v
    out = fn(**kw)
    if inspect.isgenerator(out):
        out = next(out)
    _CACHE[name] = out
    return out


tally = {"PASS": 0, "FAIL": 0, "SKIP": 0, "UNRUN": 0}
items = []
for name, obj in vars(mod).items():
    if name.startswith("test") and inspect.isfunction(obj):
        items.append((name, None, obj))
    elif name.startswith("Test") and inspect.isclass(obj):
        for mname, m in vars(obj).items():
            if mname.startswith("test") and inspect.isfunction(m):
                items.append((f"{name}.{mname}", obj, m))
for label, cls, fn in items:
    if only and not any(o in label for o in only):
        continue
    if any(o in label for o in leave_out):
        continue
    for params in cases(fn):
        want = [p for p in inspect.signature(fn).parameters if p != "self"]
        mp = MonkeyPatch()
        kw = {}
        missing = []
        for p in want:
            if p in params:
                kw[p] = params[p]
            else:
                v = resolve(p, mp)
                if v is None:
                    missing.append(p)
                else:
                    kw[p] = v
        tag = f"{label}{params if params else ''}"
        if missing:
            tally["UNRUN"] += 1
            print(f"UNRUN {tag}  needs fixture(s) {missing}")
            continue
        try:
            (fn(cls(), **kw) if cls else fn(**kw))
            tally["PASS"] += 1
        except pytest.skip.Exception as e:
            tally["SKIP"] += 1
            print(f"SKIP  {tag}  {str(e)[:120]}")
        except BaseException as e:  # noqa: BLE001
            tally["FAIL"] += 1
            print(f"FAIL  {tag}  {type(e).__name__}: {str(e)[:300]}")
            traceback.print_exc(limit=3)
        finally:
            mp.undo()
print(path.name, tally)
