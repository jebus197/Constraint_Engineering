# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0432fa3e132ac2225f82fecb9db622cce213f821bbb1de806f44df363aa1a8d4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D over the stored answers: which whole answers (no finding, no verdict read) are filed as 1 finding although they say they have
nothing to file, and which are dropped. Prints both kinds."""
import glob, json, os, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow_joint")
import runner_core as core, experiment_11_orchestrator as orch
core._log = lambda s: None
n, seen, filed, dropped = 0, set(), [], []
for f in sorted(glob.glob(str(ROOT / "bench/logs/**/r*_*.json"), recursive=True)):
    try: d = json.load(open(f, encoding="utf-8"))
    except Exception: continue
    t = d.get("response") or d.get("text") or d.get("content") if isinstance(d, dict) else None
    if not isinstance(t, str) or len(t.strip()) <= 50 or t in seen: continue
    seen.add(t); n += 1
    if not orch.found_nothing(t) or len(t) > 20000: continue
    try: fs = core.parse_findings("Opus", 1, t)
    except Exception as e: print("RAISED", f, e); continue
    where = "/".join(f.split("/")[-2:])[:70]
    if any(x.finding_id.endswith("_UNSTRUCTURED") for x in fs): filed.append((where, t))
    elif not fs and orch.found_nothing(t, whole=True) and not core.verdict_lines(t): dropped.append((where, t))
print(f"{n} different stored answers")
for title, rows in (("filed as 1 block although they say so", filed), ("dropped", dropped)):
    print(f"== {title}: {len(rows)}")
    for where, t in rows[:30]: print(f"  {where} [{len(t)}]: {' '.join(t.split())[:260]}")
