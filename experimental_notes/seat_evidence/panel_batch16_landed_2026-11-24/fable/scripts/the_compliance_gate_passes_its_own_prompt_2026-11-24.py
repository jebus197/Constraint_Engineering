# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'panel_batch16_landed_2026-11-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 97c8ff9a6746a65378f8e1490ba5cc569c2054088aa251dfe35000cf589a5f08
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The 4-of-6 compliance gate passes its own prompt pasted back. Measured.

Destination: `scripts/`. Panel falsifier, free seat, 2026-11-24.

Imports the REAL `COMPLIANCE_PROMPT` and `STRUCTURED_FIELDS` from
`bench/experiment_11_orchestrator.py` and replays the gate's predicate --
`len([f for f in STRUCTURED_FIELDS if f in reply.upper()]) >= 4`, inline in
`run_preflight` at dispatch sha 582cda1d -- over 5 probes. It then scores the
same probes under a COLON-ANCHORED candidate (`f + ":"`), so the comparison the
decision deferred is a measurement on the record rather than a judgement.

NOTHING HERE CHANGES THE GATE. The decision under review was to record the
permissive predicate and not tighten it before the shakedown; this script is
the record. Adoption of the candidate is a post-shakedown question and would
need the same probes run against REAL seat replies first.
"""
from __future__ import annotations

import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "bench"))

from experiment_11_orchestrator import (  # noqa: E402
    COMPLIANCE_PROMPT, STRUCTURED_FIELDS,
)


def live_gate(reply: str) -> int:
    return len([f for f in STRUCTURED_FIELDS if f in reply.upper()])


def colon_gate(reply: str) -> int:
    return len([f for f in STRUCTURED_FIELDS if f + ":" in reply.upper()])


PROBES = [
    ("the prompt pasted back", COMPLIANCE_PROMPT, False),
    ("bare acknowledgment",
     "Understood. I will respond using VERDICT, EVIDENCE, CONSTRAINT_CLASS, "
     "CONFIDENCE, STRONGEST_OBJECTION and RESPONSE.", False),
    ("blank reply", "", False),
    ("genuine structured reply",
     "VERDICT: SOUND\nEVIDENCE: angle sum theorem, Euclid I.32\n"
     "CONSTRAINT_CLASS: mathematics (HARD)\nCONFIDENCE: 0.99\n"
     "STRONGEST_OBJECTION: non-Euclidean geometry\n"
     "RESPONSE: out of scope, the claim names Euclidean.", True),
    ("partial structured reply, 4 fields",
     "VERDICT: SOUND\nEVIDENCE: I.32\nCONFIDENCE: 0.99\nRESPONSE: holds.", True),
]


def main() -> int:
    print(f"  {'probe':34s} {'live >=4?':10s} {'colon >=4?':10s} genuinely compliant?")
    live_fp = colon_fp = live_fn = colon_fn = 0
    for name, reply, compliant in PROBES:
        lv, cv = live_gate(reply) >= 4, colon_gate(reply) >= 4
        live_fp += lv and not compliant
        colon_fp += cv and not compliant
        live_fn += (not lv) and compliant
        colon_fn += (not cv) and compliant
        print(f"  {name:34s} {str(lv):10s} {str(cv):10s} {compliant}")
    print(f"\n  live gate : {live_fp} false positive(s), {live_fn} false negative(s) on these probes")
    print(f"  candidate : {colon_fp} false positive(s), {colon_fn} false negative(s) on these probes")
    print("  MEASURED, NOT ADOPTED: the candidate dominates on these 5 authored")
    print("  probes, but 0 of them is a real seat reply. Adoption before the")
    print("  shakedown would be tightening an acceptance predicate against")
    print("  probes the gate's own author wrote, which proves authorship, not safety.")
    assert live_gate(COMPLIANCE_PROMPT) == 6, "the prompt no longer names all 6 fields"
    assert colon_fp == 0 and colon_fn == 0 and live_fp == 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
