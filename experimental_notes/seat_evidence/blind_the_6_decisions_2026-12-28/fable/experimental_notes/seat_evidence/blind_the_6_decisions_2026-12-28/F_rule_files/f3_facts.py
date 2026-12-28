# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8cbe60b8f565fe7de76ca9cca9088a7783ad5c270cecca6bd357d96218983135
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
import re, os, io, math, tokenize, glob
R = "/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_panel_9w4q33x9/repo/"
def rd(f): return io.open(R + f, encoding="utf-8", errors="replace").read()
def norm(s): return re.sub(r"\s+", " ", s)
def g(f, pat, maxn=12, w=190, flags=0, back=70):
    p = R + f
    if not os.path.exists(p): print("  [missing]", f); return
    rx = re.compile(pat, flags); n = 0; tot = 0
    for i, l in enumerate(io.open(p, encoding="utf-8", errors="replace")):
        m = rx.search(l)
        if m:
            tot += 1
            if n < maxn:
                s = max(0, m.start() - back); print("  %s:%d: %s" % (f, i + 1, l[s:s + w].rstrip("\n"))); n += 1
    print("  -> %s /%s/ total matching lines: %d" % (f, pat, tot))
print("(a) QUOTES as whitespace-normalised substrings of sources")
Q = {"board": "As for board policy, this should remain a major milestone event only. But we will adopt the attached Grok advisory as our working methodology for the rest of the project, so the board only runs at the start of each major experiment.",
     "w1": "Both matters should be considered closed.",
     "paid": "No paid dispatch can happen without my express authorisation.",
     "autonomy": "You should ensure you do what is need to maintain this autonomy, up until the start of the Orchestrator experiment. Then we can decide if its something we should keep."}
SRC = ["experimental_notes/advisories/ASSESSMENT_Orchestrator_Advisory_Milestone_Only_Boards_Cy_Monitoring_Final_2026-12-08.md", "bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py", "experimental_notes/CDSFL_MASTER_TASK_LIST.md", "resources/RECOVERY.md", ".claude/CLAUDE.md", "experimental_notes/THE_STANDING_GOAL.md"]
for k, q in Q.items():
    for s in SRC:
        t = norm(rd(s)); c = t.count(q)
        if c:
            i = t.find(q); print("  %s: %d x in %s | before: ...%s" % (k, c, s, t[max(0, i - 110):i]))
print("(b)"); g("bench/reference_runner_v3.py", r"hardened_gate_enabled", 6)
g("bench/reference_runner_v3.py", r"gamma_alt_threshold: float", 3, 400, back=0)
print("(c)"); g("hooks/ticket_queue_gate.py", r"(?i)paus|2026-10-29|switch|PAUSED|\.paused|marker", 14)
print("(d)"); g("hooks/work_not_narrate.py", r"(?i)\boff\b|no-op|noop|retir|WORK_NOT_NARRATE|11-25|unregister|not registered", 14)
for sf in (".claude/settings.json", ".claude/settings.local.json"):
    if os.path.exists(R + sf):
        t = rd(sf); print("  ", sf, "hook names:", sorted(set(re.findall(r"[\w\-/~.]*hooks/[\w\-.]+\.py", t))))
    else: print("  ", sf, "missing")
print("(e) B20 / B218 / W1 status")
ml = rd("experimental_notes/CDSFL_MASTER_TASK_LIST.md").split("\n")
for n in (1366, 2557, 2259, 791):
    l = ml[n - 1]; print("  line %d len %d: %s" % (n, len(l), l[:230]))
    print("     status fragments:", [m.group(0) for m in re.finditer(r"\[(COMPLETED|CLOSED|DONE|OPEN|PARKED|BLOCKED)[^\]]{0,60}\]", l)][:6])
g("experimental_notes/CDSFL_MASTER_TASK_LIST.md", r"^\| `(B20|B218|B127|W1)` \|", 8, 200, back=0)
print("(f) depth script rows")
t = rd("scripts/is_depth_alone_blinkered_2026-11-04.py")
for b in ("SECOND", "FIRST", "INSTRUMENT"): print("  rows with , %s, :" % b, len(re.findall(r'",\s*\n?\s*%s,' % b, t)))
def wilson(k, n, z=1.959963984540054):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d; return round(p, 6), round(c - h, 6), round(c + h, 6)
print("  wilson 4/22:", wilson(4, 22))
print("(g) NUMBER tokens 0.7 in bench/runner_core.py")
with open(R + "bench/runner_core.py", "rb") as fh:
    print("  ", [(tk.start[0], tk.string) for tk in tokenize.tokenize(fh.readline) if tk.type == tokenize.NUMBER and tk.string in ("0.7", "0.70", ".7")])
print("(h) test_no_frozen_severity_cut_remains")
for p in glob.glob(R + "bench/tests/*.py"):
    try: tt = io.open(p, encoding="utf-8", errors="replace").read()
    except Exception: continue
    if "def test_no_frozen_severity_cut_remains" in tt: print("  def in", p[len(R):])
print("(j)"); g("experimental_notes/The_Orchestrator_Run_Analysis_2026-12-26.md", r"(?i)6 rounds|converged|25 and 26|25/26|2026-12-25", 6)
print("(k)"); g("experimental_notes/advisories/ASSESSMENT_Orchestrator_Advisory_Commit_Board_Refusals_2026-11-24.md", r"(?i)2026-12-01|1 December|^#+ |^\*\*(Section|S)?\s*\d", 20, 110, back=0)
print("(l)"); g("bench/directives/universal/panel_brief_template.md", r"(?i)compos", 6, 260)
print("(n)"); g("scripts/the_claude_md_index_2026-11-26.py", r"characters|len\(|import |subprocess", 14, 150, back=0)
cm = rd(".claude/CLAUDE.md")
i0 = cm.find("<!-- CLAUDE-MD-INDEX: END -->"); print("  total chars", len(cm), "chars after INDEX END marker", len(cm) - i0 if i0 >= 0 else None, " '## ' headings:", len(re.findall(r"(?m)^## ", cm)), " UNMECHANISED rows:", cm.count("| **UNMECHANISED** |"))
print("(p)"); g(".claude/CLAUDE.md", r"express consent|2026-12-23|23 December|board-is-not-the-suite", 14, 330)
print("(q)"); g(".claude/CLAUDE.md", r"\bC1\b|\bC2\b", 10, 300)
print("(r)"); g(".claude/CLAUDE.md", r"-SIM\b|8 August|2026-08-08", 10, 260)
print("(t)"); g(".claude/CLAUDE.md", r"29 July|2026-07-29", 8, 300)
print("(u)"); g(".claude/CLAUDE.md", r"`disc`|`dis`|`ds`", 10, 330)
