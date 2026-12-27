"""A10 — when the machinery declines a fix, the panel is told.

THE MEASUREMENT THAT JUSTIFIES THIS
-----------------------------------
Across four rounds of the Exp 53 control, 50 proposed fixes were rejected at
fix-admission and no model was ever told. So every round the panel re-proposed
into a gate it could not see, and the run's own record described the outcome as
though the panel had failed rather than the channel.

This is the founder's design point, stated 2026-08-01: a claim the machinery
cannot handle should go BACK to the panel, not be quietly filed. A rejection the
panel can read is a rejection it can answer.

The lines are terse on purpose. The panel needs the reason and the gate, not the
evidence bundle — and a healthy finding must cost zero prompt budget, because
this renders for every active finding every round.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pytest  # noqa: E402

from bench.reference_runner_v3 import (  # noqa: E402
    SK_ESCALATE,
    SK_NO_SCORE,
    SK_REJECTED,
    TARGET_KIND_PROSE,
    Finding,
    FindingRegistry,
    _rejection_lines,
)


def _registry_with(entry_updates: dict) -> FindingRegistry:
    r = FindingRegistry()
    r.target_kind = TARGET_KIND_PROSE
    cid = r.register(
        Finding(
            finding_id="F1", model_id="deepseek", round_idx=1, flaw_class=3,
            severity=0.80, abstraction_index=0.5,
            description="The stated clearance contradicts the tolerance table.",
            proposed_fix="<<<<<<< SEARCH\n0.29 mm\n=======\n0.29 mm\n>>>>>>> REPLACE",
        ),
        "deepseek",
    )
    r.entries[cid].update(entry_updates)
    return r


class TestASilentRejectionIsNoLongerSilent:
    def test_a_rejected_fix_says_so_and_names_the_gate(self):
        out = _rejection_lines({
            "sk_result": {"tristate": SK_REJECTED, "sk": 0.0,
                          "gate_details": {"g1_ast": False, "g2_compile": True}},
        })
        assert len(out) == 1
        assert "FIX REJECTED" in out[0]
        assert "g1_ast" in out[0], "name the gate that failed, not just the fact"
        assert "did not close this finding" in out[0], (
            "the consequence matters more than the score — a model that does "
            "not know the fix failed to close will keep proposing fixes")

    def test_it_reaches_the_prompt_the_panel_actually_reads(self):
        reg = _registry_with({
            "sk_result": {"tristate": SK_REJECTED, "sk": 0.0,
                          "gate_details": {"g1_ast": False}},
        })
        summary = reg.build_summary(2)
        assert "FIX REJECTED" in summary, (
            "a rejection recorded on the entry but absent from the round "
            "prompt is exactly the status quo this item exists to end")

    @pytest.mark.parametrize("details, says", [
        ({"error": "search_not_found"}, "does not stand in the file"),
        ({"error": "search_ambiguous"}, "more than once"),
        ({"error": "no_blocks_for_target"}, "names the file under review"),
        ({"error": "a_cause_of_next_year"}, "a_cause_of_next_year"),
        ({"_prose_one_sided": {"detail": "2 new defects in a listing"}}, "2 new defects"),
        ({"g1_ast": {"score": 1}}, "its own risk outweighs what it repairs")])
    def test_the_author_reads_which_cause_it_was(self, details, says):
        """Of 216 archived refusals 194 said "hard gate returned 0" of a repair that could not
        be put into the file at all: untrue, and of no use to its author (2026-12-26)."""
        [line] = _rejection_lines({"sk_result": {"tristate": SK_REJECTED, "gate_details": details}})
        assert says in line and "hard gate returned 0" not in line, line
        assert line.endswith("The fix was NOT applied and did not close this finding.")

    def test_a_closed_finding_stays_closed_when_its_repair_is_refused(self):
        [line] = _rejection_lines({"status": "CLOSED", "sk_result": {
            "tristate": SK_REJECTED, "gate_details": {"e1_efficacy": {"score": 0.0}}}})
        assert "stays closed" in line and "did not close" not in line, line

    def test_a_proven_finding_is_not_asked_for_the_test_it_has(self):
        """119 archived ones were, on texts, where a repair has no score."""
        assert _rejection_lines({"falsifier_verdict": "CONFIRMED",
                                 "sk_result": {"tristate": SK_NO_SCORE}}) == []

    def test_no_score_tells_the_panel_what_to_do_instead(self):
        out = _rejection_lines({"sk_result": {"tristate": SK_NO_SCORE}})
        assert "runnable falsifier" in out[0], (
            "on prose a fix cannot close; saying so without naming the route "
            "that does work leaves the panel with nowhere to go")

    def test_escalate_is_distinguished_from_rejected(self):
        out = _rejection_lines({"sk_result": {"tristate": SK_ESCALATE}})
        assert "NOT SCORED" in out[0] and "REJECTED" not in out[0], (
            "a fix nobody could score is not a fix that failed")

    @pytest.mark.parametrize("details, says", [
        ({"error": "no SEARCH/REPLACE blocks found"}, "no SEARCH/REPLACE blocks found"),
        ({"e1_efficacy": {"score": None, "detail": "the fix broke its own falsifier"},
          "e3_ruff": {"score": 1.0}}, "broke its own falsifier")])
    def test_a_repair_without_a_score_says_why(self, details, says):
        """All 125 archived ones read "no baseline, no test command", which was the cause of
        none of them (2026-12-26)."""
        [line] = _rejection_lines({"sk_result": {"tristate": SK_ESCALATE, "gate_details": details}})
        assert says in line and "no baseline" not in line, line


class TestFalsifierFailuresAreAlsoReported:
    def test_an_errored_falsifier_is_named_as_such(self):
        out = _rejection_lines({"falsifier_verdict": "ERROR"})
        assert len(out) == 1 and "FALSIFIER ERROR" in out[0]
        assert "truncation" in out[0], (
            "truncation is one of the measured causes — 2 of 5 fixture "
            "falsifiers carried their own fence and were cut short")

    def test_a_missing_falsifier_is_named_as_such(self):
        out = _rejection_lines({"falsifier_verdict": "UNTOOLABLE"})
        assert "NO FALSIFIER" in out[0]

    def test_a_confirmed_falsifier_produces_nothing(self):
        assert _rejection_lines({"falsifier_verdict": "CONFIRMED"}) == []

    def test_an_escalation_carries_its_real_reason(self):
        out = _rejection_lines({
            "irreducible_escalation": True,
            "hil_reason": "routing ladder exhausted after 2 rung(s) reached a model",
        })
        assert "ESCALATED TO HUMAN" in out[0]
        assert "2 rung(s)" in out[0]

    def test_several_failures_are_all_reported(self):
        out = _rejection_lines({
            "sk_result": {"tristate": SK_NO_SCORE},
            "falsifier_verdict": "ERROR",
            "irreducible_escalation": True,
        })
        assert len(out) == 3, (
            "a finding can fail at more than one stage and the panel needs the "
            "whole picture, not the first thing that went wrong")


class TestAHealthyFindingCostsNothing:
    """This renders for every active finding, every round, to every model."""

    def test_an_untouched_entry_produces_no_lines(self):
        assert _rejection_lines({}) == []
        assert _rejection_lines({"description": "x", "severity": 0.9}) == []

    def test_an_admissible_fix_produces_no_lines(self):
        assert _rejection_lines(
            {"sk_result": {"tristate": "ADMISSIBLE", "sk": 0.94}}) == []

    def test_a_clean_summary_gains_no_rejection_text(self):
        summary = _registry_with({}).build_summary(2)
        for token in ("FIX REJECTED", "NOT SCORED", "FALSIFIER ERROR",
                      "NO FALSIFIER", "ESCALATED TO HUMAN"):
            assert token not in summary
