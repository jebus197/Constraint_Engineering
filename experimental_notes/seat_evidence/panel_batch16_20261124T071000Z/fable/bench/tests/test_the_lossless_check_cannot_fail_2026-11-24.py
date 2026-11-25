# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'panel_batch16_20261124T071000Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c5d993bacb2b07079ef1d883ceac136a78fedb2364106d57a1e705170201695a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""The collapse's length assert is a split/join identity, so it refuses nothing.

DESTINATION `bench/tests/`. 2026-11-24, panel seat, batch-16 review target 1.
Subject: `scripts/collapse_the_duplicated_amendments_2026-11-24.py`.

THE CLAIM UNDER TEST. The subject's docstring says "IT IS LOSSLESS BY
CONSTRUCTION" and backs it with 2 asserts: the rebuilt line is shorter by
exactly (n-1)*len(amend), and contains the amendment once. Both are
IDENTITIES of `str.split`/`str.join`: for ANY line and ANY substring they
hold by construction, so the check cannot fail on any input and therefore
proves nothing about WHICH occurrences were removed.

THE CONCRETE LOSS INPUT. A line carrying 21 producer-appended duplicates AND
1 legitimate occurrence quoted inside another sentence: the old logic
collapses all 22 to 1, destroying the quotation's occurrence, and both
asserts pass. Per-line length arithmetic is therefore NOT sufficient to
prove nothing else was removed.

THE FIX UNDER TEST. `collapse_line` refuses when the copies are not
contiguous (a non-empty part between 2 copies), which accepts the real
defect shape -- back-to-back appends -- and refuses the quotation shape.
Measured on the live task list 2026-11-24: every one of the 13 amendments
occurs exactly once in the whole file, so the hazard was latent there, not
realised.
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys

import pytest


def _repo() -> pathlib.Path:
    for start in (pathlib.Path.cwd().resolve(), pathlib.Path(__file__).resolve()):
        for c in [start] + list(start.parents):
            if (c / "bench").is_dir() and (c / "hooks").is_dir() and (c / "scripts").is_dir():
                return c
    raise AssertionError("cannot locate the repository root by marker")


REPO = _repo()
SUBJECT = REPO / "scripts" / "collapse_the_duplicated_amendments_2026-11-24.py"


@pytest.fixture(scope="module")
def mod():
    spec = importlib.util.spec_from_file_location("collapse_ro", SUBJECT)
    m = importlib.util.module_from_spec(spec)
    sys.modules["collapse_ro"] = m
    spec.loader.exec_module(m)
    return m


AMEND = " **Amendment to B9, 2026-11-24.** split out as B99. No ruling is requested."


def _old_collapse(line: str, amend: str):
    """The subject's ORIGINAL per-line logic, reproduced verbatim in shape."""
    n = line.count(amend)
    parts = line.split(amend)
    rebuilt = parts[0] + amend + "".join(parts[1:])
    assert len(rebuilt) == len(line) - (n - 1) * len(amend)
    assert rebuilt.count(amend) == 1
    return rebuilt


class TestTheLengthAssertIsAnIdentity:
    def test_it_holds_on_every_constructed_input(self):
        """Fuzz over shapes incl. interleaved and quoted occurrences: the
        length assert NEVER fires, so it has no refuting power at all."""
        shapes = []
        for n in (2, 3, 22):
            shapes.append("**B9. entry.**" + AMEND * n + "\n")           # contiguous
            shapes.append("**B9. x**" + AMEND + " MID " + AMEND * (n - 1))  # interleaved
            shapes.append("pre '" + AMEND + "' quoted." + AMEND * n)     # quoted + dups
        for line in shapes:
            _old_collapse(line, AMEND)  # must not raise, for ANY of these

    def test_the_loss_case_passes_the_old_check_and_loses_the_quotation(self):
        #: the kept copy is always the FIRST, so when the producer's
        #: duplicates precede a legitimate quoted occurrence, the quotation
        #: is gutted while both asserts pass. (With the quote first, the
        #: entry's own appended copy is the one that vanishes instead --
        #: either way one legitimate occurrence is destroyed.)
        quoted = "as B242 records verbatim: '" + AMEND + "' end of quote."
        line = "**B9. entry.**" + AMEND * 21 + " " + quoted + "\n"
        rebuilt = _old_collapse(line, AMEND)   # both asserts pass inside
        assert quoted not in rebuilt, (
            "the quotation survived; the loss case did not reproduce")
        assert "verbatim: ''" in rebuilt, (
            "expected the quotation emptied -- its occurrence removed")
        assert rebuilt.count(AMEND) == 1


class TestTheContiguityFixRefusesWhatArithmeticCannot:
    def test_the_real_defect_shape_still_collapses(self, mod):
        line = "**B9. entry.**" + AMEND * 22 + "\n"
        out = mod.collapse_line(line, AMEND)
        assert out == "**B9. entry.**" + AMEND + "\n"

    def test_a_single_copy_is_untouched(self, mod):
        line = "**B9. entry.**" + AMEND + "\n"
        assert mod.collapse_line(line, AMEND) == line

    def test_the_quotation_shape_is_refused(self, mod):
        line = ("**B9. entry.** quoted: '" + AMEND + "'." + AMEND * 21 + "\n")
        with pytest.raises(SystemExit):
            mod.collapse_line(line, AMEND)

    def test_an_interleaved_copy_is_refused(self, mod):
        line = "**B9. x**" + AMEND + " REAL CONTENT BETWEEN " + AMEND + "\n"
        with pytest.raises(SystemExit):
            mod.collapse_line(line, AMEND)
