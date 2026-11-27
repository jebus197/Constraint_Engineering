"""The local CLAUDE.md carries a DERIVED index, and it cannot go stale silently.

★ WHY. His instruction of 2026-11-26 had 2 halves and the second is the sharper:
order the file so it is machine readable rather than one huge bundle, AND
*"mechanise this resource too, since you also frequently forget to utilise
instructions, even when they are mainly in sight"*.

MEASURED BEFORE THE INDEX EXISTED: 133,164 characters across 991 lines under 40
headings, with nothing stating which sections are ENFORCED and which are prose a
reader must remember. The index names that split, and the column that matters is
the one reading UNMECHANISED -- 6 of 20 sections on the day it was built,
including the rule forbidding a simulated agent from carrying a real model's name,
which is a PROVENANCE rule, and the section stating the 3 formal project
standards. Those are exactly the rules most likely to be walked past.

WHAT THESE TESTS DEFEND, each a property the producer claims:
  * the block EXISTS and matches a fresh generation, so it cannot drift from the
    file it describes -- this is the whole point of deriving it;
  * the producer REFUSES rather than guessing when the markers are broken;
  * it does not index ITSELF, which would make the block grow on every run;
  * the UNMECHANISED count is REPORTED rather than hidden, because a number that
    is not printed is a number nobody acts on.
"""
import importlib.util
import pathlib
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
PRODUCER = REPO / "scripts" / "the_claude_md_index_2026-11-26.py"
TARGET = REPO / ".claude" / "CLAUDE.md"


@pytest.fixture(scope="module")
def mod():
    assert PRODUCER.is_file(), PRODUCER
    spec = importlib.util.spec_from_file_location("_idx", PRODUCER)
    m = importlib.util.module_from_spec(spec)
    sys.modules["_idx"] = m
    saved = sys.argv[:]
    sys.argv = [str(PRODUCER)]
    try:
        spec.loader.exec_module(m)
    finally:
        sys.argv = saved
    return m


def test_the_index_block_is_present_and_current():
    """THE PROPERTY. --check exits 1 when the block no longer matches the file."""
    r = subprocess.run([sys.executable, str(PRODUCER), "--check"],
                       cwd=REPO, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, (
        "the CLAUDE.md index is stale or absent; regenerate it with "
        f"`python3 {PRODUCER.relative_to(REPO)} --write`\n{r.stdout}\n{r.stderr}")
    assert "index is current" in r.stdout, r.stdout


def test_the_block_does_not_index_itself(mod):
    """Running twice must be idempotent, or the block grows every time."""
    text = TARGET.read_text(encoding="utf-8")
    assert text.count(mod.BEGIN) == 1, "more than 1 index block"
    assert text.count(mod.END) == 1
    stripped = mod.without_index(text)
    assert mod.BEGIN not in stripped
    secs = mod.sections(stripped)
    assert not any("INDEX — WHAT IS IN THIS FILE" in s["title"] for s in secs), (
        "the index indexes itself, so it will grow on every regeneration")


def test_every_section_is_listed_with_its_line_and_size(mod):
    text = TARGET.read_text(encoding="utf-8")
    i, j = text.index(mod.BEGIN), text.index(mod.END) + len(mod.END)
    block, stripped = text[i:j], mod.without_index(text)
    secs = mod.sections(stripped)
    assert len(secs) >= 15, f"only {len(secs)} sections found; the parse is wrong"
    for s in secs:
        assert f"| {s['line']} | {s['chars']} |" in block, (
            f"section at line {s['line']} is missing from the index")


def test_the_unmechanised_count_is_reported_not_hidden(mod):
    """A rule nothing enforces is the thing to surface, so the figure must be in
    the block itself and not only in the producer's console output."""
    text = TARGET.read_text(encoding="utf-8")
    i, j = text.index(mod.BEGIN), text.index(mod.END) + len(mod.END)
    block, stripped = text[i:j], mod.without_index(text)
    secs = mod.sections(stripped)
    un = [s for s in secs if not s["mechanisms"]]
    assert f"**{len(un)} of {len(secs)} sections name NO mechanism.**" in block, (
        "the unmechanised count is absent from the block")
    if un:
        assert "**UNMECHANISED**" in block, (
            "sections without a mechanism are not marked in the table")


def _main_with_clean_argv(mod, *args):
    """Call main() with an argv it can parse.

    Under pytest `sys.argv` carries pytest's own options, so argparse exits 2
    before the producer's own refusal can fire -- which would make a refusal test
    pass for entirely the wrong reason.
    """
    saved = sys.argv[:]
    sys.argv = ["the_claude_md_index_2026-11-26.py", *args]
    try:
        return mod.main()
    finally:
        sys.argv = saved


def test_writing_twice_changes_nothing(mod):
    """IDEMPOTENCE, and it is the property that caught the first version's bug.

    Insertion appended a newline the stripper did not consume, so every line
    number and character count shifted by 2 and the regenerated index differed
    from the written one. `--check` reported STALE on a block written seconds
    earlier."""
    import hashlib
    before = hashlib.sha256(TARGET.read_bytes()).hexdigest()
    r = subprocess.run([sys.executable, str(PRODUCER), "--write"],
                       cwd=REPO, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr[-400:]
    after = hashlib.sha256(TARGET.read_bytes()).hexdigest()
    assert before == after, (
        "a second --write changed the file, so insertion and removal are not "
        "inverses and the index will drift from what it describes")


def test_the_producer_refuses_a_half_present_marker(mod, tmp_path, monkeypatch):
    """IT REFUSES RATHER THAN GUESSING. With only 1 marker the block's extent is
    unknown, and overwriting on a guess would delete prose."""
    fake = tmp_path / "CLAUDE.md"
    fake.write_text("# Title\n\n" + mod.BEGIN + "\n\n## A section\n\ntext\n",
                    encoding="utf-8")
    monkeypatch.setattr(mod, "TARGET", fake)
    with pytest.raises(SystemExit) as exc:
        _main_with_clean_argv(mod)
    assert "exactly 1 of the 2 index markers" in str(exc.value), str(exc.value)


def test_the_producer_refuses_a_file_with_no_headings(mod, tmp_path, monkeypatch):
    fake = tmp_path / "CLAUDE.md"
    fake.write_text("# Title\n\nprose with no level-2 heading at all\n",
                    encoding="utf-8")
    monkeypatch.setattr(mod, "TARGET", fake)
    with pytest.raises(SystemExit) as exc:
        _main_with_clean_argv(mod)
    assert "no level-2 headings" in str(exc.value), str(exc.value)
