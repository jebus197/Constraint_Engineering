# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e38ce81c2828dfc532029816ee7e80c4e0d860f849d6a348d036f5c6b06ef8ac
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A test that routing brings is not asked of the discrimination control: the close comes
before the falsifier gate returns to the finding, and the gate passes a CLOSED finding by.

The target, the corrected copy, the 1st test and the reply of the stronger writer are those of
bench/tests/test_disc_failure_routing.py; no model is asked. The steps of a round are called
in the order of `run_experiment`: statuses, falsifier gate, routing, contested handling.
Prints FALSIFIED when the finding ends CLOSED with no word of the control on the entry and no
row for a person, although the control, asked of that test, does not say DISCRIMINATES.
"""
import contextlib
import io
import os
import pathlib
import sys
import tempfile
from unittest import mock

os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
import bench.reference_runner_v3 as R  # noqa: E402
import bench.tests.test_disc_failure_routing as T  # noqa: E402


def dispatch(mc, prompt, system, enable_tools=True):
    return T.STRONG_REPLY, None


def said(e):
    return (e["status"], e.get("falsifier_verdict"),
            (e.get("discrimination") or {}).get("outcome"))


for blocks in (False, True):
    root = pathlib.Path(tempfile.mkdtemp(prefix="fable_joint_routed_"))
    (root / "pkg").mkdir()
    (root / "pkg" / "__init__.py").write_text("")
    (root / "pkg" / "spec.py").write_text(T.DEFECTIVE)
    reg = R.FindingRegistry()
    cid = reg.register(R.Finding(
        finding_id="SIM_F001", model_id="SIM", round_idx=0, flaw_class=1, severity=0.5,
        abstraction_index=0.5, description="the stated clearance is the retracted value"), "SIM")
    e = reg.entries[cid]
    e.update(falsifier_code=T.NON_DISCRIMINATING_FALSIFIER, corrected_copy=T.CORRECTED)
    cfg = R.RunnerConfig(test_article=T.TARGET_REL, falsifier_gate_enabled=True,
                         routing_enabled=True, discrimination_control_blocks=blocks)
    print(f"discrimination_control_blocks={blocks}")
    for rnd in (1, 2, 3):
        out = io.StringIO()
        with contextlib.redirect_stderr(out), contextlib.redirect_stdout(out), \
                mock.patch.object(R, "dispatch_to_model", dispatch):
            R._update_finding_statuses(reg, rnd, cfg=cfg)
            a = said(e)
            R.apply_falsifier_verdicts(reg, rnd, cfg=cfg, repo_root=str(root))
            b = said(e)
            R._apply_routing(reg, rnd, T._exp_config(), cfg=cfg, repo_root=str(root))
            c = said(e) + (e.get("resolved_by_routing"),)
            reg.auto_resolve_contested(rnd)
            reg.escalate_stale_contested(rnd, max_contested_rounds=cfg.max_contested_rounds)
        print(f"  round {rnd}: statuses {a} | gate {b} | routing {c}")
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        asked_now = R.run_discrimination_control(dict(e), repo_root=str(root),
                                                 target_rel=T.TARGET_REL)["outcome"]
    rows = [r for r in R.findings_for_a_person(reg)]
    print(f"  ends {e['status']}; its test is the one of {e.get('resolved_by_routing')}: "
          f"{'demonstrated by the stronger writer' in (e.get('falsifier_code') or '')}; "
          f"the control on the entry: {(e.get('discrimination') or {}).get('outcome')}; "
          f"mechanical_fault {e.get('mechanical_fault')}; rows for a person: {len(rows)}")
    print(f"  the control, asked of that test now by this script: {asked_now}")
    if (e["status"] == "CLOSED" and not e.get("discrimination") and not rows
            and (asked_now == R.DISC_FAILED or asked_now in R.DISC_INDETERMINATE)):
        print("  FALSIFIED: the finding is CLOSED on a test of which the control, once asked, "
              "does not say DISCRIMINATES; it was never asked in the run and no row tells a person")
