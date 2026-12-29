# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 234b538ef214eae130a3925cacd7e1f525411eb2680ed3e0612f1658f30d9225
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The 1 command of my verdict. Run from the root of the project. It calls, 1 after the other and without pytest's runner: my 3 falsifiers on the
repaired files, the 5 existing test files that hold my cases or the chain (by hand), and counts the rows of deliberate faults that find their text."""
import json, os, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]
E = pathlib.Path(__file__).parent
env = {**os.environ, "CDSFL_SHADOW_LOG_DIR": os.environ.get("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")}
bad = 0
for script in ("a_rk_falsifier.py", "a_key_search_falsifier.py", "d_no_text_falsifier.py"):
    r = subprocess.run([sys.executable, str(E / script)], cwd=ROOT, env=env, capture_output=True, text=True)
    print(f"{script}: exit {r.returncode}"); bad += r.returncode != 0
for test in ("test_severity_proof_2026-09-07.py", "test_key_access_forensics.py", "test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py",
             "test_arc_containment_gates_2026-09-08.py", "test_score_exam.py"):
    r = subprocess.run([sys.executable, str(E / "by_hand.py"), f"bench/tests/{test}"], cwd=ROOT, env=env, capture_output=True, text=True)
    last = (r.stdout.strip().splitlines() or ["nothing printed"])[-1]
    print(last); bad += " 0 failed" not in last
d = json.loads((ROOT / "experimental_notes/data/deliberate_breaks_2026-12-23.json").read_text())
src = {}
lost = [c[1] for v in d.values() for c in v.get("cases", []) if c[2] not in src.setdefault(c[0], (ROOT / c[0]).read_text() if (ROOT / c[0]).is_file() else "")]
print(f"rows of deliberate faults: {sum(len(v.get('cases', [])) for v in d.values())}, whose text is not found: {len(lost)}"); bad += bool(lost)
print("MAY LAND WITH MY REPAIR" if not bad else f"{bad} PART(S) RED")
sys.exit(bool(bad))
