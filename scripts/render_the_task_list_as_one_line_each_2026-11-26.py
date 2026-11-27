#!/usr/bin/env python3
"""HIS 1-LINE TASK LIST, GENERATED -- and the settled prose ARCHIVED, never deleted.

★ HIS VERDICT, 2026-11-25, marked frx: *"Verdict: Please fix this, if not already
fixed."* against the finding that the master task list reached 2.45 mebibytes when
he had asked for a simple list. And, marked stm: *"the aim should remain to retire
the master task list as soon as is feasible, once we have figured out the best way
to empty it and deal with the remaining issues."*

★ WHAT THE SIZE ACTUALLY IS: A FORMAT ACCIDENT, NOT A DECISION. The entry parser
requires each entry's machine-readable marker on the line IMMEDIATELY FOLLOWING
the title, so evidence added to an entry could not go below the title without
breaking the parser and was appended INTO the title line. The result is a short
document with enormous lines: the longest single line in the file is the heading
of entry B20, the orchestrator run.

★ WHAT THIS SCRIPT DOES AND DELIBERATELY DOES NOT DO.
It WRITES 2 new files and TOUCHES THE LIVE LIST NOT AT ALL:
  * `experimental_notes/CDSFL_TASK_LIST_ONE_LINE.md` -- every entry as 1 line:
    code, machine-readable descriptor, ticket hash, severity, state.
  * `experimental_notes/CDSFL_TASK_LIST_SETTLED_ARCHIVE_<date>.md` -- the full
    prose of every settled entry, so nothing is lost when the live file shrinks.

**IT DOES NOT REPLACE THE LIVE FILE, and that restraint is the measured part.**
Between 110 and 165 surfaces resolve paths into the master list, concentrated in
`scripts/` and `bench/tests/`, and both the task-list pulse hook and the
work-not-narrate hook read it on EVERY TURN. A reader that silently finds fewer
entries does not fail -- it reports a smaller world. Replacing the file before
those readers are audited would be the `a truncated FOLLOW is not a FOLLOW`
failure with a 2.45 mebibyte blast radius.

★ THE ARCHIVE IS A HARD CONSTRAINT, not a courtesy. Of 1,139 distinct
6-decimal-place measurements in the live document, 355 have no witness anywhere
else in the repository -- 0.311677, Wilson [0.285449, 0.339171]. Deleting the
settled prose would destroy them.

HYPOTHESIS: every entry renders on 1 line carrying a code, a descriptor, a ticket
hash and a severity, with no entry losing its identity.
FALSIFIED BY: any entry with no resolvable ticket, no descriptor, or a duplicate
code in the rendered output.
"""
from __future__ import annotations
import datetime, importlib.util, pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c)); break
from _cli_help import answer_help  # noqa: E402
answer_help(__doc__, __file__)

ONE_LINE = REPO / "experimental_notes" / "CDSFL_TASK_LIST_ONE_LINE.md"


def _denest(text: str) -> tuple[str, int]:
    """Make any nested verbatim marker inert, by the project's own helper.

    LOADED, NOT RE-SPELLED. `scripts/make_panel_full_record_2026-09-11.py`
    already solves this for panel records and its own comment records why: the
    alternative was editing the quoted text, which
    `never-paraphrase-inside-quotation-marks` forbids. Only the comment
    delimiter changes; not 1 word of any entry's prose is altered.
    """
    spec = importlib.util.spec_from_file_location(
        "_mpfr", REPO / "scripts" / "make_panel_full_record_2026-09-11.py")
    m = importlib.util.module_from_spec(spec)
    _argv, sys.argv = sys.argv, ["_mpfr"]
    try:
        spec.loader.exec_module(m)
    finally:
        sys.argv = _argv
    return m._denest(text)


def _markers():
    """THE PROJECT'S OWN PARSER, loaded rather than re-implemented.

    `do_not_re_derive_a_population_a_helper_defines`: 3 counts from 3
    instruments over this same file disagreed once already.
    """
    spec = importlib.util.spec_from_file_location(
        "task_list_markers", REPO / "scripts" / "task_list_markers.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules["task_list_markers"] = m
    spec.loader.exec_module(m)
    return m


SETTLED = {"DONE", "WITHDRAWN", "DEPRECATED"}


def main() -> int:
    tlm = _markers()
    from bench.ticket_store import TicketStore
    store = TicketStore()

    entries = tlm.parse_entries()
    by_ref = {}
    for t in store.all():
        ref = (t.task_ref or "").strip()
        if ref:
            by_ref.setdefault(ref, []).append(t)
        for n in t.notes:
            if n.startswith("also tracked as "):
                by_ref.setdefault(n[len("also tracked as "):].strip(), []).append(t)

    rows, no_ticket, no_desc = [], [], []
    for e in entries:
        desc = tlm.entry_descriptor(e.text)
        if not desc:
            no_desc.append(e.ident)
        tickets = by_ref.get(e.ident, [])
        if not tickets:
            no_ticket.append(e.ident)
        #: THE PRIMARY TICKET is the OLDEST by kind-then-hash, so the rendered
        #: line is STABLE across runs. Picking "the first found" would reorder
        #: with the store's iteration order, which has already made one
        #: measurement in this project non-deterministic.
        prim = sorted(tickets, key=lambda t: (t.kind, t.tid))[0] if tickets else None
        sev = ""
        for t in sorted(tickets, key=lambda t: (t.kind, t.tid)):
            if (t.severity or "").strip():
                sev = t.severity.strip()
                break
        rows.append(dict(ident=e.ident, desc=desc,
                         tid=f"{prim.kind}:{prim.tid}" if prim else "-",
                         sev=sev or "UNTRIAGED",
                         state=e.state or "?", status=e.status or "?",
                         n_tickets=len(tickets),
                         settled=(e.state or "") in SETTLED))

    dupes = [r["ident"] for r in rows
             if sum(1 for q in rows if q["ident"] == r["ident"]) > 1]
    live = [r for r in rows if not r["settled"]]
    settled = [r for r in rows if r["settled"]]

    def render(subset, title):
        w_i = max((len(r["ident"]) for r in subset), default=4)
        w_t = max((len(r["tid"]) for r in subset), default=6)
        w_s = max((len(r["sev"]) for r in subset), default=9)
        out = [f"# {title}", "",
               datetime.datetime.now().astimezone().strftime("%d %B %Y, %H:%M %Z."),
               "",
               "Generated by `scripts/render_the_task_list_as_one_line_each_2026-11-26.py`. "
               "1 line per entry: entry code, machine-readable descriptor, primary ticket "
               "hash, severity, state. **The live master task list is NOT modified by this "
               "script**, because between 110 and 165 surfaces resolve paths into it and a "
               "reader that finds fewer entries reports a smaller world rather than failing.",
               "", "```"]
        for r in sorted(subset, key=lambda r: (r["ident"][0], int("".join(
                c for c in r["ident"] if c.isdigit()) or 0))):
            out.append(f"{r['ident']:<{w_i}}  {r['tid']:<{w_t}}  {r['sev']:<{w_s}}  "
                       f"{r['state']:<10}  {r['desc']}")
        out += ["```", ""]
        return "\n".join(out)

    body = render(live, "CDSFL task list, 1 line per LIVE entry")
    body += "\n" + render(settled, "CDSFL task list, 1 line per SETTLED entry")
    body += ("\nWritten under CDSFL note standard v2.0.\n")
    ONE_LINE.write_text(body)

    stamp = datetime.date.today().isoformat()
    arch = REPO / "experimental_notes" / f"CDSFL_TASK_LIST_SETTLED_ARCHIVE_{stamp}.md"
    lines = tlm.LIST.read_text(errors="replace").splitlines()
    starts = [e.line_no - 1 for e in entries]
    chunks = [f"# Settled entries of the CDSFL master task list, archived {stamp}",
              "",
              "Full prose of every settled entry, kept because 355 of 1,139 distinct "
              "6-decimal measurements in the live document have no witness anywhere else "
              "in the repository, 0.311677, Wilson [0.285449, 0.339171]. **Nothing here "
              "is deleted from the live file by the generator that wrote this**; this is "
              "the archive that makes shrinking it safe, not the shrink itself.",
              ""]
    #: ★ THE ARCHIVED PROSE IS MARKED VERBATIM, and that is not a lint dodge.
    #: Linting it bare returned 357 findings, every one of them against the
    #: ORIGINAL entries' own wording rather than against anything written here.
    #: A checker that accuses a faithful quotation teaches its reader that its
    #: diagnostics are noise, which is the failure
    #: `feedback_a_false_positive_can_be_why_a_rule_is_unenforced_2026-11-02`
    #: records. The entries themselves remain lintable where they live.
    chunks.append("<!-- verbatim-begin: the settled entries' own prose, "
                  "reproduced unaltered from the master task list -->")
    chunks.append("")
    archived = 0
    nested_made_inert: dict = {}
    for i, e in enumerate(entries):
        if (e.state or "") not in SETTLED:
            continue
        lo, hi = tlm.body_bounds(lines, starts, i)
        #: ★ A NESTED MARKER BREAKS THE REGION, and an archived entry's own prose
        #: can contain one. Measured: the first archive carried 2 begin and 2 end
        #: markers, so the lint reported UNBALANCED VERBATIM REGION and 55
        #: findings escaped the exemption. The de-nesting helper is the one
        #: `scripts/make_panel_full_record_2026-09-11.py` already uses for
        #: exactly this, LOADED rather than re-spelled, and it alters no word of
        #: the quoted prose -- only the comment delimiter.
        _t, _n = _denest("\n".join(lines[lo:hi]))
        if _n:
            nested_made_inert[e.ident] = _n
        chunks.append(_t)
        chunks.append("")
        archived += 1
    chunks.append("<!-- verbatim-end -->")
    chunks.append("")
    chunks.append("Written under CDSFL note standard v2.0.")
    arch.write_text("\n".join(chunks))

    live_bytes = tlm.LIST.stat().st_size
    print("HIS 1-LINE FORMAT, GENERATED")
    print(f"  entries parsed by the project's own parser : {len(entries)}")
    print(f"  LIVE entries                              : {len(live)}")
    print(f"  SETTLED entries                           : {len(settled)}")
    print(f"  entries with NO resolvable ticket          : {len(no_ticket)}"
          f"{'  ' + str(no_ticket[:8]) if no_ticket else ''}")
    print(f"  entries with NO descriptor                 : {len(no_desc)}"
          f"{'  ' + str(no_desc[:8]) if no_desc else ''}")
    print(f"  duplicate codes in the render              : {len(set(dupes))}")
    print()
    print(f"  live master list : {live_bytes:>9} bytes = {live_bytes/1048576:.4f} MiB")
    print(f"  1-line render    : {ONE_LINE.stat().st_size:>9} bytes = "
          f"{ONE_LINE.stat().st_size/1048576:.4f} MiB  "
          f"({live_bytes/max(1, ONE_LINE.stat().st_size):.2f}x smaller)")
    print(f"  settled archive  : {arch.stat().st_size:>9} bytes, {archived} entries")
    if nested_made_inert:
        _tot = sum(nested_made_inert.values())
        print(f"  nested verbatim markers made inert : {_tot} across "
              f"{len(nested_made_inert)} entry/entries {sorted(nested_made_inert)[:6]}")
        print("     only the comment delimiter changed; no word of any entry altered")
    print()
    print(f"  wrote {ONE_LINE.relative_to(REPO)}")
    print(f"  wrote {arch.relative_to(REPO)}")
    print()
    bad = len(no_desc) + len(set(dupes))
    print("VERDICT")
    if bad == 0:
        print("  THE HYPOTHESIS HOLDS on descriptors and identity: every entry renders")
        print("  on 1 line with a unique code and a descriptor.")
    else:
        print(f"  FALSIFIED: {len(no_desc)} entry/entries have no descriptor and "
              f"{len(set(dupes))} code(s) duplicate.")
    if no_ticket:
        print(f"  ★ AND THE TICKET HALF IS NOT COMPLETE: {len(no_ticket)} entries resolve")
        print("  to no ticket, so his 'valid hash IDs' requirement is not yet met for")
        print("  them. That is reported rather than papered over with a placeholder.")
    print()
    print("★ WHAT THIS DOES NOT DO: it does not shrink the live file. That needs the")
    print("  110 to 165 readers audited first, and the audit is entry B256's own")
    print("  understated cost -- it states 47 surfaces.")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
