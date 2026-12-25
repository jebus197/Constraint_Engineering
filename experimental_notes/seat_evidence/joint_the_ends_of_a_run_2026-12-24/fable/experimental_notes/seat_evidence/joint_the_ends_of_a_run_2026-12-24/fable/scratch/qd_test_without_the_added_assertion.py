# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ac488458ff62d9a21c2fbb089e1e9e4a9302ce29b08d3988ed12863035d3268a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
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
        "CODEXSIM_CONVERGENCE": "CONVERGED. Justification: each computable claim carries 1 defect.",
        "C_round4_convergence": "CONVERGED for this seat. Scoped null-finding justification:",
    }
    for owner, words in declared.items():
        said = "CONFIRM C0006 | reproduced\n\n" + envelope(owner, words)
        assert _named("Codex-SIM", said) == [], owner
        # so that none is passed over in silence
        assert f"{owner}, a declaration that begins CONVERGED" in capsys.readouterr().err, owner
        assert [name for name, _ in _named(
            "Codex-SIM", said + envelope("F004", "a planted defect"))] == ["Codex-SIM_F004"]
    # With no verdict beside it, the answer does not come back as 1 unstructured finding either.
    alone = (envelope("CC_CONVERGED", declared["R1_CONVERGED"])
             + "Nothing else is new in this round, by every test that I ran on the target.")
    assert runner_core.parse_findings("CC2-SIM", 3, alone) == []
    about = envelope("F007_CONVERGENCE", "The gate reports CONVERGED while a critical finding is open.")
    assert _named("CC2-SIM", about) == [
        ("CC2-SIM_F007_CONVERGENCE", "The gate reports CONVERGED while a critical finding is open.")]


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
