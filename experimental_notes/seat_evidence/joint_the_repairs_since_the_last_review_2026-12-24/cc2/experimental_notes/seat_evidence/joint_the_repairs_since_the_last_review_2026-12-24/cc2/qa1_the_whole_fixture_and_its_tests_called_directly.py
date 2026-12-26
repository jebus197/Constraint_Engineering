# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b0786cddf2fd6afa620e2bcc25b0ec5ac5c2c46e01b0d80937a8fcbef8c9ae0c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls the module fixture `played` of test_a_simulated_run_can_be_resumed_2026-11-08.py directly
(no pytest), times it, then calls every test that takes only `played`. Measures whether the 2 plays
added by seat cc2 keep the fixture well inside the 300 s per-test limit and break no sibling test.
usage: python3 qa1_the_whole_fixture_and_its_tests_called_directly.py REPO"""
import importlib.util, pathlib, sys, tempfile, time
repo = pathlib.Path(sys.argv[1]); sys.path[:0] = [str(repo / "bench" / "tests"), str(repo / "bench"), str(repo)]
import _pytest.outcomes as O
spec = importlib.util.spec_from_file_location("t_res", repo / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py")
t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
class Factory:
    def mktemp(self, name): return pathlib.Path(tempfile.mkdtemp(prefix=f"cc2_{name}_"))
fn = t.played.__wrapped__ if hasattr(t.played, "__wrapped__") else t.played.__pytest_wrapped__.obj
t0 = time.time(); played = fn(Factory()); took = time.time() - t0
print(f"fixture `played` took {took:.1f} s")
counts = {"PASSED": 0, "FAILED": 0, "SKIPPED": 0, "other fixtures": 0}
for cname, cls in vars(t).items():
    if not (isinstance(cls, type) and cname.startswith("Test")): continue
    for m in sorted(n for n in dir(cls) if n.startswith("test_")):
        f = getattr(cls(), m); code = f.__code__
        if code.co_varnames[1:code.co_argcount] != ("played",):
            counts["other fixtures"] += 1; continue
        try: f(played); counts["PASSED"] += 1; print("PASSED ", cname, m)
        except O.Skipped as s: counts["SKIPPED"] += 1; print("SKIPPED", cname, m, s.msg)
        except Exception as e: counts["FAILED"] += 1; print("FAILED ", cname, m, type(e).__name__, str(e)[:300])
print(counts)
