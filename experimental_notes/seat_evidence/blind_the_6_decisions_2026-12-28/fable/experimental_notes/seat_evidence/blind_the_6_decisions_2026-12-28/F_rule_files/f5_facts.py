# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 49979786b0b876a44adbfe1162f3ec0d3a92cabee885b945e8965d85409737bd
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
import re, os, io, json, time
R = "/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_panel_9w4q33x9/repo/"
def lines(f): return io.open(R + f, encoding="utf-8", errors="replace").read().split("\n")
ml = lines("experimental_notes/CDSFL_MASTER_TASK_LIST.md")
print("(1) task marker lines")
for i, l in enumerate(ml):
    if re.match(r"<!-- task: (B20|B218|B127|W1) \|", l): print("  ", i + 1, l[:200])
print("   B20 next 3 lines:", [x[:160] for x in ml[1366:1369]])
print("(2) SMOKE_GUARDS")
pc = io.open(R + "hooks/pre-commit", encoding="utf-8", errors="replace").read()
m = re.search(r'\nSMOKE_GUARDS="([^"]*)"', pc)
if m: print("   SMOKE_GUARDS entries:", len(m.group(1).split()), m.group(1).split())
else: print("   no SMOKE_GUARDS=\"...\" literal;", [x[:120] for x in re.findall(r".*SMOKE_GUARDS=.*", pc)][:4])
m = re.search(r'\nGUARDS="([^"]*)"', pc); print("   GUARDS entries:", len(m.group(1).split()) if m else None)
print("(3) gamma threshold date"); rr = lines("bench/reference_runner_v3.py")
for i in range(1890, 1946):
    if re.search(r"2026-10-2\d|0\.30|was 0\.3", rr[i - 1]): print("  ", i, rr[i - 1][:170])
print("(4) P6 / principle names"); ds = lines("bench/development_standard.py")
for i, l in enumerate(ds):
    if re.search(r'^\s*name="', l): print("  ", i + 1, l.strip()[:100])
print("(5) RECOVERY.md headings (first 6)"); rc = lines("resources/RECOVERY.md"); n = 0
for i, l in enumerate(rc):
    if l.startswith("#"):
        print("  ", i + 1, l[:150]); n += 1
        if n >= 6: break
print("(6) files:", {f: os.path.exists(R + f) for f in ("hooks/chunk_the_board.py", "scripts/harvest_tickets_2026-10-17.py", "scripts/task_list_markers.py", "hooks/task_list_pulse.py")})
H = os.path.expanduser("~")
for p in (H + "/.claude/.ticket_queue/paused_by_founder.json", H + "/.claude/hooks/.work_not_narrate_PARKED"):
    if os.path.exists(p):
        st = os.stat(p); print("   EXISTS", p.replace(H, "~"), "mtime", time.strftime("%Y-%m-%d %H:%M", time.gmtime(st.st_mtime)), "size", st.st_size)
        if p.endswith(".json"):
            try:
                d = json.load(open(p)); print("     keys:", sorted(d.keys()), "paused_at:", d.get("paused_at"))
            except Exception as e: print("     unreadable:", type(e).__name__)
    else: print("   MISSING", p.replace(H, "~"))
print("(7) versions installed vs the removed text")
old = {"sympy": "1.14.0", "z3-solver": "4.16.0", "numpy": "2.0.2", "scipy": "1.13.1", "statsmodels": "0.14.6", "mpmath": "1.3.0", "uncertainties": "3.2.3", "pint": "0.25.3", "astropy": "7.2.0", "pulp": "3.3.0", "pandas": "2.3.3", "pytest": "8.4.2", "ruff": "0.15.9", "mypy": "1.19.1", "bandit": "1.8.6"}
from importlib import metadata
diff = 0
for k, v in old.items():
    try: cur = metadata.version(k)
    except Exception: cur = "NOT-INSTALLED"
    flag = "" if cur.startswith(v) else "  <-- differs"
    diff += bool(flag); print("   %-14s old %-8s now %s%s" % (k, v, cur, flag))
print("   differing:", diff, "of", len(old))
