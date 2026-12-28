# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: dc22217d1af2c602954c9c89b5628b25cd5dad60ead16169b3195a9a7eaaff87
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, joint round: in the 2 exams that were run, how many registry entries accuse no claim, how many of
them the cells let through, and how the cells stop what they stop. No answer key is read: only the run records
and the scorer's own functions.
Run: python3 -B experimental_notes/seat_evidence/joint_the_6_decisions_2026-12-28/B_pass_mark/B_archive_nameless_and_repeats.py
"""
import json, os, pathlib, sys, tempfile
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="fable_shadow_"))
from statsmodels.stats.proportion import proportion_confint
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import score_exam
special, LOGS = score_exam._specialists, REPO / "bench" / "logs"
tot = dict(entries=0, nameless=0, nameless_past=0, stopped=0, only_repeat=0, past=0)
for name, letters in (("exp48_chemistry_exam_live", "CH"), ("exp49_engineering_exam_live", "EN")):
    for run in sorted(LOGS.glob(f"{name}_*")):
        reports = sorted(run.glob("*_report.json"))
        logs = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(run.glob("specialist_verdicts_r*.json"))]
        if not reports or not any(d["final_verdicts"] for d in logs):
            continue
        entries = json.loads(reports[0].read_text(encoding="utf-8"))["registry"]["entries"]
        accused = {}
        for cid, e in entries.items():
            for field in ("description", "proposed_fix", "falsifier_code"):
                subjects, _, named = score_exam.claim_mentions(e.get(field) or "", letters)
                if named:
                    break
            accused[cid] = subjects
        nameless = {c for c, s in accused.items() if not s}
        stopped, past, rejected = set(), set(), set()
        for d in logs:
            stored = d["final_verdicts"]
            entry = {r["finding_id"]: r["canonical_id"] for r in d["verdicts"]}
            without = score_exam._decided([r for r in d["verdicts"] if not special(r)], stored)
            for f in stored:
                a, b = score_exam._LETS_THROUGH[stored[f]], score_exam._LETS_THROUGH[without[f]]
                (past if max(a, b) else stopped).add(entry.get(f))
                if "REJECTED" in (stored[f], without[f]):
                    rejected.add(entry.get(f))
        quiet = (stopped - past) & set(entries)
        row = dict(entries=len(entries), nameless=len(nameless), nameless_past=len(nameless - quiet),
                   stopped=len(quiet), only_repeat=len(quiet - rejected), past=len(set(entries) - quiet))
        print(run.name[:26], row)
        for k in tot:
            tot[k] += row[k]
print("both exams:", tot)
for k, n, of in (("entries that accuse no claim", tot["nameless"], tot["entries"]),
                 ("of them, not stopped by the cells", tot["nameless_past"], tot["nameless"]),
                 ("stopped entries stopped by the check for repeats alone", tot["only_repeat"], tot["stopped"])):
    lo, hi = proportion_confint(n, of, method="wilson") if of else (float("nan"),) * 2
    print(f"  {k}: {n} of {of}" + (f" = {n / of:.4f}, Wilson [{lo:.4f}, {hi:.4f}]" if of else ""))
