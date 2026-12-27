# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5ee433a5b52eb169208bdd59529b5479dcfeab51872d87f1c593a8467220dd94
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question B: sequences of repairs on 1 finding, played through `_evaluate_sk_for_findings` with the fixture of the test file.

Each step is (which repair text, what its trial says).  Printed per step: the judgement, the risk of the class, the kept hashes.
`--old-checkpoint` writes `sk_credited` after the 1st credit as the tree of the closing round did, a single hash, as a run
carried on from such a checkpoint would find it.  FALSIFIED is printed where 1 repair lowers the risk 2 times.
Nothing is written into the project."""
import contextlib
import io
import os
import pathlib
import sys

os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_last_shadow")
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO)]
sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    import tests_by_hand
    T = tests_by_hand.load(str(REPO / "bench/tests/test_rk_carries_forward_across_rounds_2026-10-31.py"))


import collections


def play(steps, old_checkpoint=False):
    reg, carry = T._mk_registry([1]), {}
    [entry] = reg.entries.values()
    entry["status"], first = "CONFIRMED", entry["proposed_fix"]
    texts = {"A": first, "B": first + "\n", "C": first + "\n\n"}
    seen, credits, out = set(), collections.Counter(), []
    for n, (which, trial) in enumerate(steps):
        T.clear_stale_resolution_stamps(entry)
        entry["proposed_fix"] = texts[which]
        if trial:
            entry["fix_efficacy"] = {"outcome": trial}
        before = carry.get(1, 0.5)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            T._evaluate_sk_for_findings(reg, T.TARGET_SRC, "toy_target.py", baseline=T._BASELINE, round_idx=n, rk_carry=carry)
        moved = round(carry.get(1, 0.5), 3) != round(before, 3)
        credits[which] += moved
        if old_checkpoint and isinstance(entry.get("sk_credited"), list) and len(entry["sk_credited"]) == 1 and n == 0:
            entry["sk_credited"] = entry["sk_credited"][0]          # as the tree of the closing round wrote it
        kept = entry.get("sk_credited")
        out.append((which, (trial or "none")[:22], (entry.get("sk_result") or {}).get("tristate"), round(carry.get(1, 0.5), 3),
                    kept if isinstance(kept, str) else len(kept or ())))
    return out, credits


if __name__ == "__main__":
    import collections
    C, N = T.CURED, T.NOT_CURED
    for title, steps in (("A, B, A", [("A", C), ("B", C), ("A", C), ("A", C)]),
                         ("A, B, A, B, C, A", [("A", C), ("B", C), ("A", C), ("B", C), ("C", C), ("A", C)]),
                         ("A cures, A not, B cures, A cures", [("A", C), ("A", N), ("B", C), ("A", C)]),
                         ("A not, A cures, A not, A cures", [("A", N), ("A", C), ("A", N), ("A", C)]),
                         ("A untried, B cures, A cures, A untried", [("A", None), ("B", C), ("A", C), ("A", None)])):
        for old in (False, True) if "--old-checkpoint" in sys.argv else (False,):
            out, credits = play(steps, old)
            print(f"{title}{' (carried on from a checkpoint with 1 hash)' if old else ''}:")
            for row in out:
                print("    ", row)
            twice = {k: v for k, v in credits.items() if v > 1}
            print("     credits:", dict(credits), "FALSIFIED: 1 repair lowered the risk more than 1 time" if twice else "")
