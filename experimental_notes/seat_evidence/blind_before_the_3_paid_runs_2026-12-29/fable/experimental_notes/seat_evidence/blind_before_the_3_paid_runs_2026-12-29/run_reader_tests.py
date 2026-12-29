# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 806d6dadc5a5140f5edcb14271a1eb612a82674e1c813477920d18f7c23cbb27
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Call by hand (no pytest) the tests of the reader's rule "a reviewer with nothing to file files nothing".
With --before, `found_nothing` is the one of the dispatched tree (/tmp/fable_scratch_shadow/orch.before.py)."""
import os, sys, io, ast, importlib, contextlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_scratch_shadow")
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import pytest
import experiment_11_orchestrator as O
import runner_core
if "--before" in sys.argv:
    tree = ast.parse(open("/tmp/fable_scratch_shadow/orch.before.py", encoding="utf-8").read())
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "found_nothing")
    exec(compile(ast.Module([fn], []), "orch.before.py", "exec"), O.__dict__)
    runner_core.found_nothing = O.found_nothing


class Capsys:
    def __init__(self, err): self._err = err
    def readouterr(self):
        class R: pass
        r = R(); r.err = self._err.getvalue(); r.out = ""; return r


def cases(fn):
    for mark in getattr(fn, "pytestmark", []):
        if mark.name == "parametrize":
            names = mark.args[0]
            for case in mark.args[1]:
                yield case if ("," in names and isinstance(case, tuple)) else (case,)
            return
    yield ()


ok = bad = 0
def call(fn, owner=None):
    global ok, bad
    for args in cases(fn):
        err = io.StringIO()
        kw = {"capsys": Capsys(err)} if "capsys" in fn.__code__.co_varnames[:fn.__code__.co_argcount] else {}
        try:
            with contextlib.redirect_stderr(err):
                fn(*( (owner(),) if owner else () ), *args, **kw)
            ok += 1
        except AssertionError as e:
            bad += 1; print("FAILED", fn.__name__, repr(args)[:110], "|", str(e)[:120].replace("\n", " "))

v = importlib.import_module("bench.tests.test_the_vendor_prefix_is_stripped_going_forward_2026-10-16")
for name in ("test_a_reviewer_with_nothing_to_file_files_nothing", "test_a_finding_whose_words_only_sound_like_it_is_kept",
             "test_an_answer_that_holds_more_than_nothing_is_filed"):
    call(getattr(v, name))
h = importlib.import_module("bench.tests.test_a_holding_note_is_not_a_verdict_2026-09-01")
for cls in (h.TestThePredicate, h.TestAShortConclusionIsStillAConclusion):
    for name in sorted(n for n in vars(cls) if n.startswith("test_")):
        call(getattr(cls, name), cls)
print(f"passed {ok}, failed {bad}")
