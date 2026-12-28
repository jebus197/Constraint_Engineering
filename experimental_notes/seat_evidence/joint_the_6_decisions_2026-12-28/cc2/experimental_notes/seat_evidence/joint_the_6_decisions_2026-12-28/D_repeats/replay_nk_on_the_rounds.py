# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: bfa66a5e5e82ee78ecc868cd531675db5c32e51ac1b51327e576cea82d55e657
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D, seat cc2: run the REAL `immune_agents.nk_cell_v2` again on each archived round.

Inputs are exactly what the runner gave it: the round's findings in order (`checkpoint.json`
`all_findings[k]`), and as `prior_findings` every finding of the rounds before
(`bench/insect_brain.py:1310`, `self.state.all_findings[:-1]`), at the default tau_sim 0.50.
Played twice: with the similarity of the run's own day (July: cos01 = (cos + 1) / 2) to show the replay gives
back what the run recorded, and with `bench/dm/_similarity.py` as it stands today (cos01 = max(0, cos)).
Per run: DUPLICATE decisions, and for the 2 exams how many accuse ANOTHER claim than their twin (CC1's rule).

Run from the project: python3 -B experimental_notes/seat_evidence/joint_the_6_decisions_2026-12-28/D_repeats/replay_nk_on_the_rounds.py
"""
import json
import os
import pathlib
import sys
import tempfile
from types import SimpleNamespace

os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="shadow_"))
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import score_exam                                   # noqa: E402
from bench import immune_agents as IA               # noqa: E402
from bench.dm import _similarity as S               # noqa: E402
from statsmodels.stats.proportion import proportion_confint  # noqa: E402

assert S._get_embedding_model() is not None
LOGS = REPO / "bench" / "logs"
TODAY = IA._finding_similarity
assert TODAY is S.finding_similarity


def july(f1, f2):
    import numpy as np
    e1, e2 = S._get_embedding(f1.description), S._get_embedding(f2.description)
    c = float(np.dot(e1, e2) / (np.linalg.norm(e1) * np.linalg.norm(e2)))
    return (1 - S.BETA) * (c + 1) / 2 + S.BETA * (S.CLASS_BONUS if f1.flaw_class == f2.flaw_class else 0.0)


def finding(d):
    return SimpleNamespace(**{**d, "verified": bool(d.get("verified")), "escalated": bool(d.get("escalated")),
                              "proposed_fix": d.get("proposed_fix") or "", "severity": float(d.get("severity") or 0),
                              "round_idx": int(d.get("round_idx") or 0), "flaw_class": d.get("flaw_class"),
                              "description": d.get("description") or ""})


def replay(run, sim):
    IA._finding_similarity = sim
    try:
        rounds = json.loads((run / "checkpoint.json").read_text(encoding="utf-8"))["all_findings"]
        out = []
        for k, rnd in enumerate(rounds):
            prior = [finding(d) for r in rounds[:k] for d in r]
            tri = [SimpleNamespace(finding=finding(d), is_duplicate=False, duplicate_of=None, similarity=0.0)
                   for d in rnd]
            _, verdicts = IA.nk_cell_v2(tri, prior)
            out.append({t.finding.finding_id: t.duplicate_of for t in tri if t.is_duplicate})
        return rounds, out
    finally:
        IA._finding_similarity = TODAY


def recorded(run):
    out = []
    for f in sorted(run.glob("specialist_verdicts_r*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        out.append({k for k, v in d["final_verdicts"].items() if v == "DUPLICATE"})
    return out


def other_claim(rounds, k, fid, twin, letters):
    """CC1's rule on the findings' OWN words: do the 2 accuse disjoint claim sets?"""
    own = {d["finding_id"]: d for d in rounds[k]}
    mine = own[fid]
    # the twin is the latest finding of that id at or before round k (ids are re-used across rounds)
    cand = [d for r in rounds[:k + 1] for d in r if d["finding_id"] == twin]
    if not cand:
        return "not known"
    them = cand[-1] if twin not in own or twin == fid else own[twin]

    def acc(d):
        for field in ("description", "proposed_fix", "falsifier_code"):
            s, _, named = score_exam.claim_mentions(d.get(field) or "", letters)
            if named:
                return s
        return set()
    a, b = acc(mine), acc(them)
    return "not known" if not a or not b else "same" if a & b else "another"


for name, letters in (("exp48_chemistry_exam_live_20260729T044134Z", "CH"),
                      ("exp49_engineering_exam_live_20260729T062320Z", "EN"),
                      ("orchestrator_sim_20261225T234012Z", None)):
    run = LOGS / name
    rec = recorded(run)
    rounds, then = replay(run, july)
    _, now = replay(run, TODAY)
    total = sum(len(r) for r in rounds)
    agree = sum(set(t) == r for t, r in zip(then, rec))
    print(f"{name}: {total} findings in {len(rounds)} rounds")
    print(f"  recorded DUPLICATE {sum(map(len, rec))}; replay with July's similarity {sum(map(len, then))}, "
          f"same set in {agree} of {len(rec)} rounds; replay with today's similarity {sum(map(len, now))}")
    if letters:
        for label, res in (("July", then), ("today", now)):
            kinds = {"same": 0, "another": 0, "not known": 0}
            for k, dups in enumerate(res):
                for fid, twin in dups.items():
                    kinds[other_claim(rounds, k, fid, twin, letters)] += 1
            known = kinds["same"] + kinds["another"]
            ci = proportion_confint(kinds["another"], known, method="wilson") if known else (float("nan"),) * 2
            print(f"  {label:5s}: DUPLICATE of a finding that accuses the same claim {kinds['same']}, ANOTHER claim "
                  f"{kinds['another']}, not known {kinds['not known']}"
                  + (f"; another/known {kinds['another']}/{known}, Wilson 95% [{ci[0]:.3f}, {ci[1]:.3f}]" if known else ""))
