"""The fix PARSER must accept what the fix EMITTER produces.

THE DEFECT THIS PINS, found 2026-08-17 by trying to apply archived fixes rather
than by reading either side.

`runner_core.parse_findings` emits a repair as:

    <<<< SEARCH <path>
    <old code>
    ==== REPLACE
    <new code>
    >>>>

`endocrine._apply_fix_to_source` required, to parse one:

    * a separator line equal to EXACTLY `====`, with nothing after it
    * the word REPLACE on the CLOSING `>>>>` line
    * the word SEARCH on the OPENING `<<<<` line

Every one of those is false for the emitted form: REPLACE sits on the separator,
the closer is bare, and the emitter also produces `<<<< OLD` when there is no
file hint. The two halves of the same system disagreed three ways, so
`_apply_fix_to_source` could not apply a single fix the runner had ever written.

MEASURED: 0 of 153 archived fixes applied before, 129 of 153 after. The whole
counterfactual-repair adjudication was blocked on it and decided zero pairs.

WHY NO TEST CAUGHT IT. 3540 tests were green. Both halves were unit-tested
against their own idea of the format, and nothing tested them against EACH OTHER.
That is the gap this file exists to close: it asserts the CONTRACT between a
producer and a consumer, not the behaviour of either alone.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
import time

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

from bench.endocrine import _apply_fix_to_source  # noqa: E402
from bench.field_envelope import FIELD_BEGIN_PREFIX, FIELD_END_TOKEN  # noqa: E402
from bench.runner_core import (  # noqa: E402
    _repair_beside_the_marks, parse_findings, repair_sent_for)

SRC = "def f():\n    return 1\n"


def _emitted(file_hint: str, old: str, new: str) -> str:
    """Byte-for-byte what runner_core.py emits; the 1st test below compares it."""
    return f"{f'<<<< SEARCH {file_hint}'.rstrip()}\n{old}\n==== REPLACE\n{new}\n>>>>"


def _written(old: str, new: str, where: str = "SEARCH m.py") -> str:
    """1 block as the directive asks a reviewer to write it."""
    return f"<<<< {where}\n{old}\n====\n{new}\n>>>> REPLACE\n"


def _reply(repair: str) -> str:
    return (f"FINDING_ID: F1\nSEVERITY: 0.5\nDESCRIPTION: 1 name is wrong\n"
            f"PROPOSED_FIX:\n{repair}")


def _stored(repair: str) -> str:
    """The repair of the 1 finding of a reply, as the runner stores it."""
    [finding] = parse_findings("S", 0, _reply(repair))
    return finding.proposed_fix


class TestTheEmitterAndParserAgree:

    @pytest.mark.parametrize("hint, opener", [("m.py", "SEARCH m.py"), ("", "")])
    def test_the_emitted_form_is_still_what_the_runner_writes(self, hint, opener):
        """Precondition. If runner_core stops emitting this shape, the rest of
        this file is testing a format nobody produces."""
        assert _stored(_written("old = 1", "new = 1", opener)) == _emitted(
            hint, "old = 1", "new = 1")

    @pytest.mark.parametrize("hint", ["bench/x.py", ""])
    def test_a_runner_emitted_fix_applies(self, hint):
        out = _apply_fix_to_source(SRC, _emitted(hint, "def f():\n    return 1", "def f():\n    return 2"))
        assert out is not None, "the parser rejected the emitter's own output"
        assert "return 2" in out

    def test_the_legacy_form_still_applies(self):
        """The shape the parser originally expected. Accepting the emitter's form
        must not cost us the older one — some archived fixes use it."""
        legacy = "<<<< SEARCH x\ndef f():\n    return 1\n====\ndef f():\n    return 2\n>>>> REPLACE"
        out = _apply_fix_to_source(SRC, legacy)
        assert out is not None and "return 2" in out

    def test_a_malformed_block_is_still_refused(self):
        """Widening the parser must not make it credulous. No separator means no
        replacement text, so there is nothing to apply."""
        assert _apply_fix_to_source(SRC, "<<<< SEARCH x\ndef f():\n    return 1\n>>>>") is None

    def test_search_text_absent_from_the_source_does_not_apply(self):
        out = _apply_fix_to_source(SRC, _emitted("x.py", "def g():\n    return 9", "def g():\n    return 8"))
        assert out is None or out == SRC


class TestTheWholeRepairIsKept:
    """`pf:e6d2c7da85dd`: of a repair in several blocks the 1st was stored, and no
    line said so. The orchestrator of the bounded run found it."""

    SOURCE = "a = 1\nb = 2\nc = 3\n"
    A, B, C = (_written(f"{n} = {v}", f"{n} = {v}0") for n, v in (("a", 1), ("b", 2), ("c", 3)))

    @pytest.mark.parametrize("between", [
        "", "\n\n", "and the name that depends on it:\n", "```\n\n```python\n",
        "```\n\n(2 of 3) the 2nd place\n\n```\n",
        "```\n\nand the 2nd place:\n\n```python\n"])     # the fence's own word is no line of text
    def test_every_place_of_a_repair_is_stored_and_applied(self, between, capsys):
        stored = _stored(self.A + between + self.B + between + self.C)
        assert _apply_fix_to_source(self.SOURCE, stored) == "a = 10\nb = 20\nc = 30\n"
        assert "blocks written" not in "".join(capsys.readouterr())

    @pytest.mark.parametrize("between", [
        "ALTERNATIVE:\n", "**FALSIFICATION:** without it this would go through:\n",
        "### the next matter\n", "CORRECTED_COPY C0004\n",
        "It also fails elsewhere.\nThis is what stands there now:\n"])
    def test_what_stands_behind_something_else_is_not_part_of_it(self, between, capsys):
        assert _stored(self.A + between + self.B) == _emitted("m.py", "a = 1", "a = 10")
        assert ("repair of F1 [S]: 2 blocks written, the first 1 kept"
                in "".join(capsys.readouterr()))

    @pytest.mark.parametrize("opener", ["SEARCH", "OLD", "", "SEARCH m.py"])
    def test_a_repair_that_names_no_file_applies_as_written(self, opener):
        """Reviewer `cc2`, 2026-12-26. Of a block without a file the label, or the 1st old
        line, was taken for the file, or it was stored in a form that no step of a run reads: of
        2,971 archived repairs that name no file 2,859 did not work as they were stored
        (experimental_notes/evidence/the_10_repairs_2026-12-26/repairs_read_again.py)."""
        from bench.reference_runner_v3 import apply_fix_blocks, parse_search_replace_blocks
        a, b = (_written(f"{n} = {v}", f"{n} = {v}0", opener) for n, v in (("a", 1), ("b", 2)))
        for reply, want in ((a, "a = 10\nb = 2\nc = 3\n"), (a + "\n" + b, "a = 10\nb = 20\nc = 3\n")):
            stored = _stored(reply)
            got, _, why = apply_fix_blocks(self.SOURCE, parse_search_replace_blocks(stored), "m.py")
            assert got == want, (opener, stored, why)

    def test_a_2nd_version_of_the_same_lines_is_not_applied_on_top(self):
        """The steps that apply a repair take all of it or nothing."""
        other = _written("a = 1", "a = 11")
        assert _stored(self.A + other) == _emitted("m.py", "a = 1", "a = 10")

    @pytest.mark.parametrize("depth", ["", "    "])     # it may stand deeper in the reply
    def test_a_block_that_only_deletes_is_kept_and_does_not_swallow_the_next(self, depth):
        deletes = f"<<<< SEARCH m.py\n{depth}a = 1\n====\n>>>> REPLACE\n"
        for behind, after in (("", "\nb = 2\nc = 3\n"), (self.B, "\nb = 20\nc = 3\n"),
                              ("ALTERNATIVE:\n" + self.B, "\nb = 2\nc = 3\n")):
            assert _apply_fix_to_source(self.SOURCE, _stored(deletes + behind)) == after, behind


class TestTheCodeOfARepairIsLeftAsItIsWritten:
    """2026-12-27: `**` and fence lines are marks of the reply's own words, and they were taken
    out of the code of its repairs too. The gate refused 119 archived repairs of reviewed texts
    because their old text is not in the file; in 118 the reader had changed it
    (experimental_notes/evidence/the_10_repairs_2026-12-26/what_the_reader_lost.py)."""

    @pytest.mark.parametrize("old, new", [
        ("x = f(**kw)", "x = f(1, **kw)"), ("y = 1", "y = (a * b) ** 0.5"),
        ("**Safe:** the shaft holds.", "**Not safe:** the shaft bends."),
        ("**WARNING:** the shaft holds.", "**WARNING:** the shaft bends."),
        ("Run it:\n\n```bash\npytest\n```", "Run it:\n\n```bash\npytest -q\n```\n\nThen stop.")])
    @pytest.mark.parametrize("reply", [
        "FINDING_ID: F1\nSEVERITY: 0.5\nDESCRIPTION: it is wrong\nPROPOSED_FIX:\n{}",
        "**FINDING_ID:** F1\n**SEVERITY:** 0.5\n**FIND:** it is **wrong**\n**FOLLOW:** no\n**FIX:**\n{}",
        "**FINDING_ID:** F1\n**SEVERITY:** 0.5\n**DESCRIPTION:** it is wrong\n**PROPOSED_FIX:** {}",
        "```text\nFINDING_ID: F1\nSEVERITY: 0.5\nDESCRIPTION: it is wrong\nPROPOSED_FIX:\n{}```\n"])
    def test_stars_and_listings_fit_the_file(self, reply, old, new):
        [finding] = parse_findings("S", 0, reply.format(_written(old, new)))
        assert (finding.severity, finding.description) == (0.5, "it is wrong")
        assert _apply_fix_to_source(f"1st\n{old}\nlast\n", finding.proposed_fix) == f"1st\n{new}\nlast\n"

    @pytest.mark.parametrize("old, new", [
        ("    a = 1", "        a = 10"), ("        a = 1", "    a = 10"),
        ("    a = 1\n    b = 2", "    if a:\n        b = 20")])
    def test_its_first_line_keeps_its_depth(self, old, new):
        """The blanks before the 1st line were taken off the old and the new text each by itself."""
        assert _apply_fix_to_source(f"if x:\n{old}\nlast\n", _stored(_written(old, new))) == (
            f"if x:\n{new}\nlast\n")

    @pytest.mark.parametrize("reply", [
        "FINDING_ID: F1\nSEVERITY: 0.5\nFIND: {0}\nFOLLOW: no\nFIX: {1}\nVERIFIED: TRUE",
        "**FINDING_ID:** F1\n**SEVERITY:** 0.5\n**DESCRIPTION:** {0}\n**PROPOSED_FIX:** {1}\n**VERIFIED:** TRUE",
        '[{{"FINDING_ID": "F1", "SEVERITY": 0.5, "FIND": "{0}", "FIX": "{1}"}}]',
        '[{{"FINDING_ID": "F1", "SEVERITY": 0.5,\n"DESCRIPTION": "{0}",\n"PROPOSED_FIX": "{1}",\n"VERIFIED": TRUE}}]'])
    def test_words_lose_their_bold_marks_and_keep_their_formulas(self, reply):
        """The 2 stars of a power went with the bold marks: `z**2/(4*n**2)` was stored as `z2/(4*n2)`
        in 144 archived findings, 82 of them since May (`what_the_reader_lost.py`)."""
        formulas = "`f(**kw)`, z**2/(4*n**2), (a * b) ** 0.5, 2**k, 10**-n and e**(x)"
        [finding] = parse_findings("S", 0, reply.format(
            f"**Wrong:** {formulas} are **not** kept, **(no)** r", f"keep {formulas}"))
        assert (finding.severity, finding.description, finding.proposed_fix) == (
            0.5, f"Wrong: {formulas} are not kept, (no) r", f"keep {formulas}")

    def test_a_test_keeps_the_marks_of_the_text_that_it_feeds_in(self):
        code = "reply = '''\n**SEVERITY:** 0.9\n**FIX:** x\n'''\nassert read(reply) == [0.9], 'FALSIFIED'"
        [finding] = parse_findings("S", 0, (
            f"FINDING_ID: F1\nSEVERITY: 0.5\nFIND: x\nFALSIFIER:\n```python\n{code}\n```\n"))
        assert (finding.severity, finding.falsifier_code.strip()) == (0.5, code)

    @pytest.mark.parametrize("marks", [80, 800])
    def test_a_long_row_of_marks_does_not_cost_seconds(self, marks):
        """Seat `fable`, 2026-12-27: a block was looked for at each `<` of a row that no `>>>>`
        closes, and this reply took 24 seconds of the processor. Rows of 800 still cost more than
        the limit until 2026-12-28: each length of a row was tried too. Processor time and not
        the clock, so that a busy machine does not fail it."""
        reply = (("<" * marks + "\n" + "word " * 2000 + "\n") * 12
                 + _reply(_written("x = f(**kw)", "x = f(1, **kw)")))
        began = time.process_time()
        [finding] = parse_findings("S", 0, reply)
        assert time.process_time() - began < 8
        assert _apply_fix_to_source("x = f(**kw)\n", finding.proposed_fix) == "x = f(1, **kw)\n"

    def test_a_fence_round_each_part_is_not_the_files(self):
        assert _stored(_written("```python\na = 1\n```", "```python\na = 10\n```")) == _emitted(
            "m.py", "a = 1", "a = 10")

    @pytest.mark.parametrize("label", ["FIX: ", "**PROPOSED_FIX:** ", "- FIX (m.py): "])
    def test_a_repair_may_begin_on_the_line_of_its_label(self, label):
        a, b = _written("a = 1", "a = 2 ** 4"), _written("b = 2", "b = 20")
        [finding] = parse_findings("S", 0, f"FINDING_ID: F1\nSEVERITY: 0.5\nFIND: x\n{label}{a}{b}")
        assert finding.proposed_fix == "\n".join(
            (_emitted("m.py", "a = 1", "a = 2 ** 4"), _emitted("m.py", "b = 2", "b = 20")))

    def test_a_block_that_breaks_off_does_not_swallow_the_next_finding(self):
        reply = ("**FINDING_ID:** F4\n**SEVERITY:** 0.4\n**PROPOSED_FIX:**\n<<<< SEARCH m.py\nx = f(**kw)\n"
                 f"### **Finding 5: a title**\nSEVERITY: 0.5\nPROPOSED_FIX:\n{_written('b = 2', 'b = 20')}\n")
        assert [(f.finding_id, f.severity, f.proposed_fix) for f in parse_findings("S", 0, reply)] == [
            ("S_F4", 0.4, ""), ("S_F005", 0.5, _emitted("m.py", "b = 2", "b = 20"))]


class TestAReplyWrittenAsJson:
    """2026-12-27: 1 bracket without its partner, a word for a number, `TRUE`, or a reply that
    breaks off lost every finding of the reply: none was read from 60 of 409 archived replies.
    The repair under FIX, the word that is asked for, and the test were never read
    (experimental_notes/evidence/the_10_repairs_2026-12-26/what_the_reader_lost.py)."""

    A, B = (_written(f"{n} = {v}", f"{n} = {v}0") for n, v in (("a", 1), ("b", 2)))
    TEST = "assert f(**kw) == 1, 'FALSIFIED: 1 is due'"
    FORMS = {
        "a list": lambda rows: json.dumps(rows, indent=2),
        "on 1 line": json.dumps,
        "between words": lambda rows: f"I ran it.\n```json\n{json.dumps(rows, indent=2)}\n```\nDone.",
        "by name": lambda rows: json.dumps({row["FINDING_ID"]: row for row in rows}),
        "by name alone": lambda rows: json.dumps(
            {row["FINDING_ID"]: {k: v for k, v in row.items() if k != "FINDING_ID"} for row in rows}),
        "under a key": lambda rows: json.dumps({"summary": {"n": 2}, "findings": rows}, indent=2),
        "1 after the other": lambda rows: "\n".join(json.dumps(row, indent=2) for row in rows),
        "in small letters": lambda rows: json.dumps(
            [{key.lower(): row[key] for key in sorted(row)} for row in rows]),
        "messages first": lambda rows: json.dumps([{"to": "CC2", "words": "[0, 1)"}]) + json.dumps(rows),
        "TRUE": lambda rows: json.dumps(rows, indent=2).replace('"TRUE"', "TRUE"),
        "a comma too many": lambda rows: json.dumps(rows, indent=2).replace("\n]", ",\n]"),
        "a row that is damaged": lambda rows: json.dumps([*rows, {"FIND": "x"}], indent=2).replace('"x"', '"x'),
        "real line ends in a string": lambda rows: json.dumps(rows, indent=2).replace("\\n", "\n"),
        # From here on what the 2 seats of the closing round found, 2026-12-27.
        "2 lists under 2 headings": lambda rows: "".join(
            f"## {title}\n```json\n{json.dumps(part, indent=2)}\n```\n"
            for title, part in (("Critical", rows[:1]), ("Other", rows[1:]))),
        "2 lists under 2 keys": lambda rows: json.dumps({"critical": rows[:1], "other": rows[1:]}, indent=2),
        "a list of verdicts first": lambda rows: json.dumps({"verdicts": [
            {"action": "CONFIRM", "canonical_id": "C0001", "evidence": "seen"},
            {"action": "MERGE", "canonical_id": "C0001", "finding_id": "F001", "evidence": "as F001"}], "findings": rows}),
        "TRUE, small letters": lambda rows: json.dumps(
            [{key.lower(): value for key, value in row.items()} for row in rows]).replace('"TRUE"', "TRUE"),
        "TRUE, on 1 line": lambda rows: json.dumps(rows).replace('"TRUE"', "TRUE"),
        "TRUE, by name": lambda rows: json.dumps(
            {row["FINDING_ID"]: row for row in rows}, indent=2).replace('"TRUE"', "TRUE"),
        "TRUE, real line ends": lambda rows: json.dumps(rows, indent=2).replace(
            '"TRUE"', "TRUE").replace("\\n", "\n"),
        "TRUE, a title behind the name": lambda rows: json.dumps(
            [{"FINDING_ID": "", "TITLE": "t", **row} for row in rows], indent=2).replace('"TRUE"', "TRUE"),
        "an escape that JSON does not know": lambda rows: json.dumps(rows, indent=2).replace(
            '"FIX": "', '"FIX": "\\d is 0 here:\\n'),
    }

    @classmethod
    def _row(cls, name, **other):
        return {"FINDING_ID": name, "SEVERITY": 0.8, "FLAW_CLASS": 3, "ABSTRACTION_INDEX": 0.4,
                "FIND": f"{name} is wrong", "FOLLOW": "p is in [0, 1) here", "FIX": cls.A + cls.B,
                "VERIFIED": "TRUE", **other,
                "FALSIFICATION": f"FALSIFIER:\n```python\n{cls.TEST}\n```\nATTEMPT: I looked."}

    @classmethod
    def _whole(cls, name):
        return [f"S_{name}", 0.8, 3, 0.4, f"{name} is wrong", cls.TEST, "\n".join(
            (_emitted("m.py", "a = 1", "a = 10"), _emitted("m.py", "b = 2", "b = 20")))]

    @staticmethod
    def _read(reply):
        return [[f.finding_id, f.severity, f.flaw_class, f.abstraction_index, f.description,
                 f.falsifier_code.strip(), f.proposed_fix]
                for f in parse_findings("S", 0, reply)]

    @pytest.mark.parametrize("form", FORMS)
    def test_each_finding_keeps_its_repair_and_its_test(self, form):
        reply = self.FORMS[form]([self._row("F001"), self._row("F002")])
        assert self._read(reply) == [self._whole("F001"), self._whole("F002")]

    @pytest.mark.parametrize("key, value, place, kept", [
        ("SEVERITY", "high", 1, 0.75), ("SEVERITY", "0.9.", 1, 0.9), ("SEVERITY", None, 1, 0.5),
        ("SEVERITY", 0, 1, 0.0), ("FLAW_CLASS", "logic", 2, 1), ("ABSTRACTION_INDEX", "", 3, 0.5),
        ("FLAW_CLASS", "correctness", 2, 5), ("FLAW_CLASS", 4.0, 2, 4), ("FLAW_CLASS", "6 (edge case)", 2, 6)])
    def test_an_odd_value_costs_no_more_than_its_own_field(self, key, value, place, kept):
        first = self._whole("F001")
        first[place] = kept
        assert self._read(json.dumps([self._row("F001", **{key: value}), self._row("F002")])) == [
            first, self._whole("F002")]

    def test_a_reply_that_breaks_off_keeps_what_came_through(self):
        reply = json.dumps([self._row("F001"), self._row("F002")], indent=2)
        first, second = self._read(reply[:reply.rindex("b = 20")])
        assert first == self._whole("F001")
        assert second == [*self._whole("F002")[:5], "", _emitted("m.py", "a = 1", "a = 10")]
        assert self._read(reply[:reply.rindex('"FLAW_CLASS"')]) == [self._whole("F001")]

    def test_a_later_list_adds_only_what_it_states_anew(self):
        """Seat `fable`, 2026-12-27. A later list is read now, but a list inside a finding, 1
        without names or without words and a finding that is told of again add none."""
        log = {"SEVERITY": 0.9, "FIND": "a line of the log"}
        inside = self._row("F001", EVIDENCE=[{"FINDING_ID": "F009", **log}])
        reply = "\n".join((
            json.dumps([inside, self._row("F002")], indent=2), json.dumps([log] * 3),
            'I fed it `[{"FINDING_ID": "F1", "SEVERITY": 0.9}]`, and then again:',
            json.dumps([self._row("F001"), self._row("F003")])))
        assert self._read(reply) == [self._whole("F001"), self._whole("F002"), self._whole("F003")]

    def test_the_way_of_writing_that_begins_first_is_the_reviewers_own(self):
        """Seat `cc2`, 2026-12-27: of 1 finding in lines and 1 quoted as JSON the quoted 1 was filed."""
        lines = "**FINDING_ID:** F001\n**SEVERITY:** 0.8\n**FIND:** it takes `{}` for a finding\n"
        row = json.dumps([{"FINDING_ID": "F002", "SEVERITY": 0.2, "FIND": "x is wrong"}])
        for reply, kept in ((lines.format(row), ("S_F001", 0.8)), (row + "\n" + lines, ("S_F002", 0.2)),
                            (f'I read "FINDING_ID: F009" again.\n{row}\n{lines}', ("S_F002", 0.2))):
            assert [(f.finding_id, f.severity) for f in parse_findings("S", 0, reply)] == [kept]

    @pytest.mark.parametrize("end", ["\n  }\n]", " }]", "}", ",\n}\n"])
    def test_the_brackets_that_close_a_damaged_row_are_none_of_its_words(self, end):
        reply = '[{"FINDING_ID": "F001", "VERIFIED": TRUE, "SEVERITY": 0.8,\n "FIND": "in [1, 2]"' + end
        assert [read[4] for read in self._read(reply)] == ["in [1, 2]"]

    @pytest.mark.parametrize("code", ["`rows.append({})`", "`read([{}])`", "```python\nrow = {}\n```"])
    def test_code_that_builds_a_row_is_no_finding(self, code):
        """Seat `cc2`, 2026-12-27: a reply that declares no finding and quotes such code was taken
        for JSON that Python cannot read, and F001 was filed at 0.9."""
        row = '{"finding_id": "F001", "severity": 0.9, "description": d}'
        assert self._read(f"No new findings. C0004 is fixed: {code.format(row)} now runs once.\n") == []

    @pytest.mark.parametrize("indent", [2, None])
    @pytest.mark.parametrize("words, new", [
        ('it prints "x" and stops', 'return {"status": "ok", "severity": n}'),
        ('the 5" disk fails', "return 1"), ('it says "x" and 5" more', "return 1")])
    def test_a_quotation_mark_that_is_not_escaped_ends_no_value(self, words, new, indent):
        """Seat `fable`, 2026-12-27: `"FIND": "it prints "x" and stops"` was stored as `it prints `,
        a dict in a repair was taken apart, 1 key on a line, and in a reply on 1 line a mark
        without its partner took the repair into the words."""
        row = {**self._row("F001"), "FIND": words, "FIX": _written('return {"status": "ok"}', new)}
        [read] = self._read(json.dumps([row], indent=indent).replace('\\"', '"'))
        assert (read[1], read[4], read[6]) == (0.8, words, _emitted("m.py", 'return {"status": "ok"}', new))

    def test_the_brackets_inside_a_damaged_value_are_its_own(self):
        """The old text begins with a line of nothing but brackets, and the line ends are real."""
        reply = ('[{"FINDING_ID": "F001", "VERIFIED": TRUE, "SEVERITY": 0.8, "FIND": "x",\n'
                 f' "FIX": "{_written("}", "})")}"\n}}]')
        assert [read[6] for read in self._read(reply)] == [_emitted("m.py", "}", "})")]

    @pytest.mark.parametrize("form", ["a list", "TRUE"])
    def test_a_verdict_and_a_companion_are_no_findings(self, form, capsys):
        """A verdict row had been filed as a finding without words, under the name F001."""
        rows = [{"VERDICT": "CONFIRM C0001", "EVIDENCE": "I ran it."}, self._row("F001"),
                self._row("F001_FOLLOW"), self._row("F001-FOLLOW"), self._row("F002")]
        assert self._read(self.FORMS[form](rows)) == [self._whole("F001"), self._whole("F002")]
        assert form == "TRUE" or "a verdict written as JSON" in "".join(capsys.readouterr())


class TestARepairForAnotherFindingIsNotTakenForItsOwn:
    """`pf:b2c47c855efe`: a repair that the harness asks for again comes with the id
    of its finding, and may stand anywhere in the reply, so behind another finding too."""

    FIX = _written("a = 1", "a = 10")

    @pytest.mark.parametrize("label, ids", [
        ("PROPOSED_FIX: C0011", ["C0011"]),
        ("**PROPOSED_FIX:** C0011 and C0016", ["C0011", "C0016"]),
        ("<<<CDSFL_FIELD field=PROPOSED_FIX id=C0011>>>", ["C0011"])])
    def test_it_is_found_under_its_id_and_under_no_other(self, label, ids):
        reply = _reply(f"say what a holds\n\n{label}\n\n{self.FIX}")
        [finding] = parse_findings("S", 0, reply)
        assert finding.proposed_fix == "say what a holds"
        assert {c: repair_sent_for(c, reply) for c in ("C0011", "C0016", "C0001")} == {
            c: _emitted("m.py", "a = 1", "a = 10") if c in ids else ""
            for c in ("C0011", "C0016", "C0001")}

    def test_a_label_with_words_of_its_own_is_the_findings_own(self):
        [finding] = parse_findings("S", 0, _reply("").rstrip() + f" as in C0011, wider\n{self.FIX}")
        assert finding.proposed_fix == _emitted("m.py", "a = 1", "a = 10")

    def test_a_block_further_down_is_not_sent_for_it(self):
        assert repair_sent_for("C0011", "PROPOSED_FIX: C0011\nNone.\n"
                               f"FINDING_ID: F2\nPROPOSED_FIX:\n{self.FIX}") == ""


class TestARepairBesideTheFieldMarks:
    """`pf:104fc2f654a0`: the fields of a finding stood between marks and its repair as plain
    text behind them. 12 archived findings were filed without the repair they had, 2 of them
    in the bounded run, whose orchestrator found it."""

    A, B, C = (_written(f"{n} = {v}", f"{n} = {v}0") for n, v in (("a", 1), ("b", 2), ("c", 3)))

    @staticmethod
    def _marked(name, words, field="DESCRIPTION"):
        return f"{FIELD_BEGIN_PREFIX} field={field} id={name}>>>\n{words}\n{FIELD_END_TOKEN}\n"

    def _repairs(self, *behind):
        names = [f"F{i + 1}" for i in range(len(behind))]
        out = parse_findings("S", 0, "".join(self._marked(n, f"{n} is wrong") + b
                                             for n, b in zip(names, behind)))
        assert [f.finding_id for f in out] == [f"S_{n}" for n in names]
        return [f.proposed_fix for f in out]

    @pytest.mark.parametrize("label", [
        "FIX:", "**FIX.**", "### FIX", "- FIX (m.py):", "PROPOSED_FIX:", "**PROPOSED_FIX:** both"])
    def test_it_is_kept_whole_and_each_finding_has_its_own(self, label):
        first, second = self._repairs(f"\n{label}\n```python\n{self.A}```\nand:\n```python\n{self.B}",
                                      f"\n{label}\n\n{self.C}")
        source = TestTheWholeRepairIsKept.SOURCE
        assert _apply_fix_to_source(source, first) == "a = 10\nb = 20\nc = 3\n"
        assert _apply_fix_to_source(source, second) == "a = 1\nb = 2\nc = 30\n"

    def test_the_1_between_marks_comes_first(self):
        [stored] = self._repairs(self._marked("F1", self.A, "PROPOSED_FIX") + f"FIX:\n{self.B}")
        assert _apply_fix_to_source(TestTheWholeRepairIsKept.SOURCE, stored) == (
            "a = 10\nb = 2\nc = 3\n")

    @pytest.mark.parametrize("behind", [
        "FIX: say what a holds\n", "\nThe text to replace:\n" + A,
        "FIX: none\n\nWhat stands there now:\nand would go through:\n" + A])
    def test_a_block_that_is_not_under_the_label_is_none(self, behind):
        """And the repair of the next finding is not taken for it."""
        assert self._repairs(behind, f"FIX:\n{self.C}") == ["", _emitted("m.py", "c = 3", "c = 30")]

    @pytest.mark.parametrize("turn", [
        "**FINDING_ID:** F2\nSEVERITY: 0.5\nDESCRIPTION: c is wrong\nFIX:\n",
        "### Finding 2: FINDING_ID: F2\nSEVERITY: 0.5\nDESCRIPTION: c is wrong\nFIX:\n",
        "PROPOSED_FIX: C0011\nFIX:\n", "FIX of C0011, to compare:\n",
        "### CHALLENGE C0012 | its repair edits the wrong line\nFIX:\n",
        "C0012: CHALLENGE | its repair edits the wrong line\nFIX:\n"])
    def test_the_repair_of_another_finding_is_not_taken(self, turn):
        """Both reviewers of the joint round, 2026-12-26: behind the last mark the text runs to
        the end of the reply, and the first repair in it was filed with this finding too. More
        may follow: the first turn to another finding ends it, not the last (seat `cc2`)."""
        out = {f.finding_id: f.proposed_fix for f in parse_findings(
            "S", 0, self._marked("F1", "a is wrong") + f"\n{turn}{self.C}\nC0013: CONFIRM | seen\n")}
        assert out.pop("S_F1") == ""
        assert set(out.values()) <= {_emitted("m.py", "c = 3", "c = 30")}

    @pytest.mark.parametrize("own", ["", "\n**FINDING_ID:** F1\n", "\nIt is like C0012.\n"])
    def test_its_own_is_whole_also_where_its_code_names_a_finding(self, own):
        old, new = "a = 1", "class Row:\n    finding_id: str\n    FINDING_ID = 'F002'"
        [stored] = self._repairs(f"{own}FIX:\n{_written(old, new)}\nCHALLENGE C0012 | no\n{self.C}")
        assert stored == _emitted("m.py", old, new)
        new += "\n    \"\"\"\nFINDING_ID: F002\nSEVERITY: 0.5\n    \"\"\""      # as a parser's own text has it
        assert _repair_beside_the_marks(
            "F1", self._marked("F1", "a is wrong") + f"{own}FIX:\n{_written(old, new)}", "S"
        ) == _emitted("m.py", old, new)


class TestAgainstTheRealArchive:
    """A synthetic round-trip can pass while every real fix still fails — that is
    exactly what happened. These assert against fixes models actually wrote."""

    @pytest.mark.parametrize("stem,target", [
        ("exp44_evidence_locationkey_live", "bench/evidence.py"),
        ("exp47_divergence_locationkey_live", "bench/dm/_divergence.py"),
    ])
    def test_most_archived_fixes_apply_to_their_target(self, stem, target):
        import json
        tgt = REPO / target
        dirs = [d for d in (REPO / "bench" / "logs").glob(f"{stem}_*") if d.is_dir()]
        if not dirs or not tgt.is_file():
            pytest.skip(f"{stem} archive or target not present")
        reports = [p for p in dirs[0].glob("*_report.json") if ".errata" not in str(p)]
        if not reports:
            pytest.skip("no report")
        ents = json.loads(reports[0].read_text(encoding="utf-8"))["registry"]["entries"]
        src = tgt.read_text(encoding="utf-8")
        chevron = [e for e in ents.values() if "<<<<" in (e.get("proposed_fix") or "")]
        if not chevron:
            pytest.skip("no chevron fixes in this archive")
        applied = sum(1 for e in chevron
                      if (_apply_fix_to_source(src, e["proposed_fix"]) or src) != src)
        # Before the repair this was ZERO. A high bar is the point: a regression
        # that drops it back to a handful must fail, not merely look smaller.
        assert applied >= 0.6 * len(chevron), (
            f"only {applied}/{len(chevron)} archived fixes apply to {target} — "
            "the emitter/parser contract has regressed")
