# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9a77bb18c783e2bf77ab68034767a072a0192f7eada082274cc44bcde36d32dc
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Fork Q6: calls the test functions of the gate's test files BY HAND (no pytest run, by the round's rule).

    python3 fork_Q6_call_gate_tests.py [--gate PATH] [--only SUBSTRING] <test file> ...

`--gate` sets the module's `HOOK` before anything is loaded from it, so the same tests can be called
against the gate as dispatched. Fixtures are resolved by name: tmp_path, monkeypatch, tmp_path_factory
and whatever the module defines. skip, xfail(strict) and parametrize marks are honoured.
"""
import importlib.util
import inspect
import pathlib
import sys
import tempfile
import traceback

import pytest
from _pytest.monkeypatch import MonkeyPatch

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
args = sys.argv[1:]
gate_path = only = None
while args and args[0] in ("--gate", "--only"):
    if args[0] == "--gate":
        gate_path = pathlib.Path(args[1]).resolve()
    else:
        only = args[1]
    args = args[2:]


class _Factory:
    def mktemp(self, name, numbered=True):
        return pathlib.Path(tempfile.mkdtemp(prefix=f"q6_{name}_"))


def _plain(obj):
    for attr in ("_get_wrapped_function",):
        if hasattr(obj, attr):
            return getattr(obj, attr)()
    wrapped = getattr(obj, "__pytest_wrapped__", None)
    return wrapped.obj if wrapped is not None else getattr(obj, "__wrapped__", obj)


def _is_fixture(obj):
    return type(obj).__name__ == "FixtureFunctionDefinition" or hasattr(obj, "__pytest_wrapped__") \
        or hasattr(obj, "_pytestfixturefunction")


class Session:
    def __init__(self, mod):
        self.mod, self.module_cache, self.teardowns = mod, {}, []

    def fixture(self, name, local, undo):
        if name in local:
            return local[name]
        if name == "tmp_path":
            value = pathlib.Path(tempfile.mkdtemp(prefix="q6_tmp_"))
        elif name == "monkeypatch":
            value = MonkeyPatch()
            undo.append(value.undo)
        elif name == "tmp_path_factory":
            value = _Factory()
        elif name in self.module_cache:
            return self.module_cache[name]
        else:
            obj = getattr(self.mod, name)
            fn = _plain(obj)
            module_scoped = "scope=\"module\"" in inspect.getsource(self.mod).split(f"def {name}(")[0][-60:]
            kw = {a: self.fixture(a, local, undo) for a in inspect.signature(fn).parameters}
            value = fn(**kw)
            if inspect.isgenerator(value):
                gen = value
                value = next(gen)
                (self.teardowns if module_scoped else undo).append(lambda g=gen: next(g, None))
            if module_scoped:
                self.module_cache[name] = value
                return value
        local[name] = value
        return value


def marks(fn, cls):
    out = list(getattr(fn, "pytestmark", []))
    if cls is not None:
        out += list(getattr(cls, "pytestmark", []))
    return out


def call(session, label, fn, cls, autouse):
    ms = marks(fn, cls)
    if any(m.name == "skip" for m in ms):
        return [(label, "skipped")]
    xfail = next((m for m in ms if m.name == "xfail"), None)
    cases = [({}, "")]
    for m in ms:
        if m.name == "parametrize":
            names = [n.strip() for n in m.args[0].split(",")] if isinstance(m.args[0], str) else list(m.args[0])
            new = []
            for base, tag in cases:
                for v in m.args[1]:
                    vals = v if len(names) > 1 else (v,)
                    new.append(({**base, **dict(zip(names, vals))}, f"{tag}[{v}]"))
            cases = new
    results = []
    for params, tag in cases:
        local, undo = dict(params), []
        try:
            for a in autouse:
                session.fixture(a, local, undo)
            bound = getattr(cls(), fn.__name__) if cls is not None else fn
            kw = {a: session.fixture(a, local, undo) for a in inspect.signature(bound).parameters}
            bound(**kw)
            verdict = "XPASS-strict=FAILED" if (xfail and xfail.kwargs.get("strict")) else "passed"
        except pytest.skip.Exception as e:
            verdict = f"skipped ({e})"
        except BaseException as e:                                   # noqa: BLE001
            if isinstance(e, KeyboardInterrupt):
                raise
            verdict = "xfailed" if xfail else "FAILED: " + (str(e).splitlines() or [type(e).__name__])[0][:150]
            if not xfail and "--trace" in sys.argv:
                traceback.print_exc()
        finally:
            for u in reversed(undo):
                try:
                    u()
                except Exception:                                    # noqa: BLE001
                    pass
        results.append((label + tag, verdict))
    return results


total = {"passed": 0, "failed": 0, "skipped": 0, "xfailed": 0}
for path in args:
    path = pathlib.Path(path).resolve()
    spec = importlib.util.spec_from_file_location(path.stem.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    if gate_path is not None and hasattr(mod, "HOOK"):
        mod.HOOK = gate_path
    src = inspect.getsource(mod)
    autouse = [n for n, o in vars(mod).items() if _is_fixture(o) and f"autouse=True)\ndef {n}(" in src]
    session = Session(mod)
    todo = []
    for name, obj in vars(mod).items():
        if name.startswith("test_") and inspect.isfunction(obj) and obj.__module__ == mod.__name__:
            todo.append((name, obj, None))
        elif name.startswith("Test") and inspect.isclass(obj) and obj.__module__ == mod.__name__:
            for mname, m in vars(obj).items():
                if mname.startswith("test_") and inspect.isfunction(m):
                    todo.append((f"{name}.{mname}", m, obj))
    print(f"== {path.name}" + (f"  (gate: {gate_path})" if gate_path else ""))
    for label, fn, cls in todo:
        if only and only not in label:
            continue
        for lab, verdict in call(session, label, fn, cls, autouse):
            kind = ("passed" if verdict == "passed" else "skipped" if verdict.startswith("skipped")
                    else "xfailed" if verdict == "xfailed" else "failed")
            total[kind] += 1
            print(f"   {verdict:10.170} | {lab}" if kind != "failed" else f"   {lab}\n      {verdict}")
    for t in reversed(session.teardowns):
        try:
            t()
        except Exception:                                            # noqa: BLE001
            pass
print("TOTAL:", ", ".join(f"{v} {k}" for k, v in total.items()))
