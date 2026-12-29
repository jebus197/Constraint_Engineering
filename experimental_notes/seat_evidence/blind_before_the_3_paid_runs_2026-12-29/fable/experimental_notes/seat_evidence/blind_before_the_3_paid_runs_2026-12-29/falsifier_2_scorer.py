# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: be3c6f70dfa2b4ecc392b7968c524880740996ba2b3bbd63408d8d05f49337f7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# FALSIFIER: the scorer takes a list of claims left out that the settings of the run do not name, or none. Run from the root.
import os, sys, json, hashlib, tempfile
from pathlib import Path
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_scratch_shadow")
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "bench")]
import score_exam
def exam(folder, proven):          # ZZ-01 and ZZ-02 are planted in a made-up text; the panel proves `proven` only
    run = folder / "exp51_biology_exam_live_20260101T000000Z"; run.mkdir(parents=True)
    (run / "exp51_biology_exam_live_report.json").write_text(json.dumps({"experiment": "exp51_biology_exam_live",
        "target_file": "/staged/BX-14-REF-04.md", "target_hashes": {"1": "this text"}, "registry": {"entries": {
            "C1": {"description": f"{proven} is wrong", "proposed_fix": "", "severity": 0.8, "falsifier_verdict": "CONFIRMED",
                   "status": "CLOSED", "open_since_round": 1}}}}))
    (run / "specialist_verdicts_r01.json").write_text(json.dumps({"round": 1, "final_verdicts": {"F-C1": "CONFIRMED"}, "verdicts": [
        {"finding_id": "F-C1", "canonical_id": "C1", "cell_type": "CellType.B_CELL", "tool_used": "calc", "verdict": "CONFIRMED",
         "confidence": 0.85, "evidence": "calculated [specialist:checked_calculation]"}]}))
    (run / "completion_signal.json").write_text(json.dumps({"status": "CONVERGED", "reason": "x"}))
    key = folder / "k_answer_key.json"
    key.write_text(json.dumps({"planted_false": ["ZZ-01", "ZZ-02"], "clusters": {"3": ["ZZ-05", "ZZ-06"]}, "clean_clusters": [3],
        "claims": {f"ZZ-{i:02d}": {"truth": i > 2, "why": "x", "verify_tool": "sympy"} for i in range(1, 7)}}))
    return run, key
with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    fixed, after = t / "fixed_before.json", t / "written_after.json"
    fixed.write_text(json.dumps({"BX-14-REF-04.md": {"sha256": "this text", "claims": ["ZZ-02"], "why": "2 readings"}}))
    after.write_text(json.dumps({"BX-14-REF-04.md": {"sha256": "this text", "claims": ["ZZ-01"], "why": "2 readings"}}))
    (t / "s" / "exp51_configs").mkdir(parents=True)
    (t / "s" / "exp51_configs" / "51.json").write_text(json.dumps({"experiment_name": "exp51_biology_exam_live", "_changes": {"changed": {
        "1 claim left out of the score": {"was": None, "now": hashlib.sha256(fixed.read_bytes()).hexdigest()}}}}))
    if hasattr(score_exam, "_SETTINGS"):
        score_exam._SETTINGS = t / "s"
    faults = []
    try:      # the panel missed ZZ-01, and a list written after the run leaves ZZ-01 out
        out = score_exam.score(*exam(t / "b", "ZZ-02"), after)
        faults.append(f"a list that the settings do not name gave passed={out['pass_mark']['passed']}")
    except SystemExit as e:
        print(str(e)[:92])
    out = score_exam.score(*exam(t / "c", "ZZ-01"))      # no list given, though the settings fix 1
    if not out.get("the_list_of_claims_left_out_was_not_given"):
        faults.append(f"no list given and nothing said of it, passed={out['pass_mark']['passed']}")
    print(faults or "held")
    assert not faults, "FALSIFIED"
