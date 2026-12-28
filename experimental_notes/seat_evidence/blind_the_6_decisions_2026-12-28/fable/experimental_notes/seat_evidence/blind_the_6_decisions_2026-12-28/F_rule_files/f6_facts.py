# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0f62ca1ce2d6ae6d9f987e8789f6a0dd1e2bb6951660353c8778649219bb946a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
import re, os, io, glob
R = "/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_panel_9w4q33x9/repo/"
def lines(f): return io.open(R + f, encoding="utf-8", errors="replace").read().split("\n")
def show(f, a, b, w=190):
    L = lines(f)
    for i in range(a, min(b, len(L)) + 1): print("  %s:%d: %s" % (f.split("/")[-1], i, L[i - 1][:w]))
print("(1) index script path resolution"); show("scripts/the_claude_md_index_2026-11-26.py", 44, 62, 150)
print("(2) GUARDS string")
pc = io.open(R + "hooks/pre-commit", encoding="utf-8", errors="replace").read()
for m in re.finditer(r'(?m)^(\w*GUARDS)="([^"]*)"', pc):
    toks = m.group(2).split(); py = [t for t in toks if t.endswith(".py")]
    print("   %s at line %d: tokens %d, .py %d, unique .py %d, existing %d" % (m.group(1), pc[:m.start()].count("\n") + 1, len(toks), len(py), len(set(py)), sum(os.path.exists(R + t) for t in set(py))))
print("(3) allowedTools in bench/*.py and scripts/*.py")
n = 0
for p in sorted(glob.glob(R + "bench/*.py") + glob.glob(R + "scripts/*.py") + glob.glob(R + "bench/*.sh")):
    try: L = io.open(p, encoding="utf-8", errors="replace").read().split("\n")
    except Exception: continue
    for i, l in enumerate(L):
        if re.search(r"allowedTools|allowed_tools|disallowedTools", l) and n < 16:
            print("   %s:%d: %s" % (p[len(R):], i + 1, l.strip()[:200])); n += 1
print("(4) SIM label lines in runner"); show("bench/reference_runner_v3.py", 596, 607, 200)
cm = lines(".claude/CLAUDE.md")
print("(5) CLAUDE.md 793-797"); 
for i in range(793, 798): print("  ", i, cm[i - 1][:420])
print("(6) CLAUDE.md 1108-1124");
for i in range(1108, 1125): print("  ", i, cm[i - 1][:200])
print("(7) disc aliases in bench/ticket code")
n = 0
for p in sorted(glob.glob(R + "bench/*.py") + glob.glob(R + "scripts/harvest_tickets*.py") + glob.glob(R + "scripts/task_list_markers.py")):
    try: L = io.open(p, encoding="utf-8", errors="replace").read().split("\n")
    except Exception: continue
    for i, l in enumerate(L):
        if re.search(r"""['"]dis['"]\s*:\s*['"]disc['"]|['"]ds['"]\s*:\s*['"]disc['"]|LEGACY_ALIAS|_KIND_ALIASES|KIND_ALIAS""", l) and n < 12:
            print("   %s:%d: %s" % (p[len(R):], i + 1, l.strip()[:200])); n += 1
print("(8) SIM ruling date in CLAUDE.md section 1266-1296")
for i in range(1266, 1297):
    if re.search(r"2026-08-0\d|August|ruling|SIM", cm[i - 1]): print("  ", i, cm[i - 1][:260])
