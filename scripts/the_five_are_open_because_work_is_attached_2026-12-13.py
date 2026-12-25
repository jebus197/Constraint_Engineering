# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'the_unreconciled_count_and_item9_2026-12-13', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5f7149fe3ec37bb1c67ff4cad98b08d4c7eaa0e517f544378908199fb5e79521
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. 1 edit, 2026-12-23: it answers --help.
#!/usr/bin/env python3
# MATERIAL-IMPACT: BLOCKS-B20 -- fix-list item 9, round
# `the_unreconciled_count_and_item9_2026-12-13`, seat `fable`. The register guard is on
# the commit board and red; the remedy on record for it would close a declared B20
# blocker. Measures and dry-runs; writes nothing, and proves that by hash.
"""Item 9: the register is not ahead of the marker on the 5. The 5 are open because work is attached.

THE CLAIM UNDER TEST, from the brief: a ticket's CLOSED means the work is verified, an
entry's DONE means the work is committed, so on an uncommitted batch a ticket may be
legitimately CLOSED while its entry is legitimately OPEN -- and the repair on record
(the `cc2` seat, joint round) is to close the 5 with the sanctioned closer in the
batch's own commit.

WHAT THIS PRODUCER SHOWS, by calling the project's own code rather than re-deriving it:

  1. The 5 disagreements reproduce under the guard's old predicate.
  2. EVERY ONE OF THE 5 CARRIES LIVE WORK. `TicketStore.by_task_ref` -- own reference
     OR an `also tracked as` note -- returns live tickets for each. So the marker
     reads OPEN because work remains, and a commit does not change that.
  3. THE REMEDY ON RECORD IS NOT SAFE. `close_entry` closes every non-terminal ticket
     `by_task_ref` returns. Dry-run, it names the live tickets it would close; CLOSED
     is terminal and `reopen` is founder-only.
  4. THE CELL THE GUARD EXISTS FOR IS EMPTY. 0 entries have a terminal canonical ticket,
     an open marker, and nothing live attached.
  5. THE NARROWED PREDICATE, imported from the guard file itself, reports 0 on the live
     tree and still refuses each constructed contradiction.
  6. NO 3RD STATE IS NEEDED: 'verified, not yet committed' is already the cell
     (state OPEN, status TESTED, canonical ticket LIVE), and it is occupied.

Run:  python3 scripts/the_five_are_open_because_work_is_attached_2026-12-13.py
Prints FALSIFIED for each claim the measurement contradicts. Exit 1 if any is printed.
"""
from __future__ import annotations

import collections
import hashlib
import importlib.util
import pathlib
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
for _p in (str(REPO), str(REPO / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

SURFACES = ("bench/tickets/tickets.jsonl",
            "experimental_notes/CDSFL_MASTER_TASK_LIST.md",
            "experimental_notes/data/morning_report_decisions.json")
GUARD = "bench/tests/test_a_ticket_identity_survives_a_reword_2026-10-17.py"


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def _hashes() -> dict:
    return {s: hashlib.sha256((REPO / s).read_bytes()).hexdigest()[:16] for s in SURFACES}


def main() -> int:
    before = _hashes()
    import task_list_markers as T
    from bench.ticket_store import TicketStore, tid_of, TERMINAL, REJECTED
    H = _load("harvest_item9", "scripts/harvest_tickets_2026-10-17.py")
    CL = _load("closer_item9", "scripts/close_an_entry_2026-11-02.py")
    G = _load("register_guard_item9", GUARD)

    falsified = 0
    store = TicketStore()
    settled = TERMINAL | {REJECTED}
    entries = T.parse_entries(REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md")
    rows = {r["task_ref"]: r for r in H.from_task_list() if r.get("task_ref")}
    canon = {e.ident: store.get(tid_of(rows[e.ident]["kind"], rows[e.ident]["verbatim"], e.ident))
             for e in entries if e.ident in rows}

    # ── 1. the old predicate, written out so the reader can compare ─────────────
    old = [e for e in entries if canon.get(e.ident) is not None
           and (canon[e.ident].status in TERMINAL) != (e.state in ("DONE", "WITHDRAWN"))]
    print(f"1. old predicate (canonical ticket terminal != marker settled): {len(old)} of "
          f"{len(entries)} entries: {[e.ident for e in old]}")
    print(f"     every one is (ticket {sorted({canon[e.ident].status for e in old})}, state "
          f"{sorted({e.state for e in old})}, status {sorted({e.status for e in old})})")

    # ── 2. what is attached to each ─────────────────────────────────────────────
    total = collections.Counter()
    would_close = {}
    for e in old:
        att = [t for t in store.by_task_ref(e.ident)
               if t.status not in settled and t.tid != canon[e.ident].tid]
        via = collections.Counter("own reference" if t.task_ref == e.ident else "alias note"
                                  for t in att)
        print(f"2. {e.ident}: {len(att)} live ticket(s) attached ({dict(via)})")
        for t in att:
            total["live"] += 1
            total["live, not a question"] += t.kind != "qs"
            total["CRITICAL"] += t.severity == "CRITICAL"
            total["CRITICAL, not a question"] += (t.severity == "CRITICAL" and t.kind != "qs")
            total[f"blocks={t.blocks}"] += bool(t.blocks)
            print(f"     {t.kind}:{t.tid} {t.status:9s} severity {t.severity or '-':12s} "
                  f"blocks {t.blocks or '-':4s} {t.title[:64]}")
        # ── 3. the remedy on record, DRY RUN ────────────────────────────────────
        rec = CL.close_entry(e.ident, evidence="dry run", resolution="dry run",
                             verification="dry run", status="COMMITTED", dry_run=True)
        would_close[e.ident] = rec["tickets"]
        if rec["refused"]:
            print(f"     closer refuses {e.ident}: {rec['refused']}")
    print(f"   totals over the {len(old)}: {dict(total)}")
    n_close = sum(len(v) for v in would_close.values())
    hit = [t for tids in would_close.values() for t in map(store.get, tids)
           if t is not None and (t.blocks or t.severity == "CRITICAL" or t.kind == "qs")]
    print(f"3. `close_entry(..., status='COMMITTED')` on the {len(old)}, dry run: it would "
          f"CLOSE {n_close} live ticket(s) and write state DONE on {len(old)} markers")
    for t in hit:
        print(f"     would close {t.kind}:{t.tid}  severity {t.severity or '-'}  "
              f"blocks {t.blocks or '-'}  kind {t.kind}")
    b20 = {t.tid for t in store.blocking_milestone("B20")}
    lost = sorted(b20 & {tid for v in would_close.values() for tid in v})
    print(f"   declared B20 blockers in the register: {len(b20)}; of those the closer "
          f"would close: {len(lost)} {lost}")
    if old and all(would_close[e.ident] for e in old):
        print("   FALSIFIED: 'ticket CLOSED, marker OPEN means the register runs ahead of "
              "the marker'. Each of these entries has live work attached, so the register "
              "and the marker AGREE it is open.")
        falsified += 1
    if hit:
        print(f"   FALSIFIED: 'close the 5 with the sanctioned closer in the batch's own "
              f"commit'. It would close {len(hit)} live ticket(s) that are CRITICAL, a "
              f"question, or a declared milestone blocker, {len(lost)} of them blocking "
              f"B20, and only the founder can reopen one.")
        falsified += 1

    # ── 4. the cell the guard's 2nd arm exists for ──────────────────────────────
    cells = collections.Counter()
    for e in entries:
        c = canon.get(e.ident)
        if c is None:
            continue
        live = G._live_work_attached(store, e.ident, c.tid)
        cells[("settled on the list" if e.state in ("DONE", "WITHDRAWN") else "open on the list",
               "canonical terminal" if c.status in TERMINAL else "canonical live",
               "live work attached" if live else "nothing live attached")] += 1
    for k, v in sorted(cells.items()):
        print(f"4. {k}: {v}")
    truly_ahead = cells[("open on the list", "canonical terminal", "nothing live attached")]
    print(f"   register genuinely ahead (open, terminal, nothing attached): {truly_ahead}")

    # ── 5. the narrowed predicate, imported from the guard file ─────────────────
    new = [(e.ident, why) for e in entries if canon.get(e.ident) is not None
           for why in [G._register_contradicts_the_marker(store, e.ident, canon[e.ident],
                                                          e.state or "")] if why is not None]
    print(f"5. narrowed predicate, imported from {GUARD}: {len(new)} disagreement(s) {new[:6]}")
    moved = {e.ident for e in old} - {i for i, _ in new}
    print(f"   entries whose verdict moved: {sorted(moved)}; entries newly accused: "
          f"{sorted({i for i, _ in new} - {e.ident for e in old})}")

    with tempfile.TemporaryDirectory() as td:
        def fresh(n):
            s = TicketStore(pathlib.Path(td) / f"t{n}.jsonl")
            c, _ = s.propose("pf", "Z9. a task", "the work", "task_list",
                             task_ref="Z9", status="OPEN")
            return s, c
        table = []
        s, c = fresh(1)
        table.append(("DONE, canonical live", "DONE", s, c, True))
        s, c = fresh(2)
        s.close(c.tid, "done", "x passed")
        table.append(("OPEN, canonical closed, nothing attached", "OPEN", s, c, True))
        s, c = fresh(3)
        s.close(c.tid, "done", "x passed")
        s.propose("qs", "Z9. a question", "is it right?", "responses", task_ref="Z9", status="OPEN")
        table.append(("OPEN, canonical closed, only a live question", "OPEN", s, c, True))
        s, c = fresh(4)
        s.close(c.tid, "part", "x passed")
        s.propose("fr", "Z9. the rest", "the rest of the work", "code", task_ref="Z9", status="OPEN")
        table.append(("OPEN, canonical closed, live work on the reference", "OPEN", s, c, False))
        s, c = fresh(5)
        s.close(c.tid, "part", "x passed")
        o, _ = s.propose("pf", "a defect", "a separate defect elsewhere", "panel", status="OPEN")
        s._note_alias(s.get(o.tid), "Z9")
        table.append(("OPEN, canonical closed, live work by alias", "OPEN", s, c, False))
        s, c = fresh(6)
        table.append(("OPEN, canonical live", "OPEN", s, c, False))
        s, c = fresh(7)
        s.close(c.tid, "done", "x passed")
        table.append(("DONE, canonical closed", "DONE", s, c, False))
        wrong = 0
        for label, state, s, c, must_refuse in table:
            t = s.get(c.tid)
            old_v = (t.status in TERMINAL) != (state in ("DONE", "WITHDRAWN"))
            new_v = G._register_contradicts_the_marker(s, "Z9", t, state) is not None
            wrong += new_v != must_refuse
            print(f"     {label:52s} old {'REFUSE' if old_v else 'admit ':6s} "
                  f"new {'REFUSE' if new_v else 'admit ':6s} "
                  f"wanted {'REFUSE' if must_refuse else 'admit'}")
        print(f"   constructed cases the narrowed predicate gets wrong: {wrong} of {len(table)}")
        if wrong:
            print("   FALSIFIED: 'the narrowed predicate keeps its teeth'.")
            falsified += 1

    # ── 6. is a 3rd state needed? ───────────────────────────────────────────────
    tested_live = [e.ident for e in entries if canon.get(e.ident) is not None
                   and e.state == "OPEN" and e.status == "TESTED"
                   and canon[e.ident].status not in settled]
    print(f"6. entries at (state OPEN, status TESTED, canonical ticket LIVE): "
          f"{len(tested_live)} -- 'verified, not yet committed' is an occupied cell of the "
          f"existing vocabulary, so no 3rd state is needed to express it")

    after = _hashes()
    print(f"\nwrote nothing: {before == after}  {after}")
    if before != after:
        print("FALSIFIED: 'this producer writes nothing'.")
        falsified += 1
    print(f"FALSIFIED lines printed: {falsified}")
    return 1 if falsified else 0


if __name__ == "__main__":
    from _cli_help import answer_help  # noqa: PLC0415
    answer_help(__doc__, __file__, takes_no_arguments=True)
    raise SystemExit(main())
