# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 69754511a2456a9eee0a19f7d08fc6f4840c67e729350e8cc2eac0581f778216
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER (question D, seat cc2): today's `nk_cell_v2` calls a finding a repeat of one that accuses ANOTHER claim.

The archived pair: exam 49, round 0, `DeepSeek_F004` (accuses EN-36, a linear-programme vertex) and
`DeepSeek_F001` (accuses EN-06, an Euler critical load), from `checkpoint.json` `all_findings[0]`, the round's
findings in the order the runner gave them. The REAL `bench.immune_agents.nk_cell_v2` is run on that round with
the similarity as it stands today (`bench/dm/_similarity.py`, clamped 2026-08-19).

Prints FALSIFIED when DeepSeek_F004 is marked DUPLICATE of a finding whose accused claims are disjoint from its own.
Exits cleanly otherwise. `--guarded` puts the proposed guard (`repeat_guard_proposed.guarded`) in front of the
similarity; it must then exit cleanly.

Run from the project:
  python3 -B experimental_notes/seat_evidence/joint_the_6_decisions_2026-12-28/D_repeats/falsifier_one_pair.py [--guarded]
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
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(HERE)]
from bench import immune_agents as IA                       # noqa: E402
from bench.dm import _similarity as S                       # noqa: E402
import repeat_guard_proposed as G                           # noqa: E402

if S._get_embedding_model() is None:
    print("embedding backend absent: the premise (today's live similarity) cannot be played"); sys.exit(0)
rounds = json.loads((REPO / "bench/logs/exp49_engineering_exam_live_20260729T062320Z/checkpoint.json")
                    .read_text(encoding="utf-8"))["all_findings"]


def finding(d):
    return SimpleNamespace(**{**d, "verified": bool(d.get("verified")), "escalated": bool(d.get("escalated")),
                              "proposed_fix": d.get("proposed_fix") or "", "severity": float(d.get("severity") or 0),
                              "round_idx": int(d.get("round_idx") or 0), "description": d.get("description") or ""})


tri = [SimpleNamespace(finding=finding(d), is_duplicate=False, duplicate_of=None, similarity=0.0) for d in rounds[0]]
if "--guarded" in sys.argv:
    IA._finding_similarity = G.guarded(IA._finding_similarity)
IA.nk_cell_v2(tri, [])
by_id = {t.finding.finding_id: t for t in tri}
me = by_id["DeepSeek_F004"]
print(f"DeepSeek_F004 accuses {sorted(G.accused_claims(me.finding))}; is_duplicate={me.is_duplicate} "
      f"duplicate_of={me.duplicate_of} sim={me.similarity:.3f}")
if me.is_duplicate:
    twin = by_id[me.duplicate_of].finding
    print(f"its twin {me.duplicate_of} accuses {sorted(G.accused_claims(twin))}")
    if G.accuse_disjoint_claims(me.finding, twin):
        print("FALSIFIED")
