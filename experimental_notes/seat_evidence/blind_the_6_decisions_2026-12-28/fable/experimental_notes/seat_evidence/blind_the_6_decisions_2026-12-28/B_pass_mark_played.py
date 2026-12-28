# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b7eced104bef3d1e6939905eb215b539d0958afb3a99ecf63e7ddcf2a6f1292e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, question B(a): `bench/score_exam.pass_mark` played on records of my own. The real scorer
and the real helpers of its own test file; a made-up key (ZZ-..), no exam text, no answer key.

  P1  an exam that MUST PASS is FAILED: the specialist confirmed both planted faults, and the runner's
      record kept only evidence[:300] (reference_runner_v3.py), which cuts the mark that
      immune_agents.py appends at the END. Prints FALSIFIED while the fault is there.
  P2  an exam passes condition 3 although the specialists' only effect was to CONFIRM the panel's noise.
  P3  condition 2 is called met although a proven finding names no claim at all.
Run: python3 -B experimental_notes/seat_evidence/blind_the_6_decisions_2026-12-28/B_pass_mark_played.py
"""
import importlib.util, json, pathlib, re, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
spec = importlib.util.spec_from_file_location("the_scorer_tests", REPO / "bench/tests/test_score_exam.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
exam = T.TestThePassMark()
MARK = exam.MARK
tmp = pathlib.Path(tempfile.mkdtemp(prefix="fable_B_"))
def folder(name):
    p = tmp / name; p.mkdir(); return p

# the 2 source lines the play rests on, read from the real files
agents = (REPO / "bench/immune_agents.py").read_text(encoding="utf-8")
runner = (REPO / "bench/reference_runner_v3.py").read_text(encoding="utf-8")
appended = 'v.evidence += f" [specialist:{tool_name}]"' in agents
kept = re.search(r'"evidence": \(getattr\(_v, "evidence", ""\) or ""\)\[:(\d+)\]', runner)
print(f"immune_agents appends the mark at the end: {appended}; the runner's record keeps evidence[:{kept and kept.group(1)}]")

def record(evidence):                       # what the runner writes for a specialist's evidence
    limit = int(kept.group(1)) if kept else None
    return (evidence + MARK)[:limit]

# P1 ------------------------------------------------------------------------------------------
long = "units compared: " + "the left side carries kg m s^-2 and the right side kg m^2 s^-2; " * 5
assert len(long) > 300
run = folder("P1")
everything = {"C1": T._entry("ZZ-01 is wrong"), "C2": T._entry("ZZ-02 is wrong"),
              "C3": T._entry("ZZ-05 is wrong", verdict="REFUTED")}
rundir = T._make_run(run, everything)
key = T._make_key(run, planted=["ZZ-01", "ZZ-02"])
key.write_text(json.dumps({**json.loads(key.read_text()), "clean_clusters": [3], "clusters": {"3": ["ZZ-08", "ZZ-09"]}}))
rows = [("C1", "CONFIRMED", 0.85, "units compared"), ("C2", "CONFIRMED", 0.85, long), ("C3", "REJECTED", 0.9, "units compared")]
(rundir / "specialist_verdicts_r01.json").write_text(json.dumps({
    "round": 1, "final_verdicts": {f"F-{c}": v for c, v, _, _ in rows},
    "verdicts": [{"finding_id": f"F-{c}", "canonical_id": c, "cell_type": "CellType.B_CELL", "tool_used": "pint",
                  "verdict": v, "confidence": sure, "evidence": record(text)} for c, v, sure, text in rows]}))
got = T.score_exam.score(rundir, key)["pass_mark"]
print("P1 passed:", got["passed"], "| recall met:", got["attributed_recall"]["met"],
      "| found but not credited:", got["attributed_recall"]["found_but_not_credited_to_a_specialist"])
p1 = got["passed"] is False
print("P1", "FALSIFIED: a specialist confirmed every planted fault with a test that proves it, and the exam is FAILED "
      "because its mark was cut from the record" if p1 else "not reproduced: the exam is " + str(got["passed"]))

# P2 ------------------------------------------------------------------------------------------
rows = [(c, "CONFIRMED", 0.85, m) for c in ("C1", "C2") for m in ("", MARK)]
rows += [("C3", "REJECTED", 0.6, ""), ("C3", "CONFIRMED", 0.95, MARK)]       # the panel's cell rejects the noise, the specialist confirms it
decided = T.score_exam._decided(
    [{"finding_id": f"F-{c}", "canonical_id": c, "cell_type": "CellType.B_CELL", "tool_used": "pint", "verdict": v,
      "confidence": s, "evidence": "units compared" + m} for c, v, s, m in rows], ["F-C1", "F-C2", "F-C3"])
got = exam._exam(folder("P2"), rows=rows, decided=decided)
print("P2 the cells decide:", decided, "\n   passed:", got["passed"], "| condition 3 met:", got["decision_change"]["met"],
      "| changed:", got["decision_change"]["changed"])

# P3 ------------------------------------------------------------------------------------------
got = exam._exam(folder("P3"), entries={"C4": T._entry("the 2nd law is misapplied in the paragraph on the pendulum")})
full = T.score_exam.score(tmp / "P3" / "run" if (tmp / "P3" / "run").is_dir() else next(p for p in (tmp / "P3").iterdir() if p.is_dir()),
                          next((tmp / "P3").glob("*.json")))
print("P3 passed:", got["passed"], "| condition 2 met:", got["non_distortion"]["met"],
      "| proven findings that joined to no claim:", [u["finding"] for u in full["findings_that_joined_to_no_claim"] if u["verdict"] == "CONFIRMED"])
sys.exit(1 if p1 else 0)
