"""The runway is measured against the point sv REFUSES, not the loader's cut.

THE DEFECT, from decision 28 of 2026-11-08. `cdsfl_sv` refuses a save at a
FRACTION of the loader's limit, and `headroom` returned the distance to the
LOADER's limit. So every runway figure overstated by exactly the reserve, and
`entries_left` inherited it through its character branch: with the index at
23,674 characters sv reported 1,326 characters and room for 11 more entries,
where 76 characters and 0 entries remained before its own refusal. The lines
budget had the same shape, 124 reported against 114 remaining. The
overstatement was 1,250 of 25,000 and 10 of 200 -- the reserve itself, which is
the signature of the cause rather than a coincidence. The instrument built to
warn about the limit was the thing hiding it.

AND HIS RULING NAMED A LIMIT THAT COULD NOT MOVE. Decision 28 option 1 is
*"Raise the character limit"*, and the entry told him the limit is "a loader
budget rather than a physical constraint". `_MEMORY_INDEX_LIMIT_CHARS` is
neither ours nor a preference: it is read out of the installed binary that
enforces it. Re-extracted 2026-11-08 it is still 25000, with 200 lines and the
enforcing function unchanged. Raising our constant past the loader's would not
enlarge the index, it would let the loader TRUNCATE it silently. So the ruling
moved the only limit that is ours, the reserve, 0.95 -> 0.98.

THE 2 CHANGES BELONG TOGETHER AND THAT IS WHY THEY ARE 1 COMMIT. Shrinking the
reserve makes the margin thinner; leaving the report overstated would have made
a thinner margin invisible as well. Neither is safe without the other.
"""
from __future__ import annotations

import importlib.util
import pathlib
import re
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
SV = REPO / "scripts/cdsfl_sv.py"
BINARY = pathlib.Path(
    "/opt/homebrew/lib/node_modules/@anthropic-ai/claude-code/bin/claude.exe")


@pytest.fixture(scope="module")
def sv():
    sys.path.insert(0, str(REPO / "scripts"))
    spec = importlib.util.spec_from_file_location("_sv_runway", SV)
    m = importlib.util.module_from_spec(spec)
    sys.modules["_sv_runway"] = m
    spec.loader.exec_module(m)
    return m


def _audit(sv, chars: int, lines: int, median: int = 394):
    """An audit object carrying only what the runway properties read.

    The class is FOUND by the properties it carries rather than by its name, so
    a rename does not silently make this guard skip; and it takes a required
    `path`, which is supplied as a path that need not exist because nothing
    here reads the file.
    """
    cls = next((getattr(sv, n) for n in dir(sv)
                if isinstance(getattr(sv, n), type)
                and hasattr(getattr(sv, n), "headroom")
                and hasattr(getattr(sv, n), "entries_left")), None)
    assert cls is not None, "the audit class carrying `headroom` was not found"
    a = cls(path=pathlib.Path("/nonexistent/MEMORY.md"))
    a.chars, a.lines, a.median_entry = chars, lines, median
    return a


class TestTheReferencePointIsTheRefusal:
    def test_headroom_stops_at_the_refusal_not_the_loader_limit(self, sv):
        """THE LIVE CASE of 2026-11-08: 23,674 characters."""
        a = _audit(sv, 23_674, 150)
        refuse = int(sv._MEMORY_INDEX_LIMIT_CHARS * sv._MEMORY_INDEX_REFUSE_FRACTION)
        assert a.headroom == refuse - 23_674
        assert a.headroom != sv._MEMORY_INDEX_LIMIT_CHARS - 23_674, (
            "headroom still measures the distance to the loader's cut, which is "
            "the overstatement decision 28 names")

    def test_lines_headroom_stops_at_the_refusal_too(self, sv):
        a = _audit(sv, 10_000, 150)
        refuse = int(sv._MEMORY_INDEX_LIMIT_LINES * sv._MEMORY_INDEX_REFUSE_FRACTION)
        assert a.lines_headroom == refuse - 150

    def test_entries_left_inherits_the_corrected_reference(self, sv):
        """It divides headroom by the median entry, so it was wrong by the same
        reserve. At 1 character short of refusal no further entry fits."""
        a = _audit(sv, int(sv._MEMORY_INDEX_LIMIT_CHARS
                           * sv._MEMORY_INDEX_REFUSE_FRACTION) - 1, 150)
        assert a.entries_left == 0

    def test_the_overstatement_was_exactly_the_reserve(self, sv):
        """ANTI-VACUITY ON THE DIAGNOSIS. If the 2 reference points ever
        coincide, every assertion above passes while testing nothing."""
        reserve = sv._MEMORY_INDEX_LIMIT_CHARS - int(
            sv._MEMORY_INDEX_LIMIT_CHARS * sv._MEMORY_INDEX_REFUSE_FRACTION)
        assert reserve > 0, (
            "the refuse fraction no longer holds anything back, so there is no "
            "overstatement to prevent and this guard is vacuous")


class TestTheLoaderLimitsAreNotOursToRaise:
    def test_the_constants_still_match_the_installed_binary(self):
        """★ READ FROM THE THING THAT ENFORCES THEM, not from our record of it.
        This is the assertion that stops a future reading of his ruling raising
        the loader figure: if the binary ever does raise it, this test tells us
        rather than us guessing.

        ★ REWRITTEN 2026-11-25 BECAUSE THE PROBE LOST ITS SUBJECT AND SAID THE
        LIMIT HAD MOVED. The binary was re-installed at 2026-11-24T21:34 and
        re-minified. The old probe read `PRe=(\\d+)` and `fie=(\\d+)` --
        MINIFIER-GENERATED identifiers, which change on any release -- so both
        match sets went EMPTY and the assertion reported `the loader's character
        limit moved: set()`. The limits had not moved: the same declaration now
        reads `F_="MEMORY.md",l6=200,u_e=25000`, still 200 and still 25000. An
        empty match set is the probe failing, not the world changing, and
        reporting one as the other is the `a grep verdict cannot see its subject
        removed` failure that this project measured at 310 of 311.

        SO 2 THINGS CHANGED, AND THE SECOND MATTERS MORE THAN THE FIRST.
        1. The anchor is now the SEMANTIC string `"MEMORY.md"` rather than a
           minified name. Measured on the installed binary: `"MEMORY.md"` occurs
           9 times, and exactly 1 of those 9 is followed by 2 numeric constant
           assignments, so the anchored pattern matches ONCE and yields
           (200, 25000).
        2. An empty match is now its OWN failure with its own message. Nothing
           is removed: the old identifier route is KEPT as a cross-check, and
           where it still matches it must AGREE, so a future bundle that happens
           to restore those names cannot silently disagree with the anchor.

        PRODUCER FOR EVERY FIGURE ABOVE, and the falsifier for this rewrite:
        `scripts/falsify_the_loader_probe_2026-11-25.py`. The 381,464,176-byte
        binary cannot be mutated, so it swaps the PATH the probe reads and drives
        8 arms: the live binary; an absent anchor must fail saying the
        probe lost its subject; a raised character limit and a raised line limit
        must each fail naming which one moved; 2 rival declarations must fail as
        ambiguous; a legacy identifier contradicting the anchor must fail as
        2 routes disagreeing; a compiled program is a skip; and a source that only
        quotes the name another way still fails. The test below runs the last 7.
        """
        if not BINARY.is_file():
            pytest.skip(f"the installed binary is not at {BINARY}")
        data = BINARY.read_bytes()

        #: lines first, then chars -- the declaration order in the bundle.
        anchored = re.compile(
            rb'"MEMORY\.md",\s*[A-Za-z_$][\w$]*=(\d+),\s*[A-Za-z_$][\w$]*=(\d+)')
        found = anchored.findall(data)
        #: ★ A COMPILED PROGRAM HAS NOTHING TO READ, 2026-12-23. From release 2.1.346
        #: the name still occurs, 9 times, all of them in messages: nothing is set to
        #: it, because the source is no longer in the file. That is the case at the
        #: top, no program to read, so it gets the same answer. A program that does
        #: hold its source, and no longer the declaration, still fails below.
        #: The other route that day: the documentation, 200 lines or 25KB.
        if not found and b"MEMORY.md" in data and not re.search(
                rb"=\s*[\"'`]MEMORY\.md[\"'`]", data):
            pytest.skip(f"{BINARY} is compiled, so its limits cannot be read from it")
        assert found, (
            "THE PROBE LOST ITS SUBJECT -- this is not a claim that any limit "
            "moved. No `\"MEMORY.md\",<id>=<n>,<id>=<n>` declaration was found "
            f"in {BINARY}. The bundle has been restructured, so this probe must "
            "be re-derived from the installed binary before it can say anything "
            "about the loader's limits. Do NOT read a silent probe as agreement.")
        assert len(set(found)) == 1, (
            f"the anchored pattern matched {len(set(found))} distinct constant "
            f"pairs {sorted(set(found))}, so it no longer identifies ONE "
            f"declaration and cannot say which governs the memory index")
        lines_b, chars_b = found[0]
        assert chars_b == b"25000", (
            f"the loader's character limit moved to {chars_b.decode()} "
            f"(was 25000), read from the anchored declaration in {BINARY}")
        assert lines_b == b"200", (
            f"the loader's line limit moved to {lines_b.decode()} (was 200), "
            f"read from the anchored declaration in {BINARY}")

        #: THE OLD ROUTE, KEPT AS A CROSS-CHECK AND NOT AS A REQUIREMENT. These
        #: names are minifier output, so their ABSENCE is uninformative; their
        #: DISAGREEMENT would not be.
        legacy_chars = {m.group(1) for m in re.finditer(rb"PRe=(\d+)", data)}
        legacy_lines = {m.group(1) for m in re.finditer(rb"fie=(\d+)", data)}
        if legacy_chars:
            assert legacy_chars == {chars_b}, (
                f"the anchored declaration says the character limit is "
                f"{chars_b.decode()} but the legacy identifier says "
                f"{sorted(x.decode() for x in legacy_chars)}; 2 routes into the "
                f"same binary disagree, so one of them is reading the wrong site")
        if legacy_lines:
            assert legacy_lines == {lines_b}, (
                f"the anchored declaration says the line limit is "
                f"{lines_b.decode()} but the legacy identifier says "
                f"{sorted(x.decode() for x in legacy_lines)}; 2 routes into the "
                f"same binary disagree, so one of them is reading the wrong site")

    def test_the_probe_gives_the_right_answer_on_7_made_up_programs(self):
        """The installed program gives 1 answer. The 7 made-up ones ask for the others."""
        spec = importlib.util.spec_from_file_location(
            "loader_arms", REPO / "scripts" / "falsify_the_loader_probe_2026-11-25.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        wrong = [arm[0] for arm in mod.ARMS[1:] if not mod.run_arm(*arm)]
        assert len(mod.ARMS) == 8 and not wrong, wrong

    def test_our_constants_do_not_exceed_the_loader(self, sv):
        """Exceeding it would not enlarge the index; it would let the loader
        truncate it silently."""
        assert sv._MEMORY_INDEX_LIMIT_CHARS <= 25_000
        assert sv._MEMORY_INDEX_LIMIT_LINES <= 200
        assert 0 < sv._MEMORY_INDEX_REFUSE_FRACTION <= 1.0

    def test_the_ruling_moved_the_reserve(self, sv):
        """His ruling of decision 28, recorded as a property rather than prose."""
        assert sv._MEMORY_INDEX_REFUSE_FRACTION >= 0.98, (
            "decision 28 option 1 raised the only limit that is ours")
