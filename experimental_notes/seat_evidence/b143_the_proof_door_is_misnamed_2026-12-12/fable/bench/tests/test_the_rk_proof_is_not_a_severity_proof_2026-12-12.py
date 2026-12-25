# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'b143_the_proof_door_is_misnamed_2026-12-12', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d8db731107792d83593430256a7672a040c564ec5a77168278ee66ccbf1aa855
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B143, 2026-12-12: the release door's proof is an R_k proof, and is named as one.

4 claims, each executed against the REAL module:

  1. `rk_arithmetic_reproduces` reads no severity: sweeping the asserted severity
     across [0, 1] never changes it. (The conflation, demonstrated.)
  2. `severity_is_proven` is retained, is a real substitutable function, and agrees
     with `rk_arithmetic_reproduces` on every proof status.
  3. `released_on_rk_proof` names EXACTLY the entries for which the proof conjunct
     decides: it equals blocking(conjunct forced False) minus blocking(live), and
     the live blocker set is unchanged by its existence.
  4. The paired reader is wired to the round loop, so it is not an addition that
     nothing reaches.
"""
import copy
import inspect

import bench.reference_runner_v3 as rr


def _entry(sev, status="PASS", fc="", fv="", st="UNCONFIRMED"):
    return {"status": st, "severity": sev, "falsifier_code": fc,
            "falsifier_verdict": fv,
            "verdicts": [{"model": "m", "verdict": "CONFIRM"}],
            "severity_proof": {"status": status, "recomputed_rk": 0.31,
                               "model_rk": 0.31}}


def _registry():
    reg = rr.FindingRegistry()
    reg.entries = {
        "C0001": _entry(0.45),                                  # released by proof
        "C0002": _entry(0.45, status="FAIL"),                   # blocks
        "C0003": _entry(0.45, fc="assert 0", fv="CONFIRMED"),   # falsifier resolved
        "C0004": _entry(0.90),                                  # critical: blocks
        "C0005": _entry(0.31),                                  # sev == R_k, released
        "C0006": _entry(0.45, st="CLOSED"),                     # not UNCONFIRMED
        "C0007": _entry(0.60, status="WARN", fc="x", fv="ERROR"),  # released by proof
        "C0008": _entry(0.45, status="SKIP"),                   # blocks
    }
    return reg


def test_the_proof_predicate_reads_no_severity():
    for status in ("PASS", "WARN", "FAIL", "SKIP"):
        seen = {rr.rk_arithmetic_reproduces(_entry(s / 100.0, status=status))
                for s in range(0, 101)}
        assert len(seen) == 1, f"{status}: the predicate moved with severity"
    # a proven R_k of 0.31 licenses an asserted 0.69 exactly as it licenses 0.31
    assert rr.rk_arithmetic_reproduces(_entry(0.69))
    assert rr.rk_arithmetic_reproduces(_entry(0.31))


def test_the_historical_name_is_retained_and_agrees():
    assert inspect.isfunction(rr.severity_is_proven)
    assert rr.severity_is_proven is not rr.rk_arithmetic_reproduces
    for status in ("PASS", "WARN", "FAIL", "SKIP", None):
        e = _entry(0.4, status=status)
        assert rr.severity_is_proven(e) == rr.rk_arithmetic_reproduces(e)
    assert rr.severity_is_proven({}) is False


def test_the_paired_reader_names_exactly_what_the_proof_decides(monkeypatch):
    reg = _registry()
    before = copy.deepcopy(reg.entries)
    live = reg.blocking_entry_ids()
    released = reg.released_on_rk_proof()
    assert reg.entries == before, "a reader mutated the registry"
    assert reg.blocking_entry_ids() == live, "the reader moved the gate"
    assert sorted(live) == ["C0002", "C0004", "C0008"]
    assert released == ["C0001", "C0005", "C0007"]
    monkeypatch.setattr(rr, "severity_is_proven", lambda e: False)
    without = reg.blocking_entry_ids()
    assert sorted(set(without) - set(live)) == released
    assert reg.released_on_rk_proof() == []
    assert not set(released) & set(live)


def test_the_paired_reader_is_reached_by_the_round_loop():
    src = inspect.getsource(rr)
    assert src.count("registry.released_on_rk_proof(round_idx)") == 1
    assert "RK-PROOF RELEASE ADVISORY" in src
