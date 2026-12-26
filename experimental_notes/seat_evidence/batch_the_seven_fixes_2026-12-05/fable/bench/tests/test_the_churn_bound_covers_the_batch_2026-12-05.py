# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_the_seven_fixes_2026-12-05', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1a082498b16305872e3145ffd67ea35357bc9b3cbce35742179dc401fb3fab86
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""C1's batch digest must see every changed source file, and a re-freeze must keep the row.

Three routes defeated `stale_stamps` without PANEL_STALE_OK on 2026-12-05 (panel
seat, executed): (1) the stamper never wrote the `<batch source set>` row, so the
re-freeze the refusal itself advises produced a table covering named artefacts
only; (2) `git status --porcelain` collapses an untracked directory to one line,
hashed as ABSENT, so edits inside it were invisible; (3) a staged rename prints
`old -> new`, also hashed as ABSENT. Each test CALLS the live functions against a
real git repository; none reads source text.
"""
import importlib.util
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]


def _load():
    spec = importlib.util.spec_from_file_location(
        "_confer_c1", REPO / "bench" / "confer_maths_panel_2026-09-05.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _git(cwd, *a):
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *a],
                   cwd=cwd, check=True, capture_output=True)


@pytest.fixture()
def tree(tmp_path, monkeypatch):
    m = _load()
    r = tmp_path / "r"
    (r / "scripts").mkdir(parents=True)
    (r / "scripts" / "named.py").write_text("named = 1\n")
    (r / "scripts" / "unnamed.py").write_text("unnamed = 1\n")
    (r / "scripts" / "moved.py").write_text("moved = 1\n" * 40)
    stamper = "stamp_the_brief_artefacts_2026-11-06.py"
    (r / "scripts" / stamper).write_bytes((REPO / "scripts" / stamper).read_bytes())
    (r / "bench" / "logs" / "round").mkdir(parents=True)
    _git(r, "init", "-q")
    _git(r, "add", "-A")
    _git(r, "commit", "-qm", "base")
    monkeypatch.setattr(m, "_REPO", r)
    return m, r


def test_a_file_inside_an_untracked_directory_moves_the_digest(tree):
    m, r = tree
    (r / "newpkg").mkdir()
    (r / "newpkg" / "guard.py").write_text("v = 1\n")
    before, _ = m.batch_source_digest()
    (r / "newpkg" / "guard.py").write_text("v = 2\n")
    after, _ = m.batch_source_digest()
    assert before != after, "an edit inside an untracked directory is invisible to C1"


def test_a_renamed_file_moves_the_digest_when_edited(tree):
    m, r = tree
    _git(r, "mv", "scripts/moved.py", "scripts/moved2.py")
    before, _ = m.batch_source_digest()
    with (r / "scripts" / "moved2.py").open("a") as fh:
        fh.write("x = 2\n")
    after, _ = m.batch_source_digest()
    assert before != after, "an edit to a staged rename is invisible to C1"


def test_the_refreeze_the_refusal_advises_keeps_the_batch_row(tree):
    m, r = tree
    (r / "scripts" / "named.py").write_text("named = 2\n")
    (r / "scripts" / "unnamed.py").write_text("unnamed = 2\n")
    brief = r / "bench" / "logs" / "round" / "BRIEF.md"
    brief.write_text("# T\n\n## BODY\n\nReview `scripts/named.py`.\n")
    # the route the REFUSAL prints: no table present, so dispatch rebuilds it.
    # These 2 calls are main()'s own, in main()'s order.
    prompt = m.stamp_brief_at_dispatch(brief, brief.read_text())
    prompt = m.freeze_batch_row(brief, prompt) if hasattr(m, "freeze_batch_row") else prompt
    assert prompt == brief.read_text(), "the seats must receive the frozen text"
    assert m.BATCH_ROW_NAME in brief.read_text(), (
        "the stamper wrote no batch row, so C1 covers named artefacts only")
    assert m.stale_stamps(brief) == [], "a fresh freeze must not be stale (false refusal)"
    (r / "scripts" / "unnamed.py").write_text("unnamed = 3\n")
    assert m.stale_stamps(brief), "work after the freeze on an UNNAMED file passed C1"


def test_a_brief_naming_no_artefact_is_still_frozen(tree):
    m, r = tree
    (r / "scripts" / "unnamed.py").write_text("unnamed = 2\n")
    brief = r / "bench" / "logs" / "round" / "BRIEF.md"
    brief.write_text("# T\n\n## BODY\n\nNo path is named here.\n")
    prompt = m.stamp_brief_at_dispatch(brief, brief.read_text())
    if hasattr(m, "freeze_batch_row"):
        m.freeze_batch_row(brief, prompt)
    assert m.stale_stamps(brief) == []
    (r / "scripts" / "unnamed.py").write_text("unnamed = 3\n")
    assert m.stale_stamps(brief), "a brief naming no artefact escaped C1 entirely"


def test_a_clean_tree_with_no_row_is_not_refused(tree):
    m, r = tree
    brief = r / "bench" / "logs" / "round" / "BRIEF.md"
    brief.write_text("# T\n\n## BODY\n\nNo path is named here.\n")
    assert m.stale_stamps(brief) == [], "false refusal on a clean tree"


def test_a_table_with_no_batch_row_is_not_clean_on_a_dirty_tree(tree):
    m, r = tree
    (r / "scripts" / "named.py").write_text("named = 2\n")
    import hashlib
    d = hashlib.sha256((r / "scripts" / "named.py").read_bytes()).hexdigest()[:16]
    brief = r / "BRIEF.md"
    brief.write_text("# T\n\n## ARTEFACT STAMPS AT DISPATCH\n\n| artefact | sha |\n|---|---|\n"
                     f"| `scripts/named.py` | `{d}` | 1 | x |\n\n## BODY\n")
    assert m.stale_stamps(brief), "a table lacking the batch row read as CLEAN"
