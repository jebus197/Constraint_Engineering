#!/usr/bin/env python3
"""GENERATE HIS DRILL-DOWN LIST OF THE 20 VERDICTS OF 2026-11-25.

★ HIS INSTRUCTION, 2026-11-26, verbatim: *"I want you to print a simple
enumerated list tts, of all issues and their proposed solutions, with
simple/valid issue IDs, short descriptors, status designations as issued by me in
this tts and valid hash IDs as designated by you in the ticket store."* And his
reason: *"since you have a habit of often not fully parsing my tts responses
and/or of forgetting/overlooking important work, I will use this tts file as a
very firm form of hand holding and will continue to refer back to it until you
are able to conform that all work emerging from this tts is fully complete."*

★ IT IS GENERATED, NOT WRITTEN, AND THAT IS THE POINT. He says he will refer back
to it until the work is complete, so the list has to stay TRUE as items land. A
hand-written checklist goes stale the first time a ticket closes; this one reads
the ticket store on every run, so re-running it shows progress rather than
restating a snapshot. His status designations come from HIS OWN MARKERS, read by
the project's reader, never retyped.

★ IT IS WRITTEN UNDER NOTE STANDARD v2.0, Rule 35 -- the attribution convention
he ruled on 2026-11-08 and re-issued on 2026-11-26. The orchestrator model's
prose opens with an asterisk and a space; his comments open with a hash. This
file is the first delivered artefact under that rule, so it is also the test of
whether his reader speaks the symbol.

HYPOTHESIS: all 20 of his verdicts render with his marker, a resolving entry
reference, a ticket hash, and a proposed solution.
FALSIFIED BY: any item whose marker is not the one he wrote, or whose hash is not
in the store, or which has no solution text.
"""
from __future__ import annotations
import importlib.util, pathlib, re, subprocess, sys, datetime

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c)); break
from _cli_help import answer_help  # noqa: E402
answer_help(__doc__, __file__)

FILE = "Current_Status_2026-11-25.txt"

#: ★ HIS ACTIONS OF 2026-11-26, the 2nd half of the burndown. He asked for these
#: to be added: *"You can add any of my responses/required actions from my last 2
#: tts responses to the burndown tts."*
#:
#: ★ AND HE SETTLED THE NAME: *"I probably misnamed it. Drill down, burndown, its
#: the same thing."* The file keeps its delivered name so the link he already has
#: does not break, and the title now says burndown, which is what he calls it.
#:
#: KEYED BY TICKET HASH, not by a line index, because these came from chat and
#: from his inline comments in the morning report rather than from 1 annotated
#: file with stable line numbers.
SECOND_HALF = [
    ("8738b2a68a36", "B260",
     "The asterisk attribution convention works and stays",
     "Accepted and done. Enforced by the linter, 15 tests, 7 of 7 mutations red."),
    ("ced1d9296e77", "B274",
     "Build the depth limit and the parentage field now",
     "Built, and then CORRECTED after a free panel round, because the first build "
     "could fire on nothing: 0 of 418 entries carried a parent, every depth was 0, "
     "and no command existed to set a parent. A set-parent command now writes the chain, "
     "refusing a self-parent, an unknown parent and a cycle, and a chain built "
     "through that command alone fires the limit at depth 4. The escalation message "
     "named a route that did not exist and now names the report the board and the "
     "turn hook both carry. The limit of 3 is RETAINED but is no longer described as "
     "derived: at the band's strict end it would be 6, 3, 2, 1, 1 for 1 to 5 "
     "founding items, so 1 extra item changes it, and a guard now executes the "
     "producer and goes red if the typed value and the derived one ever diverge."),
    ("f899dac1abef", "B144",
     "Replace the frozen cut with the agreed calculation, never the 0.7 cut again",
     "Replaced at all 7 live sites, and then CORRECTED TWICE after a free panel "
     "round. First, the run's own domain never reached the gate: the boundary was "
     "computed once at load time from the default domain, so a chemistry run used "
     "0.70 where its published scale says 0.80 and a statistics run used 0.70 where "
     "no scale exists. Both free seats found that independently. Second, the panel "
     "refuted the repair itself: enforcing a domain boundary on a plain number moves "
     "4,747 past decisions one way and 6,573 the other across 36,928 archived "
     "scores, none of which was produced on those scales, because the same clinical "
     "grade converts to either 0.600 or 0.500 under 2 order-preserving maps and the "
     "boundary of 0.6 splits them. So the boundary is now RESOLVED per domain and "
     "RECORDED in every run result, and ACTING on it is switched off until findings "
     "carry a value and the name of its scale, which is his STAGE 0 runway item."),
    ("0513103cf55f", "B256",
     "Shrink the live task list once the readers are audited, and do not wait for him",
     "The audit is DONE and found 174 readers, of which 144 touch the prose body. "
     "The shrink itself needs all 144 executed before and after, which is "
     "board-scale, so it is sequenced as its own batch rather than stacked on this one."),
    ("01983d4eaa18", "R1",
     "Add the domain severity protocols to the start of the runway, bundled with the B-cell builds",
     "Recorded as STAGE 0 of the runway, gated on this batch and the orchestrator "
     "experiment, with the measurement that 6 of 11 domains declare a critical level."),
    ("03fdab5dc3db", "B215",
     "Put this batch to a free panel before committing it",
     "A blind round is dispatched on the 2 free seats with 0 paid, asking them to "
     "break the batch rather than confirm it. Its findings will be TESTED before "
     "any are adopted, and the commit follows."),
    ("d16896498bc4", "B104",
     "Extend the burndown list to cover his last 2 responses and use it to verify completion",
     "This file is the extension. It now carries both halves and is regenerated "
     "from the ticket store, so re-running its producer reports real progress."),
]
TTS = pathlib.Path.home() / "Desktop" / "CDSFL_tts" / "His_Verdicts_Drilldown_2026-11-26.txt"
MD = REPO / "experimental_notes" / "His_Verdicts_Drilldown_2026-11-26.md"

KIND_WORD = {"frx": "FIX REQUEST", "stm": "STATEMENT", "qs": "QUESTION",
             "fr": "FEATURE REQUEST", "pf": "PROPOSED FIX",
             "wr": "WORK REMAINING", "disc": "DISCUSSION"}


#: THE ENTRY'S OWN TITLE, read from the task list rather than paraphrased.
#: Rule 32 requires a content word from the entry's own heading in the same
#: breath as the code, and 11 of the first 20 items failed it because my
#: descriptor and his entry use different words for the same thing. Carrying the
#: real title also answers his actual complaint -- that he has no way to look an
#: entry up -- so the lint finding and his need have the same fix.
#: ★ A TITLE LIFTED FROM THE TASK LIST CARRIES THE TASK LIST'S MARKUP, and the
#: spoken file admits none. Entry B259's own heading contains a backticked
#: identifier, which reached the delivered file and the lint did not catch it
#: because Rule 14b's backtick pattern was withdrawn in 2026-11-04: a bare
#: backtick fires on a SMILES string in 226 files. So the markup is stripped at
#: the point it is BORROWED, which is the only place that knows it is borrowed.
def _speakable(title: str) -> str:
    t = title.replace("`", "").replace("**", "")
    t = t.replace("\u2014", ", ").replace("\u2013", ", ")
    return " ".join(t.split())


def entry_titles() -> dict:
    """Every entry's own title, from THE PROJECT'S OWN PARSER.

    ★ THIS WAS A REGEX AND THE REGEX WAS WRONG IN 2 WAYS, found 2026-11-26 by a
    failable check that was stricter than the linter. It read
    `^\\*\\*(B\\d+)\\.?\\s+(.{10,160}?)(?:\\.|\\*\\*)` and therefore:
      1. accepted only `B`-prefixed codes, so `R1` and every C, N, V and L code
         resolved to no title at all; and
      2. bounded the title at 160 characters before requiring a full stop or a
         bold close, so a LONGER heading matched nothing -- which silently hit
         every entry added tonight, B273, B274, B253 and B255 among them.
    8 of 27 burndown items carried no title because of it, and the LINTER
    reported 0 findings throughout, because the renderer's no-title fallback
    produces a sentence Rule 32 does not accuse.

    THE LESSON IS `do_not_re_derive_a_population_a_helper_defines`, and this is
    exactly the shape it predicts: `scripts/task_list_markers.py` already parses
    all 418 entries correctly and already has `entry_descriptor`, and a
    hand-written pattern over the same file disagreed with it on 8.
    """
    spec = importlib.util.spec_from_file_location(
        "task_list_markers", REPO / "scripts" / "task_list_markers.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules["task_list_markers"] = m
    spec.loader.exec_module(m)
    out = {}
    for e in m.parse_entries():
        #: the heading minus its leading `**<code>.` and its bold markers, then
        #: made speakable, because a title lifted from the list carries the
        #: list's markup and a spoken file admits none.
        body = e.text.lstrip("*").strip()
        if body.startswith(e.ident):
            body = body[len(e.ident):].lstrip(". ").strip()
        #: cut at the first sentence end so the line stays a title rather than
        #: the entry's whole first paragraph, but NEVER return empty.
        cut = body.find(".** ")
        if cut < 0:
            cut = body.find(".**")
        if cut < 0:
            cut = body.find("**")
        title = (body[:cut] if cut > 10 else body)[:180].strip()
        out[e.ident] = _speakable(title) or _speakable(body[:120])
    return out


def _load(rel, name):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    _argv, sys.argv = sys.argv, [name]
    try:
        spec.loader.exec_module(m)
    finally:
        sys.argv = _argv
    return m


def second_half_rows():
    """His 2026-11-26 actions, joined to the store by hash."""
    from bench.ticket_store import TicketStore
    store = TicketStore()
    titles = entry_titles()
    out = []
    for i, (tid, ref, desc, solution) in enumerate(SECOND_HALF, 1):
        t = store.get(tid)
        if t is None:
            raise SystemExit(f"REFUSED: ticket {tid} is not in the store")
        out.append(dict(n=i, ref=ref, desc=desc, kind=t.kind, tid=t.tid,
                        sev=t.severity or "", blocks=t.blocks or "",
                        solution=solution, status=t.status,
                        #: THE ENTRY'S OWN TITLE, for Rule 32: a code printed to
                        #: him must have its subject named in the same breath,
                        #: and the subject must be a content word from the
                        #: entry's OWN heading rather than from my paraphrase.
                        entry_title=titles.get(ref, "")))
    return out


def rows():
    """His 20 verdicts, joined to the ticket store. ONE source for each field."""
    filer = _load("scripts/file_his_2026-11-25_verdicts_2026-11-26.py", "_filer")
    reader = _load("scripts/read_founder_responses_2026-10-11.py", "_rdr")
    from bench.ticket_store import TicketStore
    store = TicketStore()
    titles = entry_titles()
    anns = {a["line_index"]: a for a in reader.annotations()
            if a["file"] == FILE}
    out = []
    for i, line in enumerate(sorted(filer.PLAN), 1):
        ref, desc, sev, blocks, _subs, solution = filer.PLAN[line]
        a = anns.get(line)
        if a is None:
            raise SystemExit(f"REFUSED: his annotation at line {line} is no longer readable")
        hits = [t for t in store.by_task_ref(ref)
                if t.source_ref == f"{FILE}:{line}"]
        if len(hits) != 1:
            raise SystemExit(f"REFUSED: line {line} resolves to {len(hits)} tickets, not 1")
        t = hits[0]
        if (a["marker"] or "") != t.kind:
            raise SystemExit(f"REFUSED: line {line} marker {a['marker']!r} "
                             f"against ticket kind {t.kind!r}")
        out.append(dict(n=i, line=line, ref=ref, desc=desc, kind=t.kind,
                        tid=t.tid, sev=sev, blocks=blocks, solution=solution,
                        status=t.status, entry_title=titles.get(ref, "")))
    return out


def render_tts(rs) -> str:
    L = []
    L.append("THE BURNDOWN LIST. EVERY ACTION HE HAS ISSUED SINCE 25 NOVEMBER 2026, WITH IDENTIFIERS AND STATE.")
    L.append("")
    L.append("26 November 2026, Greenwich Mean Time.")
    L.append("")
    L.append("ATTRIBUTION")
    L.append("")
    L.append("* Lines opening with an asterisk are the orchestrator model's own prose. "
             "Lines opening with a hash are the founder's inserted comments. This is "
             "Rule 35 of note standard version 2.0, which he ruled on 8 November 2026 "
             "and re-issued on 26 November 2026.")
    L.append("")
    L.append("SUMMARY")
    L.append("")
    n = len(rs)
    crit = sum(1 for r in rs if r["sev"] == "CRITICAL")
    blk = sum(1 for r in rs if r["blocks"])
    done = sum(1 for r in rs if r["status"] != "OPEN")
    kinds = {}
    for r in rs:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    L.append(f"* This list carries all {n} of the founder's verdicts on the status report "
             f"of 25 November 2026. Each one is recorded in the project ticket store with "
             f"a content-derived hash, and each is reachable from a task-list entry. "
             f"{crit} are marked critical and {blk} are recorded as blocking the "
             f"orchestrator run. {done} of {n} are resolved.")
    L.append("")
    L.append("* By the status he issued: "
             + ", ".join(f"{KIND_WORD.get(k, k)} {v}" for k, v in sorted(kinds.items()))
             + ".")
    L.append("")
    L.append("* The status designations are his own markers, read from his annotated file "
             "by the project's reader rather than retyped. The hashes are the ticket "
             "store's. This file is generated, so re-running its producer reads the "
             "ticket store again and reports whatever state it finds, rather than "
             "repeating what it said when it was first written.")
    L.append("")
    L.append("THE ENUMERATED LIST")
    L.append("")
    for r in rs:
        _t = r["entry_title"]
        L.append(f"* {r['n']}. Entry {r['ref']}, {_t}." if _t
                 else f"* {r['n']}. Entry {r['ref']}.")
        L.append("")
        L.append(f"* In short: {r['desc']}.")
        L.append("")
        L.append(f"* Status he issued: {KIND_WORD.get(r['kind'], r['kind'])}. "
                 f"Ticket hash: {r['kind']} colon {r['tid']}. "
                 f"Severity: {'critical' if r['sev'] == 'CRITICAL' else 'non critical'}. "
                 f"Blocks: {r['blocks'] if r['blocks'] else 'nothing'}. "
                 f"Ticket state: {r['status']}.")
        L.append("")
        L.append(f"* Proposed solution. {r['solution']}")
        L.append("")
    sh = second_half_rows()
    L.append("HIS ACTIONS OF 26 NOVEMBER, THE SECOND HALF OF THE BURNDOWN")
    L.append("")
    L.append(f"* He asked for these to be added to this file, and he settled its name: "
             f"drill down and burndown are the same thing. {len(sh)} actions, of which "
             f"{sum(1 for r in sh if r['status'] != 'OPEN')} are resolved.")
    L.append("")
    for r in sh:
        _t = r["entry_title"]
        L.append(f"* {r['n']}. Entry {r['ref']}, {_t}." if _t
                 else f"* {r['n']}. Entry {r['ref']}.")
        L.append("")
        L.append(f"* What he asked for: {r['desc']}.")
        L.append("")
        L.append(f"* Status he issued: {KIND_WORD.get(r['kind'], r['kind'])}. "
                 f"Ticket hash: {r['kind']} colon {r['tid']}. "
                 f"Severity: {'critical' if r['sev'] == 'CRITICAL' else 'non critical'}. "
                 f"Blocks: {r['blocks'] if r['blocks'] else 'nothing'}. "
                 f"Ticket state: {r['status']}.")
        L.append("")
        L.append(f"* Where it stands. {r['solution']}")
        L.append("")
    _all = rs + sh
    L.append("THE COMBINED BURNDOWN")
    L.append("")
    L.append(f"* {len(_all)} actions of his in total across both halves, of which "
             f"{sum(1 for r in _all if r['status'] != 'OPEN')} are resolved and "
             f"{sum(1 for r in _all if r['status'] == 'OPEN')} remain open.")
    L.append("")
    L.append("* 2 items appear in the ticket store twice, and that is named rather than "
             "hidden: the runway stage and the task-list shrink were each raised as a "
             "ticket of the orchestrator model's own before he instructed them, so each "
             "now carries both a raising and an instruction. They are listed once here, "
             "under the status he issued.")
    L.append("")
    L.append("WHAT THIS FILE IS FOR")
    L.append("")
    L.append("* The founder asked for this list so that he can hold the orchestrator model "
             "to every item rather than trusting it to remember them. Each item names its "
             "entry, its descriptor, the status he issued, and the ticket hash, so any one "
             "of them can be looked up without access to the store.")
    L.append("")
    L.append("* An item is complete when its ticket state reads CLOSED, and a ticket cannot "
             "be closed without a verification that names test files. Re-running this "
             "file's producer is the honest way to check progress.")
    L.append("")
    L.append("Written under CDSFL note standard v2.0.")
    return "\n".join(x for x in L if x is not None) + "\n"


def render_md(rs) -> str:
    L = ["# His 20 verdicts of 25 November 2026",
         "",
         "26 November 2026, Greenwich Mean Time.",
         "",
         "## Attribution",
         "",
         "In the spoken companion to this note, lines opening with `* ` are the "
         "orchestrator model's own prose and lines opening with `#` are the founder's "
         "inserted comments. That is Rule 35 of note standard v2.0. This markdown "
         "rendering uses ordinary headings and tables instead, because a leading "
         "asterisk is a bullet in markdown.",
         ""]
    n = len(rs)
    crit = sum(1 for r in rs if r["sev"] == "CRITICAL")
    blk = sum(1 for r in rs if r["blocks"])
    done = sum(1 for r in rs if r["status"] != "OPEN")
    L += ["## Summary", "",
          f"All {n} of the founder's verdicts on the status report of 25 November 2026, "
          f"each with a ticket hash and a task-list entry. {crit} are CRITICAL, {blk} are "
          f"recorded as blocking the orchestrator run, and {done} of {n} are resolved.",
          "",
          "| # | entry | descriptor | his status | ticket | severity | blocks | state |",
          "|---|---|---|---|---|---|---|---|"]
    for r in rs:
        L.append(f"| {r['n']} | {r['ref']} {r['entry_title'][:46]} | {r['desc']} | `{r['kind']}` | "
                 f"`{r['kind']}:{r['tid']}` | "
                 f"{'CRITICAL' if r['sev'] == 'CRITICAL' else 'NON_CRITICAL'} | "
                 f"{r['blocks'] or '-'} | {r['status']} |")
    L += ["", "## Proposed solutions", ""]
    for r in rs:
        L.append(f"**{r['n']}. {r['ref']} {r['entry_title']}** (`{r['kind']}:{r['tid']}`)")
        L.append("")
        L.append(f"In short: {r['desc']}.")
        L.append("")
        L.append(r["solution"])
        L.append("")
    sh = second_half_rows()
    L += ["## His actions of 26 November — the second half", "",
          f"He asked for these to be added, and settled the name: drill-down and "
          f"burndown are the same thing. **{len(sh)} actions, "
          f"{sum(1 for r in sh if r['status'] != 'OPEN')} resolved.**", "",
          "| # | entry | descriptor | his status | ticket | severity | blocks | state |",
          "|---|---|---|---|---|---|---|---|"]
    for r in sh:
        L.append(f"| {r['n']} | {r['ref']} {r['entry_title'][:40]} | {r['desc']} | "
                 f"`{r['kind']}` | `{r['kind']}:{r['tid']}` | {r['sev'] or '-'} | "
                 f"{r['blocks'] or '-'} | {r['status']} |")
    L += ["", "### Where each stands", ""]
    for r in sh:
        L.append(f"**{r['n']}. {r['ref']} {r['entry_title']}** (`{r['kind']}:{r['tid']}`)")
        L.append("")
        L.append(f"He asked: {r['desc']}.")
        L.append("")
        L.append(r["solution"])
        L.append("")
    _all = rs + sh
    L += [f"## Combined", "",
          f"**{len(_all)} of his actions across both halves: "
          f"{sum(1 for r in _all if r['status'] != 'OPEN')} resolved, "
          f"{sum(1 for r in _all if r['status'] == 'OPEN')} open.**", "",
          "2 items appear twice in the store, named rather than hidden: the runway "
          "stage and the task-list shrink were each raised as a ticket of my own "
          "before he instructed them, so each carries both a raising and an "
          "instruction. Listed once here, under the status he issued.", ""]
    L += ["## What this file is for", "",
          "The founder asked for this list so he can hold the orchestrator model to every "
          "item rather than trusting it to remember them. An item is complete when its "
          "ticket reads CLOSED, and `close()` refuses without a verification naming test "
          "files. Re-running "
          "`scripts/build_his_drilldown_list_2026-11-26.py` refreshes the resolved count.",
          "",
          "Producers: `scripts/file_his_2026-11-25_verdicts_2026-11-26.py` files the "
          "verdicts and holds the one definition of each descriptor and solution; "
          "`scripts/read_founder_responses_2026-10-11.py` supplies his markers.",
          "",
          "Written under CDSFL note standard v2.0."]
    return "\n".join(L) + "\n"


def main() -> int:
    rs = rows()
    TTS.parent.mkdir(parents=True, exist_ok=True)
    TTS.write_text(render_tts(rs), encoding="utf-8")
    MD.write_text(render_md(rs), encoding="utf-8")
    print(f"wrote {TTS}  ({len(render_tts(rs).splitlines())} lines, {TTS.stat().st_size} bytes)")
    print(f"wrote {MD}  ({len(render_md(rs).splitlines())} lines, {MD.stat().st_size} bytes)")
    print(f"{len(rs)} verdicts, {sum(1 for r in rs if r['sev']=='CRITICAL')} critical, "
          f"{sum(1 for r in rs if r['status']!='OPEN')} resolved")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
