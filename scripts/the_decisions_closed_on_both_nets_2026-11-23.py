#!/usr/bin/env python3
"""Which DONE entries carry a live ask, and are their tickets closed too?

DESTINATION `scripts/`. Written 2026-11-23 for entry B228.

WHY IT REPORTS AND NEVER REFUSES. Its predicate is imprecise and that is
measured rather than suspected: 3 predicates were defeated on this surface
before reading settled it. One matched its own pattern, because
"NEEDS HIS RULING" CONTAINS "HIS RULING". Another anchored on the LAST ask,
which is meaningless in an entry that restates its own history -- B202 does, so
it was called live when his ruling of 2026-11-21 had settled it. A census that
surfaces candidates for a reader is worth more than a gate that refuses the
wrong ones, and B228 measured that a gate on build-only closes would have
refused 6 of 11 closes that were CORRECT.

SO THIS EXITS 0 ALWAYS, by construction, and a test asserts it.

WHAT IT IS FOR. B94 diagnosed this class on 2026-11-03 and named the fix.
Measured 2026-11-23: 1 entry references that precedent -- B94 itself -- 0
entries state they are a split, and 0 guards enforce the convention. The
diagnosis was right and nothing made it repeat, which is the shape this
project's own panel-record generator names: writing one by hand is an act and an
act does not repeat. This file is the mechanism rather than another act.

BOTH NETS ARE CHECKED, because checking 1 understates it by half. An entry is
reported only when its own marker is DONE AND every ticket attached to it is
terminal, since either net alone would still return the decision.

THE ROOT IS FOUND BY WALKING UP FOR A MARKER, never by counting path parents.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

import numpy as np
from scipy import stats as st

#: An ask. The spelling his entries use.
ASK = re.compile(r"NEEDS (?:HIS|YOUR) RULING", re.I)

#: A resolution. ★ IT MUST NOT MATCH THE ASK ITSELF. Asserted in `self_check`,
#: because the first version of this pattern matched "NEEDS HIS RULING" through
#: its own "HIS RULING" branch and declared every entry resolved.
RESOLVED = re.compile(
    r"HIS WORDS|CLOSED ON HIS RULING|ON HIS RULING|HE RULED|"
    r"NO RULING IS REQUESTED|HIS QUESTION ANSWERED|"
    r"ruled \d{4}-\d{2}-\d{2}|HIS RULING(?: OF|,| 20)|"
    r"\[COMPLETED|COMPLETED \d{4}-|DONE/COMMITTED", re.I)

#: A terminal ticket state. Anything else leaves the second net holding it.
TERMINAL = frozenset({"CLOSED", "WITHDRAWN", "MERGED"})


def repo_root() -> pathlib.Path:
    #: ★ `.git` WAS A CONJUNCT HERE AND A PANEL SEAT FOUND IT BY EXECUTION,
    #: 2026-11-24. A panel sandbox is a staged COPY with no `.git`, so this
    #: producer exited 2 with "cannot locate the repository root by marker" in
    #: the one place a seat reviews it -- and the guard that gates it,
    #: `test_the_both_nets_census_decides_2026-11-23.py`, failed 1 of 21 there.
    #:
    #: THE SAME DEFECT WAS FIXED IN THE SIBLING PRODUCER
    #: `what_the_boards_own_table_says_2026-11-23.py` EARLIER THE SAME NIGHT and
    #: this copy was missed, which is this project's own recorded failure of a
    #: correction landing in 1 file and not its sibling. A 3rd DIRECTORY marker
    #: replaces it: `scripts/` is present in a staged copy and `.git` is not.
    for origin in (pathlib.Path(__file__).resolve(), pathlib.Path.cwd().resolve()):
        for c in [origin, *origin.parents]:
            if ((c / "bench").is_dir() and (c / "hooks").is_dir()
                    and (c / "scripts").is_dir()):
                return c
    raise SystemExit("cannot locate the repository root by marker")


def self_check() -> None:
    """The resolution pattern must not match the ask. Cheap and load-bearing."""
    assert not RESOLVED.search("NEEDS HIS RULING"), (
        "the resolution pattern matches the ask itself, so every entry would "
        "read as resolved -- the detector would be matching its own pattern")
    assert ASK.search("**[NEEDS HIS RULING]** on whether"), "the ask pattern missed its own form"


def entries(repo: pathlib.Path) -> dict[str, str]:
    sys.path.insert(0, str(repo / "scripts"))
    import task_list_markers as tlm            # noqa: PLC0415
    return {e.ident: e.text for e in tlm.parse_entries()}


def states(repo: pathlib.Path) -> dict[str, str]:
    txt = (repo / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md").read_text(
        encoding="utf-8", errors="replace")
    return {m.group(1): m.group(2)
            for m in re.finditer(r"<!-- task: (\w+) \| state: (\w+)", txt)}


def ticket_state(repo: pathlib.Path) -> dict[str, list[tuple[str, str, str]]]:
    """(kind, tid, status) per task_ref, from the LAST row of each tid.

    AN APPEND-ONLY STORE HAS ROWS, NOT STATE. Reading any row but the last
    gives a status the store has already superseded.
    """
    out: dict[tuple[str, str], tuple[str, str, str]] = {}
    p = repo / "bench" / "tickets" / "tickets.jsonl"
    if not p.is_file():
        return {}
    for ln in p.open(encoding="utf-8"):
        ln = ln.strip()
        if not ln:
            continue
        try:
            r = json.loads(ln)
        except Exception:                       # noqa: BLE001
            continue
        tr = (r.get("task_ref") or "").strip()
        tid = r.get("tid")
        if tr and tid:
            out[(tr, tid)] = (r.get("kind") or "", tid, (r.get("status") or "").upper())
    by: dict[str, list[tuple[str, str, str]]] = {}
    for (tr, _tid), v in out.items():
        by.setdefault(tr, []).append(v)
    return by


def interval(k: int, n: int) -> str:
    if n == 0:
        return "n = 0, no interval"
    w = st.binomtest(k, n).proportion_ci(method="wilson")
    c = st.binomtest(k, n).proportion_ci(method="exact")
    z = 1.959963984540054
    ph = k / n
    lo = (ph + z*z/(2*n) - z*np.sqrt(ph*(1-ph)/n + z*z/(4*n*n))) / (1 + z*z/n)
    hi = (ph + z*z/(2*n) + z*np.sqrt(ph*(1-ph)/n + z*z/(4*n*n))) / (1 + z*z/n)
    ok = abs(w.low - lo) < 1e-9 and abs(w.high - hi) < 1e-9
    return (f"{k} of {n} = {k/n:.6f}  Wilson [{w.low:.6f}, {w.high:.6f}] "
            f"(numpy agrees={ok})  Clopper-Pearson [{c.low:.6f}, {c.high:.6f}]")


def classify(E: dict, S: dict, T: dict) -> dict:
    """The whole decision, over INJECTED inputs so a test can drive it.

    SEPARATED FROM `survey` DELIBERATELY. A test that asserts on this file's
    source text would prove only that the file describes itself consistently;
    it could not tell a producer and a consumer apart. Taking the 3 inputs as
    arguments lets a guard CALL the decision on constructed cases, which is the
    only way to drive the both-directions properties.
    """
    done = [i for i, s in S.items() if s == "DONE" and i in E]
    with_ask, unresolved, both_nets, no_ticket = [], [], [], []
    for i in done:
        t = E[i]
        ends = [m.end() for m in ASK.finditer(t)]
        if not ends:
            continue
        with_ask.append(i)
        # a STRUCK-THROUGH marker is itself a resolution
        if "~~" in t[max(ends):max(ends) + 8]:
            continue
        if RESOLVED.search(t[max(ends):]):
            continue
        unresolved.append(i)
        tix = T.get(i, [])
        #: ★ NO `tix and` HERE, DELIBERATELY. `all([])` is True, so an entry
        #: with 0 tickets is INCLUDED -- and it is the worst case, because
        #: the ticket store is the second net and such an entry has no row
        #: there at all. The first version read `if tix and all(...)`, which
        #: EXCLUDED exactly the entries nothing holds anywhere. Not realised on
        #: today's data, where all 16 unresolved entries carry tickets, so the
        #: fix changes 0 rows now and would have hidden a case later.
        if all(s in TERMINAL for _k, _d, s in tix):
            both_nets.append(i)
            if not tix:
                no_ticket.append(i)
    return {"done": done, "with_ask": with_ask,
            "unresolved": unresolved, "both_nets": both_nets,
            "no_ticket": no_ticket, "tickets": T}


def survey(repo: pathlib.Path) -> dict:
    """The live reading. 1 line, so `classify` holds every decision."""
    return classify(entries(repo), states(repo), ticket_state(repo))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--quiet", action="store_true", help="print the counts only")
    a = ap.parse_args(argv)
    self_check()
    repo = repo_root()
    r = survey(repo)
    print("DECISIONS CLOSED ON BOTH NETS -- a CENSUS. It refuses nothing.")
    print(f"  DONE entries                            : {len(r['done'])}")
    print(f"  carrying an ask marker                  : {interval(len(r['with_ask']), len(r['done']))}")
    print(f"  with NO resolution after the last ask   : {interval(len(r['unresolved']), len(r['with_ask']))}")
    print(f"  AND every attached ticket terminal      : {interval(len(r['both_nets']), len(r['unresolved']))}")
    if not a.quiet:
        print("\n  candidates, closed on BOTH the decisions surface and the ticket queue:")
        for i in sorted(r["both_nets"]):
            tix = ", ".join(f"{k}:{d[:8]}={s}" for k, d, s in sorted(r["tickets"].get(i, [])))
            print(f"    {i:<6} {tix or 'NO TICKET AT ALL -- nothing holds it on either net'}")
    print("\n  LIMITS, STATED BECAUSE THEY DECIDE HOW TO READ THIS.")
    print("  A marker is not a live ask: entries keep their history, so an")
    print("  answered ask leaves its marker beside the answer. The last-ask")
    print("  anchor is meaningless in an entry that restates its own history,")
    print("  which B202 does. So every count here is an UPPER bound and names")
    print("  CANDIDATES for reading, never defects. 3 predicates were defeated")
    print("  on this surface before reading settled it.")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    try:
        from _cli_help import answer_help
        answer_help(__doc__, __file__, takes_no_arguments=False)
    except ImportError:
        pass
    raise SystemExit(main())
