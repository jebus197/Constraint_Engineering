# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 76ce10865f2a61d4081b88e3946e0b6422cd455422e3f866a97511ef7c4f054f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
import re, sys, io
R = "/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_panel_9w4q33x9/repo/"
diff = io.open(R + "experimental_notes/evidence/the_6_decisions_2026-12-28/lands_now.diff", encoding="utf-8").read().split("\n")
cm = io.open(R + ".claude/CLAUDE.md", encoding="utf-8").read()
sg = io.open(R + "experimental_notes/THE_STANDING_GOAL.md", encoding="utf-8").read()
cml = cm.split("\n")
print("CLAUDE.md chars", len(cm), "lines", len(cml))
mk = [(i + 1, l) for i, l in enumerate(cml) if "CLAUDE-MD-REFRESH" in l]
print("MARKERS in real CLAUDE.md:", len(mk))
# find file sections in diff
starts = [(i, l) for i, l in enumerate(diff) if l.startswith("diff --git")]
def section(name):
    for k, (i, l) in enumerate(starts):
        if name in l:
            j = starts[k + 1][0] if k + 1 < len(starts) else len(diff)
            return i, j
for name, real in ((".claude/CLAUDE.md", cm), ("experimental_notes/THE_STANDING_GOAL.md", sg)):
    a, b = section("b/" + name)
    print("==== %s diff lines %d..%d" % (name, a + 1, b))
    plus_markers = [(i + 1, diff[i]) for i in range(a, b) if diff[i].startswith("+") and "CLAUDE-MD-REFRESH" in diff[i]]
    minus_markers = [(i + 1, diff[i]) for i in range(a, b) if diff[i].startswith("-") and "CLAUDE-MD-REFRESH" in diff[i]]
    ctx_markers = [(i + 1, diff[i]) for i in range(a, b) if not diff[i].startswith(("+", "-")) and "CLAUDE-MD-REFRESH" in diff[i]]
    print("  + marker lines in diff:", len(plus_markers), " - marker lines:", len(minus_markers), " context/hunk-header:", len(ctx_markers))
    for x in ctx_markers: print("   CTX", x[0], x[1][:110])
    reallines = real.split("\n")
    realset = set(reallines)
    # hunks
    hunks = []; cur = None
    for i in range(a, b):
        l = diff[i]
        if l.startswith("@@"):
            m = re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", l)
            cur = {"dl": i + 1, "new": int(m.group(3)), "lines": []}
            hunks.append(cur)
        elif cur is not None and not l.startswith(("diff --git", "index ", "--- ", "+++ ")):
            cur["lines"].append((i + 1, l))
    notapplied = 0
    for h in hunks:
        n = h["new"]
        for dl, l in h["lines"]:
            if l.startswith("-"): continue
            body = l[1:]
            if n - 1 >= len(reallines) or reallines[n - 1] != body:
                notapplied += 1
                if notapplied <= 8: print("   MISMATCH diff line", dl, "real line", n, repr(body[:70]), "vs", repr(reallines[n - 1][:70]) if n - 1 < len(reallines) else None)
            n += 1
    print("  hunks:", len(hunks), " lines of + / context not matching real file at stated position:", notapplied)
    # groups of changes per hunk: contiguous runs of -/+ lines
    QUO = re.compile(r'\*"(.+?)"\*|“(.+?)”|"([^"\n]{3,}?)"')
    ITAL = re.compile(r'(?<!\*)\*([^*\n]{3,}?)\*(?!\*)')
    ngroups = 0; groups_without_marker = []
    for h in hunks:
        n = h["new"]; run = []; runs = []
        for dl, l in h["lines"]:
            if l.startswith(("+", "-")):
                run.append((dl, l, n))
            else:
                if run: runs.append(run); run = []
            if not l.startswith("-"): n += 1
        if run: runs.append(run)
        for run in runs:
            ngroups += 1
            minus = "\n".join(l[1:] for _, l, _ in run if l.startswith("-"))
            plus = "\n".join(l[1:] for _, l, _ in run if l.startswith("+"))
            hasm = "CLAUDE-MD-REFRESH" in plus
            firstreal = [nn for _, l, nn in run if l.startswith("+")]
            tag = "diff %d-%d real %s" % (run[0][0], run[-1][0], (str(firstreal[0]) + "-" + str(firstreal[-1])) if firstreal else "-")
            if not hasm: groups_without_marker.append(tag)
            # quotes: join wrapped lines with space for comparing
            mj = re.sub(r"\s+", " ", minus); pj = re.sub(r"\s+", " ", plus)
            mq = set(m.group(0) for m in QUO.finditer(mj)) | set(m.group(0) for m in ITAL.finditer(mj))
            pq = set(m.group(0) for m in QUO.finditer(pj)) | set(m.group(0) for m in ITAL.finditer(pj))
            lost = sorted(q for q in mq if q not in pj)
            new = sorted(q for q in pq if q not in mj)
            if lost or new:
                print("  GROUP", tag, "marker" if hasm else "NO-MARKER")
                for q in lost: print("     QUOTED/ITALIC SPAN IN - BUT NOT IN +:", q[:200])
                for q in new: print("     NEW QUOTED/ITALIC SPAN IN +:", q[:260])
    print("  change groups:", ngroups, " groups with no marker inside:", len(groups_without_marker))
    for g in groups_without_marker: print("     NO-MARKER GROUP", g)
print("==== all markers in real CLAUDE.md")
for n, l in mk: print(n, l[:150])
