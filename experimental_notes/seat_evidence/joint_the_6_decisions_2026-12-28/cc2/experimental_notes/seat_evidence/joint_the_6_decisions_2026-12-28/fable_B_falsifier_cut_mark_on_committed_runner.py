# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 59019628e4d00420e1a27b5f143cf50896f6cc0108231dd1d90a3c331af1aa33
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d5e72edc88b6091d86b2e505ab8e3681a873772d7164c5048b3b53867138ea72
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# FALSIFIER: an exam whose 2 planted faults a specialist CONFIRMED, each with a test that fired, must not be FAILED.
# Imports the real scorer (path as argument, default bench/score_exam.py) and the real builders of its test file.
import importlib.util, json, os, pathlib, re, sys, tempfile
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
REPO = pathlib.Path(__file__).resolve().parents[3]
scorer = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "bench/score_exam.py"
sys.path[:0] = [str(scorer.parent), str(REPO / "bench"), str(REPO)]
import score_exam                                               # the file under review
spec = importlib.util.spec_from_file_location("t", REPO / "bench/tests/test_score_exam.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
kept = int(re.search(r'"evidence": \(getattr\(_v, "evidence", ""\) or ""\)\[:(\d+)\]',
                     pathlib.Path("/tmp/cc2_joint_C/tree/bench/reference_runner_v3.py").read_text(encoding="utf-8")).group(1))
if 'v.evidence += f" [specialist:{tool_name}]"' not in (REPO / "bench/immune_agents.py").read_text(encoding="utf-8"):
    print("the mark is no longer appended at the end of the evidence: this falsifier's premise is gone"); sys.exit(0)
tmp = pathlib.Path(tempfile.mkdtemp())
run = T._make_run(tmp, {"C1": T._entry("ZZ-01 is wrong"), "C2": T._entry("ZZ-02 is wrong")})
key = T._make_key(tmp, planted=["ZZ-01", "ZZ-02"])
key.write_text(json.dumps({**json.loads(key.read_text()), "clean_clusters": [3], "clusters": {"3": ["ZZ-08", "ZZ-09"]}}))
said = {"C1": "units compared", "C2": "units compared: " + "kg m s^-2 on the left, kg m^2 s^-2 on the right; " * 7}
(run / "specialist_verdicts_r01.json").write_text(json.dumps({"round": 1, "final_verdicts": {"F-C1": "CONFIRMED", "F-C2": "CONFIRMED"},
    "verdicts": [{"finding_id": f"F-{c}", "canonical_id": c, "cell_type": "CellType.B_CELL", "tool_used": "pint", "verdict": "CONFIRMED",
                  "confidence": 0.85, "evidence": (text + " [specialist:pint]")[:kept]} for c, text in said.items()]}))
mark = score_exam.score(run, key)["pass_mark"]
print("passed:", mark["passed"], "| recall:", mark["attributed_recall"])
if mark["attributed_recall"]["met"] is False and mark["attributed_recall"]["not_found"] == []:
    print("FALSIFIED")                                          # both faults found, both CONFIRMED by a specialist, recall failed
