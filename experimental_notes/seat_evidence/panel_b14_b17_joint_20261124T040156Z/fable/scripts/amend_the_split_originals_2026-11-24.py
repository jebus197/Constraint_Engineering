# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'panel_b14_b17_joint_20261124T040156Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 61638f66f629d8c0e8d57d72f69df6f767f95b6bea283aadf732f6cbbcbe0743
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Write the back-pointer amendment on each original whose ask was split out.

DESTINATION `scripts/`. Written 2026-11-24 by the free panel's joint round for
entry B228, whose FIX part (1) reads: "with an amendment on each original
naming its split so provenance runs both ways". Measured at HEAD before this
script existed: 0 of the 13 split originals named their split, and
`scripts/the_decisions_closed_on_both_nets_2026-11-23.py:survey()` still
reported every one of them closed on both nets -- the headline the splits
landed to clear.

THE AMENDMENT IS APPENDED TO THE ENTRY'S OWN LINE, never inserted as a new
line: `task_list_markers.parse_entries` reads an entry as 1 line and expects
the `<!-- task -->` marker on the line IMMEDIATELY after it, so a new line
between them silently strips the entry's state. The first draft of this script
did exactly that, measured as 13 entries going state=None, and was corrected
before delivery.

WHAT THE AMENDMENT SAYS, AND WHY THOSE WORDS. The census's RESOLVED pattern
recognises "NO RULING IS REQUESTED" and its classify() anchors on the LAST
ask, so an amendment carrying that sentence at the end of the entry clears the
original without widening the detector's vocabulary -- the repair B197's
second amendment already chose. The amendment also cites the split entry AND
its qs ticket, so provenance runs both ways at the entry level. The ticket
layer is NOT touched: the store is append-only and a back-reference row there
is the author's to mint, not a seat's.

B91 IS EXCLUDED DELIBERATELY: B230 was withdrawn before landing because B91's
buried half is the option B94 omits, not a question of its own.
"""
from __future__ import annotations

import pathlib
import re
import sys

SPLITS: dict = {
    "B141": ("B220", "qs:896812d76ad7"),
    "B17":  ("B221", "qs:c27e7b58d102"),
    "B44":  ("B222", "qs:69185d9dcf13"),
    "B57":  ("B223", "qs:33120eeba781"),
    "B182": ("B224", "qs:6e0791a343e4"),
    "B185": ("B225", "qs:e5ba6e13b621"),
    "B194": ("B226", "qs:e8b713161bc8"),
    "B204": ("B227", "qs:a1e8273f8281"),
    "B89":  ("B229", "qs:c79230d3065a"),
    "B96":  ("B231", "qs:b9b7e4079c35"),
    "B125": ("B232", "qs:506873c43683"),
    "B159": ("B233", "qs:9050c9958c85"),
    "B170": ("B235", "qs:c82360f8a0b6"),
}

AMEND = (
    " **AMENDMENT to {orig}, 2026-11-24, FROM THE FREE PANEL'S JOINT ROUND, "
    "completing B228's fix part (1).** THE ASK THIS ENTRY CARRIES WAS SPLIT "
    "OUT AS {split} ON 2026-11-24 AND LIVES THERE, under ticket `{tid}`. "
    "NO RULING IS REQUESTED on this entry: the decision reaches his surfaces "
    "through {split}, which `do_the_two_decision_surfaces_agree_2026-11-01.py:"
    "derived()` returns. This sentence exists so provenance runs both ways and "
    "so `scripts/the_decisions_closed_on_both_nets_2026-11-23.py` reads this "
    "original as resolved HERE while the live ask stays open at {split}."
)

#: The first draft's standalone-line form, removed if found. Kept so a tree
#: carrying the broken shape is repaired rather than refused.
BROKEN = re.compile(r"^\*\*AMENDMENT to B\d+, 2026-11-24, FROM THE FREE "
                    r"PANEL'S JOINT ROUND, completing B228's fix part \(1\)\.\*\*.*$")


def repo_root() -> pathlib.Path:
    for c in [pathlib.Path(__file__).resolve(), *pathlib.Path(__file__).resolve().parents]:
        if (c / "bench").is_dir() and (c / "hooks").is_dir() and (c / "scripts").is_dir():
            return c
    raise SystemExit("cannot locate the repository root by marker")


def main() -> int:
    path = repo_root() / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
    lines = path.read_text(encoding="utf-8").splitlines()
    lines = [ln for ln in lines if not BROKEN.match(ln)]
    written, already = [], []
    for orig, (split, tid) in SPLITS.items():
        amend = AMEND.format(orig=orig, split=split, tid=tid)
        marker = "SPLIT OUT AS " + split + " ON 2026-11-24"
        head = re.compile(r"^\*{1,3}" + re.escape(orig) + r"\. ")
        hits = [i for i, ln in enumerate(lines) if head.match(ln)]
        if not hits:
            raise SystemExit(orig + " has no entry line; refusing")
        i = hits[-1]
        if marker in lines[i]:
            already.append(orig)
            continue
        if i + 1 >= len(lines) or not lines[i + 1].startswith("<!-- task: " + orig):
            raise SystemExit(orig + "'s marker is not on the next line; refusing")
        lines[i] = lines[i] + amend
        written.append(orig)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("written:", len(written), written)
    print("already present:", len(already), already)
    return 0


if __name__ == "__main__":
    sys.exit(main())
