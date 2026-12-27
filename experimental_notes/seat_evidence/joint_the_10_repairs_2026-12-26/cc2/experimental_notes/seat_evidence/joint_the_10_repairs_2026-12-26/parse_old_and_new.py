# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0c07c824e3e09967f221ae7ec492458431d1550543f05dd8d16fbeb13a545bf1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Parse 1 reply with the parser as it is (`new`) and as it was before this batch's last changes
(`old`, rebuilt by reversing since_the_blind_round.diff into /tmp/cc2_old/bench). Each runs in its
own process. Usage: parse_old_and_new.py <reply file> [model id]. Prints 1 line per finding."""
import json, os, subprocess, sys, pathlib
REPO = pathlib.Path(__file__).resolve().parents[3]
CHILD = r'''
import sys, json, os, io, contextlib
sys.path[:0] = [sys.argv[1], sys.argv[2], sys.argv[3]]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow")
log = io.StringIO()
with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
    import runner_core
    text = open(sys.argv[4], encoding="utf-8").read()
    out = runner_core.parse_findings(sys.argv[5], 1, text)
print(json.dumps([[f.finding_id, (f.description or "")[:60], bool(f.proposed_fix),
                   (f.proposed_fix or "")[:70]] for f in out]))
'''
reply, model = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "CC2")
for name, first in (("old", "/tmp/cc2_old/bench"), ("new", str(REPO / "bench"))):
    r = subprocess.run([sys.executable, "-c", CHILD, first, str(REPO / "bench"), str(REPO), reply, model],
                       capture_output=True, text=True, timeout=120,
                       env={**os.environ, "CDSFL_SHADOW_LOG_DIR": "/tmp/cc2_shadow"})
    lines = r.stdout.strip().splitlines()
    try:
        rows = json.loads(lines[-1])
    except Exception:
        print(name, "ERROR", r.stderr[-800:]); continue
    print(f"{name}: {len(rows)} finding(s)")
    for row in rows:
        print(f"   {row[0]:<22} fix={row[2]!s:<5} | {row[1]!r}")
