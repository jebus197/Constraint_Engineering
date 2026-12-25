#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED -- his instruction of 2026-12-15: "You agreed you would
# not deviate from this format again. But clearly this hasn't stuck. Please look at
# how the majority of our list throughout this current task list are formatted and
# stick to that, and do whatever you need to do to make sure you don't deviate
# agin. Its about readability CC."
"""THE REPRINT IS GENERATED FROM THE LIST, SO IT CANNOT DEVIATE FROM IT.

★ THE DEFECT, 2026-12-15. A reprint of the fix list was delivered to him with
every completed item written as a bold "DONE" label and NOT ONE strikethrough,
flattened into a single run of bullets. The agreed format -- the one 23 of the
list's own headings already use -- is a STRUCK heading for a completed item,
`· DONE <date>` after it, the remaining items BENEATH those, then a summary and
recommended next actions. He has had to ask for this more than once.

★ WHY A CHECKER ALONE WOULD NOT HAVE FIXED IT, on this project's own measured
record. `no-word-numbers`: *"The failure was never the absence of a rule or a
checker; it was never running the checker."* And
`does_a_per_turn_reminder_change_compliance_2026-11-14.py` finds the per-turn
reminder already at maximum frequency, so *remind harder* is not an available
lever. The repair that DID work for `an-identifier-never-travels-alone` was
AVAILABILITY -- the descriptor was injected so there was nothing left to fetch.

★ SO THIS GENERATES RATHER THAN SCOLDS. `--emit` derives the partition from the
fix list's own headings and prints the reprint already in the agreed shape; the
format is a property of the generator, not of my recall. `--check <draft>`
remains, for a reprint written by hand.

★ WHAT IS DERIVED AND WHAT IS NOT. The item set, the numbering, the struck/open
partition and each DONE date are READ FROM THE FILE. The summary and the
recommended next actions are mine to write and are emitted as explicit
placeholders -- a generator that invented them would be asserting a judgement it
has not made, which is the strikethrough defect arriving from the other side.
They are passed in with `--summary` and `--actions`, and `--check` REFUSES a
draft that still carries a placeholder. Measured 2026-12-15: before that clause
`check(emit(text))` returned 0 findings over an output with 2 unfilled sections,
so the generator's own output satisfied its own checker while being exactly the
template -- z3 returns sat for "conforms AND unfilled" under the old predicate
and unsat under the new one, matched by an exhaustive enumeration at 1 of 64
states against 0 of 64. That unsat is near-tautological; the content is the
reachable state, which was reached.

★ `-ORIGINAL` HEADINGS ARE NOT ITEMS and are excluded: the list retains the
pre-refinement heading of an item beneath its struck replacement, so counting
them would report 17 twice.
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
FIX_LIST = REPO / "experimental_notes" / "THE_FIX_LIST_LIVE_2026-12-10.md"

#: A `### ` heading and nothing else. Item bodies are not parsed here.
_HEAD = re.compile(r"^###[ \t]+(?P<raw>\S.*?)[ \t]*$", re.M)
#: `1.`, `7a.`, `24 to 39.` -- after any leading strikethrough marker is stripped.
_NUM = re.compile(r"^(?P<base>\d+)(?:[ \t]+to[ \t]+(?P<upper>\d+))?(?P<suf>[a-z])?\.[ \t]*(?P<rest>.*)$")


def _rank(base: int, suf: str) -> tuple:
    return (base, ord(suf) - 96 if suf else 0)


def items(text: str) -> list:
    """Every fix-list item as (rank, number, title, status, struck)."""
    out = []
    for m in _HEAD.finditer(text):
        raw = m.group("raw")
        lead = raw.lstrip("~").lstrip()
        nm = _NUM.match(lead)
        if not nm:
            continue                      # `17-ORIGINAL.`, prose headings
        rest = nm.group("rest")
        struck = "~~" in raw
        title = rest.replace("~~", "").strip()
        status = ""
        if "·" in title:
            title, _, status = title.partition("·")
            title, status = title.strip(), status.strip()
        num = nm.group("base")
        if nm.group("upper"):
            num = f"{num} to {nm.group('upper')}"
        if nm.group("suf"):
            num = f"{num}{nm.group('suf')}"
        out.append({
            "rank": _rank(int(nm.group("base")), nm.group("suf") or ""),
            "num": num, "title": title, "status": status, "struck": struck,
        })
    out.sort(key=lambda d: d["rank"])
    return out


PLACEHOLDER = "<WRITE THIS -- not derivable>"


def _section(L: list, label: str, body: str) -> None:
    """Label on its own line when the body is multi-line, else inline.

    A multi-line body glued after the label swallows its own first bullet, which
    is the readability defect this whole generator exists for.
    """
    body = body.strip() or PLACEHOLDER
    if "\n" in body:
        L.append(f"**{label}:**")
        L.append("")
        L.append(body)
    else:
        L.append(f"**{label}:** {body}")


def emit(text: str, summary: str = "", actions: str = "") -> str:
    done = [d for d in items(text) if d["struck"]]
    open_ = [d for d in items(text) if not d["struck"]]
    L = []
    L.append(f"**Done ({len(done)} of {len(done) + len(open_)}):**")
    L.append("")
    for d in done:
        tail = f" · {d['status']}" if d["status"] else ""
        L.append(f"- ~~**{d['num']}.** {d['title']}~~{tail}")
    L.append("")
    L.append(f"**Remaining ({len(open_)}):**")
    L.append("")
    for d in open_:
        tail = f" · {d['status']}" if d["status"] else ""
        L.append(f"- **{d['num']}.** {d['title']}{tail}")
    L.append("")
    _section(L, "What you need to know", summary)
    L.append("")
    _section(L, "Recommended next actions", actions)
    return "\n".join(L)


def check(draft: str, text: str) -> list:
    """Findings against a hand-written reprint. Empty list means it conforms."""
    bad = []
    src = items(text)
    done = [d for d in src if d["struck"]]
    open_ = [d for d in src if not d["struck"]]
    lines = draft.splitlines()

    def _line_of(num: str) -> int:
        pat = re.compile(rf"(?<![\d.]){re.escape(num)}\.")
        for i, l in enumerate(lines):
            if pat.search(l):
                return i
        return -1

    for d in done:
        i = _line_of(d["num"])
        if i < 0:
            bad.append(f"COMPLETED ITEM HAS NO LINE OF ITS OWN (scrunched or missing): {d['num']}. {d['title'][:48]}")
        elif "~~" not in lines[i]:
            bad.append(f"COMPLETED ITEM NOT STRUCK: {d['num']}. {d['title'][:48]}")
    last_done = max((_line_of(d["num"]) for d in done), default=-1)
    for d in open_:
        i = _line_of(d["num"])
        if i < 0:
            bad.append(f"REMAINING ITEM HAS NO LINE OF ITS OWN (scrunched or missing): {d['num']}. {d['title'][:48]}")
            continue
        if "~~" in lines[i]:
            bad.append(f"REMAINING ITEM STRUCK -- FALSE DONE CLAIM: {d['num']}.")
        if i < last_done:
            bad.append(f"REMAINING ITEM ABOVE THE COMPLETED BLOCK: {d['num']}.")
    low = draft.lower()
    if not re.search(r"need to know|summary", low):
        bad.append("NO SUMMARY SECTION")
    if not re.search(r"next action|recommend", low):
        bad.append("NO RECOMMENDED NEXT ACTIONS SECTION")
    # A LABEL IS NOT A SECTION. The generator emits both headings with an explicit
    # placeholder body, so a draft can satisfy every clause above and still be the
    # unfilled template -- measured 2026-12-15: check(emit(text)) returned 0
    # findings while carrying 2 placeholders, and that unfilled form was what the
    # repair of the format defect left undelivered.
    for hit in re.findall(r"<WRITE THIS[^>]*>", draft):
        bad.append(f"SECTION LEFT UNFILLED -- placeholder still present: {hit}")
    return bad


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--emit", action="store_true",
                    help="print the reprint in the agreed format, derived from the list")
    ap.add_argument("--check", metavar="DRAFT",
                    help="verify a hand-written reprint; exits 1 on any finding")
    ap.add_argument("--summary", metavar="PATH",
                    help="file holding the 'what you need to know' body for --emit")
    ap.add_argument("--actions", metavar="PATH",
                    help="file holding the 'recommended next actions' body for --emit")
    a = ap.parse_args()
    if not FIX_LIST.is_file():
        print(f"the fix list is missing: {FIX_LIST}", file=sys.stderr)
        return 2
    text = FIX_LIST.read_text(encoding="utf-8")
    if a.emit:
        def _body(path):
            if not path:
                return ""
            f = pathlib.Path(path)
            if not f.is_file():
                print(f"missing section file: {f}", file=sys.stderr)
                raise SystemExit(2)
            return f.read_text(encoding="utf-8")
        print(emit(text, _body(a.summary), _body(a.actions)))
        return 0
    if a.check:
        bad = check(pathlib.Path(a.check).read_text(encoding="utf-8"), text)
        for b in bad:
            print(f"  REPRINT: {b}")
        print(f"{len(bad)} finding(s) against {a.check}")
        return 1 if bad else 0
    src = items(text)
    print(f"{len(src)} item(s): {sum(d['struck'] for d in src)} struck, "
          f"{sum(not d['struck'] for d in src)} open")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
