# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 62708ed82a11109da500fc9a88647db2b522faa2286979294568b5b1267466f6
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A(a)/(c): the 4 of the 145 new names that are NOT declared findings, and what the
round loop of bench/reference_runner_v3.py (lines 21119-21260) does with each, worked out with
the real instruments: `lookup_alias` on the run's own archived registry, then the absorb test
(different falsifier code, else `signature_similarity` of `stem_signature` against 0.20).

FALSIFIED is printed iff the new reader turns a withdrawal or a convergence declaration into
a CONFIRM vote or a registered finding where the old reader read nothing.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]
E = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from bench.convergence_location import signature_similarity, stem_signature
THRESHOLD = 0.20            # _UNLOCATED_MERGE_THRESHOLD, bench/reference_runner_v3.py:11841
a = json.loads((E / "qa_archive_old.json").read_text())
b = json.loads((E / "qa_archive_new.json").read_text())
CASES = [("commissioning_arm3_contrast_", "r5_codex-sim", "Codex-SIM_F201"),
         ("commissioning_arm3_contrast_", "r5_codex-sim", "Codex-SIM_F202"),
         ("study_run1b_rerun_", "r4_deepseek-sim", "DeepSeek-SIM_F301"),
         ("leg3_final_shakedown_", "r1_cc2-sim", "CC2-SIM_CONVERGE")]
bad = 0
for run, part, name in CASES:
    f, = [k for k in b if k.startswith(run) and f"/{part}_" in k and any(x[0] == name for x in b[k][2])]
    seat = b[f][0]
    new = next(x for x in b[f][2] if x[0] == name)
    was = [x[0] for x in a[f][2]]
    reports = sorted((ROOT / "bench" / "logs" / f.split("/")[0]).glob("*report*.json"))
    reg = json.loads(reports[0].read_text())["registry"] if reports else {}
    alias = (reg.get("_alias_map") or reg.get("alias_map") or {})
    existing = alias.get(f"{seat}:{name}")
    if existing is None:                       # older reports keep the aliases on the entries
        existing = next((c for c, e in (reg.get("entries") or {}).items()
                         if e.get("source_model") == seat and name in (e.get("source_aliases") or [])), None)
    print(f"{f}\n  {name}: old reader read {was}; new reader reads severity {new[2]}, "
          f"description {new[3][:90]!r}, falsifier {'yes' if new[6] else 'no'}")
    if existing is None:
        does = "REGISTERED as a new OPEN finding and counted as novel in that round (no alias exists)"
    else:
        prev = reg["entries"][existing]
        nf, of = (new[6] or "").strip(), (prev.get("falsifier_code") or "").strip()
        if nf and of and nf != of:
            does = f"REGISTERED again as a new finding beside {existing} (ID REUSE, different falsifier code)"
        else:
            ns, os_ = stem_signature(new[3] or ""), stem_signature(prev.get("description") or "")
            sim = signature_similarity(ns, os_) if ns and os_ else None
            if sim is not None and sim < THRESHOLD:
                does = (f"REGISTERED again as a new finding beside {existing} "
                        f"(ID REUSE, signature overlap {sim:.3f} < {THRESHOLD})")
            else:
                does = (f"a CONFIRM vote by {seat} on {existing}, the finding it withdrew "
                        f"(signature overlap {sim if sim is None else round(sim, 3)}; status of {existing} "
                        f"at the end of that run: {prev.get('status')})")
    print(f"  the round loop: {does}")
    bad += 1
print(f"\nFALSIFIED: {bad} answer part(s) that are a withdrawal or a convergence declaration are read as "
      f"findings by the new reader; the old reader read nothing from them" if bad else "NOT FALSIFIED")
