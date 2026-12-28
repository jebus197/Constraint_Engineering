# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8ad276777a947a0942f700d8591a1c37e8d1cdd02830aee9ee6a42abc124dc93
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""PROPOSED, NOT WIRED (question D, seat cc2, 2026-12-28): 2 findings that accuse DISJOINT claims are not repeats.

`immune_agents.nk_cell_v2` calls a finding a DUPLICATE when `finding_similarity` >= 0.50 against any earlier
finding (`immune_agents.py:4776-4829`) or any finding accepted earlier in the same round (`:4831-4852`). The
similarity reads `description` and `flaw_class` only (`bench/dm/_similarity.py:154-202`). Where both findings
name exam claims (`CH-11`, `EN-06`...) and accuse no claim in common, they cannot be the same fault, whatever the
wording shares: same model template, same beam, same section. This guard returns 0.0 for such a pair and the
similarity unchanged otherwise, so a target without claim ids is untouched.

The accusation rule is the scorer's own, `score_exam.claim_mentions` (description, then proposed fix, then
falsifier: the first field naming a claim), so the cells and the scorer read a finding alike.

Run from the project:
  python3 -B experimental_notes/seat_evidence/joint_the_6_decisions_2026-12-28/D_repeats/repeat_guard_proposed.py
It replays the REAL `nk_cell_v2` on every round of the 2 exams and of December's orchestrator run, with today's
similarity and with the guard, and prints the DUPLICATE decisions and the pairs released.
"""
import json
import os
import pathlib
import re
import sys
import tempfile
from types import SimpleNamespace

REPO = pathlib.Path(__file__).resolve().parents[4]
_PREFIX = re.compile(r"\b([A-Z]{2})[-‐-―](\d{2})\b")


def accused_claims(finding) -> set:
    """The claims a finding accuses, by the scorer's rule; empty when it names none."""
    sys.path[:0] = [p for p in (str(REPO), str(REPO / "bench")) if p not in sys.path]
    import score_exam
    for field in ("description", "proposed_fix", "falsifier_code"):
        text = getattr(finding, field, "") or ""
        prefixes = {m[1] for m in _PREFIX.finditer(score_exam._normalise(text))}
        found = set()
        for prefix in sorted(prefixes):
            accused, _, named = score_exam.claim_mentions(text, prefix)
            found |= accused
        if found:
            return found
    return set()


def accuse_disjoint_claims(f1, f2) -> bool:
    a, b = accused_claims(f1), accused_claims(f2)
    return bool(a) and bool(b) and not (a & b)


def guarded(similarity):
    """`similarity` with the guard in front of it: same signature, so `nk_cell_v2` needs no other change."""
    def guarded_similarity(f1, f2) -> float:
        return 0.0 if accuse_disjoint_claims(f1, f2) else similarity(f1, f2)
    guarded_similarity.__wrapped__ = similarity
    return guarded_similarity


if __name__ == "__main__":
    os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="shadow_"))
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    sys.path[:0] = [str(REPO), str(REPO / "bench")]
    from bench import immune_agents as IA
    from bench.dm import _similarity as S
    assert S._get_embedding_model() is not None, "embedding backend absent"
    TODAY = IA._finding_similarity

    def finding(d):
        return SimpleNamespace(**{**d, "verified": bool(d.get("verified")), "escalated": bool(d.get("escalated")),
                                  "proposed_fix": d.get("proposed_fix") or "", "severity": float(d.get("severity") or 0),
                                  "round_idx": int(d.get("round_idx") or 0), "description": d.get("description") or ""})

    def replay(rounds, sim):
        IA._finding_similarity = sim
        try:
            out = []
            for k, rnd in enumerate(rounds):
                prior = [finding(d) for r in rounds[:k] for d in r]
                tri = [SimpleNamespace(finding=finding(d), is_duplicate=False, duplicate_of=None, similarity=0.0)
                       for d in rnd]
                IA.nk_cell_v2(tri, prior)
                out.append({t.finding.finding_id: (t.duplicate_of, t.finding) for t in tri if t.is_duplicate})
            return out
        finally:
            IA._finding_similarity = TODAY

    for name in ("exp48_chemistry_exam_live_20260729T044134Z", "exp49_engineering_exam_live_20260729T062320Z",
                 "orchestrator_sim_20261225T234012Z"):
        rounds = json.loads((REPO / "bench" / "logs" / name / "checkpoint.json").read_text(encoding="utf-8"))["all_findings"]
        before, after = replay(rounds, TODAY), replay(rounds, guarded(TODAY))
        n = sum(map(len, rounds))
        print(f"{name}: {n} findings; DUPLICATE today {sum(map(len, before))}, with the guard {sum(map(len, after))}")
        for k, (b, a) in enumerate(zip(before, after)):
            for fid in sorted(set(b) - set(a)):
                twin = b[fid][0]
                pool = {d["finding_id"]: d for r in rounds[:k + 1] for d in r}
                print(f"  released r{k} {fid} (accuses {sorted(accused_claims(b[fid][1]))}) "
                      f"from twin {twin} (accuses {sorted(accused_claims(finding(pool[twin]))) if twin in pool else '?'})")
            for fid in sorted(set(a) - set(b)):
                print(f"  NEW DUPLICATE with the guard r{k} {fid} -> {a[fid][0]}")
            for fid in sorted(set(a) & set(b)):
                if a[fid][0] != b[fid][0]:
                    print(f"  twin changed r{k} {fid}: {b[fid][0]} -> {a[fid][0]}")
