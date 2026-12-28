# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 510f40c38e8832cfec0ebd003dbf5af2264fd654a44d66514a92df96d7b0711a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat cc2, joint 2026-12-28, question B. 3 made-up exams through the real bench/score_exam.py::pass_mark,
built with the test file's own helper, each judged by 3 readings of condition 3:

  LIT  the ratified words read literally: "baseline noise exists" = the panel raised noise; then
       ">=1 attributed decision-change" of ANY finding.
  R2   "baseline noise" = noise the cells let through WITHOUT the specialists; then >=1 noise finding lowered.
  CODE what the amendment text and pass_mark do: noise let through WITH or WITHOUT them; then >=1 noise lowered.

  python3 -B readings_played.py
"""
import importlib.util, json, os, pathlib, sys, tempfile
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
spec = importlib.util.spec_from_file_location("t", REPO / "bench/tests/test_score_exam.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
M = T.TestThePassMark.MARK
X = T.TestThePassMark()

def exam(rows, extra_rows):
    d = pathlib.Path(tempfile.mkdtemp())
    mark = X._exam(d, rows=rows)
    # add rows of a NON-specialist cell (no mark) to the same round, and replay the record
    f = next(d.glob("*/specialist_verdicts_r01.json"))
    log = json.loads(f.read_text())
    for c, v, sure in extra_rows:
        log["verdicts"].append({"finding_id": f"F-{c}", "canonical_id": c, "cell_type": "CellType.NK_CELL",
                                "tool_used": "none", "verdict": v, "confidence": sure, "evidence": "other cell"})
    sys.path.insert(0, str(REPO / "bench"))
    import score_exam
    log["final_verdicts"] = score_exam._decided(log["verdicts"], [r["finding_id"] for r in log["verdicts"]])
    log["final_verdicts"] = {k: log["final_verdicts"][k] for k in dict.fromkeys(r["finding_id"] for r in log["verdicts"])}
    f.write_text(json.dumps(log))
    without = score_exam._decided([r for r in log["verdicts"] if M not in r["evidence"]], log["final_verdicts"])
    key = d / "k_answer_key.json"
    out = score_exam.score(next(p for p in d.iterdir() if p.is_dir()), key)["pass_mark"]
    return out, log["final_verdicts"], without

cases = {
  "1 noise raised, other cells stop it, specialists change nothing":
      ([("C1", "CONFIRMED", .85, M), ("C2", "CONFIRMED", .85, M), ("C3", "REJECTED", .9, M)],
       [("C1", "CONFIRMED", .95), ("C2", "CONFIRMED", .95), ("C3", "REJECTED", .95)]),
  "2 other cells stop the noise, a specialist lets it through":
      ([("C1", "CONFIRMED", .85, M), ("C2", "CONFIRMED", .85, M), ("C3", "CONFIRMED", .95, M)],
       [("C3", "REJECTED", .6)]),
  "3 noise gets past both ways; specialists only confirm the planted":
      ([("C1", "CONFIRMED", .85, M), ("C2", "CONFIRMED", .85, M)],
       [("C3", "CONFIRMED", .95)]),
}
for name, (rows, extra) in cases.items():
    out, stored, without = exam(rows, extra)
    noise_raised = True
    got_past_without = without.get("F-C3") not in ("REJECTED", "DUPLICATE")
    any_change = any(without[k] != stored[k] for k in stored)
    noise_lowered = T.score_exam._LETS_THROUGH[stored["F-C3"]] < T.score_exam._LETS_THROUGH[without["F-C3"]]
    got_past_with = stored["F-C3"] not in ("REJECTED", "DUPLICATE")
    lit = (not noise_raised) or any_change
    r2 = (not got_past_without) or noise_lowered
    code = (not (got_past_without or got_past_with)) or noise_lowered
    print(f"{name}\n   with {stored}\n   without {without}\n   LIT {lit}  R2 {r2}  CODE-by-hand {code}  "
          f"pass_mark condition 3 {out['decision_change']['met']}, passed {out['passed']}")
