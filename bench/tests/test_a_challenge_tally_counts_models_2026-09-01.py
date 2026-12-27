"""One model challenging three times is one dissenter, not three.

`FindingRegistry.auto_resolve_contested` refutes a contested finding when it sees
three challenges and no defences in the recent-round window.  Until 2026-09-01 it
counted *verdict rows*, so a single model that challenged the same finding in
three consecutive rounds refuted it on its own.  That is a self-consensus path:
the finding is deleted by one voice repeating itself.

Measured against the archive at the time of the fix: of 66 archived findings
carrying three or more CHALLENGE rows, 1 was REFUTED or CONTESTED with fewer
than three distinct challengers (1.5%, Wilson [0.3%, 8.1%]).  Small, but the
mechanism is a vote-deletion path and the project does not confirm or delete
findings by vote at all -- see MEMORY `feedback_no_model_voting`.

The fix counts distinct `model` values.

SINCE 2026-12-26 THE COUNT REFUTES NOTHING AT ALL.  3 different models that object
are still 3 models' words, and no test had run: the finding stays CONTESTED, the
request to refute it is written on its record and turned down, and after 5 rounds
the finding goes to a person.  So the record is what tells 3 models from 1 that
repeats itself, and these tests pin both: `STAYS` where fewer than 3 models object,
`ASKED` where 3 do.  No case may end REFUTED.
"""

import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "bench"))

import reference_runner_v3 as R  # noqa: E402


STAYS = ("CONTESTED", 0)
ASKED = ("CONTESTED", 1)


def _outcome(registry, cid):
    """The status after the count, and how many requests to refute were turned down."""
    entry = registry.entries[cid]
    return entry["status"], sum(
        t["requested"] == "REFUTED" and t["adjudicator"] == "model"
        for t in entry.get("refused_transitions", []))


def _contested_finding(verdicts):
    """Build a CONTESTED finding carrying `verdicts` as (model, round) pairs.

    Returns the outcome of `auto_resolve_contested(2)`.  Only
    CONTESTED entries are considered by that method, so the status is set
    explicitly -- a finding left OPEN is skipped and every case would pass
    vacuously.
    """
    registry = R.FindingRegistry()
    finding = R.Finding(
        finding_id="M_F001",
        model_id="M",
        round_idx=0,
        flaw_class=1,
        severity=0.9,
        abstraction_index=0.5,
        description="a finding that several rounds argue about",
        verified=False,
        origin_type="model",
    )
    registry.register(finding, "M")
    cid = next(iter(registry.entries))
    registry.entries[cid]["status"] = "CONTESTED"
    for model, round_idx in verdicts:
        registry.add_verdict(cid, model, "CHALLENGE", round_idx, evidence="e")
    registry.auto_resolve_contested(2)
    return _outcome(registry, cid)


class TestOneVoiceRepeatingIsNotAPanel:
    def test_one_model_across_three_rounds_does_not_refute(self):
        """The defect this file exists for: three rows, one dissenter."""
        assert _contested_finding(
            [("Solo", 0), ("Solo", 1), ("Solo", 2)]
        ) == STAYS

    def test_two_models_with_four_rows_do_not_refute(self):
        """Row count clears the bar; distinct-model count does not."""
        assert _contested_finding(
            [("CC2", 1), ("CC2", 2), ("Gemini", 1), ("Gemini", 2)]
        ) == STAYS


class TestThreeDifferentModelsAreCountedAndDeleteNothing:
    def test_three_distinct_models_are_counted_as_three(self):
        assert _contested_finding(
            [("CC2", 1), ("Gemini", 1), ("Codex", 1)]
        ) == ASKED

    def test_three_distinct_models_spread_across_rounds_are_counted_as_three(self):
        assert _contested_finding(
            [("CC2", 0), ("Gemini", 1), ("Codex", 2)]
        ) == ASKED

    def test_their_objections_bring_the_finding_to_a_person(self):
        """The way of a finding that 3 models object to and no test has judged."""
        registry = R.FindingRegistry()
        finding = R.Finding(
            finding_id="M_F001", model_id="M", round_idx=0, flaw_class=1,
            severity=0.9, abstraction_index=0.5,
            description="3 models object and none can show why",
            verified=False, origin_type="model")
        cid = registry.register(finding, "M")
        entry = registry.entries[cid]
        entry.update(status="CONTESTED", last_status_change_round=1)
        for model in ("CC2", "Gemini", "Codex"):
            registry.add_verdict(cid, model, "CHALLENGE", 1, evidence="no evidence")
        for round_idx in range(1, 7):
            registry.auto_resolve_contested(round_idx)
            registry.escalate_stale_contested(round_idx, max_contested_rounds=5)
        assert entry["status"] == "UNCONFIRMED" and entry["hil_escalated"]
        assert "Contested for 5 rounds" in entry["hil_reason"]
        assert [row["finding"] for row in R.findings_for_a_person(registry)] == [cid]
        assert len([v for v in entry["verdicts"] if v["verdict"] == "CHALLENGE"]) == 3


class TestSeatsAreNotModels:
    """Two seats can run one model. Counting seats over-counts dissent.

    Found by CC2 in panel review on 2026-09-01, against the distinct-model fix
    made the same day. In the live config `Codex` and `ChatGPT` both declare
    `model_id="openai/gpt-5.5"`. Measured over the archive: of 103 findings
    challenged by three or more distinct seat LABELS, 21 had fewer than three
    distinct underlying models -- 20.4%, Wilson [13.7%, 29.2%].
    """

    def _with_identity(self, identity, verdicts):
        registry = R.FindingRegistry()
        finding = R.Finding(
            finding_id="M_F001", model_id="M", round_idx=0, flaw_class=1,
            severity=0.9, abstraction_index=0.5,
            description="a finding challenged by seats, not models",
            verified=False, origin_type="model")
        registry.register(finding, "M")
        cid = next(iter(registry.entries))
        registry.entries[cid]["status"] = "CONTESTED"
        registry.model_identity = identity
        for model, round_idx in verdicts:
            registry.add_verdict(cid, model, "CHALLENGE", round_idx, evidence="e")
        registry.auto_resolve_contested(2)
        return _outcome(registry, cid)

    LIVE_SEATS = {"Codex": "openai/gpt-5.5", "ChatGPT": "openai/gpt-5.5",
                  "CC2": "anthropic/claude-opus", "Gemini": "google/gemini"}

    def test_two_seats_on_one_model_are_one_dissenter(self):
        assert self._with_identity(
            self.LIVE_SEATS,
            [("Codex", 1), ("ChatGPT", 1), ("CC2", 1)]) == STAYS, (
            "Codex and ChatGPT run the same model; that is two voices, not three")

    def test_three_genuinely_distinct_models_are_counted_as_three(self):
        assert self._with_identity(
            self.LIVE_SEATS,
            [("Codex", 1), ("CC2", 1), ("Gemini", 1)]) == ASKED

    def test_an_empty_identity_map_falls_back_to_seat_labels(self):
        """Unknown identity must not invent distinctness, nor lose the old path."""
        assert self._with_identity(
            {}, [("Codex", 1), ("ChatGPT", 1), ("CC2", 1)]) == ASKED

    def test_an_unknown_seat_resolves_to_itself(self):
        registry = R.FindingRegistry()
        registry.model_identity = self.LIVE_SEATS
        # Values are case-normalised (fable, 2026-09-01), so an unknown seat
        # resolves to its own normalised label -- distinct from every known
        # identity, which is the property that matters.
        assert registry.resolve_model("Fable") == "fable"
        assert registry.resolve_model("Fable") not in {
            registry.resolve_model(s) for s in self.LIVE_SEATS}
        assert registry.resolve_model("Codex") == "openai/gpt-5.5"
        assert registry.resolve_model("codex") == "openai/gpt-5.5"
        assert registry.resolve_model(None) == ""


class TestIdentityIsRouteAwareNotJustWeights:
    """Two seats on one model but different routes are two voices, not one.

    The Codex and ChatGPT seats were once genuinely differentiated, and not by
    weights. Codex ran through `codex exec`, which carries OpenAI's own hidden
    agent prompt; ChatGPT ran bare through OpenRouter with CDSFL as the system
    message. Same GPT weights, two instruction conditions -- a designed contrast
    recorded in bench/EXECUTION_PLAN_EXPERIMENT_11.md under "Diversity Axes".

    It lapsed on 2026-04-02, recorded in commit 556e0af when the Codex seat
    moved to OpenRouter for reliability reasons, and the difference went
    silently. (One reviewer showed the route actually changed slightly BEFORE
    that commit -- Codex latencies drop from ~500s to ~40s earlier the same day
    -- so the commit records the lapse rather than being it.)

    SIX STATISTICS PREVIOUSLY QUOTED HERE ARE WITHDRAWN. They claimed a
    pre-lapse sign test at p = 0.00515 and a post-lapse null at p = 0.378.
    Neither panel reviewer could reproduce them from this repository, no script
    computing them exists in it, and the analysis was wrong in kind:
    rounds within a run are not independent trials, and with the run as the unit
    the pre-lapse difference does not survive. The "205 post-lapse rounds" set
    was the entire archive, pre-lapse runs included.

    So collapsing on model_id alone is right for today and wrong the moment the
    contrast is restored. Identity is keyed on (model_id, api).
    """

    TODAY = {"Codex": "openai/gpt-5.5@openrouter",
             "ChatGPT": "openai/gpt-5.5@openrouter",
             "CC2": "anthropic/claude-opus@claude_cli"}
    HISTORICAL = {"Codex": "gpt-5.4@codex_exec",
                  "ChatGPT": "openai/gpt-5.4@openrouter",
                  "CC2": "anthropic/claude-opus@claude_cli"}

    def _status(self, identity, verdicts):
        registry = R.FindingRegistry()
        finding = R.Finding(
            finding_id="M_F001", model_id="M", round_idx=0, flaw_class=1,
            severity=0.9, abstraction_index=0.5,
            description="a finding challenged across seats and routes",
            verified=False, origin_type="model")
        registry.register(finding, "M")
        cid = next(iter(registry.entries))
        registry.entries[cid]["status"] = "CONTESTED"
        registry.model_identity = identity
        for model, rnd in verdicts:
            registry.add_verdict(cid, model, "CHALLENGE", rnd, evidence="e")
        registry.auto_resolve_contested(2)
        return _outcome(registry, cid)

    THREE = [("Codex", 1), ("ChatGPT", 1), ("CC2", 1)]

    def test_todays_config_collapses_the_two_seats(self):
        """Same model, same route: two seats, one voice."""
        assert self._status(self.TODAY, self.THREE) == STAYS

    def test_the_historical_route_contrast_does_not_collapse(self):
        """Same weights, DIFFERENT routes: two instruction conditions, two voices."""
        assert self._status(self.HISTORICAL, self.THREE) == ASKED, (
            "restoring the codex_exec/openrouter contrast must restore two "
            "distinct voices; keying identity on model_id alone would collapse "
            "them")

    def test_identity_values_are_case_normalised_not_just_keys(self):
        """Two configs spelling one route differently are still one route.

        fable, panel review 2026-09-01: `resolve_model` lowercased the seat
        LABEL but returned the identity string verbatim, so `OpenRouter` in one
        config and `openrouter` in another resolved a single route to two
        identities. That over-separates: it manufactures the third distinct
        challenger the tally looks for.
        """
        registry = R.FindingRegistry()
        registry.model_identity = {"Codex": "OpenAI/GPT-5.5@OpenRouter",
                                   "ChatGPT": "openai/gpt-5.5@openrouter"}
        assert registry.resolve_model("Codex") == registry.resolve_model("ChatGPT")
        assert registry.distinct_models(
            [{"model": "Codex"}, {"model": "ChatGPT"}]) == 1

    def test_an_unknown_seat_is_normalised_too(self):
        registry = R.FindingRegistry()
        registry.model_identity = {"CC2": "anthropic/opus@claude_cli"}
        assert registry.resolve_model("Fable") == registry.resolve_model("FABLE")

    def test_the_runner_builds_the_key_from_both_fields(self):
        src = (REPO / "bench" / "reference_runner_v3.py").read_text(encoding="utf-8")
        assert "f\"{mc.model_id}@{getattr(mc, 'api', '') or '?'}\"" in src, (
            "the identity map no longer includes the api/route in its key")


class TestTheTallyReadsTheModelField:
    def test_verdicts_without_a_model_field_do_not_stack(self):
        """A missing model is one bucket (None), not N anonymous dissenters.

        Verdicts arriving without provenance must not be able to refute a
        finding by weight of numbers.  They collapse to a single `None` key.
        """
        registry = R.FindingRegistry()
        finding = R.Finding(
            finding_id="M_F001",
            model_id="M",
            round_idx=0,
            flaw_class=1,
            severity=0.9,
            abstraction_index=0.5,
            description="a finding challenged by nobody in particular",
            verified=False,
            origin_type="model",
        )
        registry.register(finding, "M")
        cid = next(iter(registry.entries))
        registry.entries[cid]["status"] = "CONTESTED"
        registry.entries[cid]["verdicts"] = [
            {"verdict": "CHALLENGE", "round": 1, "evidence": "e"},
            {"verdict": "CHALLENGE", "round": 1, "evidence": "e"},
            {"verdict": "CHALLENGE", "round": 2, "evidence": "e"},
        ]
        registry.auto_resolve_contested(2)
        assert _outcome(registry, cid) == STAYS


class TestADefenceStillBlocksRefutation:
    def test_three_challengers_and_one_defender_do_not_refute(self):
        """The `confirms == 0` half of the condition is untouched by the fix."""
        registry = R.FindingRegistry()
        finding = R.Finding(
            finding_id="M_F001",
            model_id="M",
            round_idx=0,
            flaw_class=1,
            severity=0.9,
            abstraction_index=0.5,
            description="a finding with one defender left standing",
            verified=False,
            origin_type="model",
        )
        registry.register(finding, "M")
        cid = next(iter(registry.entries))
        registry.entries[cid]["status"] = "CONTESTED"
        for model in ("CC2", "Gemini", "Codex"):
            registry.add_verdict(cid, model, "CHALLENGE", 1, evidence="e")
        registry.add_verdict(cid, "Fable", "CONFIRM", 1, evidence="e")
        registry.auto_resolve_contested(2)
        assert _outcome(registry, cid) == STAYS


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
