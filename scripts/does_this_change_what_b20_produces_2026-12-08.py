#!/usr/bin/env python3
"""Re-triage every ticket declaring blocks=B20 against 1 question.

★ HIS CRITERION, approved 2026-12-08: does this change what the B20 run would
PRODUCE? An item about the gate's own hygiene is not a B20 blocker; it is a
post-B20 item. 32 tickets declared blocks=B20 when he approved this, 28 of them
CRITICAL, and the path to the experiment is as long as that list.

★ THE CLASSIFICATION IS A HAND JUDGEMENT AND IS WRITTEN OUT BY HASH, NOT
INFERRED BY PATTERN. This project measured a text classifier over a living
record as wrong on 3 of 22 items in BOTH directions, so a regex over titles
would decide the critical path by accident. Every KEEP below is named with its
reason, and anything not named is dropped -- which means the list is auditable
line by line and a wrong call is visible rather than buried in a pattern.

★ THE ERROR DIRECTION IS DELIBERATELY ASYMMETRIC. A wrong KEEP costs time. A
wrong DROP risks running the experiment on something that invalidates it. So
every item whose bearing on the run's OUTPUT is arguable is KEPT, and the list
below is longer than the strictest reading would give.
"""
from __future__ import annotations

import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

#: KEEP: these change what the run PRODUCES, or make it unsafe to run at all.
KEEP = {
    "3599a74cc1aa": "the human-in-the-loop interaction specification IS part of "
                    "the experiment's design; without it the run has no defined "
                    "operator role",
    "573681c2b46f": "the discrimination control is 100 per cent INDETERMINATE in "
                    "the live run, so a control that measures nothing would be "
                    "reported as a control",
    "656ef00432e2": "11 of 15 falsifiers returned an IDENTICAL verdict when the "
                    "target was replaced wholesale, so the falsifiers may not be "
                    "reading the target at all",
    "e85f3d2e1c13": "whether the state gate may stop a run while the two-sided "
                    "gate's count side never closed decides when the run ENDS",
    "46e0aa767303": "the protocol named for the stand-in role is a paraphrase "
                    "with 0 anchors, so the role the run measures is undefined",
    "6db8a4ca674c": "a termination condition decides when the run stops, which "
                    "is part of its result",
    "366f5e4d1804": "whether the dry-run arm needs a green suite record is a "
                    "PRECONDITION of launching at all",
    "0f7d5d04828a": "RUNNER_SUITE_UNCHECKED=0 authorised a paid dispatch on a "
                    "red suite record -- spend safety",
    "844f741ac86e": "the spend tripwire REFUSING is what moves a paid call onto "
                    "an unprotected subprocess -- spend safety",
    "7eeae8effc55": "the spend gate and the HTTP client read different proxy "
                    "variables, so the gate can be bypassed -- spend safety",
    "5869d6f5e92e": "a resume by chunk INDEX skips unverified files when the "
                    "chunk size changed, which bears on whether the pre-B20 "
                    "board can be trusted; KEPT under the asymmetry rule",
    "7bda5be719f4": "the panel's fix to my fix on the board's exit code bears on "
                    "whether a green board means anything; KEPT under the "
                    "asymmetry rule",
}


def main(argv: list | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    #: ★ `--help` MUST PRINT A USAGE LINE, not just the docstring. The board
    #: refused this at chunk 9 of 64 -- about 12 min in --
    #: `test_help_is_answered_2026-09-11.py` reporting "exit 0 but no usage
    #: line -- the flag was ignored". That is the 3rd new script tonight to
    #: refuse on this class, and the pre-board ladder missed it all 3 times
    #: because that guard globs `scripts/` at RUNTIME, so no diff can select
    #: it: the 68-of-332 problem, concretely, at about 12 min a time.
    #: Ticketed separately; the idiom is the project's own.
    if "--help" in argv or "-h" in argv:
        import pathlib as _pl
        sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
        try:
            from _cli_help import answer_help                   # noqa: PLC0415
            answer_help(__doc__, __file__)
        except ImportError:
            print(f"usage: {_pl.Path(__file__).name} [-h] [--apply]\n")
            print(__doc__)
        return 0
    apply_it = "--apply" in argv

    from bench.ticket_store import TicketStore
    store = TicketStore()
    blocking = store.blocking_milestone("B20")
    print(f"tickets declaring blocks=B20 : {len(blocking)}")
    keep, drop = [], []
    for t in blocking:
        short = t.tid[:12]
        (keep if short in KEEP else drop).append(t)
    print(f"  KEEP  (changes the run's output or its safety) : {len(keep)}")
    print(f"  DROP  (machinery; recorded, not on the path)   : {len(drop)}")
    print()
    print("KEEP, each with the reason it stays on the critical path:")
    for t in keep:
        print(f"  {t.kind}:{t.tid[:12]}  {t.severity or 'UNTRIAGED':13s} "
              f"{t.title[:70]}")
        print(f"      WHY: {KEEP[t.tid[:12]]}")
    print()
    print("DROP, which stay OPEN and keep their severity -- only the B20 "
          "milestone claim is withdrawn:")
    for t in drop:
        print(f"  {t.kind}:{t.tid[:12]}  {t.severity or 'UNTRIAGED':13s} "
              f"{t.title[:70]}")

    named_but_absent = sorted(set(KEEP) - {t.tid[:12] for t in blocking})
    if named_but_absent:
        print()
        print("★ NAMED IN KEEP BUT NOT ACTUALLY BLOCKING -- stale entries in "
              "this script, reported rather than ignored:")
        for h in named_but_absent:
            print(f"  {h}")

    if not apply_it:
        print()
        print(f"DRY RUN. {len(drop)} ticket(s) would have blocks=B20 withdrawn. "
              f"Re-run with --apply to write it.")
        return 0

    for t in drop:
        store.set_blocks(t.tid, "", (
            "re-triaged 2026-12-08 against his approved criterion: does this "
            "change what the B20 run would PRODUCE? This does not. It is "
            "machinery -- the gate's own hygiene, the ticket store, the task "
            "list or the board -- and it stays OPEN with its severity intact. "
            "Only the milestone claim is withdrawn. Producer: "
            "scripts/does_this_change_what_b20_produces_2026-12-08.py"))
    print()
    print(f"APPLIED: blocks=B20 withdrawn from {len(drop)} ticket(s).")
    after = store.blocking_milestone("B20")
    print(f"tickets still declaring blocks=B20 : {len(after)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
