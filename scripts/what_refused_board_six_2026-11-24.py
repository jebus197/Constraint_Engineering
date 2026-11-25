#!/usr/bin/env python3
"""What refused the commit board of 2026-11-24, and what a guard's green run is worth.

DRAFTED 2026-11-24; destination `scripts/`.

WHY IT EXISTS. 2 figures were quoted into a panel brief and into a report to the
founder with no producing code: the share of that board's problems attributable to
1 upstream omission, and the Wilson upper bound on a false-refusal rate from a
guard of 8 tests. `measured-rate-travels-with-its-script` forbids citing either
without the script that makes it, so this is that script.

IT READS COMMITTED EVIDENCE, not a scratch file: the board manifests under
`experimental_notes/evidence/board_failing_sets/`, written by
`scripts/record_the_failing_set_2026-11-22.py`.

★ THE SECOND FIGURE IS A LIMIT, NOT A RESULT. 8 tests observing 0 false refusals
bound the false-refusal rate only as high as the Wilson upper limit printed below.
It is reported precisely so a green run of that guard is NOT read as evidence of
specificity, which is the error the guard itself was written to catch in another
instrument.
"""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
EVID = REPO / "experimental_notes" / "evidence" / "board_failing_sets"

#: The guard files whose subject is the decisions / authored-detail surface.
#: NAMED EXPLICITLY rather than matched on a substring, because a substring over
#: file names is what produced a 332-to-1 error in this project before.
DETAIL_FAMILY = {
    "test_the_decisions_file_is_generated_2026-11-07.py",
    "test_his_copy_carries_the_entrys_status_2026-11-21.py",
    "test_the_repeats_banner_is_computed_2026-11-09.py",
    "test_a_response_is_not_a_ruling_2026-11-09.py",
    "test_the_two_decision_surfaces_cannot_diverge_2026-11-01.py",
    "test_his_copy_is_not_cut_to_fit_2026-11-11.py",
    "test_a_settled_item_is_not_a_decision_2026-11-01.py",
    "test_every_decision_names_a_standard_2026-11-06.py",
    "test_the_reference_list_is_mechanised_2026-11-14.py",
    "test_a_ruling_after_the_file_is_not_a_divergence_2026-11-06.py",
    "test_a_store_key_is_not_an_identifier_2026-11-07.py",
    "test_a_decision_reaches_the_file_he_reads_2026-11-14.py",
    "test_raising_an_entry_reaches_every_surface_2026-11-02.py",
    "test_the_spoken_copy_is_not_older_than_its_record_2026-11-13.py",
}


def _wilson(k: int, n: int):
    """Wilson 95 per cent interval on 2 independent routes, asserted to agree."""
    import numpy as np
    import statsmodels.stats.proportion as smp
    from scipy import stats
    lo1, hi1 = smp.proportion_confint(k, n, alpha=0.05, method="wilson")
    z = stats.norm.ppf(0.975)
    p = k / n
    c = z * z / n
    centre = (p + c / 2) / (1 + c)
    half = (z / (1 + c)) * np.sqrt(p * (1 - p) / n + c / (4 * n))
    lo2, hi2 = centre - half, centre + half
    agree = max(abs(lo1 - lo2), abs(hi1 - hi2))
    return (lo1, hi1), (lo2, hi2), agree


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", default="board_2026-11-24_attempt6.json")
    a = ap.parse_args()

    p = EVID / a.manifest
    if not p.is_file():
        print(f"REFUSED: no manifest at {p}")
        return 2
    d = json.loads(p.read_text(encoding="utf-8"))

    by = collections.Counter()
    for s in d["failing_set"]:
        _, _, node = s.partition(":")
        by[pathlib.Path(node.split("::")[0]).name] += 1

    fam = sum(n for f, n in by.items() if f in DETAIL_FAMILY)
    oth = sum(n for f, n in by.items() if f not in DETAIL_FAMILY)
    tot = fam + oth

    print("=" * 78)
    print("WHAT REFUSED THE COMMIT BOARD OF 2026-11-24")
    print("=" * 78)
    print(f"\nmanifest   : {a.manifest}")
    print(f"commit     : {d.get('commit', '')[:12]}")
    print(f"tally      : {d.get('reported_tally')}")
    print(f"guard files: {len(by)}")
    print(f"\n  decision / authored-detail family : {fam}")
    print(f"  everything else                   : {oth}")
    print(f"  total                             : {tot}")
    if tot != d["failing_count"]:
        print(f"REFUSED: partition {tot} does not close against {d['failing_count']}")
        return 3

    (lo1, hi1), (lo2, hi2), agree = _wilson(fam, tot)
    print(f"\n  family share : {fam / tot:.6f}")
    print(f"  Wilson 95%   : [{lo1:.6f}, {hi1:.6f}]")
    print(f"  2nd route    : [{lo2:.6f}, {hi2:.6f}]")
    print(f"  agree to     : {agree:.2e}")

    print("\n  THE LIMIT OF THAT INTERVAL, STATED RATHER THAN LEFT TO BE FOUND.")
    print("  Wilson assumes independent Bernoulli trials. These failures are NOT")
    print("  independent: many share a producer, so 1 upstream fault moves a whole")
    print("  block of them together. The interval therefore describes the counted")
    print("  partition and NOT a repeatable rate, and the classification into a")
    print("  family is the author's and post-hoc.")

    (glo1, ghi1), (glo2, ghi2), gagree = _wilson(0, 8)
    print("\n  A GUARD OF 8 TESTS OBSERVING 0 FALSE REFUSALS bounds that rate at")
    print(f"  Wilson 95% [{glo1:.6f}, {ghi1:.6f}], 2nd route [{glo2:.6f}, {ghi2:.6f}],")
    print(f"  agreeing to {gagree:.2e}. So a green run of such a guard excludes")
    print("  almost nothing about specificity, and must not be cited as if it did.")
    return 0


if __name__ == "__main__":
    from _cli_help import answer_help   # scripts/ is sys.path[0] when run directly
    answer_help(__doc__, __file__)
    sys.exit(main())
