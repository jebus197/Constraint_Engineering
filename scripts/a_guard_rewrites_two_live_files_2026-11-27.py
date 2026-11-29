#!/usr/bin/env python3
"""A GUARD ON THE COMMIT BOARD REWRITES 2 LIVE VERSIONED FILES, EVERY BOARD.

THE FINDING. `bench/tests/test_the_new_producers_actually_execute_2026-11-26.py`
executes every producer in its `REPO_ONLY` list and asserts each one's headline
appears in its stdout. One of those producers is
`scripts/render_the_task_list_as_one_line_each_2026-11-26.py`, whose writes are
UNCONDITIONAL: it has no argument parser at all, and rewrites
`experimental_notes/CDSFL_TASK_LIST_ONE_LINE.md` and
`experimental_notes/CDSFL_TASK_LIST_SETTLED_ARCHIVE_<today>.md` on every
invocation, with `cwd=REPO` and no sandbox.

SO THE BOARD DIRTIES ITS OWN TREE. The commit records the STAGED snapshot while
the guard phase rewrites the working tree underneath it, which is
`the_board_tests_the_tree_the_commit_records_the_index` with the board itself as
the writer. Observed on commit 981159f2: both files left modified, the staged
archive carrying `collected=6147` against the tree's `6151`.

AND THE FILENAME CARRIES `datetime.date.today()`, so the first board of each
calendar day MINTS A NEW ~1.9 MiB VERSIONED FILE. Both archives that exist were
added in a single commit, stamped 2026-11-26 and 2026-11-27 -- one per day the
guard ran, which is the growth law stated as an observation rather than a fear.

WHAT THIS SCRIPT MEASURES, AND IT IS A PROPERTY, NOT A LIVE DEFECT. The question
is "does running this producer with NO arguments modify tracked files?". Before
the repair the answer is YES; after it, NO. Either answer is a result, so the
script keeps working once the defect is gone -- per
`a_regression_guard_must_not_need_a_live_defect`.

IT RESTORES WHAT IT FOUND. Both targets' bytes are captured before the probe and
rewritten in a `finally`, because the probe's whole purpose is to let the subject
write to live files. `a_harness_must_restore_what_it_found`, and the restore
never uses `git checkout --`, which would discard uncommitted work.

HYPOTHESIS: invoking the render producer with no arguments mutates at least 1
tracked file under `experimental_notes/`.
FALSIFIED BY: both targets byte-identical and mtime-unchanged after the probe.
"""
from __future__ import annotations
import hashlib, pathlib, subprocess, sys

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c)); break
from _cli_help import answer_help  # noqa: E402
answer_help(__doc__, __file__)

PRODUCER = REPO / "scripts" / "render_the_task_list_as_one_line_each_2026-11-26.py"
GUARD = REPO / "bench" / "tests" / "test_the_new_producers_actually_execute_2026-11-26.py"
NOTES = REPO / "experimental_notes"


def _state(p: pathlib.Path):
    if not p.exists():
        return None
    b = p.read_bytes()
    return (len(b), hashlib.sha256(b).hexdigest(), p.stat().st_mtime_ns)


def _targets() -> list[pathlib.Path]:
    """The producer's 2 declared outputs, the archive found by glob.

    Globbed rather than date-stamped here, so a probe that runs either side of
    midnight still finds the file the producer actually touched.
    """
    t = [NOTES / "CDSFL_TASK_LIST_ONE_LINE.md"]
    t += sorted(NOTES.glob("CDSFL_TASK_LIST_SETTLED_ARCHIVE_*.md"))
    return t


def main() -> int:
    print("A GUARD ON THE COMMIT BOARD REWRITES 2 LIVE VERSIONED FILES")
    print()

    # ── 1. Is the producer on the board's executed set at all? ───────────────
    gtext = GUARD.read_text(encoding="utf-8")
    on_board = PRODUCER.name in gtext
    executed = "subprocess.run" in gtext
    print("REACHABILITY")
    print(f"  producer named in the guard's executed set : {on_board}")
    print(f"  the guard executes rather than greps       : {executed}")

    # ── 2. Does the producer accept a write flag at all? ─────────────────────
    ptext = PRODUCER.read_text(encoding="utf-8")
    has_argparse = "argparse" in ptext
    has_write_flag = "--write" in ptext
    print(f"  producer has an argument parser            : {has_argparse}")
    print(f"  producer has a --write flag                : {has_write_flag}")
    print()

    # ── 3. THE PROBE. Execute it and watch the live files. ───────────────────
    before_all = {p: _state(p) for p in _targets()}
    captured = {p: p.read_bytes() for p in before_all if p.exists()}
    pre_glob = set(_targets())
    changed, minted = [], []
    try:
        r = subprocess.run([sys.executable, str(PRODUCER)],
                           cwd=REPO, capture_output=True, text=True, timeout=180)
        after_names = set(_targets())
        minted = sorted(p.name for p in after_names - pre_glob)
        for p in sorted(pre_glob | after_names):
            b, a = before_all.get(p), _state(p)
            if b != a:
                changed.append((p.name, b, a))
    finally:
        for p, b in captured.items():
            if p.read_bytes() != b:
                p.write_bytes(b)
        for p in set(_targets()) - pre_glob:
            p.unlink()

    print("THE PROBE: the producer run with NO arguments")
    print(f"  exit code                                 : {r.returncode}")
    print(f"  headline present in stdout                 : "
          f"{'HIS 1-LINE FORMAT, GENERATED' in r.stdout}")
    print(f"  tracked files MUTATED                      : {len(changed)}")
    for name, b, a in changed:
        bb = b[0] if b else 0
        ab = a[0] if a else 0
        same = (b and a and b[1] == a[1])
        print(f"     {name}")
        print(f"        bytes {bb} -> {ab}; content "
              f"{'IDENTICAL (mtime churn only)' if same else 'CHANGED'}")
    print(f"  NEW files minted by the run                : {len(minted)} {minted}")
    print(f"  captured bytes restored                    : "
          f"{all(p.read_bytes() == b for p, b in captured.items())}")
    print()

    # ── 4. The cost, with every figure on 2 tools. ──────────────────────────
    import numpy as np
    from mpmath import mp, mpf
    mp.dps = 50
    archives = sorted(NOTES.glob("CDSFL_TASK_LIST_SETTLED_ARCHIVE_*.md"))
    sizes = [p.stat().st_size for p in archives]
    tot = int(sum(sizes))
    mib_np = float(np.float64(tot) / np.float64(1048576))
    mib_mp = float(mpf(tot) / mpf(1048576))
    assert abs(mib_np - mib_mp) < 1e-9, (mib_np, mib_mp)

    day = subprocess.run(["git", "log", "--since=60 days ago",
                          "--format=%ad", "--date=short"],
                         cwd=REPO, capture_output=True, text=True)
    days = sorted(set(l for l in day.stdout.split() if l))
    k, n = len(days), 60

    from scipy.stats import beta, norm
    from statsmodels.stats.proportion import proportion_confint
    p_hat_np = float(np.float64(k) / np.float64(n))
    p_hat_mp = float(mpf(k) / mpf(n))
    assert abs(p_hat_np - p_hat_mp) < 1e-12

    w_lo, w_hi = proportion_confint(k, n, alpha=0.05, method="wilson")
    z = float(norm.ppf(0.975))
    c = z * z / n
    centre = (p_hat_np + c / 2) / (1 + c)
    half = (z / (1 + c)) * np.sqrt(p_hat_np * (1 - p_hat_np) / n + c / (4 * n))
    assert abs(centre - half - w_lo) < 1e-12 and abs(centre + half - w_hi) < 1e-12, \
        "Wilson disagrees between statsmodels and the closed form"

    cp_lo = 0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1))
    cp_hi = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
    #: THE DEFINING RELATION, and my first version of this check asserted the
    #: WRONG CONSTANT. The Clopper-Pearson LOWER bound is the p at which seeing
    #: k or MORE successes has probability alpha/2 = 0.025, not 0.975; the
    #: UPPER bound is the p at which seeing k or FEWER has probability 0.025.
    #: scipy was right and the cross-check was wrong, which is the only reason
    #: the disagreement was visible at all.
    from mpmath import betainc
    def _p_ge_k(p, k_, n_):
        """P(X >= k_ | n_, p) = I_p(k_, n_-k_+1)."""
        return float(betainc(k_, n_ - k_ + 1, 0, p, regularized=True))
    def _p_le_k(p, k_, n_):
        """P(X <= k_ | n_, p) = 1 - I_p(k_+1, n_-k_)."""
        return 1.0 - float(betainc(k_ + 1, n_ - k_, 0, p, regularized=True))
    assert abs(_p_ge_k(cp_lo, k, n) - 0.025) < 1e-9, \
        f"Clopper-Pearson lower not reproduced: {_p_ge_k(cp_lo, k, n)}"
    assert abs(_p_le_k(cp_hi, k, n) - 0.025) < 1e-9, \
        f"Clopper-Pearson upper not reproduced: {_p_le_k(cp_hi, k, n)}"
    assert cp_lo < p_hat_np < cp_hi and w_lo < p_hat_np < w_hi, \
        "an interval does not contain its own point estimate"

    print("THE COST")
    print(f"  archive files present                     : {len(archives)}")
    print(f"  their names                               : {[p.name[-13:-3] for p in archives]}")
    print(f"  total archive bytes                       : {tot:,}")
    print(f"  = MiB (numpy / mpmath agree)              : {mib_np:.6f} / {mib_mp:.6f}")
    print(f"  mean per file                             : {tot/max(1,len(archives))/1048576:.6f} MiB")
    print()
    print(f"  distinct days with a commit, last {n}      : {k}")
    print(f"  share of days                             : {p_hat_np:.6f}")
    print(f"     Wilson 95%     (statsmodels/closed form): "
          f"[{w_lo:.6f}, {w_hi:.6f}]")
    print(f"     Clopper-Pearson (scipy beta/mpmath tail): "
          f"[{cp_lo:.6f}, {cp_hi:.6f}]")
    print(f"  implied new archive files per 60 days      : {k}")
    print(f"  implied versioned growth per 60 days       : "
          f"{k * tot/max(1,len(archives))/1048576:.2f} MiB")
    print()

    print("VERDICT")
    if changed:
        print(f"  THE HYPOTHESIS HOLDS: the producer mutates {len(changed)} tracked "
              f"file(s) when run with no arguments, so every board that executes")
        print("  it leaves the tree dirty and commits a stale copy.")
    else:
        print("  FALSIFIED: the producer run with no arguments mutated 0 tracked")
        print("  files, so the board no longer dirties its own tree.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
