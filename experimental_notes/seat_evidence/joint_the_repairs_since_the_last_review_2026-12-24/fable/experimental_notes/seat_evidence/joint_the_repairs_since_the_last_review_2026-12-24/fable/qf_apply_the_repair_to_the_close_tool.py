# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 2d4df67b8ed6fcd46b201e46c3fdbc39d62a5f42d2a0fa145a756e8e9fc9454c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QF. Builds the repaired `scripts/close_an_entry_2026-11-02.py` FROM THE PRISTINE COPY
kept beside this file, by replacements that must each match exactly once. Run again, it
writes the same bytes. `--print` writes the result to standard output and not to the tool.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
ORIG = HERE / "qf_close_an_entry_2026-11-02.py.orig"
TOOL = REPO / "scripts" / "close_an_entry_2026-11-02.py"

EDITS = [
    # ── a helper: what an overwrite of an archived copy would lose ──────────────────
    ('''def stale_detail() -> list[str]:
''', '''def _only_in_the_earlier(was, now) -> list:
    """What writing `now` over an archived copy `was` would lose. [] if nothing."""
    if isinstance(was, dict) and isinstance(now, dict):
        return [f for f, v in was.items() if f not in now or now[f] != v]
    return [] if was == now else ["all of it"]


def stale_detail() -> list[str]:
'''),
    # ── the marker under the entry's own heading, read as bytes ─────────────────────
    ('''    text = LIST.read_text()
    m = _marker_re(ident).search(text)
    if not m:
''', '''    #: ★ READ AND WRITTEN AS BYTES, 2026-12-24 (seat `fable`). `read_text()` and
    #: `write_text()` translate line endings, so closing 1 entry of a list with Windows
    #: line endings rewrote every line of it. Every byte this tool does not manage now
    #: goes back as it came.
    whole = LIST.read_bytes()
    text = whole.decode("utf-8")
    #: ★ THE MARKER MUST STAND DIRECTLY UNDER THE ENTRY'S OWN HEADING, 2026-12-24, which
    #: is where `task_list_markers.parse_entries` reads it. "At the start of its line" was
    #: not enough: a marker quoted in a fenced block starts a line too. With 1 above the
    #: real one, a close rewrote the quotation, closed the tickets, archived the text and
    #: left the entry itself OPEN. It is REFUSED and not worked around, so that the
    #: pattern above stays the 1 thing that decides which line is the marker.
    from task_list_markers import ENTRY, evidence_objections
    m = _marker_re(ident).search(text)
    if m:
        h = ENTRY.match(text[text.rfind("\\n", 0, max(m.start() - 1, 0)) + 1:m.start()])
        if not (h and h.group(1) == ident):
            rec["refused"] = (f"the first line reading as {ident}'s marker in {LIST.name} "
                              f"is not directly under {ident}'s own heading, so it is a "
                              f"quotation of it; refusing to change it")
            return rec
    if not m:
'''),
    # ── questions left open; everything that stops the close asked before a write ───
    ('''    rec["tickets"] = [getattr(t, "tid", "?") for t in tickets]
    rec["detail_removed"] = [k for k in (f"task:{ident}", ident)]

    if dry_run:
        return rec
''', '''    #: ★ A QUESTION IS NOT CLOSED BY A BUILD, 2026-12-24. His ruling of 2026-10-19: "A
    #: QUESTION IS NOT A SMALL PROPOSAL: its resolution is an ANSWER, not a build", and the
    #: register guard leaves `qs` out for that reason (`_live_work_attached`: "a question
    #: may outlive its entry"). This closed every question tied to the entry and wrote the
    #: ENTRY's resolution on it: 6 open questions with no ruling across the 14 entries
    #: about to be closed that day. A question tied by an `also tracked as` note and
    #: carrying no ruling is LEFT OPEN and NAMED in the record; the entry's own ticket is
    #: closed as before, whatever its kind.
    held = [t for t in tickets if getattr(t, "kind", "") == "qs"
            and getattr(t, "task_ref", "") != ident
            and not (getattr(t, "ruled", "") or "").strip()]
    tickets = [t for t in tickets if t not in held]
    rec["questions_left_open"] = [getattr(t, "tid", "?") for t in held]
    rec["tickets"] = [getattr(t, "tid", "?") for t in tickets]
    rec["detail_removed"] = [k for k in (f"task:{ident}", ident)]

    #: ★ EVERYTHING THAT CAN BE KNOWN TO STOP THE CLOSE IS ASKED BEFORE THE FIRST WRITE,
    #: 2026-12-24. "All 3 surfaces, or none" was not what happened. The marker was written
    #: first, so a blank `--verification` -- the command line's own default -- left the
    #: entry DONE with its tickets open and its text unmoved, and the same close given
    #: again was refused as "already DONE"; an unreadable detail file left 2 of the 3
    #: changed. Evidence the suite does not run was written under DONE, to be refused by
    #: the board afterwards -- attempt 2 in this file's own docstring -- so the rule's own
    #: function is called here and not a copy of it. And an archived copy saying what the
    #: live text does not was written over, which lost it.
    why_not = evidence_objections(
        ident, tuple(x.strip() for x in evidence.split(",") if x.strip()), root=REPO)
    if tickets and not verification.strip():
        why_not.append(f"{len(tickets)} ticket(s) would be closed and the register closes "
                       f"none without a verification; give --verification")
    try:
        d0 = json.loads(DETAIL.read_text(encoding="utf-8"))
        kept = d0.get("_archived_authored_detail", {})
        for k in (f"task:{ident}", ident):
            if k in d0 and k in kept and _only_in_the_earlier(kept[k], d0[k]):
                why_not.append(
                    f"{DETAIL.name} already holds an archived {k} that says what the live "
                    f"one does not ({_only_in_the_earlier(kept[k], d0[k])}); merge the 2 "
                    f"by hand")
    except Exception as exc:                                 # noqa: BLE001
        why_not.append(f"{DETAIL.name} cannot be read: {type(exc).__name__}: {exc}")

    if dry_run:
        rec["apply_would_refuse"] = why_not
        return rec
    if why_not:
        rec["refused"] = "; ".join(why_not) + ". NOTHING WAS CHANGED."
        return rec
'''),
    # ── the list write puts the file back if it cannot finish ───────────────────────
    ('''    # 1. the marker
    LIST.write_text(text[:m.start()] + new_marker + text[m.end():])
''', '''    # 1. the marker
    #
    #: ★ A WRITE THAT CANNOT FINISH PUTS THE FILE BACK, 2026-12-24. Opening a file to
    #: write it empties it first, so a write that failed part-way -- a full disk, Ctrl-C
    #: -- left the list cut short. Measured in a made-up project with a ceiling on file
    #: size. A kill that no handler sees (SIGKILL, loss of power) is NOT covered by this.
    try:
        LIST.write_bytes((text[:m.start()] + new_marker + text[m.end():]).encode("utf-8"))
    except BaseException:
        LIST.write_bytes(whole)
        raise
'''),
    # ── and so does the detail write ────────────────────────────────────────────────
    ('''        d = json.loads(DETAIL.read_text(encoding="utf-8"))
        moved = [k for k in (f"task:{ident}", ident) if k in d]
        for k in moved:
            d.setdefault("_archived_authored_detail", {})[k] = d.pop(k)
        DETAIL.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\\n",
                          encoding="utf-8")
        rec["detail_removed"] = moved
''', '''        was = DETAIL.read_bytes()
        d = json.loads(was.decode("utf-8"))
        moved = [k for k in (f"task:{ident}", ident) if k in d]
        for k in moved:
            d.setdefault("_archived_authored_detail", {})[k] = d.pop(k)
        try:
            DETAIL.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\\n",
                              encoding="utf-8")
        except BaseException:          # as for the list: the file as it was, not a cut one
            DETAIL.write_bytes(was)
            raise
        rec["detail_removed"] = moved
'''),
    # ── a dry run that knows the apply would be refused does not end 0 ──────────────
    ('''    return 2 if rec["refused"] else 0
''', '''    return 2 if rec["refused"] or rec.get("apply_would_refuse") else 0
'''),
]

src = ORIG.read_text(encoding="utf-8")
for old, new in EDITS:
    assert src.count(old) == 1, f"this must match exactly once and matches {src.count(old)}: {old[:70]!r}"
    src = src.replace(old, new)
if "--print" in sys.argv:
    sys.stdout.write(src)
else:
    TOOL.write_text(src, encoding="utf-8")
    print(f"wrote {TOOL.relative_to(REPO)}: {len(src.splitlines())} lines "
          f"({len(ORIG.read_text(encoding='utf-8').splitlines())} before)")
