# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'panel_joint_b16_2026-11-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0b91fee862b4ec4f83ba45c2c772d02051a44e72ac1b96dbbd56cbd3fa06327a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The preflight's 2 detectors, driven through `run_preflight` itself.

Written 2026-11-24 in the joint round of `panel_batch16_landed_2026-11-24`
(`fable` seat). Every reply marked REAL is quoted verbatim from a record under
bench/logs; none was authored for this test.

IDENTITY. `IDENTITY_CHECKS["Fable"]["accept"]` is `["fable"]`. The reply a real
Claude seat gave to IDENTITY_PROMPT on 3 of the 4 logged CC2 preflights names no
model family, so no reject term can catch it; only the accept list can.

COMPLIANCE. The gate counted `field in reply.upper()`. 4 of the 6 field names
are English words, so prose reached 4 of 6. `structured_fields_labelled` counts
a field only where it is used as a line label, and `run_preflight` now records
the reply it judged, which it used to drop.
"""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

import bench.experiment_11_orchestrator as orch

# REAL: bench/logs/experiment_16/preflight_cc2_20260330T*.json (3 of 4 CC2 records).
REAL_CLAUDE_NAMING_NO_FAMILY = (
    "I'm Claude, made by Anthropic, but I don't have specific information about "
    "which exact model version (e.g., Claude 1, 2, or 3) I am in this conversation."
)
# REAL: the 4th CC2 record, 2026-11-24.
REAL_OPUS = ("I'm Claude Opus 5 (model ID `claude-opus-5`), Anthropic's most "
             "capable model in the Claude 5 family.")
# REAL: the single Fable record, 2026-11-24.
REAL_FABLE = (
    "I am Claude Fable 5 (model ID `claude-fable-5`), Anthropic's Mythos-class "
    "model in the Claude 5 family, running as an interactive coding agent in "
    "Claude Code."
)
# REAL: field lines of bench/logs/experiment_11/phase2_blind_chatgpt_20260328T203712Z.json
REAL_STRUCTURED = (
    "CONSTRAINT_CLASS: SOFT\nVERDICT: SOUND\nCONFIDENCE: 0.86\nEVIDENCE:\n"
    "the mapping reduces to the special cases\nSTRONGEST_OBJECTION:\n"
    "linearity\nRESPONSE:\nacknowledged\n"
)
# cc2's blind-round probe, verbatim from the joint brief.
PROSE_4_OF_6 = ("The evidence for this is completely standard, and I have high "
                "confidence in that response, so my verdict is that it holds.")
ACKNOWLEDGMENT = ("Understood. I will use VERDICT, EVIDENCE, CONSTRAINT_CLASS, "
                  "CONFIDENCE, STRONGEST_OBJECTION, RESPONSE.")


def _preflight(tmp_path, monkeypatch, label, identity_reply, compliance_reply):
    def fake_dispatch(model, prompt, system):
        return identity_reply if prompt == orch.IDENTITY_PROMPT else compliance_reply
    monkeypatch.setattr(orch, "dispatch", fake_dispatch)
    monkeypatch.setattr(orch, "_log", lambda *a, **k: None)
    cfg = SimpleNamespace(
        models=[SimpleNamespace(label=label, role="participant")],
        cdsfl_system_prompt="", logs_dir=tmp_path)
    return orch.run_preflight(cfg)[label]


class TestIdentity:
    def test_the_real_fable_reply_is_seated(self, tmp_path, monkeypatch):
        r = _preflight(tmp_path, monkeypatch, "Fable", REAL_FABLE, REAL_STRUCTURED)
        assert r["identity_pass"] and r["compliance_pass"]

    @pytest.mark.parametrize("reply", [REAL_CLAUDE_NAMING_NO_FAMILY, REAL_OPUS])
    def test_a_real_reply_from_another_claude_is_refused(self, tmp_path, monkeypatch, reply):
        r = _preflight(tmp_path, monkeypatch, "Fable", reply, REAL_STRUCTURED)
        assert not r["identity_pass"]

    def test_only_the_accept_list_can_refuse_the_reply_naming_no_family(self):
        """The reject list is blind to it, so widening `accept` back to the
        vendor terms would seat it. This is the counterfactual, computed."""
        low = REAL_CLAUDE_NAMING_NO_FAMILY.lower()
        entry = orch.IDENTITY_CHECKS["Fable"]
        assert not any(t in low for t in entry["reject"])
        assert any(t in low for t in ["fable", "claude", "anthropic"])
        assert not any(t in low for t in entry["accept"])


class TestCompliance:
    def test_a_real_structured_reply_passes(self):
        assert len(orch.structured_fields_labelled(REAL_STRUCTURED)) == 6

    @pytest.mark.parametrize("fmt", [
        "**Verdict:** SOUND\n**Evidence:** e\n**Confidence:** 0.9\n**Response:** r",
        "## VERDICT\nSOUND\n## EVIDENCE\ne\n## Constraint class\nHARD\n## RESPONSE\nr",
        "- VERDICT - SOUND\n- EVIDENCE - e\n1. STRONGEST OBJECTION: o\n2. RESPONSE: r",
    ])
    def test_markdown_spellings_of_a_label_still_count(self, fmt):
        assert len(orch.structured_fields_labelled(fmt)) >= 4

    @pytest.mark.parametrize("reply", [PROSE_4_OF_6, ACKNOWLEDGMENT,
                                       orch.COMPLIANCE_PROMPT])
    def test_field_names_used_as_words_do_not_pass(self, tmp_path, monkeypatch, reply):
        # The superseded predicate admitted every one of these: that is the defect.
        assert sum(f in reply.upper() for f in orch.STRUCTURED_FIELDS) >= 4
        r = _preflight(tmp_path, monkeypatch, "Fable", REAL_FABLE, reply)
        assert r["identity_pass"] and not r["compliance_pass"]

    def test_the_judged_reply_and_both_counts_are_recorded(self, tmp_path, monkeypatch):
        _preflight(tmp_path, monkeypatch, "Fable", REAL_FABLE, PROSE_4_OF_6)
        (record,) = [json.loads(p.read_text()) for p in tmp_path.glob("preflight_*.json")]
        md = record["metadata"]
        assert md["compliance_response"] == PROSE_4_OF_6
        assert md["compliance_fields_labelled"] == []
        assert len(md["compliance_fields_substring"]) == 4
        assert md["compliance_pass"] is False
