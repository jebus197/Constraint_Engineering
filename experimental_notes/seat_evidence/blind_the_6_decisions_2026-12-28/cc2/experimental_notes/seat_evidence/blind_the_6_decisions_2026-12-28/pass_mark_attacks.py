# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 700087062f9202c5b9dfaf8cc7861846443e6fd8927b6b557df673f898321acd
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat cc2, question B: plays bench/score_exam.py:pass_mark on made-up runs and a made-up key,
built with bench/tests/test_score_exam.py's own helpers (no archive, no answer key opened)."""
import importlib.util, json, os, pathlib, sys, tempfile
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="cc2_shadow_"))
REPO = pathlib.Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("tse", REPO / "bench/tests/test_score_exam.py")
t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
T = t.TestThePassMark(); M = T.MARK
def exam(**kw):
    d = pathlib.Path(tempfile.mkdtemp(prefix="cc2_pm_"))
    return T._exam(d, **kw)
# P1: the noise C3 is rejected by a cell that is NOT a specialist; the specialists change only the
#     decisions on the 2 planted faults. No noise is filtered by any specialist.
m = exam(rows=[("C1", "CONFIRMED", 0.85, M), ("C2", "CONFIRMED", 0.85, M), ("C3", "REJECTED", 0.9, "")])
print("P1 noise untouched by any specialist: passed =", m["passed"], "| condition 3 met =",
      m["decision_change"]["met"], "| changed =", m["decision_change"]["changed"])
# P2: the specialists turn the noise from REJECTED (by the other cells) into CONFIRMED: worse, still a change
m = exam(rows=[("C1", "CONFIRMED", 0.85, M), ("C2", "CONFIRMED", 0.85, M), ("C3", "REJECTED", 0.9, ""),
               ("C3", "CONFIRMED", 0.95, M)])
print("P2 a specialist confirms the noise:     passed =", m["passed"], "| condition 3 met =",
      m["decision_change"]["met"], "| changed =", m["decision_change"]["changed"])
