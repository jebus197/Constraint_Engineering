# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 744b468c949f52ef4fdfd0d7446fb2f50eda38d5567bfd7f0740a954f281fe0e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QF9. `scripts/morning_report_build_2026-10-12.py --write --if-changed` PRINTS "the spoken
report is made from its records as they are; nothing written". IS THAT TRUE OF ITS INPUTS?

`sources()` digests 4 files: the task list, the authored detail, the parked file and the
study file. The report's list of decisions is ALSO made from the ticket register:
`main` drops a decision when `settled_in_the_register(ident)` and the entry asks nothing.
So this changes ONLY the register -- a temporary COPY of it -- and asks the program's own
functions whether the list of decisions moved and whether the spoken copy still counts as
current. The 4 real files are read and never written; his Desktop is a temporary folder.
Exit 1 with FALSIFIED if the list moves while the program still says "as they are".
"""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import pathlib
import shutil
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qf_common as Q

before = Q.real_digests()
tmp = pathlib.Path(tempfile.mkdtemp(prefix="qf_fable_mr_")).resolve()
home, os.environ["HOME"] = os.environ.get("HOME"), str(tmp)     # his Desktop is not touched
import bench.ticket_store as store
kept_store = store.STORE
try:
    assert pathlib.Path.home() == tmp
    store.STORE = tmp / "tickets.jsonl"
    shutil.copyfile(Q.REAL_STORE, store.STORE)
    spec = importlib.util.spec_from_file_location(
        "qf_mrb9", Q.REPO / "scripts" / "morning_report_build_2026-10-12.py")
    mrb = importlib.util.module_from_spec(spec); sys.modules["qf_mrb9"] = mrb
    spec.loader.exec_module(mrb)
    mrb.MADE_FROM = tmp / "spoken_report_made_from.json"

    def decisions_he_would_hear():
        """`main`'s own steps, up to the register filter, by its own functions."""
        items = mrb.task_items() + mrb.study_items()
        decs, _missing, _orphan = mrb.decisions(items)
        decs = [d for d in decs if not d.get("no_ruling_needed")]
        listed, dropped = [], []
        for d in decs:
            ident = d.get("ident")
            if ident and mrb.settled_in_the_register(ident)[0] and not mrb.still_asks(ident):
                dropped.append(ident)
            else:
                listed.append(ident or d.get("key"))
        return listed, dropped

    listed0, dropped0 = decisions_he_would_hear()
    listed_today = list(listed0)
    print(f"decisions listed now: {len(listed0)} {listed0}")
    print(f"dropped because the register says settled and the entry asks nothing: {len(dropped0)} {dropped0}")

    # a spoken copy "made from the records as they are now", recorded as `main` records it
    desk = tmp / "Desktop" / "CDSFL_tts" / "Morning_Report_2026-12-24_GENERATED.txt"
    desk.parent.mkdir(parents=True)
    desk.write_text("a made-up spoken report naming: " + ", ".join(map(str, listed0)) + "\n",
                    encoding="utf-8")
    src0 = mrb.sources()
    mrb.MADE_FROM.write_text(json.dumps({
        "spoken": hashlib.sha256(desk.read_bytes()).hexdigest(), "made_from": src0},
        indent=1) + "\n", encoding="utf-8")
    print(f"files `sources()` digests: {sorted(src0)}; spoken copy counts as current: "
          f"{mrb.spoken_copy_is_current()}")

    def ticket_shown_for(ident):
        """`ticket_ref`, which gives the ticket printed beside a listed decision, reading
        the register COPY: the program's root is pointed at a folder holding only that."""
        fake = tmp / "as_repo"
        (fake / "bench" / "tickets").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(store.STORE, fake / "bench" / "tickets" / "tickets.jsonl")
        keep, mrb.REPO = mrb.REPO, fake
        try:
            for cache in (mrb._TICKET_REFS, mrb._ALIAS_REFS):
                cache.clear()
            return mrb.ticket_ref(ident)
        finally:
            mrb.REPO = keep
            for cache in (mrb._TICKET_REFS, mrb._ALIAS_REFS):
                cache.clear()

    shown0 = {i: ticket_shown_for(i) for i in listed0 if i}

    # change ONLY the register copy
    st, what = store.TicketStore(), None
    for ident in dropped0:               # a new, open ticket against an entry he no longer hears
        t, outcome = st.propose(kind="pf", title=f"a made-up new fault in {ident}",
                                verbatim=f"a made-up new fault found in {ident} on 2026-12-24",
                                source="test", task_ref=ident)
        what = f"1 new open ticket ({outcome}) filed against {ident}"
        break
    if what is None:
        for ident in [i for i in listed0 if i and not mrb.still_asks(i)]:
            mine = [t for t in st.all() if getattr(t, "task_ref", None) == ident
                    and str(t.status).upper() not in mrb._SETTLED_STATUSES]
            if mine:
                for t in mine:
                    st.close(t.tid, resolution="settled (made-up)", verification="qf9")
                what = f"{len(mine)} open ticket(s) of {ident} closed"
                break
    if what is None:
        # TODAY'S RECORDS GIVE NO SUCH ITEM (UNTESTED on them), so a MADE-UP decision is put
        # through the 2 functions `main` decides with: it drops a decision exactly when
        # `settled_in_the_register(ident)[0] and not still_asks(ident)` (its lines 2033-2042).
        ident = "B9001"
        t, _ = st.propose(kind="pf", title="a made-up fault", source="test",
                          verbatim="a made-up fault that waits for his decision", task_ref=ident)
        was = mrb.settled_in_the_register(ident)[0] and not mrb.still_asks(ident)
        store.TicketStore().close(t.tid, resolution="settled (made-up)", verification="qf9")
        now = mrb.settled_in_the_register(ident)[0] and not mrb.still_asks(ident)
        print(f"a made-up decision {ident}: `main` would drop it before the change: {was}; "
              f"after its 1 ticket is closed: {now}  ({mrb.settled_in_the_register(ident)[1]})")
        what = f"the 1 ticket of a made-up decision {ident} closed"
        listed1 = [x for x in listed0 + [ident] if not (x == ident and now)]
        listed0 = listed0 + ([] if was else [ident])
    else:
        listed1, dropped1 = decisions_he_would_hear()
    moved = sorted(set(map(str, listed0)) ^ set(map(str, listed1)))
    same = mrb.sources() == src0
    current = mrb.spoken_copy_is_current()
    said = ""
    if current:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = mrb.main(["morning_report_build", "--write", "--if-changed"])
        said = f"exit {rc}: {out.getvalue().strip()!r}"
    if listed_today and listed_today[0]:
        first = listed_today[0]
        _t, outcome = store.TicketStore().propose(
            kind="frx", title="zygomorphic quokka lanthanum", source="test",
            verbatim="zygomorphic quokka lanthanum ostinato: wording no ticket of the register "
                     "shares, so the store files it as a new one", task_ref=first)
        shown1 = ticket_shown_for(first)
        what += f"; and 1 new ticket ({outcome}, {_t.kind}:{_t.tid}) filed against {first}"
        print(f"the ticket the report prints beside {first}: {shown0[first]!r} -> {shown1!r}")
        moved = moved or ([first] if shown1 != shown0[first] else [])
        same, current = mrb.sources() == src0, mrb.spoken_copy_is_current()
    print(f"the ONLY change: {what} (in the register copy)")
    print(f"decisions whose line in the report would now read otherwise: {moved}")
    print(f"`sources()` unchanged: {same}; the spoken copy still counts as current: {current}")
    print(f"`--write --if-changed` then: {said or 'not called, the copy is not current'}")
    untrue = bool(moved) and current
finally:
    store.STORE = kept_store
    if home is not None:
        os.environ["HOME"] = home
    shutil.rmtree(tmp, ignore_errors=True)
Q.guard(before)
if untrue:
    print("FALSIFIED: what the report would say of a listed decision moved with the register "
          "alone, and the program says the report is made from its records as they are")
    raise SystemExit(1)
print("NOT FALSIFIED")
