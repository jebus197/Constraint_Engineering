# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a8ccf59467f6cdf22e62e40d330440fb7f97bdd45b9e4521914e911d9f98ec76
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
import importlib.util, os, pathlib, sys, tempfile
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
REPO = pathlib.Path(__file__).resolve().parents[4]
scorer = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / "bench/score_exam.py"
sys.path[:0] = [str(scorer.parent), str(REPO / "bench"), str(REPO)]
import score_exam                                               # the file under review
spec = importlib.util.spec_from_file_location("t", REPO / "bench/tests/test_score_exam.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
if T.score_exam is not score_exam:
    print("the test file's helpers did not take the scorer under review: nothing shown"); sys.exit(0)
exam = T.TestThePassMark()
# both planted faults proven and credited to a specialist; NO noise; C4 says the 2nd planted fault in other
# words and names no claim, and the cells leave it UNCERTAIN, with the specialists and without
rows = [(c, "CONFIRMED", 0.85, exam.MARK) for c in ("C1", "C2")] + [("C4", "UNCERTAIN", 0.9, "")]
got = exam._exam(pathlib.Path(tempfile.mkdtemp()), rows=rows,
                 decided={"F-C1": "CONFIRMED", "F-C2": "CONFIRMED", "F-C4": "UNCERTAIN"},
                 entries={"C3": None, "C4": T._entry("the momentum balance in the 2nd worked example drops a term",
                                                     verdict="REFUTED")})
change = got["decision_change"]
print("passed:", got["passed"], "| condition 3 met:", change["met"], "| replay differs:", change["replay_differs_from_the_record"])
if got["passed"] is False and change["met"] is False and not change["replay_differs_from_the_record"]:
    print("FALSIFIED")
