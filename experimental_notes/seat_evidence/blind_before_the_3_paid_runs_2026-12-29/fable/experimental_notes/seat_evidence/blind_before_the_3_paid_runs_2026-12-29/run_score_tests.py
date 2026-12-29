# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ddedd80a2658cb7b22e79deb9d4425204281d44bc356a0dfb4b50efe3580d69d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Call tests of bench/tests/test_score_exam.py by hand (no pytest run): the classes named on the command line."""
import os, sys, importlib, inspect, tempfile, itertools
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_scratch_shadow")
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import pytest
mod = importlib.import_module("bench.tests.test_score_exam")
ok = bad = skipped = 0
for cls_name in sys.argv[1:]:
    cls = getattr(mod, cls_name)
    for name, fn in inspect.getmembers(cls, inspect.isfunction):
        if not name.startswith("test_"):
            continue
        params = inspect.signature(fn).parameters
        if {"capsys"} & set(params):
            skipped += 1; continue
        cases = [()]
        for mark in getattr(fn, "pytestmark", []):
            if mark.name == "parametrize":
                one = ',' not in mark.args[0] if isinstance(mark.args[0], str) else len(mark.args[0]) == 1
                cases = [(c,) if one or not isinstance(c, tuple) else c for c in mark.args[1]]
        for case in cases:
            mp = pytest.MonkeyPatch()
            with tempfile.TemporaryDirectory() as t:
                kw = {}
                if "tmp_path" in params: kw["tmp_path"] = Path(t)
                if "monkeypatch" in params: kw["monkeypatch"] = mp
                try:
                    fn(cls(), *case, **kw) if not kw else fn(cls(), **kw, **dict(zip([p for p in params if p not in ("self", "tmp_path", "monkeypatch")], case)))
                    ok += 1
                except BaseException as e:
                    bad += 1; print("FAILED", cls_name, name, repr(case)[:60], type(e).__name__, str(e)[:200])
                finally:
                    mp.undo()
print(f"passed {ok}, failed {bad}, not called (need capsys) {skipped}")
