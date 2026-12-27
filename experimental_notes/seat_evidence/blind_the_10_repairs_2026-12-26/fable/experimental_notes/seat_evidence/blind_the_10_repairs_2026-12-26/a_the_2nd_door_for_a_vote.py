# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f43b215a4d88f87be5c157e3512fc675b5b47ae9b7e9417e329f5900dac95845
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(c): can a finding that only a model's vote supports still be CLOSED "by a tool" because its
repair passes ruff, mypy and bandit?

The REAL registry and the REAL `_update_finding_statuses` of bench/reference_runner_v3.py, on a
small file of its own. The finding has NO test. It gets the vote exactly as `_verification_step`
records it since 2026-12-26 (a model's word, which lands as CORROBORATED). Then 1 reconciliation.
FALSIFIED where the finding ends CLOSED: nothing ever showed the fault, and the record names a
tool as the one that settled it. Exits cleanly where it stays unproven.
Run: CDSFL_SHADOW_LOG_DIR=/tmp/fable_shadow python3 <this file>"""
import os, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_shadow")
import bench.reference_runner_v3 as R
from bench.dm._types import Finding

here = pathlib.Path(tempfile.mkdtemp(prefix="fable_door_"))
target = here / "small.py"
target.write_text('"""A small module."""\n\n\ndef clamp(x: int, lo: int, hi: int) -> int:\n'
                  '    """Keep x between lo and hi."""\n    return max(lo, min(x, hi))\n')
fix = (f"<<<< SEARCH {target}\n    return max(lo, min(x, hi))\n==== REPLACE\n"
       f"    return min(hi, max(lo, x))\n>>>>")

reg = R.FindingRegistry()
cid = reg.register(Finding(finding_id="f1", model_id="M1", round_idx=0, flaw_class=2, severity=0.9,
                           abstraction_index=0.5, description="clamp orders its bounds wrongly",
                           proposed_fix=fix), "M1")
e = reg.entries[cid]
e["target_file"] = str(target)
assert not e.get("falsifier_code") and e.get("falsifier_verdict") != "CONFIRMED", "setup: it has a test"
# the vote, as `_verification_step` writes it
reg.resolve(cid, "CONFIRMED", 1, evidence="CC2v:CONFIRM 0.9: plausible", mechanism="cc2v_vote",
            adjudicator="model")
assert e["status"] == "CORROBORATED", f"setup: the vote landed as {e['status']}"
for round_idx in (2, 3):
    R._update_finding_statuses(reg, round_idx, None)
print(f"status {e['status']} | falsifier_verdict {e.get('falsifier_verdict')} | "
      f"bugzilla_attempted {e.get('bugzilla_attempted')} | bugzilla_verified {e.get('bugzilla_verified')} | "
      f"status_adjudicator {e.get('status_adjudicator')} | mechanism {e.get('status_mechanism')}")
if e["status"] == "CLOSED":
    print("FALSIFIED: 1 model's vote and a repair that passes the style checks closed a finding "
          "that no test ever showed")
