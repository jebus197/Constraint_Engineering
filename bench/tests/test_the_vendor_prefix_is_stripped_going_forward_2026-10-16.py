#!/usr/bin/env python3
"""The runner strips a bare vendor token from a model-supplied identifier.

HIS RULING, 2026-10-16: *"We normalise going forward, since recording vendor
names is purely a recording statistic and has no impact on capability, or how
our experiments work."*

THE DEFECT. The runner prefixes the seat label to whatever identifier the model
chose for itself. A model writing `GEMINI_F004` under seat `Gemini-SIM` produced
`Gemini-SIM_GEMINI_F004`, in which a reader meets a BARE vendor name. Measured
by `scripts/how_many_identifiers_carry_a_bare_vendor_name_2026-10-16.py`: 4
recorded findings carrying 2 distinct identifiers, in 1 archived run.

`execute-do-not-grep`: every assertion below CALLS the composition path and
compares the identifier it produces. Nothing here asserts on the source text of
`runner_core.py`, because a source-text assertion would only establish that the
module describes itself consistently.

FORWARD ONLY. No archived artefact is rewritten, and no test here asserts that
the archive is clean -- it is not, and clearing it would mean rewriting
experimental evidence. These tests pin what the NEXT run writes.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "bench"))

import field_envelope  # noqa: E402
import runner_core  # noqa: E402

STRIP = runner_core._strip_redundant_vendor_prefix
VENDORS = sorted({str(v) for v in runner_core.MODEL_SPECS})


def compose(model_supplied: str, seat: str) -> str:
    """Reproduce the call site at `runner_core.py`, strip included."""
    fid = STRIP(model_supplied, seat)
    return fid if fid.startswith(f"{seat}_") else f"{seat}_{fid}"


def carries_bare_vendor(identifier: str) -> bool:
    alt = "|".join(re.escape(v) for v in sorted(VENDORS, key=len, reverse=True))
    return bool(re.search(rf"([A-Za-z0-9]+-SIM)_({alt})([_\-:])", identifier, re.I))


# ---------------------------------------------------------------- the defect

#: The two identifiers the archive actually recorded, with the shape the model
#: emitted. These are the regression cases in the strictest sense.
MEASURED = [
    ("GEMINI_F004", "Gemini-SIM", "Gemini-SIM_F004"),
    ("GEMINI_F005", "Gemini-SIM", "Gemini-SIM_F005"),
]


@pytest.mark.parametrize(("supplied", "seat", "expected"), MEASURED)
def test_the_two_measured_identifiers_normalise(supplied, seat, expected):
    assert compose(supplied, seat) == expected


@pytest.mark.parametrize(("supplied", "seat", "_expected"), MEASURED)
def test_the_two_measured_identifiers_carry_no_bare_vendor(supplied, seat, _expected):
    assert not carries_bare_vendor(compose(supplied, seat))


@pytest.mark.parametrize("vendor", VENDORS)
@pytest.mark.parametrize("sep", ["_", "-", ":"])
@pytest.mark.parametrize("case", ["upper", "lower", "title"])
def test_no_vendor_survives_in_any_case_or_separator(vendor, sep, case):
    """Every vendor, every legal separator, every casing the models have used."""
    token = {"upper": vendor.upper(), "lower": vendor.lower(), "title": vendor}[case]
    for seat in (f"{vendor}-SIM", vendor):
        out = compose(f"{token}{sep}F004", seat)
        assert out == f"{seat}_F004", (token, sep, seat, out)
        assert not carries_bare_vendor(out)


# ------------------------------------------------- what must NOT be stripped

def test_an_already_composed_identifier_is_untouched():
    """The seat label is LONGER than the vendor inside it, and must win.

    This is the case a naive longest-vendor-first strip gets wrong: `Gemini` is
    a prefix of `Gemini-SIM`, so stripping the vendor would leave `SIM_F004`.
    """
    assert compose("Gemini-SIM_F004", "Gemini-SIM") == "Gemini-SIM_F004"
    assert compose("Fable-SIM_F002", "Fable-SIM") == "Fable-SIM_F002"


def test_an_identifier_that_is_only_a_vendor_is_never_anonymised():
    """A finding called exactly `GEMINI` keeps its name rather than vanishing.

    Two distinct routes reach this, and the first version of this test covered
    only one of them -- a mutation that deleted the empty-remainder guard
    survived, because the separator requirement catches the bare `GEMINI` case
    first and the guard is only reached through a TRAILING separator.
    """
    # Route 1: no separator at all, caught by the separator requirement.
    assert STRIP("GEMINI", "Gemini-SIM") == "GEMINI"
    assert compose("GEMINI", "Gemini-SIM") == "Gemini-SIM_GEMINI"
    # Route 2: a trailing separator and nothing after it. This is the ONLY input
    # that reaches the empty-remainder guard, so it is the only input that can
    # detect its removal.
    for trailing in ("GEMINI_", "GEMINI-", "GEMINI:"):
        assert STRIP(trailing, "Gemini-SIM") == trailing, trailing
        assert compose(trailing, "Gemini-SIM") == f"Gemini-SIM_{trailing}", trailing


def test_a_token_that_merely_starts_with_a_vendor_is_not_stripped():
    """`GEMINIX` is not `GEMINI`. The separator requirement is what enforces it."""
    assert compose("GEMINIX_F1", "Gemini-SIM") == "Gemini-SIM_GEMINIX_F1"
    assert compose("CODEXY-F9", "Codex") == "Codex_CODEXY-F9"


def test_a_clean_identifier_is_passed_through_unchanged():
    assert STRIP("F004", "Gemini-SIM") == "F004"
    assert compose("F004", "Gemini-SIM") == "Gemini-SIM_F004"


# ------------------------------------------------------------- idempotence

@pytest.mark.parametrize(
    "supplied",
    ["GEMINI_F004", "Gemini_F004", "gemini-F004", "F004", "GEMINI",
     "GEMINIX_F1", "Gemini-SIM_F004", "gemini-sim_F004"],
)
def test_composition_is_idempotent(supplied):
    """Re-composing a composed identifier must not move it.

    The runner composes at more than one site over a run's life, so a strip that
    is not idempotent would eat a character per pass.
    """
    once = compose(supplied, "Gemini-SIM")
    assert compose(once, "Gemini-SIM") == once


def test_case_differing_seat_label_canonicalises():
    """A model echoing its seat label in the wrong case still lands canonical."""
    assert compose("gemini-sim_F004", "Gemini-SIM") == "Gemini-SIM_F004"


# ------------------------------------------------- the set is DERIVED, not declared

def test_only_the_seats_own_token_is_stripped():
    """★ THE HAZARD THIS CLOSES, FOUND BY P-PASSING THE FIRST VERSION OF THE FIX.

    The first implementation took its candidates from the whole of
    `MODEL_SPECS`, so under seat `CC2-SIM` the identifier `GEMINI_F004` -- a CC2
    reply REFERRING to Gemini's finding -- stripped to `F004` and composed to
    `CC2-SIM_F004`, which can resolve to CC2's OWN F004. That is a cross-model
    mis-attribution, and `lookup_alias_any`'s docstring records a 2026-08-30
    defect of exactly that shape. Measured over the roster-wide form, the forms
    it added were new in 36 of 48 key/seat pairs (75.0000%, Wilson [61.2156%,
    85.0794%]), so the hazard was reachable rather than theoretical.
    """
    for vendor in VENDORS:
        for seat_vendor in VENDORS:
            for seat in (f"{seat_vendor}-SIM", seat_vendor):
                supplied = f"{vendor.upper()}_F004"
                out = compose(supplied, seat)
                if vendor == seat_vendor:
                    assert out == f"{seat}_F004", (supplied, seat, out)
                else:
                    assert out == f"{seat}_{supplied}", (
                        f"{supplied} under seat {seat} was stripped of ANOTHER "
                        f"vendor's token, giving {out}. That cross-attributes "
                        f"one seat's reference to another seat's finding."
                    )


def test_no_vendor_table_is_consulted():
    """Adding or removing a model must not change this function's behaviour.

    Proved by MUTATING the roster at runtime and checking nothing moves -- the
    strip is keyed on the `model_id` argument alone, so no table of model names
    gates it. That is stricter than deriving the set from the roster, and it is
    what keeps the function clear of his 2026-10-07 ruling on names.
    """
    probe = [("GEMINI_F004", "Gemini-SIM"), ("ZZZ_F1", "Gemini-SIM"),
             ("Zyxwv_F1", "Zyxwv-SIM"), ("F004", "Gemini-SIM")]
    before = [compose(a, b) for a, b in probe]

    sample = next(iter(runner_core.MODEL_SPECS.values()))
    runner_core.MODEL_SPECS["Zyxwv"] = sample
    removed = runner_core.MODEL_SPECS.pop("Gemini")
    try:
        after = [compose(a, b) for a, b in probe]
    finally:
        runner_core.MODEL_SPECS["Gemini"] = removed
        runner_core.MODEL_SPECS.pop("Zyxwv", None)

    assert before == after, (
        f"mutating MODEL_SPECS changed the composition: {before} -> {after}. "
        f"The strip must depend on the seat label alone."
    )
    # And an unknown seat still strips its own token, with no roster entry.
    assert compose("ZYXWV_F1", "Zyxwv-SIM") == "Zyxwv-SIM_F1"


def test_the_simulation_suffix_is_handled_without_importing_the_runner():
    """`runner_core` is the lower-level module; it must not import its importer."""
    assert runner_core._SIM_SUFFIX == "-SIM"
    assert STRIP("GEMINI_F004", "Gemini-SIM") == "F004"
    assert STRIP("GEMINI_F004", "Gemini") == "F004"


# --------------------------------------------------- the call sites use it

#: `_structurally_valid_fid`'s own docstring records five model-supplied paths.
#: Each one is driven here through the REAL parser with a response in that
#: format, so the test cannot pass because the helper exists -- only because the
#: path calls it. An addition nothing reaches is not additive.
PATHS = {
    "json_array": '[{"FINDING_ID": "GEMINI_F004", "SEVERITY": 0.8, "FLAW_CLASS": 1, '
                  '"ABSTRACTION": 0.5, "DESCRIPTION": "a planted variance estimator defect", '
                  '"PROPOSED_FIX": "use the unbiased denominator", "TARGET_FILE": "x.py", '
                  '"VERIFIED": "FALSE"}]',
    # The nested-dict path is a SEPARATE site from the array path above, and
    # reaching it needs the REAL object format -- outer keys are finding ids,
    # with no `[{` anywhere, or the array parser claims the payload first. A
    # mutation reverting only that site survived until this case was right.
    "json_object": '{"GEMINI_F004": {"FINDING_ID": "GEMINI_F004", "SEVERITY": 0.8, '
                   '"FLAW_CLASS": 1, "ABSTRACTION_INDEX": 0.5, '
                   '"DESCRIPTION": "a planted variance estimator defect", '
                   '"PROPOSED_FIX": "use the unbiased denominator", '
                   '"TARGET_FILE": "x.py", "VERIFIED": "FALSE"}}',
    "tuple": '(GEMINI_F004, 0.8, 1, 0.5, "a planted variance estimator defect", '
             '"use the unbiased denominator", FALSE)',
    "marker": "FINDING_ID: GEMINI_F004\nSEVERITY: 0.8\nFLAW_CLASS: 1\n"
              "ABSTRACTION: 0.5\nDESCRIPTION: a planted variance estimator defect\n"
              "PROPOSED_FIX: use the unbiased denominator\nTARGET_FILE: x.py\n"
              "VERIFIED: FALSE\n",
    # Read only when no labelled line names a finding: here the heading alone does.
    "heading": "## DISCOVERY \u2014 GEMINI_F004: the title\n\nSEVERITY: 0.8\nFLAW_CLASS: 1\n"
               "ABSTRACTION_INDEX: 0.5\nFIND: a planted variance estimator defect\n"
               "PROPOSED_FIX: use the unbiased denominator\nVERIFIED: FALSE\n",
    "envelope": "".join(
        f"{field_envelope.FIELD_BEGIN_PREFIX} field={field} id=GEMINI_F004>>>{value}"
        f"{field_envelope.FIELD_END_TOKEN}\n"
        for field, value in {"DESCRIPTION": "a planted variance estimator defect",
                             "SEVERITY": "0.8", "FLAW_CLASS": "1"}.items()),
}


@pytest.mark.parametrize("fmt", sorted(PATHS))
def test_the_real_parser_strips_the_vendor_on_every_format(fmt):
    """Drive `parse_findings` itself, not a reimplementation of it."""
    out = runner_core.parse_findings("Gemini-SIM", 0, PATHS[fmt])
    assert out, f"{fmt}: the parser returned no findings at all"
    ids = [f.finding_id for f in out]
    offenders = [i for i in ids if carries_bare_vendor(i)]
    assert not offenders, f"{fmt}: {offenders}"
    assert any(i == "Gemini-SIM_F004" for i in ids), f"{fmt}: {ids}"


@pytest.mark.parametrize("fmt", sorted(PATHS))
def test_a_clean_identifier_is_unaffected_on_every_format(fmt):
    """The repair must not move an identifier that never carried a vendor."""
    out = runner_core.parse_findings("Gemini-SIM", 0, PATHS[fmt].replace("GEMINI_F004", "F004"))
    assert out, f"{fmt}: the parser returned no findings at all"
    assert any(f.finding_id == "Gemini-SIM_F004" for f in out), [f.finding_id for f in out]


#: The tuple format takes capitals only, and no archived reply wrote a full name in it.
@pytest.mark.parametrize("fmt", sorted(set(PATHS) - {"tuple"}))
def test_a_seats_own_full_name_is_read_like_the_short_one(fmt):
    """Until 2026-12-24 a stand-in seat that wrote `Gemini-SIM_F004` lost the finding without
    a word: the hyphen failed the check on the name, and that hyphen is the harness's own."""
    short, full = (runner_core.parse_findings(
        "Gemini-SIM", 0, PATHS[fmt].replace("GEMINI_F004", name))
        for name in ("F004", "Gemini-SIM_F004"))
    assert [f.finding_id for f in full] == ["Gemini-SIM_F004"]
    assert "planted variance" in full[0].description
    assert full == short


@pytest.mark.parametrize("fmt", ["envelope", "json_array", "json_object", "marker"])
def test_another_seats_full_name_is_refused_and_said(fmt, capsys):
    out = runner_core.parse_findings(
        "Gemini-SIM", 0, PATHS[fmt].replace("GEMINI_F004", "Fable-SIM_F004"))
    assert [f.finding_id for f in out if "F004" in f.finding_id] == []
    assert ("finding DROPPED [Gemini-SIM]: its name 'Fable-SIM_F004'"
            in capsys.readouterr().err)


def test_prose_about_an_id_is_not_reported_as_a_lost_finding(capsys):
    runner_core.parse_findings(
        "Gemini-SIM", 0, "Every finding ID-dependent path was read, and none is wrong. " * 3)
    assert "DROPPED" not in capsys.readouterr().err


@pytest.mark.parametrize("name", ["F004", "Gemini-SIM_F004", "GEMINI_F004"])
@pytest.mark.parametrize("lead", ["", "FINDING ", "DISCOVERY ", "DISCOVERY \u2014 ",
                                  "NEW FINDING ", "New Finding: "])
def test_a_finding_that_only_its_heading_names_is_read(lead, name):
    """The archived stand-in seats head whole findings with each of these."""
    body = PATHS["heading"].split("\n", 1)[1]
    out = runner_core.parse_findings("Gemini-SIM", 0, f"### {lead}{name}: the title\n{body}")
    assert [(f.finding_id, f.severity, f.proposed_fix) for f in out] == [
        ("Gemini-SIM_F004", 0.8, "use the unbiased denominator")]
    # With no number below it, only the rule for markdown headings reads it.
    out = runner_core.parse_findings("Gemini-SIM", 0, f"### {lead}{name}: the title\n\nFIND: a planted defect\n")
    assert [(f.finding_id, f.severity, f.description) for f in out] == [("Gemini-SIM_F004", 0.5, "a planted defect")]


FINDING = ("FINDING_ID: {}\nSEVERITY: 0.7\nDESCRIPTION: {}\nPROPOSED_FIX:\n"
           "<<<< SEARCH m.py\na = 1\n==== REPLACE\n{}\n>>>>\n")


@pytest.mark.parametrize("words, code", [
    ('C0018 is a malformed entry ("FINDING_ID: F003, sev 0.50" with no description).', "a = 2"),
    ('the entry "FINDING_ID: F003\nSEVERITY: 0.50" has no description', "a = 2"),
    ("FINDING_ID: F003\nSEVERITY: 0.70, said a 2nd time under its own label", "a = 2"),
    # Seat `cc2`, 2026-12-27: each of these 2 cost the finding its repair.
    ("a is wrong.\nThe same off-by-1 as my older finding (FINDING_ID: F003, SEVERITY: 0.6).", "a = 2"),
    ('it was said before.\nThe entry "FINDING_ID: F003\nSEVERITY: 0.50" has no description', "a = 2"),
    # Closed that day, and open again where the line breaks before `finding` (a refuter, 2026-12-28).
    ("a is wrong, for the same reason as my round-1\nfinding (FINDING_ID: F003, SEVERITY: 0.6), seen from g.", "a = 2"),
    # Seat `fable`, the same day: with words behind the fields the line is no heading.
    ("a is wrong.\nIt is FINDING_ID: F003, SEVERITY: 0.6 over again, now in g.", "a = 2"),
    ("a is wrong", "class Row:\n    finding_id: str\n    words: str"),
    ("a is wrong", "for f in found:\n    if f.finding_id not in finding_id:\n        continue"),
    ("a is wrong", "Row(\n    finding_id=full_id,\n    words=words,\n)"),
    ("a is wrong", "row = Row(\n    finding_id=row.get('id'))\nkeep(row)"),
    ("a is wrong", "class Row:\n    finding_id = \"F001\"\n    words = None"),
])
def test_a_name_quoted_in_a_sentence_or_in_code_begins_no_finding(words, code, capsys):
    """2026-12-26: 12 of the 38 entries of 1 run of October 2026 are nothing but such a quotation,
    each without a test and so holding the run open; and 273 archived repairs were cut off at
    their own code (experimental_notes/evidence/the_10_repairs_2026-12-26/names_in_sentences.py)."""
    reply = FINDING.format("F004", words, code) + FINDING.format("F005", "b is wrong", "b = 2")
    first, second = runner_core.parse_findings("CC2-SIM", 2, reply)
    assert (first.finding_id, first.severity, first.description) == ("CC2-SIM_F004", 0.7, words)
    assert first.proposed_fix == f"<<<< SEARCH m.py\na = 1\n==== REPLACE\n{code}\n>>>>"
    assert second.finding_id == "CC2-SIM_F005"
    said = capsys.readouterr().err
    assert "DROPPED" not in said
    assert ("F003 is named inside a line" in said) == ("F003" in words), said


@pytest.mark.parametrize("label", ["DESCRIPTION:", "DESCRIPTION \u2014", "FIND \u2013", "FIND."])
def test_a_name_on_the_line_of_the_words_begins_no_finding(label):
    """`FIND \u2014` is a label too (CC2). Seat `cc2`, 2026-12-27: no test held the dashes."""
    words = "it is FINDING_ID: F003\nSEVERITY: 0.6 over again"
    reply = FINDING.format("F004", words, "a = 2").replace("DESCRIPTION:", label)
    [found] = runner_core.parse_findings("S", 0, reply)
    assert (found.finding_id, found.severity, found.description) == ("S_F004", 0.7, words)


@pytest.mark.parametrize("lead", [
    "", "- ", "> ", "### ", "`", "1. ", "2) **", "Finding 1: ", "### FINDING 1 \u2014 **",
    "I am done.<\uff5cend\u2581of\u2581thinking\uff5c>", "I am done.</think>",
    "[NEW] ", "New finding: ", "Discovery 2 \u2014 ", "(a) ", "b) "])
def test_a_name_at_the_head_of_its_line_begins_a_finding(lead):
    """The last 5 since 2026-12-28: 278 of 15,000 made-up replies lost a finding to such words
    (experimental_notes/evidence/the_cells_2026-12-28/made_up_replies_again.txt)."""
    reply = "".join(f"{lead}FINDING_ID: {n}\nTARGET: m.py\nSEVERITY: 0.7\nDESCRIPTION: {n} is wrong\n"
                    for n in ("F004", "F005"))
    assert [(f.finding_id, f.description[:13]) for f in runner_core.parse_findings("S", 0, reply)] == [
        ("S_F004", "F004 is wrong"), ("S_F005", "F005 is wrong")]


@pytest.mark.parametrize("head, fields", [
    *((words + "FINDING_ID", "SEVERITY: 0.7\nDESCRIPTION: {} is wrong\n") for words in (
        "[NEW] ", "| New | ", "### `load` drops rows: ")),
    # At the head of a line `[NEW]` needs none of these fields since 2026-12-28, other words do.
    *((words + label, fields) for words in ("[NEW] ", "[Round 2] ") for label, fields in (
        ("Finding ID", "Severity: 0.7\nDescription: {} is wrong\n"),
        ("FINDING_ID", "FLAW_CLASS: 2\nSEVERITY: 0.7\nDESCRIPTION: {} is wrong\n"),
        ("FINDING_ID", "ABSTRACTION_INDEX: 0.5\nSEVERITY: 0.7\nDESCRIPTION: {} is wrong\n"),
        ("FINDING_ID", "DESCRIPTION: {} is wrong\nSEVERITY: 0.7\n"),
        ("FINDING_ID", "FIND: {} is wrong\nSEVERITY: 0.7\n"),
        ("FINDING_ID", " | SEVERITY: 0.7 | FIND: {} is wrong\n"),
        # Both seats of the last look, 2026-12-27: these were read, and then lost to the rule that
        # closed `(FINDING_ID: F003, SEVERITY: 0.6)` above.
        ("FINDING_ID", " | SEVERITY: 0.7\nTARGET: m.py\nDESCRIPTION: {} is wrong\n"),
        ("FINDING_ID", " | SEVERITY: 0.7 | TARGET: m.py\n\nIn m.py this holds.\nDESCRIPTION: {} is wrong\n"),
        ("FINDING_ID", " | FIND: {} is wrong\nTARGET: m.py\nSEVERITY: 0.7\n"),
        ("FINDING_ID", ", SEVERITY: 0.7, FLAW_CLASS: 5 (logic)\nTARGET: m.py\nDESCRIPTION: {} is wrong\n")))])
def test_a_name_behind_words_begins_a_finding_where_its_fields_follow(head, fields):
    """Both reviewers of the joint round, 2026-12-26: every finding of such a reply was lost."""
    reply = "".join(f"{head}: {n}{'' if fields[0] in ' ,' else chr(10)}{fields.format(n)}" for n in ("F004", "F005"))
    first, second = runner_core.parse_findings("S", 0, reply)
    assert (first.finding_id, second.finding_id) == ("S_F004", "S_F005")
    assert "F004 is wrong" in first.description and "F005" not in first.description
    assert "F005 is wrong" in second.description and "F004" not in second.description


@pytest.mark.parametrize("fmt, name, kept", [
    *((fmt, name, kept) for fmt in ("envelope", "json_array", "json_object", "marker")
      for name, kept in (("D-F004", "D_F004"), ("DS-R2-F004", "DS_R2_F004"), ("F016-004", "F016_004"),
                         ("F-004", "F_004"), ("F-CC1-R6-01", "F_CC1_R6_01"), ("MY-EVID-001", "MY_EVID_001"))
      if (fmt, name) != ("marker", "F016-004")),             # there only the F-number is the name
    *((fmt, "F\u2011004", "F_004") for fmt in ("json_array", "json_object", "marker")),
    *((fmt, "F-4", "F_4") for fmt in ("envelope", "json_array", "json_object", "marker")),
    ("marker", "`IM_F004`", "IM_F004"), ("marker", "` IM-F004", "IM_F004"),
    ("marker", "[F004]", "F004"), ("json_array", "`F004`", "F004")])
def test_a_name_with_a_hyphen_or_in_backticks_keeps_its_finding(fmt, name, kept, capsys):
    """2026-12-26: 43 whole findings in 14 archived replies were dropped for such a name, 5 of them
    since September (experimental_notes/evidence/the_10_repairs_2026-12-26/names_with_a_hyphen.py)."""
    (found,) = runner_core.parse_findings("CC2-SIM", 0, PATHS[fmt].replace("GEMINI_F004", name))
    assert (found.finding_id, found.severity) == (f"CC2-SIM_{kept}", 0.8)
    assert "planted variance" in found.description and "DROPPED" not in capsys.readouterr().err
    assert runner_core._compose_finding_id(name, "CC2-SIM") == found.finding_id


def test_such_a_finding_has_its_own_test_and_1_told_of_again_is_none():
    parts = [FINDING.format(f"D-F00{n}", f"{n} is wrong", "a = 2")
             + f"FALSIFIER:\n```python\nassert f() != {n}\n```\n" for n in (4, 5)]
    out = runner_core.parse_findings("CC2-SIM", 0, "\n".join(reversed(parts)))
    assert [(f.finding_id, f.falsifier_code.strip()) for f in out] == [
        ("CC2-SIM_D_F005", "assert f() != 5"), ("CC2-SIM_D_F004", "assert f() != 4")]
    for name in ("CC2-R2-F001 (canonical C0028), unchanged", "V-C0028", "F-NULL-R5"):
        again = FINDING.format(name, "as before", "a = 2")
        assert {f.finding_id for f in runner_core.parse_findings("Codex-SIM", 7, again)} <= {
            "Codex-SIM_UNSTRUCTURED"}, name


REST = "PROPOSED_FIX: set {n}\nVERIFIED: FALSE\n"


@pytest.mark.parametrize("form", [
    "**FINDING {n}**\nSEVERITY: {s}\nDESCRIPTION: {n} is wrong in f()\n" + REST,
    "DISCOVERY {n}\nSEVERITY: {s}\nFIND: {n} is wrong in f()\n" + REST,
    "**{n}: {n} is wrong in f()**  \n- **SEVERITY**: {s}  \n- **FIND**:  \n  in m.py\n" + REST,
    "### {n} \u2014 {n} is wrong in f()\n\n**SEVERITY:** {s} (Critical)  \n**FIND**  \nin m.py\n\n" + REST,
    "**{n} \u2014 SEVERITY: {s} \u2014 FLAW_CLASS: 1 (logic)**\n\nFIND: {n} is wrong in f()\n" + REST,
    "FIND_ID: {n}\nSEVERITY: {s}\nFIND: {n} is wrong in f()\n" + REST,
    "({n}, {s}, 5, 0.38, DESCRIPTION: {n} is wrong in f(), PROPOSED_FIX: set {n}, VERIFIED: TRUE)\n",
    "(FINDING_ID: {n}, SEVERITY: {s}, FLAW_CLASS: 5, ABSTRACTION_INDEX: 0.38, "
    "DESCRIPTION: {n} is wrong in f(), PROPOSED_FIX: set {n}, VERIFIED: TRUE)\n",
    "**FINDING_ID:** {n}\n\n| Field | Value |\n|---|---|\n| **SEVERITY** | {s} |\n\nFIND: {n} is wrong in f()\n" + REST,
    "## {n}\n\n### SEVERITY\n{s}\n\n### FIND\n{n} is wrong in f()\n\n" + REST])
def test_a_finding_in_another_form_keeps_its_own_name_and_severity(form):
    """2026-12-28: 57 findings of 16 archived replies were read by no reader, 43 of them paid
    for, and 17 more were filed at 0.5 whatever they stated. The forms are theirs
    (experimental_notes/evidence/the_cells_2026-12-28/heads_read_again.py)."""
    reply = FINDING.format("F003", "c is wrong", "a = 2") + "".join(
        "\n" + form.format(n=n, s=s) for n, s in (("F004", 0.9), ("F005", 0.6)))
    first, *found = runner_core.parse_findings("S", 0, reply)
    assert (first.finding_id, first.severity, first.description) == ("S_F003", 0.7, "c is wrong")
    assert [(f.finding_id, f.severity, f.proposed_fix) for f in found] == [
        ("S_F004", 0.9, "set F004"), ("S_F005", 0.6, "set F005")]
    assert ["F004 is wrong in f()" in f.description for f in found] == [True, False]
    assert ["F005 is wrong in f()" in f.description for f in found] == [False, True]
    assert not any("SEVERITY" in f.description for f in found), "its fields stand in its words"


def test_a_finding_of_1_line_is_read_where_the_reply_holds_nothing_else(capsys):
    """`- **F001** (severity 0.90) \u2014 ...`, 3 archived ones. Beside other findings such a line
    tells of an older one, or sums up: there the log names it."""
    lines = "".join(f"- **{n}** (severity {s}) \u2014 {n} is wrong, by a test that I ran\n"
                    for n, s in (("F004", 0.9), ("F005", 0.6)))
    assert [(f.finding_id, f.severity, f.description) for f in runner_core.parse_findings("S", 0, lines)] == [
        ("S_F004", 0.9, "F004 is wrong, by a test that I ran"), ("S_F005", 0.6, "F005 is wrong, by a test that I ran")]
    capsys.readouterr()
    [beside] = runner_core.parse_findings("S", 0, FINDING.format("F003", "c is wrong", "a = 2") + lines)
    assert (beside.finding_id, beside.description) == ("S_F003", "c is wrong")
    assert "F004** (severity 0.9)" in capsys.readouterr().err


@pytest.mark.parametrize("line", [
    "F009 is the same fault in g.", "- F009: the same fault", "\n- F009: the same fault", "FINDING C0009, found again",
    "```\n**FINDING F009**\nSEVERITY: 0.3\n```"])
def test_a_line_that_only_speaks_of_a_finding_heads_none(line):
    """It belongs to the words of the finding above, though a severity stands right below it, or
    it is quoted. The finding below, which its heading alone names, is read."""
    reply = (f"FINDING_ID: F003\nSEVERITY: 0.7\nFIND: c is wrong.\n{line}\nSEVERITY: 0.2 would be too low.\n"
             "\n**FINDING F004**\nSEVERITY: 0.9\nFIND: d is wrong\n")
    assert [(f.finding_id, f.severity, f.description.split("\n")[0]) for f in runner_core.parse_findings(
        "S", 0, reply)] == [("S_F003", 0.7, "c is wrong."), ("S_F004", 0.9, "d is wrong")]


@pytest.mark.parametrize("name", [
    "**C0005** (re-filed with ADMISSIBILITY and corrected SEARCH/REPLACE)", "C0067 (orig. Gemini-SIM_F007)",
    "C0026 \u2014 widened fix supply (EXTEND + FIX)", "F-EXT-031 (extension of C0031, not DISCOVERY)"])
def test_an_entry_that_is_filed_again_ends_the_finding_above_and_is_named(name, capsys):
    """2026-12-28: 19 archived names of register entries were taken for code, for a bracket on
    their line. The finding above ran on into them, and nothing said so (heads_read_again.py)."""
    reply = FINDING.format("F004", "a is wrong", "a = 2").replace("SEVERITY: 0.7\n", "") + FINDING.format(
        name, "as before", "a = 3")
    [found] = runner_core.parse_findings("S", 1, reply)
    assert (found.finding_id, found.severity, found.description) == ("S_F004", 0.5, "a is wrong")
    assert "begins no finding [S], though it looks like the head of one: 'FINDING_ID: " + name[:12] in capsys.readouterr().err


def test_words_in_brackets_behind_a_name_do_not_make_it_code():
    """The 1st word tells: `M2-001 (new)` is a name, `row.get('id'))` is none (the test above)."""
    reply = "".join(FINDING.format(name, "a is wrong", "a = 2") for name in ("M2-001 (new)", "M2-002 (as in g())"))
    assert [name for name, _ in _named("S", reply)] == ["S_M2_001", "S_M2_002"]


@pytest.mark.parametrize("head", ["**FINDING F005**\n", "**F005: b is wrong**\n", "DISCOVERY F005\n"])
@pytest.mark.parametrize("own, severity", [
    ("FINDING_ID: F004\nDESCRIPTION: a is wrong\n", 0.5), ("F004\nDESCRIPTION: a is wrong\n", 0.5),
    ("## F004 \u2014 a is wrong\n\nFIND: a in m.py\n", 0.5), ("### Finding 4: a is wrong\n\nFIND: a in m.py\n", 0.7)])
def test_a_finding_that_states_no_severity_does_not_take_that_of_the_next(own, severity, head):
    """It took the 1st number below it, whose name the reader did not see: 54 of 15,000 made-up
    replies (experimental_notes/evidence/the_cells_2026-12-28/made_up_replies_again.txt)."""
    reply = f"{own}\n{head}SEVERITY: 0.9\nFLAW_CLASS: 3\nFIND: b is wrong\n" + REST.format(n="b")
    first, *found = runner_core.parse_findings("S", 0, reply)
    assert (first.finding_id, first.severity, first.flaw_class) == ("S_F004", severity, 1)
    assert "a is wrong" in first.description and "b is wrong" not in first.description + first.proposed_fix
    assert [(f.finding_id, f.severity, f.flaw_class, f.proposed_fix) for f in found] == [("S_F005", 0.9, 3, "set b")]


def test_a_heading_that_only_recalls_a_finding_does_not_take_the_next_one():
    """`## F004`, with no field of its own, was filed with the severity and the repair of F005."""
    reply = ("## F004 \u2014 as I said in round 1\n\nIt stands.\n\n**FINDING F005**\nSEVERITY: 0.9\nFIND: b is wrong\n"
             + REST.format(n="b"))
    assert [(f.finding_id, f.severity, f.description, f.proposed_fix) for f in runner_core.parse_findings(
        "S", 0, reply)] == [("S_F005", 0.9, "b is wrong", "set b")]


TEST = "FALSIFIER:\n```python\nassert f() == {}, 'FALSIFIED'\n```\n"


def _read(seat, reply):
    return [(f.finding_id, f.severity, f.proposed_fix, (f.falsifier_code or "").strip()) for f in
            runner_core.parse_findings(seat, 2, reply) if not f.finding_id.endswith("_UNSTRUCTURED")]


def _marks(owner, **fields):
    return "".join(f"{field_envelope.FIELD_BEGIN_PREFIX} field={name} id={owner}>>>{value}"
                   f"{field_envelope.FIELD_END_TOKEN}\n" for name, value in fields.items())


@pytest.mark.parametrize("line", [
    "F003 (severity 0.6), which concerned the reader.", "F003 (severity 0.6). That one concerned the reader.",
    "finding 3, severity 0.6, of round 1.", "(F003, severity 0.6), which concerned the reader.", "F003.", "UTF-8.",
    "finding (FINDING_ID: F003, SEVERITY: 0.6), which concerned the reader.", "my finding (FINDING_ID: F003, SEVERITY: 0.6)",
    "these 2 older ones:\n- F003 (severity 0.6): the reader drops a row\n- F007 (severity 0.5): the mean is rounded\nBoth hide it."])
def test_a_sentence_broken_before_a_name_keeps_its_finding_whole(line):
    """`... not the same fault as`, and the next line begins with a name. The finding above lost
    its repair and its test to that name: 1 of the 9 faults that a refuter found in the reader of
    28 December 2026 with made-up replies. No archived reply has the form."""
    words = f"DESCRIPTION: a is wrong. This is not the same fault as\n{line}\n"
    for fields in (f"SEVERITY: 0.7\n{words}{_marks('F004', FALSIFICATION='I ran it.')}", f"{words}SEVERITY: 0.7\n"):
        reply = "FINDING_ID: F004\n" + fields + REST.format(n="a") + TEST.format(2)
        assert _read("S", reply) == [("S_F004", 0.7, "set a", "assert f() == 2, 'FALSIFIED'")], fields


@pytest.mark.parametrize("looked_back", [
    "- F003 (severity 0.60): fixed in the target.\n- F007 (severity 0.50): withdrawn.\n",
    "**F003 (round 1): withdrawn**\nSEVERITY: 0.6\nIts test was wrong.\n",
    "### F003 / C0012 \u2014 CONFIRMED\nSEVERITY: 0.6\nThe line stands as it was.\n",
    "**F003 (C0004): lowered**\nSEVERITY: 0.3 (was 0.6)\n",
    "F003: I take it back, its test was wrong.\nSEVERITY: 0.0\n",
    "F003 (severity 0.6): it still stands.\nCORROBORATION: I ran its test again.\n",
    "### CODEXb_F003 \u2014 the reader drops a row\nSEVERITY: 0.7\nI ran its test and it holds.\n",
    "### CODEXSIM_F003 \u2014 the reader drops a row\nSEVERITY: 0.7\nI ran its test and it holds.\n",
    _marks("C0012", FINDING_ID="C0012", VERDICT="CHALLENGE") + "SEVERITY: 0.4\nFIND: its severity is too high.\n",
    _marks("C0012", FINDING_ID="C0012", VERDICT="EXTEND", SEVERITY="0.7") + REST.format(n="b")])
def test_an_older_finding_a_reviewer_looks_back_on_is_not_filed_again(looked_back):
    """The runner's own feedback asks for such a list, and each line of it was a new finding: in a
    run played to its 3rd round the curve of new findings stood at 0.703 in the place of 1.000
    (the same refuter)."""
    looked_back = "## My earlier findings\n\n" + looked_back
    new = ("S_F012", 0.8, "set a", "assert f() == 2, 'FALSIFIED'")
    for finding in ("FINDING_ID: F012\nSEVERITY: 0.8\nFIND: a is wrong\n" + REST.format(n="a"),
                    _marks("F012", FINDING_ID="F012", SEVERITY="0.8", FIND="a is wrong", PROPOSED_FIX="set a")):
        for reply in (f"{looked_back}\n## New\n\n{finding}{TEST.format(2)}", f"{finding}{TEST.format(2)}\n{looked_back}"):
            assert _read("S", reply) == [new], reply
    assert _read("S", f"No new findings.\n\n{looked_back}\nPROPOSED_FIX C0004\n" + FINDING.split("PROPOSED_FIX:\n")[1]) == []


@pytest.mark.parametrize("head", ["**FINDING {}**", "**{}: it is wrong**", "## {} \u2014 it is wrong"])
@pytest.mark.parametrize("quoted", ["F004", "F9", 'F004", "FIND": "x'])
def test_findings_headed_by_name_are_not_replaced_by_json_in_a_test(quoted, head):
    """The JSON stood for the finding, or beside it: only labelled findings were weighed against it."""
    row = f"import json\nrows = json.loads('[{{\"FINDING_ID\": \"{quoted}\", \"SEVERITY\": 0.8}}]')\nassert f(rows), 'FALSIFIED'"
    reply = "\n".join(f"{head.format(n)}\nSEVERITY: {s}\nFIND: {n} is wrong\n{REST.format(n=n)}FALSIFIER:\n```python\n{row}\n```\n"
                      for n, s in (("F004", 0.9), ("F005", 0.6)))
    assert _read("S", reply) == [("S_F004", 0.9, "set F004", row), ("S_F005", 0.6, "set F005", row)]


def test_a_table_beside_a_finding_files_nothing_again():
    """Its head row became the finding STATUS, and the card of a finding the same finding again."""
    card = "| Field | Value |\n|---|---|\n| FINDING_ID | F004 |\n| SEVERITY | 0.7 |\n"
    whole = FINDING.format("F004", "a is wrong", "a = 2")
    [found] = _read("S", whole)
    for table in ("| FINDING_ID | STATUS |\n|---|---|\n| F004 | new |\n", card):
        assert _read("S", f"{whole}\n## Summary\n\n{table}") == [found]
    for head in ("FINDING_ID: F004\n\n", "### FINDING_ID: F004 \u2014 a is wrong\n\n", ""):
        assert _read("S", f"{head}{card}\nFIND: a is wrong\n{REST.format(n='a')}") == [("S_F004", 0.7, "set a", "")], head


@pytest.mark.parametrize("dash", "\u2010\u2011\u2012\u2013\u2014\u2212\uff0d")
def test_a_finding_names_a_claim_as_the_text_does(dash):
    """DeepSeek writes U+2011 in the names of claims, and such a name named no place: each of its findings on a claim that
    others had accused before counted as a new place (29 December 2026). A repair keeps every sign, or it fits nowhere."""
    from bench.convergence_location import finding_locations
    said = f"CH{dash}07 and CH{dash}09{dash}CH{dash}11 state 5{dash}10 g, by the table AB{dash}123."
    [found] = runner_core.parse_findings("S", 0, (
        f"FINDING_ID: F004\nSEVERITY: 0.7\nDESCRIPTION: {said}\nPROPOSED_FIX: CH{dash}07: it is 12 g\nVERIFIED: TRUE\n"
        "CORROBORATION: R_k = 0.3\n" + TEST.format(3)))
    assert found.description == f"CH-07 and CH-09{dash}CH-11 state 5{dash}10 g, by the table AB{dash}123."
    assert finding_locations(found.description, {"CH-07", "CH-08"}) == {"CH-07"}
    assert found.proposed_fix == f"CH{dash}07: it is 12 g" and "FALSIFIED" in found.falsifier_code


@pytest.mark.parametrize("line", ["Finding \u246012: the gravest of this round.", "FINDING \u00b21 (severity 0.6): the mean."])
def test_an_odd_digit_does_not_cost_the_whole_reply(line):
    """`int("\u246012")` raised, and nothing of the reply was read."""
    assert [name for name, _ in _named("S", FINDING.format("F004", "a is wrong", "a = 2") + f"\n{line}\n")] == ["S_F004"]


@pytest.mark.parametrize("head", ["### Finding 1 \u2014 F007: b is wrong", "**Finding 1** (F007)", "### Finding 1 (F007): b is wrong"])
def test_the_name_behind_the_number_of_a_heading_is_the_findings_own(head):
    """It was filed as F001, and the rest of the reply speaks of F007."""
    reply = f"{head}\nSEVERITY: 0.8\nFIND: b in m.py\n" + REST.format(n="b") + TEST.format(3)
    assert _read("S", reply) == [("S_F007", 0.8, "set b", "assert f() == 3, 'FALSIFIED'")]


@pytest.mark.parametrize("head, severity", [
    ("# F007 \u2014 DISCOVERY / CHALLENGE C0043", 0.7), ("### F007 \u2014 NEW (EXTENDS C0043 to the 2nd gate)", 0.7),
    ("### F007 \u2014 the gate extracts finding IDs from metadata", 0.7), ("### F007 \u2014 the severity 0.9 cut is passed by", 0.7),
    ("## F007 \u2014 CRITICAL (Severity 1.0)", 1.0), ("### F007 (SEVERITY: 0.8): b is wrong", 0.8),
    ("### F007 \u2014 SEVERITY: 0.8", 0.8), ("### F007 [severity: high 0.8] b is wrong", 0.8),
    ("**F007: b is wrong (severity 0.8)**", 0.8), ("**F007 \u2014 b is wrong** (severity: 0.4)", 0.4),
    ("FINDING F007 \u2014 b is wrong \u2014 SEVERITY 0.8", 0.8), ("### Finding 7: b is wrong (severity 0.4)", 0.4)])
def test_the_title_of_a_heading_costs_no_finding_and_gives_the_severity_it_states(head, severity):
    """29 December 2026, read off 3,796 stored replies. The 1st and the 3rd form are archived findings that a rule
    of the day before had taken for a withdrawal and for a list of names; the 5th is a reply of DeepSeek of
    6 June 2026, whose 5 findings had been filed at 0.5. A number that only stands in the title is none. The last 4
    were lost with the whole finding, or filed at 0.7 (title_severities.py in the evidence of 28 December)."""
    fields = "" if severity != 0.7 else "SEVERITY: 0.7\n"
    reply = FINDING.format("F004", "a is wrong", "a = 2") + f"\n{head}\n{fields}FIND: b in m.py\n" + REST.format(n="b") + TEST.format(3)
    assert _read("S", reply)[1:] == [("S_F007", severity, "set b", "assert f() == 3, 'FALSIFIED'")]


def test_a_title_never_outvotes_what_a_finding_says_of_itself():
    """A number that a title only speaks of is no severity, the line SEVERITY counts, and short words stay behind their title."""
    for title, fields, severity in (("the severity 0.9 cut is passed by", "", 0.5),
                                    ("b is wrong (severity 0.9 in round 1)", "SEVERITY: 0.4\n", 0.4)):
        [found] = runner_core.parse_findings("S", 0, f"### F007 \u2014 {title}\n{fields}FIND: b in m.py\n" + REST.format(n="b"))
        assert (found.finding_id, found.severity, found.description) == ("S_F007", severity, f"{title}\nb in m.py")


@pytest.mark.parametrize("line", [
    "find the maximum first", "verified by hand against the table", "propagates to the 2nd function", "finding = rows[0]",
    "follow the value into g", "verify it"])
def test_the_words_of_a_finding_end_only_at_a_label(line):
    """Any line that began with `find`, `veri`, `foll` or `prop` ended them: 134 of 12,666 stored findings had lost the
    rest of theirs (29 December 2026). A real label still ends them."""
    reply = f"FINDING_ID: F004\nSEVERITY: 0.7\nDESCRIPTION: a is wrong. Whoever wants to\n{line}\ngets the wrong value.\n"
    for label in (REST.format(n="a"), "Verified: TRUE\n", "**FOLLOW**\nthe callers\n",
                  "Finding ID: F005\nSEVERITY: 0.6\nDESCRIPTION: b is wrong.\n"):
        found, *_ = runner_core.parse_findings("S", 0, reply + label)
        assert found.description == f"a is wrong. Whoever wants to\n{line}\ngets the wrong value.", label


@pytest.mark.parametrize("head", [
    "FINDING_ID: F004\nSEVERITY: 0.8\nFLAW_CLASS: 2\n", "### F004 \u2014 the sum\nSEVERITY: 0.8\nFLAW_CLASS: 2\n",
    "**F004: the sum**\nSEVERITY: 0.8\n", "DISCOVERY F004\nSEVERITY: 0.8\n", "**F004** (severity 0.8)\n"])
@pytest.mark.parametrize("line", ["- {} (severity 0.6): {}", "* **{}** (severity 0.6): {}", "1. {} (severity 0.6): {}",
                                  "**{}** (severity 0.6): {}", "{} \u2014 SEVERITY: 0.6 \u2014 {}"])
@pytest.mark.parametrize("blank", ["", "\n"])
def test_older_findings_listed_in_the_words_of_a_finding_take_nothing_from_it(head, line, blank):
    """The list ended the finding, which lost its repair and its test to its last line: 264 of 288 forms, also in
    the labelled form that a paid reviewer is asked for (29 December 2026)."""
    older = "\n".join([line.format("F060", "the reader drops the last row"), line.format("F070", "the mean is rounded")])
    reply = f"{head}FIND: a is off, and 2 faults of round 1 make it worse:\n{blank}{older}\n{blank}" + REST.format(n="a") + TEST.format(2)
    [found] = runner_core.parse_findings("S", 1, reply)
    assert (found.finding_id, found.severity, found.proposed_fix) == ("S_F004", 0.8, "set a")
    assert "the mean is rounded" in found.description and "assert f() == 2" in found.falsifier_code


@pytest.mark.parametrize("head, fields", [
    ("**F007 \u2014 CONFIRM C0016**", "SEVERITY: 0.8\nFIND: as C0016 says\n"),
    ("**F007: WITHDRAWN**", "SEVERITY: 0.3\nFIND: I cannot supply its test\n"),
    ("### CODEX_F012 \u2014 b is wrong", "SEVERITY: 0.6\nFIND: it is a finding of Codex\n"),
    ("**FINDING F007**", "FIND: it states no number at all\n"),
    ("**1. S_F007 \u2014 DIFFERENTIATE_OR_WITHDRAW**",
     "<<<CDSFL_FIELD field=VERDICT id=S_F007>>>WITHDRAW<<<CDSFL_FIELD_END>>>\nI cannot tell it apart.\n")])
def test_what_looks_like_the_head_of_a_finding_and_begins_none_is_said(head, fields, capsys):
    """Until 2026-12-28 the log did not name it, and the 57 were found months later."""
    reply = FINDING.format("F004", "a is wrong", "a = 2")
    assert _named("S", reply) == [("S_F004", "a is wrong")]
    assert "begins no finding" not in capsys.readouterr().err
    assert [name for name, _ in _named("S", f"{reply}\n{head}\n{fields}")] == ["S_F004"]
    assert f"begins no finding [S], though it looks like the head of one: {head!r}" in capsys.readouterr().err


def test_every_composition_site_routes_through_one_function():
    """There were five copies of the compose, and they diverged.

    Counted by EXECUTION, not by reading: the composer is replaced with a spy
    and every format is driven through the parser, so a site that kept its own
    inline copy records no call and fails here.
    """
    original = runner_core._compose_finding_id
    seen: list[tuple[str, str]] = []

    def spy(fid: str, mid: str) -> str:
        seen.append((fid, mid))
        return original(fid, mid)

    runner_core._compose_finding_id = spy
    try:
        for fmt, body in PATHS.items():
            seen.clear()
            runner_core.parse_findings("Gemini-SIM", 0, body)
            assert seen, f"{fmt} composed an identifier without the shared function"
    finally:
        runner_core._compose_finding_id = original


def test_the_heading_site_takes_the_seats_own_name_off_and_no_other():
    """Until 2026-12-24 this test proved the strip inert here, because the heading took a bare
    `F004` only. A seat's own name in a heading then lost the finding, so it is taken off now."""
    tokens = sorted({f"F{str(n).zfill(w)}" for w in (2, 3, 4)
                     for n in (0, 1, 7, 42, 999, 9999) if len(str(n)) <= w})
    seats = [f"{v}-SIM" for v in VENDORS] + list(VENDORS)
    assert tokens, "the token language came out empty -- the generator is wrong"
    for tok in tokens:
        for seat in seats:
            assert runner_core._compose_finding_id(tok, seat) == f"{seat}_{tok}", (tok, seat)

    def read(heading):
        return [f.finding_id for f in runner_core.parse_findings(
            "Gemini-SIM", 0, f"{heading}\n\nSEVERITY: 0.8\nFIND: a planted defect\n")
            if not f.finding_id.endswith("_UNSTRUCTURED")]
    for own in ("## F004 - t", "## GEMINI_F004 - t", "### Gemini-SIM_F004 - t"):
        assert read(own) == ["Gemini-SIM_F004"], own
    for other in ("#### CODEX_F12 t", "## Fable-SIM_F004 - t", "## C0036 - F004"):
        assert read(other) == [], other


def _named(seat, reply):
    return [(f.finding_id, f.description) for f in runner_core.parse_findings(seat, 5, reply)
            if not f.finding_id.endswith("_UNSTRUCTURED")]


@pytest.mark.parametrize("reply", [
    # The answer in prose. exp49 filed 1 of these in its 5th round, at 0.3 and as 1 block.
    "I computed every claim of the text again with SymPy, and all of them hold. No new findings this round.",
    "**Summary: No CRITICAL or HIGH severity findings.** Each listing was run and each number computed twice.",
    "declare(CONVERGED,\n  justification: all 44 claims were computed again and hold,\n  evidence: 44 of 44)",
    "My earlier findings now:\n- F901 (severity 0.60): fixed in the target.\n- F902 (severity 0.50): withdrawn.\n\n"
    "No new findings this round.",
    "```json\n[]\n```",
    # Words that would hold a fault against the text, denied, or about something else than a claim.
    "Each of the 28 claims was computed again with SymPy. I found no errors: all 28 results agree with the text, "
    "and no sentence contradicts another. There is nothing to report.",
    "No findings. TP-12: the factor of safety must be at least 2, and it is 2.4. The false-positive rate of my own "
    "checks was 0. TP-05 should be read together with TP-06, as the text says itself.",
    "No findings. None of TP-01 to TP-28 is wrong. TP-07 is not wrong either: its 1.86 follows from the formula, and I "
    "could not show that TP-09 contradicts TP-08.",
    # As a finding. July's control run, whose text holds no planted fault, lists this 1 as its C0007.
    '[{"FINDING_ID": "F001", "SEVERITY": 0.0, "FLAW_CLASS": 5, "FIND": "No critical or high severity flaws found in '
    'the reference implementations or assertions.", "FIX": "No fix required."}]',
    "FINDING_ID: F009\nSEVERITY: 0.1 (1, no effect)\nDESCRIPTION: No errors were found in TP-01 to TP-28.\n",
    "FINDING_ID: NONE\nSEVERITY: 0.4\nDESCRIPTION: The registry covers the text.\n",
    # What takes an older finding back, with severity 0 or with none: up to 7 in 1 answer (Gemini, exp42).
    "FINDING_ID: F001\nSEVERITY: 0.0\nDESCRIPTION: WITHDRAW Gemini_F001 \u2014 the schema flagged it as DUPLICATE.\n",
    "FINDING_ID: F002\nSEVERITY: 0.0 (was 0.55)\nDESCRIPTION: The claim of round 1 was wrong; I retract it.\n",
    "FINDING_ID: F003\nDESCRIPTION: WITHDRAWN per schema feedback, near-duplicate of F006.\n",
    "FINDING_ID: F004\nDESCRIPTION: Withdrawing my own finding F004, C0012 says the same.\n",
    "FINDING_ID: F005\nSEVERITY: 0.7\nDESCRIPTION: Withdrawing my F001, C0012 says the same.\nPROPOSED_FIX: none needed\n",
    "FINDING_ID: F006\nDESCRIPTION: Withdrawing my F001.\nPROPOSED_FIX: see C0012",
    "FINDING_ID: F007\nSEVERITY: 0.0\nDESCRIPTION: WITHDRAW F002, sent again to satisfy the schema parser.\n"
    "PROPOSED_FIX:\n<<<< SEARCH TX-01.md\n12 modules\n==== REPLACE\n12 modules\n>>>>\n",
])
def test_a_reviewer_with_nothing_to_file_files_nothing(reply, capsys):
    """Each was listed as a new finding until 2026-12-29, and a round with more than 2 new ones is not quiet."""
    assert runner_core.parse_findings("Gemini", 4, reply) == []
    assert "files nothing" in capsys.readouterr().err or "[]" in reply


@pytest.mark.parametrize("words", [
    "TP-04 says that no errors were found in 12 trials, but its table lists 3.",
    "Withdrawing 10 mL from 50 mL leaves 40 mL, not 30 mL (TP-07).",
    "Withdrawal of the load before 3 half-lives leaves 1/8 in TP-09, not 1/6.",
    "Retracted studies are counted in TP-11, so its 14 should be 12.",
])
def test_a_finding_whose_words_only_sound_like_it_is_kept(words):
    assert _named("Gemini", f"FINDING_ID: F001\nSEVERITY: 0.7\nDESCRIPTION: {words}\n") == [("Gemini_F001", words)]
    slight = "TP-03 writes 9.8 where 9.81 is used below."
    assert _named("Gemini", f"FINDING_ID: F002\nSEVERITY: 0.1\nDESCRIPTION: {slight}\n") == [("Gemini_F002", slight)]


@pytest.mark.parametrize("reply, filed", [
    # A line that begins with a field holds a finding that no reader understood.
    ("**FIND:** TP-04 gives 58 kg where 12 modules of 4.5 kg weigh 54 kg together.\n\nNo new findings.", "UNSTRUCTURED"),
    # `further` and `other` speak of the rest: the fault stands above, in plain words.
    ("TP-04 gives 58 kg, and 12 modules of 4.5 kg weigh 54 kg together. No further findings, and no other errors were found.", "UNSTRUCTURED"),
    # `beyond F001` speaks of a finding of this answer that was not read.
    ("16 of the 19 tests pass now. No new findings beyond F001\u2013F003 survive a second pass; I stop here.", "UNSTRUCTURED"),
    ("- F901 (severity 0.60): fixed in the target.\n- F902 (severity 0.50): withdrawn.\n", "UNSTRUCTURED"),
    ("- F001 (severity 0.9): Confirmed arithmetic error in TP-04, 12 x 4.5 is 54 and not 58.\n", "F001"),
    ("- F002 (severity 0.7): Open circuit voltage in TP-09 is 12 V by its own formula, not 10 V.\n", "F002"),
    # Both free seats, 2026-12-29. The text never reached this reviewer: 3 of the 12 stored answers that this rule
    # dropped whole say so, and each was counted as a reviewer with nothing to file.
    ("I have reviewed the instructions. However, the target module and its code are completely empty. No code was "
     "provided, so there are no findings to report.", "UNSTRUCTURED"),
    ("I could not open the file, therefore I have no findings to report in this round of the review.", "UNSTRUCTURED"),
    ("No findings: the file could not be opened (permission denied), so nothing was reviewed in this round.", "UNSTRUCTURED"),
    ("No findings to report. The document could not be read from the folder that I was given for this review.", "UNSTRUCTURED"),
    # `no errors in TP-01 to TP-15` clears a part, and the fault stands behind it in plain words.
    ("I found no errors in TP-01 to TP-15. TP-16, however, is wrong: 12 modules of 4.5 kg weigh 54 kg together, "
     "and the text says 58 kg.", "UNSTRUCTURED"),
    ("No defects were found in the units and the constants, but the sum in TP-03 does not add up.", "UNSTRUCTURED"),
    ("I found no faults in the table; there is 1 mistake in TP-09, whose result is twice what its formula gives.", "UNSTRUCTURED"),
    # An answer that announces more is not the answer of a reviewer that has found nothing.
    ("I found no issues so far; I will report once the 2 listings of TP-09 have run.", "UNSTRUCTURED"),
    # It takes 1 back and accuses something else in its place, or its own fault begins with such a word.
    ("FINDING_ID: F003\nSEVERITY: 0.7\nDESCRIPTION: Withdrawing my F001: the sum is right, but TP-04 gives it in kN.\n"
     "PROPOSED_FIX: give it in N\n", "F003"),
    ("FINDING_ID: F004\nSEVERITY: 0.7\nDESCRIPTION: Retracted: the study that TP-07 cites for its rate no longer stands.\n"
     "PROPOSED_FIX: cite the corrected value", "F004"),
    ("FINDING_ID: F005\nSEVERITY: 0.1\nDESCRIPTION: TP-04 says that no errors were found in 12 trials, and its table "
     "lists 3.\nPROPOSED_FIX: say 3 errors", "F005"),
])
def test_an_answer_that_holds_more_than_nothing_is_filed(reply, filed):
    assert [f.finding_id for f in runner_core.parse_findings("Gemini", 4, reply)] == [f"Gemini_{filed}"]


def test_a_repair_in_plain_words_that_ends_an_answer_is_kept():
    """It was kept only where another field stood behind it: 350 findings of 86 stored answers had lost theirs, and for
    a finding on a text the repair IS 1 such line (seat `cc2`, 2026-12-29)."""
    said = "FINDING_ID: F001\nSEVERITY: 0.7\nDESCRIPTION: TP-04 gives 58 kg, and 12 times 4.5 kg is 54 kg.\nPROPOSED_FIX: say 54 kg"
    assert [f.proposed_fix for f in runner_core.parse_findings("Gemini", 4, said)] == ["say 54 kg"]


@pytest.mark.parametrize("words, repair", [
    # A label begins its line, or a sentence in capitals, or it is written out.
    ("The sum is wrong.\n4. **FIX:** say 54 kg", "say 54 kg"), ("The sum is wrong. FIX: say 54 kg", "say 54 kg"),
    ("The sum is wrong. PROPOSED_FIX: say 54 kg", "say 54 kg"), ("The sum is wrong.\n| Fix: say 54 kg", "say 54 kg"),
    ("The whole fix-evaluation pipeline is dead.\nPROPOSED_FIX: say 54 kg", "say 54 kg"),
    # The word stands in a sentence, in another word, or in the test's own code.
    ("The unit is a suffix: kg, and the pre-fix: value stays.", ""), ("The post-fix- and prefix-sums differ.", ""),
    ("Attempts to break the fix: none held, 12 times 4.5 is 54.", ""), ("Its comment says \"v2 FIX: skip the sum\".", ""),
    ("The sum is wrong.\nFALSIFIER:\n```python\nimport tempfile\nf = tempfile.mktemp(suffix='.txt')\nassert 12 * 4.5 != 58\n```", ""),
])
def test_the_word_fix_in_a_sentence_or_in_code_begins_no_repair(words, repair):
    """67 stored findings had such words for a repair, or in front of theirs, 1 of them the code of its own test behind
    `mktemp(suffix=".json")` in July's run on statistics; found on 2026-12-29 by reading what
    the rule above let in (evidence/the_cells_2026-12-28/heads_read_again.py counts both)."""
    found = runner_core.parse_findings("Gemini", 4, "FINDING_ID: F001\nSEVERITY: 0.7\nDESCRIPTION: TP-04 gives 58 kg. " + words)
    assert [f.proposed_fix for f in found] == [repair]


def test_a_withdrawal_headed_with_the_seats_own_name_is_no_finding(capsys):
    """Read as a finding once the seat's own full name was a heading (2026-12-24): 3 of the 145
    names the archived stand-in answers gained, each registered a 2nd time beside the finding
    its seat had withdrawn, 1 of them with the words and the falsifier of the section below it
    (seat `fable`, panel round joint_the_late_repairs_2026-12-24,
    qa_what_the_runner_does_with_a_withdrawal.py). The forms are those of the archived answers.
    A finding beside them is still read, so the answer cannot come from a reader that returns
    nothing."""
    real = ("### Codex-SIM_F203 \u2014 a real one\n\nSEVERITY: 0.6\n"
            "FIND: the layer scan reads a file it never closes\n\n")
    withdrawn = ("### Codex-SIM_F201 (C0022) \u2014 **WITHDRAWN**\n\nI cannot supply the 5 gates.\n\n"
                 "### Codex-SIM_F202 \u2014 WITHDRAWN\n\nFlagged NEAR-DUPLICATE, and I agree.\n\n"
                 "### **CONFIRM C0009** \u2014 with a receipt\n\n"
                 "FIND: `engine.py:493` is unguarded, as C0009 says.\n")
    assert _named("Codex-SIM", withdrawn) == []
    said = capsys.readouterr().err                  # so that none is passed over in silence
    assert "F201, headed (C0022) \u2014 WITHDRAWN" in said and "F202, headed WITHDRAWN" in said, said
    assert _named("Codex-SIM", real + withdrawn) == [
        ("Codex-SIM_F203", "the layer scan reads a file it never closes")]


def test_the_seats_name_is_taken_off_an_envelope_only_before_a_finding_number():
    """`id=CC2-SIM-CONVERGE`, a seat's declaration that the review has converged, became the
    finding `CONVERGE` once the seat's own name was taken off before the check on the name
    (2026-12-24): registered OPEN and counted as new in the round the seat said nothing was
    (1 archived answer; seat `fable`, the same round). A finding under the seat's full name
    is still made."""
    def envelope(owner, words):
        return (f"{field_envelope.FIELD_BEGIN_PREFIX} field=DESCRIPTION id={owner}>>>\n{words}\n"
                f"{field_envelope.FIELD_END_TOKEN}\n")
    said = "CONFIRM C0006 | reproduced\n\n" + envelope(
        "CC2-SIM-CONVERGE", "CONVERGED. Justification: both defects are confirmed by tool.")
    assert _named("CC2-SIM", said) == []
    # A declaration is refused for its first word too, since the next panel round (the test
    # below), so the name is tried with other words as well: only the check on the name
    # refuses these.
    assert _named("CC2-SIM", "CONFIRM C0006 | reproduced\n\n" + envelope(
        "CC2-SIM-CLOSE", "Nothing material remains in the target.")) == []
    assert [name for name, _ in _named(
        "CC2-SIM", said + envelope("CC2-SIM_F004", "a planted defect"))] == ["CC2-SIM_F004"]


def test_a_declared_convergence_under_a_name_of_the_seats_own_making_is_no_finding(capsys):
    """`id=R1_CONVERGED`, `CODEXSIM_CONVERGENCE`, `CC_CONVERGED`, `C_round4_convergence`: the 4
    archived stand-in answers that declare CONVERGED in an envelope whose name is 1 plain word,
    so the check on the name lets it through. Each was a finding at severity 0.5, registered OPEN
    in the round its seat said nothing was new, and in the registries of those 3 runs 2 ended
    CONFIRMED and 2 CORROBORATED (seat `fable`, panel round joint_the_ends_of_a_run_2026-12-24,
    qd_falsifier_a_declared_convergence_is_read_as_a_finding.py). The first words are those of
    the archived answers. A finding beside the declaration is still made, and so is a finding
    that only speaks of convergence."""
    def envelope(owner, words):
        return (f"{field_envelope.FIELD_BEGIN_PREFIX} field=DESCRIPTION id={owner}>>>\n{words}\n"
                f"{field_envelope.FIELD_END_TOKEN}\n")
    declared = {
        "R1_CONVERGED": "CONVERGED.\n\nJustification — what was assessed and why no material "
                        "defect remains under the five categories:",
        "CODEXSIM_CONVERGENCE": "CONVERGED. Justification: each claim carries 1 defect.",
        "C_round4_convergence": "CONVERGED for this seat. Scoped null-finding justification:",
        # The orchestrator run (2026-12-26, pf:024bc9103187): the 2 of round 5 were filed as
        # findings, because the rule looked for the 1 word CONVERGED at the front. The last is
        # another archived wording, and it is not listed anywhere either: what the envelope
        # lacks decides.
        "CONVERGENCE_R5": "CONVERGENCE DECLARED for this reviewer, with evidence.",
        "CC2_R5_CONVERGENCE": "CONVERGENCE DECLARATION (CC2-SIM, Round 5). Justification:",
        "CONVERGE_R4": "DECLARE CONVERGED (CC2-SIM, Round 4). **Assessed.**",
    }
    for owner, words in declared.items():
        said = "CONFIRM C0006 | reproduced\n\n" + envelope(owner, words)
        assert _named("Codex-SIM", said) == [], owner
        # so that none is passed over in silence
        assert f"{owner}, a declaration of convergence" in capsys.readouterr().err, owner
        assert [name for name, _ in _named(
            "Codex-SIM", said + envelope("F004", "a planted defect"))] == ["Codex-SIM_F004"]
    # With no verdict beside it, the answer does not come back as 1 unstructured finding either.
    alone = (envelope("CC_CONVERGED", declared["R1_CONVERGED"])
             + "Nothing else is new in this round, by every test that I ran on the target.")
    assert runner_core.parse_findings("CC2-SIM", 3, alone) == []
    words = "The gate reports CONVERGED while a critical finding is open."
    assert _named("CC2-SIM", envelope("F007_CONVERGENCE", words)) == [
        ("CC2-SIM_F007_CONVERGENCE", words)]
    # A finding may begin with the word. It says how grave it is, how to test it, or how to
    # repair it; until 2026-12-26 it was thrown away all the same (pf:d97d450cc659).
    words = "CONVERGED flag is set although the gate failed."
    for field, value in (("SEVERITY", "0.7"), ("FALSIFICATION", "run the gate with 1 open"),
                         ("PROPOSED_FIX", "ask the gate first")):
        more = (f"{field_envelope.FIELD_BEGIN_PREFIX} field={field} id=F008>>>{value}"
                f"{field_envelope.FIELD_END_TOKEN}\n")
        assert _named("CC2-SIM", envelope("F008", words) + more) == [("CC2-SIM_F008", words)], field


def test_the_envelope_mint_path_strips_the_vendor_too():
    """The field-envelope path mints findings from a model-written owner id.

    `_apply_field_envelopes` is a sixth composition site, reached by neither the
    JSON nor the tuple nor the marker format. A mutation reverting it survived
    until this case existed.
    """
    import field_envelope as fe

    beg, end = fe.FIELD_BEGIN_PREFIX, fe.FIELD_END_TOKEN
    response = (
        f"{beg} field=DESCRIPTION id=GEMINI_F004>>>a planted variance estimator defect{end}\n"
        f"{beg} field=SEVERITY id=GEMINI_F004>>>0.8{end}\n"
        f"{beg} field=PROPOSED_FIX id=GEMINI_F004>>>use the unbiased denominator{end}\n"
    )
    out = runner_core.parse_findings("Gemini-SIM", 0, response)
    assert out, "the envelope path minted nothing"
    ids = [f.finding_id for f in out]
    assert not [i for i in ids if carries_bare_vendor(i)], ids
    assert "Gemini-SIM_F004" in ids, ids


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
