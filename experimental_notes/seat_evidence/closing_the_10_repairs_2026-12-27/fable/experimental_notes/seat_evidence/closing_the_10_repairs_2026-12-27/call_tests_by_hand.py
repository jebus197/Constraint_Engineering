# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a18cd7f09030df5b92d6004b548e8614ffb6ef634adbd0383053663d9c6bead1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls the test functions of the named test files WITHOUT pytest (the rules of this round forbid
it): module functions and methods of Test classes, each `parametrize` row as 1 call, with
stand-ins for the fixtures `tmp_path` (a fresh scratch folder), `capsys` (reads what was
printed) and `monkeypatch` (pytest's own class, undone after the call); a fixture that the
test file itself defines over these is called as a function. A test that needs any other fixture is counted as NOT CALLED and named.
usage: call_tests_by_hand.py <test file> [...]      Needs CDSFL_SHADOW_LOG_DIR."""
import contextlib
import importlib.util
import inspect
import io
import itertools
import pathlib

import pytest
import sys
import tempfile
import types

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "bench"))


class Capsys:
    def __init__(self):
        self.out, self.err = io.StringIO(), io.StringIO()

    def readouterr(self):
        got = types.SimpleNamespace(out=self.out.getvalue(), err=self.err.getvalue())
        self.out.seek(0), self.out.truncate(), self.err.seek(0), self.err.truncate()
        return type("R", (tuple,), {"out": got.out, "err": got.err})((got.out, got.err))


STAND_INS = ("tmp_path", "capsys", "monkeypatch")


def underlying(obj):
    """The function behind a fixture of the test file, or None."""
    for attr in ("__wrapped__", "_fixture_function"):
        if callable(getattr(obj, attr, None)):
            return getattr(obj, attr)
    return getattr(getattr(obj, "__pytest_wrapped__", None), "obj", None)


def rows(fn):
    """Each parametrize row as a dict of arguments."""
    sets = []
    for mark in getattr(fn, "pytestmark", []):
        if mark.name != "parametrize":
            continue
        names = [n.strip() for n in mark.args[0].split(",")] if isinstance(mark.args[0], str) else list(mark.args[0])
        vals = []
        for v in mark.args[1]:
            v = v.values if not callable(getattr(v, "values", len)) else v      # a pytest.param; a dict has a METHOD values
            vals.append(dict(zip(names, v if len(names) > 1 else [v[0] if isinstance(v, tuple) and hasattr(mark.args[1][0], "values") else v])))
        sets.append(vals)
    return [dict(itertools.chain.from_iterable(d.items() for d in combo)) for combo in itertools.product(*sets)] or [{}]


total = collections = None
for name in sys.argv[1:]:
    spec = importlib.util.spec_from_file_location("t_" + pathlib.Path(name).stem[:24].replace("-", "_"), REPO / name)
    t = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(t)
    tests = [(n, f, None) for n, f in vars(t).items() if n.startswith("test_") and inspect.isfunction(f)]
    for cn, cls in vars(t).items():
        if cn.startswith("Test") and inspect.isclass(cls):
            tests += [(f"{cn}.{n}", f, cls) for n, f in vars(cls).items() if n.startswith("test_") and inspect.isfunction(f)]
    passed = failed = 0
    skipped = []
    for label, fn, cls in tests:
        if any(m.name == "skip" or (m.name == "skipif" and bool(m.args[0]))
               for m in getattr(fn, "pytestmark", []) + list(getattr(cls, "pytestmark", []) or [])):
            skipped.append(label + " (marked skip/skipif)")
            continue
        params = [p for p in inspect.signature(fn).parameters if p != "self"]
        for row in rows(fn):
            need = [p for p in params if p not in row]
            own = {p for p in need if p not in STAND_INS and underlying(fn.__globals__.get(p))
                   and set(inspect.signature(underlying(fn.__globals__[p])).parameters)
                   <= set(STAND_INS)}
            if set(need) - set(STAND_INS) - own:
                skipped.append(f"{label} (needs {sorted(set(need) - set(STAND_INS) - own)})")
                break
            cap = Capsys()
            kw = dict(row)
            mp = pytest.MonkeyPatch()
            given = {"tmp_path": pathlib.Path(tempfile.mkdtemp(prefix="fable_closing_")),
                     "capsys": cap, "monkeypatch": mp}
            try:
                with contextlib.redirect_stderr(cap.err), contextlib.redirect_stdout(cap.out):
                    for q in need:
                        if q in own:    # a fixture of the test file itself: its function is called
                            f = underlying(fn.__globals__[q])
                            got = f(**{r: given[r] for r in inspect.signature(f).parameters})
                            kw[q] = next(got) if inspect.isgenerator(got) else got
                        else:
                            kw[q] = given[q]
                    try:
                        fn(cls(), **kw) if cls else fn(**kw)
                    finally:
                        mp.undo()
                passed += 1
            except BaseException as exc:                       # noqa: BLE001
                failed += 1
                print(f"   FAILS {label} {str(row)[:60]}: {type(exc).__name__}: {str(exc)[:110]!r}")
    print(f"{pathlib.Path(name).name}: {passed} calls pass, {failed} fail, {len(skipped)} tests not called")
    for s in skipped[:12]:
        print("     not called:", s)
