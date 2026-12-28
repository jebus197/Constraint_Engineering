# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 32d91c26837d65b51d798cc78b857324d395d1f9e2eae35c7a24d84037fdf2af
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat cc2: calls the tests of TestThePassMark (no pytest run) against the scorer at argv[1]."""
import importlib.util, inspect, os, pathlib, sys, tempfile
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="cc2_shadow_"))
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
spec = importlib.util.spec_from_file_location("tse", REPO / "bench/tests/test_score_exam.py")
t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
s = importlib.util.spec_from_file_location("score_exam_under_test", sys.argv[1])
scorer = importlib.util.module_from_spec(s); s.loader.exec_module(scorer)
t.score_exam = scorer
cls = t.TestThePassMark; bad = 0
for name, fn in inspect.getmembers(cls, inspect.isfunction):
    if not name.startswith("test_") or name == "test_a_run_that_may_have_seen_the_key_is_never_passed":
        continue
    marks = [m for m in getattr(fn, "pytestmark", []) if m.name == "parametrize"]
    cases = [{}] if not marks else [dict(zip([a.strip() for a in marks[0].args[0].split(",")],
             v if isinstance(v, tuple) else (v,))) for v in marks[0].args[1]]
    for kw in cases:
        try:
            fn(cls(), **({"tmp_path": pathlib.Path(tempfile.mkdtemp())} if "tmp_path" in inspect.signature(fn).parameters else {}), **kw)
            print("PASS", name, kw or "")
        except Exception as e:
            bad += 1; print("FAIL", name, kw or "", type(e).__name__, str(e)[:100])
print("failures:", bad)
