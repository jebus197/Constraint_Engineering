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
★ IT WRITES NOTHING UNLESS ASKED. `--write` is OFF by default, added 2026-11-29
as entry B285 A GUARD ON THE COMMIT BOARD REWRITES 2 LIVE VERSIONED FILES. This
producer is named in the executed set of
`bench/tests/test_the_new_producers_actually_execute_2026-11-26.py`, which runs it
BARE on every commit board -- so before this flag existed, the board mutated 2
tracked files while judging the tree that holds them, which is
`feedback_a_guard_can_write_to_the_live_file_it_guards_2026-11-24`. Measured by
`scripts/a_guard_rewrites_two_live_files_2026-11-27.py`: 2 tracked files changed
on a bare run, one of them minted new, and at 46 commit-days in 60 that is
87.61 MiB of new versioned blobs per 60 days. The single real write now happens
once per commit in `hooks/pre-commit` STAGE 0, above the Desktop mirror refresh,
and the paths it wrote are printed as `STAGE:` lines for the hook to re-stage.
`--out-dir` sends both files elsewhere, so a test can exercise the write path
without touching the repository.

With `--write`, it writes 2 files and TOUCHES THE LIVE LIST NOT AT ALL:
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
import datetime, importlib.util, pathlib, re, sys

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c)); break
from _cli_help import answer_help  # noqa: E402
#: ★ `takes_no_arguments=False` BECAUSE THIS SCRIPT NOW HAS 2 FLAGS, and the
#: helper's own default refuses them before `main()` is ever reached. That
#: switch is the project's existing seam for this exact case -- first used by
#: `scripts/escalation_paths_2026-09-11.py` when it gained `--whole-archive` --
#: so it is USED rather than re-spelled. The refusal it turns off is
#: REINSTATED in `main()` below, because a script that accepts an unknown flag
#: and ignores it is the no-op defect `_cli_help`'s own docstring names.
answer_help(__doc__, __file__, takes_no_arguments=False)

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


def main(argv: list[str] | None = None) -> int:
    #: ★ NO argparse HERE, DELIBERATELY. `answer_help` above already owns
    #: `--help`, and handing argparse the same flag gives 2 answers to 1
    #: question. 2 flags, read positionally, is the simplest sufficient form.
    args = list(sys.argv[1:] if argv is None else argv)
    write = "--write" in args
    out_dir = None
    if "--out-dir" in args:
        i = args.index("--out-dir")
        if i + 1 >= len(args):
            print("--out-dir needs a directory", file=sys.stderr)
            return 2
        out_dir = pathlib.Path(args[i + 1]).expanduser().resolve()
        out_dir.mkdir(parents=True, exist_ok=True)
        del args[i:i + 2]
        #: An explicit --out-dir is a request to write somewhere; refusing to
        #: write to it would make the flag inert, which is the unreached-addition
        #: half of the additive standard.
        write = True
    unknown = [a for a in args if a != "--write"]
    if unknown:
        print(f"unrecognised argument(s): {' '.join(unknown)}", file=sys.stderr)
        print("usage: --write (write the 2 files) | --out-dir DIR (write them "
              "elsewhere) | no flags (dry run)", file=sys.stderr)
        return 2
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
        #: THE PRIMARY TICKET is the one whose TITLE NAMES THIS ENTRY, and only
        #: failing that the oldest by kind-then-hash. Determinism is preserved --
        #: both keys are total orders over a fixed set -- and the original reason
        #: for the hash order stands: picking "the first found" would reorder with
        #: the store's iteration order, which has already made one measurement in
        #: this project non-deterministic.
        #:
        #: ★ WHY IDENTITY HAD TO BEAT STABILITY HERE, measured 2026-12-08.
        #: 451 entries have more than 1 claiming ticket and 31 of them rendered a
        #: ticket whose title belongs to a DIFFERENT subject -- 0.068736, Wilson
        #: [0.048844, 0.095913], Clopper-Pearson [0.047177, 0.096149], and 2
        #: independent predicates agree on the 31. ★ THE FIRST FIGURE REPORTED WAS
        #: 111 AND IT WAS MY INSTRUMENT'S ERROR, NOT THE RECORD'S STATE: the
        #: candidate list was taken in STORE order rather than sorted order, so
        #: where several claiming tickets are titled for one entry it counted a
        #: mismatch though the rendered line was already right. Named here because
        #: the wrong figure was reported to the founder with intervals, which is
        #: the shape `a fabricated interval has no cheap check` warns about -- an
        #: interval makes a wrong number look checked. B300, cy's
        #: pause half was never mechanised, rendered beside frx:5869d6f5e92e,
        #: titled "A resume by chunk INDEX skips unverified files when the chunk
        #: size changed", because 5 tickets carry `also tracked as B300` and that
        #: one sorted first. This is the surface the founder reads, and it is the
        #: `an-identifier-never-travels-alone` failure in its worst form: the
        #: descriptor is present and belongs to something else.
        def _names_this_entry(t, ident=e.ident):
            head = (t.title or "").strip()
            return head.startswith(ident + ".") or head.startswith(ident + " ")

        _ordered = sorted(tickets, key=lambda t: (t.kind, t.tid))
        _titled = [t for t in _ordered if _names_this_entry(t)]
        prim = (_titled or _ordered)[0] if tickets else None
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
    one_line = (out_dir / ONE_LINE.name) if out_dir else ONE_LINE
    #: ★ A NEW TIME ALONE IS NOT A NEW LIST, 2026-12-24. The time stands above both
    #: halves, so the file differed after every commit although no entry had changed.
    dated = re.compile(r"^\d\d \w+ \d{4}, \d\d:\d\d \S+\.$", re.M)
    old = one_line.read_text(errors="replace") if one_line.is_file() else ""
    if dated.sub("", old) == dated.sub("", body):
        body = old
    if write:
        one_line.write_text(body)

    stamp = datetime.date.today().isoformat()
    arch_dir = out_dir if out_dir else (REPO / "experimental_notes")
    arch = arch_dir / f"CDSFL_TASK_LIST_SETTLED_ARCHIVE_{stamp}.md"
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
    arch_body = "\n".join(chunks)
    #: ★ THE SAME TEXT UNDER A NEW DATE IS NOT A NEW ARCHIVE, 2026-12-23. This wrote
    #: 2 MB on every day somebody committed; the 4 of 27 November to 1 December do not
    #: differ by a byte below their title. A new file also moves the content that every
    #: chunk of tests is recorded against, so a run paused before midnight and carried
    #: on after it would have started again from its 1st chunk.
    #: 1 entry carries the size of the board as a line for programs. It moves with every
    #: test that is added, so it is left out of the comparison too.
    def prose(text: str) -> list[str]:
        return [line for line in text.splitlines()[1:]
                if not line.startswith("<!-- gate-cost:")]

    newest = max(arch_dir.glob("CDSFL_TASK_LIST_SETTLED_ARCHIVE_*.md"), default=None)
    if newest and prose(newest.read_text(errors="replace")) == prose(arch_body):
        arch = newest
    elif write:
        arch.write_text(arch_body)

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
    #: ★ SIZES FROM THE BYTES IN HAND, NOT FROM `stat()`. A dry run writes
    #: nothing, so `ONE_LINE.stat()` would raise on a clone and `arch.stat()`
    #: would raise on any new date -- and the figure a reader wants is the size
    #: of what WOULD be written, which is exactly `len(body.encode())`. The old
    #: form also measured the file as it was BEFORE this run on any day the
    #: write was a no-op.
    one_bytes = len(body.encode())
    arch_bytes = len(arch_body.encode())
    print(f"  live master list : {live_bytes:>9} bytes = {live_bytes/1048576:.4f} MiB")
    print(f"  1-line render    : {one_bytes:>9} bytes = "
          f"{one_bytes/1048576:.4f} MiB  "
          f"({live_bytes/max(1, one_bytes):.2f}x smaller)")
    print(f"  settled archive  : {arch_bytes:>9} bytes, {archived} entries")
    if nested_made_inert:
        _tot = sum(nested_made_inert.values())
        print(f"  nested verbatim markers made inert : {_tot} across "
              f"{len(nested_made_inert)} entry/entries {sorted(nested_made_inert)[:6]}")
        print("     only the comment delimiter changed; no word of any entry altered")
    print()
    #: ★ `STAGE:` IS A CONTRACT WITH `hooks/pre-commit`, not decoration. The
    #: hook re-stages exactly the paths printed here, so a repair that writes
    #: and does not re-stage cannot ship the unrepaired content -- the defect
    #: the stage-0 ordering comment in that hook records. The archive name
    #: carries today's date, so the hook must learn the path from the run
    #: rather than hold a literal that goes stale at midnight.
    if write:
        for q in (one_line, arch):
            try:
                print(f"  STAGE: {q.relative_to(REPO)}")
            except ValueError:
                print(f"  wrote (outside the repository) {q}")
    else:
        print("  DRY RUN -- nothing written. Re-run with --write, or give")
        print("  --out-dir to write a copy outside the repository.")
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
