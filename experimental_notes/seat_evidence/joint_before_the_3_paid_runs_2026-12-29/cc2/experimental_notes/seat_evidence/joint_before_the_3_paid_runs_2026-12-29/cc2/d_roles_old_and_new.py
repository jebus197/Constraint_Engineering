# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6cdb44f6a867eaff1be3c7623d95c57dff67834ecf924edfee6ee5be1589467c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Who is accused, by the scorer as dispatched and by the one in this tree, over every stored finding that names a claim of a text,
and over the 2 real answers of 29 December. No key is read. usage: d_roles_old_and_new.py <score_exam.py as dispatched>"""
import glob, importlib.util, json, os, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow_joint")
from bench import score_exam as new
spec = importlib.util.spec_from_file_location("score_exam_before", sys.argv[1]); old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
seen, rows = set(), []
for rep in sorted(glob.glob(str(ROOT / "bench/logs/**/*_report.json"), recursive=True)):
    if re.search(r"exp5[0-3]", rep): continue
    try: entries = json.load(open(rep)).get("registry", {}).get("entries", {})
    except Exception: continue
    for cid, e in (entries.items() if isinstance(entries, dict) else ()):
        t = (e.get("description") or "")
        m = re.search(r"\b([A-Z]{2})-\d{2}\b(?!-REF)", new._normalise(t))
        if m and t not in seen: seen.add(t); rows.append((f"{os.path.basename(os.path.dirname(rep))[:28]} {cid}", m.group(1), t))
stored = len(rows)
for f in sorted((ROOT / "experimental_notes/evidence/the_cells_2026-12-28/a_round_with_real_reviewers/answered").rglob("*")):
    if f.is_file():
        import runner_core as core; core._log = lambda s: None
        for g in core.parse_findings("Opus", 0, f.read_text(encoding="utf-8", errors="replace")):
            m = re.search(r"\b([A-Z]{2})-\d{2}\b(?!-REF)", new._normalise(g.description))
            if m and g.description not in seen: seen.add(g.description); rows.append((f"{f.name[:26]} {g.finding_id}", m.group(1), g.description))
names = lambda s: ",".join(sorted(s)) or "-"
n = 0
for where, prefix, t in rows:
    a, b = old.claim_roles(t, prefix), new.claim_roles(t, prefix)
    if (a[0], a[3]) != (b[0], b[3]):
        n += 1; print(f"{where}: accused {names(a[0])} -> {names(b[0])}; beside {names(a[3])} -> {names(b[3])}\n     {' '.join(t.split())[:330]}")
print(f"{stored} stored findings and {len(rows) - stored} of the 2 real answers name a claim; {n} are read otherwise")
