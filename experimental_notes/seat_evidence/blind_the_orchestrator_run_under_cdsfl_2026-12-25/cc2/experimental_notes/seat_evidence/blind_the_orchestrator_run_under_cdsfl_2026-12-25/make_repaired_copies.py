# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: fad6d74a769014d9b20fe0e153787c8cc3d0fafbca658cd5d3e236682ba292a3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Writes the repaired copies of bench/runner_core.py and its test file under repaired/, from the
dispatched originals, and fails loud if an anchor is not found exactly once."""
import pathlib
REPO = pathlib.Path(__file__).resolve().parents[3]
OUT = pathlib.Path(__file__).resolve().parent / "repaired"
def patch(rel, old, new):
    src = (REPO / rel).read_text(encoding="utf-8")
    assert src.count(old) == 1, (rel, src.count(old))
    (OUT / rel).parent.mkdir(parents=True, exist_ok=True)
    (OUT / rel).write_text(src.replace(old, new), encoding="utf-8")
OLD_RE = '''#: FINDING line, and a heading that names an id.
_SECTION_OPENS_RE = re.compile(
    r"(?m)^<<<CDSFL_FIELD[^\\n]*?\\bid=[\\"']?([\\w.-]+)"
    r"|^[^\\n]{0,24}?\\bFINDING_ID\\W{1,6}([\\w.-]+)"
    r"|^(?:[^\\n]{0,24}?\\bFINDING\\W{1,6}|#{1,6}[^\\n]*?\\b)(" + _ID_TOKEN + r")")'''
NEW_RE = '''#: FINDING line, and a heading that names an id.
#:
#: ★ AND A PARAGRAPH THAT OPENS WITH A REGISTRY ENTRY IN BOLD (`**C0028** — ...`,
#: `**C0044 — severity proof re-emitted.**`), added 25 December 2026 by seat
#: `fable`. In later rounds a reviewer answers registry entries after its own
#: findings, often without a heading. Without this, that paragraph belonged to the
#: reply's LAST finding, and a test written in it became that finding's: measured in
#: `study_run1b_2026-10-03/r2_gemini-sim`, F013 was judged by the replacement test of
#: C0028 and its own test was dropped. The owner is the entry, which is no finding of
#: the reply, so the block goes to nobody, as a test addressed `FALSIFIER: C0066`
#: already did. ONLY THE BOLD LEAD-IN AT THE START OF THE LINE: a list item
#: (`- **C0005 / C0016** —`) or a sentence (`C0044 (CONFIRMED) establishes`) inside a
#: finding's own section names an entry without opening one, and the broader form
#: took the right test from 2 such findings. Measured over all 2,281 archived replies:
#: 1 finding's test changes, F013's, to its own; over the 165 judged blocks,
#: simulated 119 of 121 right becomes 121 of 122 and live stays 38 of 38.
_SECTION_OPENS_RE = re.compile(
    r"(?m)^<<<CDSFL_FIELD[^\\n]*?\\bid=[\\"']?([\\w.-]+)"
    r"|^[^\\n]{0,24}?\\bFINDING_ID\\W{1,6}([\\w.-]+)"
    r"|^(?:[^\\n]{0,24}?\\bFINDING\\W{1,6}|#{1,6}[^\\n]*?\\b)(" + _ID_TOKEN + r")"
    r"|^\\*\\*(C\\d{4})\\b[^\\n*]{0,40}\\*\\*[ \\t]*(?:—|–|:)|^\\*\\*(C\\d{4})[ \\t]*(?:—|–|:)")'''
patch("bench/runner_core.py", OLD_RE, NEW_RE)
OLD_T = "    def test_printed_output_and_excerpts_are_no_tests(self):"
NEW_T = '''    def test_the_test_of_a_registry_entry_in_a_bold_paragraph_is_not_the_findings_above(self):
        """`study_run1b_2026-10-03/r2_gemini-sim`: F013's own test stood under a described label,
        and the bare-labelled test of C0028 below it, in a paragraph with no heading, went first."""
        reply = (_section("F001", "assert A1", label="FALSIFIER — what would disprove the FIND: A1")
                 + "## SEVERITY PROOF — re-emitted\\n\\n**C0022** — acknowledged arithmetic error.\\n\\n"
                 + f"**C0028** — mine, repaired:\\n\\nFALSIFIER:\\n{FENCE}python\\nassert ENTRY\\n{FENCE}\\n")
        assert _given(reply) == {"F001": "assert A1"}

    @pytest.mark.parametrize("line", ["- **C0005 / C0016** — the same scope, another section.",
                                      "C0044 (CONFIRMED) establishes the gate fails."])
    def test_an_entry_named_inside_a_finding_opens_no_section(self, line):
        """The broader form took the right test from 2 archived findings that only name an entry."""
        reply = _section("F001", "assert A1").replace("FALSIFICATION:", f"{line}\\n\\nFALSIFICATION:")
        assert _given(reply) == {"F001": "assert A1"}

''' + OLD_T
patch("bench/tests/test_falsifier_described_block_2026-09-09.py", OLD_T, NEW_T)
print("written")
