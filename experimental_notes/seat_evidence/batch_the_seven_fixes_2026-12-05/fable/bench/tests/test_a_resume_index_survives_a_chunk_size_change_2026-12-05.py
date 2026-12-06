# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_the_seven_fixes_2026-12-05', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: acfc959e4f0d777b0d1fb098df9975f4988775e595803742e707386269e0447a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A resume from the failure log must not skip a file when --chunk changed.

frx:5869d6f5e92e. CALLS `resume_point` on a log in the writer's own format; the
skipped-file count is computed from the returned index, not read from text.
"""
import importlib.util
import itertools
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
_sp = importlib.util.spec_from_file_location(
    "_cy_resume_t", REPO / "scripts" / "cy_resume_2026-12-01.py")
cy = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(cy)


def _skipped(tmp_path, was, idx, now, marker=True):
    log = tmp_path / f"f_{was}_{idx}_{now}.log"
    head = f"=== RUN 2026-12-05T10:00:00+0000 chunk={was} start=1 ===\n" if marker else ""
    log.write_text(head + f"chunk {idx:3d}  FAILED bench/tests/test_x.py::t - boom\n")
    got, _why = cy.resume_point(files=None, chunk=now, faillog=log,
                                ledger=tmp_path / "absent.jsonl")
    first_unverified = (idx - 1) * was
    return (got - 1) * now - first_unverified


def test_the_measured_case_skips_nothing(tmp_path):
    assert _skipped(tmp_path, was=6, idx=9, now=12) <= 0


def test_no_size_pair_skips_a_file(tmp_path):
    bad = [(w, i, n) for w, i, n in itertools.product(range(1, 16), repeat=3)
           if _skipped(tmp_path, w, i, n) > 0]
    assert not bad, f"{len(bad)} of 3375 (was, idx, now) skip a file, e.g. {bad[:3]}"


def test_an_unchanged_size_resumes_at_the_same_chunk(tmp_path):
    for w, i in itertools.product(range(1, 16), repeat=2):
        assert _skipped(tmp_path, w, i, w) == 0


def test_the_resume_overlaps_by_less_than_one_chunk(tmp_path):
    # not skipping is necessary; re-running more than 1 chunk's worth would make
    # the translation a full re-run in disguise
    for w, i, n in itertools.product(range(1, 16), repeat=3):
        assert -n < _skipped(tmp_path, w, i, n) <= 0
