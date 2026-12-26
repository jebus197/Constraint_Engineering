# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: db063de71445594539851875c8277be5bd6c08a5300753c07cd2c1c321ad3273
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QF3. WHAT CLOSING THE 14 TAKES WITH IT IN THE REGISTER AND ON HIS SURFACES.

The close tool closes EVERY live ticket tied to the entry and writes the ENTRY's
resolution on each. This prints, for the 14, which tickets those are -- questions
(`qs`), tickets stamped for his decision, declared blockers of B20 -- and then closes
the 14 in a TEMPORARY COPY and asks the project's own census
(`scripts/the_decisions_closed_on_both_nets_2026-11-23.py:classify`) and the store's own
queues what left them. Nothing here writes to a real file.

    python3 -B qf3_what_the_14_take_with_them.py [path of a close tool to try]
"""
import importlib.util
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qf_common as Q

THE_14 = ["B94", "B160", "B219", "B215", "B256", "B292", "B300", "B296", "B143",
          "B104", "B306", "B268", "B305", "B304"]
closer = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Q.CLOSER
before = Q.real_digests()

import task_list_markers as tlm
spec = importlib.util.spec_from_file_location(
    "census", Q.REPO / "scripts" / "the_decisions_closed_on_both_nets_2026-11-23.py")
census = importlib.util.module_from_spec(spec); spec.loader.exec_module(census)
census.self_check()


def census_of(P):
    E = {e.ident: e.text for e in tlm.parse_entries(P.list)}
    S = {m.group(1): m.group(2) for m in re.finditer(
        r"<!-- task: (\w+) \| state: (\w+)", P.list.read_text(encoding="utf-8"))}
    fake = P.tmp / "as_repo"
    (fake / "bench" / "tickets").mkdir(parents=True, exist_ok=True)
    link = fake / "bench" / "tickets" / "tickets.jsonl"
    if link.exists():
        link.unlink()
    link.write_bytes(P.tickets.read_bytes())
    return census.classify(E, S, census.ticket_state(fake))


def queues(st):
    out = {}
    for name, call in (("his_queue", lambda: st.his_queue()),
                       ("answerable", lambda: st.answerable()),
                       ("blocking B20", lambda: st.blocking_milestone("B20"))):
        try:
            out[name] = {t.tid for t in call()}
        except Exception as exc:                               # noqa: BLE001
            out[name] = f"(could not be read: {type(exc).__name__}: {exc})"
    return out


P = Q.Project(closer_script=closer)
try:
    st = P.store()
    entries = {e.ident: e for e in tlm.parse_entries(P.list)}
    print(f"close tool under test: {closer.relative_to(Q.REPO) if Q.REPO in closer.parents else closer}")
    print("\n1. PER ENTRY, the tickets a close would close (dry run), and whether the entry asks him")
    tot = {"all": 0, "qs": 0, "qs unruled": 0, "escalated": 0, "blocks": 0}
    for ident in THE_14:
        rec = P.close(ident, dry_run=True)
        e = entries[ident]
        asks = len(census.ASK.findall(e.text))
        ends = [m.end() for m in census.ASK.finditer(e.text)]
        unresolved = bool(ends) and "~~" not in e.text[max(ends):max(ends) + 8] \
            and not census.RESOLVED.search(e.text[max(ends):])
        ts = [st.get(t) for t in rec["tickets"]]
        kinds = {}
        for t in ts:
            kinds[t.kind] = kinds.get(t.kind, 0) + 1
        print(f"  {ident:<5} {e.state}/{e.status:<9} tickets {len(ts):>2} {kinds}  "
              f"ask markers {asks}{' AND NO RESOLUTION AFTER THE LAST' if unresolved else ''}"
              f"{'  refused: ' + rec['refused'] if rec['refused'] else ''}")
        tot["all"] += len(ts)
        for t in ts:
            flag = []
            if t.kind == "qs":
                flag.append("QUESTION" + ("" if (t.ruled or "").strip() else " not ruled"))
                tot["qs"] += 1
                tot["qs unruled"] += 0 if (t.ruled or "").strip() else 1
            if (getattr(t, "escalation", "") or "").strip():
                flag.append(f"stamped for him: {t.escalation}"); tot["escalated"] += 1
            if (getattr(t, "blocks", "") or "").strip():
                flag.append(f"blocks {t.blocks}"); tot["blocks"] += 1
            if flag:
                own = "own" if t.task_ref == ident else f"tied from {t.task_ref}"
                print(f"        {t.tid} [{own}] {'; '.join(flag)} | {' '.join((t.title or '').split())[:110]}")
    print(f"  totals over the 14: {tot}")

    c0, q0 = census_of(P), queues(st)
    refused = {}
    for ident in THE_14:
        rec = P.close(ident)
        if rec["refused"]:
            refused[ident] = rec["refused"]
    st2 = P.store()
    c1, q1 = census_of(P), queues(st2)
    print(f"\n2. THE 14 CLOSED IN THE COPY; refused: {refused or 0}")
    for key in ("with_ask", "unresolved", "both_nets", "no_ticket"):
        new = sorted(set(c1[key]) - set(c0[key]))
        print(f"   census `{key}`: {len(c0[key])} -> {len(c1[key])}; new: {new}")
    print("\n3. THE STORE'S OWN QUEUES, before -> after, and what left")
    for name in q0:
        a, b = q0[name], q1[name]
        if isinstance(a, str) or isinstance(b, str):
            print(f"   {name}: {a} -> {b}"); continue
        gone = sorted(a - b)
        print(f"   {name}: {len(a)} -> {len(b)}; left the queue: {len(gone)}")
        for tid in gone:
            t = st2.get(tid)
            print(f"        {tid} now {t.status} | ruled={t.ruled!r} | resolution now: "
                  f"{' '.join((t.resolution or '').split())[:70]!r} | {' '.join((t.title or '').split())[:80]}")
finally:
    P.done()
Q.guard(before)
