# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a4db0ddcf2566476c81455e71bb371cd2c636c064430aad6a87c55698d2c3d59
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A(b): the same name in both readings with other content (flaw_class alone left out: it
is the per-process hash, not the repair). 1 block per finding: both severities, both descriptions."""
import json, pathlib
E = pathlib.Path(__file__).resolve().parent
a = json.loads((E / "qa_archive_old.json").read_text()); b = json.loads((E / "qa_archive_new.json").read_text())
L = json.loads((E / "qa_lists.json").read_text())
n = 0
for kind, f, i in sorted(L["changed"]):
    o = {x[0]: x for x in a[f][2]}[i]; w = {x[0]: x for x in b[f][2]}[i]
    if o[2:] == w[2:]:
        continue
    n += 1
    print(f"{kind} | {f.split('/')[0][:34]} | {f.split('/')[1][:16]} | {i} | old has {len(a[f][2])} new has {len(b[f][2])}")
    print(f"   old sev {o[2]} len {len(o[3] or '')}: {(o[3] or '')[:120]!r}")
    print(f"   new sev {w[2]} len {len(w[3] or '')}: {(w[3] or '')[:120]!r}")
    if (o[4] or '') != (w[4] or ''):
        print(f"   fix old len {len(o[4] or '')}: {(o[4] or '')[:60]!r} | new len {len(w[4] or '')}: {(w[4] or '')[:60]!r}")
    print(f"   said {[s.split(']', 1)[-1].strip()[:90] for s in b[f][3]][:2]}")
print(n, "findings")
