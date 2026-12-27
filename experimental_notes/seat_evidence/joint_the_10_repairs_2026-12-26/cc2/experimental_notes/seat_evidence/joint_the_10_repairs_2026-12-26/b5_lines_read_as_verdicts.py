# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9ae288fb61e1a0fe59b762025b3fa2ed5e140b5b007c597d834346b17abd4d16
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B5(d): lines that are no verdict, and verdicts that go unread, through the 1 reader
`verdict_lines` (bench/field_envelope.py) as it is, and the pre-batch reader rebuilt in /tmp/cc2_old
(`_VERDICT_RE` of RR, copied from since_the_blind_round.diff lines 337-378 into OLD below, used only
as the reference of what was read before). Prints what each reads from each line."""
import os, re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow")
from field_envelope import verdict_lines  # noqa: E402
OLD = re.compile(
    r'^[ \t]*' r'(?:>[ \t]*)?' r'(?:[-*][ \t]+|\d+[.)][ \t]+)?'
    r'(?:(?:VERDICT|FINDING_ID|DESCRIPTION|FIND|PROPOSED_FIX):[ \t]*)?'
    r'(?:\*{1,2}|_{1,2})?' r'(CONFIRM|CHALLENGE|EXTEND|MERGE|REOPEN)' r'(?:\*{1,2}|_{1,2})?'
    r'[ \t]+' r'(?:\*{1,2}|_{1,2})?' r'(C\d{4,})' r'(?:\*{1,2}|_{1,2})?'
    r'(?:[ \t]*(?:\*{1,2}|_{1,2})?[ \t]*[|<:.\-—–←]+[ \t]*(.*))?', re.MULTILINE)
NOT_VERDICTS = [
    "| C0012 | CONTESTED | CHALLENGE by Gemini in round 3 |",
    "| C0012 | CHALLENGE | Gemini, round 3 |",
    "C0043 (CONTESTED): CHALLENGE raised by DeepSeek in round 2 still stands.",
    "- C0043 — CHALLENGE from round 2 was answered by its test; nothing to add.",
    "C0012: CONFIRM was the right call last round, and I have nothing new.",
    "Example: CHALLENGE C0012 | <your evidence>",
    "> CHALLENGE C0012 | the earlier seat's words, quoted",
    "* REOPEN C0031 would need new evidence, and I have none.",
    "### CHALLENGE C0043",
    "1. C0007 - CONFIRM (already CLOSED)",
]
VERDICTS_IN_PROSE = [
    "I CHALLENGE C0012: its test reads the wrong file.",
    "My verdict on C0012 is CHALLENGE: the test reads the wrong file.",
    "**Verdict:** CHALLENGE **C0012** — the test reads the wrong file.",
    "CHALLENGE (C0012): the test reads the wrong file.",
    "CHALLENGE → C0012: the test reads the wrong file.",
]
for title, lines in (("NOT A VERDICT", NOT_VERDICTS), ("A VERDICT", VERDICTS_IN_PROSE)):
    print(f"== {title}")
    for line in lines:
        new = [(k, c) for k, c, _ in verdict_lines(line)]
        old = [(m[1], m[2]) for m in OLD.finditer(line)]
        print(f"  new={new!s:<26} old={old!s:<26} | {line}")
