# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 88d3784f4c3b78f7862c77994157becb6fe808e55311a4f5aec55c2762e15317
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, joint round 2026-12-28, question B: `bench/score_exam.pass_mark` played on made-up records.

The real scorer (or the file named as argument 1) and the helpers of its own test file; a made-up key (ZZ-..),
no exam text and no answer key.
  X1  SHOULD FAIL BY THE RATIFIED WORDS, PASSES: the panel yields noise, the check for repeats calls it a
      repeat, a specialist CONFIRMS it, and no specialist changes any decision.
  X1b the same with 5 noise findings that accuse 5 different true claims, specialists silent.
  X2  SHOULD PASS, FAILS: both planted faults proven and credited, no noise; 1 more finding names no claim
      (the 2nd planted fault said in other words) and is left UNCERTAIN by the cells.
Run: python3 -B experimental_notes/seat_evidence/joint_the_6_decisions_2026-12-28/B_pass_mark/B_plays.py [score_exam.py]
"""
import importlib.util, os, pathlib, sys, tempfile
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="fable_shadow_"))
REPO = pathlib.Path(__file__).resolve().parents[4]
scorer = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / "bench/score_exam.py"
sys.path[:0] = [str(scorer.parent), str(REPO / "bench"), str(REPO)]
import score_exam                                                     # the file under review
assert pathlib.Path(score_exam.__file__).resolve() == scorer, score_exam.__file__
spec = importlib.util.spec_from_file_location("the_scorer_tests", REPO / "bench/tests/test_score_exam.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
assert T.score_exam is score_exam
exam = T.TestThePassMark()
MARK = exam.MARK
tmp = pathlib.Path(tempfile.mkdtemp(prefix="fable_B_"))


def folder(name):
    p = tmp / name; p.mkdir(); return p


def decide(rows):
    as_rows = [{"finding_id": f"F-{c}", "canonical_id": c, "cell_type": "CellType.B_CELL", "tool_used": "pint",
                "verdict": v, "confidence": s, "evidence": "units compared" + m} for c, v, s, m in rows]
    return score_exam._decided(as_rows, list(dict.fromkeys(f"F-{c}" for c, *_ in rows)))


def show(name, got):
    c = got["decision_change"]
    print(f"{name} passed: {got['passed']} | 1: {got['attributed_recall']['met']} | 2: {got['non_distortion']['met']} | "
          f"3: {c['met']} | noise: {c['findings_that_are_noise']} | got past: {c['noise_that_got_past_the_cells']} | "
          f"filtered: {c['filtered']} | changed: {c['changed']} | not known: "
          f"{c.get('findings_that_accuse_no_claim_and_got_past', '-')}")
    return got


credited = [(c, "CONFIRMED", 0.85, MARK) for c in ("C1", "C2")]
# X1: the panel's noise C3 (ZZ-05, a true claim), called a repeat; the specialist CONFIRMS the noise.
rows = credited + [("C3", "DUPLICATE", 0.6, ""), ("C3", "CONFIRMED", 0.95, MARK)]
x1 = show("X1 ", exam._exam(folder("X1"), rows=rows, decided=decide(rows)))
# X1b: 5 noise findings against 5 true claims, each called a repeat, the specialists say nothing on them.
more = {f"C{n}": T._entry(f"ZZ-0{n} is wrong", verdict="REFUTED") for n in (4, 5, 6, 7)}
rows = credited + [(c, "DUPLICATE", 0.6, "") for c in ("C3", *more)]
x1b = show("X1b", exam._exam(folder("X1b"), entries=more, rows=rows, decided=decide(rows)))
# X2: no noise at all; C4 says the 2nd planted fault in other words and names no claim.
rows = credited + [("C4", "UNCERTAIN", 0.6, "")]
x2 = show("X2 ", exam._exam(folder("X2"), rows=rows, decided=decide(rows), entries={
    "C3": None, "C4": T._entry("the momentum balance in the 2nd worked example drops a term", verdict="REFUTED")}))
# the control: the same exam without C4 is passed
rows = credited
show("X2c", exam._exam(folder("X2c"), rows=rows, decided=decide(rows), entries={"C3": None}))
if x1["passed"] is True and x1["decision_change"]["changed"] == []:
    print("X1  NOTE: noise exists, 0 decisions changed by a specialist, a specialist confirmed the noise: passed")
if x2["passed"] is False and x2["decision_change"]["met"] is False:
    print("FALSIFIED: X2, an exam with no noise is FAILED on condition 3 because 1 finding names no claim")
