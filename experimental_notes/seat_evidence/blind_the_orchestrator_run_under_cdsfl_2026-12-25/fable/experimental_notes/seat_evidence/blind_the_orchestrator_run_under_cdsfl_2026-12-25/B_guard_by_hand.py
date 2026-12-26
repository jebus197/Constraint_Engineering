# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6b7b610fa897f910aba32c1c8a2b58ff716b5ab8ed4c70e41f060213a0cc565c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Calls the tests of class TestG6TheOrchestratorDecidesWithinItsBounds of the guard file by hand,
without pytest (the brief forbids pytest in a seat's copy). `ps` is refused inside a seat's own
fence, so `end_run` is played by a plain SIGTERM to the child: 2 tests that are ABOUT end_run
(the helper it started) are named and left out.

  python3 B_guard_by_hand.py [path of an actuator to test instead of the repository's]
"""
import importlib.util, json, os, pathlib, signal, sys, tempfile, traceback

# A copy kept as `.py.txt` beside these scripts has no loader of its own: give it the one of a source file.
import importlib.machinery as _machinery
_spec_of = importlib.util.spec_from_file_location
importlib.util.spec_from_file_location = lambda name, path, **kw: _spec_of(
    name, path, **{"loader": _machinery.SourceFileLoader(name, str(path)), **kw})

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
spec = importlib.util.spec_from_file_location("_guard", REPO / "bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)

def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s); sys.modules[name] = m; s.loader.exec_module(m)
    return m

A = load("_actuator_guard", sys.argv[1] if len(sys.argv) > 1 else T.ACT)
SIM = load("_orchestrator_guard", REPO / "bench/tools/orchestrator_sim.py")

def plain_end(pid, wait_s=20):
    try:
        os.kill(pid, signal.SIGTERM)
    except ProcessLookupError:
        pass

class Patch:
    def __init__(self): self.undo = []
    def setattr(self, obj, name, value):
        self.undo.append((obj, name, getattr(obj, name))); setattr(obj, name, value)
    def back(self):
        for obj, name, old in reversed(self.undo): setattr(obj, name, old)

def make_play(tmp_path):
    def play(legs, answers=("GO ON",), hil=None, **times):
        here = tmp_path / f"run{len(list(tmp_path.iterdir()))}"
        here.mkdir()
        for name, text in (("legs.json", json.dumps(legs)), ("play.py", T.PLAY), ("turns", "0")):
            (here / name).write_text(text)
        orch = T._Scripted(SIM, answers, hil or {})
        orch.end_run = plain_end
        code = A.conduct([sys.executable, str(here / "play.py"), str(here)], here, here, orch,
                         "fable", **{"look_s": 0.1, "alerts_s": 0, "quiet_s": 60,
                                     "hil_s": 0.5, "settle_s": 0, **times})
        read = lambda name: [json.loads(x) for x in (here / name).read_text().splitlines()]
        return code, read("calls.jsonl"), orch.told, read("actuator_decisions.jsonl")
    return play

cls = T.TestG6TheOrchestratorDecidesWithinItsBounds
skip = {"test_HOLD_ends_the_run_with_all_it_started": "is about end_run, which needs ps"}
params = {"test_only_the_human_opens_a_run_that_failed_or_was_ended": [
    (("GO ON",), [("turn", 1), ("exit", 1)], 2), (("HOLD", "GO ON"), [("sleep", 20)], 1)]}
import io, contextlib
passed = failed = 0
for name in sorted(n for n in dir(cls) if n.startswith("test_")):
    if name in skip:
        print(f"LEFT OUT  {name}: {skip[name]}"); continue
    for args in params.get(name, [()]):
        tmp = pathlib.Path(tempfile.mkdtemp(prefix="guard_by_hand_"))
        patch, fn = Patch(), getattr(cls(), name)
        want = fn.__code__.co_varnames[1:fn.__code__.co_argcount]
        given = {"A": A, "sim": SIM, "play": make_play(tmp), "tmp_path": tmp, "monkeypatch": patch}
        kw = {k: given[k] for k in want if k in given}
        kw.update(dict(zip([k for k in want if k not in given], args)))
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                fn(**kw)
            passed += 1; print(f"passed    {name} {args and '[...]' or ''}")
        except Exception:
            failed += 1; print(f"FAILED    {name} {args!r}\n" + traceback.format_exc()[-900:])
        finally:
            patch.back()
print(f"{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
