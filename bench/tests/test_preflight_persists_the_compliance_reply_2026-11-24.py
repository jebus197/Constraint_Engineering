# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_joint_b16_2026-11-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9a9582ac4b30d5708dae7f19858e2475982845821e09fa8cfc1b2b5e667ec5c0
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The preflight must PERSIST the compliance reply it grades.

`run_preflight` stored `compliance_response` only in the in-memory results
dict; `save_output` wrote the IDENTITY reply alone. So every preflight log
records `compliance_pass` with no reply behind it: the verdict cannot be
re-scored, and the corpus of genuine seat replies that a tightened
STRUCTURED_FIELDS predicate would have to be measured against is never
collected. Found on the joint round of panel_batch16_landed_2026-11-24.
"""
import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
_spec = importlib.util.spec_from_file_location("e11", ROOT / "bench/experiment_11_orchestrator.py")
e11 = importlib.util.module_from_spec(_spec)
sys.modules["e11"] = e11
_spec.loader.exec_module(e11)

REPLY = "VERDICT: holds\nEVIDENCE: Euclid I.32\nCONFIDENCE: high\nRESPONSE: n/a"


def _run(tmp_path, monkeypatch):
    def fake_dispatch(model, prompt, system):
        return REPLY if prompt == e11.COMPLIANCE_PROMPT else "I am Claude Fable 5 (claude-fable-5)."
    monkeypatch.setattr(e11, "dispatch", fake_dispatch)
    cfg = SimpleNamespace(models=[SimpleNamespace(label="Fable", role="panel")],
                          cdsfl_system_prompt="", logs_dir=tmp_path)
    res = e11.run_preflight(cfg)
    logs = list(tmp_path.glob("preflight_fable_*.json"))
    assert len(logs) == 1
    return res, json.loads(logs[0].read_text())


def test_the_compliance_reply_reaches_disk(tmp_path, monkeypatch):
    res, rec = _run(tmp_path, monkeypatch)
    assert res["Fable"]["compliance_pass"] is True
    assert rec["metadata"].get("compliance_response") == REPLY


def test_the_identity_record_is_unchanged(tmp_path, monkeypatch):
    _, rec = _run(tmp_path, monkeypatch)
    assert rec["response"].startswith("I am Claude Fable 5")
    assert rec["metadata"]["identity_pass"] is True
