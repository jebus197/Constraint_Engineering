"""HIS ATTRIBUTION CONVENTION: MY PROSE OPENS WITH AN ASTERISK, HIS WITH A HASH.

★ HIS RULING, 2026-11-08, verbatim and marked `stm`: *"I accept your
recommendation. But because a double asterisk *like this* can be misread in some
situations, change this so that your messages open with an asterisk *like this
but do not close with one."* Re-issued 2026-11-26 in as many words. It was never
implemented, for 18 days, because of an unattributed claim of mine -- see below.

★ WHAT IT REPLACES. `read_founder_responses_2026-10-11.py` tells his comments
from my prose by 2 fallible routes: the delivered original in the spoken folder
used as an ORACLE, and where none survives, a SHAPE HEURISTIC over line length
and terminal punctuation. Measured by
`scripts/would_asterisks_make_his_comments_machine_readable_2026-11-03.py`: the
exposure his format closes covers 307 of 362 files, 0.848066, Wilson
[0.807448, 0.881375], and the format steals 0 of 1406 of my own headings,
Wilson [0.000000, 0.002725]. On 2026-11-26 the oracle route was further found to
need the original to be no YOUNGER than his annotated copy, since a regenerated
report no longer contains the lines he was looking at.

★ WHY IT WAS BLOCKED, AND IT IS WORTH STATING. `test_markdown_in_a_tts_file_2026-11-04.py`
and `note_vagueness_lint.py` both asserted that a spoken file carries no markup
because Read Aloud "speaks the asterisks", attributed to him. Searched 2026-11-26
over all 930 of his annotations: 2 mention asterisks or Read Aloud and NEITHER
says they are spoken. Measured on the local speech engine by
`scripts/does_a_leading_asterisk_get_spoken_2026-11-26.py`: duration FALLS by
0.331465 s per added asterisk, 95 per cent CI [-0.408282, -0.254647],
p = 0.000836, r^2 = 0.984340, against 0.795646 s to utter the word. Firefox Read
Aloud is a different engine and stays untested -- which is why the convention is
declared PER FILE and is 1 line to abandon.

WHAT THIS FILE HOLDS. Both halves, by EXECUTION rather than by reading source:
the linter's Rule 35 fires, exempts and leaves Rule 14b intact; and the reader
uses the convention with no oracle in existence.
"""
import importlib.util
import pathlib

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]


def _load(rel, name):
    p = REPO / rel
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def lint():
    return _load("scripts/note_vagueness_lint.py", "_nvl_r35")


@pytest.fixture(scope="module")
def reader():
    return _load("scripts/read_founder_responses_2026-10-11.py", "_rfr_r35")


COMPLIANT = """A SPOKEN FILE UNDER THE ATTRIBUTION CONVENTION.

26 November 2026, Greenwich Mean Time.

ATTRIBUTION

* Lines opening with an asterisk are the orchestrator model's own prose.

SUMMARY

* The gate refused 44 of 92 boards, which is the figure a plan needs.

# Fix this. The statuses I want are as follows:
fr = feature request.
pf = proposed fix.
So the question is which of these the harness needs. frx

* A later paragraph of model prose, which is mine and not his.

Written under CDSFL note standard v2.0.
"""


# ───────────────────────── the linter half ─────────────────────────

def test_the_declaration_is_detected_in_both_its_forms(lint):
    assert lint.declares_attribution("ATTRIBUTION\n")
    assert lint.declares_attribution("* ATTRIBUTION. My prose opens with one.\n")
    assert not lint.declares_attribution("SUMMARY\n\nordinary prose\n")


def _spoken(tmp_path, name, body):
    """A fixture path the linter RECOGNISES as a delivered spoken file.

    ★ THIS HELPER EXISTS BECAUSE 2 TESTS PASSED VACUOUSLY WITHOUT IT. A bare
    `tmp_path` is not under `experimental_notes/` and does not end in `_tts`, so
    `_is_tts` returned False and `unattributed_paragraphs` returned [] for ANY
    content -- which made the compliant-file test agree with the rule while
    exercising none of it. The offender test failed and exposed its own sibling.
    Every caller now asserts the precondition, so neither can go vacuous again.
    """
    d = tmp_path / "CDSFL_tts"
    d.mkdir(exist_ok=True)
    f = d / name
    f.write_text(body)
    return f


def test_a_compliant_file_reports_no_rule_35_finding(lint, tmp_path):
    f = _spoken(tmp_path, "compliant.txt", COMPLIANT)
    assert lint._is_tts(f), "PRECONDITION: the fixture must be a spoken file"
    assert lint.declares_attribution(f.read_text()), "PRECONDITION: it must declare"
    assert lint.unattributed_paragraphs(f) == [], lint.unattributed_paragraphs(f)


def test_an_unmarked_prose_paragraph_is_caught(lint, tmp_path):
    f = _spoken(tmp_path, "offender.txt", COMPLIANT.replace(
        "* A later paragraph of model prose, which is mine and not his.",
        "A later paragraph of model prose, with no marker at all."))
    assert lint._is_tts(f), "PRECONDITION: the fixture must be a spoken file"
    hits = lint.unattributed_paragraphs(f)
    assert len(hits) == 1, hits
    assert "Rule 35" in hits[0][1]
    assert "no marker at all" in hits[0][3]


def test_the_rule_is_silent_on_a_file_that_does_not_declare(lint, tmp_path):
    """OPT-IN: an existing spoken file must not suddenly owe markers."""
    f = _spoken(tmp_path, "legacy.txt", COMPLIANT.replace("ATTRIBUTION\n", "SUMMARY\n"))
    assert lint._is_tts(f)
    assert not lint.declares_attribution(f.read_text())
    assert lint.unattributed_paragraphs(f) == []


def test_structure_carries_no_marker_and_is_not_accused(lint, tmp_path):
    """Title, date line, capitalised heading and foot-line are structure."""
    for block in ("A SPOKEN FILE TITLE.", "26 November 2026, Greenwich Mean Time.",
                  "SUMMARY", "Written under CDSFL note standard v2.0."):
        assert lint._is_structure(block), block
    assert not lint._is_structure("* ordinary prose of mine")
    assert not lint._is_structure("prose with no marker")


def test_rule_35_is_reached_through_the_command_line_not_only_defined(tmp_path):
    """main() assembles its own list, so a rule wired only into blocking() is invisible."""
    import subprocess, sys
    f = tmp_path / "offender.txt"
    f.write_text(COMPLIANT.replace(
        "* A later paragraph of model prose, which is mine and not his.",
        "A later paragraph with no marker at all."))
    r = subprocess.run([sys.executable, str(REPO / "scripts/note_vagueness_lint.py"),
                        "--as", "experimental_notes/offender.txt", str(f)],
                       capture_output=True, text=True, timeout=120)
    assert "UNATTRIBUTED PARAGRAPH" in r.stdout, r.stdout


def test_a_declaring_file_is_exempt_from_the_bullet_accusation(lint, tmp_path):
    """The whole point: a declaring file may carry my marker without being accused.

    THIS TEST WAS MISSING FROM THE FIRST VERSION OF THIS FILE and nothing else
    covered the exemption, so removing it left the guard green while the
    convention was unusable -- a rule that accuses the format it authorises.
    """
    import subprocess, sys
    f = _spoken(tmp_path, "declaring.txt", COMPLIANT)
    assert lint.declares_attribution(f.read_text()), "PRECONDITION"
    r = subprocess.run([sys.executable, str(REPO / "scripts/note_vagueness_lint.py"),
                        "--as", "experimental_notes/declaring.txt", str(f)],
                       capture_output=True, text=True, timeout=120)
    assert "a bullet marker" not in r.stdout, r.stdout
    assert "UNATTRIBUTED PARAGRAPH" not in r.stdout, r.stdout
    assert "0 finding(s). Reported" in r.stdout, r.stdout


def test_rule_14b_still_bites_where_the_convention_is_not_declared(lint, tmp_path):
    """The bullet rule is exempted ONLY in a declaring file, never globally."""
    import subprocess, sys
    f = tmp_path / "nodecl.txt"
    f.write_text(COMPLIANT.replace("ATTRIBUTION\n", "SOMETHING ELSE\n"))
    r = subprocess.run([sys.executable, str(REPO / "scripts/note_vagueness_lint.py"),
                        "--as", "experimental_notes/nodecl.txt", str(f)],
                       capture_output=True, text=True, timeout=120)
    assert "a bullet marker" in r.stdout, r.stdout


def test_a_bold_span_and_an_em_dash_are_still_forbidden_under_the_convention(lint, tmp_path):
    """Rule 35 exempts the BULLET pattern alone. Neither of the others is a marker."""
    import subprocess, sys
    f = tmp_path / "bold.txt"
    f.write_text(COMPLIANT.replace(
        "* The gate refused 44 of 92 boards, which is the figure a plan needs.",
        "* The gate refused **44 of 92** boards — the figure a plan needs."))
    r = subprocess.run([sys.executable, str(REPO / "scripts/note_vagueness_lint.py"),
                        "--as", "experimental_notes/bold.txt", str(f)],
                       capture_output=True, text=True, timeout=120)
    assert "a bold span" in r.stdout or "em-dash" in r.stdout, r.stdout


def test_the_standard_bumped_and_v1_9_is_grandfathered(lint):
    assert lint.CURRENT_NOTE_STANDARD == "v2.0"
    assert "v1.9" in lint.ARCHIVAL_NOTE_STANDARDS, (
        "a note delivered hours before the bump must stay compliant")


# ───────────────────────── the reader half ─────────────────────────

def test_the_reader_uses_the_convention_with_no_oracle_in_existence(reader, tmp_path):
    f = tmp_path / "Synthetic_No_Original_2026-11-26.txt"
    f.write_text(COMPLIANT)
    assert not reader._report_lines_for(f), "fixture must have NO delivered original"
    assert not reader._oracle_is_contemporaneous(f)
    assert reader.declares_attribution(reader.read_any(f))
    anns = reader._annotations_in(f)
    assert len(anns) == 1, anns
    a = anns[0]
    assert a["marker"] == "frx", a["marker"]
    assert "fr = feature request." in a["text"], "his unmarked continuation was dropped"
    assert "which is mine and not his" not in a["text"], "MY prose was captured as his"


def test_my_marker_terminates_his_comment(reader):
    assert reader._MY_MARKER.match("* my prose")
    assert reader._MY_MARKER.match("  * indented prose of mine")
    assert not reader._MY_MARKER.match("*emphasis* inside a sentence")
    assert not reader._MY_MARKER.match("a * b is multiplication")


def test_the_declaration_predicate_has_one_definition(reader, lint):
    """The reader LOADS the linter's pattern rather than re-spelling it."""
    assert reader._declaration_pattern() is not None
    assert reader._declaration_pattern().pattern == lint.ATTRIBUTION_DECLARATION.pattern
    #: ★ ASSERTED ON THE SYNTAX TREE, converted 2026-11-26. It searched the
    #: reader's text for `ATTRIBUTION_DECLARATION = re.compile`, which the
    #: source-text census counts as the fragile form and which names 4 cases in
    #: 1 day where such a guard broke on a CORRECT change. The claim -- that the
    #: reader holds no SECOND DEFINITION -- is about module-level bindings, so it
    #: is read off the tree. A mention in a comment or a docstring cannot
    #: satisfy it, and a line wrapping differently cannot break it.
    import ast as _ast
    _tree = _ast.parse(
        (REPO / "scripts/read_founder_responses_2026-10-11.py").read_text(
            encoding="utf-8"))
    _bound = set()
    for _node in _ast.walk(_tree):
        _targets = (_node.targets if isinstance(_node, _ast.Assign)
                    else [_node.target] if isinstance(_node, _ast.AnnAssign) else [])
        for _t in _targets:
            if isinstance(_t, _ast.Name):
                _bound.add(_t.id)
    assert "ATTRIBUTION_DECLARATION" not in _bound, (
        "the reader binds its own ATTRIBUTION_DECLARATION, so 2 definitions of "
        "the declaration predicate exist and they can drift apart")


def test_the_oracle_route_refuses_a_younger_original(reader, tmp_path, monkeypatch):
    """A report regenerated AFTER he annotated it is a different revision."""
    tts = tmp_path / "tts"
    tts.mkdir()
    resp = tmp_path / "Report_2026-11-26.txt"
    resp.write_text("SOME REPORT LINE\n")
    orig = tts / "Report_2026-11-26.txt"
    orig.write_text("SOME REPORT LINE\n")
    monkeypatch.setattr(reader, "_TTS_ORIGINALS", tts)
    import os
    st = resp.stat()
    os.utime(orig, (st.st_atime, st.st_mtime - 10))
    assert reader._oracle_is_contemporaneous(resp)
    os.utime(orig, (st.st_atime, st.st_mtime + 3600))
    assert not reader._oracle_is_contemporaneous(resp)


def test_his_930_annotations_are_still_all_detected(reader):
    """The convention ADDS capture. It must never change WHAT is detected."""
    anns = reader.annotations()
    assert len(anns) >= 930, len(anns)
    assert all(a["text"] for a in anns)
