# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a361b38799f3d7dfd84d54c1423004355e63d477bd31ad25b5d130f66adb23ba
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A SMALL REPAIR OF THE CELLS' CHECK FOR REPEATS, DELIVERED BESIDE THE EVIDENCE AND NOT APPLIED.

Seat `fable`, `joint_the_6_decisions_2026-12-28`, question D. It is not part of the 6 decisions.

THE FAULT. `nk_cell_v2` (`bench/immune_agents.py:4745`) calls a finding DUPLICATE when its description is
alike in wording to an earlier one (`_finding_similarity` >= 0.50). 2 findings of 1 exam that accuse 2
DIFFERENT claims are alike in wording, because they speak of the same document in the same form, so the
finding that accuses the 2nd claim is called a repeat of the one that accuses the 1st.

THE REPAIR. Where BOTH findings name a claim of the document under review (an id such as CH-07) and they
name NO claim in common, they are not a repeat of each other, however alike the wording. Everywhere else
the present check decides as before: a finding that names no claim is judged exactly as it is today, so
runs on code, where no claim ids exist, do not change.

HOW IT WOULD GO IN (2 lines in `nk_cell_v2`, 1 in each of its 2 loops; not done here):

    -            sim = _finding_similarity(f, pf)
    +            sim = 0.0 if accuse_apart(f, pf) else _finding_similarity(f, pf)

`d2_replay_on_the_archive.py` in this folder plays both checks on the archived exams.
"""
from __future__ import annotations

import re

#: A claim id as the 2 archived exams write it (CH-07, EN-12) and as `bench/score_exam.py::claim_mentions`
#: reads it: 2 capital letters, a hyphen, 2 digits. A longer token such as SHA-256, ISO-9001 or the document
#: name AA-01-REF-01 does not match. UNTESTED on the texts of the exams 50, 51 and 52, which this seat may
#: not open: if their claim ids have another form, this pattern is the 1 line to change.
CLAIM_ID = re.compile(r"(?<![A-Za-z0-9-])[A-Z]{2}-\d{2}(?!-?[0-9A-Za-z])")


def claims_named(finding) -> frozenset:
    """The claim ids a finding names: in its description, else in its proposed fix, else in its test.
    The same order of fields as `bench/score_exam.py::score` uses to decide what a finding accuses."""
    for field in ("description", "proposed_fix", "falsifier_code"):
        ids = frozenset(CLAIM_ID.findall(getattr(finding, field, "") or ""))
        if ids:
            return ids
    return frozenset()


def accuse_apart(f1, f2) -> bool:
    """True only where BOTH findings name a claim and they name no claim in common."""
    a, b = claims_named(f1), claims_named(f2)
    return bool(a) and bool(b) and not (a & b)


def similarity_by_claim(present):
    """The present similarity function, made to answer 0.0 for 2 findings that accuse apart."""
    def similarity(f1, f2) -> float:
        return 0.0 if accuse_apart(f1, f2) else present(f1, f2)
    return similarity
