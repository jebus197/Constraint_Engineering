# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4cca21582eb658893b3a113bb7cdceb76e799a4bd6ebbf7af324ad99cf56d9f3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER, Question A(c): a model's vote still reaches CLOSED, recorded as a tool's.

Path: `_verification_step` CONFIRM vote (now adjudicator="model") -> CORROBORATED ->
`_update_finding_statuses` runs the Bugzilla close-the-loop on CORROBORATED ->
ruff/mypy/bandit PASS -> bugzilla_verified -> `_exec_backed` -> CLOSED, adjudicator="tool".
No test of the finding ever ran. Prints FALSIFIED when the vote-only finding ends CLOSED.
Real code throughout: the registry, the status update and the real attempt_close.
"""
import os, sys, tempfile, pathlib, types
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="cc2_shadow_"))
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import reference_runner_v3 as rr

scratch = pathlib.Path(tempfile.mkdtemp(prefix="cc2_bz_"))
target = scratch / "target_mod.py"
target.write_text('"""A target."""\n\n\ndef add(a: int, b: int) -> int:\n    """Add."""\n    return a - b\n',
                  encoding="utf-8")
reg = rr.FindingRegistry()
reg.entries["C0001"] = {
    "canonical_id": "C0001", "status": "OPEN", "severity": 0.4, "source_model": "Codex",
    "description": "add subtracts", "verdicts": [], "occasions": [],
    "proposed_fix": f"<<<< SEARCH {target}\n    return a - b\n==== REPLACE\n    return a + b\n>>>>",
    "target_file": str(target), "falsifier_code": "", "falsifier_verdict": None,
    "last_status_change_round": 0,
}
# 1. the vote, exactly as _verification_step now records it
reg.resolve("C0001", "CONFIRMED", 1, evidence="CC2v:CONFIRM 0.9: looks right",
            mechanism="cc2v_vote", adjudicator="model")
after_vote = reg.entries["C0001"]["status"]
# 2. the next status update (cfg=None: no test_cmd, efficacy off -- the shipped default)
rr._update_finding_statuses(reg, 2, None)
e = reg.entries["C0001"]
print("after vote:", after_vote, "| after update:", e["status"],
      "| adjudicator:", e.get("status_adjudicator"), "| mechanism:", e.get("status_mechanism"),
      "| falsifier_verdict:", e.get("falsifier_verdict"))
if after_vote == "CORROBORATED" and e["status"] == "CLOSED" and e.get("status_adjudicator") == "tool":
    print("FALSIFIED: a finding that only a model's vote supports is CLOSED with a tool's authority")
