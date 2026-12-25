# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'batch_the_25_and_the_gate_2026-12-11_blind', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: abf20ca75e37cb0bf4d920660acfd94ddba3715ae868603cdf3a9be9737ef5ef
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""CDSFL_GATE_CEILING_FLOOR may lower the floor, never raise it (blind seat 2026-12-11).

EXECUTES the module under 3 environments; the raise case can only pass if the
clamp is present (without it the floor reads 5500.0).
"""
import importlib.util
import pathlib

import pytest

SRC = pathlib.Path(__file__).resolve().parents[2] / "scripts" / "chunked_suite_2026-11-30.py"


def _load(monkeypatch, value):
    if value is None:
        monkeypatch.delenv("CDSFL_GATE_CEILING_FLOOR", raising=False)
    else:
        monkeypatch.setenv("CDSFL_GATE_CEILING_FLOOR", value)
    spec = importlib.util.spec_from_file_location("_cs_floor_probe", SRC)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.mark.parametrize("value,expect", [(None, 2075.0), ("1000", 1000.0),
                                          ("5500", 2075.0)])
def test_env_lowers_but_never_raises(monkeypatch, value, expect):
    m = _load(monkeypatch, value)
    assert m.GATE_CEILING_FLOOR_MIB == pytest.approx(expect)
    assert m.gate_ceiling(500.0) == pytest.approx(expect)
