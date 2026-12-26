#!/usr/bin/env python3
"""B143 R1: the 3 proof doors do NOT share a population, so they do not share a decision.

MATERIAL-IMPACT: DIRECTED -- his instruction of 2026-12-12, "y to all four", ruling
on the recommendation to SPLIT R1: repoint the calibration-demotion door and hold
release and reasoned withdrawal for a separate decision.

WHAT R1 PROPOSES. `severity_is_proven` admits an entry when the model's stated
`R_k` reproduces from its own stated inputs. R1 is to require the proof to be ABOUT
the number it licenses, at the proof's own tolerance -- that is, to add
`|severity - proven R_k| <= 0.05` to the existing test. `scripts/the_proven_number_is_not_the_gated_number_2026-10-12.py`
measures why: over 652 archived entries with a PASS/WARN proof the Pearson
correlation between the asserted severity and the proven `R_k` is **-0.5538**,
p = 1.152e-53, 95 per cent CI [-0.6048, -0.4982]. The proof moves AGAINST the
number it licenses.

WHY THIS SCRIPT EXISTS AND THE OTHER ONE IS NOT ENOUGH. That producer measures the
predicate over the WHOLE archive and reports one figure, 555 of 652. But the
predicate is read at 3 decision sites that do NOT see the same entries, and the
consequence of losing the licence is OPPOSITE at one of them:

  * SITE A, RELEASE (`FindingRegistry.blocking_entry_ids`): a sub-critical PROVEN
    entry is NOT a blocker. Losing the licence makes it block, so release
    TIGHTENS.
  * SITE B, REASONED WITHDRAWAL: a retirement needs the proof. Losing it records
    the reasoning for the human and retires nothing, so withdrawal TIGHTENS.
  * SITE C, CALIBRATION DEMOTION (`_apply_severity_calibration`): a demotion needs
    the proof. Losing it leaves the finding critical and still blocking, so
    demotion TIGHTENS -- and this is the ONE door where the severity number makes
    the gate LOOSER, which is why the code's own comment singles it out.

ALL 3 TIGHTEN, so the repoint is monotone in the safe direction at every site: the
repointed predicate is a CONJUNCTION with the existing one and therefore admits a
SUBSET. What differs is the PRICE, and that is what this script partitions.

EVERY PREDICATE IS CALLED, NOT REIMPLEMENTED. `_is_demotion_eligible`,
`severity_is_proven` and `CRITICAL_SEVERITY_THRESHOLD` are imported from
`bench/reference_runner_v3.py`, because a population a helper already defines must
not be re-derived -- doing so is how 3 instruments in this project came to report 3
different counts of the same thing.
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
LOGS = REPO / "bench" / "logs"
sys.path.insert(0, str(REPO))

#: The proof's OWN tolerance, named in `severity_is_proven`'s docstring: WARN is
#: accepted because it is "a rounding-scale discrepancy (tolerance 0.05)". The
#: repoint reuses that number rather than choosing a new one, so it cannot be
#: accused of picking a threshold that flatters the result.
TOL = 0.05


def archived_entries() -> list[dict]:
    """Every archived entry carrying a PASS/WARN R_k proof, with its R_k attached.

    The registry path and the `recomputed_rk`-then-`model_rk` fallback are taken
    from `scripts/the_proven_number_is_not_the_gated_number_2026-10-12.py` so the
    2 producers measure the SAME population; 2 readers of one archive that
    disagree on the path report 2 different worlds.
    """
    from bench.reference_runner_v3 import severity_is_proven
    out: list[dict] = []
    for fp in LOGS.glob("**/runner_state.json"):
        try:
            d = json.loads(fp.read_text(encoding="utf-8", errors="ignore"))
        except Exception:                                      # noqa: BLE001
            continue
        for e in ((d or {}).get("registry") or {}).get("entries", {}).values():
            if not isinstance(e, dict) or not severity_is_proven(e):
                continue
            proof = e.get("severity_proof") or {}
            rk = proof.get("recomputed_rk", proof.get("model_rk"))
            sev = e.get("severity")
            if isinstance(sev, (int, float)) and isinstance(rk, (int, float)):
                row = dict(e)
                row["_rk"] = float(rk)
                row["_sev"] = float(sev)
                row["_src"] = str(fp)
                out.append(row)
    return out


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p, d = k / n, 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, (c - r) / d), min(1.0, (c + r) / d))


def both_routes(k: int, n: int) -> str:
    """Wilson and Clopper-Pearson, each on 2 independent routes, agreement printed."""
    w1 = wilson(k, n)
    try:
        from statsmodels.stats.proportion import proportion_confint
        w2 = tuple(proportion_confint(k, n, method="wilson"))
        cp1 = tuple(proportion_confint(k, n, method="beta"))
    except Exception:                                          # pragma: no cover
        w2 = cp1 = (float("nan"),) * 2
    try:
        from scipy.stats import beta as _b
        cp2 = (0.0 if k == 0 else float(_b.ppf(0.025, k, n - k + 1)),
               1.0 if k == n else float(_b.ppf(0.975, k + 1, n - k)))
    except Exception:                                          # pragma: no cover
        cp2 = (float("nan"),) * 2
    return (f"Wilson [{w1[0]:.6f}, {w1[1]:.6f}] (2 routes agree "
            f"{max(abs(w1[0]-w2[0]), abs(w1[1]-w2[1])):.3e})  "
            f"C-P [{cp1[0]:.6f}, {cp1[1]:.6f}] (2 routes agree "
            f"{max(abs(cp1[0]-cp2[0]), abs(cp1[1]-cp2[1])):.3e})")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tol", type=float, default=TOL,
                    help="the proof's own tolerance; default 0.05, its docstring's value")
    args = ap.parse_args()

    from bench.reference_runner_v3 import (CRITICAL_SEVERITY_THRESHOLD,
                                           _is_demotion_eligible)

    rows = archived_entries()
    print("B143 R1 -- WHICH DOOR DOES THE PROOF ACTUALLY LICENSE?")
    print("=" * 78)
    print(f"\n  archived entries with a PASS/WARN R_k proof: {len(rows)}")
    print(f"  live critical cut: {CRITICAL_SEVERITY_THRESHOLD}")
    print(f"  repoint tolerance: {args.tol} (the proof's own, from its docstring)")
    if not rows:
        print("\n  no archived proofs found; nothing to partition")
        return 1

    terminal = {"MERGED", "CLOSED", "DUPLICATE", "REFUTED"}
    doorC, doorAB = [], []
    for e in rows:
        # SITE C's own eligibility, CALLED. Non-terminal AND demotion-eligible.
        if e.get("status") not in terminal and _is_demotion_eligible(e):
            doorC.append(e)
        else:
            doorAB.append(e)

    def loses(e) -> bool:
        return abs(e["_sev"] - e["_rk"]) > args.tol

    print("\n  THE 3 DOORS DO NOT SHARE A POPULATION")
    print(f"  {'door':<44} {'population':>10} {'loses licence':>14}")
    results = []
    for name, pop in (("SITE C  calibration demotion", doorC),
                      ("SITES A+B  release and reasoned withdrawal", doorAB)):
        k = sum(1 for e in pop if loses(e))
        n = len(pop)
        rate = (k / n) if n else float("nan")
        print(f"  {name:<44} {n:>10} {k:>8} = {rate:.6f}")
        print(f"      {both_routes(k, n)}")
        results.append((name, k, n))

    tot_k = sum(k for _, k, _ in results)
    tot_n = sum(n for _, _, n in results)
    print(f"\n  partition closes: {results[0][1]} + {results[1][1]} = {tot_k} "
          f"of {tot_n}  ({'EXACT' if tot_n == len(rows) else 'MISMATCH'})")

    keepers = [e for e in doorC if not loses(e)]
    print(f"\n  SITE C KEEPERS -- entries whose proof IS about the number it licenses: "
          f"{len(keepers)}")
    print("  This is the figure that makes the split a free action rather than a "
          "trade-off:")
    print("  where it is 0, repointing SITE C removes a licence that was never valid")
    print("  in a single case, so nothing that was ever right is lost.")

    print("\n  DIRECTION OF EVERY DOOR, so the split cannot be read as a loosening:")
    print("    SITE A release    -- losing the proof makes the entry BLOCK      -> tightens")
    print("    SITE B withdrawal -- losing the proof retires nothing            -> tightens")
    print("    SITE C demotion   -- losing the proof leaves it critical         -> tightens")
    print("  The repointed predicate is a CONJUNCTION with the existing one, so it")
    print("  admits a strict SUBSET at every site. Monotone, and in the safe direction.")

    print("\n  THE CAVEAT THIS MEASUREMENT OWES ITSELF. Site A reads "
          "`effective_severity(e)`")
    print("  while sites B and C read the raw float. They agree only while")
    print("  `_SEVERITY_SPEC['on']` is False, which is the default, so today's")
    print("  partition is exact and would need redoing with that flag on.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
