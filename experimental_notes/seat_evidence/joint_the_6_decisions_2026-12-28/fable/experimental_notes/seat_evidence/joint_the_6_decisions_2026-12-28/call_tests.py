# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: cab6de6e651c2eafa7ae58d5318f31c10be0c68cfc66437e2b354ce845af2ce4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable: call the test functions of 1 test file without pytest's runner (the brief forbids running
pytest). Fixtures served: tmp_path, monkeypatch, capsys (a small stand-in), and parametrize marks.
Usage: python3 -B call_tests.py <test file> [substring of class or test name ...]
"""
import importlib.util, inspect, io, itertools, pathlib, sys, tempfile, contextlib, traceback
import pytest
path = pathlib.Path(sys.argv[1]).resolve()
wanted = sys.argv[2:]
import os
if os.environ.get("FABLE_PREIMPORT"):
    sys.path.insert(0, os.environ["FABLE_PREIMPORT"]); import score_exam
spec = importlib.util.spec_from_file_location("called_" + path.stem.replace("-", "_"), path)
mod = importlib.util.module_from_spec(spec); sys.modules[spec.name] = mod; spec.loader.exec_module(mod)

class Capsys:
    def __init__(self): self.out, self.err = io.StringIO(), io.StringIO()
    def readouterr(self):
        import collections
        r = collections.namedtuple("R", "out err")(self.out.getvalue(), self.err.getvalue())
        self.out.seek(0); self.out.truncate(); self.err.seek(0); self.err.truncate(); return r

def cases(fn):
    marks = [m for m in getattr(fn, "pytestmark", []) if m.name == "parametrize"]
    if any(m.name == "skip" for m in getattr(fn, "pytestmark", [])):
        return None
    sets = []
    for m in marks:
        names = [n.strip() for n in m.args[0].split(",")] if isinstance(m.args[0], str) else list(m.args[0])
        sets.append([dict(zip(names, v if len(names) > 1 else [v])) for v in
                     [getattr(x, "values", x) if len(names) > 1 else (getattr(x, "values", [x])[0] if hasattr(x, "values") else x) for x in m.args[1]]])
    return [dict(itertools.chain.from_iterable(d.items() for d in combo)) for combo in itertools.product(*sets)] or [{}]

ran = failed = 0
def call(fn, owner, name):
    global ran, failed
    for params in cases(fn) or []:
        kwargs = dict(params)
        mp, cap = pytest.MonkeyPatch(), Capsys()
        for arg in inspect.signature(fn).parameters:
            if arg == "tmp_path": kwargs[arg] = pathlib.Path(tempfile.mkdtemp(prefix="fable_t_"))
            elif arg == "monkeypatch": kwargs[arg] = mp
            elif arg == "capsys": kwargs[arg] = cap
            elif arg == "gate":
                import os; g = importlib.util.spec_from_file_location("cy_gate_under_test", os.environ.get("FABLE_GATE") or mod.HOOK)
                kwargs[arg] = importlib.util.module_from_spec(g); g.loader.exec_module(kwargs[arg])
        ran += 1
        try:
            if "capsys" in kwargs:
                with contextlib.redirect_stdout(cap.out), contextlib.redirect_stderr(cap.err):
                    fn(**kwargs)
            else:
                fn(**kwargs)
        except pytest.skip.Exception as e:
            print(f"  SKIPPED {name} {params or ''}: {e}")
        except BaseException as e:                      # noqa: BLE001
            failed += 1
            print(f"  FAILED  {name} {params or ''}: {type(e).__name__}: {str(e)[:300]}")
        finally:
            mp.undo()

for cname, obj in vars(mod).items():
    if inspect.isclass(obj) and cname.startswith("Test"):
        inst = obj()
        for name, fn in inspect.getmembers(inst, inspect.ismethod):
            if name.startswith("test_") and (not wanted or any(w in cname or w in name for w in wanted)):
                unsupported = [a for a in inspect.signature(fn).parameters
                               if a not in ("tmp_path", "monkeypatch", "capsys", "gate") and a not in
                               {n.strip() for m in getattr(fn, "pytestmark", []) if m.name == "parametrize"
                                for n in (m.args[0].split(",") if isinstance(m.args[0], str) else m.args[0])}]
                if unsupported:
                    print(f"  NOT CALLED {cname}.{name}: needs fixture {unsupported}"); continue
                call(fn, inst, f"{cname}.{name}")
    elif inspect.isfunction(obj) and cname.startswith("test_") and (not wanted or any(w in cname for w in wanted)):
        unsupported = [a for a in inspect.signature(obj).parameters
                       if a not in ("tmp_path", "monkeypatch", "capsys", "gate") and a not in
                       {n.strip() for m in getattr(obj, "pytestmark", []) if m.name == "parametrize"
                        for n in (m.args[0].split(",") if isinstance(m.args[0], str) else m.args[0])}]
        if unsupported:
            print(f"  NOT CALLED {cname}: needs fixture {unsupported}"); continue
        call(obj, None, cname)
print(f"{path.name}: called {ran}, failed {failed}")
sys.exit(1 if failed else 0)
