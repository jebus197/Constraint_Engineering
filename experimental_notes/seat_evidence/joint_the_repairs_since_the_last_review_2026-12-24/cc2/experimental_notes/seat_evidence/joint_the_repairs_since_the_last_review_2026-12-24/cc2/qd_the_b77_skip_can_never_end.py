# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 56458e9f986a7f998f7b956d56ed81d78d98ad15f6faad3425f5d2b5e467f4da
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER (D, a skip that can never end): call test_an_authored_statement_beats_the_derived_one
directly on the real task list, then break the guarded behaviour (every authored still_owed is
dropped) and call it again. If it skips both times, it can notice nothing.
usage: python3 qd_the_b77_skip_can_never_end.py REPO"""
import importlib.util, pathlib, sys
repo = pathlib.Path(sys.argv[1]); sys.path[:0] = [str(repo / "bench" / "tests"), str(repo / "bench")]
import _pytest.outcomes as O
spec = importlib.util.spec_from_file_location("t_resp", repo / "bench/tests/test_a_response_is_not_a_ruling_2026-11-09.py")
t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
bdf = t.bdf.__wrapped__() if hasattr(t.bdf, "__wrapped__") else t.bdf.__pytest_wrapped__.obj()
cls = next(c for c in vars(t).values() if isinstance(c, type) and hasattr(c, "test_an_authored_statement_beats_the_derived_one"))
_, rows = t.with_planted(bdf)
print("idents in the queue:", sorted(r["ident"] for r in rows), "| B77 present:", any(r["ident"] == "B77" for r in rows))
def call(label):
    try:
        cls().test_an_authored_statement_beats_the_derived_one(bdf); print(label, "PASSED")
    except O.Skipped as s: print(label, "SKIPPED:", s.msg)
    except AssertionError as a: print(label, "FAILED:", str(a)[:100])
call("as dispatched     :")
orig = bdf.collect
def broken():
    mrb, rs = orig()
    return mrb, [dict(r, owed="") for r in rs]          # the authored still_owed is lost
bdf.collect = broken
call("with the fault in :")
