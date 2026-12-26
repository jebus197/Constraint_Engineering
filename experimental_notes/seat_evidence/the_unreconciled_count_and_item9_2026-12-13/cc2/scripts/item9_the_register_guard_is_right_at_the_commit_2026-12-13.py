# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'the_unreconciled_count_and_item9_2026-12-13', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3efcef30833167c4d093a8522a4f5e8170129c9754262d53e5456e216f5e0b99
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: BLOCKS-B20 -- fix-list item 9, round
# `the_unreconciled_count_and_item9_2026-12-13`, seat `cc2`. The register guard is on
# the commit board and refuses the batch commit. This file WRITES ONLY TO TEMPORARY
# COPIES; the real task list, decisions file and ticket store are hashed before and after.
"""Item 9: narrow the register guard's predicate, or move the data at the commit, and with what?

THE GUARD. `bench/tests/test_a_ticket_identity_survives_a_reword_2026-10-17.py::
test_the_register_agrees_with_the_task_list_on_what_is_settled` refuses when
`(ticket.status in TERMINAL) != (marker.state in {DONE, WITHDRAWN})`. The sanctioned
closer states the invariant it enforces: "CLOSED must equal the task list's DONE plus
WITHDRAWN" (`scripts/close_an_entry_2026-11-02.py`, in `close_entry`).

  C1  the live predicate's disagreement set on the real tree, and its cells;
  C2  a NARROWED predicate (terminal => DONE or WITHDRAWN or status >= TESTED) passes
      the state a landing commit stages when the marker step is forgotten, which the
      live predicate refuses. Narrowing removes the 1 check that fires there;
  C3  the SANCTIONED CLOSER, run over the set on copies, clears the guard AND closes or
      redirects every OTHER live ticket carrying the same reference. The register is
      append-only and `reopen` is founder-only, so that is irreversible. This is the
      repair `cc2` recommended in the joint round, and C3 is its refutation;
  C4  the MARKER-ONLY move -- `task_list_markers.set_marker(state=DONE, status=COMMITTED)`
      plus removing the entries' authored-detail rows, as the closer would -- on fresh
      copies: guard 0, 0 ticket rows written, 0 CONTRADICTORY cells, 0 evidence
      objections, and the sibling stranded-record check unchanged.

Exit 1 if any claim fails. Prints the marker-only commands for the commit.
Run:  python3 scripts/item9_the_register_guard_is_right_at_the_commit_2026-12-13.py
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import shutil
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
for _p in (REPO, REPO / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
TL = REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
DETAIL = REPO / "experimental_notes" / "data" / "morning_report_decisions.json"
GUARD = REPO / "bench" / "tests" / "test_a_ticket_identity_survives_a_reword_2026-10-17.py"
SETTLED = ("DONE", "WITHDRAWN")
VERIFIED_OR_BEYOND = ("TESTED", "COMMITTED", "ENABLED")
FAILURES: list[str] = []


def check(ok: bool, what: str) -> None:
    print(f"   [{'ok' if ok else 'FAIL'}] {what}")
    if not ok:
        FAILURES.append(what)


def _load(name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def _sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _rows(p: pathlib.Path) -> int:
    return len(p.read_text(encoding="utf-8").splitlines())


class World:
    """The guard's inputs, pointed at a chosen task list and ticket store."""

    def __init__(self, T, H, TS, G, tl, store_path):
        H.TASKLIST = tl
        self.store = TS.TicketStore(store_path)
        self.rows = {r["task_ref"]: r for r in H.from_task_list() if r.get("task_ref")}
        self.cells = []
        for e in T.parse_entries(tl):
            r = self.rows.get(e.ident)
            t = self.store.get(TS.tid_of(r["kind"], r["verbatim"], e.ident)) if r else None
            if t is not None:
                self.cells.append((e.ident, t.status, e.state, e.status, t.status in TS.TERMINAL))
        self.stranded = G._off_identity(self.store.all(), G._canonical_slots(self.rows),
                                        keep=G.LIVE_STATUSES)


def live_pred(c) -> bool:          # the guard's predicate
    return c[4] != (c[2] in SETTLED)


def narrowed_pred(c) -> bool:      # the candidate the brief asks about
    return (c[2] in SETTLED and not c[4]) or (
        c[4] and c[2] not in SETTLED and c[3] not in VERIFIED_OR_BEYOND)


def _prune(path: pathlib.Path, idents) -> list:
    """Remove `task:<id>` and `<id>` keys, exactly as `close_entry` step 3 does."""
    d = json.loads(path.read_text(encoding="utf-8"))
    removed = []

    def walk(o):
        if isinstance(o, dict):
            for k in list(o):
                if k in {f"task:{i}" for i in idents} | set(idents):
                    removed.append(k)
                    o.pop(k)
                else:
                    walk(o[k])
        elif isinstance(o, list):
            for x in o:
                walk(x)
    walk(d)
    path.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
    return removed


def _copies(store, evidence=()) -> tuple:
    """Copies laid out as the repository is, because `set_marker` resolves DONE
    evidence against `path.parents[1]`: the task list, the decisions file, the
    ticket store, `pytest.ini`, and the evidence files themselves."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="cc2_item9_"))
    srcs = [TL, DETAIL, store, REPO / "pytest.ini"] + [REPO / e for e in evidence]
    outs = []
    for src in srcs:
        dst = tmp / src.relative_to(REPO)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        outs.append(dst)
    return (tmp,) + tuple(outs[:3])


def main() -> int:
    import task_list_markers as T
    import bench.ticket_store as TS
    H = _load("ticket_harvester", REPO / "scripts" / "harvest_tickets_2026-10-17.py")
    G = _load("register_guard_cc2", GUARD)
    CL = _load("closer_item9_cc2", REPO / "scripts" / "close_an_entry_2026-11-02.py")
    real_store, real_tl = TS.STORE, H.TASKLIST
    before = {p: _sha(p) for p in (TL, DETAIL, real_store)}
    tmps = []
    try:
        print("C1. the live predicate on the real tree")
        w = World(T, H, TS, G, TL, real_store)
        D = [c for c in w.cells if live_pred(c)]
        ids = [c[0] for c in D]
        print(f"   {len(w.cells)} entries with a ticket; disagreements: {[c[:4] for c in D]}")
        check(bool(D) and all(c[1:4] == ("CLOSED", "OPEN", "TESTED") for c in D),
              f"{len(D)} disagreement(s), each ticket CLOSED with marker OPEN/TESTED")
        print(f"   sibling check, live records at a superseded identity: {len(w.stranded)}")
        ev = {e.ident: [x for x in (getattr(e, "evidence", None) or [])
                        if x.startswith("bench/tests/")] for e in T.parse_entries(TL)}
        others = {i: [(t.tid, t.kind, t.status) for t in w.store.by_task_ref(i)
                      if t.status not in ("CLOSED", "DUPLICATE", "MERGED")] for i in ids}

        print("C2. the narrowed predicate on the state a forgotten marker step stages")
        n_live, n_narrow = sum(map(live_pred, w.cells)), sum(map(narrowed_pred, w.cells))
        check(n_live == len(D) and n_narrow == 0,
              f"live refuses {n_live}, narrowed refuses {n_narrow}: narrowing passes a landing "
              f"commit that left these markers OPEN")

        print("C3. the sanctioned closer over the set, on copies")
        tmp, tl, det, st = _copies(real_store)
        tmps.append(tmp)
        r0 = _rows(st)
        CL.LIST, CL.DETAIL, TS.STORE = tl, det, st
        for i in ids:
            rec = CL.close_entry(i, evidence=", ".join(ev[i]), resolution="landed in the batch commit",
                                 verification="register guard green on the staged tree",
                                 status="COMMITTED", dry_run=False)
            check(not rec.get("refused"), f"{i}: closer accepted")
        TS.STORE = real_store
        wc = World(T, H, TS, G, tl, st)
        n_other = sum(len(v) for v in others.values())
        check(sum(map(live_pred, wc.cells)) == 0, "the closer clears the guard")
        check(_rows(st) - r0 == n_other and n_other > 0,
              f"... and appends {_rows(st) - r0} register rows, closing or redirecting {n_other} OTHER "
              f"live ticket(s) carrying these references: "
              f"{ {k: [f'{t[1]} {t[0]}' for t in v] for k, v in others.items() if v} }")
        if n_other:
            print("   FALSIFIED: 'close these entries with the sanctioned closer inside the batch's "
                  "single commit' (cc2, joint round). It turns the guard green by closing live "
                  "tickets that are separate open items, irreversibly.")

        print("C4. the marker-only move, on fresh copies")
        tmp, tl, det, st = _copies(real_store, sorted({x for i in ids for x in ev[i]}))
        tmps.append(tmp)
        r0, cmds = _rows(st), []
        for i in ids:
            T.set_marker(i, state="DONE", status="COMMITTED", evidence=ev[i], path=tl)
            cmds.append(f'python3 -c "import sys; sys.path.insert(0, \'scripts\'); '
                        f'import task_list_markers as T; T.set_marker(\'{i}\', state=\'DONE\', '
                        f'status=\'COMMITTED\', evidence={ev[i]!r})"')
        removed = _prune(det, ids)
        wm = World(T, H, TS, G, tl, st)
        check(sum(map(live_pred, wm.cells)) == 0, "the guard clears")
        check(_rows(st) == r0, f"register rows written: {_rows(st) - r0}")
        bad = [(e.ident, e.state, e.status) for e in T.parse_entries(tl)
               if e.ident in ids and (e.state, e.status) in T.CONTRADICTORY]
        check(not bad, f"CONTRADICTORY cells among the moved: {bad or 'none'}")
        obj = {i: T.evidence_objections(i, ev[i], REPO) for i in ids}
        check(not any(obj.values()), f"evidence objections: {({k: v for k, v in obj.items() if v}) or 'none'}")
        check(len(wm.stranded) == len(w.stranded),
              f"sibling stranded-record check: {len(w.stranded)} before, {len(wm.stranded)} after")
        print(f"   authored-detail keys removed with the markers: {removed}")
    finally:
        TS.STORE, H.TASKLIST = real_store, real_tl
        for t in tmps:
            shutil.rmtree(t, ignore_errors=True)

    check(before == {p: _sha(p) for p in (TL, DETAIL, real_store)},
          "the real task list, decisions file and ticket store are byte-identical afterwards")
    print("\nTHE REPAIR, for each entry whose work lands in the batch commit, as the last step "
          "before it, then remove the same entries' rows from morning_report_decisions.json:")
    for c in cmds:
        print(f"   {c}")
    print(f"\n{'ALL CLAIMS HOLD' if not FAILURES else f'{len(FAILURES)} CLAIM(S) FAILED'}")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())
