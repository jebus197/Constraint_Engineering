# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_item12_and_item9_2026-12-13', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 371b7d78d1f33d32ef78f4c495cd9d8bc348673b838e9877ae4f75783915f1db
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: BLOCKS-B20 -- fix-list item 9's residue, joint round
# `joint_item12_and_item9_2026-12-13`, seat `fable`. The coupling keeps the commit
# board red, and the uncommitted batch carries B20's own `test_cmd` repair.
"""Item 9: can the record say ANSWERED-BUT-NOT-YET-COMMITTED? It can, and here is why it did not.

THE CLAIM UNDER TEST, from the brief: 3 surfaces -- the entry's state marker, the
authored decisions file, and the entry's prose -- "must move together and currently
cannot", so "there is no state that is both consistent and honest".

WHAT THIS PRODUCER SHOWS, by calling the project's own predicates rather than
re-deriving them:

  1. THE TRIGGER IS 1 FIELD. `how_many_decisions_actually_need_him.bodies()` returns
     each entry's text INCLUDING its marker line, and the date predicate that decides
     whether a ruling is spent scans that text. So a marker's own `responded:` date
     reads as "a dated addition later than the ruling". `morning_report_build.task_items`
     documents the opposite invariant: `responded` "must never" route. Shown on a
     CONSTRUCTED entry through the real `classify_text`, so the demonstration does not
     depend on the live list.
  2. THE STATE EXISTS. On the repaired tree, B143 (the appendix severity formula) and
     B186 (his 4th formal standard) read state OPEN, status TESTED, `ruled:` his date,
     no live ask, an authored row present, and the generator routes each to "you ruled
     on this; what is left is work". That is ANSWERED-BUT-NOT-COMMITTED, expressed with
     fields that already existed.
  3. WHAT IS STILL RED, AND WHY. With 0 decisions owed, 5 anti-vacuity assertions in
     4 commit-board guard files refuse the EMPTY queue. That floor, not the 3 surfaces,
     is what makes the honest state red.
  4. A 4TH SURFACE THE BRIEF DID NOT NAME: THE TICKET REGISTER. `TicketStore.close()`
     takes a verification record and never consults the task-list marker, CLOSED is
     terminal, and `reopen()` is founder-only. So a ticket closed while its work is
     uncommitted runs AHEAD of the marker, and the commit-board guard
     `test_a_ticket_identity_survives_a_reword_2026-10-17.py` (pre-commit $GUARDS)
     reports the disagreement. It is selected by the diff-derived ladder whenever the
     task list is staged. The sanctioned closer `close_an_entry_2026-11-02.close_entry`
     with status COMMITTED, run IN THE BATCH'S OWN COMMIT, is the honest move; this
     part shows it is accepted (dry run, nothing written).

FALSIFIED is printed for each claim refuted. Exit 0 either way.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO))          # `bench.ticket_store`, part 4


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def main() -> int:
    H = _load("hm_item9", "scripts/how_many_decisions_actually_need_him_2026-11-01.py")
    MRB = _load("mrb_item9", "scripts/morning_report_build_2026-10-12.py")
    import task_list_markers as TLM

    # ── 1. the trigger, on a constructed entry through the real classifier ──────
    body = ("**B9999. A CONSTRUCTED ENTRY.** **[NEEDS YOUR RULING]** on whether X. "
            "**ADOPTED ON HIS RULING, 2026-12-12.**")
    marker = ("\n<!-- task: B9999 | state: OPEN | status: TESTED | evidence: x.py "
              "| ruled: 2026-12-12 | responded: 2026-12-13 -->\n")
    with_marker = H.classify_text("OPEN", "2026-12-12", body + marker)["kind"]
    without = H.classify_text("OPEN", "2026-12-12", body)["kind"]
    live_bodies = H.bodies()
    includes = {i: ("<!-- task:" in live_bodies.get(i, "")) for i in ("B143", "B186")}
    print(f"1. constructed entry: kind {with_marker} with its marker line, {without} without it")
    print(f"   bodies() includes the marker line for B143/B186: {includes}")
    if with_marker != without:
        print("   FALSIFIED: '`responded` must never route' (morning_report_build.task_items). "
              "A responded date later than the ruling flips the entry's kind by itself.")

    # ── 2. the state, on the tree as it stands ──────────────────────────────────
    rows = {e.ident: e for e in TLM.parse_entries(H.TASKLIST)}
    detail = json.loads((REPO / "experimental_notes/data/morning_report_decisions.json")
                        .read_text(encoding="utf-8"))
    items = [i for i in MRB.task_items() if i["ident"] in ("B143", "B186")]
    attached, missing, orphan = MRB.decisions(items)
    by = {a["ident"]: a for a in attached}
    ok = True
    for ident in ("B143", "B186"):
        e = rows[ident]
        a = by.get(ident, {})
        st = dict(state=e.state, status=e.status, ruled=e.ruled,
                  still_asks=MRB.still_asks(ident),
                  spent=MRB.ruling_is_spent(ident, e.ruled, e.state),
                  row=f"task:{ident}" in detail, routed=a.get("no_ruling_needed"))
        print(f"2. {ident}: {st}")
        ok &= (e.state == "OPEN" and e.status != "COMMITTED" and bool(e.ruled)
               and not st["still_asks"] and not st["spent"] and st["row"]
               and st["routed"] == e.ruled)
    gen = subprocess.run([sys.executable, str(REPO / "scripts/morning_report_build_2026-10-12.py"),
                          "--check", "--since", "2026-12-12"], capture_output=True, text=True,
                         cwd=REPO, timeout=600)
    print(f"   generator --check exit {gen.returncode}: {gen.stdout.strip().splitlines()[-1][:120]}")
    if ok and gen.returncode == 0 and not missing and not orphan:
        print("   FALSIFIED: 'the record cannot express ANSWERED-BUT-NOT-YET-COMMITTED'. "
              "OPEN + TESTED + ruled + row + no live ask is that state, and every surface agrees.")

    # ── 3. what remains red, and what it refuses ────────────────────────────────
    sf = _load("sf_item9", "scripts/do_the_two_decision_surfaces_agree_2026-11-01.py")
    live = sf.derived()
    print(f"3. decisions owed to him, derived by the agreement checker: {len(live)}")
    floors = ("test_the_decisions_file_is_generated_2026-11-07.py::TestCoverage::test_every_live_decision_is_rendered",
              "test_the_two_decision_surfaces_cannot_diverge_2026-11-01.py::TestTheInverseDirectionAlsoHolds::test_the_check_is_not_vacuous",
              "test_every_decision_names_a_standard_2026-11-06.py::TestTheProducerExists::test_the_producer_runs_and_reports_both_halves",
              "test_every_decision_names_a_standard_2026-11-06.py::TestTheRatchet::test_the_ratchet_is_not_vacuous",
              "test_a_settled_item_is_not_a_decision_2026-11-01.py::TestSuppressionIsGone::test_a_ruling_older_than_its_questions_does_not_silence_them")
    if not live:
        print("   With 0 owed, these 5 anti-vacuity assertions refuse the queue as EMPTY:")
        for f in floors:
            print(f"     bench/tests/{f}")
        print("   FALSIFIED: 'the 3 surfaces are why no green state is honest'. They now agree; "
              "the floor of 1 on a NON-MONOTONE count refuses the goal state itself.")

    # ── 4. the register: the guard's own predicate, the ladder, the closer ──────
    from bench.ticket_store import TicketStore, tid_of, TERMINAL
    HV = _load("hv_item9", "scripts/harvest_tickets_2026-10-17.py")
    store = TicketStore()
    hrows = {r["task_ref"]: r for r in HV.from_task_list() if r.get("task_ref")}
    ahead = []
    for e in TLM.parse_entries(H.TASKLIST):
        r = hrows.get(e.ident)
        t = store.get(tid_of(r["kind"], r["verbatim"], e.ident)) if r else None
        if t is not None and (t.status in TERMINAL) != (e.state in ("DONE", "WITHDRAWN")):
            ahead.append((e.ident, t.status, e.state, e.status))
    print(f"4. register vs marker, the predicate of "
          f"test_the_register_agrees_with_the_task_list_on_what_is_settled: {len(ahead)}")
    for a in ahead:
        print(f"     {a[0]}: register {a[1]}, marker state {a[2]} status {a[3]}")
    LD = _load("ladder_item9", "scripts/which_guards_does_this_commit_risk_2026-11-22.py")
    board = LD.board_guards(LD.REPO)
    staged = ["experimental_notes/CDSFL_MASTER_TASK_LIST.md"]
    naming = LD.guards_naming(LD.REPO, LD.behaviour_changing(staged)) | LD.out_of_tree_guards()
    deciding = (naming & board) - LD.CONTAINS_THE_BOARD
    reg_guard = "bench/tests/test_a_ticket_identity_survives_a_reword_2026-10-17.py"
    print(f"   staging the task list alone, the ladder selects {len(deciding)} deciding "
          f"guard(s); the register guard is among them: {reg_guard in deciding}")
    CL = _load("closer_item9", "scripts/close_an_entry_2026-11-02.py")
    refused = {}
    for a in ahead:
        rec = CL.close_entry(a[0], evidence="bench/tests/test_task_list_markers_2026-09-09.py",
                             resolution="dry run", verification="dry run",
                             status="COMMITTED", dry_run=True)
        refused[a[0]] = rec.get("refused")
    print(f"   close_entry(status=COMMITTED, dry_run=True) refusals: "
          f"{ {k: v for k, v in refused.items() if v} or 'none'}")
    if ahead and reg_guard in deciding:
        print("   FALSIFIED: 'the coupling is 3 surfaces'. The register is a 4th; it is ahead of "
              "the marker on the entries above and its guard is on the diff-derived gate.")
    if ahead and not any(refused.values()):
        print("   The honest commit-time move exists: close these entries with the sanctioned "
              "closer IN the batch's single commit, so DONE and COMMITTED become true together.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
