# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ad31d4d03198f7444a3cf3b9d6e122a05e900c335cac5e32cffd466de02e622c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls the test functions of 1 test file by hand, no pytest run: `python3 tests_by_hand.py FILE [-k WORDS] [--source name=path]`.

The file is imported under pytest's own decorators; each test is called once for every combination of its parameters
(class and function marks).  Fixtures: `capsys` (a stand-in that captures), `tmp_path` (a scratch folder), `monkeypatch`.
`--source runner_core=/path` puts another text in place of bench/runner_core.py before the import (the file on disk is not
touched).  Printed: every failure with its first line, and the count.  Nothing is written into the project."""
import collections
import contextlib
import importlib.util
import inspect
import io
import itertools
import os
import pathlib
import sys
import tempfile
import traceback
import types

os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_last_shadow")
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
sys.dont_write_bytecode = True


def put(name, path):
    """`bench.<name>` and `<name>` made from the text at `path`, with the real file's `__file__`."""
    import bench
    real = REPO / "bench" / f"{name}.py"
    m = types.ModuleType(f"bench.{name}")
    m.__file__, m.__package__ = str(real), "bench"
    sys.modules[f"bench.{name}"] = sys.modules[name] = m
    setattr(bench, name, m)
    exec(compile(pathlib.Path(path).read_text(), str(real), "exec"), m.__dict__)
    return m


def load(path):
    spec = importlib.util.spec_from_file_location(pathlib.Path(path).stem.replace("-", "_"), path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


class Capsys:
    def __init__(self):
        self.out, self.err = io.StringIO(), io.StringIO()

    def readouterr(self):
        got = collections.namedtuple("CaptureResult", "out err")(self.out.getvalue(), self.err.getvalue())
        self.out.seek(0), self.out.truncate(), self.err.seek(0), self.err.truncate()
        return got


def params(obj):
    """[(names, values)] of every parametrize mark on `obj`, in pytest's order."""
    out = []
    for mark in getattr(obj, "pytestmark", []):
        if mark.name == "parametrize":
            names = [n.strip() for n in mark.args[0].split(",")] if isinstance(mark.args[0], str) else list(mark.args[0])
            out.append((names, [v.values if type(v).__name__ == "ParameterSet" else v for v in mark.args[1]]))
    return out


def skipped(obj):
    for mark in getattr(obj, "pytestmark", []):
        if mark.name == "skipif" and mark.args and mark.args[0]:
            return True
        if mark.name == "skip":
            return True
    return False


def run(module, words=""):
    import pytest
    passed, failed, skips = 0, [], 0
    tests = [(None, f) for n, f in vars(module).items() if n.startswith("test_") and callable(f)]
    for cname, cls in vars(module).items():
        if cname.startswith("Test") and inspect.isclass(cls):
            tests += [(cls, f) for n, f in vars(cls).items() if n.startswith("test_") and callable(f)]
    for cls, fn in tests:
        if words and not any(all(w in fn.__name__ for w in alt.split(" and ")) for alt in words.split(" or ")):
            continue
        if skipped(fn) or (cls and skipped(cls)):
            skips += 1
            continue
        marks = params(fn) + (params(cls) if cls else [])
        for combo in itertools.product(*[[(names, v) for v in values] for names, values in marks]) if marks else [()]:
            kw = {}
            for names, value in combo:
                if type(value) is tuple and len(names) == 1 and len(value) == 1:      # pytest.param(x)
                    value = value[0]
                kw.update(zip(names, value if len(names) > 1 else [value]))
            wanted = inspect.signature(fn).parameters
            with tempfile.TemporaryDirectory() as tmp:
                mp = pytest.MonkeyPatch()
                cap = Capsys()
                for name, fixture in (("capsys", cap), ("tmp_path", pathlib.Path(tmp)), ("monkeypatch", mp)):
                    if name in wanted:
                        kw[name] = fixture
                try:
                    with contextlib.redirect_stdout(cap.out), contextlib.redirect_stderr(cap.err):
                        if cls:
                            instance = cls()
                            if hasattr(instance, "setup_method"):
                                instance.setup_method(fn)
                            fn(instance, **kw)
                        else:
                            fn(**kw)
                    passed += 1
                except pytest.skip.Exception:
                    skips += 1
                except BaseException as e:      # noqa: BLE001 - a failing test is what is counted
                    last = traceback.extract_tb(e.__traceback__)[-1]
                    shown = {k: str(v)[:60] for k, v in kw.items() if k not in ("capsys", "tmp_path", "monkeypatch")}
                    failed.append(f"FAIL {fn.__name__} {shown}: {type(e).__name__} {str(e)[:160]!r} (line {last.lineno})")
                finally:
                    mp.undo()
    return passed, failed, skips


if __name__ == "__main__":
    args = sys.argv[1:]
    for n, a in enumerate(args):
        if a == "--source":
            name, path = args[n + 1].split("=", 1)
            put(name, path)
    words = args[args.index("-k") + 1] if "-k" in args else ""
    passed, failed, skips = run(load(str(REPO / args[0]) if not args[0].startswith("/") else args[0]), words)
    for line in failed:
        print(line)
    print(f"{passed} passed, {len(failed)} failed, {skips} skipped")
