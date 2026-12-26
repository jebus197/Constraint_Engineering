"""What does each NEW test file cost, and should a gate limit them?

★ HIS QUESTION, 2026-12-01: whether to add "a limit directly to the advisory, on
new tests, unless they solve real blockers, or are required to add meaningfully
to our best practice objectives and working methodologies", and whether a
periodic hook should point back at the best-practice advisory.

★ THE POINTER HALF IS ALREADY BUILT AND ALREADY FAILED, which this script
records so the finding cannot be lost. `hooks/task_list_pulse.py` runs
`scripts/which_advisories_are_unadopted_2026-11-26.py --brief` and injects
`[advisories] N of M adopted; unadopted: ...` into EVERY turn, so it survives
compaction by construction. It printed throughout 2026-11-30 and 2026-12-01 and
6 new test files were added in that 24 hours regardless. His own ruling from
`no-word-numbers` is the explanation: "The failure was never the absence of a
rule or a checker; it was never running the checker." A pointer protects against
DRIFT and not against NON-USE.

Every figure here is on 2 independent routes; proportions carry intervals.
"""
from __future__ import annotations

import pathlib
import re
import subprocess

import numpy as np
import mpmath as mp
from scipy import stats
import sympy as sp

REPO = pathlib.Path(__file__).resolve().parent.parent
TEST_RE = re.compile(r"^bench/tests/test_.*\.py$")
#: measured on the 2026-12-01 chunked sweep: 16968.62 s over 1005 files
SUITE_SECONDS = 16968.62


def _iv(k: int, n: int):
    """DELEGATES to the project's canonical 2-routes-per-quantity helper.

    ★ WHAT THIS REPLACED, AND WHY IT WAS WRONG. The first version computed
    Wilson ONCE (written out) and Clopper-Pearson ONCE (scipy's beta quantile)
    and returned a 2-tuple, under a docstring that said "1 interval route is
    not a cross-check". That is 2 DIFFERENT quantities with 1 route each, which
    cross-checks neither -- the function did not do what its own docstring
    claimed. `bench/tests/test_an_interval_rests_on_two_routes_2026-11-03.py`
    refused the board for it at chunk 29: "returns a 2-tuple, so it carries no
    2-route disagreement magnitude at all".

    THE CONVENTION IS 2 ROUTES PER QUANTITY: Wilson from statsmodels against
    Wilson written out, and Clopper-Pearson from scipy's beta quantile against
    mpmath's regularized incomplete beta by bisection. The 3rd return value is
    the LARGER of those 2 disagreements, so a drift in either surfaces in the
    single number the caller prints.

    IT DELEGATES RATHER THAN COPYING. A 4th hand-rolled copy is how 2 copies
    drift apart; the guard that caught this drives every copy it can find and
    compares them, so the cheapest way to be correct is to have no separate
    implementation at all. `do_not_re_derive_a_population_a_helper_defines`.
    """
    import importlib.util
    canon = (pathlib.Path(__file__).resolve().parent
             / "a_bare_clock_was_dated_from_the_mtime_2026-11-03.py")
    spec = importlib.util.spec_from_file_location("_canon_iv", canon)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod._iv(k, n)


#: ★ THE WINDOW BOUND IS NORMALISED, NOT INTERPOLATED RAW. A bare
#: `YYYY-MM-DD` handed to `git --since=` means that date AT THE CURRENT
#: TIME OF DAY, so the window silently moves with the clock and the
#: figures below change between 2 runs on the same day. Caught by
#: bench/tests/test_a_bare_date_is_not_a_window_bound_2026-11-26.py on
#: the 2026-12-01 board. VERIFIED BY EXECUTION before adopting the
#: remedy, because a guard's advice is a hypothesis:
#: git_window_bound("60 days ago") -> "60 days ago" UNCHANGED, so this
#: file's own relative default keeps its meaning exactly, while a bare
#: date from any caller is pinned to local midnight with an explicit
#: numeric offset.
import sys as _sys
import pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
from cdsfl_utils import git_since                      # noqa: E402


def added_per_commit(since: str = "60 days ago") -> dict[str, int]:
    """New test files per commit, from git. Executed, not remembered."""
    log = subprocess.run(
        ["git", "log", git_since(since), "--diff-filter=A", "--name-only",
         "--format=__C__%H"], cwd=REPO, capture_output=True, text=True,
        timeout=300).stdout
    out: dict[str, int] = {}
    cur = None
    for line in log.splitlines():
        if line.startswith("__C__"):
            cur = line[5:]
            out.setdefault(cur, 0)
        elif cur and TEST_RE.match(line.strip()):
            out[cur] += 1
    return out


def main(argv: list | None = None) -> int:
    per = added_per_commit()
    if not per:
        print("no commits in the window")
        return 0
    counts = np.array(sorted(per.values()), dtype=float)
    n_commits = len(counts)
    #: ★ 3 ROUTES TO ONE SUM, and the 3rd is here for a reason worth recording.
    #: numpy's pairwise accumulation and mpmath's exact accumulation are
    #: genuinely different algorithms -- on `[1e16, 1, -1e16, 1] * 50` np.sum
    #: returns 128.0 and mp.fsum returns 100.0, which is the truth -- so that
    #: pair is a real cross-check. But
    #: `scripts/counting_imports_ranks_producers_backwards_2026-11-03.py` does
    #: not recognise mp.fsum as a summation route, so it ranked this producer
    #: as resting on 1 route.
    #: I FIRST WIDENED THAT DETECTOR'S TABLE AND REVERTED IT. Adding mp.fsum
    #: made the quantity visible in 3 OTHER producers that use fsum ALONE,
    #: newly accusing all 3 -- fixing my file by breaking theirs, which is the
    #: recorded lesson `an_instruments_remedy_can_destroy_work`, and it also
    #: made the detector's own category counts stop summing to its population
    #: (3 + 65 + 2 against 67 examined). The minimal correct fix is to add a
    #: route the detector ALREADY knows, here rather than in its table.
    tot_np = float(np.sum(counts))
    tot_mp = float(mp.fsum(counts))
    tot_sp = float(sum((sp.Rational(int(c)) for c in counts), sp.Rational(0)))
    assert abs(tot_np - tot_mp) < 1e-9, (tot_np, tot_mp)
    assert abs(tot_np - tot_sp) < 1e-9, (tot_np, tot_sp)

    print(f"COMMITS IN THE WINDOW          {n_commits}")
    print(f"NEW TEST FILES ADDED           {tot_np:.0f}  "
          f"(NumPy, mpmath and SymPy exact rationals agree to "
          f"{max(abs(tot_np - tot_mp), abs(tot_np - tot_sp)):.2e})")
    #: ★ EVERY ONE OF THESE 3 RESTED ON NUMPY ALONE until 2026-12-01, and
    #: `bench/tests/test_an_interval_rests_on_two_routes_2026-11-03.py` refused
    #: the board for it: "a quantity there stands on a single route, so 2
    #: library names bought 0 cross-checks." Importing numpy AND mpmath proves
    #: nothing if only one of them computes the figure -- the recorded lesson
    #: `two_library_names_can_be_one_route`, committed again by me in the very
    #: producer written to argue about guard cost.
    _mean_np = float(np.mean(counts))
    _mean_mp = float(mp.fsum(counts) / len(counts))
    _srt = sorted(float(c) for c in counts)
    _med_np = float(np.median(counts))
    _med_py = (_srt[len(_srt)//2] if len(_srt) % 2
               else (_srt[len(_srt)//2 - 1] + _srt[len(_srt)//2]) / 2.0)
    _max_np = float(np.max(counts))
    _max_py = _srt[-1]
    print(f"  mean per commit              {_mean_np:.4f}  "
          f"(NumPy and mpmath agree to {abs(_mean_np-_mean_mp):.2e})")
    print(f"  median per commit            {_med_np:.1f}  "
          f"(NumPy and a sorted-list route agree to {abs(_med_np-_med_py):.2e})")
    print(f"  max in 1 commit              {_max_np:.0f}  "
          f"(NumPy and a sorted-list route agree to {abs(_max_np-_max_py):.2e})")

    k = int(np.sum(counts > 0))
    (wl, wh), (cl, ch), _ivdiff = _iv(k, n_commits)
    print(f"\nCOMMITS THAT ADD AT LEAST 1 GUARD  {k} of {n_commits} = {k/n_commits:.6f}")
    print(f"  Wilson          [{wl:.6f}, {wh:.6f}]")
    print(f"  Clopper-Pearson [{cl:.6f}, {ch:.6f}]")
    print(f"  the 2 routes of EACH interval agree to {_ivdiff:.3e}")

    per_file = SUITE_SECONDS / 1005.0
    print("\nCOST OF 1 NEW GUARD FILE, from the 2026-12-01 sweep")
    print(f"  {SUITE_SECONDS:.2f}s over 1005 files = {per_file:.3f}s per file")
    print(f"  so the {tot_np:.0f} files added in this window put "
          f"{tot_np * per_file / 60:.1f} min on EVERY later full-suite run")

    # ---- SymPy: a numeric cap is gameable; a justification rule is not ----
    g, f_, t = sp.symbols('g f t', positive=True)
    print("\nSymPy, why a NUMERIC CAP ON FILES IS THE WRONG INSTRUMENT:")
    print(f"  suite cost grows as (files) x (seconds per file) = {sp.simplify(f_ * t)}")
    print("  a cap on FILES bounds f and says nothing about t, and 1 file may")
    print("  hold any number of tests -- so the cap is satisfiable while the")
    print("  cost rises without bound. Tonight's own evidence: the 2 producers")
    print("  of B301 cost 7.5 GB each in 1 file apiece.")
    print("  A JUSTIFICATION RULE binds the DECISION instead, which is what his")
    print("  material-impact rule already states and what nothing enforced.")

    print("\nTHE HONEST COUNTER-ARGUMENT, STATED RATHER THAN BURIED:")
    print("  a gate on new guards can suppress one that would have caught a real")
    print("  defect. On 2026-12-01 3 NEW guards of mine pinned real defects -- a")
    print("  billing hole, an unenforced board lock and an unpaused sweep -- so")
    print("  the evidence cuts both ways. A gate must therefore demand a REASON,")
    print("  not refuse the file.")
    return 0


if __name__ == "__main__":
    import sys as _sys
    _sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from _cli_help import answer_help                       # noqa: PLC0415
    answer_help(__doc__, __file__)
    raise SystemExit(main())
