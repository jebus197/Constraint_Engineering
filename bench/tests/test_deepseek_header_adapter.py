"""Tests for DeepSeek '### Finding N:' header adapter in parse_findings.

Item 1B.3 from Exp 40 execution plan. In Exp 39-0 R5, the parser captured
only 1 of 6 actual findings because DeepSeek emitted '### Finding N: Title'
markdown headers with FIND/FOLLOW/ANALYSE/FIX blocks, but no explicit
FINDING_ID/SEVERITY/FLAW_CLASS markers. The Exp 40 fix preprocesses these
headers into synthetic marker lines that the existing marker parser
(Format 3) can consume.

These tests confirm:
  1. Single '### Finding N: Title' is recognised and produces a finding.
  2. Multiple findings in one response all parse.
  3. Header numbers propagate into FINDING_ID.
  4. Title flows into DESCRIPTION.
  5. Explicit markers still take precedence when present.
  6. Exp 39-0 R5 replay: 6 findings extract from the real DeepSeek output.
  7. What the reviewer states below such a heading, its own name included, is what is filed.
"""

from __future__ import annotations

import os
import pathlib
import subprocess
import sys

import pytest

from bench.runner_core import parse_findings


class TestHeaderAdapter:
    def test_single_finding_header_parses(self):
        resp = """
### Finding 1: Type Safety Violation in Fingerprint Handling

**FIND**
- Issue: The get_effective_context_budget() function assumes fingerprints values are dictionaries.

**FIX**
<<<< SEARCH bench/runner_core.py
    if not fingerprints:
        return ceiling
====
    if not fingerprints:
        return ceiling
    fp = fingerprints.get(mod, {}) if isinstance(mod, dict) else {}
>>>>
"""
        findings = parse_findings(model_id="DeepSeek", round_idx=5, response=resp)
        assert len(findings) >= 1
        # Title should flow into description
        desc = findings[0].description.lower()
        assert "type safety" in desc or "fingerprint" in desc

    def test_multiple_findings_all_parse(self):
        resp = """
### Finding 1: First Issue

FIND: description A
FIX: fix A

### Finding 2: Second Issue

FIND: description B
FIX: fix B

### Finding 3: Third Issue

FIND: description C
FIX: fix C
"""
        findings = parse_findings(model_id="DeepSeek", round_idx=5, response=resp)
        assert len(findings) == 3

    def test_finding_ids_propagate_header_number(self):
        resp = """
### Finding 7: Seventh Issue

FIND: description
"""
        findings = parse_findings(model_id="DeepSeek", round_idx=5, response=resp)
        assert len(findings) == 1
        # finding_id format is '<model_id>_<fid>'; fid should be F007
        assert "F007" in findings[0].finding_id

    def test_title_flows_into_description(self):
        resp = """
### Finding 1: A Very Specific And Memorable Title

FIND: some detail
"""
        findings = parse_findings(model_id="DeepSeek", round_idx=5, response=resp)
        assert len(findings) == 1
        assert "memorable title" in findings[0].description.lower()

    def test_explicit_markers_take_precedence(self):
        """If explicit FINDING_ID/SEVERITY markers present, they override adapter defaults."""
        resp = """
FINDING_ID: EXPLICIT_42
SEVERITY: 0.95
FLAW_CLASS: 3
DESCRIPTION: Explicit finding

PROPOSED_FIX: something
"""
        findings = parse_findings(model_id="DeepSeek", round_idx=5, response=resp)
        assert len(findings) == 1
        assert "EXPLICIT_42" in findings[0].finding_id
        assert findings[0].severity == 0.95
        assert findings[0].flaw_class == 3

    def test_default_severity_is_critical_threshold(self):
        """Default severity 0.7 keeps adapter-parsed findings at CRITICAL level.

        Otherwise they would be silently filtered by the autoimmune gate.
        """
        resp = """
### Finding 1: Something

FIND: detail
"""
        findings = parse_findings(model_id="DeepSeek", round_idx=5, response=resp)
        assert len(findings) == 1
        assert findings[0].severity >= 0.7

    def test_case_insensitive_header(self):
        """'### finding 1:' (lowercase) also matches."""
        resp = """
### finding 1: lowercase header

FIND: detail
"""
        findings = parse_findings(model_id="DeepSeek", round_idx=5, response=resp)
        assert len(findings) >= 1


class TestWhatTheReviewerStatesItself:
    """2026-12-27: the severity below such a heading was passed over for 0.7, and a finding with
    a name of its own was filed twice, the 2nd time at 0.7 with nothing but the title: 6 and 15
    in the archive (experimental_notes/evidence/the_10_repairs_2026-12-26/what_the_reader_lost.py)."""

    FIELDS = ("SEVERITY: 0.9.\nFLAW_CLASS: 3\nABSTRACTION_INDEX: 0.4\nFIND: {n} is wrong\nFIX:\n"
              "<<<< SEARCH m.py\nx = {n}\n====\nx = 0\n>>>> REPLACE\n"
              "FALSIFIER:\n```python\nassert f() != {n}\n```\n\n")

    @pytest.mark.parametrize("head, names", [
        ("### Finding {i}: a title\n\nFINDING_ID: F00{n}\n", (4, 5)),
        ("### Finding {i}: FINDING_ID: F00{n}\n", (4, 5)),
        ("### **Finding {i}: a title**\n**FINDING_ID:** F00{n}\n**", (4, 5)),
        ("### Finding {i}: a title\n\nThis is grave.\n\nFINDING_ID: F00{n}\n", (4, 5)),
        ("### Finding {i}: a title\n", (1, 2)), ("### FINDING {i} : a title\n\n- ", (1, 2))])
    def test_a_finding_is_filed_once_with_all_that_it_states(self, head, names):
        reply = "".join(head.format(i=i, n=n) + self.FIELDS.format(n=n)
                        for i, n in enumerate(names, 1))
        if head.endswith("**"):
            reply = reply.replace("**SEVERITY:", "**SEVERITY:**")
        found = parse_findings("S", 0, reply)
        assert [(f.finding_id, f.severity, f.flaw_class, f.abstraction_index,
                 f.proposed_fix.split("\n")[1], f.falsifier_code.strip()) for f in found] == [
            (f"S_F00{n}", 0.9, 3, 0.4, f"x = {n}", f"assert f() != {n}") for n in names]
        assert [f.description.split("\nFIX:")[0] for f in found] == [
            f"{n} is wrong" if "FINDING_ID" in head else f"a title\n{n} is wrong" for n in names]

    def test_the_next_heading_ends_a_finding(self):
        reply = "".join(f"### Finding {n}: a title\n\nFINDING_ID: F10{n}\nSEVERITY: 0.9\n"
                        f"FIND: {n} is wrong\n\n" for n in (1, 2))
        assert [(f.finding_id, f.description) for f in parse_findings("S", 0, reply)] == [
            ("S_F101", "1 is wrong"), ("S_F102", "2 is wrong")]

    @pytest.mark.parametrize("own", ["FIND: 1 is wrong\n", "\n1 is wrong.\n\n**SEVERITY:** 0.9\n", "\nFIX: 1\n"])
    def test_a_finding_under_its_heading_is_kept_when_a_named_one_follows(self, own):
        """What has words or fields of its own above the name is a finding of its own."""
        reply = f"### Finding 1: a title\n{own}\nFINDING_ID: F102\nSEVERITY: 0.8\nFIND: 2 is wrong\n"
        first, second = parse_findings("S", 0, reply)
        assert first.finding_id == "S_F001" and first.description.startswith("a title")
        assert (second.finding_id, second.description) == ("S_F102", "2 is wrong")

    @pytest.mark.parametrize("line", [
        "**SEVERITY:** 0.85 \u00b7 **FLAW_CLASS:** 5 \u00b7 **ABSTRACTION_INDEX:** 0.35",
        "SEVERITY: 0.85 FLAW_CLASS: 5 ABSTRACTION_INDEX: 0.35",
        "`**SEVERITY:** 0.85`\n`**FLAW_CLASS:** 5`\n`**ABSTRACTION_INDEX:** 0.35`",
        "SEVERITY: `0.85`  \nFLAW_CLASS: `5`  \nABSTRACTION_INDEX: `0.35`",
        "SEVERITY: HIGH (0.85)\nFLAW_CLASS: 5\nABSTRACTION_INDEX: 0.35",
        "SEVERITY: critical \u2013 0.85\nFLAW_CLASS: 5\nABSTRACTION_INDEX: 0.35",
        "SEVERITY: **Medium-High** (0.85)\nFLAW_CLASS: 5\nABSTRACTION_INDEX: 0.35",
        "SEVERITY: 0.85\nFLAW_CLASS: 5 \u2013 edge\u2011case\nABSTRACTION_INDEX: 0.35",
        "SEVERITY: 0.85\nFLAW_CLASS: 5 (logic)\nABSTRACTION_INDEX: 0.35"])
    def test_a_number_that_is_stated_is_kept_whatever_stands_round_it(self, line):
        """2026-12-27: 51 archived findings that state their class got 1 by chance, 43 of them
        since September, and the remaining risk is kept for each class by itself. And 0.5 was
        filed for `HIGH (0.75)`, as it would be for the 16 severities of April in backticks
        (experimental_notes/evidence/the_10_repairs_2026-12-26/what_the_reader_lost.py)."""
        [f] = parse_findings("S", 0, f"**FINDING_ID:** F001\n{line}\nFIND: it is wrong\n")
        assert (f.severity, f.flaw_class, f.abstraction_index) == (0.85, 5, 0.35)

    @pytest.mark.parametrize("new", ["min(1.0, s)", "max(0.0, min(1.0, s))"])
    def test_a_severity_is_not_read_out_of_code(self, new):
        """Seat `cc2`, 2026-12-27: a number behind any word and a bracket was taken for it, and
        a finding that states none got 1.0 or 0.0 from its own repair."""
        [f] = parse_findings("S", 0, "FINDING_ID: F001\nFLAW_CLASS: 2\nDESCRIPTION: a score above 1 is kept\n"
                                     f"PROPOSED_FIX:\n<<<< SEARCH m.py\n    sev = s\n====\n    severity = {new}\n>>>> REPLACE\n")
        assert (f.severity, f.flaw_class) == (0.5, 2)

    def test_a_class_in_an_unknown_word_is_the_same_in_every_process(self):
        """Seat `fable`, 2026-12-27: it came from `hash()` of the word, another number in every
        process: `security` was class 3, 1, 7 and 2 in 4 of them."""
        repo = pathlib.Path(__file__).resolve().parents[2]
        child = ("import sys; sys.path.insert(0, %r); from bench.runner_core import parse_findings; "
                 "print(parse_findings('S', 0, 'FINDING_ID: F001\\nSEVERITY: 0.8\\nFLAW_CLASS: security\\n"
                 "DESCRIPTION: the key is logged.')[0].flaw_class)" % str(repo))
        read = [subprocess.run([sys.executable, "-c", child], capture_output=True, text=True, check=True,
                               env={**os.environ, "PYTHONHASHSEED": seed}).stdout.strip()
                for seed in ("1", "2")]
        assert read[0] == read[1] and 1 <= int(read[0]) <= 8, read


class TestExp390R5Replay:
    """Replay the Exp 39-0 R5 DeepSeek output pattern: 6 findings with H3 headers."""

    def test_6_findings_extract(self):
        resp = """
### Finding 1: Type Safety Violation

**FIND**
- Issue: first

### Finding 2: Interface Break

**FIND**
- Issue: second

### Finding 3: Logic Error

**FIND**
- Issue: third

### Finding 4: Completeness Gap

**FIND**
- Issue: fourth

### Finding 5: Edge Case

**FIND**
- Issue: fifth

### Finding 6: Integration Failure

**FIND**
- Issue: sixth
"""
        findings = parse_findings(model_id="DeepSeek", round_idx=5, response=resp)
        # Previously only 1 of 6 extracted; now should be 6
        assert len(findings) == 6
