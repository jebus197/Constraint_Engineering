# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 89b8f7cfdc043754299687d10769c2ab8ef2ac7902afd304de96aabb850fe887
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# Question D (cc2 fork): which (answer, finding name) pairs differ between 2 scans of the archive.
# usage: python3 -B <this file> <before.jsonl> <after.jsonl>
import collections, json, sys
def load(p):
    c = collections.Counter(); d = {}
    for l in open(p):
        r = json.loads(l); k = (r["file"], r["fid"]); c[k] += 1; d.setdefault(k, r)
    return c, d
(b, bd), (a, ad) = load(sys.argv[1]), load(sys.argv[2])
gone, new = b - a, a - b
for who in ("sim", "real"):
    g = {k: n for k, n in gone.items() if bd[k]["who"] == who}
    w = {k: n for k, n in new.items() if ad[k]["who"] == who}
    print(f"{who}: findings gone {sum(g.values())} ({len(g)} names in {len({k[0] for k in g})} answers); new {sum(w.values())}")
    for k, n in sorted(g.items()):
        print(f"   GONE x{n} {k[0].split('/')[2][:40]} | {k[0].split('/')[3][:22]} | {k[1]} | sev {bd[k]['sev']} | {bd[k]['desc'][:90]!r}")
    for k, n in sorted(w.items()):
        print(f"   NEW  x{n} {k[0].split('/')[2][:40]} | {k[0].split('/')[3][:22]} | {k[1]} | sev {ad[k]['sev']} | {ad[k]['desc'][:90]!r}")
