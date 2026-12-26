# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a5251e2c97e663f43073b500cfb3f2764b100b05c634064cb2032023606868a3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Run TestEveryModelWorksUnderCDSFLAlone::test_every_stand_in_is_given_the_same_text_word_for_word
without pytest, with the SHIPPED or REPAIRED sim_dispatch_shim.py (argv[1]). Dispatches nothing."""
import os, pathlib, sys, types
os.environ.setdefault("CDSFL_UNDER_PYTEST", "1")
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import bench, bench.tools  # noqa: F401
rel = "bench/tools/sim_dispatch_shim.py"
src = HERE / "repaired" / rel if sys.argv[1] == "repaired" else REPO / rel
shim = types.ModuleType("bench.tools.sim_dispatch_shim"); shim.__file__ = str(REPO / rel)
sys.modules[shim.__name__] = shim; bench.tools.sim_dispatch_shim = shim
exec(compile(src.read_text(), str(REPO / rel), "exec"), shim.__dict__)
rel_t = "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py"
T = types.ModuleType("the_tests"); T.__file__ = str(REPO / rel_t)
exec(compile((HERE / "repaired" / rel_t).read_text(), str(REPO / rel_t), "exec"), T.__dict__)
C = T.TestEveryModelWorksUnderCDSFLAlone
try:
    C().test_every_stand_in_is_given_the_same_text_word_for_word((None, shim))
    print("PASSED with", src.relative_to(REPO)); print("1 passed, 0 failed")
except AssertionError as exc:
    print("FAILED with", src.relative_to(REPO), str(exc)[:200]); print("0 passed, 1 failed")
