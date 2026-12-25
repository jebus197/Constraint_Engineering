# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 87fd32904cda9f85764bd117223fce4392e6cac760cc6778346adc7b6976662a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QF2. For every OPEN entry: which register tickets would `close_entry` close with it?

Asked of the tool itself, as a DRY RUN in a temporary copy (a dry run writes nothing; the
copy is belt and braces). A ticket closed by the entry's own close gets the ENTRY's
resolution and verification as its own. So this counts the tickets for which that sentence
would be written without anyone having looked at the ticket: questions put to him (`qs`),
tickets stamped for his decision (`escalation`), tickets declared to block B20, CRITICAL ones.
"""
import collections
import pathlib
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qf_common as Q                                            # noqa: E402
import task_list_markers as T                                    # noqa: E402
from bench.ticket_store import ESCALATIONS                       # noqa: E402

before_real = Q.real_digests()
P = Q.Project()
store = P.store()
opens = [e for e in T.parse_entries(P.list) if e.state == "OPEN"]
rows, t0 = [], time.monotonic()
for e in opens:
    rec = P.close(e.ident, dry_run=True)
    assert not rec["refused"], rec
    ts = [store.get(tid) for tid in rec["tickets"]]
    rows.append((e.ident, ts))
print(f"dry runs: {len(rows)} OPEN entries in {time.monotonic() - t0:.1f} s")
allt = {t.tid: t for _, ts in rows for t in ts}
print(f"tickets a close of ALL {len(rows)} open entries would close: {len(allt)} distinct")
print("  by kind:", dict(collections.Counter(t.kind for t in allt.values())))
print("  by status now:", dict(collections.Counter(t.status for t in allt.values())))
print("  own reference is the entry:", sum(1 for i, ts in rows for t in ts if t.task_ref == i),
      "| tied by 'also tracked as' only:", sum(1 for i, ts in rows for t in ts if t.task_ref != i))
shared = collections.Counter(t.tid for _, ts in rows for t in ts)
print("  tickets tied to MORE THAN 1 open entry:", sum(1 for v in shared.values() if v > 1))
q = [t for t in allt.values() if t.kind == "qs"]
esc = [t for t in allt.values() if t.escalation in ESCALATIONS]
b20 = [t for t in allt.values() if t.blocks]
crit = [t for t in allt.values() if t.severity == "CRITICAL"]
print(f"  QUESTIONS (kind qs, resolved by an ANSWER, not a build): {len(q)}")
print(f"  stamped for HIS decision (escalation set): {len(esc)} {dict(collections.Counter(t.escalation for t in esc))}")
print(f"  declared to block a milestone: {len(b20)} {dict(collections.Counter(t.blocks for t in b20))}")
print(f"  CRITICAL: {len(crit)}")
print()
print(f"  {'entry':6} {'tickets':>7} {'qs':>3} {'his':>3} {'blocks':>6} {'crit':>4}   questions / his / blocking (tid:kind)")
for ident, ts in rows:
    nq = [t for t in ts if t.kind == "qs"]
    ne = [t for t in ts if t.escalation in ESCALATIONS]
    nb = [t for t in ts if t.blocks]
    nc = [t for t in ts if t.severity == "CRITICAL"]
    if nq or ne or nb or nc:
        names = sorted({f"{t.kind}:{t.tid}" for t in nq + ne + nb})
        print(f"  {ident:6} {len(ts):>7} {len(nq):>3} {len(ne):>3} {len(nb):>6} {len(nc):>4}   {', '.join(names[:6])}")
P.done()
Q.guard(before_real)
