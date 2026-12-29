# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ad4b3f2ee07b128c8c091764fa4dc02506768c2df224a82b2eb6e011cc43699c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Every severity stated in the stored answers, read on the 4 declared scales by the reader as dispatched and by the one in this tree.
usage: e_levels_old_and_new.py <ordinal_gate.py as dispatched>"""
import collections, glob, importlib.util, json, os, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow_joint")
from bench import ordinal_gate as new
import runner_core as core
spec = importlib.util.spec_from_file_location("ordinal_gate_before", sys.argv[1]); old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
said, files = collections.Counter(), 0
for f in glob.glob(str(ROOT / "bench/logs/**/r*_*.json"), recursive=True):
    try: d = json.load(open(f, encoding="utf-8"))
    except Exception: continue
    text = d.get("response") or d.get("text") or d.get("content") if isinstance(d, dict) else None
    if isinstance(text, str):
        files += 1
        for m in re.finditer(core._SEV_STATED, text, re.M): said[m.group(2)] += 1
print(f"{files} stored answers, {sum(said.values())} stated severities, {len(said)} different")
for domain in ("engineering", "software", "biology", "chemistry"):
    other = {w: (a, b) for w in said if (a := old.counted_severity(w, domain)) != (b := new.counted_severity(w, domain))}
    print(f"  {domain:12} read otherwise: {sum(said[w] for w in other)} in {len(other)} forms", dict(list(other.items())[:6]))
