# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_the_seven_fixes_2026-12-05_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a433a714b02c3d2729036b071c1d44af9d7c77c1aa512ad3e529fcf0ef0c5caa
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A recorded chunk index is translated to the resuming run's chunk size, on
EVERY route including the module's own CLI.

Tickets frx:5869d6f5e92e (resume by index skips files) and frx:809e22a76aca
(the CLI printed the untranslated index).

HYPOTHESIS: no resume route -- resume_point(), or main()'s printed command --
starts after the first file of the first failing chunk.
FALSIFIED BY: any (recorded size, resume size, index) for which the returned or
printed chunk begins after that file, or a printed command that does not carry
the chunk size its index was computed at.
"""
import contextlib
import importlib.util
import io
import pathlib
import re

REPO = pathlib.Path(__file__).resolve().parents[2]


def _mod():
    spec = importlib.util.spec_from_file_location(
        "_cy_resume_t", REPO / "scripts" / "cy_resume_2026-12-01.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _log(tmp_path, size, chunk, marker=True):
    p = tmp_path / "suite_chunked_failures.log"
    head = f"=== RUN 2026-12-05T10:00:00+0000 chunk={size} start=1 ===\n" if marker else ""
    p.write_text(head + f"chunk {chunk:3d}  FAILED bench/tests/test_x.py::test_y - boom\n")
    return p


def test_resume_point_translates_the_recorded_index(tmp_path):
    m = _mod()
    idx, why = m.resume_point(chunk=12, faillog=_log(tmp_path, 6, 9),
                              ledger=tmp_path / "absent.jsonl")
    # chunk 9 at size 6 starts at 0-based file 48, which is chunk 5 at size 12
    assert idx == 5, (idx, why)
    assert "recorded at chunk size 6" in why


def test_the_cli_prints_the_translated_index_and_its_chunk_size(tmp_path):
    m = _mod()
    for board in (False, True):
        buf = io.StringIO()
        argv = ["--faillog", str(_log(tmp_path, 6, 9)), "--chunk", "12"]
        with contextlib.redirect_stdout(buf):
            assert m.main(argv + (["--board"] if board else [])) == 0
        out = buf.getvalue()
        starts = re.findall(r"(?:CDSFL_CHUNK_START=|--resume-from )(\d+)", out)
        assert starts == ["5"], (starts, out)
        onlys = re.findall(r"(?:CDSFL_CHUNK_ONLY=|--only )([\d,]+)", out)
        assert onlys == ["5"], (onlys, out)       # files 48..53 sit in chunk 5
        sizes = re.findall(r"(?:CDSFL_CHUNK=|--chunk )(\d+)", out)
        assert sizes == ["12", "12"], (sizes, out)


def test_no_size_pair_skips_a_file_and_none_re_runs_a_whole_chunk():
    m = _mod()
    skipped = 0
    for s in range(1, 25):
        for c in range(1, 25):
            for i in range(1, 40):
                first_file = (i - 1) * s                     # 0-based
                t = m.translate_chunk(i, s, c)
                start = (t - 1) * c
                skipped += start > first_file
                assert start <= first_file < start + c, (s, c, i, t)
                span = m.translate_span(i, s, c)
                covered = {f for k in span for f in range((k - 1) * c, k * c)}
                assert set(range(first_file, i * s)) <= covered, (s, c, i, span)
                assert all(set(range((k - 1) * c, k * c))
                           & set(range(first_file, i * s)) for k in span)
    assert skipped == 0


def test_a_log_with_no_size_says_so_rather_than_guessing(tmp_path):
    m = _mod()
    idx, why = m.resume_point(chunk=12, faillog=_log(tmp_path, 6, 9, marker=False),
                              ledger=tmp_path / "absent.jsonl")
    assert idx == 9 and "UNTRANSLATED" in why
    assert m.last_run_chunk_size(_log(tmp_path, 6, 9, marker=False)) is None


def test_the_same_size_is_unchanged(tmp_path):
    m = _mod()
    idx, why = m.resume_point(chunk=12, faillog=_log(tmp_path, 12, 9),
                              ledger=tmp_path / "absent.jsonl")
    assert idx == 9 and "translated" not in why
