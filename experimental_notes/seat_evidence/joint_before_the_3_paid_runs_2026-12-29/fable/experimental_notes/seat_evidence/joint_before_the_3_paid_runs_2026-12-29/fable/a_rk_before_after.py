# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c3537c066628c157f87fcc112086cf9b2306444c730061189e63c717ccad3d50
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The reader of the stated R_k as dispatched (a copy of the dispatched runner, given as the 1st argument) against the repaired one:
1. every stored passage, verdict before -> verdict now; 2. the made-up sums of stated_risks.py (its 19 ways, right, 0.03 off, 0.10 off);
3. my own forms from a_rk_forms.py. Nothing is written into the project."""
import collections, json, math, multiprocessing, os, pathlib, random, re, sys, types, typing
from fractions import Fraction
import mpmath as mp
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT), str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26"), str(pathlib.Path(__file__).parent)]
import reference_runner_v3 as NOW
from registers import answers

_text = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/fable_joint_shadow/before/reference_runner_v3.py").read_text()
BEFORE = {"re": re, "math": math, **{n: getattr(typing, n) for n in ("Dict", "List", "Optional", "Tuple")}}
exec(_text[_text.index("def _rk_label("):_text.index("def _extract_corroboration_sections(")], BEFORE)
before = BEFORE["_validate_rk_computation"]


def judged(path):
    d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    return [(d["model_label"], before(s)[0], NOW._validate_rk_computation(s)[0]) for s in NOW._extract_corroboration_sections(d["response"] or "")]


if __name__ == "__main__":
    with multiprocessing.Pool(2) as pool:
        rows = [r for some in pool.imap_unordered(judged, answers(), 40) for r in some]
    print("1. stored passages:", len(rows))
    for (old, new), k in sorted(collections.Counter((o, n) for _, o, n in rows).items()):
        print(f"      {old:4} -> {new:4} {k}")
    risks = (ROOT / "experimental_notes/evidence/the_cells_2026-12-28/stated_risks.py").read_text()
    ns = {"collections": collections, "random": random, "Fraction": Fraction, "mp": mp, "before": before, "NOW": NOW}
    exec(risks[risks.index("# ---- 5. made-up sums"):risks.index('if __name__ == "__main__":')], ns)
    wanted, good, n = {"right": "PASS", "0.03 off": "WARN", "0.10 off": "FAIL"}, [0, 0], 0
    for (way, kind), both in ns["made_up"](1, each=100).items():
        n += sum(both[0].values())
        for i in (0, 1):
            good[i] += both[i][wanted[kind]]
            if i and both[i][wanted[kind]] != sum(both[i].values()):
                print("      NOT AS WANTED now:", way, kind, dict(both[i]))
    print(f"2. made-up sums of stated_risks.py judged as wanted: before {good[0]} of {n}, now {good[1]} of {n}")
    import a_rk_forms as mine
    print("3. my own forms, right sums: before", dict(collections.Counter(before(t.format(**mine.v))[0] for t in mine.RIGHT.values())),
          "now", dict(collections.Counter(NOW._validate_rk_computation(t.format(**mine.v))[0] for t in mine.RIGHT.values())))
    off = {**mine.v, "rk": mine.v["off"]}
    print("   my own forms, 0.10 too high: before", dict(collections.Counter(before(t.format(**off))[0] for t in mine.RIGHT.values() if "{rk}" in t)),
          "now", dict(collections.Counter(NOW._validate_rk_computation(t.format(**off))[0] for t in mine.RIGHT.values() if "{rk}" in t)))
