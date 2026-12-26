# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4992f9220430c65901d56e330e1594d6937961ac26896f853aac551af2f2eed9
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Calls every test of bench/tests/test_falsifier_described_block_2026-09-09.py by hand, without
pytest. With a path as argument, that file is used as `runner_core` instead of the repository's.
   python3 A_guard_by_hand.py [path of a runner_core.py]"""
import importlib.util, inspect, io, contextlib, pathlib, sys, tempfile, traceback

# A copy kept as `.py.txt` beside these scripts has no loader of its own: give it the one of a source file.
import importlib.machinery as _machinery
_spec_of = importlib.util.spec_from_file_location
importlib.util.spec_from_file_location = lambda name, path, **kw: _spec_of(
    name, path, **{"loader": _machinery.SourceFileLoader(name, str(path)), **kw})
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
if len(sys.argv) > 1:
    s = importlib.util.spec_from_file_location("runner_core", sys.argv[1])
    m = importlib.util.module_from_spec(s); sys.modules["runner_core"] = m; s.loader.exec_module(m)
import runner_core
runner_core._log = lambda *a, **k: None
spec = importlib.util.spec_from_file_location("_reader_guard", REPO / "bench/tests/test_falsifier_described_block_2026-09-09.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)

def cases(fn):
    """The parameter sets of a test, read from its pytest marks."""
    sets = [()]
    for mark in getattr(fn, "pytestmark", []):
        if mark.name == "parametrize":
            names = [n.strip() for n in mark.args[0].split(",")]
            sets = [dict(zip(names, v if len(names) > 1 else (v,))) for v in mark.args[1]]
    return sets

class Patch:
    def __init__(self): self.undo = []
    def setattr(self, obj, name, value):
        self.undo.append((obj, name, getattr(obj, name))); setattr(obj, name, value)
    def back(self):
        for o, n, v in reversed(self.undo): setattr(o, n, v)

def report():
    sp = importlib.util.spec_from_file_location("where_each_test_went", REPO / "scripts/where_each_test_went_2026-12-25.py")
    sc = importlib.util.module_from_spec(sp); sp.loader.exec_module(sc)
    return sc

passed = failed = left = 0
tests = [(None, n, getattr(T, n)) for n in dir(T) if n.startswith("test_")]
cls = T.TestEveryTestReachesItsOwnFinding
tests += [(cls, n, getattr(cls, n)) for n in dir(cls) if n.startswith("test_")]
for owner, name, fn in tests:
    for kw in cases(fn):
        kw = dict(kw) if kw else {}
        want = [p for p in inspect.signature(fn).parameters if p != "self"]
        if "capsys" in want:
            left += 1; print("LEFT OUT ", name, "(reads pytest's captured output)"); continue
        patch = Patch()
        if "report" in want: kw["report"] = report()
        if "tmp_path" in want: kw["tmp_path"] = pathlib.Path(tempfile.mkdtemp())
        if "monkeypatch" in want: kw["monkeypatch"] = patch
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                fn(owner(), **kw) if owner else fn(**kw)
            passed += 1
        except BaseException as e:
            if type(e).__name__ == "Skipped":
                left += 1; print("SKIPPED  ", name, e); continue
            failed += 1; print("FAILED   ", name, {k: v for k, v in kw.items() if k not in ("report", "monkeypatch")}, "\n   ", traceback.format_exc().strip().splitlines()[-1][:300])
        finally:
            patch.back()
print(f"{passed} passed, {failed} failed, {left} left out")
sys.exit(1 if failed else 0)
