# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 561daadbb98866a064d671efff97b5948b312373eabc005b7cf59e7e41af983f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat `fable`, closing round 2026-12-27: the tests of my 2 changes of question A, put into the file that covers the
subject, bench/tests/test_fix_application_contract.py. Exact replacements of texts that stand there exactly once."""
import pathlib
REPO = pathlib.Path(__file__).resolve().parents[3]
path = REPO / "bench/tests/test_fix_application_contract.py"
src = path.read_text(encoding="utf-8")
PAIRS = [(
'''import re
import sys

import pytest
''',
'''import re
import sys
import time

import pytest
'''), (
'''        "real line ends in a string": lambda rows: json.dumps(rows, indent=2).replace("\\\\n", "\\n"),
    }
''',
'''        "real line ends in a string": lambda rows: json.dumps(rows, indent=2).replace("\\\\n", "\\n"),
        # Seat `fable`, 2026-12-27: the reading ended with the 1st list that held a finding.
        "2 lists under 2 headings": lambda rows: "".join(
            f"## {title}\\n```json\\n{json.dumps(part, indent=2)}\\n```\\n"
            for title, part in (("Critical", rows[:1]), ("Other", rows[1:]))),
        "2 lists under 2 keys": lambda rows: json.dumps({"critical": rows[:1], "other": rows[1:]}, indent=2),
    }
'''), (
'''    @pytest.mark.parametrize("form", ["a list", "TRUE"])
    def test_a_verdict_and_a_companion_are_no_findings(self, form, capsys):
''',
'''    def test_a_later_list_adds_only_what_it_states_anew(self):
        """Seat `fable`, 2026-12-27. A later list is read now, but a list inside a finding, a
        quotation without words and a finding that is told of again add none."""
        inside = self._row("F001", EVIDENCE=[{"SEVERITY": "high", "FIND": "a line of the log"}])
        reply = (json.dumps([inside, self._row("F002")], indent=2)
                 + '\\nI fed it `[{"FINDING_ID": "F1", "SEVERITY": 0.9}]`, and then again:\\n'
                 + json.dumps([self._row("F001"), self._row("F003")]))
        assert self._read(reply) == [self._whole("F001"), self._whole("F002"), self._whole("F003")]

    @pytest.mark.parametrize("form", ["a list", "TRUE"])
    def test_a_verdict_and_a_companion_are_no_findings(self, form, capsys):
'''), (
'''    def test_a_block_that_breaks_off_does_not_swallow_the_next_finding(self):
''',
'''    def test_a_long_row_of_marks_does_not_cost_seconds(self):
        """Seat `fable`, 2026-12-27: a block was looked for at each `<` of a row that no `>>>>`
        closes, and this reply took 24 seconds of the processor; it takes 0.7 now. Processor
        time and not the clock, so that a busy machine does not fail it."""
        reply = ("<" * 80 + "\\n" + "word " * 2000 + "\\n") * 12 + _reply(_written("x = f(**kw)", "x = f(1, **kw)"))
        began = time.process_time()
        [finding] = parse_findings("S", 0, reply)
        assert time.process_time() - began < 8
        assert _apply_fix_to_source("x = f(**kw)\\n", finding.proposed_fix) == "x = f(1, **kw)\\n"

    def test_a_block_that_breaks_off_does_not_swallow_the_next_finding(self):
''')]
for old, new in PAIRS:
    assert src.count(old) == 1, (src.count(old), old[:70])
    src = src.replace(old, new)
path.write_text(src, encoding="utf-8")
print("4 replacements written to", path.relative_to(REPO))
