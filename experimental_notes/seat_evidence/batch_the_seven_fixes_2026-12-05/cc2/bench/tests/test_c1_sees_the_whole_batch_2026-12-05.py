# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'batch_the_seven_fixes_2026-12-05', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e4e2326e759c1469ae101d29bdf8487499f4ab81b375ef7d0b549e52007ca3d9
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""C1 must see edits the digest used to miss, and must not refuse a fresh brief.

Panel 2026-12-05. Each case drives the REAL functions in a throwaway git repo.
"""
import importlib.util, os, pathlib, subprocess, time
import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]


@pytest.fixture
def m(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location(
        "_cmp_c1", REPO / "bench" / "confer_maths_panel_2026-09-05.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    g = tmp_path / "g"
    g.mkdir()
    run = lambda *a: subprocess.run(a, cwd=g, capture_output=True, text=True, check=True)
    run("git", "init", "-q")
    (g / "a.py").write_text("x=1\n")
    run("git", "add", ".")
    run("git", "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-qm", "i")
    monkeypatch.setattr(mod, "_REPO", g)
    mod._g, mod._run = g, run
    return mod


def test_an_edit_inside_a_new_untracked_directory_moves_the_digest(m):
    (m._g / "newguards").mkdir()
    (m._g / "newguards" / "g.py").write_text("ok=1\n")
    before = m.batch_source_digest()
    (m._g / "newguards" / "g.py").write_text("ok=0\n")
    assert m.batch_source_digest() != before


def test_an_edit_to_a_renamed_file_moves_the_digest(m):
    m._run("git", "mv", "a.py", "b.py")
    before = m.batch_source_digest()
    (m._g / "b.py").write_text("x=2\n")
    assert m.batch_source_digest() != before


def test_the_production_stamp_carries_the_batch_row(m, tmp_path):
    (m._g / "scripts").mkdir()
    for n in ("stamp_the_brief_artefacts_2026-11-06.py", "_cli_help.py"):
        if (REPO / "scripts" / n).is_file():
            (m._g / "scripts" / n).write_text((REPO / "scripts" / n).read_text())
    m._run("git", "add", "scripts")
    m._run("git", "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-qm", "s")
    (m._g / "a.py").write_text("x=3\n")
    b = tmp_path / "BRIEF.md"
    b.write_text("# t\n\n## S\n\nsee `a.py`\n")
    out = m.stamp_brief_at_dispatch(b, b.read_text())
    assert m.BATCH_ROW_NAME in out
    assert m.stale_stamps(b) == []
    (m._g / "a.py").write_text("x=4\n")
    assert [r for r, *_ in m.stale_stamps(b)] == ["a.py", m.BATCH_ROW_NAME]


def test_an_unstamped_brief_outrun_by_the_tree_is_caught(m, tmp_path):
    b = tmp_path / "BRIEF.md"
    b.write_text("# t\n\n## S\n\nbody\n")
    old = time.time() - 100
    os.utime(b, (old, old))
    (m._g / "a.py").write_text("x=5\n")
    assert m.unstamped_brief_outrun(b) == ["a.py"]


def test_a_brief_written_after_the_work_is_not_refused(m, tmp_path):
    (m._g / "a.py").write_text("x=6\n")
    old = time.time() - 100
    os.utime(m._g / "a.py", (old, old))
    b = tmp_path / "BRIEF.md"
    b.write_text("# t\n\n## S\n\nbody\n")
    assert m.unstamped_brief_outrun(b) == []
