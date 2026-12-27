# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 86a8bdc9dfba33443c9ec786438ef553eb7feefef93dc9ce07daa1dadbdec442
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat `fable`: the archive as read by the reader of the joint round (reverse of since_the_joint_round.diff) and by the
present one, from the 2 files a_archive_scan.py wrote. Counts what was read before and is not read now, and what changed."""
import collections, json, pathlib, re, sys
old = json.loads(pathlib.Path("/tmp/fable_closing_joint.json").read_text())
new = json.loads(pathlib.Path("/tmp/fable_closing_now.json").read_text())
words = lambda f: "" if f[0].endswith("UNSTRUCTURED") else re.sub(r"[\s*`]+", "", f[4] or "")
c = collections.Counter()
ex = collections.defaultdict(list)
for path in old:
    o, n = old[path]["findings"], new[path]["findings"]
    c["answers"] += 1
    c["findings before"] += len(o); c["findings now"] += len(n)
    if [f[:8] for f in o] == [f[:8] for f in n]:
        c["answers read the same"] += 1
        continue
    c["answers read differently"] += 1
    nw = collections.Counter(words(f)[:120] for f in n if words(f))
    ow = collections.Counter(words(f)[:120] for f in o if words(f))
    lost = [f for f in o if words(f) and not nw[words(f)[:120]]]
    # the same words may stand under another name now; lost for good only when no finding now holds them
    lost = [f for f in lost if not any(words(f)[:60] in words(g) or (words(g) and words(g)[:60] in words(f)) for g in n)]
    if lost:
        c["findings with words read before, whose words no finding holds now"] += len(lost)
        ex["lost"].append((path, [(f[0], f[1], f[4][:80]) for f in lost[:3]]))
    gained = [f for f in n if words(f) and not any(words(f)[:60] in words(g) or (words(g) and words(g)[:60] in words(f)) for g in o)]
    if gained:
        c["findings with words that are new"] += len(gained)
        ex["gained"].append((path, [(f[0], f[1], f[4][:80]) for f in gained[:3]]))
    on, nn = {f[0]: f for f in o}, {f[0]: f for f in n}
    for k in set(on) & set(nn):
        a, b = on[k], nn[k]
        for i, what in ((1, "severity"), (2, "class"), (5, "repair"), (6, "test"), (4, "words")):
            if a[i] != b[i]:
                c[f"same name, other {what}"] += 1
                if what in ("repair", "test", "severity") and len(ex[what]) < 400:
                    ex[what].append((path, k, a[i], b[i]))
for k, v in sorted(c.items()):
    print(f"{v:6d}  {k}")
for kind in ("lost", "gained"):
    print("---", kind, len(ex[kind]), "answers")
    for path, rows in ex[kind][:12]:
        print("  ", pathlib.Path(path).parent.name[:40], pathlib.Path(path).name[:30], rows)
r = ex["repair"]
print("--- repairs that differ:", len(r), "| had 1, has none now:", sum(1 for x in r if x[2] and not x[3]), "| had none, has 1:", sum(1 for x in r if not x[2] and x[3]),
      "| now shorter:", sum(1 for x in r if x[2] and x[3] and len(x[3]) < len(x[2])), "| now longer:", sum(1 for x in r if x[2] and x[3] and len(x[3]) > len(x[2])))
for x in [x for x in r if x[2] and not x[3]][:6]:
    print("   HAD A REPAIR, NONE NOW:", pathlib.Path(x[0]).parent.name[:40], pathlib.Path(x[0]).name[:30], x[1], repr(x[2][:200]))
t = ex["test"]
print("--- tests that differ:", len(t), "| had 1, none now:", sum(1 for x in t if x[2] and not x[3]), "| had none, has 1:", sum(1 for x in t if not x[2] and x[3]), "| another:", sum(1 for x in t if x[2] and x[3]))
for x in [x for x in t if x[2] and not x[3]][:6]:
    print("   HAD A TEST, NONE NOW:", pathlib.Path(x[0]).parent.name[:40], pathlib.Path(x[0]).name[:30], x[1], repr(x[2][:120]))
for x in [x for x in t if x[2] and x[3]][:6]:
    print("   ANOTHER TEST:", pathlib.Path(x[0]).parent.name[:40], pathlib.Path(x[0]).name[:30], x[1], len(x[2]), len(x[3]))
json.dump({k: v for k, v in ex.items()}, open("/tmp/fable_closing_two_readings.json", "w"))
