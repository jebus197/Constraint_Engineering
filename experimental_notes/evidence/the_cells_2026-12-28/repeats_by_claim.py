"""Which findings the live rule calls repeats, on the 84 findings of July's exams 48 and 49, played with 3 ways to compare
2 findings: by their words alone (the rule until 28 December 2026), by the claims they name, by the claims they accuse (the
rule since). A repeat of a finding on another claim is a wrong call. And which ones the rule of today finds in the 2 made-up sets,
which hold 3 true repeats. usage: repeats_by_claim.py"""
import collections
import dataclasses
import json
import logging
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault("HF_HUB_OFFLINE", "1")
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
logging.getLogger("immune.pipeline").addHandler(logging.NullHandler())
from bench import immune_agents as cells  # noqa: E402
from bench.dm._types import Finding  # noqa: E402

FIELDS = {f.name for f in dataclasses.fields(Finding)}
words, accused = cells._finding_similarity, cells._claims_accused


def named(f):
    return next((s for t in (f.description, f.proposed_fix, f.falsifier_code) if (s := set(cells._CLAIM_NUMBER.findall(t or "")))), set())


def by(claims):
    return lambda f, o: 0.0 if (a := claims(f)) and (b := claims(o)) and not a & b else words(f, o)


ways = {"by the words alone": words, "by the claims named": by(named), "by the claims accused": by(accused)}
total = collections.Counter()
for run in ("exp48_chemistry_exam_live_20260729T044134Z", "exp49_engineering_exam_live_20260729T062320Z"):
    rounds = [[Finding(**{k: v for k, v in x.items() if k in FIELDS}) for x in json.loads(p.read_text())["findings"]]
              for p in sorted((ROOT / "bench/logs" / run).glob("round_[0-9]*.json"))]
    for way, alike in ways.items():
        cells._alike, seen = alike, []
        for findings in rounds:
            triaged = [cells.TriagedFinding(finding=f, claim_type=cells.ClaimType.UNCATEGORISED) for f in findings]
            cells.nk_cell_v2(triaged, list(seen), 0.50)
            for i, tf in enumerate(triaged):
                total[way, "findings"] += 1
                if tf.is_duplicate:
                    twin = max((c for c in seen + findings[:i] if c.finding_id == tf.duplicate_of), key=lambda c: alike(tf.finding, c))
                    a, b = accused(tf.finding), accused(twin)
                    total[way, "not known" if not a or not b else "on the same claim" if a & b else "ON ANOTHER CLAIM"] += 1
            seen += findings
for way in ways:
    print(f"{way}: of {total[way, 'findings']} findings, repeats of a finding " + ", ".join(
        f"{k[1]} {n}" for k, n in total.items() if k[0] == way and k[1] != "findings"))

cells._alike = by(accused)
for name in ("made_up_biology", "made_up_physics"):
    filed = json.loads((Path(__file__).with_name(name) / "findings.json").read_text())
    findings = [Finding(finding_id=f["id"], model_id="M", round_idx=0, flaw_class="LOGICAL_ERROR", severity=0.6, abstraction_index=0.3,
                        description=f["description"], proposed_fix=str(f.get("proposed_fix") or ""), target_file="doc.md")
                for f in (filed if isinstance(filed, list) else filed["findings"])]
    triaged = [cells.TriagedFinding(finding=f, claim_type=cells.ClaimType.UNCATEGORISED) for f in findings]
    cells.nk_cell_v2(triaged, [], 0.50, patterns_decide=False)
    print(f"{name}: {len(findings)} findings, repeats:", ", ".join(
        f"{t.finding.finding_id} of {t.duplicate_of}" for t in triaged if t.is_duplicate))
