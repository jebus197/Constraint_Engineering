#!/usr/bin/env python3
"""Write the back-pointer amendment on each original whose ask was split out.

DESTINATION `scripts/`. Written 2026-11-24 by the free panel's joint round for
entry B228, whose FIX part (1) reads: "with an amendment on each original
naming its split so provenance runs both ways". Measured at HEAD before this
script existed: 0 of the 13 split originals named their split, and
`scripts/the_decisions_closed_on_both_nets_2026-11-23.py:survey()` still
reported every one of them closed on both nets -- the headline the splits
landed to clear.

★ THE TEXT IS SENTENCE CASE, NOT SHOUTED, AND THAT IS NOT A STYLE CHOICE. The
first delivered version shouted -- `AMENDMENT ... FROM THE FREE PANEL'S JOINT
ROUND ... THE ASK THIS ENTRY CARRIES WAS SPLIT OUT AS ...` -- and because
`derive_still_owed` anchors on the LAST ask, the amendment became the derived
owed sentence for B170. That broke 2 guards at once: the derived line stopped
reading as English, and `the_shouted_word_predicate_spares_identifiers_2026-11-17.py`
found 24 genuine-shouting flags in a corpus where it requires 0. The census
pattern carries `re.I`, verified by execution on 3 casings, so sentence case
still reads as resolved.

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
    " **Amendment to {orig}, 2026-11-24, from the free panel's joint round, "
    "completing B228's fix part (1).** The ask this entry carries was split "
    "out as {split} on 2026-11-24 and lives there, under ticket `{tid}`. "
    "No ruling is requested on this entry: the decision reaches his surfaces "
    "through {split}, which `do_the_two_decision_surfaces_agree_2026-11-01.py:"
    "derived()` returns. This sentence exists so provenance runs both ways and "
    "so `scripts/the_decisions_closed_on_both_nets_2026-11-23.py` reads this "
    "original as resolved here while the live ask stays open at {split}."
)

#: The first draft's standalone-line form, removed if found. Kept so a tree
#: carrying the broken shape is repaired rather than refused.
#: CASE-INSENSITIVE because the template has already been re-cased once; a
#: pattern pinned to 1 casing stops recognising the shape it was written for.
BROKEN = re.compile(r"^\*\*AMENDMENT to B\d+, 2026-11-24, FROM THE FREE "
                    r"PANEL'S JOINT ROUND, completing B228's fix part \(1\)\.\*\*.*$",
                    re.I)


def repo_root() -> pathlib.Path:
    #: ★ THE WORKING DIRECTORY IS TRIED FIRST, AND THAT IS NOT A CONVENIENCE.
    #: A first version resolved only from `__file__`, so a guard that chdir'd
    #: into a temporary tree still edited the LIVE master task list. Measured
    #: 2026-11-24: 286 amendment copies across 13 entries, 22 apiece, every
    #: one written by a test run that believed it was isolated. A producer
    #: that can only ever write the real file cannot be tested, and its guard
    #: becomes a mutator of the thing it guards.
    for start in (pathlib.Path.cwd().resolve(), pathlib.Path(__file__).resolve()):
        for c in [start, *start.parents]:
            if ((c / "bench").is_dir() and (c / "hooks").is_dir()
                    and (c / "scripts").is_dir()
                    and (c / "experimental_notes").is_dir()):
                return c
    raise SystemExit("cannot locate the repository root by marker")


def main() -> int:
    path = repo_root() / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
    #: ★ `newline=""` AND `keepends=True`, found by a free panel seat
    #: 2026-11-24. The first version read with universal newlines and split
    #: WITHOUT keepends, then rejoined with "\n": that silently rewrites every
    #: line ending in the file and appends a trailing newline if the last line
    #: lacked one, on a 2.4 MB artefact, with nothing reporting it. The live
    #: list has 0 CR bytes so no damage occurred, but the mechanism was there.
    with open(path, "r", encoding="utf-8", newline="") as fh:
        lines = fh.read().splitlines(keepends=True)
    lines = [ln for ln in lines if not BROKEN.match(ln)]
    written, already = [], []
    for orig, (split, tid) in SPLITS.items():
        amend = AMEND.format(orig=orig, split=split, tid=tid)
        #: ★ THE PROBE IS THE WRITTEN STRING ITSELF. A first version probed for
        #: a SHOUTED "SPLIT OUT AS ... ON 2026-11-24" while the template had
        #: been de-shouted, so the check could never fire and every run
        #: appended another copy. Deriving it removes the class of defect.
        marker = amend.strip()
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
        #: ★ THE AMENDMENT GOES INSIDE THE LINE, BEFORE ITS TERMINATOR.
        #: With `keepends=True` the line carries its own "\n", so a bare
        #: append would put the amendment AFTER the newline -- creating a new
        #: line and pushing the `<!-- task -->` marker out of the 3-line window
        #: every reader of this file depends on. The guard caught exactly that.
        #: The original terminator is preserved byte for byte, whatever it is.
        body = lines[i].rstrip("\r\n")
        term = lines[i][len(body):]
        lines[i] = body + amend + term
        written.append(orig)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write("".join(lines))
    print("written:", len(written), written)
    print("already present:", len(already), already)
    return 0


if __name__ == "__main__":
    # ★ THE CANONICAL HELP BLOCK, first inside `__main__` so the flag is
    # answered before any work. The `sys.path` insert built from `__file__`
    # precedes the import in the same `try`, which is what makes the call
    # reachable under `python3 -m`.
    try:
        import sys as _sys
        import pathlib as _pl
        _here = str(_pl.Path(__file__).resolve().parent)
        if _here not in _sys.path:
            _sys.path.insert(0, _here)
        from _cli_help import answer_help
    except ImportError:
        pass
    else:
        answer_help(__doc__, __file__)
    sys.exit(main())
