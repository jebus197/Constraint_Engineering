#!/usr/bin/env python3
"""File a ticket AGAINST a task-list entry without taking that entry's identity.

★ WHY THIS EXISTS, AND IT IS A MECHANISM RATHER THAN A RESOLUTION TO REMEMBER.
`tid_of` makes KIND plus `task_ref` the WHOLE identity when a `task_ref` is
present; the `anchor` is then ignored, because `task_ref` takes precedence.
Verified by execution: `tid_of('pf', 'TEXT ONE', 'B144', 'anchor-one')` and
`tid_of('pf', 'TEXT TWO COMPLETELY DIFFERENT', 'B144', 'anchor-two')` return the
same digest, while the same 2 with no `task_ref` differ.

SO FILING A SECOND FINDING OF THE SAME KIND AGAINST ONE ENTRY SILENTLY
OVERWRITES THE FIRST, and if the first was settled, `close()` lands on the
pre-existing ticket. That happened TWICE on 2026-11-26, in the same batch, and
the second time was AFTER the lesson had been written down -- `pf:d9cc6568cd70`
(the 0.7-cut ticket, which had to stay OPEN) was closed, and `frx:2b152f35fbc5`
(the bare-date ticket, already CLOSED against his own annotation at line 80 of
his response file) was overwritten and re-opened with unrelated content. Both
were recoverable only because the store is append-only.

A note saying "remember to pass task_ref=''" is exactly the kind of unwired
addition `additive-standard` forbids, and this project's own record says so:
*"The failure was never the absence of a rule or a checker; it was never running
the checker."* So the rule is a CALLABLE that cannot be got wrong, and the guard
executes it.

WHAT IT DOES. It files with an ANCHOR identity, never a `task_ref`, then records
the entry code with `_note_alias` so `by_task_ref(entry)` still reaches the
ticket. The entry code belongs in the alias; it must never be the identity,
because several findings against one entry are the normal case.

It REFUSES rather than guessing when the anchor is not unique to the finding,
since a shared anchor would reinstate the same collision one level down.
"""
from __future__ import annotations

import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from bench.ticket_store import TicketStore, tid_of   # noqa: E402

#: ★ THE CANONICAL HELP ANSWER, wired 2026-11-26. Without it `--help` RUNS THE
#: WHOLE MEASUREMENT, which is what `test_help_is_answered_2026-09-11.py` exists
#: to catch: a reader asking what a script does would instead execute it. The
#: helper is the project's own single definition, not argparse re-rolled here.
for _c in (pathlib.Path(__file__).resolve().parent,
           *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c))
        break
from _cli_help import answer_help  # noqa: E402
#: ★ CALLED UNDER THE __main__ GUARD, NOT AT MODULE LEVEL, 2026-11-26.
#: `answer_help` reads `sys.argv` when no argv is passed, so a module-level
#: call raises SystemExit(2) for ANY importer whose argv it does not
#: recognise -- which is every test that execs this file, because pytest
#: argv carries the test paths. Measured by
#: `scripts/the_2026-11-26_batch_figures.py`, which RE-COMPUTES it rather
#: than carrying a typed count: 255 of 279 scripts calling this helper
#: place it inside a def or the __main__ guard, 0.913978, Wilson
#: [0.875198, 0.941514], and 24 of 24 module-level callers are dated
#: 2026-11-25 or 2026-11-26, so module level is the anomaly and not the
#: convention.
#:
#: ★ THIS COMMENT READ '252 of the 278 ... the 25 that did not' AND THE
#: FREE `fable` SEAT CAUGHT IT, noting among other things that 252 + 25
#: does not equal 278. Those were the PRE-repair counts: moving THIS call
#: took module level from 25 to 24, and the producer written in the same
#: batch added a 279th caller. A figure typed into a comment by the very
#: change that invalidates it is `measured-rate-travels-with-its-script`
#: at its most literal, so the producer is named here instead of a number
#: that the next edit will falsify again.


def file_against_entry(store: TicketStore, *, kind: str, entry: str, title: str,
                       verbatim: str, source: str, source_ref: str, anchor: str,
                       subjects=(), severity: str = "", severity_why: str = "",
                       blocks: str = "", blocks_why: str = ""):
    """File `kind` against task-list `entry`, identified by `anchor`.

    Returns `(ticket, how)` exactly as `TicketStore.propose` does.
    """
    if not entry.strip():
        raise ValueError("an entry code is required; use propose() directly "
                         "for a ticket that belongs to no entry")
    if not anchor.strip():
        raise ValueError(
            "an ANCHOR is required and must be unique to this finding. Without "
            "one the identity falls back to the content, so re-filing with "
            "edited wording mints a second ticket for the same defect.")

    #: THE REFUSAL THAT MAKES THIS WORTH HAVING. If this anchor already belongs
    #: to a DIFFERENT ticket of this kind, filing would overwrite it.
    want = tid_of(kind, verbatim, "", anchor)
    existing = store.get(want) if want else None
    if existing is not None and (existing.anchor or "") != anchor:
        raise ValueError(
            f"anchor {anchor!r} already resolves to {existing.kind}:"
            f"{existing.tid[:12]} with anchor {existing.anchor!r}; choose an "
            f"anchor unique to this finding rather than overwriting that one")

    ticket, how = store.propose(
        kind=kind, title=title, verbatim=verbatim, source=source,
        source_ref=source_ref,
        task_ref="",                       # NEVER the identity. This is the rule.
        subjects=subjects, anchor=anchor)
    store._note_alias(ticket, entry, subjects)
    if severity:
        store.set_severity(ticket.tid, severity, severity_why)
    if blocks or blocks_why:
        store.set_blocks(ticket.tid, blocks, blocks_why)
    return ticket, how


def _demo() -> int:
    """Show the collision and the escape, on the real digest function."""
    a = tid_of("pf", "TEXT ONE", "B144", "anchor-one")
    b = tid_of("pf", "TEXT TWO COMPLETELY DIFFERENT", "B144", "anchor-two")
    c = tid_of("pf", "TEXT ONE", "", "anchor-one")
    d = tid_of("pf", "TEXT TWO COMPLETELY DIFFERENT", "", "anchor-two")
    print("WITH a task_ref, 2 unrelated findings share 1 identity:")
    print(f"  {a[:12]} == {b[:12]}  -> {a == b}")
    print("WITHOUT one, the anchors separate them:")
    print(f"  {c[:12]} != {d[:12]}  -> {c != d}")
    print()
    print("So file_against_entry() passes task_ref='' and records the entry")
    print("code through _note_alias, which keeps by_task_ref() working.")
    return 0 if (a == b and c != d) else 1


if __name__ == "__main__":
    answer_help(__doc__, __file__)
    sys.exit(_demo())
