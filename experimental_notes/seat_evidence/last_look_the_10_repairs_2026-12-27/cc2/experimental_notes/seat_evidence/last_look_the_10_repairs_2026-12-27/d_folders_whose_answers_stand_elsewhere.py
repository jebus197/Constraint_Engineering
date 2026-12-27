# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a9b014cec901a7137fffc83f1851bc3c671c57bf71308e42af48d872011071f1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D: the 8 run folders that hold stored answers but are not among the 102 the entry counts,
because each of their answers is counted once, under another folder (registers.answers). For each:
the folder that holds the same answers, whether that folder is named in the entry
`changed-or-lost-by-the-reader-of-the-answers`, and whether the folder itself has a report.
Complete list. Nothing is written.
    python3 <this file>
"""
import collections, hashlib, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26"))
from registers import answers  # noqa: E402

reg = json.loads((ROOT / "bench/directives/universal/archived_run_confounds.json").read_text())
[entry] = [c for c in reg["confounds"] if c.get("id") == "changed-or-lost-by-the-reader-of-the-answers"]
kept = {}
for p in answers():
    d = json.loads(pathlib.Path(p).read_text(errors="replace"))
    if len(d["response"] or "") > 200:
        kept[hashlib.sha256(f"{d['model_label']} {d['response']}".encode()).hexdigest()] = pathlib.Path(p).parent.name
counted = set(kept.values())
twins = collections.defaultdict(collections.Counter)
for f in sorted({p.resolve() for p in (ROOT / "bench/logs").glob("*/r*_*.json")}):
    if f.parent.name in counted:
        continue
    try:
        d = json.loads(f.read_text(errors="replace"))
        key = hashlib.sha256(f"{d['model_label']} {d['response']}".encode()).hexdigest()
    except (ValueError, KeyError, TypeError):
        twins[f.parent.name]["(not an answer)"] += 1
        continue
    twins[f.parent.name][kept.get(key, "(no twin: a short answer)")] += 1
for folder, where in sorted(twins.items()):
    report = any((ROOT / "bench/logs" / folder).glob("*_report.json"))
    print(f"{folder}: report {report}; its answers stand under", {w: (n, w in entry["runs"]) for w, n in where.items()})
