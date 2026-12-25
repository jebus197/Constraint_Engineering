# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 04a0f2312d3719e619ab7bfde62bf7f59a25183c3179942cd48d49ad6d021044
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER for A1: the new reader hands registry entry C0028's replacement test to finding F013.
Prints FALSIFIED and raises when the defect is present; exits cleanly when it is not."""
import json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import runner_core as rc
rc._log = lambda *a, **k: None
reply = REPO / "bench/logs/study_run1b_2026-10-03_20261003T100439Z/r2_gemini-sim_20261003T113615Z.json"
text = json.loads(reply.read_text(encoding="utf-8"))["response"]
f013 = next(f for f in rc.parse_findings("Gemini-SIM", 2, text) if f.finding_id.endswith("F013"))
code = f013.falsifier_code or ""
own_test = "benchmark_meta" in code            # F013's own claim: criteria lack benchmark_meta
c0028_test = "prescribes_none" in code         # the block written under "**C0028** -- mine"
print("F013 gets its own test:", own_test, "| F013 gets C0028's test:", c0028_test)
if c0028_test and not own_test:
    print("FALSIFIED")
    raise AssertionError("F013 is judged by the replacement test of registry entry C0028")
