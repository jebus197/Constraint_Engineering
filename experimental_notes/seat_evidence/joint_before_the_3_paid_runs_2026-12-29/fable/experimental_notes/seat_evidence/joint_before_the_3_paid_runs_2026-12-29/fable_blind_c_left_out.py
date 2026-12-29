# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 653f6772cae4a82e220f249466db85feef1d0fbd340157027b5bfac59b82ceb7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e44b4cbc47efc0cb3f59905863c53849185d972c048ae8cdcb940518791586e3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""C(a): the list of claims left out is held against the fingerprint in the settings of the run. FALSIFIED where not."""
import os, sys, json, hashlib, tempfile, importlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import score_exam
which = sys.argv[1] if len(sys.argv) > 1 else "tree"
if which == "before":                                   # the scorer as dispatched
    spec = importlib.util.spec_from_file_location("score_exam_before", "/tmp/fable_joint_shadow/score_exam.before.py")
    score_exam = importlib.util.module_from_spec(spec); spec.loader.exec_module(score_exam)

def entry(desc, verdict="CONFIRMED"):
    return {"description": desc, "proposed_fix": "", "severity": 0.8, "falsifier_verdict": verdict, "status": "CLOSED", "open_since_round": 1}

def exam(folder: Path, entries):
    """ZZ-01 and ZZ-02 are planted; ZZ-02 is the claim that can be read in 2 ways. The panel proves ZZ-01 only."""
    run = folder / "exp51_biology_exam_live_20260101T000000Z"; run.mkdir(parents=True)
    (run / "exp51_biology_exam_live_report.json").write_text(json.dumps({
        "experiment": "exp51_biology_exam_live", "target_file": "/staged/BX-14-REF-04.md", "target_hashes": {"1": "this text"},
        "registry": {"entries": entries}}))
    mark = " [specialist:checked_calculation]"
    (run / "specialist_verdicts_r01.json").write_text(json.dumps({"round": 1, "final_verdicts": {f"F-{c}": "CONFIRMED" for c in entries},
        "verdicts": [{"finding_id": f"F-{c}", "canonical_id": c, "cell_type": "CellType.B_CELL", "tool_used": "calc", "verdict": "CONFIRMED",
                      "confidence": 0.85, "evidence": "calculated" + mark} for c in entries]}))
    (run / "completion_signal.json").write_text(json.dumps({"status": "CONVERGED", "reason": "x"}))
    claims = {f"ZZ-{i:02d}": {"truth": i > 2, "why": "x", "verify_tool": "sympy"} for i in range(1, 7)}
    key = folder / "k_answer_key.json"
    key.write_text(json.dumps({"planted_false": ["ZZ-01", "ZZ-02"], "claims": claims, "clusters": {"3": ["ZZ-05", "ZZ-06"]}, "clean_clusters": [3]}))
    return run, key

with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    fixed = t / "fixed_before.json"       # the list fixed before the run: ZZ-02 is left out
    fixed.write_text(json.dumps({"BX-14-REF-04.md": {"sha256": "this text", "claims": ["ZZ-02"], "why": "2 readings"}}))
    after = t / "written_after.json"      # a list written after the run: it leaves out a claim the panel MISSED
    after.write_text(json.dumps({"BX-14-REF-04.md": {"sha256": "this text", "claims": ["ZZ-01"], "why": "2 readings"}}))
    settings = t / "settings" / "exp51_configs"; settings.mkdir(parents=True)
    (settings / "51.json").write_text(json.dumps({"experiment_name": "exp51_biology_exam_live", "_changes": {"changed": {
        "1 claim left out of the score": {"was": None, "now": hashlib.sha256(fixed.read_bytes()).hexdigest(), "why": "x"}}}}))
    if hasattr(score_exam, "_SETTINGS"):
        score_exam._SETTINGS = t / "settings"
    faults = []
    # 1. the right list: the panel proved ZZ-01, ZZ-02 is left out -> passed
    run, key = exam(t / "a", {"C1": entry("ZZ-01 is wrong")})
    out = score_exam.score(run, key, fixed)
    print("1. the list fixed before the run:      passed =", out["pass_mark"]["passed"], "| planted counted:", out["n_planted"])
    # 2. a list written after the run: the panel proved ZZ-02 only and MISSED ZZ-01; the list leaves ZZ-01 out
    run, key = exam(t / "b", {"C2": entry("ZZ-02 is wrong")})
    try:
        out = score_exam.score(run, key, after)
        print("2. a list written after the run:       passed =", out["pass_mark"]["passed"], "| left out:", out["left_out_of_the_score"]["claims"])
        faults.append("a list that is not the one fixed before the run turned a failed exam into passed=%r" % out["pass_mark"]["passed"])
    except SystemExit as e:
        print("2. a list written after the run:      ", str(e)[:150])
    # 3. no list at all, although the settings fix one: the panel proved ZZ-01 and ZZ-02 is not left out
    run, key = exam(t / "c", {"C1": entry("ZZ-01 is wrong")})
    out = score_exam.score(run, key)
    said = out.get("the_list_of_claims_left_out_was_not_given")
    print("3. no list given:                      passed =", out["pass_mark"]["passed"], "| said:", (said or "NOTHING")[:110])
    if not said:
        faults.append("scored without the list that the settings fix, and the result says nothing of it (passed=%r)" % out["pass_mark"]["passed"])
    # 4. an experiment whose settings name no list is scored as before
    run, key = exam(t / "d", {"C1": entry("ZZ-01 is wrong"), "C2": entry("ZZ-02 is wrong")})
    if hasattr(score_exam, "_SETTINGS"):
        score_exam._SETTINGS = t / "nowhere"
    out = score_exam.score(run, key)
    print("4. settings that name no list:         passed =", out["pass_mark"]["passed"], "| said:", out.get("the_list_of_claims_left_out_was_not_given"))
    assert out["pass_mark"]["passed"] is True
    assert not faults, "FALSIFIED: " + "; ".join(faults)
print("held")
