# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4c7434f4a853bdf4331d4a899222bcacc5ba44a1edcc9942fd0dcd8feca3301f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QF6. EVERY ENTRY OF THE REAL LIST, DRY RUN THROUGH THE CLOSE TOOL IN A TEMPORARY COPY.

The repaired tool refuses a marker that is not directly under its entry's own heading. If
that refusal fired for ANY real entry the tool could no longer close it, so this counts the
refusals by their reason over every entry the list holds. Exit 1 if one entry that is not
DONE is refused, or a DONE one is refused for any reason but being DONE.
"""
import collections
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qf_common as Q
import task_list_markers as tlm

before = Q.real_digests()
closer = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Q.CLOSER
P = Q.Project(closer_script=closer)
try:
    entries = tlm.parse_entries(P.list)
    why, wrong, would = collections.Counter(), [], collections.Counter()
    for e in entries:
        rec = P.close(e.ident, dry_run=True)
        r = rec["refused"]
        kind = ("not refused" if not r else "already DONE" if "already DONE" in r
                else "QUOTATION" if "quotation" in r else "OTHER: " + r[:50])
        why[(e.state, kind)] += 1
        if (e.state == "DONE") != (kind == "already DONE") or kind.startswith(("QUOT", "OTHER")):
            wrong.append((e.ident, e.state, r))
        for w in rec.get("apply_would_refuse") or []:
            would[w.split(":", 1)[-1].strip()[:60]] += 1
    print(f"entries dry-run: {len(entries)}")
    for k, v in sorted(why.items()):
        print(f"   state {k[0]:<9} -> {k[1]}: {v}")
    print(f"an apply would be refused beforehand (with the rehearsal's own evidence and "
          f"verification) for: {dict(would) or 0}")
    print(f"entries refused for a reason other than being DONE: {len(wrong)} {wrong[:5]}")
finally:
    P.done()
Q.guard(before)
if wrong:
    print("FALSIFIED")
    raise SystemExit(1)
print("NOT FALSIFIED")
