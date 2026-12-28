# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 2c3240a9d01744602ca764f6abdabb3c92895b4bd0f75ac611441549dbb7d23d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D, seat cc2 (joint round 2026-12-28): the check for repeats on the archived pairs.

For every DUPLICATE row of the 2 July exams (48, 49), take the duplicate's own registry text and the text of
the finding it was matched to, and score the pair 3 ways with the project's own similarity module
(`bench/dm/_similarity.py`, the function `nk_cell_v2` calls through `bench.dm._convergence`):
  recorded  -- the sim the run wrote into the row's evidence
  july      -- the formula of the run's day: 0.8 * (cos + 1) / 2 + 0.2 * class_bonus   (before 2026-08-19)
  today     -- `embedding_similarity` as it stands: 0.8 * max(0, cos) + 0.2 * class_bonus
Pairs are classed with CC1's own rule (score_exam.claim_mentions on the registry entry): the same claim,
another claim, or not known. No answer key is read: claim ids are read only from the findings' own words.

Run from the project: python3 -B experimental_notes/seat_evidence/joint_the_6_decisions_2026-12-28/D_repeats/replay_the_pairs.py
"""
import collections
import json
import os
import pathlib
import re
import sys
import tempfile
from types import SimpleNamespace

os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="shadow_"))
os.environ["HF_HUB_OFFLINE"] = "1"            # the model is in the local cache; never fetch
os.environ["TRANSFORMERS_OFFLINE"] = "1"
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import score_exam                                   # noqa: E402
from bench.dm import _similarity as S               # noqa: E402
from statsmodels.stats.proportion import proportion_confint  # noqa: E402

assert S._get_embedding_model() is not None, "embedding backend absent: the replay would be lexical"
LOGS = REPO / "bench" / "logs"
TWIN = re.compile(r"(?:dup of|uplicate of) (\S+) \(sim=([0-9.]+)\)")


def cos(a, b):
    import numpy as np
    e1, e2 = S._get_embedding(a), S._get_embedding(b)
    return float(np.dot(e1, e2) / (np.linalg.norm(e1) * np.linalg.norm(e2)))


def pairs():
    for name, letters in (("exp48_chemistry_exam_live", "CH"), ("exp49_engineering_exam_live", "EN")):
        for run in sorted(LOGS.glob(f"{name}_*")):
            reports = sorted(run.glob("*_report.json"))
            if not reports:
                continue
            ents = json.loads(reports[0].read_text(encoding="utf-8"))["registry"]["entries"]
            logs = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(run.glob("specialist_verdicts_r*.json"))]
            rows = [(d["round"], r) for d in logs for r in d["verdicts"]]
            canon = {r["finding_id"]: r["canonical_id"] for _, r in rows}
            spec_on = collections.defaultdict(set)
            for _, r in rows:
                if score_exam._specialists(r):
                    spec_on[(r["finding_id"])].add(r["verdict"])

            def accused(cid):
                e = ents.get(cid) or {}
                for field in ("description", "proposed_fix", "falsifier_code"):
                    subjects, _, named = score_exam.claim_mentions(e.get(field) or "", letters)
                    if named:
                        return subjects
                return set()
            for rd, r in rows:
                if r["verdict"] != "DUPLICATE":
                    continue
                m = TWIN.search(r["evidence"])
                if not m:
                    continue
                here, twin = r["canonical_id"], canon.get(m[1])
                a, b = accused(here), accused(twin) if twin else set()
                kind = "not known" if not a or not b else "same" if a & b else "another"
                e1, e2 = ents[here], ents.get(twin) or {}
                yield dict(exam=name[:5], round=rd, fid=r["finding_id"], twin=m[1], tool=r["tool_used"],
                           recorded=float(m[2]), kind=kind, a=sorted(a), b=sorted(b), self=here == twin,
                           d1=e1.get("description") or "", d2=e2.get("description") or "",
                           c1=e1.get("flaw_class"), c2=e2.get("flaw_class"),
                           proven=e1.get("falsifier_verdict") == "CONFIRMED",
                           specialist=sorted(spec_on.get(r["finding_id"], ())))


out = []
for p in pairs():
    if not p["d2"]:
        p.update(july=None, today=None)
    else:
        c = cos(p["d1"], p["d2"])
        bonus = S.CLASS_BONUS if p["c1"] == p["c2"] else 0.0
        p["july"] = (1 - S.BETA) * (c + 1) / 2 + S.BETA * bonus
        p["today"] = S.embedding_similarity(SimpleNamespace(description=p["d1"], flaw_class=p["c1"]),
                                            SimpleNamespace(description=p["d2"], flaw_class=p["c2"]))
    out.append(p)

print(f"DUPLICATE rows with a named twin in exams 48 and 49: {len(out)}")
kinds = collections.Counter(p["kind"] for p in out)
print("classed by CC1's rule:", dict(kinds))
rep = [p for p in out if p["july"] is not None]
err = [abs(p["july"] - p["recorded"]) for p in rep]
print(f"july formula reproduces the recorded sim on {sum(e < 0.0015 for e in err)} of {len(rep)} pairs "
      f"(max |diff| {max(err):.4f}); the texts are the ones the cell compared")
print("today's similarity (clamped, 2026-08-19 on) on the same pairs, tau_sim = 0.50:")
for k in ("same", "another", "not known"):
    xs = [p for p in rep if p["kind"] == k]
    if not xs:
        continue
    still = sum(p["today"] >= 0.50 for p in xs)
    print(f"  {k:9s}: {still} of {len(xs)} still DUPLICATE today; today's sim min {min(p['today'] for p in xs):.3f}"
          f" median {sorted(p['today'] for p in xs)[len(xs)//2]:.3f} max {max(p['today'] for p in xs):.3f}")
self_dups = [p for p in out if p["self"]]
print(f"a finding matched to its own canonical entry (carried into a later round): {len(self_dups)}")
lost = [p for p in out if p["kind"] == "another" and p["proven"]]
print(f"'another claim' pairs whose duplicate's own falsifier was CONFIRMED: {len(lost)}")
spec = [p for p in out if p["specialist"]]
print(f"DUPLICATE rows on which a specialist row also exists: {len(spec)}; verdicts {collections.Counter(v for p in spec for v in p['specialist'])}")
an = [p for p in rep if p["kind"] in ("same", "another")]
for thr in (0.50, 0.60, 0.70):
    rel = sum(p["kind"] == "another" and p["today"] < thr for p in an)
    wrong = sum(p["kind"] == "same" and p["today"] < thr for p in an)
    print(f"  threshold {thr:.2f} on today's sim: releases {rel} 'another', releases {wrong} 'same'")
guard_rel = sum(p["kind"] == "another" for p in an)
print(f"claim-id guard (2 findings that accuse disjoint claim sets are never repeats): releases {guard_rel} 'another', 0 'same' by construction")
n_an = sum(p["kind"] == "another" for p in an)
lo, hi = proportion_confint(n_an, len(an), method="wilson")
print(f"another / known = {n_an} / {len(an)} = {n_an/len(an):.4f}, Wilson 95% [{lo:.4f}, {hi:.4f}]")
json.dump(out, open(pathlib.Path(__file__).with_suffix(".json"), "w"), indent=1, default=str)
