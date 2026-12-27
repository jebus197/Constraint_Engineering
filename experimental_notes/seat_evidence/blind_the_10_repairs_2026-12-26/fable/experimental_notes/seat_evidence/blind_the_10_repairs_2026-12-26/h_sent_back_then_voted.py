# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9f29adc6bc24c25e9c269d2ceaf632c8424f3d180edf6a9b36497622bc811b8f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""H(a)/(d): a test that was SENT BACK because it can only say yes (repair A), then a CONFIRM
vote of CC2v on the same finding (repair A, the vote), then the list for a person (repair F).

The REAL `cannot_say_no`, registry, `resolve` and `findings_for_a_person`. The vote is passed as
`_verification_step` passes it: as a tool's where the finding's verdict is ERROR. FALSIFIED where
the reason the person is given says that the test never ran, although it ran and was sent back.
Exits cleanly otherwise. Run: CDSFL_SHADOW_LOG_DIR=/tmp/fable_shadow python3 <this file>"""
import os, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_shadow")
import bench.reference_runner_v3 as R
from bench.falsifier_verify import cannot_say_no
from bench.dm._types import Finding

test = "x = 1\nassert x == 2, 'the sum is wrong'\nprint('FALSIFIED: the sum is wrong')\n"
why = cannot_say_no(test)
assert why, "setup: this test is not of the form that is sent back"
reg = R.FindingRegistry()
cid = reg.register(Finding(finding_id="f1", model_id="M1", round_idx=0, flaw_class=2, severity=0.8,
                           abstraction_index=0.5, description="the sum is wrong",
                           falsifier_code=test), "M1")
e = reg.entries[cid]
e["falsifier_code"], e["falsifier_verdict"] = test, "ERROR"      # what `reverify_falsifier` returns for it
assert e["falsifier_verdict"] in R.EQUIPMENT_FAILURE_VERDICTS
reg.resolve(cid, "CONFIRMED", 1, evidence="CC2v:CONFIRM 0.9: reproduced", mechanism="cc2v_vote",
            adjudicator="tool")                                   # as `_verification_step` calls it
print("status:", e["status"], "| hil_escalated:", e.get("hil_escalated"), "| escalated:", e.get("escalated"))
print("hil_reason:", e.get("hil_reason"))
rows = [w for w in R.findings_for_a_person(reg) if w["finding"] == cid]
print("the list for a person:", rows)
print("what the author is told:", [l[:110] for l in R._rejection_lines(e)])
said = " ".join(str(w["message"]) for w in rows).lower()
if rows and ("never ran" in said or "did not run" in said or "not run" in said):
    print("FALSIFIED: the person is told that the test never ran; it ran, and was sent back because", why)
