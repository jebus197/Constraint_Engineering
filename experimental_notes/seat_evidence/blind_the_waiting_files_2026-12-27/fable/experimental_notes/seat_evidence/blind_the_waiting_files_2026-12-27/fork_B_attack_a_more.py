# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: cf2e8251ceac7f55759d705ffa583570258bc9e6b145fed66c1ab95e2c4466e7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION B (a), 2 more questions of the same played exam (fork_B_attack_a.py), real functions only:
1. What would the FINER form (hierarchical_novelty_series, the mode `hierarchical_novelty_convergence`) say of the
   same run, handed to the stricter check as V1 hands the count by place?
2. A critical that names NO place is counted by its wording. Do 2 different faults in like words count as 1?"""
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("attack", HERE / "fork_B_attack_a.py")
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
R, CFG, SYMS = a.R, a.CFG, a.SYMS
from bench.convergence_location import hierarchical_novelty_series          # noqa: E402

print("1. the finer form on the 5 played runs (round 5, where V1 with both rules closed each of them):")
held = 0
for early in ([9, 5, 3, 1], [8, 4, 2, 1], [10, 4, 1, 0], [6, 3, 2, 0], [12, 2, 0, 0]):
    entries = [e for e in a.exam_run(early, trickle_rounds=6) if e["open_since_round"] <= 5]
    reg = R.FindingRegistry()
    reg.entries = {e["canonical_id"]: dict(e) for e in entries}
    place = R._location_keyed_critical_series(reg, 5, SYMS)
    finer = hierarchical_novelty_series(reg.entries, 5, SYMS, within_threshold=0.20)
    v1 = R._check_hardened_convergence(5, reg, CFG, n_live=len(CFG.models), quiet_series=place)[0]
    v3 = R._check_hardened_convergence(5, reg, CFG, n_live=len(CFG.models), quiet_series=finer)[0]
    held += (v1 and not v3)
    print(f"   {early}: by place {place} closes={v1}; by the finer form {finer} closes={v3}")
print(f"   the finer form holds open {held} of the 5 that the count by place closes")

print("2. criticals that name no place, round 0 and round 4, 5, 6:")
texts = ["The energy balance is wrong: the kinetic energy is counted twice in the total energy.",
         "The energy balance is wrong: the potential energy is left out of the total energy.",
         "The energy balance is wrong: the work done by friction has the wrong sign in the total energy.",
         "The energy balance is wrong: the rotational energy is missing from the total energy."]
reg = R.FindingRegistry()
reg.entries = {f"C{n:04d}": a.ent(f"C{n:04d}", t, r) for n, (t, r) in enumerate(zip(texts, (0, 4, 5, 6)))}
series = R._location_keyed_critical_series(reg, 6, SYMS)
entry = R._settled_novelty_series(reg, 6)[1]
print(f"   4 different faults, none names a claim: by entry {entry}, by place {series}")
print("   FALSIFIED: 3 different faults in like words, filed in the 3 last rounds, count as 0 new" if series[-3:] == [0, 0, 0]
      else "   they count as new: the wording keeps them apart")
sys.exit(0)
