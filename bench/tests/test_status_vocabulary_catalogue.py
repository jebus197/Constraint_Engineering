"""The status vocabulary is registered, enforced, and catalogued.

WHAT THIS PINS DOWN. `experimental_notes/Design_Reviews_Bugzilla_And_Perturbation_2026-08-21.md`
agreed a status table (Q1, :59-69) in which CONFIRMED, REFUTED, CLOSED and
MERGED are TOOL-ONLY, and in which CORROBORATED and WITHHELD are the states a
model attestation is actually allowed to produce. Measured on 2026-08-22: the
blocking BEHAVIOUR had landed at five sites, but `WITHHELD` had 0 references in
`reference_runner_v3.py` and `CORROBORATED` had 1 — in a comment. The
model-quorum site wrote CONFIRMED from a COUNT OF OPINIONS into the same field
the falsifier gate writes after executing code, and nothing in the entry
recorded which of the two had happened.

The load-bearing test here is `TestAModelCanNeverWriteAToolOnlyStatus`: it
sweeps every registered status as a starting point and every tool-only status
as a request, and asserts the request never lands. Its positive control sits
beside it — a tool-adjudicated caller still writes all four — so the pair
cannot pass by refusing everything, and cannot pass by refusing nothing.
"""
from __future__ import annotations

import json

import pytest

from bench.dm._types import Finding
from bench import reference_runner_v3 as rr
from bench.reference_runner_v3 import FindingRegistry, _update_finding_statuses

# Reached through the module rather than by `from ... import` so that the
# absence of the vocabulary shows up as a FAILING ASSERTION in each test rather
# than as a collection error that never runs.
DESTRUCTIVE_OR_DEMONSTRATED = ("CONFIRMED", "CLOSED", "MERGED")

# Literal, so the sweep below parametrises even where the vocabulary is absent.
ALL_STATUSES = [
    "CLOSED", "CONFIRMED", "CONTESTED", "CORROBORATED", "DUPLICATE",
    "ESCALATED", "MERGED", "OPEN", "REFUTED", "REOPENED", "UNCONFIRMED",
    "WITHHELD",
]


def _vocab():
    v = getattr(rr, "FINDING_STATUS_" + "VOCABULARY", None)
    assert v is not None, (
        "reference_runner_v3 registers no status vocabulary; CORROBORATED and "
        "WITHHELD were agreed on 2026-08-21 and must be real statuses")
    return v


def _finding(fid="f1", model="M1", severity=0.9, description="a defect"):
    return Finding(
        finding_id=fid, model_id=model, round_idx=0, flaw_class=2,
        severity=severity, abstraction_index=0.5, description=description,
    )


def _registry(n=1, severity=0.9):
    reg = FindingRegistry()
    ids = [reg.register(_finding(fid=f"f{i}", severity=severity), "M1")
           for i in range(1, n + 1)]
    return reg, ids


# ═════════════════════════════════════════════════════════════════════════════
# 1. The vocabulary exists, and says what was agreed
# ═════════════════════════════════════════════════════════════════════════════

class TestTheVocabularyIsRegistered:
    def test_corroborated_and_withheld_are_registered_statuses(self):
        for name in ("CORROBORATED", "WITHHELD"):
            assert name in _vocab(), (
                f"{name} was agreed in the 2026-08-21 design review and must "
                f"be a real registered status, not prose")

    def test_every_status_carries_the_fields_a_machine_needs(self):
        required = {"meaning", "who_may_assert", "in_from", "out_to",
                    "evidence_required", "terminal", "live"}
        for name, spec in _vocab().items():
            missing = required - set(spec)
            assert not missing, f"{name} is missing {sorted(missing)}"
            assert spec["meaning"].strip(), f"{name} has no meaning"
            assert spec["evidence_required"].strip(), (
                f"{name} names no evidence requirement")

    def test_the_tool_only_set_is_exactly_the_agreed_one(self):
        for name in ("CONFIRMED", "REFUTED", "CLOSED", "MERGED"):
            assert name in rr.TOOL_ONLY_STATUSES, (
                f"{name} is TOOL-ONLY in the agreed table")
        for name in ("OPEN", "CORROBORATED", "CONTESTED"):
            assert name not in rr.TOOL_ONLY_STATUSES
            assert name in rr.MODEL_ASSERTABLE_STATUSES

    def test_corroborated_is_model_assertable_and_withheld_is_not(self):
        assert _vocab()["CORROBORATED"]["who_may_assert"] == (
            "model",)
        # WITHHELD is written BY the chokepoint that refused a merge — never
        # asserted directly by a panel.
        assert _vocab()["WITHHELD"]["who_may_assert"] == (
            "runner",)

    def test_both_new_statuses_are_live_and_non_terminal(self):
        """The design's whole point: withholding must not delete a finding,
        and corroboration must not settle one."""
        for name in ("CORROBORATED", "WITHHELD"):
            assert _vocab()[name]["live"] is True
            assert _vocab()[name]["terminal"] is False
            assert name in rr.LIVE_STATUSES

    def test_the_transition_rules_are_the_agreed_ones(self):
        corr = _vocab()["CORROBORATED"]
        assert "OPEN" in corr["in_from"]
        assert "CONFIRMED" in corr["out_to"], (
            "corroboration must be able to become a demonstration")
        withheld = _vocab()["WITHHELD"]
        assert "OPEN" in withheld["in_from"]
        assert "OPEN" in withheld["out_to"], (
            "back to OPEN on new evidence — the design's stated exit")

    def test_corroborated_is_flagged_as_attestation_not_measurement(self):
        assert "CORROBORATED" in rr.ATTESTED_STATUSES
        assert "CONFIRMED" not in rr.ATTESTED_STATUSES


# ═════════════════════════════════════════════════════════════════════════════
# 2. THE LOAD-BEARING CLAIM: a model attestation can never write a tool status
# ═════════════════════════════════════════════════════════════════════════════

class TestAModelCanNeverWriteAToolOnlyStatus:
    @pytest.mark.parametrize("requested", DESTRUCTIVE_OR_DEMONSTRATED)
    @pytest.mark.parametrize("start", ALL_STATUSES)
    def test_no_starting_status_lets_a_model_reach_it(self, start, requested):
        """Sweep the whole state space. There is no start state from which a
        model-adjudicated call reaches CONFIRMED, CLOSED or MERGED."""
        reg, (cid,) = _registry()
        reg.entries[cid]["status"] = start          # place it directly
        target = reg.register(_finding(fid="f2"), "M2")
        reg.resolve(cid, requested, 3, merged_into=target,
                    adjudicator="model",
                    evidence="M1 and M2 both say so",
                    mechanism="panel_attestation")
        after = reg.entries[cid]["status"]
        # The claim is about ARRIVAL, not about the label: a finding already
        # sitting in a tool-only status stays there (the call is refused
        # outright), but no model-adjudicated call may MOVE one into it.
        assert after == start or after != requested, (
            f"a model attestation reached {requested} from {start}")
        assert not [t for t in reg.entries[cid].get("status_log", [])
                    if t["to"] == requested], (
            f"a model attestation logged a transition TO {requested}")
        assert reg.entries[cid]["refused_transitions"][-1]["requested"] == (
            requested), "the refusal must be on the record"

    @pytest.mark.parametrize("requested", DESTRUCTIVE_OR_DEMONSTRATED)
    def test_the_refusal_is_recorded_with_its_reason(self, requested):
        reg, (cid,) = _registry()
        target = reg.register(_finding(fid="f2"), "M2")
        reg.resolve(cid, requested, 3, merged_into=target,
                    adjudicator="model", evidence="two models agreed",
                    mechanism="panel_attestation")
        refusals = reg.entries[cid]["refused_transitions"]
        assert [r["requested"] for r in refusals] == [requested]
        assert "TOOL-ONLY" in refusals[0]["reason"]
        assert refusals[0]["evidence"] == "two models agreed"

    def test_a_model_confirm_becomes_corroborated(self):
        reg, (cid,) = _registry()
        reg.resolve(cid, "CONFIRMED", 2, adjudicator="model",
                    evidence="M2:CONFIRM@r2", mechanism="quorum")
        e = reg.entries[cid]
        assert e["status"] == "CORROBORATED"
        assert e["status_adjudicator"] == "runner"
        assert e["status_log"][-1]["refused"] == "CONFIRMED"

    def test_a_model_merge_becomes_withheld_and_keeps_the_pointer(self):
        reg, ids = _registry(n=2)
        cid, target = ids
        reg.resolve(cid, "MERGED", 2, merged_into=target, adjudicator="model",
                    evidence="two models proposed it", mechanism="merge_vote")
        e = reg.entries[cid]
        assert e["status"] == "WITHHELD"
        assert e["merge_candidate_of"] == target
        assert e["merge_blocked_reason"] == "two models proposed it"
        assert "merged_into" not in e, (
            "a withheld merge must NOT write the pointer — there is no unmerge")

    def test_closed_and_refuted_are_refused_outright(self):
        """Neither has a non-destructive equivalent: both are claims about an
        execution. The status must be left exactly as it was."""
        for requested in ("CLOSED", "REFUTED"):
            reg, (cid,) = _registry()
            reg.resolve(cid, requested, 2, adjudicator="model",
                        evidence="a model said so", mechanism="vote")
            assert reg.entries[cid]["status"] == "OPEN"
            assert reg.entries[cid]["refused_transitions"][0][
                "substituted"] is None

    def test_repeated_attestation_does_not_reset_the_staleness_timer(self):
        """A no-op re-attestation must stay countable without bumping
        last_status_change_round — otherwise nothing ever ages out."""
        reg, (cid,) = _registry()
        reg.resolve(cid, "CONFIRMED", 2, adjudicator="model", evidence="e")
        assert reg.entries[cid]["last_status_change_round"] == 2
        reg.resolve(cid, "CONFIRMED", 9, adjudicator="model", evidence="e")
        assert reg.entries[cid]["last_status_change_round"] == 2
        assert reg.entries[cid]["attestation_count"] == 2


class TestToolAuthorityIsUntouched:
    """The positive control. Without it, a guard that refused EVERYTHING would
    pass the class above."""

    @pytest.mark.parametrize("status", ["CONFIRMED", "REFUTED", "CLOSED"])
    def test_a_tool_still_writes_every_tool_only_status(self, status):
        reg, (cid,) = _registry()
        reg.resolve(cid, status, 4, adjudicator="tool",
                    evidence="falsifier fired, exit 1", mechanism="falsifier")
        assert reg.entries[cid]["status"] == status
        assert reg.entries[cid]["status_adjudicator"] == "tool"

    def test_the_default_caller_keeps_its_authority(self):
        """Every pre-existing call site passes three positional arguments and
        must keep writing what it always wrote."""
        reg, (cid,) = _registry()
        reg.resolve(cid, "CONFIRMED", 7)
        assert reg.entries[cid]["status"] == "CONFIRMED"
        assert reg.entries[cid]["last_status_change_round"] == 7

    def test_a_tool_merge_still_merges(self):
        reg, ids = _registry(n=2)
        cid, target = ids
        reg.resolve(cid, "MERGED", 4, merged_into=target, adjudicator="tool",
                    evidence="adjudicate_by_repair: SAME both directions",
                    mechanism="counterfactual_repair")
        assert reg.entries[cid]["status"] == "MERGED"
        assert reg.entries[cid]["merged_into"] == target


# ═════════════════════════════════════════════════════════════════════════════
# 3. The live runner writes them
# ═════════════════════════════════════════════════════════════════════════════

class TestTheLiveRunnerUsesTheVocabulary:
    def test_a_confirm_quorum_reaches_corroborated_not_confirmed(self):
        reg, (cid,) = _registry()
        reg.add_verdict(cid, "M2", "CONFIRM", round_idx=1, evidence="seen")
        reg.add_verdict(cid, "M3", "CONFIRM", round_idx=1, evidence="seen")
        _update_finding_statuses(reg, 1)
        e = reg.entries[cid]
        assert e["status"] == "CORROBORATED", (
            "a count of opinions is an attestation, not a demonstration")
        assert e["refused_transitions"][0]["requested"] == "CONFIRMED"
        assert "M2:CONFIRM@r1" in e["status_evidence"]
        assert e["status_mechanism"].startswith("model_confirm_quorum")

    def test_a_corroborated_critical_still_blocks_the_state_gate(self):
        """CORROBORATED is not a measurement, so an open critical holding it is
        still an open critical."""
        reg, (cid,) = _registry()
        reg.add_verdict(cid, "M2", "CONFIRM", round_idx=1)
        reg.add_verdict(cid, "M3", "CONFIRM", round_idx=1)
        _update_finding_statuses(reg, 1)
        assert reg.entries[cid]["status"] == "CORROBORATED"
        assert reg.open_crit_high_count() == 1

    def test_a_merge_vote_reaches_withheld_and_stays_countable(self):
        reg, ids = _registry(n=2)
        cid, target = ids
        for m in ("M2", "M3"):
            reg.add_verdict(cid, m, "MERGE", round_idx=1,
                            evidence=f"merged_into={target}")
        _update_finding_statuses(reg, 1)
        e = reg.entries[cid]
        assert e["status"] == "WITHHELD"
        assert e["merge_candidate_of"] == target
        assert "tool verdict" in e["merge_blocked_reason"]
        assert reg.open_crit_high_count() == 2, (
            "withholding must not remove the finding from the gate")

    def test_a_withheld_finding_is_still_judged_on_its_own_merits(self):
        """The 2026-08-21 repair, preserved: MERGE votes must not pin a
        finding out of the lifecycle."""
        reg, ids = _registry(n=2)
        cid, target = ids
        for m in ("M2", "M3"):
            reg.add_verdict(cid, m, "MERGE", round_idx=1,
                            evidence=f"merged_into={target}")
            reg.add_verdict(cid, m, "CONFIRM", round_idx=1)
        _update_finding_statuses(reg, 1)
        assert reg.entries[cid]["status"] == "CORROBORATED"


# ═════════════════════════════════════════════════════════════════════════════
# 4. The catalogue
# ═════════════════════════════════════════════════════════════════════════════

class TestTheCatalogueExport:
    def test_one_record_per_finding(self):
        reg, ids = _registry(n=3)
        records = rr.export_finding_catalogue(reg)
        assert len(records) == 3
        assert [r["canonical_id"] for r in records] == ids

    def test_every_record_carries_status_evidence_and_mechanism(self):
        reg, (cid,) = _registry()
        reg.resolve(cid, "CONFIRMED", 2, adjudicator="tool",
                    evidence="falsifier exit 1 vs sha abc123",
                    mechanism="falsifier_rerun")
        (rec,) = rr.export_finding_catalogue(reg)
        assert rec["status"] == "CONFIRMED"
        assert rec["evidence"] == "falsifier exit 1 vs sha abc123"
        assert rec["mechanism"] == "falsifier_rerun"
        assert rec["adjudicator"] == "tool"
        assert rec["status_meaning"] == (
            _vocab()["CONFIRMED"]["meaning"])
        assert rec["tool_only"] is True

    def test_an_unresolved_finding_is_catalogued_as_filed(self):
        reg, (cid,) = _registry()
        (rec,) = rr.export_finding_catalogue(reg)
        assert rec["status"] == "OPEN"
        assert rec["mechanism"] == "registration"
        assert rec["adjudicator"] == "model"
        assert rec["evidence"] == "filed by M1"

    def test_demonstrated_is_true_only_where_a_falsifier_fired(self):
        reg, ids = _registry(n=2)
        attested, demonstrated = ids
        reg.resolve(attested, "CONFIRMED", 1, adjudicator="model",
                    evidence="two models agreed")
        reg.entries[demonstrated]["falsifier_verdict"] = "CONFIRMED"
        reg.resolve(demonstrated, "CONFIRMED", 1, adjudicator="tool",
                    evidence="fired", mechanism="falsifier_rerun")
        by_id = {r["canonical_id"]: r for r in rr.export_finding_catalogue(reg)}
        assert by_id[attested]["demonstrated"] is False
        assert by_id[attested]["status"] == "CORROBORATED"
        assert by_id[demonstrated]["demonstrated"] is True

    def test_the_record_carries_the_refusal_trail(self):
        reg, (cid,) = _registry()
        reg.resolve(cid, "CONFIRMED", 1, adjudicator="model", evidence="votes")
        (rec,) = rr.export_finding_catalogue(reg)
        assert rec["refused_transitions"][0]["requested"] == "CONFIRMED"
        assert rec["transitions"][0]["from"] == "OPEN"
        assert rec["transitions"][0]["to"] == "CORROBORATED"

    def test_it_writes_json_lines_a_machine_can_read_back(self, tmp_path):
        reg, ids = _registry(n=2)
        reg.resolve(ids[0], "CONFIRMED", 1, adjudicator="model",
                    evidence="votes", mechanism="quorum")
        path = tmp_path / "catalogue.jsonl"
        rr.export_finding_catalogue(reg, path)
        lines = path.read_text(encoding="utf-8").strip().split("\n")
        assert len(lines) == 2
        parsed = [json.loads(ln) for ln in lines]
        assert parsed[0]["status"] == "CORROBORATED"
        assert parsed[0]["vocabulary_version"] == rr.STATUS_VOCABULARY_VERSION
        for rec in parsed:
            assert rec["status_is_registered"] is True

    def test_the_vocabulary_ships_with_the_catalogue(self, tmp_path):
        path = tmp_path / "vocab.json"
        doc = rr.export_status_vocabulary(path)
        loaded = json.loads(path.read_text(encoding="utf-8"))
        assert loaded == json.loads(json.dumps(doc))
        assert "CORROBORATED" in loaded["statuses"]
        assert "WITHHELD" in loaded["statuses"]
        assert sorted(loaded["tool_only_statuses"]) == sorted(
            rr.TOOL_ONLY_STATUSES)
        assert loaded["model_assertion_substitute"] == dict(
            rr.MODEL_ASSERTION_SUBSTITUTE)
        assert loaded["statuses"]["CONFIRMED"]["tool_only"] is True
        assert loaded["statuses"]["CORROBORATED"]["tool_only"] is False

    def test_an_unregistered_status_is_flagged_not_silently_accepted(self):
        """A status the vocabulary does not know must be visible as such —
        a catalogue that renders anything as legitimate catalogues nothing."""
        reg, (cid,) = _registry()
        reg.entries[cid]["status"] = "SORT_OF_FINE"
        (rec,) = rr.export_finding_catalogue(reg)
        assert rec["status_is_registered"] is False
        assert "UNREGISTERED" in rec["status_meaning"]


class TestWhatWaitsForAPersonIsListed:
    """`pf:d5775a536ed9`: 7 findings of the orchestrator run were logged as
    `flagged for a human`, and the report's list for that person was empty."""

    def _listed(self, **fields):
        reg, (cid,) = _registry()
        reg.entries[cid].update(fields)
        return [w["message"] for w in rr.findings_for_a_person(reg)
                if w["finding"] == cid]

    @pytest.mark.parametrize("fields, message", [
        # Confirmed and closed, but the control on a corrected copy gave no answer.
        ({"status": "CLOSED", "falsifier_verdict": "CONFIRMED",
          "hil_escalated": True, "hil_reason": "the control crashed"}, "the control crashed"),
        # Closed with no test behind it, and marked.
        ({"status": "CLOSED", "escalated": True},
         "it ended CLOSED, and its own test said nothing"),
        # No mark at all: nothing ever settled it.
        ({"status": "UNCONFIRMED", "falsifier_verdict": "ERROR"},
         "it ended UNCONFIRMED, and its own test said ERROR"),
        ({"status": "OPEN"}, "it ended OPEN, and its own test said nothing"),
        ({"status": "CORROBORATED"}, "it ended CORROBORATED"),
        # Proven, and no tool ever saw its test fall silent (reviewer `fable`, 2026-12-26).
        ({"status": "CLOSED", "falsifier_verdict": "CONFIRMED", "hil_reason": "of an old test",
          "fix_efficacy": {"outcome": "INDETERMINATE_NO_APPLICABLE_FIX", "detail": "it does not fit"}},
         "its test shows the fault, and no tool has seen that test fall silent on a repaired "
         "file: it does not fit"),
        ({"status": "CONFIRMED", "falsifier_verdict": "CONFIRMED", "escalated": True},
         "its test shows the fault, and no tool has seen that test fall silent on a repaired "
         "file: no repair of it was tried"),
        ({"status": "CLOSED", "falsifier_verdict": "CONFIRMED",
          "discrimination": {"outcome": rr.DISC_FAILED}},
         "its test shows the fault, and no tool has seen that test fall silent"),
        ({"status": "CLOSED", "falsifier_verdict": "CONFIRMED", "fix_efficacy": {
            "outcome": "INDETERMINATE_PROBE_BROKEN_AFTER_BASELINE", "detail": "ERROR on it"}},
         "its test shows the fault, and no tool has seen that test fall silent on a repaired "
         "file: ERROR on it"),
        # Its test and the harness's own calculation disagree, either way round (2026-12-29).
        ({"status": "CLOSED", "falsifier_verdict": "CONFIRMED", "discrimination": {"outcome": rr.DISC_PASSED},
          "calculated": {"verdict": "REJECTED", "evidence": "37 µm holds"}},
         "its test shows the fault, and the harness's own calculation says the opposite: 37 µm holds"),
        ({"status": "REFUTED", "falsifier_verdict": "REFUTED",
          "calculated": {"verdict": "CONFIRMED", "evidence": "10.3 ms does not hold"}},
         "its test does not show the fault, and the harness's own calculation says the opposite: 10.3 ms does not"),
    ])
    def test_it_is_listed_with_its_reason(self, fields, message):
        listed = self._listed(**fields)
        assert len(listed) == 1 and listed[0].startswith(message), listed

    @pytest.mark.parametrize("fields", [
        # Its test fell silent on the repaired file, or on a corrected copy.
        {"status": "CLOSED", "falsifier_verdict": "CONFIRMED",
         "fix_efficacy": {"outcome": "FIX_CURES_ITS_OWN_FALSIFIER"}},
        # Its reviewer asked for a person, and then its test decided.
        {"status": "CLOSED", "falsifier_verdict": "CONFIRMED", "escalated": True,
         "discrimination": {"outcome": rr.DISC_PASSED}},
        {"status": "REFUTED", "falsifier_verdict": "REFUTED"},
        # The calculation agrees with its test, or left it open.
        {"status": "CLOSED", "falsifier_verdict": "CONFIRMED", "discrimination": {"outcome": rr.DISC_PASSED},
         "calculated": {"verdict": "CONFIRMED", "evidence": ""}},
        {"status": "REFUTED", "falsifier_verdict": "REFUTED", "calculated": {"verdict": "UNCERTAIN", "evidence": ""}},
        # It lives on in another entry.
        {"status": "MERGED", "hil_escalated": True},
        {"status": "DUPLICATE", "falsifier_verdict": "CONFIRMED"},
    ])
    def test_a_settled_finding_is_not(self, fields):
        assert self._listed(**fields) == []

    def test_the_reason_of_a_broken_test_goes_when_a_new_test_confirms(self):
        """C0036 and C0043 closed with `the instrument never ran` still on them."""
        reg, (cid,) = _registry(severity=0.4)
        entry = reg.entries[cid]
        entry["falsifier_verdict"] = "ERROR"
        reg.resolve(cid, "CONFIRMED", 1)
        assert "the instrument never ran" in entry["hil_reason"]
        rr.record_in_round_falsifier_reattachments(
            reg, {"M1": f"FALSIFIER: {cid}\n```python\nx = 1\n"
                        "assert x == 2, 'FALSIFIED: x is 1'\n```\n"}, 2)
        assert entry["falsifier_verdict"] == "CONFIRMED", entry
        assert "hil_reason" not in entry and not entry["escalated"]
        (row,) = rr.findings_for_a_person(reg)      # that the new test can fall silent nobody saw
        assert "no repair of it was tried" in row["message"], row

    def test_a_test_that_was_sent_back_is_not_called_one_that_never_ran(self):
        """Reviewer `fable`, 2026-12-26. A test that can only say yes ran, and its yes is an
        ERROR (`pf:97547ecf3edd`). With a CONFIRM vote on the same finding, the person was told
        that the instrument never ran, while the author was told that it ran and was sent back."""
        only_yes = "x = 1\nassert x == 2, 'the sum is wrong'\nprint('FALSIFIED: the sum')\n"
        for code, says, not_says in ((only_yes, "ran and was sent back", "never ran"),
                                     ("import nothing_there\n", "never ran", "sent back")):
            reg, (cid,) = _registry(severity=0.8)
            reg.entries[cid].update(falsifier_code=code, falsifier_verdict="ERROR")
            reg.resolve(cid, "CONFIRMED", 1, adjudicator="tool")    # as the vote is passed
            (row,) = rr.findings_for_a_person(reg)
            assert row["status"] == "UNCONFIRMED", row
            assert says in row["message"] and not_says not in row["message"], row["message"]

    def test_the_gravest_stands_first_and_then_the_one_a_tool_handed_over(self):
        """Reviewer `fable`, 2026-12-26: a list of up to 124 rows is read from the top, and in
        the order of the register the gravest finding stood at place 69 of 124 at worst.
        Both, 2026-12-27: the critical ones first, and in each grade the proven ones push no
        undecided one down; the level itself is critical (`for_a_person.py`)."""
        reg, ids = _registry(n=7, severity=0.3)
        for cid, fields in zip(ids[5:] + ids, (
                {"status": "CLOSED", "falsifier_verdict": "CONFIRMED",
                 "severity": rr.CRITICAL_SEVERITY_THRESHOLD},
                {"status": "CLOSED", "falsifier_verdict": "CONFIRMED", "severity": 1.0},
                {"status": "UNCONFIRMED"},
                {"status": "UNCONFIRMED", "severity": 0.9},
                {"status": "CLOSED", "falsifier_verdict": "CONFIRMED", "severity": 0.9,
                 "hil_escalated": True, "hil_reason": "the control crashed"},
                {"status": "OPEN", "severity": None},
                {"status": "OPEN"})):
            reg.entries[cid].update(fields)
        listed = [w["finding"] for w in rr.findings_for_a_person(reg)]
        assert listed == [ids[2], ids[1], ids[6], ids[5], ids[0], ids[4], ids[3]], listed
