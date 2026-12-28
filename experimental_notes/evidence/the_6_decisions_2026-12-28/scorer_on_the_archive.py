"""The exams' new scorer against the archive: does it give back what the runs recorded, how often does a
specialist confirm a finding that a fired test proves, and how much gets past the check for repeats, which
speaks before any specialist is heard? The last part plays that check again as it stands today: the 2 exams
are of July 2026, and the similarity it rests on was repaired on 19 August. No answer key is read.

Run from the project: python3 -B experimental_notes/evidence/the_6_decisions_2026-12-28/scorer_on_the_archive.py
"""
import collections
import dataclasses
import json
import os
import pathlib
import re
import sys
import tempfile

from scipy.stats import binomtest
from statsmodels.stats.proportion import proportion_confint

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", TOKENIZERS_PARALLELISM="false")
import score_exam  # noqa: E402
from bench import immune_agents  # noqa: E402
from bench.dm import _similarity  # noqa: E402
from bench.dm._types import Finding  # noqa: E402

LOGS = REPO / "bench" / "logs"
special = score_exam._specialists


def claims(texts, letters):
    """The claims a finding accuses, from the first of its own texts that names any."""
    for text in texts:
        subjects, _, named = score_exam.claim_mentions(text or "", letters)
        if named:
            return subjects
    return set()


# 1. Every decision of the immune cells that the archive holds, worked out again by the scorer.
stored = same = rows = cut = 0
changed, folders = collections.Counter(), set()
for f in sorted(LOGS.rglob("specialist_verdicts_r*.json")):
    d = json.loads(f.read_text(encoding="utf-8"))
    rows += len(d["verdicts"])
    cut += sum(special(r) is None for r in d["verdicts"])
    said = d["final_verdicts"]
    if not said:
        continue
    again = score_exam._decided(d["verdicts"], said)
    without = score_exam._decided([r for r in d["verdicts"] if not special(r)], said)
    stored += len(said)
    same += sum(again[k] == said[k] for k in said)
    folders.add(f.parent)
    for k in said:
        if again[k] == said[k] != without[k]:
            changed[f.parent.name.split("_")[0], f"{without[k]} became {said[k]}"] += 1
print(f"{same} of {stored} recorded decisions given back, from {len(folders)} run folders")
print(f"{cut} of {rows} rows of the cells may have lost the specialist's mark")
print("decisions that a specialist changed:")
for (run, how), n in sorted(changed.items()):
    print(f"  {run}: {how}, {n}")

# 2. The 2 exams that were run: claims accused by a finding whose own test fired, and by whom else.
for name, letters in (("exp48_chemistry_exam_live", "CH"), ("exp49_engineering_exam_live", "EN")):
    for run in sorted(LOGS.glob(f"{name}_*")):
        reports = sorted(run.glob("*_report.json"))
        logs = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(run.glob("specialist_verdicts_r*.json"))]
        everything = [r for d in logs for r in d["verdicts"]]
        rows = [r for r in everything if special(r)]
        if not reports or not rows:
            continue
        said = collections.defaultdict(set)
        for r in rows:
            said[r["canonical_id"]].add(r["verdict"])
        entries = json.loads(reports[0].read_text(encoding="utf-8"))["registry"]["entries"]
        accused, nameless = collections.defaultdict(set), 0
        for cid, e in entries.items():
            if e.get("falsifier_verdict") != "CONFIRMED":
                continue
            subjects = claims([e.get(x) for x in ("description", "proposed_fix", "falsifier_code")], letters)
            nameless += not subjects
            for claim in subjects:
                accused[claim] |= said.get(cid, set())
        seconded = sum("CONFIRMED" in v for v in accused.values())
        nobody = sum(not v for v in accused.values())
        print(f"{re.sub(r'_live.*', '', run.name)}: {len(accused)} claims accused by a finding whose test fired; "
              f"a specialist confirmed 1 of its findings for {seconded}, no specialist looked at {nobody}; "
              f"proven findings that accuse no claim: {nameless}")
        past = [f for d in logs for f, v in score_exam._decided(
                [r for r in d["verdicts"] if not special(r)], d["final_verdicts"]).items()
                if score_exam._LETS_THROUGH[v]]
        print(f"  of {sum(len(d['final_verdicts']) for d in logs)} decisions "
              f"{sum(v == 'DUPLICATE' for d in logs for v in d['final_verdicts'].values())} were DUPLICATE; "
              f"without the specialists {len(past)} findings get past the cells")

# 3. The check for repeats as it stands today, on the rounds of the same 2 runs and of the orchestrator run of
#    December 2026. Each finding gets a name of its own, so that it is certain which one it is said to repeat.
assert _similarity._get_embedding_model() is not None, "without its model the check compares words, which no run does"
fields, twins = {f.name for f in dataclasses.fields(Finding)}, collections.Counter()
for name, letters in (("exp48_chemistry_exam_live_20260729T044134Z", "CH"),
                      ("exp49_engineering_exam_live_20260729T062320Z", "EN"),
                      ("orchestrator_sim_20261225T234012Z", "")):
    prior, made, repeats = [], {}, 0
    for k, found in enumerate(json.loads((LOGS / name / "checkpoint.json").read_text(encoding="utf-8"))["all_findings"]):
        new = [Finding(**{**{a: v for a, v in x.items() if a in fields}, "finding_id": f"{k}.{i}"})
               for i, x in enumerate(found)]
        made |= {f.finding_id: f for f in new}
        seen = [immune_agents.TriagedFinding(f, immune_agents.ClaimType.UNCATEGORISED) for f in new]
        immune_agents.nk_cell_v2(seen, prior)
        prior += new
        for t in (t for t in seen if t.is_duplicate):
            repeats += 1
            here, there = (claims([x.description, x.proposed_fix], letters) if letters else set()
                           for x in (t.finding, made[t.duplicate_of]))
            twins["not known" if not here or not there else "the same claim" if here & there else "another"] += bool(letters)
    print(f"{re.sub(r'_(live|2026).*', '', name)}: today {repeats} of {len(prior)} findings are called a repeat")
known = twins["the same claim"] + twins["another"]
low, high = proportion_confint(twins["another"], known, method="wilson")
exact = binomtest(twins["another"], known).proportion_ci(method="wilson")
assert abs(low - exact.low) + abs(high - exact.high) < 1e-9, "statsmodels and SciPy disagree"
print(f"in the 2 exams both findings name a claim in {known} of these pairs, and in {twins['another']} they accuse "
      f"different claims = {twins['another'] / known:.4f}, Wilson [{low:.4f}, {high:.4f}]; not known: {twins['not known']}")
