# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 53b0ed6f4284afed78eb34f94422b6c3884c6872aada4229b29b4c3728a43a18
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, question D(b): which short answers does the split route's test of substance let through?
Imports the REAL functions; nothing is asked of any model."""
import os, sys, pathlib, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
from experiment_11_orchestrator import verdict_is_substantive, stalled_mid_stream
from decomposed_dispatch import _is_waiting, WAIT_PREFIX, FINAL_PREFIX

def passes(text):
    return (stalled_mid_stream(text) or verdict_is_substantive(text)) is None

print("WAIT_PREFIX asks for:", [l for l in WAIT_PREFIX.splitlines() if "WAIT" in l.upper()][:4])
holding = [
    "WAITING",
    "[WAITING]",
    "**WAITING**",
    "[WAITING] chunk 3/3 received.",
    "WAITING for the next chunk.",
    "[ACK]",
    "[PENDING]",
    "[WORKING] I am still running the falsifier and will report shortly.",
    "Extend C0007 is what I will write once the tool returns.",
    "I am still working.\nMERGE C0011 follows once the tests have finished.",
    "FIND: pending - the falsifier is still running, I will report when it ends.",
    "Execution error",
    "API Error: 529 Overloaded",
    "Credit balance is too low",
    "Prompt is too long",
]
real = [
    "MERGE C0011 <- DeepSeek_F001, DeepSeek_F002\n- both name the same missing flag.",
    "EXTEND: C0007 the second reader has the same fault",
    "EXTEND [C0007]: the second reader has the same fault",
    "- EXTEND C0007: the second reader has the same fault",
    "1. REOPEN C0003 because the repair does not cure it",
    "REOPEN C003 because the repair does not cure it",
    "REOPEN C0003, C0004: the repair does not cure either",
    "MERGE: C0011 <- C0012",
    "`MERGE C0011 <- C0012`",
    "> EXTEND C0007: same fault in the second reader",
]
print("\nHOLDING NOTES AND ERROR TEXTS (should all be REFUSED):")
for t in holding:
    print(f"  {'PASSES' if passes(t) else 'refused'} | waiting_ack={_is_waiting(t)!s:5} | {t!r}")
print("\nREAL VERDICT LINES (should all PASS):")
for t in real:
    print(f"  {'passes' if passes(t) else 'REFUSED'} | {t!r}")
