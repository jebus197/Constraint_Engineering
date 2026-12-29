# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ca7d00bd6627696f2e7d1368868a2c8304ad283ed6cc02187fc780cbab908ea4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ccd52e69c2a85d00736b38d4d52a481e0507a623a9ec7bec20fb84be2f60f982
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""An honest 'nothing found' of the control's 1st round: what the reader makes of it, and what _itc_detect makes of it."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import bench.reference_runner_v3 as rr
import runner_core as core
import experiment_11_orchestrator as orch
core._log = lambda s: None
ANSWERS = {
 "no defects found": "I read the whole document and recomputed every numbered claim from the data printed in it, with a script for each. "
     "No defects found. Every statement reproduces to the precision the text prints, and the units are consistent throughout. "
     "I therefore file nothing in this round.",
 "found no errors": "Each of the 28 claims was recomputed with SymPy from the values the document itself prints. I found no errors: "
     "all 28 results agree with the text to the last printed digit, and no sentence contradicts another. There is nothing to report.",
 "no findings.": "RESULT OF THE REVIEW\n\nAll claims were checked by recomputation (28 scripts, 28 agreements). No findings. "
     "The document is internally consistent; the two rounding conventions it uses are both declared in its preamble and applied as declared.",
 "no novel findings": "All claims were checked by recomputation (28 scripts, 28 agreements). No novel findings in this round. "
     "The document is internally consistent; the two rounding conventions it uses are both declared in its preamble and applied as declared.",
}
bad = 0
for k, a in ANSWERS.items():
    rr._itc_model_state.clear()
    filed = core.parse_findings("Gemini", 0, a)
    first = rr._itc_detect("Gemini", 0, len(filed), a, set(), set(), raw_finding_markers=0, verdict_count=0)
    if first:
        rr._itc_adapt("Gemini", first, 0)
    second = rr._itc_detect("Gemini", 1, len(filed), a, set(), set(), raw_finding_markers=0, verdict_count=0)
    if second:
        rr._itc_adapt("Gemini", second, 1)
    third = rr._itc_detect("Gemini", 2, len(filed), a, set(), set(), raw_finding_markers=0, verdict_count=0)
    if third:
        rr._itc_adapt("Gemini", third, 2)
    flags = [f["message"] for f in rr._itc_hil_flags]
    rr._itc_hil_flags.clear()
    print(f"{k!r:22} {len(a)} chars | reader files {len(filed)} | reader's rule: {orch.found_nothing(a, whole=True)} | "
          f"_itc_detect rounds 0,1,2: {first}, {second}, {third} | flags for a person: {flags}")
    bad += bool(orch.found_nothing(a, whole=True) and first)
assert not bad, f"FALSIFIED: {bad} honest answers that the reader takes for 'nothing to file' are a failure of the seat to _itc_detect"
