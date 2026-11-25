# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_b14_b17_joint_20261124T040156Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d26400198b7e9f0d8bd708fa2af3ffa1d80b72feaabe0f74e022e66900ac359d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Does a split entry's ticket name the entry it was split out of?

WHY THIS EXISTS. Q6 of panel round `panel_b14_b17_20261124T003645Z` asked what
the correct ticket form is for an entry split out of a DONE entry whose own
ticket is terminal. Both free seats answered form (b) -- a NEW tid -- and both
attached the same condition: that the new ticket CITE the closed one, so a
reader can follow the chain. Seat `cc2` proposed `source_ref = "pf:<closed
tid>"`; seat `fable` proposed citing the closed tid inside the ticket's
`verbatim`. The split then landed as 14 entries, B220 to B235.

This script measures whether that condition was met, per split, from the
append-only store itself rather than from the task list's prose. It REPORTS
and always exits 0: it is an instrument, not a gate. Tightening the rule is a
separate batch with its own measurement, for the reason entry B236 records --
a new refusal on files nobody is editing refuses a commit.

The population is every task-list entry whose own body declares that it was
split out of another entry. The test is whether ANY field of ANY ticket row
carrying that entry's task reference names the original entry's code.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

TASK_LIST = pathlib.Path("experimental_notes/CDSFL_MASTER_TASK_LIST.md")
STORE = pathlib.Path("bench/tickets/tickets.jsonl")

# An entry opens with **Bnnn. and its machine-readable marker closes it, so
# the body is everything between the 2.
ENTRY = re.compile(r"\*\*B(\d+)\.(.*?)(?=<!-- task: B)", re.S)
# "SPLIT OUT OF B141", "split out of B170", "SPLIT FROM B91".
DECLARES_SPLIT = re.compile(r"SPLIT\s+(?:OUT\s+)?(?:OF|FROM)\s+B(\d+)", re.I)
# Every field a reader could follow a chain through.
FOLLOWABLE = ("verbatim", "title", "source_ref", "notes", "resolution",
              "verification", "duplicate_of", "superseded_by", "anchor")


def _root(start: pathlib.Path) -> pathlib.Path:
    """Locate the repository by the artefacts this script actually reads.

    Deliberately NOT keyed on `.git`: a staged panel sandbox has no `.git`,
    and seat `cc2` reported in the same round that keying the marker on it
    makes a producer unrunnable in exactly the environment whose purpose is
    re-deriving its figures. The marker is the 2 files below.
    """
    for cand in (start, *start.parents):
        if (cand / TASK_LIST).exists() and (cand / STORE).exists():
            return cand
    raise SystemExit("cannot locate the repository: no directory above "
                     f"{start} holds both {TASK_LIST} and {STORE}")


# A genuine self-declaration sits in the entry's TITLE or STATUS line, which
# are the opening of its body. Searching the whole body over-captures: B228
# discusses B91's split deep in its analysis without being a split itself,
# and a first-match regex over the full body would record it as one. The
# window is stated rather than tuned, and `--window 0` disables it so the
# over-capturing population can be inspected on demand.
DECLARATION_WINDOW = 800


def splits(task_list_text: str, floor: int = 0, window: int = DECLARATION_WINDOW) -> dict:
    """Map each split entry's number to the number it was split out of."""
    out = {}
    for num, body in ENTRY.findall(task_list_text):
        head = body if window <= 0 else body[:window]
        hit = DECLARES_SPLIT.search(head)
        if hit and int(num) >= floor:
            out[int(num)] = int(hit.group(1))
    return out


def rows_by_task_ref(store_path: pathlib.Path) -> dict:
    by = {}
    with store_path.open(encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            row = json.loads(line)
            by.setdefault(str(row.get("task_ref", "")), []).append(row)
    return by


def names_original(row: dict, original: int) -> bool:
    blob = " ".join(str(row.get(f, "")) for f in FOLLOWABLE)
    # Word-boundaried so B17 does not match inside B170.
    return re.search(r"\bB%d\b" % original, blob) is not None


def measure(root: pathlib.Path, floor: int = 220,
            window: int = DECLARATION_WINDOW) -> dict:
    text = (root / TASK_LIST).read_text(encoding="utf-8", errors="replace")
    by = rows_by_task_ref(root / STORE)
    entry_codes = set(int(n) for n, _ in ENTRY.findall(text))
    result = {"floor": floor, "window": window, "splits": {},
              "store_rows": sum(len(v) for v in by.values())}
    for num, orig in sorted(splits(text, floor, window).items()):
        rows = by.get("B%d" % num, [])
        per = [{"kind": r.get("kind"), "tid": r.get("tid"),
                "status": r.get("status"),
                "names_original": names_original(r, orig)} for r in rows]
        result["splits"][num] = {
            "original": orig,
            "original_entry_exists": orig in entry_codes,
            "tickets": per,
            "followable": any(p["names_original"] for p in per),
            "ticket_count": len(per),
        }
    return result


def wilson(k: int, n: int):
    if n == 0:
        return (0.0, 1.0)
    try:
        from statsmodels.stats.proportion import proportion_confint
        lo, hi = proportion_confint(k, n, method="wilson")
        return float(lo), float(hi)
    except Exception:
        from math import sqrt
        z = 1.959963984540054
        p = k / n
        d = 1 + z * z / n
        c = p + z * z / (2 * n)
        h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
        return (c - h) / d, (c + h) / d


def main(argv) -> int:
    window = DECLARATION_WINDOW
    positional = [a for a in argv[1:] if not a.startswith("--")]
    if "--window" in argv:
        window = int(argv[argv.index("--window") + 1])
        positional = [a for a in positional if a != str(window)]
    root = _root(pathlib.Path(positional[0]).resolve() if positional
                 else pathlib.Path.cwd())
    r = measure(root, window=window)
    n = len(r["splits"])
    good = [k for k, v in r["splits"].items() if v["followable"]]
    bad = [k for k, v in r["splits"].items() if not v["followable"]]
    lo, hi = wilson(len(good), n)

    print("DOES A SPLIT TICKET NAME ITS ORIGINAL?")
    print("    repository          : %s" % root)
    print("    store rows read     : %d" % r["store_rows"])
    print("    split entries found : %d (declaring a split in the first %d "
          "characters of the body, number >= %d)"
          % (n, r["window"], r["floor"]))
    print()
    for num, v in sorted(r["splits"].items()):
        tag = "FOLLOWABLE" if v["followable"] else "UNFOLLOWABLE"
        tick = ", ".join("%s:%s=%s" % (t["kind"], t["tid"], t["status"])
                         for t in v["tickets"]) or "NO TICKET"
        print("    B%-4d <- B%-4d %-12s %s" % (num, v["original"], tag, tick))
    print()
    print("FOLLOWABLE FROM THE STORE ALONE: %d of %d = %.6f, Wilson [%.6f, %.6f]"
          % (len(good), n, (len(good) / n if n else 0), lo, hi))
    print("    followable  : %s" % ["B%d" % x for x in sorted(good)])
    print("    unfollowable: %s" % ["B%d" % x for x in sorted(bad)])
    missing = [k for k, v in r["splits"].items() if not v["original_entry_exists"]]
    print("    splits whose named original is NOT an entry: %d %s"
          % (len(missing), missing))
    print()
    print("WHAT THIS IS NOT. The task list's PROSE names the original in every")
    print("case -- that is how this script finds the population. The figure")
    print("above is about the REGISTER: whether a reader holding only a ticket")
    print("can reach the entry it came out of. Where it is 0, the chain exists")
    print("in the document and not in the store.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
