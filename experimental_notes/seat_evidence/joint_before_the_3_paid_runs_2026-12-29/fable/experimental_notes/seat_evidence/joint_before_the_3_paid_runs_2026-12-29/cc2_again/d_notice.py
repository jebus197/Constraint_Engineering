# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e0f3c09fc8193535c13f84dc044dc6026ffd9d10cfae9c81c048b6b41882fadc
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4b10b26c5c5eb033ae55cd11f6d34d6817a71bf643ddbdf0af2d08364903bf0c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D (c): what the Claude program may print, and whether it is taken for a stop by the filter. No program is started."""
import os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4]))
from bench.experiment_11_orchestrator import notice_of_a_filter as n
STOP = 'API Error: 400 {"type":"error","error":{"type":"invalid_request_error","message":"Output blocked by content_filter"}}'
AUP = "API Error: Claude Code is unable to respond to this request, which appears to violate our Usage Policy (https://www.anthropic.com/legal/aup)."
REVIEW = "FINDING_ID: F001\nSEVERITY: 0.7\nDESCRIPTION: ZZ-01 is wrong, 3 times 4.5 is 13.5."
for title, code, said, err, want in (
    ("the notice alone, ends with 1", 1, STOP, "", True), ("the notice alone, ends with 0", 0, AUP, "", True),
    ("half an answer, then the notice, ends with 1", 1, REVIEW + "\n" + AUP, "", True),
    ("half an answer, then the notice, ends with 0", 0, REVIEW + "\n\n" + AUP, "", True),
    ("a review that quotes the word", 0, REVIEW + "\nThe service said content_filter there.", "", False),
    ("a review whose last line quotes it", 0, REVIEW + "\n`finish_reason: content_filter`", "", False),
    ("a review with a line that begins so, and more behind it", 0, "In the log stands\nAPI Error: content_filter\n\n" + REVIEW, "", False),
    ("a review that ends with such a line quoted", 0, REVIEW + "\nThe log ends with this line:\nAPI Error: content_filter", "", False),
    ("a used-up subscription", 1, "You've hit your limit - resets 3am", "", False),
    ("another failure, the review quotes the word, ends with 1", 1, REVIEW + "\nit names content_filter", "network down", False),
    ("the notice on the error channel, ends with 1", 1, "", AUP, True),
    ("an API error that is none of the filter's", 1, "API Error: 529 Overloaded", "", False)):
    got = bool(n(code, said, err)); print("ok   " if got == want else "WRONG", title, "->", "a stop" if got else "no stop")
