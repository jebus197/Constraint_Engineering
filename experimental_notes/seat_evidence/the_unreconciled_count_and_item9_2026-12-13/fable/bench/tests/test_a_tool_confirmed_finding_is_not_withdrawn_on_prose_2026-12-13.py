# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'the_unreconciled_count_and_item9_2026-12-13', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 2805d2c6cb8f86c2705e4d704eb4698c75eb7704fb45dced6a16ad4106c09929
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: UNINTERPRETABLE -- B143, SITE B. Round
# `the_unreconciled_count_and_item9_2026-12-13`, seat `fable`.
"""Prose may not reverse a tool's confirmation at the sweep's reasoned-withdrawal door.

THE DEFECT. `_post_convergence_sweep`'s reasoned-withdrawal branch retired any
non-terminal, sub-critical finding whose R_k arithmetic reproduces. CONFIRMED is not
terminal at that scope, and nothing there read `falsifier_verdict`, so a finding a
tool had CONFIRMED was moved to REFUTED by 1 line of model prose, with the transition
logged `adjudicator="tool"`. Measured over the 67 distinct archived registries: 2 of
the 38 prose retirements made on the R_k licence, 0.052632, Wilson
[0.014554, 0.172855]. Producer:
scripts/panel_falsifiers/a_tool_confirmed_finding_is_withdrawn_on_prose_2026-12-13.py

HOW THIS IS CHECKED. The REAL `_post_convergence_sweep` runs with the same 3 external
edges stubbed that `test_sweep_report_matches_the_sweep_2026-09-17.py` stubs:
`dispatch_to_model`, `_declared_models` and `reverify_falsifier`.

★ AND THE DOOR MUST STILL OPEN, or this guard would pass on a door nailed shut. The
last class drives the retirement the door exists for and requires it to happen.
"""
from __future__ import annotations

import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "bench"))
sys.path.insert(0, str(ROOT))

import reference_runner_v3 as rr  # noqa: E402
import bench.falsifier_verify as fv  # noqa: E402

PROOF = {"status": "PASS", "model_rk": 0.4, "recomputed_rk": 0.4, "delta": 0.0, "round": 1}
WITHDRAW = "WITHDRAW C0001: on reflection this is intended behaviour, not a defect\n"
FALSIFIER = "FALSIFIER: C0001\n```python\nassert False\n```\n"
SUB = rr.CRITICAL_SEVERITY_THRESHOLD - 0.05


def sweep(monkeypatch, entry, reply, verdict="CONFIRMED"):
    reg = rr.FindingRegistry()
    reg.entries["C0001"] = dict({"canonical_id": "C0001", "source_model": "X",
                                 "severity": SUB}, **entry)
    cfg = types.SimpleNamespace(post_convergence_sweep_rounds=1,
                                test_article="bench/reference_runner_v3.py")
    monkeypatch.setattr(rr, "dispatch_to_model",
                        lambda mc, prompt, system, enable_tools=True: (reply, 0.0))
    monkeypatch.setattr(rr, "_declared_models",
                        lambda e, c: [types.SimpleNamespace(label="STUB")])
    monkeypatch.setattr(fv, "reverify_falsifier", lambda code, repo_root=None: verdict)
    stats = rr._post_convergence_sweep(reg, {}, cfg, round_idx=5, repo_root=ROOT)
    return reg.entries["C0001"], stats


CONFIRMED_BY_A_TOOL = {"status": "CONFIRMED", "verified": True,
                       "falsifier_verdict": "CONFIRMED", "falsifier_code": "assert False",
                       "severity_proof": dict(PROOF)}


class TestProseDoesNotReverseATool:
    def test_a_tool_confirmed_finding_is_not_retired(self, monkeypatch):
        e, stats = sweep(monkeypatch, CONFIRMED_BY_A_TOOL, WITHDRAW)
        assert e["status"] == "CONFIRMED", (
            f"a finding a tool CONFIRMED ended {e['status']} on 1 line of model prose")
        assert stats["withdrawn"] == 0
        assert not e.get("withdrawn_by_sweep") and not e.get("withdraw_reason")

    def test_the_reasoning_is_recorded_rather_than_swallowed(self, monkeypatch):
        """Refused is not discarded: the human still sees what the model argued."""
        e, stats = sweep(monkeypatch, CONFIRMED_BY_A_TOOL, WITHDRAW)
        assert stats.get("computed_evidence") == 1
        kinds = [c.get("kind") for c in e.get("computed_evidence") or []]
        assert "reasoned_withdrawal" in kinds, kinds

    def test_cleared_and_withdrawn_in_one_reply_stays_cleared(self, monkeypatch):
        """Branch (a) clears it by a tool; the WITHDRAW line beside it must not
        then retire it, nor count it twice."""
        e, stats = sweep(monkeypatch, {"status": "OPEN", "severity_proof": dict(PROOF)},
                         FALSIFIER + WITHDRAW)
        assert (stats["cleared"], stats["withdrawn"]) == (1, 0), stats
        assert e["status"] == "CONFIRMED"
        assert e.get("resolved_by_sweep") == "STUB"
        assert not e.get("withdrawn_by_sweep")

    def test_a_contested_finding_a_tool_confirmed_is_not_retired(self, monkeypatch):
        """The archived shape: challenged by a model, the tool's verdict standing."""
        e, stats = sweep(monkeypatch, dict(CONFIRMED_BY_A_TOOL, status="CONTESTED"),
                         WITHDRAW)
        assert e["status"] == "CONTESTED" and stats["withdrawn"] == 0


class TestTheDoorStillOpens:
    """ANTI-VACUITY BY POSITIVE CONTROL: the same harness, the same reply, and the
    retirement the door exists for must still happen."""

    def test_an_unconfirmed_residual_with_a_reproducing_proof_is_retired(self, monkeypatch):
        e, stats = sweep(monkeypatch, {"status": "UNCONFIRMED",
                                       "severity_proof": dict(PROOF)}, WITHDRAW)
        assert e["status"] == "REFUTED" and stats["withdrawn"] == 1
        assert e.get("withdrawn_by_sweep") == "STUB"

    def test_a_verdict_other_than_confirmed_does_not_shut_the_door(self, monkeypatch):
        """Only a CONFIRMED verdict shuts it. NON_DISCRIMINATING is used because
        it is a verdict a tool wrote that is neither a confirmation nor an
        equipment failure, so `resolve` lets the retirement through unchanged."""
        e, stats = sweep(monkeypatch, {"status": "OPEN",
                                       "falsifier_verdict": "NON_DISCRIMINATING",
                                       "severity_proof": dict(PROOF)}, WITHDRAW)
        assert e["status"] == "REFUTED" and stats["withdrawn"] == 1

    def test_without_the_proof_the_door_was_already_shut(self, monkeypatch):
        e, stats = sweep(monkeypatch, {"status": "UNCONFIRMED"}, WITHDRAW)
        assert e["status"] == "UNCONFIRMED" and stats["withdrawn"] == 0
