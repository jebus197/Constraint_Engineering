"""Regression tests for Exp 40 continuation fix 1d — ITC γ-regime
gate + suppressed-DEGRADATION HIL-flag exclusion.

ITC = the project's "IT Crowd fix": on degradation, restart the model
fresh with fingerprint-informed scope (never bench/skip). The deeper
rationale is burst reasoning — a fresh instance surfaces what a
long-running instance has stopped seeing.

Continuation Anomaly 5: the run reached deep convergence by γ-decay
(terminal γ≈0.034) yet every panel member was flagged DEGRADATION
every round, because in the converged regime the panel naturally
produces low-yield verdict-heavy output. The pre-existing A4 rho-gate
suppressed the restart *adaptation* but the DEGRADATION was still
recorded as a classification BEFORE the suppression check, so it still
fed `_itc_consecutive_failures` and still fired the per-round HIL
underperformer flag.

Fix 1d:
  (i)  γ-regime gate: DEGRADATION is also suppressed when γ is in the
       converged regime (γ < gamma_converged_threshold, default 0.10),
       independently of rho.
  (ii) A suppressed DEGRADATION is recorded with classification=None
       (+ a `suppressed` marker), so it neither feeds the
       consecutive-failure streak nor the HIL flag.

These tests pin:
  1. γ converged + unhealthy rho → suppressed (γ gate independent of rho).
  2. Suppressed round records classification=None, suppressed=DEGRADATION.
  3. Suppressed rounds never raise a HIL underperformer flag, even
     across many consecutive converged rounds (the core bug).
  4. γ active + unhealthy rho → NOT suppressed (no false negative);
     genuine degradation still escalates to restart_fresh + HIL flag.
  5. Backward compat: default gamma_current=1.0 leaves rho-only
     behaviour unchanged.
"""

from __future__ import annotations

import pytest

from bench.reference_runner_v3 import (
    ITC_DEGRADATION,
    ITC_TRANSIENT_FAILURE,
    _itc_adapt,
    _itc_consecutive_failures,
    _itc_detect,
    _itc_hil_flags,
    _itc_model_state,
    _safety_check,
)


@pytest.fixture(autouse=True)
def _reset_itc_state():
    _itc_model_state.clear()
    _itc_hil_flags.clear()
    yield
    _itc_model_state.clear()
    _itc_hil_flags.clear()


class TestGammaGate:
    def test_converged_gamma_suppresses_even_with_low_rho(self):
        # rho 0.05 (collapsed — would normally trigger change_focus)
        # but γ=0.034 (deep converged regime). γ gate must suppress.
        _itc_adapt(
            "Gemini", ITC_DEGRADATION, round_idx=12,
            rho_rolling_avg=0.05, rho_threshold=0.25,
            gamma_current=0.034, gamma_converged_threshold=0.10,
        )
        assert _itc_model_state["Gemini"]["adaptation"] is None, (
            "converged-γ regime must suppress the DEGRADATION restart "
            "even when rho is collapsed"
        )

    def test_suppressed_round_records_classification_none(self):
        _itc_adapt(
            "Gemini", ITC_DEGRADATION, round_idx=12,
            rho_rolling_avg=0.05, rho_threshold=0.25,
            gamma_current=0.034, gamma_converged_threshold=0.10,
        )
        hist = _itc_model_state["Gemini"]["history"]
        assert len(hist) == 1
        assert hist[0]["classification"] is None, (
            "suppressed DEGRADATION must not be a counted classification"
        )
        assert hist[0]["suppressed"] == ITC_DEGRADATION, (
            "suppressed marker must record the original classification "
            "for observability"
        )

    def test_suppressed_rounds_never_raise_hil_flag(self):
        # The core continuation bug: 6 consecutive converged-regime
        # DEGRADATION rounds. Pre-fix, this raised a HIL flag every
        # round from round 3 onward. Post-fix: zero HIL flags.
        for rnd in range(10, 16):
            _itc_adapt(
                "Gemini", ITC_DEGRADATION, round_idx=rnd,
                rho_rolling_avg=0.05, rho_threshold=0.25,
                gamma_current=0.034, gamma_converged_threshold=0.10,
            )
        assert _itc_consecutive_failures("Gemini") == 0, (
            "suppressed rounds must not accumulate a consecutive "
            "failure streak"
        )
        gemini_flags = [
            f for f in _itc_hil_flags if f["model"] == "Gemini"
        ]
        assert gemini_flags == [], (
            f"no HIL flag should be raised for a model that is merely "
            f"converged; got {gemini_flags}"
        )


class TestGammaGateNoFalseNegative:
    def test_active_gamma_low_rho_still_degrades(self):
        # γ=0.40 (active regime) + rho 0.05 (collapsed). This is a
        # GENUINE degradation — the γ gate must NOT suppress it.
        _itc_adapt(
            "SickModel", ITC_DEGRADATION, round_idx=3,
            rho_rolling_avg=0.05, rho_threshold=0.25,
            gamma_current=0.40, gamma_converged_threshold=0.10,
        )
        assert _itc_model_state["SickModel"]["adaptation"] == (
            "change_focus"
        ), "active-γ + collapsed-rho must remain a real DEGRADATION"

    def test_genuine_degradation_still_escalates_to_restart_and_hil(
        self,
    ):
        # Three consecutive genuine degradations (active γ, low rho).
        for rnd in (3, 4, 5):
            _itc_adapt(
                "SickModel", ITC_DEGRADATION, round_idx=rnd,
                rho_rolling_avg=0.05, rho_threshold=0.25,
                gamma_current=0.40, gamma_converged_threshold=0.10,
            )
        # 3rd consecutive → restart_fresh adaptation + HIL flag.
        assert _itc_model_state["SickModel"]["adaptation"] == (
            "restart_fresh"
        )
        sick_flags = [
            f for f in _itc_hil_flags if f["model"] == "SickModel"
        ]
        assert sick_flags, (
            "a genuinely degrading model must still raise a HIL flag "
            "(burst-reasoning restart path preserved)"
        )


class TestBackwardCompat:
    def test_default_gamma_leaves_rho_behaviour_unchanged(self):
        # No gamma args → default gamma_current=1.0 (active). Healthy
        # rho still suppresses; collapsed rho still triggers
        # change_focus. Identical to pre-1d A4 behaviour.
        _itc_adapt(
            "H", ITC_DEGRADATION, round_idx=5, rho_rolling_avg=0.55,
        )
        assert _itc_model_state["H"]["adaptation"] is None

        _itc_adapt(
            "S", ITC_DEGRADATION, round_idx=5, rho_rolling_avg=0.05,
        )
        assert _itc_model_state["S"]["adaptation"] == "change_focus"


class TestAnAnswerIsNoFailure:
    """Since September 2026 the list for a person called 6 seats of 6 runs unfit in 22
    rows, although each had answered: with verdicts that were not read, or by saying,
    as the directive asks, that it found nothing new."""

    PROSE = ("I ran both listings from the target against reference implementations and "
             "compared every value with the registry. Both known defects reproduce. " * 3)

    @pytest.mark.parametrize("said", [
        "No new findings this round.", "**NO NEW DISCOVERY FINDINGS**",
        "Nothing novel is left.", "No genuinely novel material defect remains.",
        "declare(CONVERGED, justification, evidence)", "## Convergence declaration",
        "I declare convergence.", "I have no novel findings this round.",
        "No defects found.", "I found no errors.", "No findings.", "There is nothing to report.",
    ])
    def test_nothing_new_is_an_answer(self, said):
        assert _itc_detect("Seat", 3, 0, self.PROSE + said, set(), set()) is None

    @pytest.mark.parametrize("said, failure", [
        ("No novel findings.", None), ("[]", None), ("Nothing new to report.", None), ("VERDICT C0003: CONFIRM", None),
        ("Done.", ITC_TRANSIENT_FAILURE), ("No findings yet.", ITC_TRANSIENT_FAILURE), ("", ITC_TRANSIENT_FAILURE)])
    def test_a_short_answer_is_judged_by_what_it_says(self, said, failure):
        """Below 50 characters every answer was a failure, also the 1 that the rules ask for (2026-12-29). Its reviewer
        counts as present in the round too: the gate asks for more quiet rounds where 1 is missing, and with all of
        them missing the run ends."""
        assert _itc_detect("Seat", 3, 0, said, set(), set()) == failure
        answered = {"Seat": said, "Other": self.PROSE}
        assert _safety_check(answered) is None and ("Seat" in answered) == (failure is None)
        assert _safety_check({"Seat": said, "Other": said}) == (failure and "all_models_failed")

    @pytest.mark.parametrize("reply", [
        PROSE,
        PROSE + "No new problem appears.\n**F001 \u2014 SEVERITY: 0.95 \u2014 FLAW_CLASS: 1**",
        PROSE + "Nothing further.\n{\"SEVERITY\": 0.83, \"DESCRIPTION\": \"a fault\"}",
        "The background search has completed; it does not concern the review. " * 5,
    ])
    def test_a_reply_that_holds_no_answer_or_an_unread_finding_is_a_failure(self, reply):
        assert _itc_detect("Seat", 3, 0, reply, set(), set()) == ITC_TRANSIENT_FAILURE

    def test_a_reply_that_states_more_severities_than_were_read_is_said(self, capsys):
        """2026-12-28: 57 findings of 16 archived replies were read by no reader, and this watch was
        silent about 12 of the 16 (ticket pf:6b1cff0b7520). A verdict may state a severity as well, so
        the number of verdicts stands beside it."""
        from bench.reference_runner_v3 import _say_if_fewer_read
        from bench.runner_core import parse_findings

        def said(reply, verdicts=0):
            found = parse_findings("S", 0, reply)
            capsys.readouterr()
            _say_if_fewer_read("S", reply, found, verdicts)
            return capsys.readouterr().err.partition("reply [S]: ")[2].strip()
        read = ("FINDING_ID: F001\nSEVERITY: 0.7\nFIND: its severity of 0.7 is wrong\nPROPOSED_FIX:\n"
                "<<<< SEARCH m.py\nseverity = 0.5\n====\nseverity = 0.6\n>>>> REPLACE\n")
        assert said(read) == said('[{"FINDING_ID": "F001", "SEVERITY": 0.7, "DESCRIPTION": "it is wrong"}]') == ""
        assert said(read + "\nCONFIRM C0007 | it holds\nSEVERITY: 0.4\n", 1) == (
            "states 2 severities, but 1 finding(s) and 1 verdict(s) were read")
        # A reply that is filed as 1 unreadable block counts as none read.
        assert said(self.PROSE + "\n**Severity:** 0.8\n") == (
            "states 1 severities, but 0 finding(s) and 0 verdict(s) were read")

    def test_only_rounds_that_follow_each_other_are_a_row(self):
        """Only a failure leaves a row, so an answered round is a gap in the numbers."""
        for rnd in (1, 2, 4, 5):
            _itc_adapt("Gaps", ITC_TRANSIENT_FAILURE, round_idx=rnd)
        assert _itc_consecutive_failures("Gaps") == 2 and _itc_hil_flags == []
        _itc_adapt("Gaps", ITC_TRANSIENT_FAILURE, round_idx=6)
        assert [(f["round"], f["consecutive_failures"]) for f in _itc_hil_flags] == [(6, 3)]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
