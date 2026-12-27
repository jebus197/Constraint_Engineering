# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 95b23c5bf292753b9f415944071b21c3a9fa23ef1d482182e0462026463cdcda
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat `fable`, closing round 2026-12-27: the class of a word the reader does not know is the same in every process.
bench/runner_core.py (1 line) and its test in bench/tests/test_deepseek_header_adapter.py. Exact replacements, each text once."""
import pathlib
REPO = pathlib.Path(__file__).resolve().parents[3]
CHANGES = {
"bench/runner_core.py": [(
'''    # Deterministic hash for unknown classes (Gemini recommendation)
    return (abs(hash(key)) % 8) + 1
''',
'''    # Deterministic hash for unknown classes (Gemini recommendation)
    # THE SAME IN EVERY PROCESS (seat `fable`, closing round of 2026-12-27). `hash()` of a
    # string is another number in each process, so a run that was resumed, played again or
    # read again filed the same word under another class, and the class is what the risk and
    # the memory are kept by: 66 stored findings in 20 archived answers of 13 runs on a 2nd
    # reading of the archive (experimental_notes/seat_evidence/
    # closing_the_10_repairs_2026-12-27/a_the_class_of_an_unknown_word.py).
    return sum(key.encode("utf-8")) % 8 + 1
''')],
"bench/tests/test_deepseek_header_adapter.py": [(
'''from __future__ import annotations

import pytest

from bench.runner_core import parse_findings
''',
'''from __future__ import annotations

import os
import pathlib
import subprocess
import sys

import pytest

from bench.runner_core import parse_findings
'''), (
'''    def test_the_next_heading_ends_a_finding(self):
''',
'''    def test_a_class_in_a_word_the_reader_does_not_know_is_the_same_in_every_process(self):
        """Seat `fable`, 2026-12-27: it was taken from `hash()` of the word, which is another
        number in every process: `security` was class 3, 1, 7 and 2 in 4 of them."""
        repo = pathlib.Path(__file__).resolve().parents[2]
        child = ("import sys; sys.path.insert(0, %r); from bench.runner_core import parse_findings; "
                 "print(parse_findings('S', 0, 'FINDING_ID: F001\\\\nSEVERITY: 0.8\\\\nFLAW_CLASS: security\\\\n"
                 "DESCRIPTION: the key is logged.')[0].flaw_class)" % str(repo))
        read = [subprocess.run([sys.executable, "-c", child], capture_output=True, text=True, check=True,
                               env={**os.environ, "PYTHONHASHSEED": seed}).stdout.strip()
                for seed in ("1", "2")]
        assert read[0] == read[1] and 1 <= int(read[0]) <= 8, read

    def test_the_next_heading_ends_a_finding(self):
''')]}
for rel, pairs in CHANGES.items():
    path = REPO / rel
    src = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert src.count(old) == 1, (rel, src.count(old), old[:60])
        src = src.replace(old, new)
    path.write_text(src, encoding="utf-8")
    print(len(pairs), "replacement(s) written to", rel)
