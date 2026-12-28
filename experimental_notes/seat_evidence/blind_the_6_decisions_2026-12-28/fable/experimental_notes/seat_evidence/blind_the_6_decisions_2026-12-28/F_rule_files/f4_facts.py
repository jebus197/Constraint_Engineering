# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: de37e5a7293e836ddb1a51acc036a0556d8be9fd093ba050393b48cdb57670f6
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
import re, os, io
R = "/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_panel_9w4q33x9/repo/"
def lines(f): return io.open(R + f, encoding="utf-8", errors="replace").read().split("\n")
def show(f, a, b, w=200):
    L = lines(f)
    for i in range(a, min(b, len(L)) + 1): print("  %s:%d: %s" % (f.split("/")[-1], i, L[i - 1][:w]))
def g(f, pat, maxn=12, w=200, back=70):
    rx = re.compile(pat); n = 0; tot = 0
    for i, l in enumerate(lines(f)):
        for m in rx.finditer(l):
            tot += 1
            if n < maxn:
                s = max(0, m.start() - back); print("  %s:%d: %s" % (f.split("/")[-1], i + 1, l[s:s + w])); n += 1
    print("  -> %s /%s/ matches: %d" % (f, pat, tot))
print("(1) HARDENED_GATE_DEFAULT"); g("bench/reference_runner_v3.py", r"^HARDENED_GATE_DEFAULT\b.*", 3, 160, 0)
print("(2) runner_core 0.70 lines"); show("bench/runner_core.py", 106, 113, 170)
print("(3) B20 line status words")
ml = lines("experimental_notes/CDSFL_MASTER_TASK_LIST.md"); b20 = ml[1365]
for pat in (r"~~", r"COMPLETED", r"\bCLOSED\b", r"2026-12-2[5678]", r"B20 IS (CLOSED|DONE|OPEN)", r"THE RUN (HAS|WAS|TOOK)"):
    ms = [m.start() for m in re.finditer(pat, b20)]
    print("   /%s/ in B20 line: %d" % (pat, len(ms)), [b20[max(0, s - 90):s + 110] for s in ms[-2:]])
print("   B20 line tail:", b20[-420:])
print("(3b) table header above line 1211"); 
for i in range(1195, 1212):
    if ml[i - 1].startswith(("|", "#", "**")) : print("  ", i, ml[i - 1][:150])
print("(4) W1 lines 791-795"); 
for i in range(791, 796): print("  ", i, ml[i - 1][:520])
print("(5) ticket gate"); g("hooks/ticket_queue_gate.py", r"^STATE\b.*|added \d{4}-\d\d-\d\d.*|2026-1\d-\d\d", 8, 170, 30)
print("(6) work_not_narrate PARKED"); show("hooks/work_not_narrate.py", 116, 136, 190); g("hooks/work_not_narrate.py", r"PARKED\b", 10, 170, 60)
print("(7) pre-commit milestone/ladder"); show("hooks/pre-commit", 1800, 1850, 210)
print("(8) runner cut + gamma comments"); show("bench/reference_runner_v3.py", 11012, 11066, 175); show("bench/reference_runner_v3.py", 1930, 1946, 175)
print("(9) run analysis dates"); g("experimental_notes/The_Orchestrator_Run_Analysis_2026-12-26.md", r"2[56] December|25/26|2026-12-2[56]", 6, 170, 60)
print("(10) depth script output lines"); show("scripts/is_depth_alone_blinkered_2026-11-04.py", 226, 250, 170)
