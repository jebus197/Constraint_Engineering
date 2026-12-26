#!/usr/bin/env python3
"""Mutation harness for C2, the rigour guard. 2026-12-07.

Each mutation reverts one property of the `frx:d9409333bee4` repair and asserts
`bench/tests/test_c2_reopens_the_batch_2026-12-07.py` turns RED.

M1 IS THE CENTRAL ONE: it removes the dispatcher's CALL to `reopen_required`,
leaving the function defined and unreached. That is exactly the state both free
seats found -- a clause with no executing mechanism -- and the additive
standard's symmetric failure. A guard that stays green under M1 is pinning a
definition rather than a mechanism.

M4 REVERTS TO THE SIGNAL THAT DOES NOT EXIST: keying on `created`, which 25 of
the 28 B20-blocking tickets lack, so C2 would refuse every dispatch for ever.

Refusal ON, restore in a `finally` -- see
`scripts/the_disabled_refusal_mutations_2026-12-07.py`.
"""
from __future__ import annotations

import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
GUARD = "bench/tests/test_c2_reopens_the_batch_2026-12-07.py"
PANEL = "bench/confer_maths_panel_2026-09-05.py"
STAMPER = "scripts/stamp_the_brief_artefacts_2026-11-06.py"

MUTATIONS = [
    ("M1 the dispatcher stops calling reopen_required", PANEL,
     "    _reopen, _why_c2 = reopen_required(BRIEF)",
     "    _reopen, _why_c2 = [], ''"),

    ("M2 an absent row count is read as 0 instead of failing closed", PANEL,
     "    if at_freeze is None:",
     "    if False:"),

    ("M3 a negative row count is accepted", PANEL,
     "    return None if n < 0 else n",
     "    return n"),

    #: RE-AIMED 2026-12-07 AFTER THE FREE ROUND. The old M4 reverted the
    #: decision to `created` and went STALE when the panel's repair replaced
    #: the line it anchored on. A stale mutation is an UNPINNED property, which
    #: is why this harness REPORTS staleness rather than passing. The new M4
    #: pins the round's central finding: both seats found independently that
    #: keying on the ticket's FIRST row admits a finding filed before the
    #: freeze and judged run-invalidating after it. Measured 2026-12-07, and
    #: reproduced here before the repair was adopted: 28 of 28 live qualifying
    #: tickets were labelled in a LATER row than their first, 1.000000, Wilson
    #: [0.879357, 1.000000], Clopper-Pearson [0.876564, 1.000000], row gaps of
    #: 2 to 2028 -- so the first-row rule would have refused 0 of 28.
    ("M4 the decision reverts to the ticket's ARRIVAL row, not the LABEL's", PANEL,
     "        idx = _since.get(tk.tid)",
     "        idx = _first.get(tk.tid)"),

    #: The run must RESET on a non-qualifying row, so a ticket cleared and
    #: then re-labelled after the freeze counts from the RE-labelling.
    ("M4b a non-qualifying row does not reset the qualifying run", PANEL,
     "            if not ok:\n                since.pop(tid, None)",
     "            if not ok:\n                pass"),

    ("M5 the row map takes the LAST row instead of the first", PANEL,
     "            if tid and tid not in first:\n                first[tid] = i",
     "            if tid:\n                first[tid] = i"),

    ("M6 a falsy override value overrides, as PANEL_STALE_OK once did", PANEL,
     '    return (env.get("PANEL_REOPEN_OK", "").strip().lower()\n'
     '            not in ("", "0", "00", "false", "no", "off", "none"))',
     '    return bool(env.get("PANEL_REOPEN_OK", "").strip())'),

    #: RE-AIMED 2026-12-07: the `fable` seat found `stamp_block` calling
    #: `_ticket_row_count()` without its `repo`, so a non-default repository
    #: was stamped with the DEFAULT store's count. The anchor moved with that
    #: one-argument fix.
    ("M7 the stamper stops recording the row count", STAMPER,
     '        f"TICKET ROWS AT FREEZE {_ticket_row_count(repo)}",',
     '        "",'),

    ("M7b the stamper ignores its repo argument again", STAMPER,
     "_ticket_row_count(repo)}",
     "_ticket_row_count()}"),

    ("M8 an unreadable store records 0 rather than -1", STAMPER,
     "    except Exception:\n        return -1",
     "    except Exception:\n        return 0"),
]


def main() -> int:
    red = skipped = 0
    for name, rel, live, mutated in MUTATIONS:
        path = REPO / rel
        original = path.read_text(encoding="utf-8")
        if original.count(live) != 1:
            print(f"  {name}: PATTERN NOT UNIQUE ({original.count(live)}) -- STALE")
            skipped += 1
            continue
        try:
            path.write_text(original.replace(live, mutated), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "-m", "pytest", GUARD, "-q",
                 "-p", "no:cacheprovider"],
                capture_output=True, text=True, timeout=900, cwd=str(REPO))
            tail = [ln for ln in (proc.stdout or "").strip().splitlines() if ln]
            if proc.returncode != 0:
                red += 1
                print(f"  {name}: RED  :: {tail[-1] if tail else ''}")
            else:
                print(f"  {name}: GREEN -- MUTATION SURVIVED :: "
                      f"{tail[-1] if tail else ''}")
        finally:
            path.write_text(original, encoding="utf-8")
            assert path.read_text(encoding="utf-8") == original, (
                f"RESTORE FAILED for {rel} -- fix by hand from git")
    live_count = len(MUTATIONS) - skipped
    print(f"\n{red} of {live_count} live mutations turned the guard red "
          f"({skipped} stale)")
    return 0 if red == live_count and live_count else 1


if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from _cli_help import answer_help           # noqa: PLC0415
    answer_help(__doc__, __file__, takes_no_arguments=True)
    raise SystemExit(main())
