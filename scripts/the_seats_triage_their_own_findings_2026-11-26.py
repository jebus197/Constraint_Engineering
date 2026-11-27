#!/usr/bin/env python3
"""READ THE SEATS' OWN TRIAGE LINES. NEVER INFER ONE FROM THEIR PROSE.

★ HIS INSTRUCTION, 2026-11-26, and it arrived as a question with a question
mark: *"the models in the panel review and our experiments should be able to
accurately generate their own severity rating (as you claimed they already
do?)"*

★ THE ANSWER WAS NO, MEASURED BEFORE ANYTHING WAS BUILT. The output contract of
the 2026-11-26 batch brief carried 6 numbered fields and not 1 was a severity.
Both brief builders contained the string "severity" exactly once each, and in
both cases it was a comment naming a DIFFERENT brief's filename rather than an
ask. Severity reached the ticket store on 198 of 3726 tickets = 0.053140, and
every one of those was stamped by CC1 after reading a reply -- never by the seat
that found the defect. So the claim he was checking was wrong about the panel.
It was right about the EXPERIMENTS, which do produce severities: that is the
archive's 36,928 scored floats and `CRITICAL_SEVERITY_THRESHOLD`. Two different
mechanisms, and his message bundles them.

★ WHAT THIS SCRIPT WILL NOT DO. It will not read a seat's prose and decide what
severity the seat "meant". A classifier over a living record is a snapshot, and
this project measured one on 2026-11-23 as wrong on 3 of 22 items in BOTH
directions. A finding with no TRIAGE line is reported as UNTRIAGED, which is a
true statement, rather than assigned a value nobody chose.

HYPOTHESIS: the dispatcher's new SYSTEM clause makes seats emit a parseable
TRIAGE line, so panel findings arrive carrying their own severity.
FALSIFIED BY: a round dispatched AFTER the clause landed whose replies carry 0
TRIAGE lines -- which would mean the ask does not survive the trip to the seat.
WHY NOT ONE CONTEXT: not applicable; this is a parser and runs in one.
"""
from __future__ import annotations
import json
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c))
        break
from _cli_help import answer_help  # noqa: E402

#: `takes_no_arguments=False` because this script HAS a parser: without it
#: the helper's refusal fires before argparse sees `--round` and the flag
#: is unreachable. `--help` is still answered here first.
answer_help(__doc__, __file__, takes_no_arguments=False)

SEVERITIES = ("CRITICAL", "NON_CRITICAL")
ESCALATIONS = ("SAFETY", "LEGAL_ETHICAL", "IRREDUCIBLE",
               "SPEC_OR_PERFORMANCE", "FUNDAMENTAL")

#: ★ A LITERAL MARKER AND NAMED KEYS, not a shape. The line may be indented, may
#: sit inside a code fence, and may be prefixed by a list bullet, because all 3
#: are things a model does unbidden -- but the marker word and the key names are
#: required exactly. `an explicit marker and fixed widths beat a shape`:
#: measured 2026-11-04, 3 of 4 shape detectors over-matched.
_LINE = re.compile(
    r"^[\s>*\-•]*TRIAGE\s*\|(?P<rest>.*)$", re.MULTILINE)
_KEY = re.compile(r"(?P<k>severity|escalate|why)\s*=\s*(?P<v>[^|]*)")


def parse_triage(text: str) -> tuple[list[dict], list[str]]:
    """Return (rows, complaints). A malformed line is a COMPLAINT, never a row.

    The 2 are returned separately and both are reported, because a line the
    seat tried to write and got wrong is a different fact from a line it never
    wrote, and folding them together would hide the one that is actionable.
    """
    rows: list[dict] = []
    bad: list[str] = []
    for m in _LINE.finditer(text or ""):
        rest = m.group("rest")
        parts = [p.strip() for p in rest.split("|")]
        title = parts[0] if parts else ""
        kv = {k.group("k"): k.group("v").strip() for k in _KEY.finditer(rest)}
        sev = kv.get("severity", "").strip().upper()
        esc = (kv.get("escalate", "") or "NONE").strip().upper()
        why = kv.get("why", "").strip()
        if sev not in SEVERITIES:
            bad.append(f"severity {sev!r} is not 1 of {SEVERITIES}: {rest[:90]!r}")
            continue
        if esc != "NONE" and esc not in ESCALATIONS:
            bad.append(f"escalate {esc!r} is not NONE or 1 of {ESCALATIONS}: {rest[:90]!r}")
            continue
        if len(why) < 12:
            bad.append(f"why is under 12 characters ({len(why)}): {rest[:90]!r}")
            continue
        if not title:
            bad.append(f"no title before the first pipe: {rest[:90]!r}")
            continue
        rows.append({"title": title, "severity": sev,
                     "escalate": "" if esc == "NONE" else esc, "why": why})
    return rows, bad


def seat_text(round_dir: pathlib.Path, seat: str) -> str:
    """Every string in a seat's reply JSON, concatenated. Executed, not assumed.

    A seat's reply is not stored at a fixed key across every round, so this
    walks the whole object rather than naming one path. Naming one path is how
    a reader reports 0 findings on a round whose shape differs.
    """
    f = round_dir / f"{seat}.json"
    if not f.is_file():
        return ""
    out: list[str] = []

    def walk(o):
        if isinstance(o, str):
            out.append(o)
        elif isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, (list, tuple)):
            for v in o:
                walk(v)

    walk(json.loads(f.read_text(errors="replace")))
    return "\n".join(out)


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--round", action="append", default=[],
                    help="a directory name under bench/logs/ (repeatable)")
    ap.add_argument("--all-rounds", action="store_true",
                    help="every round directory holding a cc2.json or fable.json")
    a = ap.parse_args()

    logs = REPO / "bench" / "logs"
    if a.all_rounds:
        names = sorted(d.name for d in logs.iterdir()
                       if d.is_dir() and ((d / "cc2.json").is_file()
                                          or (d / "fable.json").is_file()))
    else:
        names = a.round
    if not names:
        print("name at least 1 round with --round, or pass --all-rounds",
              file=sys.stderr)
        return 2

    tot_rows = tot_bad = tot_seats = seats_with = 0
    for name in names:
        d = logs / name
        if not d.is_dir():
            print(f"no such round directory: bench/logs/{name}", file=sys.stderr)
            return 2
        for seat in ("cc2", "fable"):
            if not (d / f"{seat}.json").is_file():
                continue
            tot_seats += 1
            rows, bad = parse_triage(seat_text(d, seat))
            tot_rows += len(rows)
            tot_bad += len(bad)
            if rows:
                seats_with += 1
            if rows or bad:
                print(f"{name}  [{seat}]")
                for r in rows:
                    esc = r["escalate"] or "NONE"
                    print(f"    severity={r['severity']:12s} escalate={esc:19s} "
                          f"{r['title'][:58]}")
                for b in bad:
                    print(f"    MALFORMED: {b}")

    print()
    print("SEATS THAT TRIAGED THEIR OWN FINDINGS")
    print(f"  seat replies read           : {tot_seats}")
    print(f"  replies carrying >=1 line   : {seats_with}")
    print(f"  TRIAGE lines parsed         : {tot_rows}")
    print(f"  lines attempted and MALFORMED: {tot_bad}")
    #: THE PROPORTION WITH ITS INTERVAL, computed here so the figure quoted to
    #: him travels with the script that produced it. 2 routes for each bound,
    #: because a typed interval has no cheap check.
    if tot_seats:
        from statsmodels.stats.proportion import proportion_confint
        from scipy.stats import beta as sbeta
        from sympy import Rational
        lw, hw = proportion_confint(seats_with, tot_seats, 0.05, "wilson")
        lc, hc = proportion_confint(seats_with, tot_seats, 0.05, "beta")
        hs = (1.0 if seats_with == tot_seats
              else float(sbeta.ppf(0.975, seats_with + 1, tot_seats - seats_with)))
        print(f"  replies that triaged        : {seats_with} of {tot_seats} = "
              f"{float(Rational(seats_with, tot_seats)):.6f}")
        print(f"    Wilson 95%          [{lw:.6f}, {hw:.6f}]")
        print(f"    Clopper-Pearson 95% [{lc:.6f}, {hc:.6f}]  "
              f"upper agrees on 2 routes to {abs(hc - hs):.2e}")
    if tot_seats and not tot_rows:
        print()
        print("  0 lines found across every reply read. That is the EXPECTED")
        print("  result for any round dispatched BEFORE the SYSTEM clause of")
        print("  2026-11-26 landed, and it is reported as absence rather than")
        print("  filled in, because no seat chose a severity for these findings.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
