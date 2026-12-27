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


FINDING = ("FINDING_ID: {}\nSEVERITY: 0.7\nDESCRIPTION: {}\nPROPOSED_FIX:\n"
           "<<<< SEARCH m.py\na = 1\n==== REPLACE\n{}\n>>>>\n")


@pytest.mark.parametrize("words, code", [
    ('C0018 is a malformed entry ("FINDING_ID: F003, sev 0.50" with no description).', "a = 2"),
    ('the entry "FINDING_ID: F003\nSEVERITY: 0.50" has no description', "a = 2"),
    ("FINDING_ID: F003\nSEVERITY: 0.70, said a 2nd time under its own label", "a = 2"),
    # Seat `cc2`, 2026-12-27: each of these 2 cost the finding its repair.
    ("a is wrong.\nThe same off-by-1 as my older finding (FINDING_ID: F003, SEVERITY: 0.6).", "a = 2"),
    ('it was said before.\nThe entry "FINDING_ID: F003\nSEVERITY: 0.50" has no description', "a = 2"),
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
    "I am done.<\uff5cend\u2581of\u2581thinking\uff5c>", "I am done.</think>"])
def test_a_name_at_the_head_of_its_line_begins_a_finding(lead):
    reply = "".join(f"{lead}FINDING_ID: {n}\nTARGET: m.py\nSEVERITY: 0.7\nDESCRIPTION: {n} is wrong\n"
                    for n in ("F004", "F005"))
    assert [(f.finding_id, f.description[:13]) for f in runner_core.parse_findings("S", 0, reply)] == [
        ("S_F004", "F004 is wrong"), ("S_F005", "F005 is wrong")]


@pytest.mark.parametrize("head, fields", [
    *((words + "FINDING_ID", "SEVERITY: 0.7\nDESCRIPTION: {} is wrong\n") for words in (
        "[NEW] ", "| New | ", "### `load` drops rows: ")),
    ("[NEW] Finding ID", "Severity: 0.7\nDescription: {} is wrong\n"),
    ("[NEW] FINDING_ID", "FLAW_CLASS: 2\nSEVERITY: 0.7\nDESCRIPTION: {} is wrong\n"),
    ("[NEW] FINDING_ID", "ABSTRACTION_INDEX: 0.5\nSEVERITY: 0.7\nDESCRIPTION: {} is wrong\n"),
    ("[NEW] FINDING_ID", "DESCRIPTION: {} is wrong\nSEVERITY: 0.7\n"),
    ("[NEW] FINDING_ID", "FIND: {} is wrong\nSEVERITY: 0.7\n"),
    ("[NEW] FINDING_ID", " | SEVERITY: 0.7 | FIND: {} is wrong\n"),
    # Both seats of the last look, 2026-12-27: these were read, and then lost to the rule that
    # closed `(FINDING_ID: F003, SEVERITY: 0.6)` above.
    ("[NEW] FINDING_ID", " | SEVERITY: 0.7\nTARGET: m.py\nDESCRIPTION: {} is wrong\n"),
    ("[NEW] FINDING_ID", " | SEVERITY: 0.7 | TARGET: m.py\n\nIn m.py this holds.\nDESCRIPTION: {} is wrong\n"),
    ("[NEW] FINDING_ID", " | FIND: {} is wrong\nTARGET: m.py\nSEVERITY: 0.7\n"),
    ("[NEW] FINDING_ID", ", SEVERITY: 0.7, FLAW_CLASS: 5 (logic)\nTARGET: m.py\nDESCRIPTION: {} is wrong\n")])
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
    assert "F201, headed WITHDRAWN" in said and "F202, headed WITHDRAWN" in said, said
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
