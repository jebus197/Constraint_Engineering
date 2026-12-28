# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c7775c5118a9d93c6d6660bb9dae2ca9b9312ce14f21ba0affbbb32f206063dd
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 76fc357c02255468232b05119dba4522e475ba057469b88ae1b16b3a85534fdf
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""cc2, 2026-12-27. Question B(a). With the REAL `_location_keyed_critical_series` and
`_settled_novelty_series`: on random registries, is the count by place ever above the count by entry in
any round? If never, V1 (quiet rounds by place) can only be more permissive than V0 by re-sightings of
an already-named place or content key, which is the June ruling's own definition of "not new".
Prints FALSIFIED on the first round where place > entry."""
import os, random, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path[:0] = [REPO, os.path.join(REPO, "bench")]
import bench.reference_runner_v3 as R
SYMS = ["alpha", "beta", "gamma_fn", "delta", "Epsilon"]
STAT = ["OPEN", "CONFIRMED", "MERGED", "REFUTED", "DUPLICATE", "CLOSED", "CONTESTED"]
rng, worst, tried, differ = random.Random(20261227), 0, 0, 0
for trial in range(3000):
    rounds = rng.randint(1, 9)
    reg = R.FindingRegistry()
    reg.entries = {}
    for n in range(rng.randint(0, 25)):
        named = rng.sample(SYMS, rng.randint(0, 2))
        desc = (" and ".join(f"`{s}()`" for s in named) + " " if named else "") + rng.choice(
            ["off by one in the loop", "unchecked error path", "the bound is reversed", "wrong unit"])
        reg.entries[f"C{n:04d}"] = {"canonical_id": f"C{n:04d}", "description": desc,
            "open_since_round": rng.randint(-1, rounds), "status": rng.choice(STAT),
            "severity": rng.choice([0.2, 0.5, 0.69, 0.7, 0.9, 1.0, None])}
    place = R._location_keyed_critical_series(reg, rounds - 1, SYMS)
    entry = R._settled_novelty_series(reg, rounds - 1)[1]
    tried += 1
    differ += place != entry
    over = [r for r in range(rounds) if place[r] > entry[r]]
    if over:
        print("FALSIFIED: place > entry at rounds", over, place, entry); break
else:
    print(f"{tried} random registries: place <= entry in every round; they differ in {differ} of them")
