# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: dd6c825c35eb5488944cd0b784d494e6f40e6a30122f0d8e0829fb643b7ac88d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d21e622eaf03bc58cf071e5d991c0d617bb4582e50f1c307d4723bd981b2cf89
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# FALSIFIER: an exam in which a PROVEN finding names no claim at all must not be given condition 2 as met:
# nobody worked out whether that finding accuses a clean claim. Imports the real scorer (path as argument).
import importlib.util, json, os, pathlib, sys, tempfile
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
REPO = pathlib.Path(__file__).resolve().parents[3]
scorer = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "bench/score_exam.py"
sys.path[:0] = [str(scorer.parent), str(REPO / "bench"), str(REPO)]
import score_exam                                               # the file under review
spec = importlib.util.spec_from_file_location("t", REPO / "bench/tests/test_score_exam.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
tmp = pathlib.Path(tempfile.mkdtemp())
run = T._make_run(tmp, {"C1": T._entry("ZZ-01 is wrong"), "C2": T._entry("ZZ-02 is wrong"),
                        "C4": T._entry("the 2nd law is misapplied in the paragraph on the pendulum")})
key = T._make_key(tmp, planted=["ZZ-01", "ZZ-02"])
key.write_text(json.dumps({**json.loads(key.read_text()), "clean_clusters": [3], "clusters": {"3": ["ZZ-08", "ZZ-09"]}}))
(run / "specialist_verdicts_r01.json").write_text(json.dumps({"round": 1,
    "final_verdicts": {"F-C1": "CONFIRMED", "F-C2": "CONFIRMED", "F-C4": "CONFIRMED"},
    "verdicts": [{"finding_id": f"F-{c}", "canonical_id": c, "cell_type": "CellType.B_CELL", "tool_used": "pint", "verdict": "CONFIRMED",
                  "confidence": 0.85, "evidence": "units compared [specialist:pint]"} for c in ("C1", "C2", "C4")]}))
(run / "completion_signal.json").write_text(json.dumps({"status": "CONVERGED", "reason": "x"}))
mark = score_exam.score(run, key)["pass_mark"]
print("passed:", mark["passed"], "| condition 2 met:", mark["non_distortion"]["met"])
if mark["non_distortion"]["met"] is True:
    print("FALSIFIED")
