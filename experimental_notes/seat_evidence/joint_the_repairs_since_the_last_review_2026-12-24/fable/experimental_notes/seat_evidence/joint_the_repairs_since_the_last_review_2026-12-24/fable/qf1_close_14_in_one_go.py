# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 7ed256d63bb8a3b60aed2fe55f4c05ab2032e40468043fbe5392dac7cb456921
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QF1. Close 14 REAL open entries in 1 go, IN A TEMPORARY COPY, and compare byte for byte.

    python3 -B qf1_close_14_in_one_go.py [path of the close tool to try]

Prints FALSIFIED and exits 1 if: any line of the list other than the 14 marker lines
changed; any entry other than the 14 changed state; any authored text is no longer in the
detail file; any ticket not tied to the 14 changed; or a register invariant the board asks
(the 2 named below) no longer holds. Exits 0 otherwise.
"""
import collections
import json
import pathlib
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qf_common as Q                                            # noqa: E402
import task_list_markers as T                                    # noqa: E402

#: 3 held both live and in the archive (B94, B160, B219); many tickets (B215, B256, B292,
#: B300); `parent:` (B296); `ruled:` and `responded:` (B143, B104, B306); BUILT and
#: PROPOSED statuses (B268, B104); the 2 newest open ones (B305, B304).
FOURTEEN = ["B94", "B160", "B219", "B215", "B256", "B292", "B300", "B296", "B143",
            "B104", "B306", "B268", "B305", "B304"]
EVID = "bench/tests/test_closing_an_entry_touches_all_three_surfaces_2026-11-02.py"
tool = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Q.CLOSER
before_real = Q.real_digests()
P = Q.Project(closer_script=tool)
bad: list[str] = []

list0, det0, tk0 = P.list.read_bytes(), P.detail.read_bytes(), P.tickets.read_bytes()
ents0 = {e.ident: e for e in T.parse_entries(P.list)}
store0 = P.store()
status0 = {t.tid: t.status for t in store0.all()}
tied0 = {i: [t for t in store0.by_task_ref(i)] for i in FOURTEEN}
assert all(ents0[i].state == "OPEN" for i in FOURTEEN), "pick 14 that are OPEN"

recs = {}
for ident in FOURTEEN:
    recs[ident] = P.close(ident, evidence=EVID)
    if recs[ident]["refused"]:
        bad.append(f"{ident} REFUSED: {recs[ident]['refused']}")

# ---- 1. the list, byte for byte ------------------------------------------------------
l0, l1 = list0.split(b"\n"), P.list.read_bytes().split(b"\n")
if len(l0) != len(l1):
    bad.append(f"the list has {len(l1)} lines, had {len(l0)}")
changed = [n for n, (a, b) in enumerate(zip(l0, l1)) if a != b]
marker_line = {ents0[i].line_no: i for i in FOURTEEN}           # 0-based index of the marker
stray = [n + 1 for n in changed if n not in marker_line]
print(f"1. list: {len(changed)} line(s) changed; {len(stray)} of them not a marker line of the 14")
if stray or len(changed) != len(FOURTEEN):
    bad.append(f"lines changed that are not the 14 markers: {stray[:8]} (changed {len(changed)})")
ents1 = {e.ident: e for e in T.parse_entries(P.list)}
others = [i for i in ents0 if i not in FOURTEEN and ents0[i] != ents1.get(i)]
print(f"   entries other than the 14 that changed in any parsed field: {len(others)} {others[:6]}")
if others or set(ents0) != set(ents1):
    bad.append(f"other entries changed: {others[:8]}")
for i in FOURTEEN:
    a, b = ents0[i], ents1[i]
    if (b.state, b.status, b.evidence) != ("DONE", "COMMITTED", (EVID,)):
        bad.append(f"{i} reads {b.state}/{b.status}/{b.evidence}")
    if (a.ruled, a.responded, a.parent, a.text, a.line_no) != (b.ruled, b.responded, b.parent, b.text, b.line_no):
        bad.append(f"{i} lost a field it carried: {a} -> {b}")
dropped = {i: list(ents0[i].evidence) for i in FOURTEEN
           if ents0[i].evidence and not set(ents0[i].evidence) <= set(ents1[i].evidence)}
print(f"   markers whose EARLIER evidence paths are no longer in the marker: {len(dropped)} of {len(FOURTEEN)}")
for i, ev in list(dropped.items())[:3]:
    print(f"      {i}: had {ev}")

# ---- 2. the authored detail ----------------------------------------------------------
d0, d1 = json.loads(det0.decode("utf-8")), json.loads(P.detail.read_text(encoding="utf-8"))
a0, a1 = d0["_archived_authored_detail"], d1["_archived_authored_detail"]
keys = [f"task:{i}" for i in FOURTEEN]
expect = {k: v for k, v in d0.items() if k not in keys}
expect["_archived_authored_detail"] = {**a0, **{k: d0[k] for k in keys}}
same_bytes = P.detail.read_bytes() == (json.dumps(expect, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
print(f"2. detail: the file is exactly 'the 14 moved to the archive part, all else as it was': {same_bytes}")
if not same_bytes:
    bad.append("the detail file is not the expected move")
if [k for k in d1 if k != "_archived_authored_detail"] != [k for k in d0 if k not in keys and k != "_archived_authored_detail"]:
    bad.append("the order or set of the live detail keys changed")
lost = []
for k, v in a0.items():                       # what the archive held BEFORE must still be there
    if k.startswith("_"):
        continue
    now = a1.get(k)
    if now == v:
        continue
    gone = {f: v[f] for f in v if not isinstance(now, dict) or now.get(f) != v[f]} if isinstance(v, dict) else {"": v}
    if gone:
        lost.append((k, sorted(gone)))
over = [k for k in keys if k in a0]
print(f"   archived copies that were written over: {over}; fields of an earlier copy now in NO place: {lost}")
if lost:
    bad.append(f"archived text was written over and is gone: {lost}")
text0 = json.dumps(d0, ensure_ascii=False)
strings = []
def walk(o):
    if isinstance(o, dict):
        for v in o.values():
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)
    elif isinstance(o, str):
        strings.append(o)
walk(d0)
after_text = P.detail.read_text(encoding="utf-8")
missing = [s for s in set(strings) if json.dumps(s, ensure_ascii=False) not in after_text]
print(f"   authored strings in the file before: {len(set(strings))}; no longer anywhere in it: {len(missing)}")
if missing:
    bad.append(f"{len(missing)} authored string(s) are gone, e.g. {missing[0][:80]!r}")

# ---- 3. the tickets ------------------------------------------------------------------
tk1 = P.tickets.read_bytes()
print(f"3. tickets: the store only grew (old bytes are a prefix of the new): {tk1.startswith(tk0)}")
if not tk1.startswith(tk0):
    bad.append("the ticket store was rewritten, not appended to")
added = [json.loads(l) for l in tk1[len(tk0):].decode("utf-8").splitlines() if l.strip()]
allowed = {t.tid for i in FOURTEEN for t in tied0[i]}
outside = [r["tid"] for r in added if r["tid"] not in allowed]
print(f"   records appended: {len(added)} {dict(collections.Counter(r['status'] for r in added))}; "
      f"for a ticket NOT tied to the 14: {len(outside)}")
if outside:
    bad.append(f"tickets not tied to the 14 were written: {outside[:5]}")
store1 = P.store()
moved = collections.Counter((status0[t.tid], t.status) for t in store1.all() if status0.get(t.tid) != t.status)
print(f"   status moves: {dict(moved)}")
odd = {k: v for k, v in moved.items() if k[0] not in ("OPEN", "UNCONFIRMED", "REOPENED", "CONTESTED")}
if odd:
    print(f"   !! a ticket that was already settled another way was closed again: {odd}")
    bad.append(f"settled tickets re-closed: {odd}")
foreign = [(t.tid, t.task_ref) for i in FOURTEEN for t in tied0[i]
           if t.task_ref != i and status0[t.tid] != store1.get(t.tid).status]
print(f"   tickets closed whose OWN reference is not the entry (blank or another; tied by 'also tracked as'): {len(foreign)} {foreign[:6]}")

# ---- 4. the 2 register questions the board asks, on the copy --------------------------
from bench.ticket_store import TERMINAL, REJECTED                # noqa: E402
entries1 = T.parse_entries(P.list)
open_idents = [e.ident for e in entries1 if e.state == "OPEN"]
hidden = store1.settled_with_open_aliases(open_idents)
print(f"4. settled tickets that now hide an OPEN entry (test_ticket_harvest, part 2): {len(hidden)} "
      f"{[(t.tid, r) for t, r in hidden[:4]]}")
if hidden:
    bad.append(f"{len(hidden)} settled ticket(s) hide open work: {[(t.tid, r) for t, r in hidden[:4]]}")
settled = TERMINAL | {REJECTED}
unsettled_done = [e.ident for e in entries1 if e.state == "DONE" and store1.by_task_ref(e.ident)
                  and not any(t.status in settled for t in store1.by_task_ref(e.ident))]
print(f"   DONE entries with no settled ticket (part 3): {len(unsettled_done)} {unsettled_done[:6]}")
if unsettled_done:
    bad.append(f"DONE with no settled ticket: {unsettled_done[:6]}")
expect_closed = {e.ident for e in entries1 if e.state in ("DONE", "WITHDRAWN")}
by_ref = collections.defaultdict(list)
for t in store1.all():
    if t.task_ref:
        by_ref[t.task_ref].append(t)
known = {e.ident for e in entries1}
closed = {r for r, ts in by_ref.items() if r in known and any(t.kind != "qs" for t in ts)
          and all(t.status in settled for t in ts if t.kind != "qs")}
print(f"   the 14 are closed in the register by their own reference: "
      f"{sorted(set(FOURTEEN) - closed) == []}  (not closed: {sorted(set(FOURTEEN) - closed)})")
if set(FOURTEEN) - closed:
    bad.append(f"closed on the list and not in the register: {sorted(set(FOURTEEN) - closed)}")

# ---- 5. a 2nd go over the same 14 -----------------------------------------------------
snap = (P.list.read_bytes(), P.detail.read_bytes(), P.tickets.read_bytes())
again = [P.close(i, evidence=EVID)["refused"] for i in FOURTEEN]
unchanged = snap == (P.list.read_bytes(), P.detail.read_bytes(), P.tickets.read_bytes())
print(f"5. the same 14 a 2nd time: refused {sum(1 for r in again if r)} of {len(again)}; "
      f"all 3 files unchanged by it: {unchanged}")
if not unchanged or not all(again):
    bad.append("a 2nd go changed something")

P.done()
Q.guard(before_real)
print(("FALSIFIED: " + "; ".join(bad)) if bad else "NOT FALSIFIED: 14 closed in 1 go, nothing else moved and nothing is gone")
sys.exit(1 if bad else 0)
