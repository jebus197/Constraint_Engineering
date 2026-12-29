# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e9f276c3e769bfddc196e9f17fdb464e762d9de4e6ce9c0e69b099b512631a7f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 2da20b3afb65885de91ac7a2bc77d91043b875778cbe264dc6dedac29a654796
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls the functions of a test module 1 by 1, without pytest's runner (the brief forbids that): parametrize, tmp_path,
monkeypatch and capsys only. usage: by_hand.py FILE [WORD ...]: those whose name holds 1 of the words."""
import importlib.util, inspect, io, itertools, contextlib, os, pathlib, sys, tempfile, traceback
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path[:0] = [str(ROOT), str(ROOT / "bench"), str(ROOT / "bench/tests")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
import pytest
path = pathlib.Path(sys.argv[1]).resolve(); words = sys.argv[2:]
spec = importlib.util.spec_from_file_location(path.stem, path); mod = importlib.util.module_from_spec(spec)
sys.modules[path.stem] = mod; spec.loader.exec_module(mod)
todo = [(n, f, None, []) for n, f in vars(mod).items() if n.startswith("test") and callable(f)]
for n, c in list(vars(mod).items()):
    if inspect.isclass(c) and n.startswith("Test"):
        todo += [(f"{n}::{m}", f, c, list(getattr(c, "pytestmark", []) if isinstance(getattr(c, "pytestmark", []), list) else [c.pytestmark]))
                 for m, f in inspect.getmembers(c, inspect.isfunction) if m.startswith("test")]
good = bad = skipped = 0
class Said:
    """What pytest's capsys gives back."""
    def readouterr(self):
        from collections import namedtuple
        got = namedtuple("Said", "out err")(sys.stdout.getvalue(), sys.stderr.getvalue())
        for s in (sys.stdout, sys.stderr): s.seek(0); s.truncate()
        return got
fixtures = {n: f for n, f in vars(mod).items() if type(f).__name__ == "FixtureFunctionDefinition"}
for name, f, cls, more in todo:
    if words and not any(w in name for w in words): continue
    marks = [m for m in list(getattr(f, "pytestmark", [])) + more if m.name == "parametrize"]
    lists = []
    for m in marks:
        names = [x.strip() for x in m.args[0].split(",")] if isinstance(m.args[0], str) else list(m.args[0])
        rows = [r.values if hasattr(r, "values") and not isinstance(r, dict) else (r if len(names) > 1 else (r,)) for r in m.args[1]]
        lists.append([dict(zip(names, r)) for r in rows])
    for combo in itertools.product(*lists):
        given = {k: v for d in combo for k, v in d.items()}
        mp, tmp, ends = pytest.MonkeyPatch(), tempfile.TemporaryDirectory(), []
        want = [p for p in inspect.signature(f).parameters if p != "self" and p not in given]
        def value(w):
            if w == "tmp_path": return pathlib.Path(tmp.name).resolve()
            if w == "monkeypatch": return mp
            if w == "capsys": return Said()
            if w in fixtures:
                fn = fixtures[w]._get_wrapped_function()
                got = fn(**{q: value(q) for q in inspect.signature(fn).parameters})
                if inspect.isgenerator(got): ends.append(got); return next(got)
                return got
            raise LookupError(w)
        try:
            for w in want: given[w] = value(w)
        except LookupError as e:
            skipped += 1; print("SKIPPED", name, "needs", e); continue
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                f(cls(), **given) if cls else f(**given)
            good += 1
        except pytest.skip.Exception as e: skipped += 1; print("SKIPPED", name, str(e)[:100])
        except BaseException as e:
            bad += 1; last = traceback.extract_tb(e.__traceback__)[-1]
            print("FAILED", name, str(list(given.values())[:1])[:80], f"{type(e).__name__}: {str(e)[:300]}", f"({last.filename[-40:]}:{last.lineno})")
        finally:
            for g in ends: next(g, None)
            mp.undo(); tmp.cleanup()
print(f"{path.name}: {good} passed, {bad} failed, {skipped} not run")
