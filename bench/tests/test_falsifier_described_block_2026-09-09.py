"""The falsifier intake must accept a description between the label and the fence.

Written 2026-09-09 while closing the halt cause of the 2026-09-08 Exp 45 run.

MEASURED FIRST, BUILT SECOND. Across 6,727 archived reply files there are 6,363
`FALSIFIER:` labels with a fenced block within 3 lines. The existing pattern
captures 5,282 and misses 1,081 -- a 16.99% miss rate, Wilson [16.09%, 17.93%] --
and 1,066 of those misses carry a DESCRIPTION between the label and the fence,
which is essentially the whole of the loss.

THE FIRST PROPOSED FIX WAS REFUTED BEFORE IT WAS APPLIED. The recommendation on
file was to WIDEN the existing pattern. Measured, a widened single pattern
recovered 4,867 blocks against the current 5,295 -- a net loss of 428. So the
repair is a UNION of two patterns, which cannot lose a block the first already
captures, and the invariant is asserted here rather than assumed.

THE GAP IS CONSTRAINED ON PURPOSE. A looser tolerant pattern recovered 507 extra
blocks of which 4 were the label appearing inside test code -- `assert
"FALSIFIER:" not in minimal` -- a 0.8% false-positive rate, Wilson [0.3%, 2.0%].
A false falsifier is worse than a missing one, because the harness EXECUTES it.
Requiring the gap to open with a letter or bracket and carry no quote or backtick
recovers 492 and excludes all 4.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "bench"))
from runner_core import (extract_falsifiers, parse_findings,  # noqa: E402
                         _FALSIFIER_BLOCK_RE, _FALSIFIER_BLOCK_DESCRIBED_RE)

PLAIN = 'FALSIFIER:\n```python\nassert 1 == 1\n```\n'
DESCRIBED = 'FALSIFIER: a test that reproduces the collision\n```python\nassert 2 == 2\n```\n'
CODE_LOOKALIKE = 'FALSIFIER:" not in minimal\n```python\nassert 3 == 3\n```\n'


def test_the_plain_form_still_works():
    _, ordered = extract_falsifiers(PLAIN)
    assert ordered == ["assert 1 == 1"]


def test_a_described_falsifier_is_now_recovered():
    """The 1,066-case class. Before this change it returned nothing."""
    assert _FALSIFIER_BLOCK_RE.findall(DESCRIBED) == [], (
        "the old pattern must NOT match this, or the test proves nothing")
    _, ordered = extract_falsifiers(DESCRIBED)
    assert ordered == ["assert 2 == 2"], ordered


def test_the_label_inside_code_is_NOT_captured():
    """A false falsifier is worse than a missing one: the harness runs it."""
    assert _FALSIFIER_BLOCK_DESCRIBED_RE.search(CODE_LOOKALIKE) is None, (
        "a gap opening with a quote is a code fragment, not a description")


def test_both_forms_together_keep_document_order():
    both = PLAIN + "\nsome prose\n\n" + DESCRIBED
    _, ordered = extract_falsifiers(both)
    assert ordered == ["assert 1 == 1", "assert 2 == 2"], ordered


def test_the_union_never_loses_what_the_old_pattern_found():
    """The invariant that makes this a union rather than a replacement.

    Asserted rather than assumed, because the replacement approach was measured
    LOSING 428 blocks and this is the property that rules that out."""
    samples = [PLAIN, DESCRIBED, PLAIN + DESCRIBED, CODE_LOOKALIKE,
               "no falsifier here at all", PLAIN * 3]
    for s in samples:
        old = [m.group(1).strip() for m in _FALSIFIER_BLOCK_RE.finditer(s)]
        _, new = extract_falsifiers(s)
        assert len(new) >= len(old), f"union lost a block on {s[:40]!r}"
        for o in old:
            assert o in new, f"union dropped {o!r}"


def test_a_fence_far_below_the_label_is_not_swallowed():
    """The gap must stay on the label's own line; an unrelated fence 5 paragraphs
    later must not be attached to it."""
    far = ("FALSIFIER: see below\n\nsome prose\n\nmore prose\n\nyet more\n\n"
           "```python\nassert 4 == 4\n```\n")
    _, ordered = extract_falsifiers(far)
    assert ordered == [], f"a distant fence must not be captured: {ordered}"


@pytest.mark.parametrize("gap", ["a test", "(given two packets)", "*a check*", "A test"])
def test_description_shaped_gaps_are_accepted(gap):
    text = f"FALSIFIER: {gap}\n```python\nassert 5 == 5\n```\n"
    _, ordered = extract_falsifiers(text)
    assert ordered == ["assert 5 == 5"], f"gap {gap!r} should be accepted"


@pytest.mark.parametrize("gap", ['" not in x', "'q'", "`code`"])
def test_code_shaped_gaps_are_rejected(gap):
    text = f"FALSIFIER:{gap}\n```python\nassert 6 == 6\n```\n"
    assert _FALSIFIER_BLOCK_DESCRIBED_RE.search(text) is None, f"gap {gap!r} should be rejected"


# -- whose test is it? (25 December 2026) --------------------------------------
# The stand-in orchestrator found on its first trial that a reviewer's test often
# went to another finding or to none. A finding judged by another finding's test
# gets a wrong verdict and nothing says so.

FENCE = "```"


def _section(fid, test="", label="FALSIFIER:", tag="python", head="## {0}\n\nFINDING_ID: {0}\n"):
    """1 finding as a reviewer writes it, with its test below its own label."""
    block = f"{label}\n{FENCE}{tag}\n{test}\n{FENCE}\n" if test else ""
    return (head.format(fid) + "SEVERITY: 0.5\nFLAW_CLASS: 1\nABSTRACTION_INDEX: 0.3\n\n"
            f"FIND: the claim of {fid} in `bench/dm/_memory.py:10`.\n\n"
            f"FALSIFICATION: tried to break it.\n\n{block}\nVERIFIED: TRUE\n\n---\n\n")


def _given(reply, seat="CC2-SIM"):
    """finding id -> the test the program hands over for it, by running the real reader."""
    return {f.finding_id.removeprefix(seat + "_"): f.falsifier_code or ""
            for f in parse_findings(seat, 0, reply)}


class TestEveryTestReachesItsOwnFinding:
    def test_a_described_label_does_not_push_the_tests_along(self):
        """The commonest form of the fault: F001 used to get the test of F002."""
        reply = (_section("F001", "assert A1", label="FALSIFIER (executed): the claim dies if A1 holds")
                 + _section("F002", "assert B2") + _section("F003", "assert C3"))
        assert _given(reply) == {"F001": "assert A1", "F002": "assert B2", "F003": "assert C3"}

    def test_a_finding_without_a_test_stays_without_one(self):
        reply = _section("F001") + _section("F002", "assert B2")
        assert _given(reply) == {"F001": "", "F002": "assert B2"}

    @pytest.mark.parametrize("label", [
        "FALSIFIER — what would disprove the FIND: the `clean` value comes back",
        "**FALSIFIER (runnable, \"executed\" twice):**",
        "REPLACEMENT FALSIFIER: it fires if the guard is gone",
    ])
    def test_every_way_of_writing_the_label_is_read(self, label):
        """Without a colon, with quotes, with a word before it."""
        assert _given(_section("F001", "assert A1", label=label)) == {"F001": "assert A1"}

    @pytest.mark.parametrize("block", [
        "{f}python\nFALSIFIER:\nassert A1\n{f}\n",
        "{f}\nFALSIFIER: the claim dies if A1 holds\n{f}\n{f}python\nassert A1\n{f}\n",
        "{f}\nFALSIFIER:\n{f}python\nassert A1\n{f}\n",
    ])
    def test_a_label_inside_its_fence_is_not_part_of_the_test(self, block):
        """Handed over with the label in it, the test is a syntax error."""
        reply = _section("F001").replace("\nVERIFIED", block.format(f=FENCE) + "\nVERIFIED")
        assert _given(reply) == {"F001": "assert A1"}

    def test_a_test_that_names_a_registry_entry_goes_to_no_new_finding(self):
        """The runner hands that block to the entry itself."""
        reply = _section("F001", "assert A1") + _section("F002", "assert ENTRY", label="FALSIFIER: C0066")
        assert _given(reply) == {"F001": "assert A1", "F002": ""}

    def test_a_test_in_an_appendix_reaches_the_finding_its_label_names(self):
        reply = (_section("F001") + _section("F002")
                 + f"## Appendix\n\nFALSIFIER (F001):\n{FENCE}python\nassert A1\n{FENCE}\n")
        assert _given(reply) == {"F001": "assert A1", "F002": ""}

    def test_an_id_further_on_in_the_label_is_no_address(self):
        """F401 is a rule of the linter there, not a finding."""
        reply = _section("F001", "assert A1", label="FALSIFIER: ruff must report F401 and F002")
        assert _given(reply + _section("F002")) == {"F001": "assert A1", "F002": ""}

    @pytest.mark.parametrize("head", [
        "FINDING_ID: {0}\n",
        "```\nFINDING_ID: {0}\n```\n",
        "### DISCOVERY, the {0} of this round\n\nFINDING_ID: {0}\n",
    ])
    def test_every_line_that_opens_a_finding_counts(self, head):
        reply = _section("F001", head=head) + _section("F002", "assert B2", label="FALSIFIER (run):", head=head)
        assert _given(reply) == {"F001": "", "F002": "assert B2"}

    @pytest.mark.parametrize("head", ["**FINDING {0}**\n", "### {0} \u2014 a title\n\n", "**{0}: a title**\n"])
    def test_a_finding_that_its_heading_alone_names_gets_its_test(self, head):
        """2026-12-28: such a finding was read by no reader, and its test went to the one above it
        (experimental_notes/evidence/the_cells_2026-12-28/heads_read_again.py)."""
        reply = _section("F001") + _section("F002", "assert B2", head=head)
        assert _given(reply) == {"F001": "", "F002": "assert B2"}

    @pytest.mark.parametrize("last", ["FINDING_ID id={0}", "FALSIFICATION id={0}_RECAL"])
    def test_a_finding_written_in_field_envelopes_gets_its_test(self, last):
        """The form of the newest runs. An id with an addition is still the same finding."""
        def one(fid, test):
            fields = {"SEVERITY": "0.5", "FLAW_CLASS": "1", "ABSTRACTION_INDEX": "0.3",
                      "DESCRIPTION": f"the claim of {fid} in `bench/dm/_memory.py:10`"}
            return ("".join(f"<<<CDSFL_FIELD field={k} id={fid}>>>{v}<<<CDSFL_FIELD_END>>>\n" for k, v in fields.items())
                    + f"<<<CDSFL_FIELD field={last.format(fid)}>>>{fid}<<<CDSFL_FIELD_END>>>\n\n{test}\n")
        reply = one("F001", "") + one("F002", f"FALSIFIER (run):\n{FENCE}python\nassert B2\n{FENCE}\n")
        assert _given(reply) == {"F001": "", "F002": "assert B2"}

    def test_the_test_of_a_registry_entry_below_a_heading_is_not_the_findings_above(self):
        reply = _section("F001") + (f"## C0014 — runnable falsifier supplied\n\nFALSIFIER:\n"
                                    f"{FENCE}python\nassert ENTRY\n{FENCE}\n")
        assert _given(reply) == {"F001": ""}

    def test_the_test_of_a_registry_entry_in_a_bold_paragraph_is_not_the_findings_above(self):
        """`study_run1b_2026-10-03`, round 2: F013 was judged by the test of C0028, and its own,
        below a label with a description, was dropped."""
        reply = (_section("F001", "assert A1", label="FALSIFIER: what would disprove the FIND")
                 + "## SEVERITY PROOF, given again\n\n**C0022** — an error in the arithmetic, agreed.\n\n"
                 + f"**C0028** — mine, repaired:\n\nFALSIFIER:\n{FENCE}python\nassert ENTRY\n{FENCE}\n")
        assert _given(reply) == {"F001": "assert A1"}
        assert _given(reply.replace("**C0028** — mine, repaired:", "**C0028 — mine, repaired.**")) == {"F001": "assert A1"}

    @pytest.mark.parametrize("line", ["- **C0005 / C0016** — the same scope, another section.",
                                      "C0044 (CONFIRMED) establishes the gate fails."])
    def test_an_entry_that_is_only_mentioned_opens_no_section(self, line):
        """2 archived findings do that above their own test."""
        reply = _section("F001", "assert A1").replace("FALSIFICATION:", f"{line}\n\nFALSIFICATION:")
        assert _given(reply) == {"F001": "assert A1"}

    @pytest.mark.parametrize("below", ["", "**C0003** — I looked again, it stands.\n"],
                             ids=["alone", "an entry below"])
    @pytest.mark.parametrize("label", ["FALSIFIER:", "FALSIFIER for {0}:"])
    def test_tests_that_stand_together_below_the_last_finding_go_to_nobody(self, label, below):
        """Their place says that they follow the last finding, not whose they are. The first of
        them, F001's, was handed to F002 and judged it, also with a registry entry below them."""
        reply = _section("F001") + _section("F002") + "## Runnable falsifiers\n\n" + "".join(
            f"{label.format(fid)}\n{FENCE}python\nassert {fid}\n{FENCE}\n\n" for fid in ("F001", "F002"))
        assert _given(reply + below) == {"F001": "", "F002": ""}

    def test_2_tests_below_the_only_finding_without_one_are_still_its_own(self):
        """Nothing is withheld where every other finding has its test: the place is plain."""
        reply = _section("F001", "assert A1") + _section("F002", "assert SETUP").replace(
            "\nVERIFIED", f"\nFALSIFIER:\n{FENCE}python\nassert REAL\n{FENCE}\n\nVERIFIED")
        assert _given(reply) == {"F001": "assert A1", "F002": "assert SETUP"}

    def test_printed_output_and_excerpts_are_no_tests(self):
        """Such a block raises nothing, so the checker could only read it as REFUTED."""
        assert _given(_section("F001", "rows = load(path)\nprint(rows)", label="FALSIFIER (excerpt):")) == {"F001": ""}
        assert _given(_section("F001", "assert that nothing is left of 3 rows", label="FALSIFIER, output:", tag="")) == {"F001": ""}

    def test_of_2_tests_the_1_below_the_bare_label_goes_first(self):
        reply = _section("F001", "assert SKETCH", label="FALSIFIER: what would disprove it").replace(
            "\nVERIFIED", f"\nFALSIFIER:\n{FENCE}python\nassert REAL\n{FENCE}\n\nVERIFIED")
        assert _given(reply) == {"F001": "assert REAL"}

    def test_1_stray_fence_does_not_turn_the_rest_inside_out(self):
        reply = _section("F001") + f"{FENCE}\n\n" + _section("F002", "assert B2", label="FALSIFIER (run):")
        assert _given(reply)["F002"] == "assert B2"

    @pytest.mark.parametrize("tag, line", [("python", "FINDING_ID: F002"), ("", "# F002 is another claim")])
    def test_an_id_inside_a_block_of_code_opens_no_section(self, tag, line):
        """The block stands above the label, as a quoted passage often does."""
        reply = _section("F001", "assert A1").replace("FALSIFIER:", f"{FENCE}{tag}\n{line}\n{FENCE}\n\nFALSIFIER:")
        assert _given(reply + _section("F002")) == {"F001": "assert A1", "F002": ""}

    def test_a_block_without_a_place_still_goes_by_its_position(self):
        """The older steps stay for the replies that have no sections."""
        reply = ('[{"finding_id": "F001", "description": "the claim", "severity": 0.5, "flaw_class": 1, '
                 '"abstraction_index": 0.3}]\n\n' + PLAIN)
        assert _given(reply) == {"F001": "assert 1 == 1"}

    def test_the_findings_other_marks_survive(self):
        """`corroboration_present` is no declared field, and a bare replace dropped it."""
        reply = _section("F001", "assert A1").replace("FALSIFICATION:", "CORROBORATION: 0.25, 2 ways.\n\nFALSIFICATION:")
        (f,) = parse_findings("CC2-SIM", 0, reply)
        assert f.falsifier_code == "assert A1" and f.corroboration_present is True

    @pytest.fixture
    def report(self):
        """The script that reports the figures of this repair."""
        spec = importlib.util.spec_from_file_location(
            "where_each_test_went", REPO / "scripts/where_each_test_went_2026-12-25.py")
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        return script

    def test_no_block_that_people_judged_goes_to_another_finding(self, report):
        """6 readers said whose test each of 165 archived blocks is, without seeing any answer."""
        counts, here, _ = report.score(old=False)
        if here < 30:
            pytest.skip(f"only {here} of the judged replies are on this machine")
        for kind in ("simulated", "live"):
            right, decided = report.share("since", kind, counts)
            assert not counts["since", kind, "to another finding"] and decided - right < 2, counts

    def test_the_script_counts_a_known_case_rightly(self, report, tmp_path, monkeypatch, capsys):
        """The old way gave the 1 test of this reply to the finding that has none."""
        (tmp_path / "r0.json").write_text(json.dumps(
            {"model_label": "CC2-SIM", "response": _section("F001") + _section("F002", "assert B2")}))
        monkeypatch.setattr(report, "LOGS", tmp_path)
        log = report.reader()._log
        assert report.main([]) == 0
        assert report.reader()._log is log, "7 tests of other files were red: their log was off"
        said = capsys.readouterr().out
        assert "from 0 of 128 replies" in said
        for part in ("replies 1, findings 2, test before 1, test since 1", "for the first time 1",
                     "a test before and none since 1"):
            assert part in said, said
