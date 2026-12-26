#!/usr/bin/env python3
"""The back-pointer amendment appends INLINE, refuses rather than guessing, and is idempotent.

DESTINATION `bench/tests/`. Entry B228's fix part (1), delivered by the fable seat
in the joint round of 2026-11-24 and landed as
`scripts/amend_the_split_originals_2026-11-24.py`.

WHY THIS FILE EXISTS, AND IT IS A DEBT THE BOARD NAMED. Landing that producer made
it the 1 NEWLY unreached producer in the tree, which
`bench/tests/test_an_unreached_producer_set_cannot_grow_2026-11-08.py` refuses on
sight -- a SET ratchet, so a non-empty newly-unreached list is a refusal and cannot
be paid off by discharging some other debt. `additive-standard`'s symmetric form
says the same thing without needing a ratchet at all: a producer wired to no
test is not an addition.

IT EXECUTES THE SUBJECT, never asserting on its source text. The project's rule is
that a test over a module's own prose proves only that the module describes itself
consistently; 4 defects here were found by running 2 forms against each other and
none by reading. So every case below CALLS `main()` against a CONSTRUCTED task list
in a temporary tree and reads the file back.

THE PROPERTY THAT MATTERS IS THE 3-LINE WINDOW. `task_list_markers.parse_entries`
binds an entry to the `<!-- task -->` marker on the line IMMEDIATELY after it, so an
amendment inserted as a NEW line silently strips the entry's state. The script's own
docstring records that its first draft did exactly that, measured as 13 entries
going state None. The first test below is that regression, stated as a property.
"""
from __future__ import annotations

import importlib.util
import pathlib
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
SUBJECT = REPO / "scripts" / "amend_the_split_originals_2026-11-24.py"


@pytest.fixture(scope="module")
def mod():
    assert SUBJECT.is_file(), SUBJECT
    spec = importlib.util.spec_from_file_location("amend_splits", SUBJECT)
    m = importlib.util.module_from_spec(spec)
    sys.modules["amend_splits"] = m
    spec.loader.exec_module(m)
    return m


def _tree(tmp_path: pathlib.Path, body: str) -> pathlib.Path:
    """A minimal tree the subject's own root finder accepts."""
    for d in ("bench", "hooks", "scripts", "experimental_notes"):
        (tmp_path / d).mkdir(exist_ok=True)
    p = tmp_path / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
    p.write_text(body, encoding="utf-8")
    return p


def _run(mod, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["amend"])
    return mod.main()


ENTRY = "**{c}. A HEADING FOR {c}** Added 2026-11-24. Body text for {c}.\n"
MARKER = "<!-- task: {c} | state: DONE | status: COMMITTED -->\n"


def _list_with(codes) -> str:
    out = ["# LIST\n", "\n"]
    for c in codes:
        out.append(ENTRY.format(c=c))
        out.append(MARKER.format(c=c))
        out.append("\n")
    out.append("*Written under CDSFL note standard v1.9.*\n")
    return "".join(out)


class TestTheThreeLineWindowSurvives:
    """THE REGRESSION THE SUBJECT'S OWN FIRST DRAFT CAUSED."""

    def test_the_marker_stays_on_the_line_after_its_entry(self, mod, tmp_path, monkeypatch):
        codes = sorted({c for c, _ in mod.SPLITS.items()})
        p = _tree(tmp_path, _list_with(codes))
        before = len(p.read_text(encoding="utf-8").splitlines())
        _run(mod, tmp_path, monkeypatch)
        lines = p.read_text(encoding="utf-8").splitlines()
        assert len(lines) == before, (
            "the amendment added a LINE; it must append to the entry's own line, "
            "because the marker must stay in the 3-line window parse_entries uses")
        for i, l in enumerate(lines):
            if l.startswith("**B") and ". A HEADING FOR" in l:
                assert lines[i + 1].startswith("<!-- task:"), (
                    f"line {i+2} is not the marker for the entry above it: {lines[i+1][:60]!r}")

    def test_every_amended_entry_names_its_split(self, mod, tmp_path, monkeypatch):
        codes = sorted({c for c, _ in mod.SPLITS.items()})
        p = _tree(tmp_path, _list_with(codes))
        _run(mod, tmp_path, monkeypatch)
        txt = p.read_text(encoding="utf-8")
        for orig, (split, tid) in mod.SPLITS.items():
            #: ★ THE EXPECTED TEXT IS DERIVED FROM THE SUBJECT, NEVER SPELT HERE.
            #: A first version hardcoded `SPLIT OUT AS {split}`; the subject was
            #: then de-shouted to sentence case and this guard went red against a
            #: CORRECT subject -- a correction landing in 1 file and not its
            #: sibling, which this project records as a recurring defect.
            expected = mod.AMEND.format(orig=orig, split=split, tid=tid).strip()
            assert expected in txt, f"{orig} does not carry the amendment verbatim"
            assert tid in txt, f"{orig} does not carry {split}'s ticket id"


class TestItRefusesRatherThanGuessing:
    """A WRONG WRITE TO THE TASK LIST IS WORSE THAN A REFUSAL."""

    def test_a_missing_entry_refuses_and_writes_nothing(self, mod, tmp_path, monkeypatch):
        codes = sorted({c for c, _ in mod.SPLITS.items()})[1:]      # drop 1
        p = _tree(tmp_path, _list_with(codes))
        before = p.read_text(encoding="utf-8")
        with pytest.raises(SystemExit) as e:
            _run(mod, tmp_path, monkeypatch)
        assert "no entry line" in str(e.value), str(e.value)
        assert p.read_text(encoding="utf-8") == before, (
            "it refused AND wrote; a refusal must leave the file untouched")

    def test_a_marker_not_on_the_next_line_refuses(self, mod, tmp_path, monkeypatch):
        codes = sorted({c for c, _ in mod.SPLITS.items()})
        body = _list_with(codes).replace(
            MARKER.format(c=codes[0]), "\n" + MARKER.format(c=codes[0]), 1)
        p = _tree(tmp_path, body)
        before = p.read_text(encoding="utf-8")
        with pytest.raises(SystemExit) as e:
            _run(mod, tmp_path, monkeypatch)
        assert "marker is not on the next line" in str(e.value), str(e.value)
        assert p.read_text(encoding="utf-8") == before


class TestItIsIdempotent:
    """RUNNING IT TWICE MUST NOT DOUBLE AN AMENDMENT."""

    def test_the_second_run_writes_nothing_new(self, mod, tmp_path, monkeypatch):
        codes = sorted({c for c, _ in mod.SPLITS.items()})
        p = _tree(tmp_path, _list_with(codes))
        _run(mod, tmp_path, monkeypatch)
        once = p.read_text(encoding="utf-8")
        _run(mod, tmp_path, monkeypatch)
        twice = p.read_text(encoding="utf-8")
        assert once == twice, "the second run changed the file"
        for orig, (split, tid) in mod.SPLITS.items():
            expected = mod.AMEND.format(orig=orig, split=split, tid=tid).strip()
            assert twice.count(expected) == 1, (
                f"{orig}'s amendment appears more than once after 2 runs")


class TestTheBrokenShapeIsRepairedNotRefused:
    """A TREE CARRYING THE FIRST DRAFT'S STANDALONE LINE IS FIXED IN PLACE."""

    def test_a_standalone_amendment_line_is_removed(self, mod, tmp_path, monkeypatch):
        codes = sorted({c for c, _ in mod.SPLITS.items()})
        orig = codes[0]
        #: BUILT FROM THE SUBJECT'S OWN `BROKEN` PATTERN, so a casing change in
        #: the subject cannot leave this test asserting a shape it no longer makes.
        stray = ("**Amendment to " + orig + ", 2026-11-24, from the free panel's "
                 "joint round, completing B228's fix part (1).** stray line\n")
        assert mod.BROKEN.match(stray.strip()), (
            "the stray line this test plants is not one the subject recognises; "
            "derive it from mod.BROKEN rather than spelling it")
        body = _list_with(codes).replace(ENTRY.format(c=orig),
                                         ENTRY.format(c=orig) + stray, 1)
        p = _tree(tmp_path, body)
        _run(mod, tmp_path, monkeypatch)
        lines = p.read_text(encoding="utf-8").splitlines()
        assert not [l for l in lines if mod.BROKEN.match(l)], (
            "the first draft's standalone line survived; it must be removed so a "
            "tree carrying the broken shape is repaired rather than left")
        for i, l in enumerate(lines):
            if l.startswith("**B") and ". A HEADING FOR" in l:
                assert lines[i + 1].startswith("<!-- task:")


class TestTheSubjectIsNotTrustedOnItsOwnWord:
    """B91 IS EXCLUDED DELIBERATELY AND THAT MUST BE TRUE OF THE DATA, NOT THE PROSE."""

    def test_b91_is_not_in_the_splits_map(self, mod):
        assert "B91" not in mod.SPLITS, (
            "B91's buried half is the option B94 omits, recorded when B230 was "
            "withdrawn, so it must not be amended as though it had a split")

    def test_every_mapped_split_is_distinct(self, mod):
        splits = [s for s, _t in mod.SPLITS.values()]
        assert len(splits) == len(set(splits)), f"a split is claimed twice: {splits}"


COLLAPSE = REPO / "scripts" / "collapse_the_duplicated_amendments_2026-11-24.py"


@pytest.fixture(scope="module")
def collapse():
    assert COLLAPSE.is_file(), COLLAPSE
    spec = importlib.util.spec_from_file_location("collapse_dupes", COLLAPSE)
    m = importlib.util.module_from_spec(spec)
    sys.modules["collapse_dupes"] = m
    spec.loader.exec_module(m)
    return m


def _list_with_copies(mod, codes, n: int) -> str:
    """A task list whose entry lines each carry `n` copies of the real amendment."""
    out = ["# LIST\n", "\n"]
    for c in codes:
        split, tid = mod.SPLITS[c]
        amend = mod.AMEND.format(orig=c, split=split, tid=tid)
        out.append(ENTRY.format(c=c).rstrip("\n") + amend * n + "\n")
        out.append(MARKER.format(c=c))
        out.append("\n")
    out.append("*Written under CDSFL note standard v1.9.*\n")
    return "".join(out)


class TestTheDuplicateCollapseIsLossless:
    """THE REPAIR FOR THE INCIDENT OF 2026-11-24, AND THE INCIDENT ITSELF AS A TEST.

    286 copies of the back-pointer amendment reached the live master task list,
    22 on each of 13 entry lines, because the producer resolved its target from
    `__file__` while THIS guard chdir'd into a temporary tree. Every run of the
    guard appended another copy, and the guard reported success while its own
    temporary file stayed empty -- the tell being a producer that printed
    `written: 13` against a file that contained none of them.
    """

    def test_a_dry_run_writes_nothing(self, mod, collapse, tmp_path, monkeypatch):
        codes = sorted(mod.SPLITS, key=lambda c: int(c[1:]))
        p = _tree(tmp_path, _list_with_copies(mod, codes, 5))
        before = p.read_text(encoding="utf-8")
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sys, "argv", ["collapse"])
        assert collapse.main() == 0
        assert p.read_text(encoding="utf-8") == before, (
            "a dry run wrote to the file; a dry run that writes is not a dry run")

    def test_it_collapses_to_exactly_one_copy_losslessly(
            self, mod, collapse, tmp_path, monkeypatch):
        codes = sorted(mod.SPLITS, key=lambda c: int(c[1:]))
        n = 7
        p = _tree(tmp_path, _list_with_copies(mod, codes, n))
        before = p.read_text(encoding="utf-8")
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sys, "argv", ["collapse", "--apply"])
        assert collapse.main() == 0
        after = p.read_text(encoding="utf-8")
        expected = before
        for orig in codes:
            split, tid = mod.SPLITS[orig]
            amend = mod.AMEND.format(orig=orig, split=split, tid=tid)
            assert after.count(amend) == 1, f"{orig} is not down to 1 copy"
            #: LOSSLESS: the only change is (n-1) copies of exactly that text.
            expected = expected.replace(amend * n, amend, 1)
        assert after == expected, (
            "the collapse changed bytes other than the duplicate amendments")

    def test_a_second_run_is_a_no_op(self, mod, collapse, tmp_path, monkeypatch):
        codes = sorted(mod.SPLITS, key=lambda c: int(c[1:]))
        p = _tree(tmp_path, _list_with_copies(mod, codes, 3))
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sys, "argv", ["collapse", "--apply"])
        assert collapse.main() == 0
        once = p.read_text(encoding="utf-8")
        assert collapse.main() == 0
        assert p.read_text(encoding="utf-8") == once, "the second run changed the file"

    def test_a_missing_amendment_refuses(self, mod, collapse, tmp_path, monkeypatch):
        codes = sorted(mod.SPLITS, key=lambda c: int(c[1:]))
        body = _list_with_copies(mod, codes, 4)
        gone = codes[0]
        split, tid = mod.SPLITS[gone]
        body = body.replace(mod.AMEND.format(orig=gone, split=split, tid=tid), "")
        p = _tree(tmp_path, body)
        before = p.read_text(encoding="utf-8")
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sys, "argv", ["collapse", "--apply"])
        with pytest.raises(SystemExit):
            collapse.main()
        assert p.read_text(encoding="utf-8") == before, (
            "it refused but had already written; a refusal must leave the file alone")

    def test_it_targets_the_working_directory_not_its_own_location(
            self, mod, collapse, tmp_path, monkeypatch):
        """★ THE INCIDENT, AS A PROPERTY. This is the test that would have caught it.

        Run against a temporary tree, the producer must not touch the real task
        list. A producer that resolves its data from `__file__` passes every
        other test here and still edits production on each run.
        """
        live = REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
        before = live.read_bytes() if live.is_file() else None
        codes = sorted(mod.SPLITS, key=lambda c: int(c[1:]))
        p = _tree(tmp_path, _list_with_copies(mod, codes, 6))
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sys, "argv", ["collapse", "--apply"])
        assert collapse.main() == 0
        #: ★ THE POSITIVE HALF, AND IT IS WHAT MAKES THIS NON-VACUOUS. Asserting
        #: only that the live file is unchanged passes trivially when the live
        #: file is already collapsed -- which it is. So require that the TEMP
        #: tree was the one acted on.
        txt = p.read_text(encoding="utf-8")
        for orig in codes:
            split, tid = mod.SPLITS[orig]
            amend = mod.AMEND.format(orig=orig, split=split, tid=tid)
            assert txt.count(amend) == 1, (
                f"{orig} was not collapsed in the temporary tree; the producer "
                f"acted somewhere else")
        if before is not None:
            assert live.read_bytes() == before, (
                "running in a temporary tree modified the REAL task list; the "
                "producer is resolving its target from __file__ rather than cwd")

    def test_the_amendment_producer_also_targets_the_working_directory(
            self, mod, tmp_path, monkeypatch):
        """The same property for the amendment producer, which caused the incident."""
        live = REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
        before = live.read_bytes() if live.is_file() else None
        codes = sorted(mod.SPLITS, key=lambda c: int(c[1:]))
        p = _tree(tmp_path, _list_with(codes))
        _run(mod, tmp_path, monkeypatch)
        #: ★ POSITIVE HALF FIRST: the live file is ALREADY amended, so "live
        #: unchanged" passes on its own even when the producer edits it. The
        #: load-bearing assertion is that the TEMP tree received the write.
        txt = p.read_text(encoding="utf-8")
        for orig in codes:
            split, tid = mod.SPLITS[orig]
            expected = mod.AMEND.format(orig=orig, split=split, tid=tid).strip()
            assert expected in txt, (
                f"{orig} was not amended in the temporary tree; the producer "
                f"resolved its target from __file__ rather than cwd")
        if before is not None:
            assert live.read_bytes() == before, (
                "running in a temporary tree modified the REAL task list")
