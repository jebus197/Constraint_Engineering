# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 07617e08546749b1a77bf53001d9bf3fafde680a8a08aafc7e1969a6f6e35716
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls test functions 1 by 1, without pytest: `by_hand.py <test file> <part of a name> ...`. Fixtures it knows: tmp_path, monkeypatch, capsys, and
those of the file itself. Prints what passed and what failed."""
import collections, contextlib, importlib.util, inspect, io, itertools, os, pathlib, sys, tempfile, traceback, types
ROOT = pathlib.Path(os.environ.get("HAND_ROOT") or pathlib.Path(__file__).resolve().parents[4])     # another tree, to test the code as it was
sys.path[:0] = [str(ROOT), str(ROOT / "bench"), str(ROOT / "bench/tests")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow_joint")
import pytest
from _pytest.monkeypatch import MonkeyPatch

path, wanted = pathlib.Path(sys.argv[1]), sys.argv[2:]
spec = importlib.util.spec_from_file_location(path.stem.replace("-", "_"), path)
mod = importlib.util.module_from_spec(spec); sys.modules[spec.name] = mod; spec.loader.exec_module(mod)
raw = lambda f: getattr(f, "__wrapped__", None) or getattr(getattr(f, "__pytest_wrapped__", None), "obj", None) or getattr(f, "_get_wrapped_function", lambda: None)()
is_fixture = lambda f: type(f).__name__ == "FixtureFunctionDefinition" or hasattr(f, "_pytestfixturefunction")
shared = {}

class Capsys:
    def __init__(self): self.o, self.e = io.StringIO(), io.StringIO()
    def readouterr(self):
        r = collections.namedtuple('Said', 'out err')(self.o.getvalue(), self.e.getvalue())
        for b in (self.o, self.e): b.seek(0); b.truncate()
        return r

class Factory:
    def mktemp(self, name): return pathlib.Path(tempfile.mkdtemp(prefix=name, dir="/tmp")).resolve()

def give(name, own, holder):
    if name in own: return own[name]
    if name == "tmp_path": own[name] = pathlib.Path(tempfile.mkdtemp(prefix="cc2_hand_", dir="/tmp")).resolve()
    elif name == "monkeypatch": own[name] = MonkeyPatch(); own["_undo"].append(own[name].undo)
    elif name == "tmp_path_factory": own[name] = Factory()
    elif name == "capsys":
        own[name] = c = Capsys(); a, b = contextlib.redirect_stdout(c.o), contextlib.redirect_stderr(c.e); a.__enter__(); b.__enter__()
        own["_undo"] += [lambda: b.__exit__(None, None, None), lambda: a.__exit__(None, None, None)]
    else:
        f = getattr(holder, name, None) if holder is not None and hasattr(type(holder), name) else getattr(mod, name, None)
        if f is None or not is_fixture(f): raise LookupError(f"no fixture {name}")
        if name in shared: return shared[name]
        fn = raw(f); args = [give(p, own, holder) for p in inspect.signature(fn).parameters if p != "self"]
        v = fn(*([holder] if "self" in inspect.signature(fn).parameters else []), *args)
        if inspect.isgenerator(v): g = v; v = next(g); own["_undo"].append(lambda: next(g, None))
        if "module" in str(getattr(f, "_fixture_function_marker", "")): shared[name] = v
        own[name] = v
    return own[name]

def cases(fn):
    marks = [m for m in getattr(fn, "pytestmark", []) if m.name == "parametrize"]
    sets = []
    for m in marks:
        names = [n.strip() for n in m.args[0].split(",")] if isinstance(m.args[0], str) else list(m.args[0])
        sets.append([dict(zip(names, (getattr(v, "values", v) if len(names) > 1 or hasattr(v, "values") else [v]))) for v in m.args[1]])
    return [dict(kv for d in combo for kv in d.items()) for combo in itertools.product(*sets)] if sets else [{}]

funcs = [(None, n, f) for n, f in vars(mod).items() if n.startswith("test") and callable(f)]
for cn, c in vars(mod).items():
    if cn.startswith("Test") and inspect.isclass(c): funcs += [(c, n, f) for n, f in inspect.getmembers(c, callable) if n.startswith("test")]
good, bad = 0, []
for c, n, f in funcs:
    label = f"{c.__name__ + '.' if c else ''}{n}"
    if wanted and not any(w in label for w in wanted): continue
    for case in cases(f):
        own = {"_undo": []}
        try:
            holder = c() if c else None
            args = {p: case[p] if p in case else give(p, own, holder) for p in inspect.signature(f).parameters if p != "self"}
            (getattr(holder, n) if c else f)(**args); good += 1; out = None
        except pytest.skip.Exception: out = None
        except BaseException as e: out = f"{label} {str(case)[:80]}: {type(e).__name__}: {str(e)[:700]}\n" + "".join(traceback.format_tb(e.__traceback__)[-1:])
        for u in reversed(own["_undo"]):
            with contextlib.suppress(Exception): u()
        if out: bad.append(out)
print(f"{path.name}: passed {good}, failed {len(bad)}")
for b in bad: print("  FAILED", b)
