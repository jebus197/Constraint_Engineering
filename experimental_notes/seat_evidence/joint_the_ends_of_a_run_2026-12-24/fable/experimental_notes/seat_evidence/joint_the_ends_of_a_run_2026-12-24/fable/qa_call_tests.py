# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5ca36e46e518c129cbe402d3ec4de87efb3fe5760bea90e2caf1aa7f615b2524
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 2459c205b71e1bb30f1fab543e1a13bd4526c9120329ac7b2f7b6a4aa46a35da
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls test functions directly, without pytest's runner (this round forbids running pytest).

usage: python3 -B call_tests.py <REPO> [--set NAME=VALUE ...] [-k WORD ...] <test file> ...
  --set NAME=PATH   after a test module is loaded, any module attribute of that NAME is replaced
                    by pathlib.Path(VALUE) (so that the tests read a scratch copy of a program)
  -k WORD           only tests whose "Class::name[params]" holds one of the WORDs
Fixtures given by hand: tmp_path, tmp_path_factory, monkeypatch, capsys, and every fixture the
test module or the test class defines (module- and class-scoped ones are made once). Parametrised
tests are called once for each set of values. A test wanting anything else is NOT CALLED, never
passed; a skip is listed as SKIPPED.
"""
import contextlib, importlib.util, inspect, io, itertools, os, pathlib, sys, tempfile, traceback

argv = sys.argv[1:]
REPO = pathlib.Path(argv.pop(0)).resolve()
sets, words, files = {}, [], []
while argv:
    a = argv.pop(0)
    if a == "--set":
        k, v = argv.pop(0).split("=", 1); sets[k] = v
    elif a == "-k":
        words.append(argv.pop(0))
    else:
        files.append(a)
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(REPO / "bench" / "tests"), str(REPO / "scripts")]
os.chdir(REPO)


class Patch:
    def __init__(self): self.undo = []
    def setattr(self, obj, name, value=None, raising=True):
        if isinstance(obj, str):                       # "module.attr" form
            mod, _, attr = obj.rpartition("."); obj, value, name = importlib.import_module(mod), name, attr
        self.undo.append(("a", obj, name, getattr(obj, name, None), hasattr(obj, name))); setattr(obj, name, value)
    def delattr(self, obj, name, raising=True):
        self.undo.append(("a", obj, name, getattr(obj, name, None), hasattr(obj, name)))
        if hasattr(obj, name): delattr(obj, name)
    def setenv(self, k, v): self.undo.append(("e", k, os.environ.get(k))); os.environ[k] = str(v)
    def delenv(self, k, raising=True): self.undo.append(("e", k, os.environ.get(k))); os.environ.pop(k, None)
    def chdir(self, p): self.undo.append(("c", os.getcwd())); os.chdir(p)
    def syspath_prepend(self, p): sys.path.insert(0, str(p))
    def setitem(self, d, k, v): self.undo.append(("i", d, k, d.get(k), k in d)); d[k] = v
    def back(self):
        for u in reversed(self.undo):
            if u[0] == "a":
                (setattr(u[1], u[2], u[3]) if u[4] else (hasattr(u[1], u[2]) and delattr(u[1], u[2])))
            elif u[0] == "e":
                (os.environ.pop(u[1], None) if u[2] is None else os.environ.__setitem__(u[1], u[2]))
            elif u[0] == "c":
                os.chdir(u[1])
            elif u[0] == "i":
                (u[1].__setitem__(u[2], u[3]) if u[4] else u[1].pop(u[2], None))


class Capsys:
    def __init__(self): self.o, self.e = io.StringIO(), io.StringIO()
    def __enter__(self):
        self._o, self._e = sys.stdout, sys.stderr; sys.stdout, sys.stderr = self.o, self.e; return self
    def __exit__(self, *a): sys.stdout, sys.stderr = self._o, self._e
    def readouterr(self):
        import types
        out = types.SimpleNamespace(out=self.o.getvalue(), err=self.e.getvalue())
        self.o.seek(0); self.o.truncate(); self.e.seek(0); self.e.truncate(); return out


class Factory:
    def mktemp(self, name, numbered=True): return pathlib.Path(tempfile.mkdtemp(prefix=f"ct_{name}_"))


def raw_fixture(fn):
    if fn is None: return None
    for get in (lambda f: f._get_wrapped_function(), lambda f: f.__pytest_wrapped__.obj, lambda f: f.__wrapped__):
        try:
            got = get(fn)
            if callable(got): return got
        except Exception: pass
    return None


def scope_of(fn):
    """A fixture's scope as pytest holds it; 'function' when it cannot be read (the safe one)."""
    for get in (lambda f: f._fixture_function_marker.scope, lambda f: f._pytestfixturefunction.scope):
        try:
            got = get(fn)
            return got if isinstance(got, str) else getattr(got, "value", "function")
        except Exception: pass
    return "function"


def is_fixture(fn):
    return "fixture" in type(fn).__name__.lower() or hasattr(fn, "_pytestfixturefunction") or hasattr(fn, "__pytest_wrapped__")


total = {"PASSED": 0, "FAILED": 0, "SKIPPED": 0, "NOT CALLED": 0}
for n, rel in enumerate(files):
    spec = importlib.util.spec_from_file_location(f"called_{n}", REPO / rel)
    T = importlib.util.module_from_spec(spec); sys.modules[f"called_{n}"] = T; spec.loader.exec_module(T)
    for k, v in sets.items():
        if hasattr(T, k): setattr(T, k, pathlib.Path(v))
    kept, finishers = {}, []

    def fixture(name, cls, inst, patch, cap):
        if name == "tmp_path": return pathlib.Path(tempfile.mkdtemp(prefix="ct_"))
        if name == "tmp_path_factory": return Factory()
        if name == "monkeypatch": return patch
        if name == "capsys": return cap
        if name in kept: return kept[name]
        owner = getattr(cls, name, None) if cls else None
        fn = owner if owner is not None and is_fixture(vars(cls).get(name)) else getattr(T, name, None)
        on_class = fn is owner and owner is not None
        raw = raw_fixture(vars(cls)[name] if on_class else fn)
        if raw is None: raise LookupError(name)
        params = [p for p in inspect.signature(raw).parameters if p != "self"]
        args = ([inst] if on_class else []) + [fixture(p, cls, inst, patch, cap) for p in params]
        got = raw(*args)
        if inspect.isgenerator(got):
            gen = got; got = next(gen); finishers.append(gen)
        if not on_class and scope_of(fn) in ('module', 'session', 'package'): kept[name] = got
        return got

    tests = [(None, k, f) for k, f in vars(T).items() if k.startswith("test_") and inspect.isfunction(f)]
    for k, c in vars(T).items():
        if k.startswith("Test") and inspect.isclass(c):
            tests += [(c, m, getattr(c, m)) for m in vars(c) if m.startswith("test_") and callable(getattr(c, m))]
    for cls, name, fn in tests:
        marks = list(getattr(fn, "pytestmark", [])) + list(getattr(cls, "pytestmark", []) if cls else [])
        grids = []
        for m in marks:
            if m.name == "parametrize":
                names = [s.strip() for s in m.args[0].split(",")] if isinstance(m.args[0], str) else list(m.args[0])
                rows = []
                for v in m.args[1]:
                    v = getattr(v, "values", v)
                    rows.append(dict(zip(names, v if len(names) > 1 else [v if not isinstance(v, tuple) or len(names) > 1 else v[0]])))
                grids.append(rows)
        for combo in (itertools.product(*grids) if grids else [()]):
            given = {k: v for row in combo for k, v in row.items()}
            label = f"{cls.__name__ + '::' if cls else ''}{name}" + (f"[{'|'.join(str(v)[:28] for v in given.values())}]" if given else "")
            if words and not any(w in label for w in words): continue
            patch, cap = Patch(), Capsys()
            inst = cls() if cls else None
            try:
                args = {p: (given[p] if p in given else fixture(p, cls, inst, patch, cap))
                        for p in inspect.signature(fn).parameters if p != "self"}
            except LookupError as exc:
                total["NOT CALLED"] += 1; print("NOT CALLED", label, f"(wants {exc})"); patch.back(); continue
            except BaseException as exc:
                kind = "SKIPPED" if type(exc).__name__ in ("Skipped", "XFailed") else "FAILED"
                total[kind] += 1; print(kind, label, "-- in a fixture:", type(exc).__name__, str(exc)[:300].replace("\n", " ")); patch.back(); continue
            try:
                if "capsys" in args:
                    with cap: (fn(inst, **args) if cls else fn(**args))
                else:
                    (fn(inst, **args) if cls else fn(**args))
                total["PASSED"] += 1
            except BaseException as exc:
                kind = "SKIPPED" if type(exc).__name__ in ("Skipped", "XFailed") else "FAILED"
                total[kind] += 1
                print(kind, label, "--", type(exc).__name__, str(exc)[:300].replace("\n", " "))
            finally:
                patch.back()
    for gen in finishers:
        with contextlib.suppress(StopIteration, Exception): next(gen)
print(total)
