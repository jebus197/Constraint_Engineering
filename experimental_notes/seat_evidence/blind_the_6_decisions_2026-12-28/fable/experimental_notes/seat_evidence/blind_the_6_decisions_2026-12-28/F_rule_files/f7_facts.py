# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: bd606f48e51cbaf8973c05c49ad95d9e87b7c9e5801a36623015c9a7d6ea2ab2
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
import re, os, io, glob, json
R = "/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_panel_9w4q33x9/repo/"
def lines(f): return io.open(R + f, encoding="utf-8", errors="replace").read().split("\n")
def g(f, pat, maxn=6, w=230, back=90):
    rx = re.compile(pat); n = 0; tot = 0
    for i, l in enumerate(lines(f)):
        m = rx.search(l)
        if m:
            tot += 1
            if n < maxn: s = max(0, m.start() - back); print("  %s:%d: %s" % (f.split("/")[-1], i + 1, l[s:s + w])); n += 1
    print("  -> %s /%s/ lines: %d" % (f, pat, tot))
print("(1) 29 July"); 
for f in ("bench/experiment_11_orchestrator.py", "bench/build_experiment_run.py", "bench/cc2_manager.py"): g(f, r"2026-07-29|29 July|Jul(y)? 29", 4)
print("(2) 8 August SIM ruling")
for f in ("bench/runner_core.py", "bench/reference_runner_v3.py", "bench/evidence.py", "bench/routing.py"): g(f, r"2026-08-08|8 August", 4)
print("(3) _resolve_run_cut body"); L = lines("bench/reference_runner_v3.py")
for i in range(11067, 11112): 
    if L[i - 1].strip(): print("  ", i, L[i - 1][:170])
g("bench/reference_runner_v3.py", r"cfg\.domain_cut_enforced|getattr\(cfg, .domain_cut_enforced", 6)
print("(4) Exp36 on recovery"); g("scripts/cdsfl_recover.py", r"Exp36_Ground_Truth", 4); g("resources/RECOVERY.md", r"Exp36_Ground_Truth", 4, 200)
print("(5) ffafp_stop_gate docstring"); 
for i, l in enumerate(lines("hooks/ffafp_stop_gate.py")[:22]): print("  ", i + 1, l[:160])
H = os.path.expanduser("~")
print("(6) parked marker text / pause verbatim")
p = H + "/.claude/hooks/.work_not_narrate_PARKED"
if os.path.exists(p): print("  ", io.open(p, encoding="utf-8", errors="replace").read()[:500].replace("\n", " | "))
p = H + "/.claude/.ticket_queue/paused_by_founder.json"
if os.path.exists(p):
    d = json.load(open(p)); print("   verbatim:", str(d.get("verbatim"))[:300]); print("   note:", str(d.get("note"))[:260])
print("(7) panel before landing 26 Nov"); 
for p in sorted(glob.glob(R + "experimental_notes/*2026-11-26*"))[:40]:
    b = os.path.basename(p)
    if re.search(r"(?i)panel|cut|sever", b): print("   ", b)
