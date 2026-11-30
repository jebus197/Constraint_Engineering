# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'batch_the_chunked_suite_2026-11-30', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ea395cbe2d604840eb5d70208c997e1e535503acc28d1b7df3e22f3f8d6afb5d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""An UNMARKED partial log cannot be recorded as the full suite.

The partial sentinel defends only a log that carries it. These cases carry no
sentinel at all -- a `-k` run, a `--lf` re-run, a hand-truncated tail -- and
each must still be refused, by the executed count rather than by a marker.
Panel seat `fable`, 2026-11-30.
"""
import json
import pathlib
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
import suite_record as sr  # noqa: E402

PRIOR = {"passed": 18385, "failed": 18, "skipped": 49, "xfailed": 2,
         "xpassed": 0, "errors": 1, "deselected": 0}


@pytest.fixture
def rec(tmp_path, monkeypatch):
    path = tmp_path / "suite_record.json"
    path.write_text(json.dumps(PRIOR))
    monkeypatch.setattr(sr, "RECORD", path)
    monkeypatch.setattr(sr, "_git", lambda *a: "")
    return path


def _log(tmp_path, text):
    p = tmp_path / "run.log"
    p.write_text(text)
    return p


@pytest.mark.parametrize("tail", [
    "48 passed in 45.00s",                                  # chunks 80-83, sentinel lost
    "========= 601 passed in 300.10s =========",            # --lf re-run of 22 files
    "12 passed, 18300 deselected in 20.00s",                # -k filtered
    "18000 passed, 400 deselected in 9000.00s",             # -k above the floor
])
def test_unmarked_partial_is_refused(rec, tmp_path, tail):
    before = rec.read_text()
    with pytest.raises(SystemExit, match="REFUSING"):
        sr.record(_log(tmp_path, tail), None, True)
    assert rec.read_text() == before, "a refused log still wrote the record"


def test_a_full_run_still_records(rec, tmp_path):
    out = sr.record(_log(tmp_path, "18400 passed, 22 failed in 11000.0s"), None, True)
    assert out["exit_code"] == 1 and out["passed"] == 18400
    assert json.loads(rec.read_text())["passed"] == 18400


def test_the_live_record_is_never_written_from_pytest(tmp_path, monkeypatch):
    #: The "live" path is a STAND-IN in tmp_path: the first version of this
    #: test used the real one, and under the mutation that disables the guard
    #: it wrote `passed: 18400` into resources/suite_record.json -- the very
    #: incident it guards, reproduced by the guard. Never again.
    stand_in = tmp_path / "live_suite_record.json"
    stand_in.write_text("{}")
    monkeypatch.setattr(sr, "_DEFAULT_RECORD", stand_in)
    monkeypatch.setattr(sr, "RECORD", stand_in)
    monkeypatch.setattr(sr, "_git", lambda *a: "")
    monkeypatch.setattr(sr, "_refuse_short_coverage", lambda *a: None)
    with pytest.raises(SystemExit, match="live suite record"):
        sr.record(_log(tmp_path, "18400 passed in 1.0s"), None, True)
    assert stand_in.read_text() == "{}"
