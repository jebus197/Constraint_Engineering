#!/usr/bin/env python3
"""Splitting an index heading onto its own line registers its pointers and loses none.

DESTINATION `bench/tests/`. Entry B240, 2026-11-24. Subject:
`scripts/split_the_index_heading_2026-11-24.py`.

THE DEFECT IT REPAIRS. The memory index scanner registers a pointer only when its
LINE begins with `- `. 1 line began with the section heading
`**MY INSTRUMENTS ARE THE WEAK POINT.**` and carried 54 pointers behind it, so 54
of 159 pointers were orphaned -- 0.339623, Wilson [0.270570, 0.416242] -- naming 54
distinct memory files, each unrecallable through the index.

WHY A GUARD AND NOT JUST THE FIX. A repair that LOSES a pointer is worse than the
orphaning it cures, because an orphaned pointer is still in the file and a deleted
one is gone. So the property that matters is not "more pointers register" but
"every pointer survives AND more register", and both halves are asserted below.

IT EXECUTES THE SUBJECT on constructed indexes in a temporary directory. No case
reads the live index, so the guard cannot pass merely because the live file happens
to be in a good state -- the failure this project records as a guard that needs a
live defect to be meaningful.
"""
from __future__ import annotations

import importlib.util
import pathlib
import re
import sys

import pytest


def _repo() -> pathlib.Path:
    for start in (pathlib.Path.cwd().resolve(), pathlib.Path(__file__).resolve()):
        for c in [start] + list(start.parents):
            if ((c / "bench").is_dir() and (c / "hooks").is_dir()
                    and (c / "scripts").is_dir()):
                return c
    raise AssertionError("cannot locate the repository root by marker")


REPO = _repo()
SUBJECT = REPO / "scripts" / "split_the_index_heading_2026-11-24.py"
LINK = re.compile(r"\[[^\]]+\]\([^)]+\.md\)")


@pytest.fixture(scope="module")
def mod():
    assert SUBJECT.is_file(), SUBJECT
    spec = importlib.util.spec_from_file_location("split_heading", SUBJECT)
    m = importlib.util.module_from_spec(spec)
    sys.modules["split_heading"] = m
    spec.loader.exec_module(m)
    return m


def _index(tmp_path, body: str) -> pathlib.Path:
    p = tmp_path / "MEMORY.md"
    p.write_text(body, encoding="utf-8")
    return p


def _run(mod, path, monkeypatch, apply=True):
    argv = ["split", "--path", str(path)] + (["--apply"] if apply else [])
    monkeypatch.setattr(sys, "argv", argv)
    return mod.main()


def _counts(p: pathlib.Path):
    lines = p.read_text(encoding="utf-8").split("\n")
    total = sum(len(LINK.findall(l)) for l in lines)
    reg = sum(len(LINK.findall(l)) for l in lines if l.startswith("- "))
    return total, reg


PTR = "[{t}](feedback_{t}_2026-11-24.md) a hook."
GOOD = "# Index\n\n- [a](feedback_a_2026-11-24.md) hook.\n"


def _with_heading(n: int) -> str:
    ptrs = " · ".join(PTR.format(t=f"p{i}") for i in range(n))
    return GOOD + "\n" + mod_head() + " · " + ptrs + "\n"


def mod_head() -> str:
    return "**MY INSTRUMENTS ARE THE WEAK POINT.**"


class TestEveryPointerSurvivesAndMoreRegister:
    """THE PROPERTY, BOTH HALVES. Losing a pointer is worse than orphaning it."""

    @pytest.mark.parametrize("n", [1, 5, 54])
    def test_pointers_are_preserved_and_registered(self, mod, tmp_path, monkeypatch, n):
        p = _index(tmp_path, _with_heading(n))
        before_total, before_reg = _counts(p)
        _run(mod, p, monkeypatch)
        after_total, after_reg = _counts(p)
        assert after_total == before_total, (
            f"the split changed the pointer count {before_total} -> {after_total}; "
            "a lost pointer is worse than an orphaned one")
        assert after_reg == before_reg + n, (
            f"{n} pointer(s) should have become registered; "
            f"registered went {before_reg} -> {after_reg}")
        assert after_total == after_reg, "some pointer is still orphaned"

    def test_the_heading_keeps_its_own_line(self, mod, tmp_path, monkeypatch):
        p = _index(tmp_path, _with_heading(3))
        _run(mod, p, monkeypatch)
        lines = p.read_text(encoding="utf-8").split("\n")
        hits = [i for i, l in enumerate(lines) if l.startswith(mod_head())]
        assert len(hits) == 1, f"the heading appears on {len(hits)} line(s)"
        i = hits[0]
        assert lines[i].strip() == mod_head(), (
            f"the heading line still carries content: {lines[i][:70]!r}")
        assert lines[i + 1].startswith("- "), (
            f"the line after the heading does not register: {lines[i+1][:70]!r}")


class TestItRefusesRatherThanGuessing:
    def test_an_absent_heading_refuses(self, mod, tmp_path, monkeypatch):
        p = _index(tmp_path, GOOD)
        before = p.read_text(encoding="utf-8")
        with pytest.raises(SystemExit) as e:
            _run(mod, p, monkeypatch)
        assert "expected 1" in str(e.value), str(e.value)
        assert p.read_text(encoding="utf-8") == before

    def test_two_headings_refuse(self, mod, tmp_path, monkeypatch):
        p = _index(tmp_path, _with_heading(2) + mod_head() + " · " + PTR.format(t="z") + "\n")
        before = p.read_text(encoding="utf-8")
        with pytest.raises(SystemExit) as e:
            _run(mod, p, monkeypatch)
        assert "expected 1" in str(e.value), str(e.value)
        assert p.read_text(encoding="utf-8") == before

    def test_a_heading_with_no_pointers_refuses(self, mod, tmp_path, monkeypatch):
        p = _index(tmp_path, GOOD + "\n" + mod_head() + "\n")
        with pytest.raises(SystemExit) as e:
            _run(mod, p, monkeypatch)
        assert "no pointers" in str(e.value), str(e.value)

    def test_an_over_long_entry_refuses(self, mod, tmp_path, monkeypatch):
        long_hook = "x" * 200
        line = mod_head() + " · [t](feedback_t_2026-11-24.md) " + long_hook
        p = _index(tmp_path, GOOD + "\n" + line + "\n")
        before = p.read_text(encoding="utf-8")
        with pytest.raises(SystemExit) as e:
            _run(mod, p, monkeypatch)
        assert "one-line rule" in str(e.value), str(e.value)
        assert p.read_text(encoding="utf-8") == before, (
            "it refused AND wrote; a refusal must leave the file untouched")


class TestTheDryRunWritesNothing:
    def test_without_apply_the_file_is_unchanged(self, mod, tmp_path, monkeypatch):
        p = _index(tmp_path, _with_heading(4))
        before = p.read_text(encoding="utf-8")
        _run(mod, p, monkeypatch, apply=False)
        assert p.read_text(encoding="utf-8") == before


class TestItIsIdempotentByRefusal:
    """A SECOND RUN MUST NOT DOUBLE THE SPLIT, AND THE REFUSAL IT GIVES WAS
    DERIVED BY READING THE SUBJECT RATHER THAN GUESSED.

    After a successful split the heading sits ALONE on its line, so `plan()` finds
    it, sees the line does not begin `- `, and then finds NOTHING after the
    heading -- so it refuses on the empty remainder, not on the already-registers
    branch. A first version of this test asserted the latter and would have gone
    red against a correct subject."""

    def test_a_second_run_refuses_on_the_empty_remainder(
            self, mod, tmp_path, monkeypatch):
        p = _index(tmp_path, _with_heading(3))
        _run(mod, p, monkeypatch)
        once = p.read_text(encoding="utf-8")
        with pytest.raises(SystemExit) as e:
            _run(mod, p, monkeypatch)
        assert "no pointers" in str(e.value), (
            f"the second run refused for an unexpected reason: {e.value}")
        assert p.read_text(encoding="utf-8") == once, "the second run changed the file"
