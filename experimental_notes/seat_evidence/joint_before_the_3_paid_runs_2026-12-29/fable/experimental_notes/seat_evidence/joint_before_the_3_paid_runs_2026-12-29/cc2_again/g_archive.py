# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4c09fafcced63ab528b5009206c4505d09afe0a75fa0c025b531d4e2f45537d3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 98f8d6347c7d72ec6400293d592ac8915156c6213d343b688b788f570dce6dd1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Every stored answer of the archive, read by the reader as it was dispatched and by the repaired one.
usage: g_archive.py FOLDER_WITH_THE_READER_BEFORE OUT.json"""
import contextlib, io, json, sys, time
from pathlib import Path
before = sys.argv[1]
sys.path[:0] = ([before] if before != "-" else []) + [".", "bench"]
import runner_core
out, t = {}, time.time()
for f in sorted(Path("bench/logs").rglob("r*_*.json")):
    if f.stat().st_size > 5_000_000: continue
    try: d = json.loads(f.read_text(encoding="utf-8"))
    except Exception: continue
    reply = d.get("response") or d.get("raw_response") or d.get("text") if isinstance(d, dict) else None
    if not isinstance(reply, str) or not reply.strip(): continue
    with contextlib.redirect_stdout(io.StringIO()):
        try: fs = runner_core.parse_findings("Seat", 1, reply)
        except Exception as e: out[str(f)] = [f"{type(e).__name__}: {e}"]; continue
    out[str(f)] = [[x.finding_id, x.severity, (x.proposed_fix or "")[:300], x.description[:300], bool(x.falsifier_code)] for x in fs]
Path(sys.argv[2]).write_text(json.dumps(out))
print(runner_core.__file__, len(out), "answers", sum(map(len, out.values())), "findings", f"{time.time()-t:.0f} s")
