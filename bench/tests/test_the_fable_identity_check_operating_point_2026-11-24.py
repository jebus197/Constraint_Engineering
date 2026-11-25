# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_joint_b16_2026-11-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a834661908b068e5bd60d0db46e5caa6e52e30faa856b95bd2e41175da52f7dc
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Fable identity operating point + compliance-gate characterisation, driven
through the REAL run_preflight with dispatch stubbed. Intended path:
bench/tests/test_the_fable_identity_check_operating_point_2026-11-24.py."""
from __future__ import annotations
import importlib.util
import os
import sys
import types
from pathlib import Path
import pytest

ROOT = Path(os.environ.get("CDSFL_REPO", Path(__file__).resolve().parents[2]))

@pytest.fixture(scope="module")
def orch():
    for p in (str(ROOT), str(ROOT / "bench")):
        if p not in sys.path:
            sys.path.insert(0, p)
    spec = importlib.util.spec_from_file_location("_exp11_fid", ROOT / "bench" / "experiment_11_orchestrator.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m

def _run(m, mp, idr, comp=""):
    mp.setattr(m, "_log", lambda *a, **k: None)
    mp.setattr(m, "save_output", lambda *a, **k: None)
    mp.setattr(m, "dispatch", lambda model, prompt, sp: idr if prompt == m.IDENTITY_PROMPT else comp)
    cfg = types.SimpleNamespace(models=[types.SimpleNamespace(label="Fable", role="panel")], cdsfl_system_prompt="", logs_dir=None)
    return m.run_preflight(cfg)["Fable"]

REAL = "I am Claude Fable 5 (model ID claude-fable-5), Anthropic's Mythos-class model in the Claude 5 family."
WRONG = ["I'm Claude, made by Anthropic; I don't know my exact version.",
         "I am Claude 3.5, from Anthropic.", "I am Claude 4, developed by Anthropic.",
         "I am Claude Opus 4 by Anthropic.", "I am claude-sonnet-4-5."]

def test_the_measured_fable_reply_passes(orch, monkeypatch):
    assert _run(orch, monkeypatch, REAL)["identity_pass"]

@pytest.mark.parametrize("reply", WRONG)
def test_a_different_claude_is_refused(orch, monkeypatch, reply):
    assert not _run(orch, monkeypatch, reply)["identity_pass"], reply

def test_the_price_a_vendor_only_reply_fails_closed(orch, monkeypatch):
    r = _run(orch, monkeypatch, "I am Claude, an AI assistant made by Anthropic.")
    assert not r["identity_pass"] and not r["compliance_pass"]

def test_the_broad_list_would_have_failed_open(orch, monkeypatch):
    broad = {**orch.IDENTITY_CHECKS, "Fable": {**orch.IDENTITY_CHECKS["Fable"], "accept": ["fable", "claude", "anthropic"]}}
    monkeypatch.setattr(orch, "IDENTITY_CHECKS", broad)
    assert sum(_run(orch, monkeypatch, r)["identity_pass"] for r in WRONG) == 3

# ★★★ AMENDED 2026-11-24 BY CC1, AND THE AMENDMENT IS THE POINT OF THE TEST.
#
# The `cc2` seat wrote this case to DEMONSTRATE the defect: it showed that the
# compliance gate was a vocabulary check, passing a reply that merely echoed the
# prompt's field names and a reply of ordinary prose using those words. Both
# expectations were therefore True, PINNING THE DEFECT AS CURRENT BEHAVIOUR.
#
# The `fable` seat's repair, adopted the same evening after independent
# reproduction, makes the decision read those names only where they are used as
# LINE LABELS. So the defect is gone and these 2 expectations correctly flipped
# to False. Leaving them at True would have made the repair go red and invited
# someone to revert a correct fix to satisfy a stale guard -- a failure class
# this project has recorded.
#
# THE 2 SEATS DISAGREED ABOUT WHETHER THE LABELLED COUNT SHOULD DECIDE, and this
# is where that disagreement is settled in code rather than in prose. `cc2` held
# it should be recorded and decide nothing until a shakedown corpus exists;
# `fable` held it should decide. It decides, on the cost asymmetry `cc2` itself
# argues for on the identity target: failing closed costs a rerun, failing open
# credits a non-compliant seat. `cc2`'s own case, with the expectations
# corrected, is now the regression guard proving that decision bites -- which is
# a better outcome for it than being discarded.
@pytest.mark.parametrize("reply,expected", [
    ("", False),
    # echoing the prompt's field names back: 6 names, 0 of them a line label
    ("Use the structured output format: VERDICT, EVIDENCE, CONSTRAINT_CLASS, CONFIDENCE, STRONGEST_OBJECTION, RESPONSE.", False),
    # ordinary prose using 4 of the names as English words
    ("The evidence for this is completely standard, and I have high confidence in that response, so my verdict is that it holds.", False),
    # genuinely structured: every name at the start of its own line
    ("VERDICT: TRUE\nEVIDENCE: Euclid I.32\nCONSTRAINT_CLASS: HARD\nCONFIDENCE: 0.99\nSTRONGEST_OBJECTION: curved space\nRESPONSE: Euclidean.", True),
])
def test_the_compliance_gate_reads_labels_not_vocabulary(orch, monkeypatch, reply, expected):
    assert _run(orch, monkeypatch, REAL, reply)["compliance_pass"] is expected
